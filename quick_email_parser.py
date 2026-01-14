import email
import os
import pandas as pd
from email import policy
from email.parser import BytesParser
import pdfkit
from fpdf import FPDF
import mimetypes

class SimpleEmailParser:
    def __init__(self):
        self.extracted_data = []
    
    def parse_email_file(self, email_file_path):
        """Parse an email file (.eml format)"""
        try:
            with open(email_file_path, 'rb') as f:
                msg = BytesParser(policy=policy.default).parse(f)
            
            email_data = {
                'subject': msg.get('subject', 'No Subject'),
                'from': msg.get('from', 'Unknown'),
                'to': msg.get('to', 'Unknown'),
                'date': msg.get('date', 'Unknown'),
                'body_text': '',
                'attachments': []
            }
            
            # Extract text body
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_disposition = str(part.get("Content-Disposition"))
                    
                    # Get text body
                    if content_type == "text/plain" and "attachment" not in content_disposition:
                        email_data['body_text'] = part.get_payload(decode=True).decode()
                    
                    # Get attachments
                    elif "attachment" in content_disposition:
                        filename = part.get_filename()
                        if filename:
                            attachment_data = {
                                'filename': filename,
                                'content_type': content_type,
                                'size': len(part.get_payload(decode=True))
                            }
                            email_data['attachments'].append(attachment_data)
                            
                            # Save attachment
                            self.save_attachment(part, filename)
            else:
                email_data['body_text'] = msg.get_payload(decode=True).decode()
            
            self.extracted_data.append(email_data)
            return email_data
            
        except Exception as e:
            print(f"Error parsing email: {e}")
            return None
    
    def save_attachment(self, part, filename):
        """Save email attachment to disk"""
        try:
            data = part.get_payload(decode=True)
            with open(filename, 'wb') as f:
                f.write(data)
            print(f"Saved attachment: {filename}")
        except Exception as e:
            print(f"Error saving attachment {filename}: {e}")
    
    def export_to_excel(self, output_file="email_data.xlsx"):
        """Export parsed data to Excel"""
        try:
            # Prepare data for Excel
            excel_data = []
            for email in self.extracted_data:
                row = {
                    'Subject': email['subject'],
                    'From': email['from'],
                    'To': email['to'],
                    'Date': email['date'],
                    'Body Preview': email['body_text'][:100] + "..." if len(email['body_text']) > 100 else email['body_text'],
                    'Attachments Count': len(email['attachments']),
                    'Attachment Names': ', '.join([a['filename'] for a in email['attachments']])
                }
                excel_data.append(row)
            
            df = pd.DataFrame(excel_data)
            df.to_excel(output_file, index=False)
            print(f"Data exported to {output_file}")
            return True
        except Exception as e:
            print(f"Error exporting to Excel: {e}")
            return False
    
    def export_to_pdf(self, output_file="email_report.pdf"):
        """Export parsed data to PDF"""
        try:
            pdf = FPDF()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.add_page()
            
            # Add title
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(200, 10, "Email Parsing Report", ln=True, align='C')
            pdf.ln(10)
            
            # Add each email
            pdf.set_font("Arial", size=12)
            for i, email_data in enumerate(self.extracted_data, 1):
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(200, 10, f"Email {i}: {email_data['subject']}", ln=True)
                pdf.set_font("Arial", size=10)
                
                pdf.cell(200, 6, f"From: {email_data['from']}", ln=True)
                pdf.cell(200, 6, f"To: {email_data['to']}", ln=True)
                pdf.cell(200, 6, f"Date: {email_data['date']}", ln=True)
                pdf.ln(5)
                
                # Body text (truncated)
                body_preview = email_data['body_text'][:200] + "..." if len(email_data['body_text']) > 200 else email_data['body_text']
                pdf.multi_cell(0, 6, f"Body: {body_preview}")
                pdf.ln(5)
                
                # Attachments
                if email_data['attachments']:
                    pdf.set_font("Arial", 'B', 10)
                    pdf.cell(200, 6, "Attachments:", ln=True)
                    pdf.set_font("Arial", size=10)
                    for att in email_data['attachments']:
                        pdf.cell(200, 6, f"  - {att['filename']} ({att['content_type']}, {att['size']} bytes)", ln=True)
                
                pdf.ln(10)
            
            pdf.output(output_file)
            print(f"PDF report generated: {output_file}")
            return True
        except Exception as e:
            print(f"Error generating PDF: {e}")
            return False

def main():
    """Main function to run the email parser"""
    parser = SimpleEmailParser()
    
    # Check for test email file
    email_files = []
    
    # Look for .eml files in current directory
    for file in os.listdir('.'):
        if file.endswith('.eml'):
            email_files.append(file)
    
    if not email_files:
        print("No .eml files found. Using test_email.eml if it exists.")
        if os.path.exists('test_email.eml'):
            email_files = ['test_email.eml']
        else:
            print("Please place an .eml file in the directory or create test_email.eml")
            return
    
    # Parse each email
    for email_file in email_files:
        print(f"\nParsing: {email_file}")
        result = parser.parse_email_file(email_file)
        if result:
            print(f"✓ Successfully parsed: {result['subject']}")
            print(f"  From: {result['from']}")
            print(f"  Attachments: {len(result['attachments'])}")
    
    # Export results
    if parser.extracted_data:
        parser.export_to_excel()
        parser.export_to_pdf()
        print("\n" + "="*50)
        print("SUCCESS: Parsing completed!")
        print(f"Processed {len(parser.extracted_data)} email(s)")
        print("Output files created:")
        print("  - email_data.xlsx (Excel export)")
        print("  - email_report.pdf (PDF report)")
        print("="*50)
    else:
        print("No email data was extracted.")

if __name__ == "__main__":
    main()