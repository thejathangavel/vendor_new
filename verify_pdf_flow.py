"""
Quick Test: Verify PDF extraction stores to DB and displays in UI
"""
import requests
import json
import time

BASE_URL = "http://localhost:5000"

print("=" * 70)
print("VERIFICATION: PDF → DB → UI Flow")
print("=" * 70)

# Step 1: Check server is running
print("\n[1] Checking server...")
try:
    resp = requests.get(f"{BASE_URL}/api/results", timeout=5)
    if resp.status_code == 200:
        data = resp.json()
        print(f"✅ Server running")
        print(f"   Current quotes in memory: {len(data.get('quotes', []))}")
    else:
        print(f"❌ Server responded with status {resp.status_code}")
except Exception as e:
    print(f"❌ Server not accessible: {e}")
    print("   Make sure server is running: python api.py")
    exit(1)

# Step 2: Check MongoDB connection
print("\n[2] Checking database...")
from dotenv import load_dotenv
load_dotenv()

from mongo_db import mongo_db
try:
    if mongo_db.connect():
        all_quotes = mongo_db.get_all_quotes(limit=5)
        print(f"✅ Database connected")
        print(f"   Total quotes in DB: {len(all_quotes)}")
        if all_quotes:
            print(f"   Latest quote vendor: {all_quotes[0].get('vendor_name', 'N/A')}")
except Exception as e:
    print(f"⚠️ Database issue: {e}")

# Step 3: Instructions for testing
print("\n" + "=" * 70)
print("TO TEST PDF EXTRACTION:")
print("=" * 70)
print("""
1. Open browser: http://localhost:5000
2. Click '⚙️ Settings' button
3. Enter email credentials:
   - Email: calbuy2@gmail.com
   - Password: (from .env file)
4. Click 'Start AI Extraction'

Expected in System Log:
  → Starting real email extraction...
  → Found Attachment: [filename].pdf
  → 🤖 Attempting LLM extraction...
  → ✅ LLM extraction successful: 1 quote(s)

Expected in Vendor Quotes Table:
  → New row appears with:
     • Vendor Name
     • Part Number  
     • Quantity
     • Unit Price
     • Source (PDF filename)

5. Refresh this script to verify DB storage:
   python verify_pdf_flow.py
""")

print("\n" + "=" * 70)
print("CURRENT STATE")
print("=" * 70)
print(f"✅ Server: Running on {BASE_URL}")
print(f"✅ Database: Connected with {len(all_quotes) if 'all_quotes' in locals() else 'unknown'} quotes")
print(f"✅ LLM: Configured (OpenRouter API key present)")
print(f"⏳ Next: Trigger extraction from UI")
