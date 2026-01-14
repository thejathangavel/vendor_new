
import os
import sys
from parsers.pdf_parser import PdfParser

def verify_pdf():
    pdf_path = r'd:/calbuy/vendor_new/calbuy_attachments/Vendor details.pdf'
    
    print("--- Verifying PDF Extraction ---")
    if os.path.exists(pdf_path):
        metadata = {'vendor_name': 'Debug', 'vendor_email': 'debug@test.com'}
        try:
            p = PdfParser()
            quotes = p.parse(pdf_path, metadata)
            print(f"Quotes found: {len(quotes)}")
            for q in quotes:
                print(f"  {q}")
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
    else:
        print(f"File not found: {pdf_path}")

if __name__ == "__main__":
    with open('verify_pdf_output.txt', 'w', encoding='utf-8') as f:
        sys.stdout = f
        verify_pdf()
