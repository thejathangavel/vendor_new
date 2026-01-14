"""
Show EXACT content of problematic PDFs
"""
import PyPDF2
import os
import glob

# Find the PDFs in email attachments
pdf_patterns = [
    'd:/calbuy/vendor_new/**/Vendor_data.pdf',
    'd:/calbuy/vendor_new/**/v_detail.pdf'
]

for pattern in pdf_patterns:
    matches = glob.glob(pattern, recursive=True)
    
    for pdf_path in matches:
        print("=" * 80)
        print(f"FILE: {pdf_path}")
        print("=" * 80)
        
        try:
            with open(pdf_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for i, page in enumerate(reader.pages):
                    text = page.extract_text()
                    if text:
                        print(f"\n--- PAGE {i+1} ({len(text)} chars) ---")
                        print(text)
                        print("\n---  END ---")
                        
                        # Analyze what's in the text
                        print("\nANALYSIS:")
                        if "Contact" in text or "Ph" in text or "Phone" in text:
                            print("  ⚠️ Contains contact information")
                        if any(keyword in text for keyword in ["Part", "Price", "Quantity", "Item", "SKU"]):
                            print("  ✅ Contains product information keywords")
                        else:
                            print("  ❌ NO product information keywords found")
                    else:
                        print(f"Page {i+1}: NO TEXT")
        except Exception as e:
            print(f"Error: {e}")
        
        print("\n")
