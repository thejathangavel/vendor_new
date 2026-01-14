"""
Find and analyze PDFs causing Contact/Ph extraction
"""
import os
import PyPDF2

# Search entire calbuy directory
found_pdfs = []
for root, dirs, files in os.walk('d:/calbuy'):
    for file in files:
        if file.endswith('.pdf'):
            found_pdfs.append(os.path.join(root, file))

print(f"Found {len(found_pdfs)} PDF files\n")

# Focus on problematic ones
targets = ['Vendor_data.pdf', 'v_detail.pdf', 'Vendor details.pdf']

for target in targets:
    matching = [p for p in found_pdfs if target.lower() in os.path.basename(p).lower()]
    
    if not matching:
        print(f"❌ Not found: {target}")
        continue
    
    for pdf_path in matching:
        print("=" * 80)
        print(f"FILE: {pdf_path}")
        print("=" * 80)
        
        try:
            with open(pdf_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                total_text = ""
                for i, page in enumerate(reader.pages):
                    text = page.extract_text()
                    if text:
                        total_text += text
                
                if total_text:
                    print(f"Text length: {len(total_text)} chars")
                    print("\nContent:")
                    print("-" * 80)
                    print(total_text[:500])  # First 500 chars
                    if len(total_text) > 500:
                        print("\n... (truncated)")
                else:
                    print("⚠️ NO TEXT EXTRACTED (might be scanned image)")
        except Exception as e:
            print(f"Error: {e}")
        
        print("\n")
