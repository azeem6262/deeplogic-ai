"""Validation module for invoice quality control."""

from datetime import date, datetime
from decimal import Decimal
from typing import List, Dict, Any, Optional, Set
from collections import defaultdict

from invoice_qc.schema import Invoice, LineItem


class ValidationError:
    """Represents a single validation error."""
    
    def __init__(self, error_type: str, message: str, field: Optional[str] = None):
        self.error_type = error_type
        self.message = message
        self.field = field
    
    def __str__(self):
        if self.field:
            return f"{self.error_type}: {self.field} - {self.message}"
        return f"{self.error_type}: {self.message}"
    
    def to_dict(self):
        return {
            "error_type": self.error_type,
            "message": self.message,
            "field": self.field,
        }


class InvoiceValidator:
    """Validates invoices against schema and business rules."""
    
    def __init__(self):
        """Initialize validator with seen invoice identifiers for duplicate detection."""
        self.seen_invoices: Set[str] = set()
    
    def validate(self, invoice_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a single invoice.
        
        Returns:
            Dictionary with validation results including:
            - invoice_id: identifier
            - is_valid: boolean
            - errors: list of error messages
        """
        errors: List[ValidationError] = []
        
        # Try to parse invoice using schema (validates types and formats)
        try:
            invoice = Invoice(**invoice_data)
        except Exception as e:
            errors.append(ValidationError(
                "schema_error",
                f"Failed to parse invoice schema: {str(e)}"
            ))
            return {
                "invoice_id": invoice_data.get("invoice_number", "unknown"),
                "is_valid": False,
                "errors": [str(err) for err in errors],
            }
        
        # Run validation rules
        errors.extend(self._validate_completeness(invoice))
        errors.extend(self._validate_formats(invoice))
        errors.extend(self._validate_business_rules(invoice))
        errors.extend(self._validate_anomalies(invoice))
        
        return {
            "invoice_id": invoice.invoice_number,
            "is_valid": len(errors) == 0,
            "errors": [str(err) for err in errors],
            "error_details": [err.to_dict() for err in errors],
        }
    
    def _validate_completeness(self, invoice: Invoice) -> List[ValidationError]:
        """Completeness rules: required fields must be present."""
        errors = []
        
        # Rule 1: Invoice number must be non-empty
        if not invoice.invoice_number or not invoice.invoice_number.strip():
            errors.append(ValidationError(
                "missing_field",
                "Invoice number is required and cannot be empty",
                "invoice_number"
            ))
        
        # Rule 2: Invoice date must be present
        if not invoice.invoice_date:
            errors.append(ValidationError(
                "missing_field",
                "Invoice date is required",
                "invoice_date"
            ))
        
        # Rule 3: Seller name must be non-empty
        if not invoice.seller_name or invoice.seller_name.strip() == "Unknown":
            errors.append(ValidationError(
                "missing_field",
                "Seller name is required and cannot be empty",
                "seller_name"
            ))
        
        # Rule 4: Buyer name must be non-empty
        if not invoice.buyer_name or invoice.buyer_name.strip() == "Unknown":
            errors.append(ValidationError(
                "missing_field",
                "Buyer name is required and cannot be empty",
                "buyer_name"
            ))
        
        # Rule 5: Net total must be present and non-zero
        if invoice.net_total is None or invoice.net_total == 0:
            errors.append(ValidationError(
                "missing_field",
                "Net total is required and must be greater than zero",
                "net_total"
            ))
        
        # Rule 6: Tax amount must be present
        if invoice.tax_amount is None:
            errors.append(ValidationError(
                "missing_field",
                "Tax amount is required",
                "tax_amount"
            ))
        
        # Rule 7: Gross total must be present
        if invoice.gross_total is None:
            errors.append(ValidationError(
                "missing_field",
                "Gross total is required",
                "gross_total"
            ))
        
        return errors
    
    def _validate_formats(self, invoice: Invoice) -> List[ValidationError]:
        """Format/type validation rules."""
        errors = []
        
        # Rule 1: Invoice date must be parseable and within reasonable range
        if invoice.invoice_date:
            today = date.today()
            # Allow dates from 2000 to 10 years in future
            min_date = date(2000, 1, 1)
            max_date = date(today.year + 10, 12, 31)
            
            if invoice.invoice_date < min_date or invoice.invoice_date > max_date:
                errors.append(ValidationError(
                    "format_error",
                    f"Invoice date {invoice.invoice_date} is outside reasonable range (2000-{max_date.year})",
                    "invoice_date"
                ))
        
        # Rule 2: Due date must be on or after invoice date
        if invoice.due_date and invoice.invoice_date:
            if invoice.due_date < invoice.invoice_date:
                errors.append(ValidationError(
                    "format_error",
                    f"Due date {invoice.due_date} cannot be before invoice date {invoice.invoice_date}",
                    "due_date"
                ))
        
        # Rule 3: Currency must be in known set (validated by schema, but double-check)
        allowed_currencies = {'EUR', 'USD', 'INR', 'GBP', 'CHF'}
        if invoice.currency.upper() not in allowed_currencies:
            errors.append(ValidationError(
                "format_error",
                f"Currency {invoice.currency} is not in allowed set {allowed_currencies}",
                "currency"
            ))
        
        # Rule 4: Totals must be non-negative
        if invoice.net_total < 0:
            errors.append(ValidationError(
                "format_error",
                f"Net total cannot be negative: {invoice.net_total}",
                "net_total"
            ))
        
        if invoice.tax_amount < 0:
            errors.append(ValidationError(
                "format_error",
                f"Tax amount cannot be negative: {invoice.tax_amount}",
                "tax_amount"
            ))
        
        if invoice.gross_total < 0:
            errors.append(ValidationError(
                "format_error",
                f"Gross total cannot be negative: {invoice.gross_total}",
                "gross_total"
            ))
        
        return errors
    
    def _validate_business_rules(self, invoice: Invoice) -> List[ValidationError]:
        """Business logic validation rules."""
        errors = []
        
        # Rule 1: Sum of line item totals should approximately equal net total
        if invoice.line_items:
            line_items_total = sum(
                Decimal(str(item.line_total)) for item in invoice.line_items
            )
            net_total_decimal = Decimal(str(invoice.net_total))
            
            # Allow 0.01 EUR tolerance for rounding
            difference = abs(line_items_total - net_total_decimal)
            if difference > Decimal('0.01'):
                errors.append(ValidationError(
                    "business_rule_failed",
                    f"Sum of line items ({line_items_total}) does not match net total ({net_total_decimal}). Difference: {difference}",
                    "line_items_total"
                ))
        
        # Rule 2: net_total + tax_amount should approximately equal gross_total
        calculated_gross = Decimal(str(invoice.net_total)) + Decimal(str(invoice.tax_amount))
        actual_gross = Decimal(str(invoice.gross_total))
        difference = abs(calculated_gross - actual_gross)
        
        # Allow 0.01 EUR tolerance for rounding
        if difference > Decimal('0.01'):
            errors.append(ValidationError(
                "business_rule_failed",
                f"Net total ({invoice.net_total}) + Tax ({invoice.tax_amount}) = {calculated_gross}, but gross total is {actual_gross}. Difference: {difference}",
                "totals_mismatch"
            ))
        
        # Rule 3: If tax_rate is provided, verify tax calculation
        if invoice.tax_rate is not None:
            expected_tax = Decimal(str(invoice.net_total)) * (Decimal(str(invoice.tax_rate)) / Decimal('100'))
            actual_tax = Decimal(str(invoice.tax_amount))
            difference = abs(expected_tax - actual_tax)
            
            # Allow 0.01 EUR tolerance
            if difference > Decimal('0.01'):
                errors.append(ValidationError(
                    "business_rule_failed",
                    f"Tax calculation mismatch: Expected {expected_tax} (based on {invoice.tax_rate}% of {invoice.net_total}), but found {actual_tax}. Difference: {difference}",
                    "tax_calculation"
                ))
        
        # Rule 4: Line items should have valid quantities and prices
        for item in invoice.line_items:
            if item.quantity <= 0:
                errors.append(ValidationError(
                    "business_rule_failed",
                    f"Line item {item.position} has invalid quantity: {item.quantity}",
                    f"line_item_{item.position}_quantity"
                ))
            
            if item.unit_price < 0:
                errors.append(ValidationError(
                    "business_rule_failed",
                    f"Line item {item.position} has negative unit price: {item.unit_price}",
                    f"line_item_{item.position}_unit_price"
                ))
            
            # Verify line total calculation
            expected_line_total = Decimal(str(item.unit_price)) * Decimal(str(item.quantity))
            actual_line_total = Decimal(str(item.line_total))
            difference = abs(expected_line_total - actual_line_total)
            
            if difference > Decimal('0.01'):
                errors.append(ValidationError(
                    "business_rule_failed",
                    f"Line item {item.position} total mismatch: {item.unit_price} × {item.quantity} = {expected_line_total}, but found {actual_line_total}",
                    f"line_item_{item.position}_total"
                ))
        
        return errors
    
    def _validate_anomalies(self, invoice: Invoice) -> List[ValidationError]:
        """Anomaly and duplicate detection rules."""
        errors = []
        
        # Rule 1: Check for duplicate invoices
        # Create a unique identifier: invoice_number + seller_name + invoice_date
        invoice_key = f"{invoice.invoice_number}|{invoice.seller_name}|{invoice.invoice_date}"
        
        if invoice_key in self.seen_invoices:
            errors.append(ValidationError(
                "duplicate_invoice",
                f"Duplicate invoice detected: {invoice.invoice_number} from {invoice.seller_name} on {invoice.invoice_date}",
                "invoice_number"
            ))
        else:
            self.seen_invoices.add(invoice_key)
        
        # Rule 2: Check for suspiciously high or low amounts
        if invoice.gross_total > Decimal('1000000'):
            errors.append(ValidationError(
                "anomaly",
                f"Gross total is unusually high: {invoice.gross_total} EUR",
                "gross_total"
            ))
        
        if invoice.gross_total < Decimal('0.01') and invoice.gross_total > 0:
            errors.append(ValidationError(
                "anomaly",
                f"Gross total is unusually low: {invoice.gross_total} EUR",
                "gross_total"
            ))
        
        # Rule 3: Check for missing line items when total is significant
        if invoice.gross_total > Decimal('100') and len(invoice.line_items) == 0:
            errors.append(ValidationError(
                "anomaly",
                f"Invoice has significant total ({invoice.gross_total} EUR) but no line items",
                "line_items"
            ))
        
        return errors
    
    def validate_batch(self, invoices: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate a batch of invoices and return aggregated results.
        
        Returns:
            Dictionary with:
            - total_invoices: count
            - valid_invoices: count
            - invalid_invoices: count
            - error_counts: dict of error type -> count
            - results: list of per-invoice validation results
        """
        # Reset seen invoices for each batch
        self.seen_invoices.clear()
        
        results = []
        error_counts = defaultdict(int)
        
        for invoice_data in invoices:
            result = self.validate(invoice_data)
            results.append(result)
            
            if not result['is_valid']:
                for error_str in result['errors']:
                    # Extract error type from error string
                    error_type = error_str.split(':')[0] if ':' in error_str else 'unknown'
                    error_counts[error_type] += 1
        
        valid_count = sum(1 for r in results if r['is_valid'])
        invalid_count = len(results) - valid_count
        
        return {
            "total_invoices": len(invoices),
            "valid_invoices": valid_count,
            "invalid_invoices": invalid_count,
            "error_counts": dict(error_counts),
            "results": results,
        }

