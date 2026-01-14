#!/usr/bin/env python3
"""
COMPLETE EMAIL PROCESSOR
Extracts data from BOTH email bodies AND attachments
Stores in SQLite database
"""
import imaplib
import email
import sqlite3
import os
import pandas as pd
from email.header import decode_header
from datetime import datetime, timedelta
import re
import time
import hashlib

class CompleteEmailProcessor:
    def __init__(self, db_name='vendor_quotes.db'):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Create main table for vendor quotes
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS vendor_quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor_name TEXT,
            vendor_email TEXT,
            item_name TEXT,
            quantity TEXT,
            price TEXT,
            email_subject TEXT,
            email_sender TEXT,
            sender_email TEXT,
            email_date TEXT,
            source_type TEXT,  -- 'Email Body' or 'Attachment'
            data_source TEXT,  -- 'email_body', 'attachment_excel', etc.
            attachment_name TEXT,
            email_body_preview TEXT,
            processed_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            email_hash TEXT UNIQUE  -- Prevent duplicates
        )
        ''')
        
        # Create emails table to track processed emails
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS processed_emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email_id TEXT UNIQUE,
            subject TEXT,
            sender TEXT,
            date TEXT,
            processed_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        conn.commit()
        conn.close()
        print(f"✅ Database initialized: {self.db_name}")
    
    def process_all_emails(self, EMAIL_HOST, EMAIL_USER, EMAIL_PASS, days_back=30):
        """Process ALL emails - both body and attachments"""
        all_data = []
        
        try:
            print("🔗 Connecting to email server...")
            mail = imaplib.IMAP4_SSL(EMAIL_HOST)
            mail.login(EMAIL_USER, EMAIL_PASS)
            print(f"✅ Connected to {EMAIL_USER}")
            
            mail.select('inbox')
            
            # Calculate date
            date_since = (datetime.now() - timedelta(days=days_back)).strftime("%d-%b-%Y")
            print(f"📅 Searching emails since: {date_since}")
            
            # Search emails
            search_criteria = f'(SINCE "{date_since}")'
            status, messages = mail.search(None, search_criteria)
            
            if status != 'OK':
                print("❌ No emails found")
                return all_data
            
            email_ids = messages[0].split()
            print(f"📨 Found {len(email_ids)} emails\n")
            
            print("🔄 Processing emails...")
            
            for i, email_id in enumerate(email_ids[::-1], 1):
                try:
                    status, msg_data = mail.fetch(email_id, '(RFC822)')
                    
                    if status != 'OK':
                        continue
                    
                    # Parse email
                    msg = email.message_from_bytes(msg_data[0][1])
                    
                    # Get basic email info
                    subject = self.decode_header(msg.get("Subject", "No Subject"))
                    from_header = msg.get("From", "")
                    sender_email = self.extract_email(from_header)
                    sender_name = self.extract_name(from_header)
                    date_str = msg.get("Date", "")
                    
                    print(f"\n📧 Email {i}/{len(email_ids)}: {subject[:50]}...")
                    print(f"   From: {sender_name}")
                    
                    # Create email hash to avoid duplicates
                    email_hash = hashlib.md5(f"{subject}{from_header}{date_str}".encode()).hexdigest()
                    
                    # Check if already processed
                    if self.is_email_processed(email_hash):
                        print(f"   ⏭️ Already processed, skipping...")
                        continue
                    
                    # Process email body
                    body_data = self.process_email_body(msg, subject, sender_name, sender_email, date_str)
                    
                    # Process attachments
                    attachment_data = self.process_attachments(msg, email_id, subject, sender_name, sender_email, date_str)
                    
                    # Combine all data
                    email_data = body_data + attachment_data
                    
                    if email_data:
                        # Save to database
                        self.save_to_database(email_data)
                        all_data.extend(email_data)
                        
                        # Mark email as processed
                        self.mark_email_processed(email_hash, subject, from_header, date_str)
                        
                        print(f"   ✅ Extracted {len(email_data)} records")
                    else:
                        print(f"   ⚠️ No extractable data found")
                    
                    # Brief pause
                    time.sleep(0.1)
                    
                except Exception as e:
                    print(f"   ❌ Error: {str(e)[:50]}...")
                    continue
            
            print(f"\n✅ Total extracted records: {len(all_data)}")
            mail.logout()
            
        except Exception as e:
            print(f"❌ Error: {e}")
        
        return all_data
    
    def process_email_body(self, msg, subject, sender_name, sender_email, date_str):
        """Extract data from email body"""
        data = []
        
        try:
            # Extract body text
            body_text = self.get_email_body_text(msg)
            
            if not body_text or len(body_text.strip()) < 20:
                return data
            
            # Look for vendor information
            vendors = self.extract_vendors_from_text(body_text, subject)
            
            for vendor in vendors:
                data.append({
                    'vendor_name': vendor.get('name', sender_name or 'Unknown Vendor'),
                    'vendor_email': vendor.get('email', sender_email),
                    'item_name': vendor.get('item', 'Various Items'),
                    'quantity': vendor.get('quantity', 'N/A'),
                    'price': vendor.get('price', 'N/A'),
                    'email_subject': subject,
                    'email_sender': sender_name,
                    'sender_email': sender_email,
                    'email_date': date_str,
                    'source_type': 'Email Body',
                    'data_source': 'email_body',
                    'attachment_name': '',
                    'email_body_preview': body_text[:150] + "..." if len(body_text) > 150 else body_text
                })
            
        except Exception as e:
            print(f"   ⚠️ Error processing body: {e}")
        
        return data
    
    def process_attachments(self, msg, email_id, subject, sender_name, sender_email, date_str):
        """Process all attachments in email"""
        data = []
        
        try:
            if msg.is_multipart():
                for part in msg.walk():
                    content_disposition = str(part.get("Content-Disposition"))
                    
                    if "attachment" in content_disposition:
                        filename = part.get_filename()
                        
                        if filename:
                            print(f"   📎 Attachment: {filename}")
                            
                            # Get file data
                            file_data = part.get_payload(decode=True)
                            
                            # Save temp file
                            temp_file = f"temp_{email_id}_{filename.replace(' ', '_')}"
                            with open(temp_file, 'wb') as f:
                                f.write(file_data)
                            
                            try:
                                # Process based on file type
                                file_ext = os.path.splitext(filename.lower())[1]
                                
                                if file_ext in ['.xlsx', '.xls']:
                                    attachment_data = self.process_excel_file(temp_file, subject, sender_name, sender_email, date_str, filename)
                                elif file_ext == '.csv':
                                    attachment_data = self.process_csv_file(temp_file, subject, sender_name, sender_email, date_str, filename)
                                elif file_ext == '.pdf':
                                    attachment_data = self.process_pdf_file(temp_file, subject, sender_name, sender_email, date_str, filename)
                                elif file_ext == '.txt':
                                    attachment_data = self.process_text_file(temp_file, subject, sender_name, sender_email, date_str, filename)
                                else:
                                    print(f"      ⚠️ Unsupported: {file_ext}")
                                    attachment_data = []
                                
                                if attachment_data:
                                    for record in attachment_data:
                                        record['source_type'] = 'Attachment'
                                        record['data_source'] = f'attachment_{file_ext[1:]}'
                                        record['attachment_name'] = filename
                                    data.extend(attachment_data)
                                    print(f"      ✅ Extracted {len(attachment_data)} records")
                                
                            except Exception as e:
                                print(f"      ❌ Error: {e}")
                            
                            finally:
                                # Clean up
                                if os.path.exists(temp_file):
                                    os.remove(temp_file)
            
        except Exception as e:
            print(f"   ⚠️ Error processing attachments: {e}")
        
        return data
    
    def process_excel_file(self, filepath, subject, sender_name, sender_email, date_str, filename):
        """Process Excel file"""
        try:
            df = pd.read_excel(filepath)
            records = []
            
            # Try to map columns
            for _, row in df.head(50).iterrows():  # Limit to 50 rows
                record = {
                    'vendor_name': sender_name or 'Unknown',
                    'vendor_email': sender_email,
                    'item_name': 'Various',
                    'quantity': 'N/A',
                    'price': 'N/A',
                    'email_subject': subject,
                    'email_sender': sender_name,
                    'sender_email': sender_email,
                    'email_date': date_str
                }
                
                # Try to extract data from first few columns
                for i, col in enumerate(df.columns[:4]):
                    value = row[col]
                    if pd.notna(value):
                        if i == 0:
                            record['vendor_name'] = str(value)
                        elif i == 1:
                            record['item_name'] = str(value)
                        elif i == 2:
                            record['quantity'] = str(value)
                        elif i == 3:
                            record['price'] = str(value)
                
                records.append(record)
            
            return records
            
        except Exception as e:
            print(f"      ⚠️ Excel error: {e}")
            return []
    
    def process_csv_file(self, filepath, subject, sender_name, sender_email, date_str, filename):
        """Process CSV file"""
        try:
            df = pd.read_csv(filepath)
            # Reuse Excel processing logic
            return self.process_excel_file(filepath, subject, sender_name, sender_email, date_str, filename)
        except:
            return []
    
    def process_pdf_file(self, filepath, subject, sender_name, sender_email, date_str, filename):
        """Process PDF file"""
        try:
            import PyPDF2
            text = ""
            with open(filepath, 'rb') as f:
                pdf = PyPDF2.PdfReader(f)
                for page in pdf.pages[:3]:
                    text += page.extract_text()
            
            # Extract vendors from text
            vendors = self.extract_vendors_from_text(text, subject)
            records = []
            
            for vendor in vendors:
                records.append({
                    'vendor_name': vendor.get('name', sender_name or 'Unknown'),
                    'vendor_email': sender_email,
                    'item_name': vendor.get('item', 'PDF Document'),
                    'quantity': vendor.get('quantity', 'N/A'),
                    'price': vendor.get('price', 'N/A'),
                    'email_subject': subject,
                    'email_sender': sender_name,
                    'sender_email': sender_email,
                    'email_date': date_str
                })
            
            return records
            
        except Exception as e:
            print(f"      ⚠️ PDF error: {e}")
            return []
    
    def process_text_file(self, filepath, subject, sender_name, sender_email, date_str, filename):
        """Process text file"""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
            
            vendors = self.extract_vendors_from_text(text, subject)
            records = []
            
            for vendor in vendors:
                records.append({
                    'vendor_name': vendor.get('name', sender_name or 'Unknown'),
                    'vendor_email': sender_email,
                    'item_name': vendor.get('item', 'Text Document'),
                    'quantity': vendor.get('quantity', 'N/A'),
                    'price': vendor.get('price', 'N/A'),
                    'email_subject': subject,
                    'email_sender': sender_name,
                    'sender_email': sender_email,
                    'email_date': date_str
                })
            
            return records
            
        except Exception as e:
            print(f"      ⚠️ Text error: {e}")
            return []
    
    def extract_vendors_from_text(self, text, subject):
        """Extract vendor information from text"""
        vendors = []
        
        # Simple pattern matching
        patterns = [
            re.compile(r'Vendor[:\s]+([^\n,]+)', re.IGNORECASE),
            re.compile(r'Supplier[:\s]+([^\n,]+)', re.IGNORECASE),
            re.compile(r'Company[:\s]+([^\n,]+)', re.IGNORECASE),
            re.compile(r'From[:\s]+([^\n,]+)', re.IGNORECASE),
        ]
        
        for pattern in patterns:
            matches = pattern.findall(text)
            for match in matches[:2]:  # Take first 2 matches
                if match.strip() and len(match.strip()) > 2:
                    vendors.append({
                        'name': match.strip(),
                        'email': '',
                        'item': 'Various',
                        'quantity': 'N/A',
                        'price': 'N/A'
                    })
        
        # If no vendors found, use words that look like company names
        if not vendors:
            words = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b', text)
            for word in words[:3]:
                if len(word) > 3 and word.lower() not in ['dear', 'hello', 'regards', 'sincerely']:
                    vendors.append({
                        'name': word,
                        'email': '',
                        'item': 'Various',
                        'quantity': 'N/A',
                        'price': 'N/A'
                    })
        
        return vendors
    
    def get_email_body_text(self, msg):
        """Extract clean text from email body"""
        text = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                
                if "attachment" not in content_disposition:
                    if content_type == "text/plain":
                        try:
                            data = part.get_payload(decode=True)
                            if data:
                                text += data.decode('utf-8', errors='ignore')
                        except:
                            pass
        else:
            try:
                data = msg.get_payload(decode=True)
                if data:
                    text = data.decode('utf-8', errors='ignore')
            except:
                pass
        
        # Clean text
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def decode_header(self, header):
        """Decode email header"""
        if not header:
            return ""
        
        decoded, encoding = decode_header(header)[0]
        if isinstance(decoded, bytes):
            return decoded.decode(encoding if encoding else 'utf-8', errors='ignore')
        return str(decoded)
    
    def extract_email(self, text):
        """Extract email from string"""
        if not text:
            return ""
        
        match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        return match.group(0) if match else ""
    
    def extract_name(self, text):
        """Extract name from string"""
        if not text:
            return "Unknown"
        
        # Remove email
        name = re.sub(r'<[^>]+>', '', text)
        name = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '', name)
        name = re.sub(r'["\']', '', name)
        name = name.strip()
        
        if not name:
            email = self.extract_email(text)
            if email:
                name = email.split('@')[0].replace('.', ' ').title()
        
        return name if name else "Unknown"
    
    def save_to_database(self, data):
        """Save extracted data to database"""
        if not data:
            return
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        for record in data:
            try:
                # Create unique hash for this record
                record_hash = hashlib.md5(
                    f"{record.get('vendor_name','')}{record.get('email_subject','')}{record.get('email_date','')}".encode()
                ).hexdigest()
                
                cursor.execute('''
                INSERT OR IGNORE INTO vendor_quotes 
                (vendor_name, vendor_email, item_name, quantity, price, email_subject, 
                 email_sender, sender_email, email_date, source_type, data_source, 
                 attachment_name, email_body_preview, email_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    record.get('vendor_name', ''),
                    record.get('vendor_email', ''),
                    record.get('item_name', ''),
                    record.get('quantity', ''),
                    record.get('price', ''),
                    record.get('email_subject', ''),
                    record.get('email_sender', ''),
                    record.get('sender_email', ''),
                    record.get('email_date', ''),
                    record.get('source_type', ''),
                    record.get('data_source', ''),
                    record.get('attachment_name', ''),
                    record.get('email_body_preview', ''),
                    record_hash
                ))
            except Exception as e:
                print(f"      ⚠️ Database error: {e}")
        
        conn.commit()
        conn.close()
    
    def is_email_processed(self, email_hash):
        """Check if email was already processed"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM processed_emails WHERE email_id = ?", (email_hash,))
        result = cursor.fetchone()
        
        conn.close()
        return result is not None
    
    def mark_email_processed(self, email_hash, subject, sender, date_str):
        """Mark email as processed"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT OR IGNORE INTO processed_emails (email_id, subject, sender, date)
        VALUES (?, ?, ?, ?)
        ''', (email_hash, subject[:100], sender[:100], date_str))
        
        conn.commit()
        conn.close()
    
    def get_database_stats(self):
        """Get statistics from database"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        stats = {}
        
        # Total records
        cursor.execute("SELECT COUNT(*) FROM vendor_quotes")
        stats['total_records'] = cursor.fetchone()[0]
        
        # Email count
        cursor.execute("SELECT COUNT(*) FROM processed_emails")
        stats['email_count'] = cursor.fetchone()[0]
        
        # Source breakdown
        cursor.execute("SELECT source_type, COUNT(*) FROM vendor_quotes GROUP BY source_type")
        stats['source_breakdown'] = dict(cursor.fetchall())
        
        conn.close()
        return stats