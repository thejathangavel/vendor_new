"""
Show what's ACTUALLY in the PDFs
"""
import PyPDF2
import os

pdfs = [
    'd:/calbuy/vendor_new/calbuy_attachments/Vendor details.pdf'
]

# Look for the user's files
for root, dirs, files in os.walk('d:/calbuy/vendor_new'):
    for file in files:
        if file.lower() in ['vendor_data.pdf', 'v_detail.pdf']:
            pdfs.append(os.path.join(root, file))

for pdf_path in pdfs:
    if not os.path.exists(pdf_path):
        continue
    
    print("=" * 80)
    print(f"FILE: {os.path.basename(pdf_path)}")
    print("=" * 80)
    
    try:
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                print(f"\nPage {i+1} (len={len(text)}):")
                print("-" * 80)
                print(text)
                print("-" * 80)
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n")
