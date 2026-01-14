# #!/usr/bin/env python3
# """
# ENHANCED VENDOR QUOTE EXTRACTOR - INCLUDES EXCEL ATTACHMENTS
# Improved parsing with NUMBER as part number
# """
# import imaplib
# import email
# import os
# import pandas as pd
# from email.header import decode_header
# from datetime import datetime, timedelta
# import re
# import tempfile
# import PyPDF2
# from io import BytesIO
# import warnings
# warnings.filterwarnings('ignore')

# print("=" * 70)
# print("ENHANCED VENDOR QUOTE EXTRACTOR WITH EXCEL SUPPORT")
# print("=" * 70)

# # === CONFIGURATION ===
# EMAIL_HOST = 'imap.gmail.com'
# EMAIL_USER = 'calbuy2@gmail.com'
# EMAIL_PASS = 'wefnapphffwcfuyo'
# DAYS_TO_SEARCH = 7

# class SimplePDF:
#     """Simple PDF generator without fpdf2 conflicts"""
#     def __init__(self):
#         self.lines = []
#         self.width = 80
        
#     def add_title(self, title):
#         self.lines.append("=" * self.width)
#         self.lines.append(title.center(self.width))
#         self.lines.append("=" * self.width)
#         self.lines.append("")
        
#     def add_line(self, text):
#         self.lines.append(text)
        
#     def add_table(self, headers, data):
#         col_widths = [len(str(h)) for h in headers]
#         for row in data:
#             for i, cell in enumerate(row):
#                 col_widths[i] = max(col_widths[i], len(str(cell)))
        
#         separator = "+"
#         for w in col_widths:
#             separator += "-" * (w + 2) + "+"
        
#         self.lines.append(separator)
#         header_row = "|"
#         for i, h in enumerate(headers):
#             header_row += f" {str(h).ljust(col_widths[i])} |"
#         self.lines.append(header_row)
#         self.lines.append(separator)
        
#         for row in data:
#             data_row = "|"
#             for i, cell in enumerate(row):
#                 data_row += f" {str(cell).ljust(col_widths[i])} |"
#             self.lines.append(data_row)
#         self.lines.append(separator)
#         self.lines.append("")
        
#     def save(self, filename):
#         with open(filename, 'w', encoding='utf-8') as f:
#             f.write("\n".join(self.lines))
#         print(f"✅ PDF report saved: {filename}")

# def extract_text_from_pdf(pdf_bytes):
#     try:
#         text = ""
#         with BytesIO(pdf_bytes) as pdf_file:
#             pdf_reader = PyPDF2.PdfReader(pdf_file)
#             for page in pdf_reader.pages[:5]:
#                 page_text = page.extract_text()
#                 if page_text:
#                     text += page_text + "\n"
#         return text.strip()
#     except Exception as e:
#         return f"[PDF Error: {str(e)}]"

# def extract_excel_data_enhanced(excel_bytes, filename):
#     """ENHANCED Excel parser that handles NUMBER as part number"""
#     try:
#         with tempfile.NamedTemporaryFile(suffix=os.path.splitext(filename)[1], delete=False) as tmp:
#             tmp.write(excel_bytes)
#             temp_path = tmp.name
        
#         try:
#             if filename.lower().endswith('.xlsx'):
#                 df = pd.read_excel(temp_path, engine='openpyxl', dtype=str)
#             elif filename.lower().endswith('.xls'):
#                 df = pd.read_excel(temp_path, engine='xlrd', dtype=str)
#             elif filename.lower().endswith('.csv'):
#                 df = pd.read_csv(temp_path, dtype=str)
#             else:
#                 return []
            
#             all_quotes = []
            
#             # Clean column names
#             df.columns = [str(col).strip() for col in df.columns]
            
#             print(f"      📊 Excel columns found: {list(df.columns)}")
            
#             # Process each row
#             for idx, row in df.iterrows():
#                 row_quotes = {}
                
#                 # Look for VENDOR/SUPPLIER info
#                 vendor_found = False
#                 for col in df.columns:
#                     col_lower = str(col).lower()
#                     value = str(row[col]) if pd.notna(row[col]) else ""
                    
#                     # VENDOR NAME DETECTION
#                     if not vendor_found:
#                         vendor_words = ['vendor', 'supplier', 'company', 'manufacturer', 'seller', 'provider']
#                         if any(word in col_lower for word in vendor_words):
#                             if value and len(value.strip()) > 1:
#                                 row_quotes['vendor'] = value.strip()
#                                 vendor_found = True
                
#                 # If no vendor found in specific columns, check all columns for company names
#                 if not vendor_found:
#                     for col in df.columns:
#                         value = str(row[col]) if pd.notna(row[col]) else ""
#                         if value and len(value) > 3:
#                             # Check if it looks like a company name (not a number, not email)
#                             if not re.match(r'^\d+$', value) and '@' not in value:
#                                 row_quotes['vendor'] = value[:50]
#                                 break
                
#                 # PART NUMBER DETECTION (INCLUDES "NUMBER")
#                 part_found = False
#                 for col in df.columns:
#                     col_lower = str(col).lower()
#                     value = str(row[col]) if pd.notna(row[col]) else ""
                    
#                     part_keywords = [
#                         'part', 'item', 'sku', 'model', 'code', 
#                         'number', 'no', '#', 'reference', 'ref'
#                     ]
                    
#                     if any(word in col_lower for word in part_keywords):
#                         if value and len(value.strip()) > 1:
#                             # Clean the part number
#                             clean_value = re.sub(r'[^\w\-\.]', '', value.strip())
#                             if len(clean_value) >= 2:
#                                 row_quotes['part'] = clean_value
#                                 part_found = True
#                                 break
                
#                 # QUANTITY DETECTION
#                 for col in df.columns:
#                     col_lower = str(col).lower()
#                     value = str(row[col]) if pd.notna(row[col]) else ""
                    
#                     qty_words = ['quantity', 'qty', 'amount', 'units', 'pieces', 'pcs']
#                     if any(word in col_lower for word in qty_words):
#                         # Extract numbers
#                         qty_match = re.search(r'(\d+(?:,\d+)*)', value.replace(',', ''))
#                         if qty_match:
#                             row_quotes['quantity'] = qty_match.group(1)
#                             break
                
#                 # PRICE DETECTION
#                 for col in df.columns:
#                     col_lower = str(col).lower()
#                     value = str(row[col]) if pd.notna(row[col]) else ""
                    
#                     price_words = ['price', 'cost', 'rate', 'amount', 'total', 'unit price', 'unit cost']
#                     if any(word in col_lower for word in price_words):
#                         # Extract price value
#                         price_match = re.search(r'[\$]?\s*(\d+(?:,\d+)*(?:\.\d+)?)', value)
#                         if price_match:
#                             price_val = price_match.group(1).replace(',', '')
#                             try:
#                                 if float(price_val) > 0:
#                                     row_quotes['price'] = price_val
#                                     break
#                             except:
#                                 pass
                
#                 # LEAD TIME DETECTION
#                 for col in df.columns:
#                     col_lower = str(col).lower()
#                     value = str(row[col]) if pd.notna(row[col]) else ""
                    
#                     lead_words = ['lead', 'delivery', 'time', 'days', 'weeks']
#                     if any(word in col_lower for word in lead_words):
#                         lead_match = re.search(r'(\d+)', value)
#                         if lead_match:
#                             row_quotes['lead_time'] = lead_match.group(1)
#                             break
                
#                 # If we found any data in this row, add it
#                 if row_quotes:
#                     # Add filename for tracking
#                     row_quotes['source_file'] = filename
#                     row_quotes['excel_row'] = idx + 1
#                     all_quotes.append(row_quotes)
            
#             print(f"      ✅ Found {len(all_quotes)} data rows in Excel")
#             return all_quotes
            
#         finally:
#             if os.path.exists(temp_path):
#                 os.unlink(temp_path)
#     except Exception as e:
#         print(f"      ❌ Excel Error: {str(e)[:100]}")
#         return []

# def get_attachment_content(attachment_part, filename, vendor_name="", email_subject=""):
#     """Get content from any attachment - ENHANCED for Excel"""
#     try:
#         file_bytes = attachment_part.get_payload(decode=True)
#         file_ext = os.path.splitext(filename.lower())[1]
        
#         if file_ext == '.pdf':
#             return extract_text_from_pdf(file_bytes), []
        
#         elif file_ext in ['.xlsx', '.xls', '.csv']:
#             print(f"      📊 Processing Excel attachment: {filename}")
#             excel_data = extract_excel_data_enhanced(file_bytes, filename)
            
#             # Create readable summary
#             summary = f"=== EXCEL FILE: {filename} ===\n"
#             if excel_data:
#                 for i, data in enumerate(excel_data[:5]):  # First 5 rows
#                     summary += f"Row {i+1}: "
#                     for key, value in data.items():
#                         if key not in ['source_file', 'excel_row']:
#                             summary += f"{key}: {value} | "
#                     summary += "\n"
#                 if len(excel_data) > 5:
#                     summary += f"... and {len(excel_data) - 5} more rows\n"
#             else:
#                 summary += "No structured data found in Excel columns\n"
            
#             return summary, excel_data
        
#         elif file_ext in ['.txt', '.doc', '.docx', '.rtf']:
#             try:
#                 text = file_bytes.decode('utf-8', errors='ignore')
#             except:
#                 text = file_bytes.decode('latin-1', errors='ignore')
#             return text[:5000], []  # Return as text
        
#         else:
#             return f"[Unsupported file type: {filename}]", []
#     except Exception as e:
#         return f"[Attachment Error: {str(e)}]", []

# def extract_vendor_name(from_header):
#     """Extract vendor name from email header"""
#     # Remove email
#     name = re.sub(r'<[^>]+>', '', from_header)
#     name = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '', name)
#     name = re.sub(r'["\']', '', name)
#     name = name.strip()
    
#     if not name:
#         email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', from_header)
#         if email_match:
#             username = email_match.group(0).split('@')[0]
#             name = username.replace('.', ' ').title()
    
#     return name if name else "Unknown Vendor"

# def extract_quote_data(text, source="email", filename=""):
#     """Extract quote data from text - ENHANCED for NUMBER"""
#     data = {
#         'part_number': '',
#         'quantity': '',
#         'price': '',
#         'lead_time': '',
#         'source': source,
#         'source_detail': filename
#     }
    
#     if not text:
#         return data
    
#     text_upper = str(text).upper()
    
#     # ENHANCED PART NUMBER EXTRACTION (INCLUDES "NUMBER")
#     part_patterns = [
#         r'(?:PART|ITEM|MODEL|SKU|REF|NUMBER|NO\.?|#)[\s\-#:]*([A-Z0-9\-\.]{3,30})',
#         r'([A-Z]{2,4}[\-\s]?\d{3,8}[A-Z]?)',
#         r'(?:PN|P\/N|PART\s*#)[\s:]*([A-Z0-9\-]{4,20})',
#         r'NUMBER[\s:]*([A-Z0-9\-]{3,20})',  # Specific for NUMBER
#         r'ITEM\s*NUMBER[\s:]*([A-Z0-9\-]{3,20})',
#     ]
    
#     for pattern in part_patterns:
#         matches = re.findall(pattern, text_upper)
#         if matches:
#             for match in matches:
#                 if isinstance(match, tuple):
#                     part = match[0]
#                 else:
#                     part = match
                
#                 part = re.sub(r'[^\w\-\.]', '', part)
#                 if len(part) >= 3:
#                     data['part_number'] = part
#                     break
#             if data['part_number']:
#                 break
    
#     # QUANTITY
#     qty_patterns = [
#         r'QUANTITY[\s:]*(\d+(?:,\d+)*)',
#         r'QTY[\s:]*(\d+(?:,\d+)*)',
#         r'(\d+(?:,\d+)*)\s*(?:PCS|PIECES|UNITS|SETS|EA)',
#         r'ORDER\s*QTY[\s:]*(\d+(?:,\d+)*)',
#     ]
    
#     for pattern in qty_patterns:
#         match = re.search(pattern, text_upper)
#         if match:
#             data['quantity'] = match.group(1).replace(',', '')
#             break
    
#     # PRICE
#     price_patterns = [
#         r'PRICE[\s:]*[\$]?\s*([\d,]+\.?\d*)',
#         r'COST[\s:]*[\$]?\s*([\d,]+\.?\d*)',
#         r'[\$](\d+(?:,\d+)*(?:\.\d+)?)',
#         r'UNIT\s*PRICE[\s:]*[\$]?\s*([\d,]+\.?\d*)',
#         r'TOTAL[\s:]*[\$]?\s*([\d,]+\.?\d*)',
#     ]
    
#     for pattern in price_patterns:
#         match = re.search(pattern, text_upper)
#         if match:
#             data['price'] = match.group(1).replace(',', '')
#             break
    
#     # LEAD TIME
#     lead_patterns = [
#         r'LEAD[\s]*TIME[\s:]*(\d+)',
#         r'DELIVERY[\s:]*(\d+)',
#         r'(\d+)\s*(?:DAYS|WEEKS)',
#         r'SHIP\s*TIME[\s:]*(\d+)',
#     ]
    
#     for pattern in lead_patterns:
#         match = re.search(pattern, text_upper)
#         if match:
#             data['lead_time'] = match.group(1)
#             break
    
#     return data

# def process_single_email(msg):
#     """Process single email - ENHANCED for Excel attachments"""
#     quotes = []
#     attachment_data = []
    
#     try:
#         # Get email info
#         subject_header = msg.get("Subject", "")
#         if subject_header:
#             subject, encoding = decode_header(subject_header)[0]
#             if isinstance(subject, bytes):
#                 subject = subject.decode(encoding if encoding else 'utf-8', errors='ignore')
#         else:
#             subject = "No Subject"
        
#         subject = subject.strip()
        
#         # Get vendor name
#         from_header = msg.get("From", "")
#         vendor_name = extract_vendor_name(from_header)
        
#         email_date = msg.get("Date", "")
        
#         print(f"\n📧 {subject[:60]}...")
#         print(f"   Vendor: {vendor_name}")
        
#         # Collect all text
#         all_text = ""
#         body_text = ""
        
#         # Get email body
#         if msg.is_multipart():
#             for part in msg.walk():
#                 content_type = part.get_content_type()
#                 content_disposition = str(part.get("Content-Disposition", ""))
                
#                 if "attachment" not in content_disposition.lower():
#                     if content_type == "text/plain":
#                         try:
#                             body_data = part.get_payload(decode=True)
#                             if body_data:
#                                 body_text += body_data.decode('utf-8', errors='ignore')
#                         except:
#                             pass
#         else:
#             try:
#                 body_data = msg.get_payload(decode=True)
#                 if body_data:
#                     body_text = body_data.decode('utf-8', errors='ignore')
#             except:
#                 pass
        
#         body_text = re.sub(r'\s+', ' ', body_text).strip()
        
#         if body_text:
#             all_text += "=== EMAIL BODY ===\n"
#             all_text += body_text + "\n\n"
        
#         # Process attachments
#         attachment_count = 0
#         if msg.is_multipart():
#             for part in msg.walk():
#                 content_disposition = str(part.get("Content-Disposition", ""))
                
#                 if "attachment" in content_disposition.lower():
#                     filename = part.get_filename()
                    
#                     if filename:
#                         attachment_count += 1
#                         print(f"   📎 Processing: {filename}")
                        
#                         # Get content from attachment
#                         attachment_content, excel_quotes = get_attachment_content(
#                             part, filename, vendor_name, subject
#                         )
                        
#                         # Store attachment data
#                         if attachment_content and len(str(attachment_content)) > 50:
#                             attachment_data.append({
#                                 'filename': filename,
#                                 'content': str(attachment_content)[:1000],
#                                 'vendor': vendor_name,
#                                 'email_subject': subject
#                             })
                        
#                         # Process Excel data
#                         if excel_quotes:
#                             print(f"      ✅ Found {len(excel_quotes)} data rows in Excel")
#                             for excel_quote in excel_quotes:
#                                 quote = {
#                                     'vendor_name': excel_quote.get('vendor', vendor_name),
#                                     'part_number': excel_quote.get('part', ''),
#                                     'quantity': excel_quote.get('quantity', ''),
#                                     'price': excel_quote.get('price', ''),
#                                     'lead_time': excel_quote.get('lead_time', ''),
#                                     'email_subject': subject[:100],
#                                     'email_date': email_date[:30],
#                                     'source': f"excel_attachment: {filename[:30]}",
#                                     'source_detail': f"Row {excel_quote.get('excel_row', '')}",
#                                     'attachments_count': attachment_count,
#                                     'attachment_name': filename,
#                                     'extracted_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
#                                 }
#                                 quotes.append(quote)
                        
#                         if attachment_content:
#                             all_text += f"\n=== ATTACHMENT: {filename} ===\n"
#                             all_text += str(attachment_content)[:2000] + "\n\n"
        
#         # Extract from email body
#         if body_text:
#             body_quote = extract_quote_data(body_text, "email_body", "")
#             if any([body_quote['part_number'], body_quote['quantity'], body_quote['price'], body_quote['lead_time']]):
#                 quote = {
#                     'vendor_name': vendor_name,
#                     'part_number': body_quote['part_number'],
#                     'quantity': body_quote['quantity'],
#                     'price': body_quote['price'],
#                     'lead_time': body_quote['lead_time'],
#                     'email_subject': subject[:100],
#                     'email_date': email_date[:30],
#                     'source': 'email_body',
#                     'source_detail': '',
#                     'attachments_count': attachment_count,
#                     'extracted_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
#                 }
#                 quotes.append(quote)
        
#         # Also extract from combined text (catch-all)
#         combined_quote = extract_quote_data(all_text, "combined", "")
#         if combined_quote['part_number'] or combined_quote['price']:
#             # Check if this is different from what we already have
#             existing_parts = [q.get('part_number', '') for q in quotes]
#             if combined_quote['part_number'] not in existing_parts:
#                 quote = {
#                     'vendor_name': vendor_name,
#                     'part_number': combined_quote['part_number'],
#                     'quantity': combined_quote['quantity'],
#                     'price': combined_quote['price'],
#                     'lead_time': combined_quote['lead_time'],
#                     'email_subject': subject[:100],
#                     'email_date': email_date[:30],
#                     'source': 'combined_extraction',
#                     'source_detail': '',
#                     'attachments_count': attachment_count,
#                     'extracted_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
#                 }
#                 quotes.append(quote)
        
#         if quotes:
#             print(f"   ✅ Found {len(quotes)} quote(s)")
#             for quote in quotes[:3]:
#                 source = quote.get('source', 'unknown')
#                 part = quote.get('part_number', 'N/A')
#                 price = quote.get('price', 'N/A')
#                 qty = quote.get('quantity', 'N/A')
#                 vendor = quote.get('vendor_name', 'N/A')[:20]
#                 print(f"      • [{source[:15]}] {vendor}: {part} | Qty: {qty} | ${price}")
        
#         return quotes, attachment_data
        
#     except Exception as e:
#         print(f"   ❌ Error: {str(e)[:100]}...")
#         import traceback
#         traceback.print_exc()
#         return [], []

# def fetch_emails_and_extract_quotes():
#     """Main function to fetch emails"""
#     all_quotes = []
#     all_attachments = []
    
#     try:
#         print("\n🔗 Connecting to Gmail...")
#         mail = imaplib.IMAP4_SSL(EMAIL_HOST)
#         mail.login(EMAIL_USER, EMAIL_PASS)
#         print(f"✅ Connected to {EMAIL_USER}")
        
#         mail.select('inbox')
        
#         date_since = (datetime.now() - timedelta(days=DAYS_TO_SEARCH)).strftime("%d-%b-%Y")
#         print(f"📅 Searching emails since: {date_since}")
        
#         # Search for emails with attachments
#         search_criteria = f'(SINCE "{date_since}")'
#         status, messages = mail.search(None, search_criteria)
        
#         if status != 'OK':
#             print("❌ No emails found")
#             return all_quotes, all_attachments
        
#         email_ids = messages[0].split()
#         print(f"📨 Found {len(email_ids)} emails\n")
        
#         print("🔍 Extracting vendor quotes from emails and attachments...")
        
#         for i, email_id in enumerate(email_ids[::-1], 1):
#             try:
#                 status, msg_data = mail.fetch(email_id, '(RFC822)')
                
#                 if status != 'OK':
#                     continue
                
#                 msg = email.message_from_bytes(msg_data[0][1])
                
#                 # Check if email has attachments
#                 has_attachments = False
#                 if msg.is_multipart():
#                     for part in msg.walk():
#                         if part.get_content_disposition() == 'attachment':
#                             has_attachments = True
#                             break
                
#                 print(f"\n[{i}/{len(email_ids)}] ", end="")
                
#                 # Process email
#                 email_quotes, email_attachments = process_single_email(msg)
                
#                 if email_quotes:
#                     all_quotes.extend(email_quotes)
#                     all_attachments.extend(email_attachments)
                
#             except Exception as e:
#                 print(f"   ❌ Error processing email {i}: {str(e)[:50]}")
#                 continue
        
#         mail.logout()
#         print(f"\n✅ Total quotes extracted: {len(all_quotes)}")
#         print(f"✅ Total attachments processed: {len(all_attachments)}")
        
#         # Remove duplicates
#         unique_quotes = []
#         seen = set()
#         for quote in all_quotes:
#             key = (quote.get('vendor_name', ''), quote.get('part_number', ''), quote.get('price', ''))
#             if key not in seen:
#                 seen.add(key)
#                 unique_quotes.append(quote)
        
#         print(f"✅ Unique quotes after deduplication: {len(unique_quotes)}")
        
#         return unique_quotes, all_attachments
        
#     except Exception as e:
#         print(f"❌ Connection Error: {e}")
#         return [], []

# def generate_excel_report(quotes, attachments):
#     """Generate Excel report"""
#     if not quotes:
#         print("❌ No quotes to create Excel report")
#         return None
    
#     try:
#         print("\n📊 Creating Excel report...")
        
#         # Create DataFrame
#         df = pd.DataFrame(quotes)
        
#         # Reorder columns for better presentation
#         column_order = [
#             'vendor_name', 'part_number', 'quantity', 'price', 'lead_time',
#             'source', 'source_detail', 'email_subject', 'attachment_name',
#             'attachments_count', 'email_date', 'extracted_date'
#         ]
        
#         # Select only columns that exist
#         existing_columns = [col for col in column_order if col in df.columns]
#         other_columns = [col for col in df.columns if col not in column_order]
#         final_columns = existing_columns + other_columns
        
#         table_df = df[final_columns].copy()
        
#         # Rename columns
#         rename_map = {
#             'vendor_name': 'Vendor',
#             'part_number': 'Part Number',
#             'quantity': 'Quantity',
#             'price': 'Price',
#             'lead_time': 'Lead Time (Days)',
#             'source': 'Data Source',
#             'source_detail': 'Source Details',
#             'email_subject': 'Email Subject',
#             'attachment_name': 'Attachment Name',
#             'attachments_count': 'Attachment Count',
#             'email_date': 'Email Date',
#             'extracted_date': 'Extracted Date'
#         }
        
#         table_df = table_df.rename(columns={k: v for k, v in rename_map.items() if k in table_df.columns})
        
#         # Format price and quantity
#         if 'Price' in table_df.columns:
#             def format_price(p):
#                 try:
#                     if pd.notna(p) and str(p).strip():
#                         price_val = str(p).replace(',', '').strip()
#                         if price_val:
#                             return f"${float(price_val):,.2f}"
#                 except:
#                     pass
#                 return str(p) if pd.notna(p) else ""
#             table_df['Price'] = table_df['Price'].apply(format_price)
        
#         if 'Quantity' in table_df.columns:
#             def format_qty(q):
#                 try:
#                     if pd.notna(q) and str(q).strip():
#                         qty_val = str(q).replace(',', '').strip()
#                         if qty_val:
#                             return f"{int(float(qty_val)):,}"
#                 except:
#                     pass
#                 return str(q) if pd.notna(q) else ""
#             table_df['Quantity'] = table_df['Quantity'].apply(format_qty)
        
#         # Create reports directory
#         os.makedirs('reports', exist_ok=True)
        
#         # Generate filename
#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         excel_file = f"reports/vendor_quotes_{timestamp}.xlsx"
        
#         # Save to Excel with multiple sheets
#         with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
#             # Sheet 1: Main Summary
#             summary_df = table_df[['Vendor', 'Part Number', 'Quantity', 'Price', 'Lead Time (Days)', 'Data Source']].copy()
#             summary_df.to_excel(writer, sheet_name='Vendor Quotes', index=False)
            
#             # Sheet 2: All Details
#             table_df.to_excel(writer, sheet_name='All Details', index=False)
            
#             # Sheet 3: By Source
#             if 'Data Source' in table_df.columns:
#                 source_summary = table_df['Data Source'].value_counts().reset_index()
#                 source_summary.columns = ['Data Source', 'Count']
#                 source_summary.to_excel(writer, sheet_name='By Source', index=False)
            
#             # Sheet 4: Attachments
#             if attachments:
#                 att_data = []
#                 for att in attachments:
#                     att_data.append({
#                         'Vendor': att.get('vendor', ''),
#                         'Email Subject': att.get('email_subject', '')[:50],
#                         'Filename': att.get('filename', ''),
#                         'Type': os.path.splitext(att.get('filename', ''))[1],
#                         'Preview': att.get('content', '')[:200]
#                     })
#                 att_df = pd.DataFrame(att_data)
#                 att_df.to_excel(writer, sheet_name='Attachments', index=False)
            
#             # Format the main sheet
#             workbook = writer.book
#             worksheet = writer.sheets['Vendor Quotes']
            
#             # Auto-adjust column widths
#             for column in worksheet.columns:
#                 max_length = 0
#                 column_letter = column[0].column_letter
#                 for cell in column:
#                     try:
#                         if len(str(cell.value)) > max_length:
#                             max_length = len(str(cell.value))
#                     except:
#                         pass
#                 adjusted_width = min(max_length + 2, 40)
#                 worksheet.column_dimensions[column_letter].width = adjusted_width
        
#         print(f"✅ Excel report saved: {excel_file}")
#         print(f"   Sheets: Vendor Quotes, All Details, By Source, Attachments")
        
#         # Display summary
#         print("\n📋 EXTRACTED DATA SUMMARY:")
#         print("=" * 120)
#         summary_columns = ['Vendor', 'Part Number', 'Quantity', 'Price', 'Data Source']
#         display_cols = [col for col in summary_columns if col in summary_df.columns]
#         print(summary_df[display_cols].to_string(index=False))
#         print("=" * 120)
        
#         # Show statistics
#         print("\n📊 STATISTICS:")
#         print(f"   • Total quotes: {len(quotes)}")
#         print(f"   • Unique vendors: {len(table_df['Vendor'].unique())}")
#         print(f"   • From email body: {(summary_df['Data Source'] == 'email_body').sum()}")
#         print(f"   • From Excel attachments: {(summary_df['Data Source'].str.contains('excel')).sum()}")
#         print(f"   • From PDF attachments: {(summary_df['Data Source'].str.contains('pdf')).sum()}")
#         print(f"   • From other attachments: {(summary_df['Data Source'].str.contains('attachment') & ~summary_df['Data Source'].str.contains('excel')).sum()}")
        
#         return excel_file
        
#     except Exception as e:
#         print(f"❌ Excel Error: {e}")
#         import traceback
#         traceback.print_exc()
#         return None

# def generate_pdf_report(quotes, attachments):
#     """Generate PDF report"""
#     if not quotes:
#         print("❌ No quotes to create PDF report")
#         return None
    
#     try:
#         print("\n📄 Creating PDF report...")
        
#         pdf = SimplePDF()
        
#         # Title
#         pdf.add_title("VENDOR QUOTES EXTRACTION REPORT")
#         pdf.add_line(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
#         pdf.add_line(f"Source Email: {EMAIL_USER}")
#         pdf.add_line(f"Date Range: Last {DAYS_TO_SEARCH} days")
#         pdf.add_line(f"Total Quotes: {len(quotes)}")
#         pdf.add_line(f"Total Attachments: {len(attachments)}")
#         pdf.add_line("")
        
#         # Summary Table
#         pdf.add_title("QUOTE SUMMARY")
        
#         # Group by source
#         sources = {}
#         for quote in quotes:
#             source = quote.get('source', 'unknown')
#             if 'excel' in source.lower():
#                 source_type = 'Excel Files'
#             elif 'pdf' in source.lower():
#                 source_type = 'PDF Files'
#             elif 'email_body' in source:
#                 source_type = 'Email Body'
#             elif 'attachment' in source.lower():
#                 source_type = 'Other Attachments'
#             else:
#                 source_type = 'Other'
            
#             sources[source_type] = sources.get(source_type, 0) + 1
        
#         pdf.add_line("Data Source Breakdown:")
#         for source_type, count in sources.items():
#             pdf.add_line(f"  • {source_type}: {count}")
#         pdf.add_line("")
        
#         # Main Table
#         pdf.add_title("VENDOR QUOTES")
        
#         headers = ['Vendor', 'Part No', 'Qty', 'Price', 'Source']
#         table_data = []
        
#         for quote in quotes[:50]:  # First 50 quotes
#             source = quote.get('source', '')
#             if 'excel' in source.lower():
#                 source_short = 'Excel'
#             elif 'email_body' in source:
#                 source_short = 'Email'
#             else:
#                 source_short = source[:10]
            
#             row = [
#                 quote.get('vendor_name', '')[:20],
#                 quote.get('part_number', '')[:15],
#                 quote.get('quantity', '') or '',
#                 f"${quote.get('price', '')}" if quote.get('price') else '',
#                 source_short
#             ]
#             table_data.append(row)
        
#         pdf.add_table(headers, table_data)
        
#         if len(quotes) > 50:
#             pdf.add_line(f"... and {len(quotes) - 50} more quotes")
        
#         # Attachment Info
#         if attachments:
#             pdf.add_title("ATTACHMENT DETAILS")
            
#             # Count by type
#             file_types = {}
#             for att in attachments:
#                 filename = att.get('filename', '')
#                 ext = os.path.splitext(filename)[1].lower()
#                 file_types[ext] = file_types.get(ext, 0) + 1
            
#             pdf.add_line("Attachment Types:")
#             for ext, count in file_types.items():
#                 if ext:
#                     pdf.add_line(f"  {ext}: {count} files")
            
#             # Sample attachments
#             pdf.add_line("\nSample Attachments (first 10):")
#             for i, att in enumerate(attachments[:10]):
#                 pdf.add_line(f"{i+1}. {att.get('filename', '')}")
#                 pdf.add_line(f"   Vendor: {att.get('vendor', '')}")
#                 pdf.add_line(f"   Email: {att.get('email_subject', '')[:50]}")
#                 pdf.add_line("")
        
#         # Save PDF
#         os.makedirs('reports', exist_ok=True)
#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         pdf_file = f"reports/vendor_quotes_report_{timestamp}.pdf"
#         pdf.save(pdf_file)
        
#         print(f"✅ PDF report saved: {pdf_file}")
#         return pdf_file
        
#     except Exception as e:
#         print(f"❌ PDF Error: {e}")
#         return None

# def main():
#     """Main function"""
#     print("\n🚀 Starting Enhanced Vendor Quote Extraction...")
#     print("📧 Reading emails AND attachments (Excel, PDF, etc)...")
    
#     # Check packages
#     try:
#         import pandas
#         import PyPDF2
#         import openpyxl
#     except ImportError as e:
#         print(f"❌ Missing package: {e}")
#         print("\n📦 Install required packages:")
#         print("   pip install pandas PyPDF2 openpyxl xlrd")
#         return
    
#     # Fetch emails
#     quotes, attachments = fetch_emails_and_extract_quotes()
    
#     if quotes:
#         # Generate reports
#         excel_file = generate_excel_report(quotes, attachments)
#         pdf_file = generate_pdf_report(quotes, attachments)
        
#         print("\n" + "=" * 70)
#         print("✅ PROCESS COMPLETE")
#         print("=" * 70)
        
#         if excel_file:
#             print(f"📊 Excel Report: {os.path.abspath(excel_file)}")
#             print("   Contains: Vendor quotes + Excel data + All details")
        
#         if pdf_file:
#             print(f"📄 PDF Report: {os.path.abspath(pdf_file)}")
        
#         # Show sample data
#         print(f"\n📝 SAMPLE DATA FROM EXCEL ATTACHMENTS:")
#         excel_quotes = [q for q in quotes if 'excel' in q.get('source', '').lower()]
#         for i, quote in enumerate(excel_quotes[:3]):
#             print(f"\nExcel Quote {i+1}:")
#             print(f"  Vendor: {quote.get('vendor_name', 'N/A')}")
#             print(f"  Part: {quote.get('part_number', 'N/A')}")
#             print(f"  Qty: {quote.get('quantity', 'N/A')}")
#             print(f"  Price: ${quote.get('price', 'N/A')}")
#             print(f"  Source: {quote.get('source', 'N/A')}")
#             print(f"  File: {quote.get('attachment_name', 'N/A')}")
        
#     else:
#         print("\n❌ No vendor quotes found")
#         print("\n💡 Tips for better results:")
#         print("   1. Make sure emails have vendor names in sender field")
#         print("   2. Excel attachments should have columns like:")
#         print("      - 'Vendor', 'Supplier', 'Company'")
#         print("      - 'Part', 'Item', 'Number', 'SKU'")
#         print("      - 'Quantity', 'Qty', 'Amount'")
#         print("      - 'Price', 'Cost', 'Rate'")
#         print("   3. Look for keywords like 'Quote', 'Price', 'Part' in emails")

# if __name__ == "__main__":
#     main()
    

#!/usr/bin/env python3
"""
FIXED VENDOR QUOTE EXTRACTOR - REAL PDF + CORRECT PART NUMBER EXTRACTION
"""
import imaplib
import email
import os
import pandas as pd
from email.header import decode_header
from datetime import datetime, timedelta
import re
import tempfile
import PyPDF2
from io import BytesIO
import warnings
import json
from datetime import datetime
warnings.filterwarnings('ignore')

# Import reportlab for REAL PDF generation
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    REPORTLAB_AVAILABLE = True
except ImportError:
    print("⚠️  Install reportlab for proper PDF generation: pip install reportlab")
    REPORTLAB_AVAILABLE = False

print("=" * 70)
print("VENDOR QUOTE EXTRACTOR - REAL PDF + CORRECT DATA EXTRACTION")
print("=" * 70)

# === CONFIGURATION ===
EMAIL_HOST = 'imap.gmail.com'
EMAIL_USER = 'calbuy2@gmail.com'
EMAIL_PASS = 'wefnapphffwcfuyo'
DAYS_TO_SEARCH = 7

def generate_real_pdf(quotes, attachments, filename):
    """Generate REAL PDF using reportlab"""
    if not REPORTLAB_AVAILABLE:
        print("❌ ReportLab not installed. Installing...")
        print("   pip install reportlab")
        return None
    
    try:
        print(f"📄 Creating REAL PDF: {filename}")
        
        doc = SimpleDocTemplate(
            filename,
            pagesize=letter,
            rightMargin=72, leftMargin=72,
            topMargin=72, bottomMargin=72
        )
        
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            alignment=1
        )
        story.append(Paragraph("VENDOR QUOTES EXTRACTION REPORT", title_style))
        story.append(Spacer(1, 12))
        
        # Header info
        header_style = ParagraphStyle(
            'Header',
            parent=styles['Normal'],
            fontSize=10
        )
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", header_style))
        story.append(Paragraph(f"Source Email: {EMAIL_USER}", header_style))
        story.append(Paragraph(f"Date Range: Last {DAYS_TO_SEARCH} days", header_style))
        story.append(Paragraph(f"Total Quotes: {len(quotes)}", header_style))
        story.append(Paragraph(f"Total Attachments: {len(attachments)}", header_style))
        story.append(Spacer(1, 20))
        
        # Statistics
        story.append(Paragraph("EXTRACTION STATISTICS", styles['Heading2']))
        
        # Count by source
        sources = {}
        for quote in quotes:
            source = quote.get('source', 'unknown')
            if 'excel' in source.lower():
                source_type = 'Excel Files'
            elif 'pdf' in source.lower():
                source_type = 'PDF Files'
            elif 'email_body' in source:
                source_type = 'Email Body'
            elif 'attachment' in source.lower():
                source_type = 'Other Attachments'
            else:
                source_type = 'Other'
            sources[source_type] = sources.get(source_type, 0) + 1
        
        stats_text = "<br/>".join([f"• {source_type}: {count}" for source_type, count in sources.items()])
        story.append(Paragraph(stats_text, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Main table
        story.append(Paragraph("EXTRACTED QUOTES", styles['Heading2']))
        
        # Prepare table data
        table_data = []
        headers = ['Vendor', 'Part Number', 'Quantity', 'Price', 'Source']
        table_data.append(headers)
        
        for quote in quotes[:100]:  # First 100 quotes
            vendor = quote.get('vendor_name', '')[:25]
            part = quote.get('part_number', '')[:20]
            qty = quote.get('quantity', '') or 'N/A'
            price = quote.get('price', '')
            price_display = f"${price}" if price else 'N/A'
            
            source = quote.get('source', '')
            if 'excel' in source.lower():
                source_short = 'Excel'
            elif 'email_body' in source:
                source_short = 'Email'
            elif 'attachment' in source:
                source_short = 'Attachment'
            else:
                source_short = source[:15]
            
            table_data.append([vendor, part, qty, price_display, source_short])
        
        # Create table
        table = Table(table_data, colWidths=[2*inch, 1.5*inch, 0.8*inch, 0.8*inch, 1.2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        story.append(table)
        
        if len(quotes) > 100:
            story.append(Paragraph(f"... and {len(quotes) - 100} more quotes", styles['Normal']))
        
        story.append(Spacer(1, 20))
        
        # Attachment info
        if attachments:
            story.append(Paragraph("ATTACHMENT INFORMATION", styles['Heading2']))
            
            att_data = []
            att_headers = ['Filename', 'Type', 'Vendor', 'Email']
            att_data.append(att_headers)
            
            for att in attachments[:20]:  # First 20 attachments
                filename = att.get('filename', '')[:30]
                file_ext = os.path.splitext(filename)[1]
                vendor = att.get('vendor', '')[:20]
                email_subj = att.get('email_subject', '')[:30]
                
                att_data.append([filename, file_ext, vendor, email_subj])
            
            att_table = Table(att_data, colWidths=[2*inch, 0.8*inch, 1.2*inch, 2*inch])
            att_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ]))
            
            story.append(att_table)
        
        # Build PDF
        doc.build(story)
        print(f"✅ REAL PDF saved: {filename}")
        return filename
        
    except Exception as e:
        print(f"❌ PDF generation error: {e}")
        return None

def extract_text_from_pdf(pdf_bytes):
    try:
        text = ""
        with BytesIO(pdf_bytes) as pdf_file:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            for page in pdf_reader.pages[:5]:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    except Exception as e:
        return f"[PDF Error: {str(e)}]"

def extract_excel_data_fixed(excel_bytes, filename):
    """FIXED Excel parser - better part number detection"""
    try:
        with tempfile.NamedTemporaryFile(suffix=os.path.splitext(filename)[1], delete=False) as tmp:
            tmp.write(excel_bytes)
            temp_path = tmp.name
        
        try:
            if filename.lower().endswith('.xlsx'):
                df = pd.read_excel(temp_path, engine='openpyxl', dtype=str)
            elif filename.lower().endswith('.xls'):
                df = pd.read_excel(temp_path, engine='xlrd', dtype=str)
            elif filename.lower().endswith('.csv'):
                df = pd.read_csv(temp_path, dtype=str)
            else:
                return []
            
            all_quotes = []
            df.columns = [str(col).strip() for col in df.columns]
            
            print(f"      📊 Excel columns: {list(df.columns)}")
            
            for idx, row in df.iterrows():
                row_quotes = {}
                
                # VENDOR - look in any column
                vendor_candidates = []
                for col in df.columns:
                    value = str(row[col]) if pd.notna(row[col]) else ""
                    if value and len(value.strip()) > 2:
                        # Check if it looks like a vendor name (not numeric, not email)
                        if not re.match(r'^\d+$', value) and '@' not in value:
                            col_lower = str(col).lower()
                            vendor_words = ['vendor', 'supplier', 'company', 'manufacturer']
                            if any(word in col_lower for word in vendor_words):
                                row_quotes['vendor'] = value.strip()
                                break
                            else:
                                vendor_candidates.append(value.strip())
                
                if 'vendor' not in row_quotes and vendor_candidates:
                    row_quotes['vendor'] = vendor_candidates[0]
                
                # FIXED PART NUMBER EXTRACTION
                part_found = False
                for col in df.columns:
                    value = str(row[col]) if pd.notna(row[col]) else ""
                    col_lower = str(col).lower()
                    
                    # Check if column name suggests it's a part number
                    part_keywords = ['part', 'item', 'sku', 'model', 'code', 'number', 'no', '#', 'ref']
                    is_part_column = any(keyword in col_lower for keyword in part_keywords)
                    
                    if is_part_column and value:
                        # Clean the value - this is the FIX
                        clean_value = str(value).strip()
                        
                        # Remove unwanted prefixes like "NUMBER:" or "PART:"
                        clean_value = re.sub(r'^(NUMBER|PART|ITEM|NO|#)[\s:]*', '', clean_value, flags=re.IGNORECASE)
                        clean_value = re.sub(r'[^\w\-\.]', '', clean_value)
                        
                        if len(clean_value) >= 2:
                            row_quotes['part'] = clean_value
                            part_found = True
                            break
                
                # If no part found in marked columns, look for part-like patterns
                if not part_found:
                    for col in df.columns:
                        value = str(row[col]) if pd.notna(row[col]) else ""
                        if value:
                            # Look for patterns like ABC-123, 123-456, AB123, etc.
                            part_patterns = [
                                r'([A-Z]{2,4}[\-\s]?\d{3,8}[A-Z]?)',
                                r'(\d{3,6}[\-\s]?[A-Z]{1,3})',
                                r'([A-Z0-9]{5,12})',
                            ]
                            for pattern in part_patterns:
                                match = re.search(pattern, value.upper())
                                if match:
                                    row_quotes['part'] = match.group(1)
                                    part_found = True
                                    break
                        if part_found:
                            break
                
                # QUANTITY
                for col in df.columns:
                    col_lower = str(col).lower()
                    value = str(row[col]) if pd.notna(row[col]) else ""
                    
                    qty_words = ['quantity', 'qty', 'amount', 'units', 'pieces']
                    if any(word in col_lower for word in qty_words):
                        qty_match = re.search(r'(\d+(?:,\d+)*)', value.replace(',', ''))
                        if qty_match:
                            row_quotes['quantity'] = qty_match.group(1)
                            break
                
                # PRICE
                for col in df.columns:
                    col_lower = str(col).lower()
                    value = str(row[col]) if pd.notna(row[col]) else ""
                    
                    price_words = ['price', 'cost', 'rate', 'amount', 'total', 'unit']
                    if any(word in col_lower for word in price_words):
                        price_match = re.search(r'[\$]?\s*(\d+(?:,\d+)*(?:\.\d+)?)', value)
                        if price_match:
                            price_val = price_match.group(1).replace(',', '')
                            try:
                                if float(price_val) > 0:
                                    row_quotes['price'] = price_val
                                    break
                            except:
                                pass
                
                # If we found any data, add it
                if row_quotes:
                    row_quotes['source_file'] = filename
                    row_quotes['excel_row'] = idx + 1
                    all_quotes.append(row_quotes)
            
            print(f"      ✅ Found {len(all_quotes)} data rows")
            return all_quotes
            
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    except Exception as e:
        print(f"      ❌ Excel Error: {str(e)[:100]}")
        return []

def get_attachment_content(attachment_part, filename, vendor_name="", email_subject=""):
    try:
        file_bytes = attachment_part.get_payload(decode=True)
        file_ext = os.path.splitext(filename.lower())[1]
        
        if file_ext == '.pdf':
            return extract_text_from_pdf(file_bytes), []
        
        elif file_ext in ['.xlsx', '.xls', '.csv']:
            print(f"      📊 Processing Excel: {filename}")
            excel_data = extract_excel_data_fixed(file_bytes, filename)
            
            summary = f"=== EXCEL: {filename} ===\n"
            if excel_data:
                for i, data in enumerate(excel_data[:5]):
                    summary += f"Row {i+1}: "
                    for key, value in data.items():
                        if key not in ['source_file', 'excel_row']:
                            summary += f"{key}: {value} | "
                    summary += "\n"
                if len(excel_data) > 5:
                    summary += f"... +{len(excel_data) - 5} more rows\n"
            else:
                summary += "No structured data found\n"
            
            return summary, excel_data
        
        elif file_ext in ['.txt', '.doc', '.docx']:
            try:
                text = file_bytes.decode('utf-8', errors='ignore')
            except:
                text = file_bytes.decode('latin-1', errors='ignore')
            return text[:5000], []
        
        else:
            return f"[Unsupported: {filename}]", []
    except Exception as e:
        return f"[Error: {str(e)}]", []

def extract_vendor_name(from_header):
    name = re.sub(r'<[^>]+>', '', from_header)
    name = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '', name)
    name = re.sub(r'["\']', '', name)
    name = name.strip()
    
    if not name:
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', from_header)
        if email_match:
            username = email_match.group(0).split('@')[0]
            name = username.replace('.', ' ').title()
    
    return name if name else "Unknown Vendor"

def extract_quote_data_fixed(text, source="email", filename=""):
    """FIXED part number extraction - doesn't catch "NUMBER" as part number"""
    data = {
        'part_number': '',
        'quantity': '',
        'price': '',
        'lead_time': '',
        'source': source,
        'source_detail': filename
    }
    
    if not text:
        return data
    
    text_upper = str(text).upper()
    
    # FIXED: Better part number patterns that don't catch "NUMBER" as value
    part_patterns = [
        # Pattern for "NUMBER: ABC-123" or "PART NO: XYZ-456"
        r'(?:PART\s*(?:NO|#|NUMBER)?|ITEM\s*(?:NO|#|NUMBER)?|NUMBER|NO|#)[\s:]*([A-Z0-9\-\.]{3,30})',
        # Pattern for common part number formats
        r'\b([A-Z]{2,4}[\-\s]?\d{3,8}[A-Z]?)\b',
        r'\b(\d{3,6}[\-\s]?[A-Z]{1,3})\b',
        r'\b([A-Z0-9]{5,12})\b',
        # Look for patterns after keywords
        r'(?:PN|P/N|PART\s*#)[\s:]*([A-Z0-9\-]{4,20})',
    ]
    
    for pattern in part_patterns:
        matches = re.findall(pattern, text_upper)
        if matches:
            for match in matches:
                if isinstance(match, tuple):
                    part = match[0]
                else:
                    part = match
                
                # Clean and validate
                part = re.sub(r'[^\w\-\.]', '', part)
                # Make sure it's not just "NUMBER" or other keywords
                if len(part) >= 3 and part not in ['NUMBER', 'NO', 'PART', 'ITEM']:
                    data['part_number'] = part
                    break
            if data['part_number']:
                break
    
    # Also look for standalone part numbers
    if not data['part_number']:
        # Look for patterns like ABC-123 anywhere in text
        standalone_patterns = [
            r'\b([A-Z]{2,4}\-\d{3,6})\b',
            r'\b(\d{3,6}\-[A-Z]{2,3})\b',
            r'\b([A-Z]\d{4,6})\b',
        ]
        
        for pattern in standalone_patterns:
            match = re.search(pattern, text_upper)
            if match:
                data['part_number'] = match.group(1)
                break
    
    # QUANTITY
    qty_patterns = [
        r'QUANTITY[\s:]*(\d+(?:,\d+)*)',
        r'QTY[\s:]*(\d+(?:,\d+)*)',
        r'(\d+(?:,\d+)*)\s*(?:PCS|PIECES|UNITS)',
    ]
    
    for pattern in qty_patterns:
        match = re.search(pattern, text_upper)
        if match:
            data['quantity'] = match.group(1).replace(',', '')
            break
    
    # PRICE
    price_patterns = [
        r'PRICE[\s:]*[\$]?\s*([\d,]+\.?\d*)',
        r'COST[\s:]*[\$]?\s*([\d,]+\.?\d*)',
        r'[\$](\d+(?:,\d+)*(?:\.\d+)?)',
        r'UNIT\s*PRICE[\s:]*[\$]?\s*([\d,]+\.?\d*)',
    ]
    
    for pattern in price_patterns:
        match = re.search(pattern, text_upper)
        if match:
            data['price'] = match.group(1).replace(',', '')
            break
    
    # LEAD TIME
    lead_patterns = [
        r'LEAD[\s]*TIME[\s:]*(\d+)',
        r'DELIVERY[\s:]*(\d+)',
        r'(\d+)\s*(?:DAYS|WEEKS)',
    ]
    
    for pattern in lead_patterns:
        match = re.search(pattern, text_upper)
        if match:
            data['lead_time'] = match.group(1)
            break
    
    return data

def process_single_email(msg):
    quotes = []
    attachment_data = []
    
    try:
        # Get email info
        subject_header = msg.get("Subject", "")
        if subject_header:
            subject, encoding = decode_header(subject_header)[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding if encoding else 'utf-8', errors='ignore')
        else:
            subject = "No Subject"
        
        subject = subject.strip()
        
        from_header = msg.get("From", "")
        vendor_name = extract_vendor_name(from_header)
        email_date = msg.get("Date", "")
        
        print(f"\n📧 {subject[:60]}...")
        print(f"   Vendor: {vendor_name}")
        
        # Get email body
        all_text = ""
        body_text = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))
                
                if "attachment" not in content_disposition.lower():
                    if content_type == "text/plain":
                        try:
                            body_data = part.get_payload(decode=True)
                            if body_data:
                                body_text += body_data.decode('utf-8', errors='ignore')
                        except:
                            pass
        else:
            try:
                body_data = msg.get_payload(decode=True)
                if body_data:
                    body_text = body_data.decode('utf-8', errors='ignore')
            except:
                pass
        
        body_text = re.sub(r'\s+', ' ', body_text).strip()
        
        if body_text:
            all_text += "=== EMAIL BODY ===\n"
            all_text += body_text + "\n\n"
        
        # Process attachments
        attachment_count = 0
        if msg.is_multipart():
            for part in msg.walk():
                content_disposition = str(part.get("Content-Disposition", ""))
                
                if "attachment" in content_disposition.lower():
                    filename = part.get_filename()
                    
                    if filename:
                        attachment_count += 1
                        print(f"   📎 {filename}")
                        
                        attachment_content, excel_quotes = get_attachment_content(
                            part, filename, vendor_name, subject
                        )
                        
                        if attachment_content and len(str(attachment_content)) > 50:
                            attachment_data.append({
                                'filename': filename,
                                'content': str(attachment_content)[:800],
                                'vendor': vendor_name,
                                'email_subject': subject
                            })
                        
                        # Process Excel data
                        if excel_quotes:
                            print(f"      ✅ Found {len(excel_quotes)} Excel rows")
                            for excel_quote in excel_quotes:
                                quote = {
                                    'vendor_name': excel_quote.get('vendor', vendor_name),
                                    'part_number': excel_quote.get('part', ''),
                                    'quantity': excel_quote.get('quantity', ''),
                                    'price': excel_quote.get('price', ''),
                                    'lead_time': excel_quote.get('lead_time', ''),
                                    'email_subject': subject[:100],
                                    'email_date': email_date[:30],
                                    'source': f"excel: {filename[:25]}",
                                    'source_detail': f"Row {excel_quote.get('excel_row', '')}",
                                    'attachments_count': attachment_count,
                                    'attachment_name': filename,
                                    'extracted_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                                }
                                quotes.append(quote)
                        
                        if attachment_content:
                            all_text += f"\n=== ATTACHMENT: {filename} ===\n"
                            all_text += str(attachment_content)[:1500] + "\n\n"
        
        # Extract from email body with FIXED function
        if body_text:
            body_quote = extract_quote_data_fixed(body_text, "email_body", "")
            if any([body_quote['part_number'], body_quote['quantity'], body_quote['price']]):
                quote = {
                    'vendor_name': vendor_name,
                    'part_number': body_quote['part_number'],
                    'quantity': body_quote['quantity'],
                    'price': body_quote['price'],
                    'lead_time': body_quote['lead_time'],
                    'email_subject': subject[:100],
                    'email_date': email_date[:30],
                    'source': 'email_body',
                    'source_detail': '',
                    'attachments_count': attachment_count,
                    'extracted_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                quotes.append(quote)
        
        # Also extract from combined text
        combined_quote = extract_quote_data_fixed(all_text, "combined", "")
        if combined_quote['part_number'] or combined_quote['price']:
            existing_parts = [q.get('part_number', '') for q in quotes]
            if combined_quote['part_number'] not in existing_parts:
                quote = {
                    'vendor_name': vendor_name,
                    'part_number': combined_quote['part_number'],
                    'quantity': combined_quote['quantity'],
                    'price': combined_quote['price'],
                    'lead_time': combined_quote['lead_time'],
                    'email_subject': subject[:100],
                    'email_date': email_date[:30],
                    'source': 'combined',
                    'source_detail': '',
                    'attachments_count': attachment_count,
                    'extracted_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                quotes.append(quote)
        
        if quotes:
            print(f"   ✅ {len(quotes)} quote(s)")
            for quote in quotes[:2]:
                part = quote.get('part_number', 'N/A')
                price = quote.get('price', 'N/A')
                source = quote.get('source', '')[15:]
                print(f"      • {part} | ${price} | [{source}]")
        
        return quotes, attachment_data
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)[:100]}")
        return [], []

def fetch_emails_and_extract_quotes():
    all_quotes = []
    all_attachments = []
    
    try:
        print("\n🔗 Connecting to Gmail...")
        mail = imaplib.IMAP4_SSL(EMAIL_HOST)
        mail.login(EMAIL_USER, EMAIL_PASS)
        print(f"✅ Connected to {EMAIL_USER}")
        
        mail.select('inbox')
        
        date_since = (datetime.now() - timedelta(days=DAYS_TO_SEARCH)).strftime("%d-%b-%Y")
        print(f"📅 Searching emails since: {date_since}")
        
        status, messages = mail.search(None, f'(SINCE "{date_since}")')
        
        if status != 'OK':
            print("❌ No emails found")
            return all_quotes, all_attachments
        
        email_ids = messages[0].split()
        print(f"📨 Found {len(email_ids)} emails\n")
        
        print("🔍 Processing emails and attachments...")
        
        for i, email_id in enumerate(email_ids[::-1], 1):
            try:
                status, msg_data = mail.fetch(email_id, '(RFC822)')
                
                if status != 'OK':
                    continue
                
                msg = email.message_from_bytes(msg_data[0][1])
                
                print(f"\n[{i}/{len(email_ids)}] ", end="")
                
                email_quotes, email_attachments = process_single_email(msg)
                
                if email_quotes:
                    all_quotes.extend(email_quotes)
                    all_attachments.extend(email_attachments)
                
            except Exception as e:
                print(f"   ❌ Error: {str(e)[:50]}")
                continue
        
        mail.logout()
        print(f"\n✅ Total quotes: {len(all_quotes)}")
        print(f"✅ Total attachments: {len(all_attachments)}")
        
        # Remove duplicates
        unique_quotes = []
        seen = set()
        for quote in all_quotes:
            key = (quote.get('vendor_name', ''), quote.get('part_number', ''), quote.get('price', ''))
            if key not in seen:
                seen.add(key)
                unique_quotes.append(quote)
        
        print(f"✅ Unique quotes: {len(unique_quotes)}")
        
        return unique_quotes, all_attachments
        
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        return [], []

def generate_excel_report(quotes, attachments):
    if not quotes:
        print("❌ No quotes to create Excel report")
        return None
    
    try:
        print("\n📊 Creating Excel report...")
        
        df = pd.DataFrame(quotes)
        
        # Reorder columns
        column_order = [
            'vendor_name', 'part_number', 'quantity', 'price', 'lead_time',
            'source', 'email_subject', 'attachment_name', 'extracted_date'
        ]
        
        existing_columns = [col for col in column_order if col in df.columns]
        other_columns = [col for col in df.columns if col not in column_order]
        final_columns = existing_columns + other_columns
        
        table_df = df[final_columns].copy()
        
        # Rename
        rename_map = {
            'vendor_name': 'Vendor',
            'part_number': 'Part Number',
            'quantity': 'Quantity',
            'price': 'Price',
            'lead_time': 'Lead Time',
            'source': 'Source',
            'email_subject': 'Email Subject',
            'attachment_name': 'Attachment',
            'extracted_date': 'Extracted Date'
        }
        
        table_df = table_df.rename(columns={k: v for k, v in rename_map.items() if k in table_df.columns})
        
        # Format
        if 'Price' in table_df.columns:
            def format_price(p):
                try:
                    if pd.notna(p) and str(p).strip():
                        price_val = str(p).replace(',', '').strip()
                        if price_val:
                            return f"${float(price_val):,.2f}"
                except:
                    pass
                return str(p) if pd.notna(p) else ""
            table_df['Price'] = table_df['Price'].apply(format_price)
        
        if 'Quantity' in table_df.columns:
            table_df['Quantity'] = table_df['Quantity'].fillna('').astype(str)
        
        # Save
        os.makedirs('reports', exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_file = f"reports/vendor_quotes_{timestamp}.xlsx"
        
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            # Main sheet
            main_cols = ['Vendor', 'Part Number', 'Quantity', 'Price', 'Source']
            display_cols = [col for col in main_cols if col in table_df.columns]
            table_df[display_cols].to_excel(writer, sheet_name='Quotes', index=False)
            
            # All data
            table_df.to_excel(writer, sheet_name='All Data', index=False)
            
            # Stats
            if 'Source' in table_df.columns:
                stats = table_df['Source'].value_counts().reset_index()
                stats.columns = ['Source', 'Count']
                stats.to_excel(writer, sheet_name='Statistics', index=False)
            
            # Format
            workbook = writer.book
            worksheet = writer.sheets['Quotes']
            
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 40)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"✅ Excel saved: {excel_file}")
        
        # Show summary
        print("\n📋 EXTRACTED DATA:")
        print("=" * 90)
        print(table_df[display_cols].to_string(index=False))
        print("=" * 90)
        
        # Show examples of different part numbers
        print("\n🔍 PART NUMBER EXAMPLES FOUND:")
        part_numbers = table_df['Part Number'].dropna().unique()
        for i, part in enumerate(part_numbers[:10]):
            if part and part != '':
                print(f"  {i+1}. {part}")
        
        return excel_file
        
    except Exception as e:
        print(f"❌ Excel Error: {e}")
        return None

def main():
    print("\n🚀 Starting Vendor Quote Extraction...")
    print("📧 Reading emails AND attachments...")
    
    # Check packages
    try:
        import pandas
        import PyPDF2
        import openpyxl
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("\n📦 Install: pip install pandas PyPDF2 openpyxl xlrd reportlab")
        return
    
    if not REPORTLAB_AVAILABLE:
        print("\n⚠️  Install reportlab for proper PDFs:")
        print("   pip install reportlab")
        print("   (Will create Excel only for now)")
    
    # Fetch emails
    quotes, attachments = fetch_emails_and_extract_quotes()
    
    if quotes:
        # Generate Excel
        excel_file = generate_excel_report(quotes, attachments)
        
        # Generate REAL PDF if reportlab is available
        if REPORTLAB_AVAILABLE:
            os.makedirs('reports', exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            pdf_file = f"reports/vendor_quotes_report_{timestamp}.pdf"
            pdf_file = generate_real_pdf(quotes, attachments, pdf_file)
        else:
            pdf_file = None
        
        print("\n" + "=" * 70)
        print("✅ PROCESS COMPLETE")
        print("=" * 70)
        
        if excel_file:
            print(f"📊 Excel Report: {os.path.abspath(excel_file)}")
            print("   Open with: Excel, LibreOffice, or Google Sheets")
        
        if pdf_file:
            print(f"📄 PDF Report: {os.path.abspath(pdf_file)}")
            print("   Open with: Adobe Reader, Chrome, or any PDF viewer")
        
        # Show what was found
        print(f"\n📊 WHAT WAS EXTRACTED:")
        print(f"   • Total unique quotes: {len(quotes)}")
        
        # Count by source
        sources = {}
        for quote in quotes:
            source = quote.get('source', 'unknown')
            sources[source] = sources.get(source, 0) + 1
        
        for source, count in sources.items():
            print(f"   • From {source}: {count}")
        
        # Show sample of actual part numbers found
        print(f"\n🔤 ACTUAL PART NUMBERS FOUND:")
        sample_parts = []
        for quote in quotes:
            part = quote.get('part_number', '')
            if part and part not in sample_parts and len(part) > 2:
                sample_parts.append(part)
                if len(sample_parts) >= 5:
                    break
        
        for i, part in enumerate(sample_parts):
            print(f"   {i+1}. {part}")
        
        if not sample_parts:
            print("   No part numbers found. Check email content.")
        
    else:
        print("\n❌ No quotes found")
        print("\n💡 To test with sample data:")
        print("   1. Send yourself an email with subject 'Quote for parts'")
        print("   2. Include in body: 'Part: ABC-123, Quantity: 100, Price: $25.50'")
        print("   3. Or attach an Excel with columns: Vendor, Number, Quantity, Price")
        print("   4. Run the script again")

    # Save quotes to JSON for frontend
    save_quotes_to_json(quotes)

    return quotes

def save_quotes_to_json(quotes, filename="parsed_quotes.json"):
    """Save parsed quotes to JSON file for frontend"""
    if quotes is None:
        quotes = []
    data = {
        "timestamp": datetime.now().isoformat(),
        "total_quotes": len(quotes),
        "quotes": []
    }
    
    # Format quotes for frontend
    for quote in quotes:
        # Adjust these fields based on your actual quote structure
        formatted_quote = {
            "vendor": quote.get('vendor_name', quote.get('vendor', quote.get('Vendor', 'Unknown'))),
            "part_number": quote.get('part_number', quote.get('part', quote.get('Part Number', 'N/A'))),
            "quantity": str(quote.get('quantity', quote.get('Quantity', ''))),
            "unit_price": quote.get('price', quote.get('unit_price', quote.get('Price', quote.get('Unit Price', '')))),
            "source": quote.get('source', quote.get('Source', 'unknown'))
        }

        # Format price as currency if not already
        if formatted_quote["unit_price"] and not formatted_quote["unit_price"].startswith('$'):
            try:
                price_num = float(str(formatted_quote["unit_price"]).replace(',', ''))
                formatted_quote["unit_price"] = f"${price_num:,.2f}"
            except:
                pass

        data["quotes"].append(formatted_quote)

    # Save to JSON file
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Real data saved to {filename}")
    print(f"📊 Total quotes: {len(data['quotes'])}")

    return filename

if __name__ == "__main__":
    quotes = main()

