"""
Check which emails from Theja Thangavel are in the mailbox
"""
import imaplib
import email
from email.header import decode_header
from dotenv import load_dotenv
import os

load_dotenv()

EMAIL_ADDRESS = os.getenv('EMAIL_ADDRESS')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD')

print("=" * 80)
print("CHECKING EMAILS FROM THEJA THANGAVEL")
print("=" * 80)

# Connect to Gmail
mail = imaplib.IMAP4_SSL('imap.gmail.com')
mail.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
mail.select('inbox')

# Search for emails from Theja Thangavel since Jan 6
status, messages = mail.search(None, 'FROM "Theja Thangavel" SINCE 06-Jan-2026')

if status == 'OK':
    email_ids = messages[0].split()
    print(f"\nFound {len(email_ids)} emails from Theja Thangavel since Jan 6, 2026\n")
    
    for email_id in email_ids[:20]:  # Check first 20
        status, msg_data = mail.fetch(email_id, '(RFC822)')
        
        if status == 'OK':
            msg = email.message_from_bytes(msg_data[0][1])
            
            # Get subject
            subject = msg.get('Subject', '')
            if subject:
                subject_decoded = decode_header(subject)[0]
                if isinstance(subject_decoded[0], bytes):
                    subject = subject_decoded[0].decode(subject_decoded[1] or 'utf-8')
                else:
                    subject = subject_decoded[0]
            
            # Get date
            date = msg.get('Date', '')
            
            # Get attachments
            attachments = []
            for part in msg.walk():
                if part.get_content_disposition() == 'attachment':
                    filename = part.get_filename()
                    if filename:
                        attachments.append(filename)
            
            print(f"Email ID: {email_id.decode()}")
            print(f"  Date: {date}")
            print(f"  Subject: {subject}")
            if attachments:
                print(f"  Attachments: {', '.join(attachments)}")
            else:
                print(f"  Attachments: None")
            print()

mail.close()
mail.logout()

print("=" * 80)
print("LOOK FOR:")
print("  - Aparna.pdf or APR-009")
print("  - Acchu.pdf or ACC-021")
print("  - Kavya.pdf or KAV-12")
print("=" * 80)
