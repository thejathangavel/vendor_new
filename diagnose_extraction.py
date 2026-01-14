"""
Diagnostic Script for PDF Extraction Issues
Identifies CRITICAL, MEDIUM, and LOW severity issues
"""
import os
import sys

print("=" * 70)
print("PDF EXTRACTION DIAGNOSTIC REPORT")
print("=" * 70)

# Test 1: Environment Variables
print("\n🔍 TEST 1: Environment Variable Loading")
print("-" * 70)

# Load dotenv
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ dotenv library installed and loaded")
except ImportError:
    print("❌ CRITICAL: python-dotenv not installed")
    
# Check API key
api_key = os.getenv('OPEN_ROUTER_API_KEY')
if api_key:
    print(f"✅ API Key loaded: {api_key[:20]}... (length: {len(api_key)})")
else:
    print("❌ CRITICAL: OPEN_ROUTER_API_KEY not found in environment")
    print("   Check .env file has: OPEN_ROUTER_API_KEY=sk-or-v1-...")

# Test 2: Module Imports
print("\n🔍 TEST 2: Module Import Check")
print("-" * 70)

try:
    from parsers.llm_extractor import extract_with_llm
    print("✅ llm_extractor module imported successfully")
except ImportError as e:
    print(f"❌ CRITICAL: Cannot import llm_extractor: {e}")

try:
    from parsers.pdf_parser import PdfParser
    print("✅ PdfParser imported successfully")
except ImportError as e:
    print(f"❌ CRITICAL: Cannot import PdfParser: {e}")

try:
    from openai import OpenAI
    print("✅ openai library installed")
except ImportError:
    print("❌ CRITICAL: openai library not installed (run: pip install openai)")

# Test 3: API Connection
print("\n🔍 TEST 3: OpenRouter API Connection")
print("-" * 70)

if api_key:
    try:
        from openai import OpenAI
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        
        # Test with minimal request
        response = client.chat.completions.create(
            model="openai/gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10
        )
        print("✅ API connection successful")
        print(f"   Model responded: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ CRITICAL: API connection failed: {e}")
        if "401" in str(e):
            print("   → Invalid API key")
        elif "network" in str(e).lower():
            print("   → Network connectivity issue")
else:
    print("⚠️ Skipping API test (no key)")

# Test 4: PDF File Access
print("\n🔍 TEST 4: Test PDF File Access")
print("-" * 70)

test_pdfs = [
    r'd:/calbuy/vendor_new/calbuy_attachments/Vendor details.pdf',
    r'd:/calbuy/vendor_new/combined_vendor_data.pdf'
]

for pdf_path in test_pdfs:
    if os.path.exists(pdf_path):
        size = os.path.getsize(pdf_path)
        print(f"✅ Found: {os.path.basename(pdf_path)} ({size:,} bytes)")
    else:
        print(f"⚠️ MEDIUM: Not found: {pdf_path}")

# Test 5: Full Extraction Test
print("\n🔍 TEST 5: End-to-End Extraction Test")
print("-" * 70)

test_pdf = r'd:/calbuy/vendor_new/calbuy_attachments/Vendor details.pdf'
if os.path.exists(test_pdf) and api_key:
    try:
        from parsers.pdf_parser import PdfParser
        
        parser = PdfParser()
        metadata = {'vendor_name': 'Test', 'vendor_email': 'test@test.com'}
        
        print(f"📄 Parsing: {os.path.basename(test_pdf)}")
        quotes = parser.parse(test_pdf, metadata)
        
        if len(quotes) > 0:
            print(f"✅ SUCCESS: Extracted {len(quotes)} quote(s)")
            for i, q in enumerate(quotes, 1):
                print(f"\n   Quote {i}:")
                print(f"     Vendor: {q.get('vendor_name', 'N/A')}")
                print(f"     Part: {q.get('part_number', 'N/A')}")
                print(f"     Price: {q.get('price', 'N/A')}")
                print(f"     Qty: {q.get('quantity', 'N/A')}")
        else:
            print("❌ MEDIUM: No data extracted")
            print("   → Check logs above for LLM/OCR errors")
            
    except Exception as e:
        print(f"❌ CRITICAL: Extraction failed: {e}")
        import traceback
        traceback.print_exc()
else:
    print("⚠️ Skipping test (missing PDF or API key)")

# Summary
print("\n" + "=" * 70)
print("DIAGNOSIS SUMMARY")
print("=" * 70)

print("\n🔴 CRITICAL Issues (blocks extraction):")
print("   - Missing/invalid API key")
print("   - Missing dependencies (openai, python-dotenv)")
print("   - API connection failures")

print("\n🟡 MEDIUM Issues (degrades quality):")
print("   - Test PDFs not found")
print("   - No data extracted (check LLM prompt or PDF format)")
print("   - OCR not working for scanned PDFs")

print("\n🟢 LOW Issues (minor):")
print("   - Performance/timeout issues")
print("   - Logging verbosity")
print("   - Missing optional fields")

print("\n" + "=" * 70)
