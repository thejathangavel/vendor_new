import PyPDF2
from .base_parser import BaseParser
import re
import os

# Import LLM extractor (may not be available)
try:
    from .llm_extractor import extract_with_llm
    HAS_LLM = True
except ImportError:
    HAS_LLM = False


# Global Tesseract Configuration
try:
    import pytesseract
    
    # Potential paths to check
    possible_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Users\Arshad Ibrahim\Downloads\5.5.2 source code.zip\tesseract-ocr-tesseract-9c516f4\tesseract.exe", # User suggestion
        r"C:\Users\Arshad Ibrahim\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"
    ]
    
    tess_found = False
    for path in possible_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            print(f"Tesseract found at: {path}")
            tess_found = True
            break
            
    if not tess_found:
        print("WARNING: Tesseract executable not found in common paths.")

except ImportError:
    print("WARNING: pytesseract not installed.")

class PdfParser(BaseParser):

    def parse(self, file_path, metadata=None):
        quotes = []
        text = ""
        try:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                num_pages = len(reader.pages)
                print(f"  PDF has {num_pages} pages")
                
                for i, page in enumerate(reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                    
                    # OCR Fallback: If page text is empty, check for images
                    print(f"  Page {i+1} text length: {len(page_text) if page_text else 0}")
                    
                    if not page_text or len(page_text.strip()) < 10:
                        try:

                            # Try generic OCR if text is missing
                            import pytesseract
                            import io
                            from PIL import Image
                            
                            # Configure Tesseract Path if not in PATH
                            tess_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
                            if os.path.exists(tess_path):
                                pytesseract.pytesseract.tesseract_cmd = tess_path
                            
                            print("  Text missing, attempting OCR on images...")
                            for image_file in page.images:
                                image_data = image_file.data
                                image = Image.open(io.BytesIO(image_data))
                                text += pytesseract.image_to_string(image) + "\n"
                        except ImportError:
                            print("  OCR libraries missing (pytesseract/PIL).")
                        except Exception as ocr_err:
                            print(f"  OCR Failed: {ocr_err}")
            
            
            # DIRECT REGEX EXTRACTION (LLM COMPLETELY BYPASSED)
            # This ensures we NEVER extract contact fields
            print("  📝 Using regex extraction (LLM disabled)...")
            quotes = self._extract_from_text(text, metadata, os.path.basename(file_path))




            
            # If no quotes found, try Key-Value Form Extraction
            if not quotes:
                print("  No table data found, attempting Form/KV extraction...")
                kv_quote = self._extract_kv_from_text(text, metadata, os.path.basename(file_path))
                if kv_quote:
                    quotes.append(kv_quote)

            
        except Exception as e:
            print(f"PDF Parsing Error: {e}")
            
        return quotes

    def _extract_from_text(self, text, metadata, filename):
        quotes = []
        lines = text.split('\n')
        
        # Simple line-by-line parsing for table-like structures in PDF
        # This is a basic implementation; more complex PDFs might need smarter logic        
        for line in lines:
            # Skip empty lines or likely headers/metadata
            line_str = line.strip()
            if not line_str: continue
            
            # CRITICAL: Skip contact information lines (these caused false positives)
            # Match patterns like "Ph: 1234567890", "Email: test@test.com", "Contact: John"
            if re.match(r'^(Ph|Phone|Contact|Email|Address|Adress|Fax|Tel|Mobile|Website|Web)[\s:]', line_str, re.IGNORECASE):
                continue
            
            # Skip lines with email addresses (likely contact info)
            if re.search(r'[\w\.-]+@[\w\.-]+\.\w+', line_str):
                continue
            
            # Skip lines that are likely table headers
            if re.match(r'^(Part|Item|Description|Qty|Quantity|Price|Rate|Amount|Vendor|Quote)', line_str, re.IGNORECASE):
                continue
                
            # Skip lines that are likely metadata (Date, Quote #, Valid)
            if re.search(r'(Date|Quote\s*#|Valid|Terms|Delivery|Lead\s*Time)[\s:]', line_str, re.IGNORECASE):
                continue
            
            # Improved Heuristic (aligned with PDF Parser + Integer Price support)
            # 1. Find Part Number (Alphanumeric with at least one digit or dash, > 2 chars)
            # BUT exclude obvious contact field indicators
            part_match = re.search(r'\b(?=.*\d)([A-Za-z0-9-]{3,15})\b', line)
            
            # VALIDATION: Reject if part number looks like a contact field
            if part_match:
                part_str = part_match.group(1).lower()
                # Reject common contact keywords
                if any(kw in part_str for kw in ['phone', 'email', 'contact', 'address', 'fax']):
                    continue
                # Reject if part is purely numeric and too long (likely phone)
                if part_str.isdigit() and len(part_str) > 8:
                    continue
            
            # Helper to clean text
            line_clean = line
            if part_match:
                line_clean = line.replace(part_match.group(1), '')

            # 2. Find Price (Decimal) - High Confidence
            price_match = re.search(r'\$?(\d{1,5}\.\d{2,})', line)
            
            price_val = ''
            qty_val = ''
            
            if price_match:
                price_val = price_match.group(1)
                # Validate price is reasonable (not a phone number)
                try:
                    if float(price_val.replace(',', '')) > 50000:
                        continue  # Likely phone number or invalid
                except:
                    continue
                
                # Remove price to find qty
                line_clean = line_clean.replace(price_match.group(0), '')
                # Find Qty (remaining integer)
                qty_match = re.search(r'\b(\d+)\b', line_clean)
                if qty_match: 
                    qty_val = qty_match.group(1)
                    # Validate qty isn't a phone number
                    if len(qty_val) > 6:
                        continue
            
            else:
                # No decimal price. Look for integers.
                # Find all integers in the CLEANED line (no part number)
                nums = re.findall(r'\b\d+\b', line_clean)
                if nums:
                    # Filter out phone numbers (> 6 digits)
                    nums = [n for n in nums if len(n) <= 6]
                    if not nums:
                        continue
                    
                    # Heuristic: Last number is Price, Second to last is Qty (if exists)
                    price_val = nums[-1]
                    if len(nums) > 1:
                        qty_val = nums[-2]

            if part_match and price_val:
                quote = {
                    'vendor_name': metadata.get('vendor_name', ''),
                    'price': price_val,
                    'quantity': qty_val,
                    'lead_time': '',
                    'part_number': part_match.group(1),
                    'vendor_email': metadata.get('vendor_email', ''),
                    'source_file': filename
                }
                quotes.append(quote)
                
        return quotes

    def _extract_kv_from_text(self, text, metadata, filename):
        # Parse text as Key-Value pairs (Form-like)
        quote = {
            'vendor_name': metadata.get('vendor_name', ''),
            'price': '',
            'quantity': '',
            'lead_time': '',
            'part_number': '',
            'vendor_email': metadata.get('vendor_email', ''),
            'source_file': filename
        }
        
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if not line: continue
            
            # SKIP contact/address lines (don't extract these as product data)
            if re.match(r'^(Contact|Ph|Phone|Email|Address|Adress)\s*(no|number)?[:\-\s]', line, re.IGNORECASE):
                continue  # Skip this line entirely
            
            # Vendor Name
            m = re.search(r'Vendor\s*Name\s*[:\-\s]\s*(.+)', line, re.IGNORECASE)
            if m: 
                quote['vendor_name'] = m.group(1).strip()
                continue  # Move to next line

            # Price (look for "Price:" pattern specifically)
            m = re.search(r'(?:^|\s)Price\s*[:\-\s]\s*([0-9,\.]+)', line, re.IGNORECASE)
            if m: 
                quote['price'] = m.group(1).strip().replace(',', '')
                continue
            
            # Quantity (look for "Quantity:" pattern specifically)
            m = re.search(r'(?:^|\s)Quantity\s*[:\-\s]\s*(\d+)', line, re.IGNORECASE)
            if m: 
                quote['quantity'] = m.group(1).strip()
                continue
            
            # Part Number (look for "Part number:" pattern specifically)
            m = re.search(r'Part\s*number\s*[:\-\s]\s*([A-Z0-9\-]+)', line, re.IGNORECASE)
            if m: 
                quote['part_number'] = m.group(1).strip()
                continue

        # Only return if we found critical data
        if quote['price'] and quote['part_number']:
            return quote
        return None

