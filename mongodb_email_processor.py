#!/usr/bin/env python3
"""
MONGODB EMAIL PROCESSOR
Extracts emails and stores directly in MongoDB (not SQLite)
"""
import imaplib
import email
import os
import pandas as pd
from email.header import decode_header
from datetime import datetime, timedelta
import re
import time
import hashlib
from pymongo import MongoClient

class MongoDBEmailProcessor:
    def __init__(self):
        self.client = None
        self.db = None
        self.connect_mongodb()
    
    def connect_mongodb(self):
        """Connect to MongoDB"""
        try:
            print("🔗 Connecting to MongoDB...")
            self.client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
            self.client.admin.command('ping')
            self.db = self.client['vendor_quotes_db']
            print("✅ Connected to MongoDB")
            
            # Create collections if they don't exist
            if 'vendor_quotes' not in self.db.list_collection_names():
                self.db.create_collection('vendor_quotes')
                print("✅ Created vendor_quotes collection")
            
            if 'processed_emails' not in self.db.list_collection_names():
                self.db.create_collection('processed_emails')
                print("✅ Created processed_emails collection")
            
            # Create indexes
            self.db.vendor_quotes.create_index([("email_hash", 1)], unique=True)
            self.db.processed_emails.create_index([("email_hash", 1)], unique=True)
            
        except Exception as e:
            print(f"❌ MongoDB connection failed: {e}")
            print("\nTo start MongoDB:")
            print("1. Open Command Prompt as Administrator")
            print("2. Run: net start MongoDB")
            raise
    
    def process_all_emails(self, EMAIL_HOST, EMAIL_USER, EMAIL_PASS, days_back=7):
        """Process ALL emails and store in MongoDB"""
        all_data = []
        
        try:
            print("📧 Connecting to email server...")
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
            
            for i, email_id in enumerate(email_ids[::-1], 1):  # Newest first
                try:
                    status, msg_data = mail.fetch(email_id, '(RFC822)')
                    
                    if status != 'OK':
                        continue
                    
                    # Parse email
                    msg = email.message_from_bytes(msg_data[0][1])
                    
                    # Get email info
                    subject = self.decode_header(msg.get("Subject", "No Subject"))
                    from_header = msg.get("From", "")
                    sender_email = self.extract_email(from_header)
                    sender_name = self.extract_name(from_header)
                    date_str = msg.get("Date", "")
                    
                    print(f"\n📧 Email {i}/{len(email_ids)}: {subject[:50]}...")
                    print(f"   From: {sender_name}")
                    
                    # Create email hash
                    email_hash = hashlib.md5(f"{subject}{from_header}{date_str}".encode()).hexdigest()
                    
                    # Check if already processed
                    if self.is_email_processed(email_hash):
                        print(f"   ⏭️ Already processed, skipping...")
                        continue
                    
                    # Process email body
                    body_data = self.process_email_body(msg, subject, sender_name, sender_email, date_str)
                    
                    # Process attachments
                    attachment_data = self.process_attachments(msg, email_id, subject, sender_name, sender_email, date_str)
                    
                    # Combine data
                    email_data = body_data + attachment_data
                    
                    if email_data:
                        # Save to MongoDB
                        self.save_to_mongodb(email_data)
                        all_data.extend(email_data)
                        
                        # Mark as processed
                        self.mark_email_processed(email_hash, subject, from_header, date_str)
                        
                        print(f"   ✅ Extracted {len(email_data)} records")
                    else:
                        print(f"   ⚠️ No extractable data found")
                    
                    time.sleep(0.1)
                    
                except Exception as e:
                    print(f"   ❌ Error: {str(e)[:100]}")
                    continue
            
            print(f"\n✅ Total extracted records: {len(all_data)}")
            mail.logout()
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
        
        return all_data
    
    def process_email_body(self, msg, subject, sender_name, sender_email, date_str):
        """Extract data from email body"""
        data = []
        
        try:
            # Get body text
            body_text = self.get_email_body_text(msg)
            
            if not body_text or len(body_text.strip()) < 20:
                return data
            
            # Clean text
            body_text = re.sub(r'\s+', ' ', body_text).strip()
            
            # Look for vendor info
            email_data = self.extract_vendor_info(body_text, subject, sender_name, sender_email, date_str, 'email_body')
            
            if email_data:
                data.extend(email_data)
                print(f"   📝 Body: {len(email_data)} records")
            
        except Exception as e:
            print(f"   ⚠️ Body error: {e}")
        
        return data
    
    def process_attachments(self, msg, email_id, subject, sender_name, sender_email, date_str):
        """Process attachments"""
        data = []
        
        try:
            if msg.is_multipart():
                for part in msg.walk():
                    content_disposition = str(part.get("Content-Disposition", ""))
                    
                    if "attachment" in content_disposition.lower():
                        filename = part.get_filename()
                        
                        if filename:
                            print(f"   📎 Attachment: {filename}")
                            
                            # Get file content
                            file_data = part.get_payload(decode=True)
                            
                            # Save temp file
                            temp_file = f"temp_{email_id}_{filename.replace(' ', '_')}"
                            with open(temp_file, 'wb') as f:
                                f.write(file_data)
                            
                            try:
                                # Get file extension
                                file_ext = os.path.splitext(filename.lower())[1]
                                
                                # Extract text based on file type
                                if file_ext in ['.xlsx', '.xls']:
                                    text = self.extract_text_from_excel(temp_file)
                                elif file_ext == '.pdf':
                                    text = self.extract_text_from_pdf(temp_file)
                                elif file_ext == '.txt':
                                    with open(temp_file, 'r', encoding='utf-8', errors='ignore') as f:
                                        text = f.read()
                                else:
                                    print(f"      ⚠️ Unsupported: {file_ext}")
                                    text = ""
                                
                                if text:
                                    # Extract vendor info from attachment text
                                    attachment_data = self.extract_vendor_info(
                                        text, subject, sender_name, sender_email, date_str, 
                                        f'attachment_{file_ext[1:]}', filename
                                    )
                                    
                                    if attachment_data:
                                        data.extend(attachment_data)
                                        print(f"      ✅ Extracted {len(attachment_data)} records")
                                
                            except Exception as e:
                                print(f"      ❌ Error: {e}")
                            
                            finally:
                                # Clean up
                                if os.path.exists(temp_file):
                                    os.remove(temp_file)
            
        except Exception as e:
            print(f"   ⚠️ Attachment error: {e}")
        
        return data
    
    def extract_text_from_excel(self, filepath):
        """Extract text from Excel file"""
        try:
            df = pd.read_excel(filepath)
            return df.to_string()
        except Exception as e:
            print(f"      ⚠️ Excel error: {e}")
            return ""
    
    def extract_text_from_pdf(self, filepath):
        """Extract text from PDF"""
        try:
            import PyPDF2
            text = ""
            with open(filepath, 'rb') as f:
                pdf = PyPDF2.PdfReader(f)
                for page in pdf.pages[:3]:  # First 3 pages
                    text += page.extract_text()
            return text
        except Exception as e:
            print(f"      ⚠️ PDF error: {e}")
            return ""
    
    def extract_vendor_info(self, text, subject, sender_name, sender_email, date_str, source_type, filename=""):
        """Extract vendor information from text"""
        data = []
        
        # Clean text
        text = re.sub(r'\s+', ' ', text).strip().upper()
        
        # Look for patterns
        lines = text.split('\n')
        
        for line in lines[:50]:  # Check first 50 lines
            line = line.strip()
            
            # Look for part numbers
            part_match = re.search(r'(PART|ITEM)[\s#\-:]*([A-Z0-9\-]{3,20})', line)
            
            # Look for prices
            price_match = re.search(r'PRICE[\s:]*\$?\s*([\d,]+\.?\d*)', line)
            if not price_match:
                price_match = re.search(r'\$(\d+(?:,\d+)*(?:\.\d+)?)', line)
            
            # Look for quantities
            qty_match = re.search(r'(QUANTITY|QTY)[\s:]*(\d+(?:,\d+)*)', line)
            
            if part_match or price_match or qty_match:
                vendor_data = {
                    'vendor_name': sender_name or 'Unknown',
                    'vendor_email': sender_email,
                    'item_name': part_match.group(2) if part_match else 'Various',
                    'quantity': qty_match.group(2).replace(',', '') if qty_match else 'N/A',
                    'price': price_match.group(1).replace(',', '') if price_match else 'N/A',
                    'email_subject': subject,
                    'email_sender': sender_name,
                    'sender_email': sender_email,
                    'email_date': date_str,
                    'source_type': source_type,
                    'data_source': source_type,
                    'attachment_name': filename if filename else '',
                    'extracted_at': datetime.now().isoformat(),
                    'email_hash': hashlib.md5(f"{subject}{sender_email}{date_str}{line}".encode()).hexdigest()
                }
                
                data.append(vendor_data)
        
        # If no structured data found, create at least one record
        if not data and text:
            data.append({
                'vendor_name': sender_name or 'Unknown',
                'vendor_email': sender_email,
                'item_name': 'Various',
                'quantity': 'N/A',
                'price': 'N/A',
                'email_subject': subject,
                'email_sender': sender_name,
                'sender_email': sender_email,
                'email_date': date_str,
                'source_type': source_type,
                'data_source': source_type,
                'attachment_name': filename if filename else '',
                'extracted_at': datetime.now().isoformat(),
                'email_hash': hashlib.md5(f"{subject}{sender_email}{date_str}".encode()).hexdigest()
            })
        
        return data
    
    def get_email_body_text(self, msg):
        """Extract text from email body"""
        text = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))
                
                if "attachment" not in content_disposition.lower():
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
        
        return text
    
    def decode_header(self, header):
        """Decode email header"""
        if not header:
            return ""
        
        decoded, encoding = decode_header(header)[0]
        if isinstance(decoded, bytes):
            return decoded.decode(encoding if encoding else 'utf-8', errors='ignore')
        return str(decoded)
    
    def extract_email(self, text):
        """Extract email address"""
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
    
    def save_to_mongodb(self, data):
        """Save data to MongoDB"""
        if not data:
            return
        
        try:
            for record in data:
                # Insert or update
                self.db.vendor_quotes.update_one(
                    {'email_hash': record.get('email_hash')},
                    {'$set': record},
                    upsert=True
                )
        except Exception as e:
            print(f"   ⚠️ MongoDB save error: {e}")
    
    def is_email_processed(self, email_hash):
        """Check if email was processed"""
        try:
            result = self.db.processed_emails.find_one({'email_hash': email_hash})
            return result is not None
        except Exception as e:
            print(f"   ⚠️ MongoDB check error: {e}")
            return False
    
    def mark_email_processed(self, email_hash, subject, sender, date_str):
        """Mark email as processed"""
        try:
            self.db.processed_emails.insert_one({
                'email_hash': email_hash,
                'subject': subject[:100],
                'sender': sender[:100],
                'date': date_str,
                'processed_at': datetime.now()
            })
        except Exception as e:
            print(f"   ⚠️ MongoDB mark error: {e}")
    
    def get_database_stats(self):
        """Get statistics"""
        try:
            stats = {
                'total_records': self.db.vendor_quotes.count_documents({}),
                'email_count': self.db.processed_emails.count_documents({})
            }
            return stats
        except Exception as e:
            print(f"⚠️ Stats error: {e}")
            return None

if __name__ == "__main__":
    # Test the processor
    processor = MongoDBEmailProcessor()
    
    # Check if MongoDB is working
    print(f"\n📊 MongoDB Stats:")
    stats = processor.get_database_stats()
    if stats:
        print(f"   Total records: {stats['total_records']}")
        print(f"   Emails processed: {stats['email_count']}")
    
    print("\n✅ MongoDB Email Processor ready!")