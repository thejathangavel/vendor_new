# # email_fetcher.py - UPDATED VERSION
# import pandas as pd
# from imap_tools import MailBox
# import os

# def fetch_emails_with_excel_attachments(EMAIL_HOST, EMAIL_USER, EMAIL_PASS, days_back=30):
#     """
#     Fetch emails with Excel attachments from last N days
    
#     Args:
#         EMAIL_HOST: IMAP server
#         EMAIL_USER: Email address
#         EMAIL_PASS: App password
#         days_back: Number of days to look back (default: 30)
    
#     Returns:
#         DataFrame with combined data from all Excel attachments
#     """
#     try:
#         mailbox = MailBox(EMAIL_HOST).login(EMAIL_USER, EMAIL_PASS)
#         print(f"✓ Connected to {EMAIL_USER}")
#     except Exception as e:
#         print(f"✗ Connection failed: {e}")
#         return pd.DataFrame()
    
#     all_data = []
#     processed_count = 0
    
#     try:
#         # Fetch ALL emails (no date filter in this version)
#         for msg in mailbox.fetch():
#             if msg.attachments:
#                 for att in msg.attachments:
#                     if att.filename.lower().endswith(('.xlsx', '.xls', '.csv')):
#                         print(f"Found attachment: {att.filename} from {msg.from_}")
                        
#                         # Save attachment temporarily
#                         file_path = f'temp_{att.filename}'
#                         try:
#                             with open(file_path, 'wb') as f:
#                                 f.write(att.payload)
                            
#                             # Read Excel file
#                             df = pd.read_excel(file_path, engine='openpyxl')
                            
#                             # Add metadata
#                             df['source_email'] = msg.from_
#                             df['received_date'] = msg.date.strftime('%Y-%m-%d %H:%M:%S')
#                             df['email_subject'] = msg.subject
#                             df['attachment_name'] = att.filename
                            
#                             all_data.append(df)
#                             processed_count += 1
#                             print(f"✓ Processed: {att.filename}")
                            
#                         except Exception as e:
#                             print(f"✗ Error processing {att.filename}: {e}")
#                         finally:
#                             # Clean up temp file
#                             if os.path.exists(file_path):
#                                 os.remove(file_path)
        
#         mailbox.logout()
        
#         if all_data:
#             combined_df = pd.concat(all_data, ignore_index=True)
#             print(f"\n✓ Successfully processed {processed_count} Excel files")
#             print(f"✓ Total records: {len(combined_df)}")
#             return combined_df
#         else:
#             print("\n✗ No Excel attachments found in the emails")
#             return pd.DataFrame()
            
#     except Exception as e:
#         print(f"✗ Error during email processing: {e}")
#         mailbox.logout()
#         return pd.DataFrame()
# import imaplib
# import email
# from email import policy
# import os
# from datetime import datetime, timedelta

# class EmailFetcher:
#     def __init__(self, email_address, password, imap_server="imap.gmail.com"):
#         self.email_address = email_address
#         self.password = password
#         self.imap_server = imap_server
#         self.mail = None
        
#     def connect(self):
#         """Connect to email server"""
#         try:
#             print(f"🔗 Connecting to {self.imap_server}...")
#             self.mail = imaplib.IMAP4_SSL(self.imap_server)
#             self.mail.login(self.email_address, self.password)
#             print("✅ Connected successfully!")
#             return True
#         except Exception as e:
#             print(f"❌ Connection failed: {e}")
#             return False
    
#     def fetch_emails(self, mailbox="INBOX", days_back=7, max_emails=10):
#         """Fetch recent emails from mailbox"""
#         if not self.mail:
#             if not self.connect():
#                 return []
        
#         try:
#             # Select mailbox
#             print(f"📂 Selecting mailbox: {mailbox}")
#             self.mail.select(mailbox)
            
#             # Calculate date range
#             since_date = (datetime.now() - timedelta(days=days_back)).strftime("%d-%b-%Y")
            
#             # Search for emails
#             print(f"🔍 Searching emails since {since_date}...")
#             search_criteria = f'(SINCE "{since_date}")'
#             status, messages = self.mail.search(None, search_criteria)
            
#             if status != "OK":
#                 print("❌ Search failed")
#                 return []
            
#             email_ids = messages[0].split()
#             print(f"📨 Found {len(email_ids)} emails")
            
#             # Limit number of emails to process
#             if len(email_ids) > max_emails:
#                 print(f"⚠️  Limiting to {max_emails} most recent emails")
#                 email_ids = email_ids[-max_emails:]
            
#             emails = []
#             processed_count = 0
            
#             for email_id in email_ids:
#                 try:
#                     # Fetch email
#                     status, msg_data = self.mail.fetch(email_id, "(RFC822)")
                    
#                     if status == "OK":
#                         email_bytes = msg_data[0][1]
                        
#                         # Parse email
#                         msg = email.message_from_bytes(email_bytes, policy=policy.default)
                        
#                         emails.append({
#                             'id': email_id.decode(),
#                             'bytes': email_bytes,
#                             'subject': msg.get('subject', 'No Subject'),
#                             'from': msg.get('from', 'Unknown'),
#                             'date': msg.get('date', '')
#                         })
                        
#                         processed_count += 1
#                         print(f"  ✅ Fetched email {processed_count}/{len(email_ids)}: {msg.get('subject', 'No Subject')}")
                    
#                 except Exception as e:
#                     print(f"  ⚠️ Error fetching email {email_id}: {e}")
#                     continue
            
#             print(f"\n✅ Successfully fetched {len(emails)} emails")
#             return emails
            
#         except Exception as e:
#             print(f"❌ Error fetching emails: {e}")
#             return []
    
#     def disconnect(self):
#         """Disconnect from server"""
#         if self.mail:
#             try:
#                 self.mail.close()
#                 self.mail.logout()
#                 print("✅ Disconnected from server")
#             except:
#                 pass
    
#     def fetch_unread_emails(self, mailbox="INBOX", max_emails=20):
#         """Fetch only unread emails"""
#         if not self.mail:
#             if not self.connect():
#                 return []
        
#         try:
#             self.mail.select(mailbox)
            
#             # Search for unread emails
#             status, messages = self.mail.search(None, 'UNSEEN')
            
#             if status != "OK":
#                 print("❌ Search failed")
#                 return []
            
#             email_ids = messages[0].split()
#             print(f"📨 Found {len(email_ids)} unread emails")
            
#             # Limit number
#             if len(email_ids) > max_emails:
#                 email_ids = email_ids[-max_emails:]
            
#             emails = []
#             for email_id in email_ids:
#                 try:
#                     status, msg_data = self.mail.fetch(email_id, "(RFC822)")
                    
#                     if status == "OK":
#                         email_bytes = msg_data[0][1]
#                         msg = email.message_from_bytes(email_bytes, policy=policy.default)
                        
#                         emails.append({
#                             'id': email_id.decode(),
#                             'bytes': email_bytes,
#                             'subject': msg.get('subject', 'No Subject'),
#                             'from': msg.get('from', 'Unknown'),
#                             'date': msg.get('date', '')
#                         })
                        
#                         # Mark as read (optional)
#                         # self.mail.store(email_id, '+FLAGS', '\\Seen')
                    
#                 except Exception as e:
#                     print(f"  ⚠️ Error fetching email {email_id}: {e}")
#                     continue
            
#             return emails
            
#         except Exception as e:
#             print(f"❌ Error: {e}")
#             return []

# email_fetcher_enhanced.py
import pandas as pd
from imap_tools import MailBox
import os
from excel_email_parser import parse_excel_from_email

def fetch_and_parse_excel_emails(EMAIL_HOST, EMAIL_USER, EMAIL_PASS, days_back=30):
    """
    Fetch emails and parse Excel attachments
    """
    try:
        mailbox = MailBox(EMAIL_HOST).login(EMAIL_USER, EMAIL_PASS)
        print(f"✅ Connected to {EMAIL_USER}")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return pd.DataFrame()
    
    all_data = []
    
    try:
        for msg in mailbox.fetch():
            if msg.attachments:
                for att in msg.attachments:
                    if att.filename.lower().endswith(('.xlsx', '.xls', '.csv')):
                        print(f"\n📧 Processing attachment: {att.filename}")
                        print(f"   From: {msg.from_}")
                        print(f"   Subject: {msg.subject[:50]}...")
                        
                        # Prepare email info
                        email_info = {
                            'sender': msg.from_,
                            'date': msg.date.strftime('%Y-%m-%d %H:%M:%S'),
                            'subject': msg.subject
                        }
                        
                        # Parse Excel data
                        parsed_items = parse_excel_from_email(
                            attachment_bytes=att.payload,
                            filename=att.filename,
                            email_info=email_info
                        )
                        
                        # Add to collection
                        for item in parsed_items:
                            all_data.append(item)
                        
                        print(f"   ✅ Added {len(parsed_items)} items from {att.filename}")
        
        mailbox.logout()
        
        if all_data:
            df = pd.DataFrame(all_data)
            print(f"\n🎯 Total parsed: {len(df)} items from Excel attachments")
            return df
        else:
            print("\n⚠️ No Excel data found in emails")
            return pd.DataFrame()
            
    except Exception as e:
        print(f"❌ Error: {e}")
        mailbox.logout()
        return pd.DataFrame()