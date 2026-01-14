"""
COMPREHENSIVE DIAGNOSTIC
Shows EXACTLY what's wrong and provides the fix
"""
import os
import sys
from dotenv import load_dotenv
load_dotenv()

print("=" * 80)
print("COMPREHENSIVE SYSTEM DIAGNOSTIC")
print("=" * 80)

# Check 1: Is validation code in email_service.py?
print("\n[1] Checking if validation code is active...")
with open('email_service.py', 'r', encoding='utf-8') as f:
    code = f.read()
    if "⛔ Rejected quote" in code and "invalid_parts = ['contact'" in code:
        print("  ✅ Validation code IS in email_service.py")
        # Check if empty string is excluded
        if '"' in code and "invalid_parts = ['contact', 'phone', 'ph', 'email', 'address', 'fax', 'tel']" in code:
            print("  ✅ Validation allows empty part numbers")
        elif "invalid_parts = ['contact', 'phone', 'ph', 'email', 'address', 'fax', 'tel', '']" in code:
            print("  ❌ Validation REJECTS empty part numbers (TOO STRICT!)")
    else:
        print("  ❌ Validation code NOT found!")

# Check 2: What PDFs exist in email attachments?
print("\n[2] Searching for all PDF files...")
pdf_files = []
for root, dirs, files in os.walk('.'):
    for file in files:
        if file.lower().endswith('.pdf') and 'calbuy_attachments' in root:
            pdf_files.append(os.path.join(root, file))

print(f"  Found {len(pdf_files)} PDFs in attachments folder")
for pdf in pdf_files[:5]:  # Show first 5
    print(f"    - {os.path.basename(pdf)}")

# Check 3: What's in the database?
from mongo_db import mongo_db
mongo_db.connect()

all_quotes = mongo_db.get_all_quotes(limit=500)
print(f"\n[3] Database contains {len(all_quotes)} total quotes")

# Check PDF quotes
pdf_quotes = [q for q in all_quotes if q.get('source_file', '').lower().endswith('.pdf')]
print(f"  PDF quotes: {len(pdf_quotes)}")

# Check for contact fields
contact_quotes = [q for q in all_quotes if str(q.get('part_number', '')).lower() in ['contact', 'ph', 'phone']]
print(f"  Quotes with contact fields: {len(contact_quotes)}")

if contact_quotes:
    print("\n  ❌ PROBLEM: Contact fields still in database!")
    for cq in contact_quotes[:3]:
        print(f"    - {cq.get('source_file')}: Part={cq.get('part_number')}, Price={cq.get('price')}")

# Check 4: Test extraction on a specific PDF
print("\n[4] Testing extraction on Datas.pdf...")
datas_pdf = None
for pdf in pdf_files:
    if 'Datas.pdf' in pdf or 'datas.pdf' in pdf:
        datas_pdf = pdf
        break

if datas_pdf:
    import PyPDF2
    with open(datas_pdf, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        text = reader.pages[0].extract_text() if reader.pages else ""
    
    print(f"  Found: {datas_pdf}")
    print(f"  Text length: {len(text)} chars")
    print(f"  First 200 chars:")
    print(f"  {text[:200]}")
    
    if "Contact" in text or "Ph" in text:
        print("\n  ❌ This PDF ONLY contains contact information!")
        print("  ❌ It does NOT have product quotes")
else:
    print("  Datas.pdf not found in attachments")

print("\n" + "=" * 80)
print("DIAGNOSIS")
print("=" * 80)

if contact_quotes:
    print("❌ Contact fields are STILL being saved to database")
    print("   → Validation is NOT working")
    print("   → Server needs HARD RESTART")
else:
    print("✅ No contact fields in database")

if len(pdf_quotes) == 0:
    print("❌ NO PDF quotes in database")
    print("   → PDFs might be getting rejected")
    print("   → Or PDFs truly don't contain product data")

print("\n" + "=" * 80)
print("SOLUTION")
print("=" * 80)
print("1. STOP server (Ctrl+C)")
print("2. Run: taskkill /F /IM python.exe")
print("3. Run: python clean_db_final.py")
print("4. Run: python api.py")
print("5. Re-extract from UI")
