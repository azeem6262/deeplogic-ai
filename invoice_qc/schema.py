"""Invoice schema definitions using Pydantic models."""

from datetime import date
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class LineItem(BaseModel):
    """Represents a single line item in an invoice."""
    
    position: int = Field(description="Line item position number")
    description: str = Field(description="Product/service description")
    supplier_item_number: Optional[str] = Field(None, description="Supplier's article number (Lief.Art.Nr)")
    internal_material_number: Optional[str] = Field(None, description="Internal material number (Interne Mat.Nr)")
    cost_center: Optional[str] = Field(None, description="Cost center (Kostenstelle)")
    unit_price: Decimal = Field(description="Price per unit in EUR")
    quantity: Decimal = Field(description="Quantity ordered")
    quantity_unit: str = Field(default="VE", description="Unit of measurement (e.g., VE, Stück)")
    conversion: Optional[str] = Field(None, description="Conversion factor (e.g., '1 VE=20 Stück')")
    line_total: Decimal = Field(description="Total value for this line item in EUR")


class Invoice(BaseModel):
    """Main invoice schema representing a B2B invoice."""
    
    # Identifiers
    invoice_number: str = Field(description="Unique invoice/order number (e.g., AUFNR234953)")
    external_reference: Optional[str] = Field(None, description="External reference number (im Auftrag von)")
    invoice_date: date = Field(description="Date when invoice was issued")
    due_date: Optional[date] = Field(None, description="Payment due date")
    
    # Parties - Seller
    seller_name: str = Field(description="Seller/supplier company name")
    seller_address: Optional[str] = Field(None, description="Seller's full address")
    seller_fax: Optional[str] = Field(None, description="Seller's fax number")
    
    # Parties - Buyer
    buyer_name: str = Field(description="Buyer/customer company name")
    buyer_address: Optional[str] = Field(None, description="Buyer's full address")
    customer_number: Optional[str] = Field(None, description="Customer number (Unsere Kundennummer)")
    end_customer_number: Optional[str] = Field(None, description="End customer number (Endkundennummer)")
    buyer_contact_name: Optional[str] = Field(None, description="Buyer contact person (Einkäufer)")
    buyer_phone: Optional[str] = Field(None, description="Buyer phone for inquiries")
    buyer_fax: Optional[str] = Field(None, description="Buyer fax for inquiries")
    
    # Delivery
    delivery_address: Optional[str] = Field(None, description="Delivery address (Bitte liefern Sie an)")
    desired_delivery_date: Optional[str] = Field(None, description="Desired delivery date")
    delivery_conditions: Optional[str] = Field(None, description="Delivery conditions (Lieferbedingungen)")
    
    # Financial
    currency: str = Field(default="EUR", description="Currency code")
    net_total: Decimal = Field(description="Total net amount before tax")
    tax_rate: Optional[Decimal] = Field(None, description="Tax rate percentage (e.g., 19.00)")
    tax_amount: Decimal = Field(description="Total tax amount")
    gross_total: Decimal = Field(description="Total amount including tax")
    payment_terms: Optional[str] = Field(None, description="Payment terms (e.g., '0 Tage 2,0% Skonto')")
    
    # Line items
    line_items: List[LineItem] = Field(default_factory=list, description="List of line items")
    
    @field_validator('currency')
    @classmethod
    def validate_currency(cls, v: str) -> str:
        """Validate currency is in known set."""
        allowed = {'EUR', 'USD', 'INR', 'GBP', 'CHF'}
        if v.upper() not in allowed:
            raise ValueError(f"Currency must be one of {allowed}")
        return v.upper()
    
    @field_validator('invoice_date', 'due_date', mode='before')
    @classmethod
    def parse_date(cls, v):
        """Parse date from string if needed."""
        if isinstance(v, str):
            from dateutil import parser
            return parser.parse(v).date()
        return v

