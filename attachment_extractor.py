# attachment_extractor.py
import os
import pandas as pd
from datetime import datetime
import re
import PyPDF2
from io import BytesIO
import warnings
warnings.filterwarnings('ignore')

class AttachmentExtractor:
    def __init__(self):
        self.extracted_data = []
        
    def extract_all_attachments(self, email_messages):
        """
        Extract data from all attachments in email messages
        """
        print(f"\n📎 Processing {len(email_messages)} emails for attachments...")
        
        for email_idx, msg in enumerate(email_messages, 1):
            if msg.attachments:
                print(f"\n📧 Email {email_idx}/{len(email_messages)}: {msg.subject[:50]}...")
                print(f"   From: {msg.from_}")
                print(f"   Date: {msg.date}")
                print(f"   Attachments: {len(msg.attachments)}")
                
                for att in msg.attachments:
                    print(f"   📎 Attachment: {att.filename}")
                    
                    # Process based on file type
                    if att.filename.lower().endswith(('.xlsx', '.xls')):
                        data = self.extract_excel_data(att, msg)
                    elif att.filename.lower().endswith('.pdf'):
                        data = self.extract_pdf_data(att, msg)
                    elif att.filename.lower().endswith('.csv'):
                        data = self.extract_csv_data(att, msg)
                    else:
                        print(f"      ⚠️ Skipping unsupported file type: {att.filename}")
                        continue
                    
                    if data:
                        self.extracted_data.extend(data)
                        print(f"      ✅ Extracted {len(data)} records")
        
        return self.extracted_data
    
    def extract_excel_data(self, attachment, email_msg):
        """
        Extract data from Excel attachments
        """
        data_items = []
        temp_file = f"temp_excel_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        try:
            # Save temporary file
            with open(temp_file, 'wb') as f:
                f.write(attachment.payload)
            
            # Read Excel file
            try:
                df = pd.read_excel(temp_file, engine='openpyxl')
            except:
                try:
                    df = pd.read_excel(temp_file, engine='xlrd')
                except Exception as e:
                    print(f"      ❌ Error reading Excel: {e}")
                    return []
            
            print(f"      📊 Excel sheet: {len(df)} rows, {len(df.columns)} columns")
            
            # Process each row
            for idx, row in df.iterrows():
                item = self.parse_excel_row(row, df.columns)
                if item:
                    item.update({
                        'source': 'Excel Attachment',
                        'attachment_name': attachment.filename,
                        'email_sender': email_msg.from_,
                        'email_date': email_msg.date.strftime('%Y-%m-%d %H:%M:%S'),
                        'email_subject': email_msg.subject,
                        'extracted_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
                    data_items.append(item)
            
        except Exception as e:
            print(f"      ❌ Error processing Excel: {e}")
        finally:
            # Clean up
            if os.path.exists(temp_file):
                os.remove(temp_file)
        
        return data_items
    
    def extract_pdf_data(self, attachment, email_msg):
        """
        Extract text from PDF attachments and look for vendor data
        """
        data_items = []
        
        try:
            # Read PDF from bytes
            pdf_bytes = BytesIO(attachment.payload)
            pdf_reader = PyPDF2.PdfReader(pdf_bytes)
            
            print(f"      📄 PDF pages: {len(pdf_reader.pages)}")
            
            # Extract text from all pages
            full_text = ""
            for page_num, page in enumerate(pdf_reader.pages, 1):
                page_text = page.extract_text()
                full_text += page_text + "\n"
            
            # Look for vendor data patterns
            vendor_data = self.parse_pdf_text(full_text)
            
            for item in vendor_data:
                item.update({
                    'source': 'PDF Attachment',
                    'attachment_name': attachment.filename,
                    'email_sender': email_msg.from_,
                    'email_date': email_msg.date.strftime('%Y-%m-%d %H:%M:%S'),
                    'email_subject': email_msg.subject,
                    'extracted_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'raw_text': full_text[:500] + "..." if len(full_text) > 500 else full_text
                })
                data_items.append(item)
            
            if not vendor_data:
                print(f"      ⚠️ No structured data found in PDF")
                # Create minimal record with extracted text
                data_items.append({
                    'vendor_name': 'Unknown',
                    'part_number': '',
                    'price': '',
                    'quantity': '',
                    'lead_time': '',
                    'notes': 'PDF content extracted',
                    'source': 'PDF Attachment',
                    'attachment_name': attachment.filename,
                    'email_sender': email_msg.from_,
                    'email_date': email_msg.date.strftime('%Y-%m-%d %H:%M:%S'),
                    'email_subject': email_msg.subject,
                    'extracted_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'raw_text': full_text[:1000] + "..." if len(full_text) > 1000 else full_text
                })
            
        except Exception as e:
            print(f"      ❌ Error processing PDF: {e}")
        
        return data_items
    
    def extract_csv_data(self, attachment, email_msg):
        """
        Extract data from CSV attachments
        """
        data_items = []
        temp_file = f"temp_csv_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        try:
            # Save temporary file
            with open(temp_file, 'wb') as f:
                f.write(attachment.payload)
            
            # Read CSV file
            df = pd.read_csv(temp_file)
            
            print(f"      📊 CSV rows: {len(df)}")
            
            # Process each row
            for idx, row in df.iterrows():
                item = self.parse_excel_row(row, df.columns)
                if item:
                    item.update({
                        'source': 'CSV Attachment',
                        'attachment_name': attachment.filename,
                        'email_sender': email_msg.from_,
                        'email_date': email_msg.date.strftime('%Y-%m-%d %H:%M:%S'),
                        'email_subject': email_msg.subject,
                        'extracted_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
                    data_items.append(item)
            
        except Exception as e:
            print(f"      ❌ Error processing CSV: {e}")
        finally:
            # Clean up
            if os.path.exists(temp_file):
                os.remove(temp_file)
        
        return data_items
    
    def parse_excel_row(self, row, columns):
        """
        Parse a row from Excel/CSV and extract vendor data
        """
        # Normalize column names
        col_mapping = {}
        for col in columns:
            col_lower = str(col).lower().replace('_', ' ').strip()
            col_mapping[col_lower] = col
        
        # Look for vendor data
        item = {}
        
        # Try to find vendor name
        vendor_keys = ['vendor', 'supplier', 'company', 'vendor name', 'supplier name']
        for key in vendor_keys:
            if key in col_mapping:
                vendor_val = row[col_mapping[key]]
                if pd.notna(vendor_val) and str(vendor_val).strip():
                    item['vendor_name'] = str(vendor_val).strip()
                    break
        
        # Try to find part number
        part_keys = ['part', 'item', 'product', 'part no', 'part number', 'item no']
        for key in part_keys:
            if key in col_mapping:
                part_val = row[col_mapping[key]]
                if pd.notna(part_val) and str(part_val).strip():
                    item['part_number'] = str(part_val).strip()
                    break
        
        # Try to find price
        price_keys = ['price', 'cost', 'unit price', 'rate', 'amount']
        for key in price_keys:
            if key in col_mapping:
                price_val = row[col_mapping[key]]
                if pd.notna(price_val):
                    item['price'] = str(price_val).strip()
                    break
        
        # Try to find quantity
        qty_keys = ['quantity', 'qty', 'amount', 'count']
        for key in qty_keys:
            if key in col_mapping:
                qty_val = row[col_mapping[key]]
                if pd.notna(qty_val):
                    item['quantity'] = str(qty_val).strip()
                    break
        
        # Try to find lead time
        lead_keys = ['lead time', 'delivery', 'duration', 'days']
        for key in lead_keys:
            if key in col_mapping:
                lead_val = row[col_mapping[key]]
                if pd.notna(lead_val):
                    item['lead_time'] = str(lead_val).strip()
                    break
        
        # Only return if we found at least vendor name
        if 'vendor_name' in item:
            return item
        
        return None
    
    def parse_pdf_text(self, text):
        """
        Parse PDF text to find vendor data patterns
        """
        items = []
        
        # Common patterns for vendor data in PDFs
        patterns = [
            r'Vendor[:\s]+([A-Za-z\s]+)(?:Part[:\s]+([A-Za-z0-9\-]+))?(?:Price[:\s]+([$\d.,]+))?(?:Quantity[:\s]+([\d,]+))?',
            r'Supplier[:\s]+([A-Za-z\s]+)(?:Item[:\s]+([A-Za-z0-9\-]+))?(?:Cost[:\s]+([$\d.,]+))?(?:Qty[:\s]+([\d,]+))?',
            r'Quotation\s+for\s+([A-Za-z\s]+)(?:Part\s+No[:\s]+([A-Za-z0-9\-]+))?(?:Unit\s+Price[:\s]+([$\d.,]+))?',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                item = {}
                if match.group(1):
                    item['vendor_name'] = match.group(1).strip()
                if match.group(2):
                    item['part_number'] = match.group(2).strip()
                if match.group(3):
                    item['price'] = match.group(3).strip()
                if match.group(4):
                    item['quantity'] = match.group(4).strip()
                
                if item:
                    items.append(item)
        
        return items