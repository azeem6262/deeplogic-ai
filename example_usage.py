"""Example usage of the Invoice QC Service."""

import json
from pathlib import Path
from invoice_qc.extractor import InvoiceExtractor
from invoice_qc.validator import InvoiceValidator

# Example 1: Extract from PDFs
print("Example 1: Extracting invoices from PDFs...")
extractor = InvoiceExtractor()

# Assuming PDFs are in a 'pdfs' directory
pdf_dir = Path("pdfs")
if pdf_dir.exists():
    invoices = extractor.extract_from_directory(pdf_dir)
    print(f"Extracted {len(invoices)} invoice(s)")
    
    # Save to JSON
    output_path = Path("extracted_invoices.json")
    extractor.save_to_json(invoices, output_path)
    print(f"Saved to {output_path}")
else:
    print(f"Directory {pdf_dir} not found. Skipping extraction example.")

# Example 2: Validate invoices
print("\nExample 2: Validating invoices...")
validator = InvoiceValidator()

# Create sample invoice data for demonstration
sample_invoice = {
    "invoice_number": "INV-001",
    "invoice_date": "2024-01-10",
    "seller_name": "ACME GmbH",
    "buyer_name": "Example AG",
    "currency": "EUR",
    "net_total": 100.0,
    "tax_rate": 19.0,
    "tax_amount": 19.0,
    "gross_total": 119.0,
    "line_items": [
        {
            "position": 1,
            "description": "Product A",
            "unit_price": 50.0,
            "quantity": 2,
            "quantity_unit": "VE",
            "line_total": 100.0
        }
    ]
}

# Validate
result = validator.validate(sample_invoice)
print(f"Invoice {result['invoice_id']}: {'Valid' if result['is_valid'] else 'Invalid'}")
if result['errors']:
    print("Errors:")
    for error in result['errors']:
        print(f"  - {error}")

# Example 3: Batch validation
print("\nExample 3: Batch validation...")
sample_invoices = [
    sample_invoice,
    {
        "invoice_number": "INV-002",
        "invoice_date": "2024-01-11",
        "seller_name": "Test Corp",
        "buyer_name": "Customer Inc",
        "currency": "EUR",
        "net_total": 50.0,
        "tax_amount": 9.5,
        "gross_total": 59.5,
        "line_items": []
    }
]

summary = validator.validate_batch(sample_invoices)
print(f"Total: {summary['total_invoices']}")
print(f"Valid: {summary['valid_invoices']}")
print(f"Invalid: {summary['invalid_invoices']}")
if summary['error_counts']:
    print("Error counts:")
    for error_type, count in summary['error_counts'].items():
        print(f"  {error_type}: {count}")

print("\nExamples completed!")

