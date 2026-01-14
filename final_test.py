"""
Final verification after nuclear fix
"""
import sys
for mod in list(sys.modules.keys()):
    if 'parsers' in mod:
        del sys.modules[mod]

from parsers.pdf_parser import PdfParser
import os

pdf = r'd:/calbuy/vendor_new/calbuy_attachments/Vendor details.pdf'

if os.path.exists(pdf):
    parser = PdfParser()
    quotes = parser.parse(pdf, {'vendor_name': 'Test', 'vendor_email': 'test@test.com'})
    
    if quotes:
        q = quotes[0]
        part = q.get('part_number', '')
        
        print(f"Part Number: {part}")
        
        if part.lower() in ['contact', 'ph', 'phone']:
            print("❌ STILL BROKEN")
        else:
            print(f"✅ FIXED - extracted: {part}")
    else:
        print("No quotes")
else:
    print("PDF not found")
