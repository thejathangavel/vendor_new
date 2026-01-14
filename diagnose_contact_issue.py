"""
Diagnostic: Analyze specific PDFs with contact info issue
"""
import os
import sys
from dotenv import load_dotenv
load_dotenv()

import PyPDF2
from parsers.pdf_parser import PdfParser

print("=" * 80)
print("DIAGNOSTIC: Contact Info Extraction Issue")
print("=" * 80)

# Find PDF files
pdf_files = []
for root, dirs, files in os.walk('d:/calbuy/vendor_new'):
    for file in files:
        if file.endswith('.pdf'):
            pdf_files.append(os.path.join(root, file))

print(f"\nFound {len(pdf_files)} PDF files:")
for pdf in pdf_files:
    print(f"  - {pdf}")

# Focus on user-mentioned files
target_pdfs = [
    'Vendor_data.pdf',
    'v_detail.pdf', 
    'Vendor details.pdf'
]

for target in target_pdfs:
    matching = [p for p in pdf_files if target.lower() in p.lower()]
    
    if not matching:
        print(f"\n⚠️ Not found: {target}")
        continue
    
    pdf_path = matching[0]
    print(f"\n{'='*80}")
    print(f"ANALYZING: {os.path.basename(pdf_path)}")
    print(f"{'='*80}")
    
    # Extract raw text
    print("\n[1] Raw PDF Text:")
    print("-" * 80)
    try:
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        print(text[:800])  # First 800 chars
        if len(text) > 800:
            print("\n... (truncated)")
        
        # Highlight contact fields
        print("\n[2] Contact Field Detection:")
        print("-" * 80)
        contact_keywords = ['Contact', 'Phone', 'Email', 'Address', 'Fax', 'Tel']
        for keyword in contact_keywords:
            if keyword in text:
                print(f"  ⚠️ Found: '{keyword}'")
        
    except Exception as e:
        print(f"  ❌ Error reading PDF: {e}")
        continue
    
    # Test extraction
    print("\n[3] Testing Extraction:")
    print("-" * 80)
    
    parser = PdfParser()
    metadata = {'vendor_name': 'Test', 'vendor_email': 'test@test.com'}
    
    try:
        quotes = parser.parse(pdf_path, metadata)
        
        if quotes:
            for i, q in enumerate(quotes, 1):
                print(f"\nQuote {i}:")
                print(f"  Vendor: {q.get('vendor_name')}")
                print(f"  Part #: {q.get('part_number')}")
                print(f"  Price: {q.get('price')}")
                print(f"  Qty: {q.get('quantity')}")
                
                # Validation
                part = str(q.get('part_number', '')).lower()
                if part in ['contact', 'phone', 'ph', 'email', 'address', 'fax', 'tel']:
                    print(f"\n  ❌ PROBLEM: Part number is '{part}' (contact field!)")
                    print(f"  → This should have been REJECTED by validation")
                    print(f"  → Check llm_extractor.py line ~141-145")
        else:
            print("  ℹ️ No quotes extracted")
            
    except Exception as e:
        print(f"  ❌ Extraction error: {e}")
        import traceback
        traceback.print_exc()

print("\n" + "=" * 80)
print("RECOMMENDATIONS")
print("=" * 80)
print("""
If you see contact fields being extracted as part numbers:

1. IMMEDIATE FIX - Fallback to Regex:
   Since LLM is unreliable for these PDFs, use regex parser instead
   
2. Or enhance validation in llm_extractor.py:
   Make rejection logic case-insensitive and more aggressive

3. Or improve LLM prompt:
   Add more examples of what NOT to extract
""")
