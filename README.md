# Invoice Extraction & Quality Control Service

A comprehensive system for extracting structured data from invoice PDFs and performing quality control validation. Built for B2B invoice processing with support for German invoice formats.

## Overview

This service provides:
- **PDF Extraction**: Converts invoice PDFs to structured JSON data
- **Quality Control**: Validates extracted data against schema and business rules
- **CLI Tool**: Command-line interface for batch processing
- **HTTP API**: RESTful API for integration with other systems
- **Web Console**: Simple React-based UI for manual QC operations (Bonus)

### Completed Components

✅ **Part A**: Schema & Validation Design  
✅ **Part B**: PDF Extraction Module  
✅ **Part C**: Validation Core  
✅ **Part D**: CLI + HTTP API  
✅ **Part E**: Fullstack QC Console (Bonus)

---

## Schema & Validation Design

### Invoice Schema Fields

The invoice schema is designed to capture all essential information from B2B invoices, particularly German purchase orders (Bestellung).

#### Core Identifiers
- **invoice_number** (required): Unique invoice/order number (e.g., "AUFNR234953")
- **external_reference** (optional): External reference number ("im Auftrag von")
- **invoice_date** (required): Date when invoice was issued
- **due_date** (optional): Payment due date

#### Party Information
- **seller_name** (required): Seller/supplier company name
- **seller_address** (optional): Seller's full address
- **seller_fax** (optional): Seller's fax number
- **buyer_name** (required): Buyer/customer company name
- **buyer_address** (optional): Buyer's full address
- **customer_number** (optional): Customer number ("Unsere Kundennummer")
- **end_customer_number** (optional): End customer number
- **buyer_contact_name** (optional): Buyer contact person ("Einkäufer")
- **buyer_phone** (optional): Buyer phone for inquiries
- **buyer_fax** (optional): Buyer fax for inquiries

#### Delivery Information
- **delivery_address** (optional): Delivery address ("Bitte liefern Sie an")
- **desired_delivery_date** (optional): Desired delivery date
- **delivery_conditions** (optional): Delivery conditions

#### Financial Fields
- **currency** (default: "EUR"): Currency code (validated against known set)
- **net_total** (required): Total net amount before tax
- **tax_rate** (optional): Tax rate percentage (e.g., 19.00)
- **tax_amount** (required): Total tax amount
- **gross_total** (required): Total amount including tax
- **payment_terms** (optional): Payment terms (e.g., "0 Tage 2,0% Skonto")

#### Line Items
- **line_items** (array): List of line items, each containing:
  - **position**: Line item position number
  - **description**: Product/service description
  - **supplier_item_number**: Supplier's article number (Lief.Art.Nr)
  - **internal_material_number**: Internal material number (Interne Mat.Nr)
  - **cost_center**: Cost center (Kostenstelle)
  - **unit_price**: Price per unit in EUR
  - **quantity**: Quantity ordered
  - **quantity_unit**: Unit of measurement (default: "VE")
  - **conversion**: Conversion factor (e.g., "1 VE=20 Stück")
  - **line_total**: Total value for this line item

### Validation Rules

#### Completeness Rules (7 rules)

1. **Invoice Number Required**
   - *Rationale*: Every invoice must have a unique identifier for tracking and reference
   - *Rule*: `invoice_number` must be non-empty

2. **Invoice Date Required**
   - *Rationale*: Date is essential for accounting, payment terms, and legal compliance
   - *Rule*: `invoice_date` must be present

3. **Seller Name Required**
   - *Rationale*: Seller identification is mandatory for tax and legal purposes
   - *Rule*: `seller_name` must be non-empty and not "Unknown"

4. **Buyer Name Required**
   - *Rationale*: Buyer identification is required for proper accounting and delivery
   - *Rule*: `buyer_name` must be non-empty and not "Unknown"

5. **Net Total Required**
   - *Rationale*: Financial totals are core to invoice validity
   - *Rule*: `net_total` must be present and greater than zero

6. **Tax Amount Required**
   - *Rationale*: Tax information is required for compliance
   - *Rule*: `tax_amount` must be present

7. **Gross Total Required**
   - *Rationale*: Final amount is essential for payment processing
   - *Rule*: `gross_total` must be present

#### Format/Type Rules (4 rules)

1. **Date Range Validation**
   - *Rationale*: Dates outside reasonable ranges indicate data extraction errors
   - *Rule*: `invoice_date` must be between 2000-01-01 and 10 years in the future

2. **Due Date Logic**
   - *Rationale*: Due date cannot logically be before invoice date
   - *Rule*: `due_date` must be on or after `invoice_date`

3. **Currency Validation**
   - *Rationale*: Only supported currencies should be accepted
   - *Rule*: `currency` must be in set: {EUR, USD, INR, GBP, CHF}

4. **Non-Negative Totals**
   - *Rationale*: Negative amounts indicate data errors (credits handled separately)
   - *Rule*: All totals (`net_total`, `tax_amount`, `gross_total`) must be non-negative

#### Business Rules (4 rules)

1. **Line Items Sum Validation**
   - *Rationale*: Sum of line items must equal net total (allowing 0.01 EUR rounding tolerance)
   - *Rule*: `sum(line_items.line_total) ≈ net_total` (within 0.01 EUR)

2. **Total Calculation Validation**
   - *Rationale*: Basic accounting equation must hold
   - *Rule*: `net_total + tax_amount ≈ gross_total` (within 0.01 EUR)

3. **Tax Rate Validation**
   - *Rationale*: If tax rate is provided, tax amount should match calculation
   - *Rule*: If `tax_rate` exists, `tax_amount ≈ net_total × (tax_rate / 100)` (within 0.01 EUR)

4. **Line Item Calculations**
   - *Rationale*: Each line item's total must match quantity × unit price
   - *Rule*: For each line item: `line_total ≈ unit_price × quantity` (within 0.01 EUR)
   - *Rule*: Quantities must be positive, unit prices non-negative

#### Anomaly/Duplicate Rules (3 rules)

1. **Duplicate Detection**
   - *Rationale*: Same invoice should not be processed twice
   - *Rule*: No duplicate invoices (same `invoice_number` + `seller_name` + `invoice_date`)

2. **Amount Anomalies**
   - *Rationale*: Extremely high or low amounts may indicate extraction errors
   - *Rule*: `gross_total` should not exceed 1,000,000 EUR (flag as anomaly)
   - *Rule*: `gross_total` should not be less than 0.01 EUR (unless zero)

3. **Missing Line Items for Large Amounts**
   - *Rationale*: Significant invoices should have itemized breakdown
   - *Rule*: If `gross_total > 100 EUR` and `line_items` is empty, flag as anomaly

---

## Architecture

### Folder Structure

```
invoice-qc-service/
├── invoice_qc/              # Main Python package
│   ├── __init__.py
│   ├── schema.py            # Pydantic models for invoice schema
│   ├── extractor.py         # PDF extraction logic
│   ├── validator.py         # Validation rules engine
│   ├── cli.py               # Command-line interface
│   ├── api.py               # FastAPI HTTP endpoints
│   └── main.py              # API server entry point
├── frontend/                # React frontend (Bonus)
│   ├── src/
│   │   ├── App.jsx          # Main React component
│   │   ├── main.jsx         # React entry point
│   │   └── index.css        # Styles
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── requirements.txt         # Python dependencies
├── Dockerfile               # Container configuration
├── docker-compose.yml       # Docker Compose setup
├── .gitignore
└── README.md
```

### System Flow

```
┌─────────────┐
│  PDF Files  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│  PDF Extractor  │  (pdfplumber → text → regex patterns)
│  (extractor.py) │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│  Invoice JSON   │  (Structured data per schema)
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│   Validator     │  (Schema validation + business rules)
│ (validator.py)  │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│  QC Results     │  (Per-invoice + aggregated summary)
└──────┬──────────┘
       │
       ├──────────► CLI (batch processing)
       ├──────────► API (HTTP endpoints)
       └──────────► Frontend (web console)
```

### Component Descriptions

#### Extraction Pipeline (`extractor.py`)
- Uses `pdfplumber` to extract text from PDFs
- Applies regex patterns to identify fields (invoice number, dates, amounts, etc.)
- Parses table structures for line items
- Handles German date formats (DD.MM.YYYY)
- Converts extracted text to structured JSON matching the schema

#### Validation Core (`validator.py`)
- Validates against Pydantic schema (type checking, format validation)
- Applies completeness rules (required fields)
- Applies format rules (date ranges, currency, etc.)
- Applies business rules (totals match, calculations correct)
- Detects anomalies and duplicates
- Returns per-invoice results and aggregated summary

#### CLI (`cli.py`)
- Three commands: `extract`, `validate`, `full-run`
- Uses `typer` for argument parsing
- Uses `rich` for formatted console output
- Exits with non-zero code on validation failures

#### API (`api.py`)
- FastAPI-based REST API
- Endpoints:
  - `GET /health`: Health check
  - `POST /validate-json`: Validate JSON invoice data
  - `POST /extract-and-validate-pdfs`: Extract from PDFs and validate
  - `POST /extract-pdf`: Extract single PDF
- CORS enabled for frontend integration

#### Frontend (`frontend/`)
- React + Vite application
- Two input modes: PDF upload or JSON paste
- Displays validation summary with statistics
- Table view of invoices with filtering (all/valid/invalid)
- Error details for each invoice
- Clean, usable UI for internal QC operations

---

## Setup & Installation

> **New to Python or command-line tools?** Check out [`GETTING_STARTED.md`](GETTING_STARTED.md) for a beginner-friendly step-by-step guide, or [`SIMPLE_CHECKLIST.md`](SIMPLE_CHECKLIST.md) for a quick checklist.

### Prerequisites

- Python 3.11+ (tested with 3.11)
- Node.js 18+ (for frontend, optional)
- pip (Python package manager)

### Python Environment Setup

1. **Create virtual environment:**
```bash
python -m venv venv
```

2. **Activate virtual environment:**
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

### Frontend Setup (Optional - Bonus)

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

---

## Usage

### CLI Commands

#### Extract Only
Extract structured data from PDFs without validation:

```bash
python -m invoice_qc.cli extract --pdf-dir pdfs --output extracted_invoices.json
```

#### Validate Only
Validate previously extracted JSON:

```bash
python -m invoice_qc.cli validate --input extracted_invoices.json --report validation_report.json
```

#### Extract + Validate (End-to-End)
Run the complete pipeline:

**✅ RECOMMENDED (simple and reliable - works everywhere):**
```bash
python simple_cli.py full-run pdfs validation_report.json
```

**Alternative (Typer-based CLI):**
```bash
python run_cli.py full-run --pdf-dir pdfs --report validation_report.json
```

*Note: If you get "unexpected extra arguments" error with Typer, use `simple_cli.py` instead - it uses simple positional arguments and works perfectly!*

With optional intermediate JSON save:

```bash
python -m invoice_qc.cli full-run --pdf-dir pdfs --report validation_report.json --extract-output extracted.json
```

### HTTP API

#### Start the API Server

```bash
# Using uvicorn directly
uvicorn invoice_qc.api:app --reload

# Or using the main module
python -m invoice_qc.main
```

The API will be available at `http://localhost:8000`

#### API Endpoints

**1. Health Check**
```bash
curl http://localhost:8000/health
```

**2. Validate JSON**
```bash
curl -X POST http://localhost:8000/validate-json \
  -H "Content-Type: application/json" \
  -d '{
    "invoices": [
      {
        "invoice_number": "INV-001",
        "invoice_date": "2024-01-10",
        "seller_name": "ACME GmbH",
        "buyer_name": "Example AG",
        "currency": "EUR",
        "net_total": 50.0,
        "tax_amount": 9.5,
        "gross_total": 59.5,
        "line_items": []
      }
    ]
  }'
```

**3. Extract and Validate PDFs**
```bash
curl -X POST http://localhost:8000/extract-and-validate-pdfs \
  -F "files=@invoice1.pdf" \
  -F "files=@invoice2.pdf"
```

**4. Extract Single PDF**
```bash
curl -X POST http://localhost:8000/extract-pdf \
  -F "file=@invoice.pdf"
```

#### Using HTTPie (Alternative)

```bash
# Validate JSON
http POST http://localhost:8000/validate-json \
  invoices:='[{"invoice_number": "INV-001", ...}]'

# Extract and validate PDFs
http -f POST http://localhost:8000/extract-and-validate-pdfs \
  files@invoice1.pdf files@invoice2.pdf
```

### Frontend (Bonus)

1. **Start the frontend development server:**
```bash
cd frontend
npm run dev
```

2. **Open browser:**
Navigate to `http://localhost:3000`

3. **Use the console:**
   - Upload PDF files via drag-and-drop or file picker
   - Or paste JSON invoice data in the text area
   - Click "Extract & Validate PDFs" or "Validate JSON"
   - View validation results with filtering options

**Note:** Ensure the API server is running on `http://localhost:8000` (or update `VITE_API_URL` in frontend)

---

## AI Usage Notes

### Tools Used

- **ChatGPT/Claude**: Used for:
  - Initial project structure planning
  - Regex pattern suggestions for PDF extraction
  - FastAPI endpoint structure and CORS setup
  - React component structure and styling ideas
  - Pydantic model validation patterns

### Parts Assisted by AI

1. **Regex Patterns**: AI helped generate initial regex patterns for extracting invoice numbers, dates, and amounts. However, these were refined based on actual PDF samples.

2. **FastAPI Scaffolding**: AI provided boilerplate for FastAPI endpoints, but the actual business logic and error handling were implemented manually.

3. **React Component Structure**: AI suggested the overall component structure, but the state management and API integration logic were implemented from scratch.

4. **Pydantic Validation**: AI provided examples of field validators, but the specific validation rules were designed based on business requirements.

### AI Limitations Encountered

**Example 1: PDF Text Extraction Patterns**
- **AI Suggestion**: Simple regex patterns like `r'Invoice\s+Number[:\s]+(\w+)'`
- **Problem**: The actual PDFs use German text ("Bestellung AUFNR...") and have varied formatting
- **Solution**: Created multiple pattern variations and German-specific patterns. Also implemented fallback logic to handle different invoice formats.

**Example 2: Line Item Extraction**
- **AI Suggestion**: Use table extraction libraries to parse structured tables
- **Problem**: The PDFs don't have perfectly structured tables; text is laid out in a way that requires custom parsing
- **Solution**: Implemented a state machine approach that tracks when we're in the "table section" and parses line items based on position numbers and surrounding context.

**Example 3: Date Parsing**
- **AI Suggestion**: Use standard `datetime.strptime()` with fixed format
- **Problem**: Dates appear in multiple formats (DD.MM.YYYY, DD/MM/YYYY, etc.) and sometimes with extra whitespace
- **Solution**: Used `dateutil.parser` with `dayfirst=True` and added custom handling for German date format (DD.MM.YYYY).

**Example 4: Frontend State Management**
- **AI Suggestion**: Use complex state management libraries (Redux, Zustand)
- **Problem**: Overkill for a simple QC console with minimal state
- **Solution**: Used React's built-in `useState` hooks, which is simpler and sufficient for this use case.

### AI Chat Exports

AI conversation logs and screenshots are available in the `/ai-notes/` folder (if provided separately). These demonstrate the iterative process of refining extraction patterns and validation rules.

---

## Assumptions & Limitations

### Assumptions

1. **PDF Format**: Assumes PDFs contain extractable text (not scanned images). OCR would be needed for scanned PDFs.

2. **Language**: Primarily designed for German invoices ("Bestellung", "Kundenanschrift", etc.), though English patterns are included as fallbacks.

3. **Invoice Structure**: Assumes invoices follow a relatively standard format with:
   - Header with invoice number and date
   - Seller/buyer information sections
   - Line items table
   - Totals section at bottom

4. **Currency**: Defaults to EUR, but supports other currencies if explicitly specified.

5. **Date Formats**: Handles German (DD.MM.YYYY) and ISO (YYYY-MM-DD) formats primarily.

### Limitations

1. **Scanned PDFs**: Cannot extract from image-based PDFs. Would require OCR integration (Tesseract, AWS Textract, etc.).

2. **Complex Tables**: Line item extraction may fail for non-standard table layouts or multi-page tables.

3. **Handwritten Fields**: Cannot extract handwritten text or annotations.

4. **Multi-Currency Line Items**: Assumes all line items use the same currency as the invoice.

5. **Partial Extraction**: Some optional fields may not be extracted if they're in unusual locations or formats.

6. **Duplicate Detection**: Currently only detects duplicates within a single batch. For cross-batch duplicate detection, would need persistent storage.

7. **Tax Rate Calculation**: If tax rate is not explicitly stated, validation cannot verify tax calculation accuracy.

8. **Error Tolerance**: Uses 0.01 EUR tolerance for floating-point comparison. This may not be appropriate for all currencies.

### Edge Cases That May Break

1. **Very Long Invoice Numbers**: If invoice numbers exceed expected format, extraction may fail.

2. **Nested Addresses**: Complex address formats with multiple lines may not be fully captured.

3. **Special Characters**: Invoice numbers or descriptions with special characters may cause regex failures.

4. **Missing Totals Section**: If totals are in an unexpected location, extraction may fail.

5. **Multi-Page Line Items**: Line items spanning multiple pages may not be fully captured.

6. **Currency Symbols**: If currency is specified with symbols (€, $) instead of codes, may not be recognized.

---

## Integration into Larger Systems

### API Integration

The service is designed to be easily integrated into document processing pipelines:

1. **After Document Ingestion**:
   ```python
   # Example: After receiving PDF from document storage
   import requests
   
   with open('invoice.pdf', 'rb') as f:
       response = requests.post(
           'http://invoice-qc-service:8000/extract-and-validate-pdfs',
           files={'files': f}
       )
   
   validation_result = response.json()
   if validation_result['validation']['invalid_invoices'] > 0:
       # Route to manual review queue
       send_to_review_queue(validation_result)
   else:
       # Proceed to accounting system
       send_to_accounting_system(validation_result['extracted_invoices'])
   ```

2. **Queue-Based Processing**:
   - Integrate with message queues (RabbitMQ, Kafka, AWS SQS)
   - Workers consume PDF messages, call API, publish validation results
   - Results can trigger downstream workflows (approval, rejection, review)

3. **Scheduled Batch Processing**:
   - Cron job or scheduled task runs CLI `full-run` command
   - Processes all PDFs in a directory
   - Sends validation reports to email/dashboard

### Containerization

The service is containerized with Docker:

```bash
# Build image
docker build -t invoice-qc-service .

# Run container
docker run -p 8000:8000 invoice-qc-service

# Or use docker-compose
docker-compose up
```

### Future Enhancements

1. **Database Integration**: Store extracted invoices and validation results in a database (PostgreSQL, MongoDB) for:
   - Historical tracking
   - Cross-batch duplicate detection
   - Analytics and reporting

2. **Webhook Support**: Send validation results to configured webhooks for real-time notifications

3. **OCR Integration**: Add support for scanned PDFs using Tesseract or cloud OCR services

4. **Machine Learning**: Train models to improve extraction accuracy for specific invoice formats

5. **Multi-Tenant Support**: Add authentication and support for multiple organizations

6. **Dashboard**: Build a more comprehensive dashboard with:
   - Validation trends over time
   - Error rate analytics
   - Invoice processing statistics

---

## Video

[Link to explanation video will be added here]

*Note: The video should be uploaded to Google Drive with "Anyone with Link" sharing permissions, and the link should be added to this section.*

---

## License

This project is created as part of a take-home assignment for DeepLogic AI.

---

## Contact

For questions or issues, please contact the development team.

