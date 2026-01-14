
import os
import sys
from mongo_db import mongo_db
from email_service import EmailService
from datetime import datetime

# Configuration
# In production, use environment variables!
EMAIL_ADDRESS = "calbuy2@gmail.com" 
EMAIL_PASSWORD = "wefnapphffwcfuyo"

def main():
    print("📧 VENDOR EMAIL QUOTE EXTRACTOR (MongoDB Version)")
    print("=" * 60)

    # 1. Initialize DB
    if not mongo_db.connect():
        print("❌ Could not connect to MongoDB. Ensure it is running on localhost:27017")
        return

    # 2. Connect to Email
    print(f"🔗 Connecting to {EMAIL_ADDRESS}...")
    service = EmailService(EMAIL_ADDRESS, EMAIL_PASSWORD, mongo_db)
    
    if not service.connect():
        print("❌ Email connection failed. Check credentials.")
        return

    # 3. Process
    try:
        days = int(input("📅 Enter number of days to search (default 7): ") or 7)
    except ValueError:
        days = 7

    print(f"\n🔄 Starting extraction for last {days} days...")
    result = service.fetch_and_process(days)

    # 4. Report
    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print("\n" + "="*60)
        print("✅ EXTRACTION COMPLETE")
        print(f"   • Emails Processed: {result['processed']}")
        print(f"   • Quotes Saved:     {result['saved']}")
        print("="*60)
        
        # Show sample data
        quotes = mongo_db.get_all_quotes(limit=5)
        if quotes:
            print("\n📋 Latest Extracted Quotes:")
            for q in quotes:
                print(f"   - {q.get('vendor_name')} | {q.get('part_number')} | ${q.get('price')}")

if __name__ == "__main__":
    # Check for required packages
    try:
        import pymongo
        import openpyxl
        import docx
        import PyPDF2
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Run: pip install -r requirements.txt")
        sys.exit(1)

    main()