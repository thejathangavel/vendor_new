
import os
import sys
import tempfile
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from email_service import EmailService

# Mock callback
def log_callback(percent, msg, data):
    print(f"[{percent}%] {msg}")
    if data:
        print(f"  DATA: Found {len(data)} quotes")
        for q in data:
            print(f"    - {q}")

def create_mock_email():
    msg = MIMEMultipart()
    msg['Subject'] = 'Test Email with Real Attachments'
    msg['From'] = 'debug@example.com'
    
    # Body
    msg.attach(MIMEText("Please find attached quotes.", 'plain'))
    
    # Attach Real PDF
    pdf_path = r'd:/calbuy/vendor_new/calbuy_attachments/Vendor details.pdf'
    if os.path.exists(pdf_path):
        with open(pdf_path, 'rb') as f:
            part = MIMEBase('application', 'pdf')
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', f'attachment; filename="Vendor details.pdf"')
            msg.attach(part)
    
    # Attach Real Excel (Corrupt one, to verify handling)
    excel_path = r'd:/calbuy/vendor_new/calbuy_attachments/Book.xlsx'
    if os.path.exists(excel_path):
        with open(excel_path, 'rb') as f:
            part = MIMEBase('application', 'vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', f'attachment; filename="Book.xlsx"')
            msg.attach(part)
            
    return msg

def test_integration():
    print("--- Simulating Email Processing with Real Files ---")
    
    # Instantiate Service
    service = EmailService("test", "pass")
    
    # Create Mock Email
    msg = create_mock_email()
    
    # We can't call fetch_and_process because it needs IMAP.
    # We will simulate the INNER LOOP of processing a single message
    # This copies logic from EmailService.fetch_and_process
    
    print("Simulating attachment extraction loop...")
    
    all_quotes = []
    
    # Metadata
    metadata = {
        'vendor_name': 'Debug Vendor',
        'vendor_email': 'debug@example.com',
        'email_subject': msg['Subject'],
        'email_id': '999'
    }

    # 1. Parse Body
    body = service._get_email_body(msg)
    # (Skip body parsing test for now, focusing on attachments)

    # 2. Parse Attachments
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_maintype() == 'multipart': continue
            
            filename = part.get_filename()
            if filename:
                print(f"Found Attachment: {filename}")
                ext = os.path.splitext(filename)[1].lower()
                
                if ext in service.parsers:
                    try:
                        # Create temp file
                        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
                            tmp.write(part.get_payload(decode=True))
                            tmp_path = tmp.name
                        
                        print(f"  Parsing with {service.parsers[ext].__class__.__name__}...")
                        att_quotes = service.parsers[ext].parse(tmp_path, metadata)
                        print(f"  Result: {len(att_quotes)} quotes")
                        for q in att_quotes:
                            print(f"    {q}")
                        
                        all_quotes.extend(att_quotes)
                        os.remove(tmp_path)
                    except Exception as e:
                        print(f"  ERROR processing {filename}: {e}")
                        import traceback
                        traceback.print_exc()
                else:
                    print(f"  Skipping unsupported: {ext}")

    print("\n--- Summary ---")
    print(f"Total Quotes Extracted: {len(all_quotes)}")

if __name__ == "__main__":
    with open('verify_output.txt', 'w', encoding='utf-8') as f:
        sys.stdout = f
        test_integration()
