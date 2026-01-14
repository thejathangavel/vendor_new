"""
EMERGENCY DIAGNOSTIC
Shows EXACTLY what your current system extracts
"""
import os
import sys

# Force fresh import
for mod in list(sys.modules.keys()):
    if 'parsers' in mod:
        del sys.modules[mod]

from dotenv import load_dotenv
load_dotenv()

print("=" * 80)
print("LIVE SYSTEM CHECK")
print("=" * 80)

# Check 1: Is LLM disabled?
print("\n[CHECK 1] Is LLM disabled in code?")
with open('parsers/pdf_parser.py', 'r') as f:
    code = f.read()
    if 'if False:  # TEMPORARILY DISABLED' in code:
        print("  ✅ LLM is DISABLED (good!)")
    elif 'if HAS_LLM and text.strip():' in code:
        print("  ❌ LLM is STILL ENABLED (bad!)")
        print("  → The disable script didn't work!")
    else:
        print("  ⚠️ Cannot determine LLM status")

# Check 2: Test actual extraction
print("\n[CHECK 2] Testing actual extraction RIGHT NOW...")
print("-" * 80)

from parsers.pdf_parser import PdfParser
import PyPDF2

pdf_path = r'd:/calbuy/vendor_new/calbuy_attachments/Vendor details.pdf'

if os.path.exists(pdf_path):
    # Show what text is in the PDF
    with open(pdf_path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        text = reader.pages[0].extract_text()
    
    print(f"PDF Text (first 300 chars):")
    print(text[:300])
    print("\n" + "-" * 80)
    
    # Extract
    parser = PdfParser()
    metadata = {'vendor_name': 'Test', 'vendor_email': 'test@test.com'}
    quotes = parser.parse(pdf_path, metadata)
    
    print(f"\nEXTRACTION RESULT:")
    print("-" * 80)
    
    if quotes:
        q = quotes[0]
        print(f"Vendor: {q.get('vendor_name')}")
        print(f"Part Number: '{q.get('part_number')}'")
        print(f"Price: '{q.get('price')}'")  
        print(f"Quantity: '{q.get('quantity')}'")
        
        # Validate
        part = str(q.get('part_number', ''))
        if part.lower() in ['contact', 'phone', 'ph']:
            print(f"\n❌❌❌ STILL BROKEN! ❌❌❌")
            print(f"Extracted: '{part}' (contact field)")
            print("\nPROBLEM: The fix is NOT active!")
        else:
            print(f"\n✅ WORKING: Extracted valid part: '{part}'")
    else:
        print("❌ No quotes extracted")

else:
    print(f"❌ PDF not found: {pdf_path}")

print("\n" + "=" * 80)
print("NEXT STEPS")
print("=" * 80)
print("""
If you see "STILL BROKEN":
1. The server is NOT using the fixed code
2. Try manual fix below
""")
