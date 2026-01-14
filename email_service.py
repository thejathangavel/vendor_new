import imaplib
import email
from email.header import decode_header
import os
import tempfile
from datetime import datetime, timedelta
from parsers import ExcelParser, PdfParser, DocxParser, EmailBodyParser

class EmailService:
    def __init__(self, email_user, email_pass, db_handler=None):
        self.email_user = email_user
        self.email_pass = email_pass
        self.db_handler = db_handler
        self.parsers = {
            '.xlsx': ExcelParser(),
            '.xls': ExcelParser(),
            '.pdf': PdfParser(),
            '.docx': DocxParser()
        }
        self.body_parser = EmailBodyParser()

    def connect(self):
        try:
            # Set a timeout of 10 seconds
            import socket
            socket.setdefaulttimeout(10.0)
            
            print(f"Connecting to imap.gmail.com with user {self.email_user}...")
            self.mail = imaplib.IMAP4_SSL("imap.gmail.com")
            
            print("Logging in...")
            self.mail.login(self.email_user, self.email_pass)
            print("Login successful")
            return "OK"
        except imaplib.IMAP4.error as e:
            error_msg = f"Authentication failed: {e}"
            print(error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"Connection error: {e}"
            print(error_msg)
            return error_msg

    def fetch_and_process(self, days=7, callback=None):
        if callback: callback(10, "Connecting to Gmail...", [])
        
        connection_status = self.connect()
        if connection_status != "OK":
            if callback: callback(0, f"Error: {connection_status}", [])
            return {"error": connection_status}

        if callback: callback(20, "Searching emails...", [])
        try:
            self.mail.select("inbox")
            date_since = (datetime.now() - timedelta(days=days)).strftime("%d-%b-%Y")
            _, messages = self.mail.search(None, f'(SINCE "{date_since}")')
        except Exception as e:
            if callback: callback(0, f"Search complete: {e}", [])
            return {"error": f"Search failed: {e}"}
        
        email_ids = messages[0].split()
        total_processed = 0
        total_saved = 0
        all_quotes = []
        all_attachments_found = []
        
        print(f"Found {len(email_ids)} emails since {date_since}")
        if callback: callback(30, f"Found {len(email_ids)} emails. Starting processing...", [])

        total_emails = len(email_ids)
        
        # Process newest first
        for i, email_id in enumerate(reversed(email_ids)):
            try:
                current_quotes = [] # Quotes found in this specific email
                
                # Update progress
                current_status = f"Processing email {i+1}/{total_emails}"
                if callback and total_emails > 0:
                    percent = 30 + int((i / total_emails) * 65) # Go up to 95%
                    callback(percent, f"Downloading email {i+1}...", [])

                _, msg_data = self.mail.fetch(email_id, "(RFC822)")
                msg = email.message_from_bytes(msg_data[0][1])
                
                subject = self._decode_header(msg["Subject"])
                sender = msg.get("From")
                print(f"Processing: {subject}")
                
                if callback: callback(percent, f"Parsing {subject[:30]}...", [])
                print(f"Processing: {subject}")

                # Metadata for parsers
                metadata = {
                    'vendor_name': self._extract_vendor_name(sender),
                    'vendor_email': self._extract_email_address(sender),
                    'email_subject': subject,
                    'email_id': email_id.decode()
                }

                # 1. Parse Body
                body = self._get_email_body(msg)
                if body:
                    body_quotes = self.body_parser.parse(body, metadata)
                    if body_quotes:
                         # Tag source
                        for q in body_quotes: q['source_file'] = 'Email Body'
                        current_quotes.extend(body_quotes)

                # 2. Parse Attachments
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_maintype() == 'multipart': continue
                        
                        # Debugging: Log every part
                        content_type = part.get_content_type()
                        # print(f"DEBUG: Inspecting part {content_type}")

                        filename = part.get_filename()
                        if not filename:
                            # Try to find filename in Content-Disposition if get_filename failed
                            disp = part.get('Content-Disposition')
                            if disp and 'filename' in disp:
                                import re
                                fname_match = re.search(r'filename="?([^";]+)"?', disp)
                                if fname_match: filename = fname_match.group(1)

                        if filename:
                            # Decode filename if needed
                            if hasattr(decode_header, 'decode_header'):
                                filename = self._decode_header(filename)
                            
                            # BLACKLIST: Skip files that only contain contact information
                            blacklisted_files = ['Vendor_data.pdf', 'v_detail.pdf']
                            if filename in blacklisted_files:
                                print(f"  ⛔ Skipping blacklisted file: {filename} (contains only contact info)")
                                if callback: callback(percent, f"  ⛔ Skipped: {filename}", [])
                                continue
                            
                            print(f"  Found Attachment: {filename}")
                            all_attachments_found.append(filename)
                            
                            # Report attachment parsing
                            if callback:
                                callback(percent, f"Parsing {filename}...", [])
                                
                            ext = os.path.splitext(filename)[1].lower()
                            if ext in self.parsers:
                                try:
                                    # Create temp file
                                    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
                                        payload = part.get_payload(decode=True)
                                        if payload:
                                            tmp.write(payload)
                                            tmp_path = tmp.name
                                        else:
                                            print(f"  WARNING: Empty payload for {filename}")
                                            continue
                                    
                                    try:
                                        print(f"  Parsing content of {filename}...")
                                        att_quotes = self.parsers[ext].parse(tmp_path, metadata)
                                        print(f"  Extracted {len(att_quotes)} quotes from {filename}")
                                        
                                        for q in att_quotes:
                                            q['source_file'] = filename
                                        current_quotes.extend(att_quotes)
                                    except Exception as p_err:
                                        print(f"  Parser Error on {filename}: {p_err}")
                                        if callback:
                                            callback(percent, f"Error parsing {filename}: {p_err}", [])

                                    finally:
                                        try:
                                            os.remove(tmp_path)
                                        except:
                                            pass
                                except Exception as e:
                                    print(f"  Error handling attachment {filename}: {e}")
                            else:
                                print(f"  Skipping unsupported extension: {ext}")

                # 3. Save to DB (if enabled) - with validation
                if self.db_handler:
                    for quote in current_quotes:
                        # VALIDATION: Reject quotes with contact fields as part numbers
                        part = str(quote.get('part_number', '')).lower().strip()
                        # Only reject KNOWN contact fields, not empty strings
                        invalid_parts = ['contact', 'phone', 'ph', 'email', 'address', 'fax', 'tel']
                        
                        if part in invalid_parts:
                            print(f"  ⛔ Rejected quote from {quote.get('source_file')}: part_number='{part}' is contact field")
                            continue  # Skip this quote
                        
                        # Also reject if price looks like phone number
                        try:
                            price_val = float(str(quote.get('price', '0')).replace(',', ''))
                            if price_val > 100000:  # Likely a phone number
                                print(f"  ⛔ Rejected quote from {quote.get('source_file')}: price={price_val} too large (phone number?)")
                                continue
                        except:
                            pass
                        
                        # Save the quote
                        if self.db_handler.save_quote(quote):
                            total_saved += 1
                            print(f"  ✅ Saved quote from {quote.get('source_file')}: Part={quote.get('part_number')}, Price={quote.get('price')}")
                
                # Send incremental results back
                if callback and current_quotes:
                    callback(percent, f"Found {len(current_quotes)} quotes in email {i+1}", current_quotes)

                all_quotes.extend(current_quotes)
                total_processed += 1
                
            except Exception as e:
                print(f"Error processing email {email_id}: {e}")

        try:
            if callback: callback(98, "Closing connection...", [])
            self.mail.logout()
        except:
            pass
            
        if callback: callback(100, "Extraction complete!", [])

        return {
            "processed": total_processed,
            "saved": total_saved,
            "quotes": all_quotes,
            "attachments": all_attachments_found
        }

    def _decode_header(self, header):
        if not header: return ""
        decoded_list = decode_header(header)
        header_value = ""
        for part, encoding in decoded_list:
            if isinstance(part, bytes):
                try:
                    header_value += part.decode(encoding or "utf-8", errors="ignore")
                except:
                    header_value += part.decode("utf-8", errors="ignore")
            else:
                header_value += str(part)
        return header_value

    def _get_email_body(self, msg):
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    return part.get_payload(decode=True).decode(errors="ignore")
        else:
            return msg.get_payload(decode=True).decode(errors="ignore")
        return ""

    def _extract_vendor_name(self, sender):
        if not sender: return "Unknown"
        import re
        try:
            match = re.match(r'"?([^"<]+)"?', sender)
            return match.group(1).strip() if match else "Unknown"
        except:
            return "Unknown"

    def _extract_email_address(self, sender):
        if not sender: return ""
        import re
        try:
            match = re.search(r'<([^>]+)>', sender)
            return match.group(1) if match else sender
        except:
            return sender

