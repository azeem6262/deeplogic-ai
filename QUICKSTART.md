# Quick Start Guide

## 1. Setup (5 minutes)

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 2. Test with Sample PDFs

1. Download sample invoices from the provided SharePoint link
2. Create a `pdfs/` directory and place PDF files there
3. Run extraction and validation:

**Windows PowerShell (use SPACES):**
```powershell
python -m invoice_qc.cli full-run --pdf-dir pdfs --report validation_report.json
```

**Mac/Linux:**
```bash
python -m invoice_qc.cli full-run --pdf-dir pdfs --report validation_report.json
```

## 3. Start API Server

```bash
# Terminal 1: Start API
uvicorn invoice_qc.api:app --reload
```

## 4. Test API

```bash
# Terminal 2: Test health endpoint
curl http://localhost:8000/health

# Test validation endpoint
curl -X POST http://localhost:8000/validate-json \
  -H "Content-Type: application/json" \
  -d '{"invoices": [{"invoice_number": "TEST-001", "invoice_date": "2024-01-01", "seller_name": "Test", "buyer_name": "Test", "currency": "EUR", "net_total": 100.0, "tax_amount": 19.0, "gross_total": 119.0, "line_items": []}]}'
```

## 5. (Optional) Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000 in your browser.

## Common Issues

**Issue**: `pdfplumber` installation fails
**Solution**: Make sure you have Python 3.11+ and pip is up to date: `pip install --upgrade pip`

**Issue**: PDF extraction returns empty results
**Solution**: Ensure PDFs contain extractable text (not scanned images). Check with: `pdfplumber.open("your_file.pdf").pages[0].extract_text()`

**Issue**: API CORS errors from frontend
**Solution**: Ensure API is running on port 8000 and frontend is configured to use `http://localhost:8000`

