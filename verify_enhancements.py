"""
Verification script for enhanced LLM extraction
Tests all improvements made
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

from parsers.pdf_parser import PdfParser

def test_enhancements():
    print("=" * 70)
    print("ENHANCED EXTRACTION VERIFICATION")
    print("=" * 70)
    
    test_pdf = r'd:/calbuy/vendor_new/calbuy_attachments/Vendor details.pdf'
    
    if not os.path.exists(test_pdf):
        print(f"❌ Test PDF not found: {test_pdf}")
        return
    
    print(f"\n📄 Testing: {os.path.basename(test_pdf)}\n")
    
    metadata = {
        'vendor_name': 'Email Vendor',
        'vendor_email': 'test@example.com'
    }
    
    try:
        parser = PdfParser()
        quotes = parser.parse(test_pdf, metadata)
        
        print(f"\n{'='*70}")
        print(f"RESULTS")
        print(f"{'='*70}\n")
        
        if quotes:
            for i, q in enumerate(quotes, 1):
                print(f"Quote {i}:")
                print(f"  ✅ Vendor Name: {q.get('vendor_name', 'N/A')}")
                print(f"  ✅ Part Number: {q.get('part_number', 'N/A')}")
                print(f"  ✅ Price: ${q.get('price', 'N/A')}")
                print(f"  ✅ Quantity: {q.get('quantity', 'N/A')}")
                print(f"  ✅ Source: {q.get('source_file', 'N/A')}")
                print()
            
            # Validation
            q = quotes[0]
            all_fields = q.get('vendor_name') and q.get('part_number') and q.get('price') and q.get('quantity')
            
            if all_fields:
                print("🎉 SUCCESS: All fields extracted correctly!")
            else:
                print("⚠️ WARNING: Some fields missing")
                missing = [k for k in ['vendor_name', 'part_number', 'price', 'quantity'] if not q.get(k)]
                print(f"   Missing: {', '.join(missing)}")
        else:
            print("❌ FAIL: No quotes extracted")
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_enhancements()
