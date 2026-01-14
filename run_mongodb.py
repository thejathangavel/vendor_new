"""
MAIN PROGRAM with MongoDB - Use this instead of run.py
"""
import re
from email_processor import EmailBoxReader
from extractor import VendorDataExtractor
from mongodb_handler import MongoDBHandler

def main():
    print("="*80)
    print("🚀 VENDOR SYSTEM: Email → MongoDB")
    print("="*80)
    
    # Your credentials
    YOUR_EMAIL = "calbuy2@gmail.com"      # ← YOUR EMAIL
    YOUR_PASSWORD = "wefnapphffwcfuyo"    # ← YOUR APP PASSWORD
    
    # Initialize
    email_reader = EmailBoxReader(YOUR_EMAIL, YOUR_PASSWORD)
    data_extractor = VendorDataExtractor()
    mongodb = MongoDBHandler()
    
    # Step 1: Connect to MongoDB
    print("\n1. 🔗 CONNECTING TO MONGODB...")
    if not mongodb.connect():
        print("❌ MongoDB not available. Continuing without save...")
    
    # Step 2: Connect to Email
    print("\n2. 📧 CONNECTING TO EMAIL...")
    if not email_reader.connect():
        mongodb.close() if mongodb.client else None
        return
    
    # Step 3: Read Emails
    print("\n3. 📨 READING EMAILS...")
    email_ids = email_reader.get_all_emails()
    
    if not email_ids:
        print("No emails found")
        email_reader.disconnect()
        mongodb.close() if mongodb.client else None
        return
    
    print(f"\n4. 🔍 PROCESSING {len(email_ids[:10])} EMAILS...")
    print("-" * 80)
    
    all_vendor_quotes = []
    
    for i, email_id in enumerate(email_ids[:10]):
        print(f"\n📧 Email {i+1}:")
        
        email_data = email_reader.fetch_email(email_id)
        if not email_data:
            continue
        
        print(f"   From: {email_data['from_email']}")
        print(f"   Subject: {email_data['subject'][:50]}...")
        
        # Extract data
        vendor_data = data_extractor.extract_from_email(email_data['body_text'])
        
        # Add email metadata
        vendor_data['vendor_email'] = email_data['from_email']
        vendor_data['email_subject'] = email_data['subject']
        
        if vendor_data['part_number'] or vendor_data['price']:
            all_vendor_quotes.append(vendor_data)
            print(f"   ✅ Data extracted")
    
    # Step 4: Save to MongoDB
    if all_vendor_quotes and mongodb.client:
        print(f"\n5. 💾 SAVING TO MONGODB...")
        print("-" * 80)
        mongodb.save_vendor_quotes(all_vendor_quotes)
    elif all_vendor_quotes:
        print(f"\n⚠️  {len(all_vendor_quotes)} quotes extracted (not saved to MongoDB)")
    
    # Step 5: Display from MongoDB
    if mongodb.client:
        print("\n6. 📊 DISPLAYING FROM MONGODB...")
        print("="*80)
        mongodb.display_table()
    
    # Cleanup
    email_reader.disconnect()
    mongodb.close() if mongodb.client else None
    
    print("\n" + "="*80)
    print("🎉 PROCESS COMPLETE!")
    print("="*80)

if __name__ == "__main__":
    main()