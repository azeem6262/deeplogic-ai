"""FastAPI HTTP API for invoice extraction and validation."""

import json
import base64
import tempfile
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from io import BytesIO

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from invoice_qc.extractor import InvoiceExtractor
from invoice_qc.validator import InvoiceValidator

app = FastAPI(
    title="Invoice QC Service",
    description="Invoice Extraction & Quality Control API",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

extractor = InvoiceExtractor()
validator = InvoiceValidator()


class InvoiceList(BaseModel):
    """Request model for validation endpoint."""
    invoices: List[Dict[str, Any]]


class ValidationResponse(BaseModel):
    """Response model for validation."""
    total_invoices: int
    valid_invoices: int
    invalid_invoices: int
    error_counts: Dict[str, int]
    results: List[Dict[str, Any]]


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "invoice-qc-service"}


@app.post("/validate-json", response_model=ValidationResponse)
async def validate_json(invoice_list: InvoiceList):
    """
    Validate a list of invoice JSON objects.
    
    Request body should contain:
    {
        "invoices": [
            {
                "invoice_number": "INV-001",
                "invoice_date": "2024-01-10",
                ...
            },
            ...
        ]
    }
    """
    try:
        summary = validator.validate_batch(invoice_list.invoices)
        return ValidationResponse(**summary)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation error: {str(e)}")


@app.post("/extract-and-validate-pdfs")
async def extract_and_validate_pdfs(
    files: List[UploadFile] = File(...)
):
    """
    Accept multiple PDF files, extract data, and validate.
    
    Returns both extracted data and validation results.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    extracted_invoices = []
    extraction_errors = []
    
    # Extract from each PDF
    for file in files:
        temp_path = None
        try:
            # Read PDF content
            pdf_content = await file.read()
            
            # Save temporarily to extract (cross-platform temp file)
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(pdf_content)
                temp_path = Path(tmp_file.name)
            
            # Extract
            invoice_data = extractor.extract_invoice(temp_path)
            extracted_invoices.append(invoice_data)
            
        except Exception as e:
            extraction_errors.append({
                "filename": file.filename,
                "error": str(e)
            })
        finally:
            # Clean up
            if temp_path and temp_path.exists():
                try:
                    os.unlink(temp_path)
                except:
                    pass
    
    if not extracted_invoices:
        raise HTTPException(
            status_code=400,
            detail="Failed to extract any invoices",
            headers={"X-Extraction-Errors": json.dumps(extraction_errors)}
        )
    
    # Validate extracted invoices
    validation_summary = validator.validate_batch(extracted_invoices)
    
    return {
        "extraction": {
            "total_files": len(files),
            "successful": len(extracted_invoices),
            "failed": len(extraction_errors),
            "errors": extraction_errors,
        },
        "validation": validation_summary,
        "extracted_invoices": extracted_invoices,
    }


@app.post("/extract-pdf")
async def extract_pdf(file: UploadFile = File(...)):
    """
    Extract structured data from a single PDF file.
    
    Returns the extracted invoice JSON.
    """
    temp_path = None
    try:
        # Read PDF content
        pdf_content = await file.read()
        
        # Save temporarily (cross-platform temp file)
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(pdf_content)
            temp_path = Path(tmp_file.name)
        
        # Extract
        invoice_data = extractor.extract_invoice(temp_path)
        
        return invoice_data
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Extraction error: {str(e)}")
    finally:
        # Clean up
        if temp_path and temp_path.exists():
            try:
                os.unlink(temp_path)
            except:
                pass


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

