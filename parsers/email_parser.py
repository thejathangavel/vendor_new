from .base_parser import BaseParser
import re

class EmailBodyParser(BaseParser):
    def parse(self, text, metadata=None):
        quotes = []
        
        # Parse the structured block format from the user sample
        """
        Part Number: ABC-125
        Unit Price: $25.75
        Quantity Available: 1250 units
        Lead Time: 9 business days
        """
        
        try:
            # Check for Key-Value pairs
            part_match = re.search(r'Part Number:\s*([\w-]+)', text, re.IGNORECASE)
            price_match = re.search(r'Unit Price:\s*\$?([\d.]+)', text, re.IGNORECASE)
            qty_match = re.search(r'Quantity(?: Available)?:\s*([\d]+)', text, re.IGNORECASE)
            lead_match = re.search(r'Lead Time:\s*(\d+)', text, re.IGNORECASE)
            
            if part_match:
                quote = {
                    'vendor_name': metadata.get('vendor_name', 'Unknown'),
                    'price': price_match.group(1) if price_match else '',
                    'quantity': qty_match.group(1) if qty_match else '',
                    'lead_time': lead_match.group(1) if lead_match else '',
                    'part_number': part_match.group(1),
                    'vendor_email': metadata.get('vendor_email', ''),
                    'source_file': 'Email Body'
                }
                quotes.append(quote)
                
        except Exception as e:
            print(f"Email Body Parsing Error: {e}")
            
        return quotes
