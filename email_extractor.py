#!/usr/bin/env python3
"""
SIMPLE EMAIL TO EXCEL/PDF CONVERTER
Extracts emails from your mailbox and creates organized reports
"""
import imaplib
import email
from email.header import decode_header
import os
import pandas as pd
from datetime import datetime, timedelta
import re

# === CONFIGURATION ===
EMAIL_HOST = 'imap.gmail.com'
EMAIL_USER = 'calbuy2@gmail.com'
EMAIL_PASS = 'wefnapphffwcfuyo'  # Your app password
DAYS_TO_SEARCH = 7  # How many days back to search

def connect_to_email():
    """Connect to email server"""
    print("🔗 Connecting to email server...")
    mail = imaplib.IMAP4_SSL(EMAIL_HOST)
    mail.login(EMAIL_USER, EMAIL_PASS)
    print(f"✅ Connected to {EMAIL_USER}")
    return mail

def fetch_emails(mail, days_back=7):
    """Fetch emails from the server"""
    mail.select('inbox')
    
    # Calculate date for search
    date_since = (datetime.now() - timedelta(days=days_back)).strftime("%d-%b-%Y")
    print(f"📅 Searching emails since: {date_since}")
    
    # Search for emails
    search_criteria = f'(SINCE "{date_since}")'
    status, messages = mail.search(None, search_criteria)
    
    if status != 'OK':
        print("❌ No emails found")
        return []
    
    email_ids = messages[0].split()
    print(f"📨 Found {len(email_ids)} emails")
    return email_ids

def parse_email(email_data):
    """Parse email and extract useful information"""
    msg = email.message_from_bytes(email_data)
    
    # Extract subject
    subject, encoding = decode_header(msg["Subject"])[0] if msg["Subject"] else ("No Subject", None)
    if isinstance(subject, bytes):
        subject = subject.decode(encoding if encoding else 'utf-8', errors='ignore')
    
    # Extract sender info
    from_header = msg.get("From", "")
    sender_email = extract_email(from_header)
    sender_name = extract_name(from_header)
    
    # Extract date
    date_str = msg.get("Date", "")
    
    # Extract body text
    body_text = extract_body(msg)
    
    # Check for attachments
    has_attachments = False
    attachment_names = []
    
    if msg.is_multipart():
        for part in msg.walk():
            content_disposition = str(part.get("Content-Disposition"))
            if "attachment" in content_disposition:
                has_attachments = True
                filename = part.get_filename()
                if filename:
                    attachment_names.append(filename)
    
    # Clean and format data
    email_info = {
        'Date': format_date(date_str),
        'Time': extract_time(date_str),
        'Sender Name': sender_name,
        'Sender Email': sender_email,
        'Subject': clean_text(subject),
        'Body Preview': clean_text(body_text[:200]),  # First 200 chars
        'Body Length': len(body_text),
        'Has Attachments': 'Yes' if has_attachments else 'No',
        'Attachment Names': ', '.join(attachment_names) if attachment_names else 'None',
        'Email Size': len(email_data),
        'Importance': 'High' if any(word in subject.lower() for word in ['urgent', 'important', 'critical', 'asap']) else 'Normal'
    }
    
    return email_info

def extract_email(text):
    """Extract email address from string"""
    if not text:
        return ""
    email_pattern = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')
    match = email_pattern.search(text)
    return match.group(0) if match else ""

def extract_name(text):
    """Extract name from email string"""
    if not text:
        return "Unknown"
    
    # Remove email and brackets
    name = re.sub(r'<[^>]+>', '', text)
    name = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '', name)
    name = re.sub(r'["\']', '', name)
    name = name.strip()
    
    # If name is empty or just symbols, use part before @ as name
    if not name or len(name) < 2:
        email_addr = extract_email(text)
        if email_addr:
            name = email_addr.split('@')[0]
            name = name.replace('.', ' ').title()
    
    return name if name else "Unknown"

def extract_body(msg):
    """Extract text body from email"""
    body = ""
    
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition"))
            
            if "attachment" not in content_disposition:
                if content_type == "text/plain":
                    try:
                        body_data = part.get_payload(decode=True)
                        if body_data:
                            body += body_data.decode('utf-8', errors='ignore')
                    except:
                        pass
    else:
        try:
            body_data = msg.get_payload(decode=True)
            if body_data:
                body = body_data.decode('utf-8', errors='ignore')
        except:
            pass
    
    return clean_text(body)

def clean_text(text):
    """Clean text by removing extra spaces and special characters"""
    if not text:
        return ""
    
    # Replace multiple spaces/newlines with single space
    text = re.sub(r'\s+', ' ', text)
    # Remove non-printable characters
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
    return text.strip()

def format_date(date_str):
    """Format date string"""
    try:
        # Try to parse the date
        from email.utils import parsedate_to_datetime
        dt = parsedate_to_datetime(date_str)
        return dt.strftime("%Y-%m-%d")
    except:
        return date_str[:20] if date_str else "Unknown"

def extract_time(date_str):
    """Extract time from date string"""
    try:
        from email.utils import parsedate_to_datetime
        dt = parsedate_to_datetime(date_str)
        return dt.strftime("%H:%M:%S")
    except:
        return "Unknown"

def generate_excel_report(emails_data, filename="email_report.xlsx"):
    """Generate Excel report from email data"""
    if not emails_data:
        print("❌ No email data to export")
        return None
    
    print(f"\n📊 Creating Excel report for {len(emails_data)} emails...")
    
    # Create DataFrame
    df = pd.DataFrame(emails_data)
    
    # Reorder columns for better readability
    column_order = [
        'Date', 'Time', 'Sender Name', 'Sender Email', 'Subject',
        'Body Preview', 'Has Attachments', 'Attachment Names',
        'Body Length', 'Email Size', 'Importance'
    ]
    
    # Keep only existing columns
    existing_columns = [col for col in column_order if col in df.columns]
    df = df[existing_columns]
    
    # Save to Excel
    try:
        # Create reports directory if it doesn't exist
        os.makedirs('reports', exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_file = f"reports/email_report_{timestamp}.xlsx"
        
        # Write to Excel with formatting
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Emails', index=False)
            
            # Auto-adjust column widths
            worksheet = writer.sheets['Emails']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"✅ Excel report saved: {excel_file}")
        print(f"   Total emails: {len(df)}")
        
        # Show summary
        print("\n📋 Report Summary:")
        print(f"   • From date: {df['Date'].min() if 'Date' in df.columns else 'N/A'}")
        print(f"   • To date: {df['Date'].max() if 'Date' in df.columns else 'N/A'}")
        print(f"   • Unique senders: {df['Sender Name'].nunique() if 'Sender Name' in df.columns else 'N/A'}")
        print(f"   • Emails with attachments: {len(df[df['Has Attachments'] == 'Yes']) if 'Has Attachments' in df.columns else 'N/A'}")
        
        return excel_file
        
    except Exception as e:
        print(f"❌ Error creating Excel report: {e}")
        return None

def generate_pdf_report(emails_data, filename="email_report.pdf"):
    """Generate PDF report from email data"""
    if not emails_data:
        print("❌ No email data for PDF report")
        return None
    
    print(f"\n📄 Creating PDF report for {len(emails_data)} emails...")
    
    try:
        from fpdf import FPDF
        
        # Create PDF
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        
        # Title
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, "Email Report", ln=True, align='C')
        pdf.ln(5)
        
        # Summary
        pdf.set_font("Arial", '', 10)
        pdf.cell(200, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
        pdf.cell(200, 6, f"Total emails: {len(emails_data)}", ln=True)
        pdf.cell(200, 6, f"Date range: {emails_data[0].get('Date', '')} to {emails_data[-1].get('Date', '')}", ln=True)
        pdf.ln(10)
        
        # Table header
        pdf.set_font("Arial", 'B', 10)
        headers = ['Date', 'Sender', 'Subject', 'Attachments']
        col_widths = [25, 40, 90, 25]
        
        for i, header in enumerate(headers):
            pdf.cell(col_widths[i], 10, header, border=1, align='C')
        pdf.ln()
        
        # Table data
        pdf.set_font("Arial", '', 9)
        for email in emails_data[:50]:  # First 50 emails only
            # Date
            pdf.cell(col_widths[0], 8, email.get('Date', '')[:10], border=1)
            
            # Sender
            sender = f"{email.get('Sender Name', '')[:15]}"
            pdf.cell(col_widths[1], 8, sender, border=1)
            
            # Subject
            subject = email.get('Subject', '')[:40]
            pdf.cell(col_widths[2], 8, subject, border=1)
            
            # Attachments
            attachments = 'Yes' if email.get('Has Attachments') == 'Yes' else 'No'
            pdf.cell(col_widths[3], 8, attachments, border=1, align='C')
            pdf.ln()
        
        # Add note if there are more emails
        if len(emails_data) > 50:
            pdf.cell(sum(col_widths), 8, f"... and {len(emails_data) - 50} more emails in Excel report", border=1, ln=True)
        
        # Save PDF
        os.makedirs('reports', exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_file = f"reports/email_report_{timestamp}.pdf"
        pdf.output(pdf_file)
        
        print(f"✅ PDF report saved: {pdf_file}")
        return pdf_file
        
    except ImportError:
        print("❌ FPDF library not installed. Install with: pip install fpdf2")
        return None
    except Exception as e:
        print(f"❌ Error creating PDF report: {e}")
        return None

def main():
    """Main function to run the email extractor"""
    print("=" * 70)
    print("EMAIL TO EXCEL/PDF CONVERTER")
    print("=" * 70)
    
    try:
        # Connect to email
        mail = connect_to_email()
        
        # Fetch emails
        email_ids = fetch_emails(mail, DAYS_TO_SEARCH)
        
        if not email_ids:
            print("\nNo emails found. Exiting...")
            return
        
        emails_data = []
        print(f"\n📥 Downloading {len(email_ids)} emails...")
        
        # Process each email
        for i, email_id in enumerate(email_ids[::-1], 1):  # Process newest first
            try:
                # Fetch email
                status, msg_data = mail.fetch(email_id, '(RFC822)')
                
                if status == 'OK':
                    email_info = parse_email(msg_data[0][1])
                    emails_data.append(email_info)
                    
                    # Show progress
                    if i % 10 == 0 or i == len(email_ids):
                        print(f"   Processed {i}/{len(email_ids)} emails")
                
            except Exception as e:
                print(f"   ⚠️ Error processing email {i}: {e}")
                continue
        
        mail.logout()
        print(f"\n✅ Successfully processed {len(emails_data)} emails")
        
        if emails_data:
            # Sort by date (newest first)
            emails_data.sort(key=lambda x: x.get('Date', ''), reverse=True)
            
            # Generate reports
            excel_file = generate_excel_report(emails_data)
            pdf_file = generate_pdf_report(emails_data)
            
            print("\n" + "=" * 70)
            print("PROCESS COMPLETE")
            print("=" * 70)
            
            if excel_file and os.path.exists(excel_file):
                file_size = os.path.getsize(excel_file) / 1024
                print(f"📊 Excel Report: {os.path.abspath(excel_file)}")
                print(f"   File size: {file_size:.1f} KB")
            
            if pdf_file and os.path.exists(pdf_file):
                file_size = os.path.getsize(pdf_file) / 1024
                print(f"📄 PDF Report: {os.path.abspath(pdf_file)}")
                print(f"   File size: {file_size:.1f} KB")
            
            # Show quick preview
            print("\n📋 EMAIL PREVIEW (First 5 emails):")
            print("-" * 100)
            for i, email in enumerate(emails_data[:5], 1):
                print(f"{i}. {email.get('Date', '')} | {email.get('Sender Name', '')[:20]:20} | {email.get('Subject', '')[:50]:50} | Att: {email.get('Has Attachments', 'No')}")
            print("-" * 100)
            
        else:
            print("\n❌ No email data was extracted")
        
        print("\n✨ Done!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()