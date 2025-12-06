"""PDF extraction module for converting invoice PDFs to structured JSON."""

import json
import re
from pathlib import Path
from typing import List, Dict, Optional, Any
from decimal import Decimal, InvalidOperation
from datetime import datetime

import pdfplumber
from dateutil import parser as date_parser

from invoice_qc.schema import Invoice, LineItem


class InvoiceExtractor:
    """Extracts structured data from invoice PDFs."""
    
    def __init__(self):
        """Initialize the extractor with common patterns."""
        # Common patterns for finding fields
        self.patterns = {
            'invoice_number': [
                r'Bestellung\s+(AUFNR\d+)',
                r'Invoice\s+[#:]?\s*([A-Z0-9-]+)',
                r'Order\s+[#:]?\s*([A-Z0-9-]+)',
            ],
            'external_reference': [
                r'im\s+Auftrag\s+von\s+(\d+)',
                r'on\s+behalf\s+of\s+([A-Z0-9-]+)',
            ],
            'invoice_date': [
                r'vom\s+(\d{2}\.\d{2}\.\d{4})',
                r'Invoice\s+Date[:\s]+(\d{2}[/-]\d{2}[/-]\d{4})',
                r'Date[:\s]+(\d{2}[/-]\d{2}[/-]\d{4})',
            ],
            'customer_number': [
                r'Unsere\s+Kundennummer[:\s]+(\d+)',
                r'Customer\s+Number[:\s]+([A-Z0-9-]+)',
            ],
            'end_customer_number': [
                r'Endkundennummer[:\s]+(\d+)',
                r'End\s+Customer\s+Number[:\s]+([A-Z0-9-]+)',
            ],
            'buyer_contact': [
                r'Unser\(e\)\s+Einkäufer\(in\)[:\s]+([^,\n]+)',
                r'Buyer[:\s]+([^,\n]+)',
            ],
            'buyer_phone': [
                r'Telefon\s+für\s+Rückfragen[:\s]+([\d/\-]+)',
                r'Phone[:\s]+([\d/\-]+)',
            ],
            'buyer_fax': [
                r'Fax\s+für\s+Rückfragen[:\s]+([\d/\-]+)',
                r'Fax[:\s]+([\d/\-]+)',
            ],
            'payment_terms': [
                r'Zahlungsbedingungen[:\s]+([^\n]+)',
                r'Payment\s+Terms[:\s]+([^\n]+)',
            ],
            'delivery_date': [
                r'Gewünschtes\s+Lieferdatum[:\s]+([^\n]+)',
                r'Desired\s+Delivery\s+Date[:\s]+([^\n]+)',
            ],
            'delivery_conditions': [
                r'Lieferbedingungen[:\s]+([^\n]+)',
                r'Delivery\s+Conditions[:\s]+([^\n]+)',
            ],
        }
    
    def extract_text(self, pdf_path: Path) -> str:
        """Extract all text from a PDF file."""
        text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            raise ValueError(f"Failed to extract text from {pdf_path}: {str(e)}")
        return text
    
    def find_pattern(self, text: str, patterns: List[str]) -> Optional[str]:
        """Find first matching pattern in text."""
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip()
        return None
    
    def extract_date(self, text: str, field_name: str) -> Optional[str]:
        """Extract and parse a date field."""
        date_str = self.find_pattern(text, self.patterns.get(field_name, []))
        if not date_str:
            return None
        
        # Try to parse German date format (DD.MM.YYYY)
        try:
            if '.' in date_str:
                parts = date_str.split('.')
                if len(parts) == 3:
                    day, month, year = parts
                    return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
            # Try standard date parser
            parsed = date_parser.parse(date_str, dayfirst=True)
            return parsed.strftime("%Y-%m-%d")
        except:
            return None
    
    def extract_seller_info(self, text: str) -> Dict[str, Optional[str]]:
        """Extract seller information from text."""
        seller_info = {
            'seller_name': None,
            'seller_address': None,
            'seller_fax': None,
        }
        
        # Look for seller name (usually appears early, before "Kundenanschrift")
        lines = text.split('\n')
        seller_lines = []
        found_seller = False
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Look for fax number
            fax_match = re.search(r'Ihre\s+Faxnummer[:\s]+([\d\-]+)', line, re.IGNORECASE)
            if fax_match:
                seller_info['seller_fax'] = fax_match.group(1).strip()
            
            # Collect lines before "Kundenanschrift" as seller info
            if 'Kundenanschrift' in line or 'Customer Address' in line:
                break
            
            if not found_seller and line and not line.startswith('Bestellung') and not line.startswith('Seite'):
                # Try to identify seller name (company name, not addresses)
                if any(keyword in line for keyword in ['GmbH', 'Corporation', 'Unternehmen', 'AG', 'Ltd']):
                    seller_info['seller_name'] = line
                    found_seller = True
                elif not seller_info['seller_name'] and len(line) > 5:
                    seller_info['seller_name'] = line
        
        # Extract seller address (lines with addresses)
        address_lines = []
        for line in lines:
            if any(char.isdigit() for char in line) and any(char.isalpha() for char in line):
                if 'Fax' not in line and 'Telefon' not in line:
                    address_lines.append(line.strip())
        
        if address_lines:
            seller_info['seller_address'] = ', '.join(address_lines[:3])  # Take first few address lines
        
        return seller_info
    
    def extract_buyer_info(self, text: str) -> Dict[str, Optional[str]]:
        """Extract buyer information from text."""
        buyer_info = {
            'buyer_name': None,
            'buyer_address': None,
        }
        
        # Find "Kundenanschrift" section
        lines = text.split('\n')
        in_buyer_section = False
        buyer_lines = []
        
        for line in lines:
            line = line.strip()
            if 'Kundenanschrift' in line or 'Customer Address' in line:
                in_buyer_section = True
                continue
            
            if in_buyer_section:
                if line and not line.startswith('Bestellung'):
                    buyer_lines.append(line)
                    if 'Deutschland' in line or 'Germany' in line or len(buyer_lines) >= 4:
                        break
        
        if buyer_lines:
            buyer_info['buyer_name'] = buyer_lines[0] if buyer_lines else None
            buyer_info['buyer_address'] = ', '.join(buyer_lines[1:]) if len(buyer_lines) > 1 else None
        
        return buyer_info
    
    def extract_delivery_address(self, text: str) -> Optional[str]:
        """Extract delivery address."""
        # Look for "Bitte liefern Sie an:" pattern
        match = re.search(
            r'Bitte\s+liefern\s+Sie\s+an[:\s]+([^\n]+(?:\n[^\n]+){0,3})',
            text,
            re.IGNORECASE | re.MULTILINE
        )
        if match:
            addr = match.group(1).strip()
            # Clean up the address
            addr = re.sub(r'\s+', ' ', addr)
            return addr
        return None
    
    def extract_line_items(self, text: str) -> List[Dict[str, Any]]:
        """Extract line items from invoice table."""
        line_items = []
        
        # Pattern to find line items in table format
        # Look for position numbers followed by descriptions
        lines = text.split('\n')
        
        current_item = None
        in_table = False
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # Detect start of item table
            if 'Pos.' in line or 'Artikelbeschreibung' in line or 'Preis in EUR' in line:
                in_table = True
                continue
            
            if not in_table:
                continue
            
            # Look for position number (usually starts with a digit)
            pos_match = re.match(r'^(\d+)\s+(.+)', line)
            if pos_match:
                # Save previous item if exists
                if current_item and current_item.get('description'):
                    line_items.append(current_item)
                
                # Start new item
                pos = int(pos_match.group(1))
                desc = pos_match.group(2).strip()
                current_item = {
                    'position': pos,
                    'description': desc,
                    'supplier_item_number': None,
                    'internal_material_number': None,
                    'cost_center': None,
                    'unit_price': None,
                    'quantity': None,
                    'quantity_unit': 'VE',
                    'conversion': None,
                    'line_total': None,
                }
                
                # Extract item numbers from description line
                lief_match = re.search(r'Lief\.Art\.Nr[:\s]+([A-Z0-9\-]+)', desc)
                if lief_match:
                    current_item['supplier_item_number'] = lief_match.group(1)
                
                mat_match = re.search(r'Interne\s+Mat\.Nr[:\s]+(\d+)', desc)
                if mat_match:
                    current_item['internal_material_number'] = mat_match.group(1)
                
                kosten_match = re.search(r'Kostenstelle[:\s]+(\d+)', desc)
                if kosten_match:
                    current_item['cost_center'] = kosten_match.group(1)
            
            # Look for price information in subsequent lines
            if current_item:
                # Price pattern: "16,0000" or "16.0000"
                price_match = re.search(r'(\d+[,\.]\d+)\s*pro\s*1\s*VE', line, re.IGNORECASE)
                if price_match and not current_item['unit_price']:
                    price_str = price_match.group(1).replace(',', '.')
                    try:
                        current_item['unit_price'] = Decimal(price_str)
                    except:
                        pass
                
                # Quantity pattern: "4 VE"
                qty_match = re.search(r'(\d+)\s*VE', line)
                if qty_match and not current_item['quantity']:
                    try:
                        current_item['quantity'] = Decimal(qty_match.group(1))
                    except:
                        pass
                
                # Conversion pattern: "1 VE=20 Stück"
                conv_match = re.search(r'1\s*VE\s*=\s*(\d+)\s*Stück', line, re.IGNORECASE)
                if conv_match:
                    current_item['conversion'] = f"1 VE={conv_match.group(1)} Stück"
                
                # Line total pattern: "64,00" at end of line
                total_match = re.search(r'(\d+[,\.]\d{2})\s*$', line)
                if total_match and not current_item['line_total']:
                    total_str = total_match.group(1).replace(',', '.')
                    try:
                        current_item['line_total'] = Decimal(total_str)
                    except:
                        pass
        
        # Add last item
        if current_item and current_item.get('description'):
            line_items.append(current_item)
        
        return line_items
    
    def extract_totals(self, text: str) -> Dict[str, Optional[Decimal]]:
        """Extract financial totals from invoice."""
        totals = {
            'net_total': None,
            'tax_rate': None,
            'tax_amount': None,
            'gross_total': None,
        }
        
        # Pattern for Gesamtwert (net total)
        net_match = re.search(
            r'Gesamtwert[^\d]*(\d+[,\.]\d{2,4})',
            text,
            re.IGNORECASE
        )
        if net_match:
            try:
                totals['net_total'] = Decimal(net_match.group(1).replace(',', '.'))
            except:
                pass
        
        # Pattern for tax rate and amount
        tax_match = re.search(
            r'MwSt\.\s*(\d+[,\.]\d+)\s*%[^\d]*(\d+[,\.]\d{2,4})',
            text,
            re.IGNORECASE
        )
        if tax_match:
            try:
                totals['tax_rate'] = Decimal(tax_match.group(1).replace(',', '.'))
                totals['tax_amount'] = Decimal(tax_match.group(2).replace(',', '.'))
            except:
                pass
        
        # Pattern for gross total
        gross_match = re.search(
            r'Gesamtwert\s+inkl\.\s+MwSt\.[^\d]*(\d+[,\.]\d{2,4})',
            text,
            re.IGNORECASE
        )
        if gross_match:
            try:
                totals['gross_total'] = Decimal(gross_match.group(1).replace(',', '.'))
            except:
                pass
        
        return totals
    
    def extract_invoice(self, pdf_path: Path) -> Dict[str, Any]:
        """Extract structured data from a single invoice PDF."""
        text = self.extract_text(pdf_path)
        
        # Extract basic fields
        invoice_number = self.find_pattern(text, self.patterns['invoice_number'])
        if not invoice_number:
            raise ValueError(f"Could not find invoice number in {pdf_path.name}")
        
        external_reference = self.find_pattern(text, self.patterns['external_reference'])
        invoice_date = self.extract_date(text, 'invoice_date')
        
        # Extract seller and buyer info
        seller_info = self.extract_seller_info(text)
        buyer_info = self.extract_buyer_info(text)
        
        # Extract other fields
        customer_number = self.find_pattern(text, self.patterns['customer_number'])
        end_customer_number = self.find_pattern(text, self.patterns['end_customer_number'])
        buyer_contact = self.find_pattern(text, self.patterns['buyer_contact'])
        buyer_phone = self.find_pattern(text, self.patterns['buyer_phone'])
        buyer_fax = self.find_pattern(text, self.patterns['buyer_fax'])
        payment_terms = self.find_pattern(text, self.patterns['payment_terms'])
        delivery_date = self.find_pattern(text, self.patterns['delivery_date'])
        delivery_conditions = self.find_pattern(text, self.patterns['delivery_conditions'])
        delivery_address = self.extract_delivery_address(text)
        
        # Extract line items
        line_items = self.extract_line_items(text)
        
        # Extract totals
        totals = self.extract_totals(text)
        
        # Build invoice dict
        invoice_data = {
            'invoice_number': invoice_number,
            'external_reference': external_reference,
            'invoice_date': invoice_date,
            'due_date': None,  # Not typically in these invoices
            'seller_name': seller_info['seller_name'] or 'Unknown',
            'seller_address': seller_info['seller_address'],
            'seller_fax': seller_info['seller_fax'],
            'buyer_name': buyer_info['buyer_name'] or 'Unknown',
            'buyer_address': buyer_info['buyer_address'],
            'customer_number': customer_number,
            'end_customer_number': end_customer_number,
            'buyer_contact_name': buyer_contact,
            'buyer_phone': buyer_phone,
            'buyer_fax': buyer_fax,
            'delivery_address': delivery_address,
            'desired_delivery_date': delivery_date,
            'delivery_conditions': delivery_conditions,
            'currency': 'EUR',
            'net_total': float(totals['net_total']) if totals['net_total'] else 0.0,
            'tax_rate': float(totals['tax_rate']) if totals['tax_rate'] else None,
            'tax_amount': float(totals['tax_amount']) if totals['tax_amount'] else 0.0,
            'gross_total': float(totals['gross_total']) if totals['gross_total'] else 0.0,
            'payment_terms': payment_terms,
            'line_items': line_items,
        }
        
        return invoice_data
    
    def extract_from_directory(self, pdf_dir: Path) -> List[Dict[str, Any]]:
        """Extract invoices from all PDFs in a directory."""
        pdf_files = list(pdf_dir.glob("*.pdf"))
        
        if not pdf_files:
            raise ValueError(f"No PDF files found in {pdf_dir}")
        
        invoices = []
        for pdf_path in sorted(pdf_files):
            try:
                invoice_data = self.extract_invoice(pdf_path)
                invoices.append(invoice_data)
            except Exception as e:
                print(f"Warning: Failed to extract {pdf_path.name}: {str(e)}")
                continue
        
        return invoices
    
    def save_to_json(self, invoices: List[Dict[str, Any]], output_path: Path):
        """Save extracted invoices to JSON file."""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(invoices, f, indent=2, ensure_ascii=False, default=str)

