from docx import Document
from .base_parser import BaseParser
import re
import os

class DocxParser(BaseParser):
    def parse(self, file_path, metadata=None):
        quotes = []
        text = ""
        try:
            doc = Document(file_path)
            
            # Extract text from paragraphs
            for para in doc.paragraphs:
                text += para.text + "\n"
                
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = " ".join([cell.text for cell in row.cells])
                    text += row_text + "\n"
            
            # Use Regex to find structured data in text (Reuse logic similar to PDF)
            quotes = self._extract_from_text(text, metadata, os.path.basename(file_path))
            
        except Exception as e:
            print(f"DOCX Parsing Error: {e}")
            
        return quotes

    def _extract_from_text(self, text, metadata, filename):
        quotes = []
        lines = text.split('\n')
        
        for line in lines:
            if not line.strip(): continue
            
            # Improved Heuristic (aligned with PDF Parser)
            # 1. Find Price
            price_match = re.search(r'\$?(\d{1,5}\.\d{2,})', line)
            if not price_match:
                 price_match = re.search(r'(?:Price|Cost|Rate)\s*:?\s*\$?(\d+)', line, re.IGNORECASE)

            # 2. Find Part Number (Alphanumeric with at least one digit or dash, > 2 chars)
            part_match = re.search(r'\b(?=.*\d)([A-Za-z0-9-]{2,})\b', line)

            if price_match:
                price_val = price_match.group(1)
                line_no_price = line.replace(price_val, '')
                
                if not part_match:
                     part_match = re.search(r'\b(?=.*\d)([A-Za-z0-9-]{2,})\b', line_no_price)

                if part_match:
                    quote = {
                        'vendor_name': metadata.get('vendor_name', ''),
                        'price': price_val,
                        'quantity': '',
                        'lead_time': '',
                        'part_number': part_match.group(1),
                        'vendor_email': metadata.get('vendor_email', ''),
                        'source_file': filename
                    }
                    
                    # Try to find quantity (integer distinct from price)
                    # Remove price and part number from line to find quantity
                    line_rest = line_no_price.replace(part_match.group(1), '')
                    qty_match = re.search(r'\b(\d+)\b', line_rest)
                    if qty_match:
                         quote['quantity'] = qty_match.group(1)

                    quotes.append(quote)
                    
            # Legacy/Fallback for just Part Number if needed (optional, but sticking to Price anchor is safer to avoid garbage)

                
                # Check for Email inline
                email_match = re.search(r'[\w\.-]+@[\w\.-]+', line)
                if email_match:
                    quote['vendor_email'] = email_match.group(0)
                
                # Attempt to parse specific order if it looks like the sample:
                # Name Email Qty Price LeadTime PartNum
                parts = line.split()
                if len(parts) >= 5:
                    # Very heuristic based on sample
                    # If we found an email, maybe the name is before it
                     pass

                quotes.append(quote)
                
        return quotes
