#!/usr/bin/env python3
"""
RUN MONGODB EMAIL PROCESSOR
"""
import os
from mongodb_email_processor import MongoDBEmailProcessor
from mongodb_report_generator import MongoDBReportGenerator

def main():
    print("=" * 80)
    print("MONGODB EMAIL PROCESSING SYSTEM")
    print("=" * 80)
    
    # Configuration
    EMAIL_HOST = 'imap.gmail.com'
    EMAIL_USER = 'calbuy2@gmail.com'
    EMAIL_PASS = 'wefnapphffwcfuyo'
    
    # Ask for days
    try:
        days = int(input("\nHow many days to search back? (default: 7): ") or "7")
    except:
        days = 7
    
    print(f"\n🚀 Starting MongoDB email processing...")
    
    # Step 1: Process emails
    print("\n" + "=" * 80)
    print("STEP 1: PROCESSING EMAILS")
    print("=" * 80)
    
    processor = MongoDBEmailProcessor()
    all_data = processor.process_all_emails(
        EMAIL_HOST=EMAIL_HOST,
        EMAIL_USER=EMAIL_USER,
        EMAIL_PASS=EMAIL_PASS,
        days_back=days
    )
    
    if all_data:
        print(f"\n✅ EMAIL PROCESSING COMPLETE")
        print(f"   • Total records: {len(all_data)}")
        
        # Get stats
        stats = processor.get_database_stats()
        if stats:
            print(f"   • MongoDB records: {stats.get('total_records', 0)}")
        
        # Step 2: Generate reports
        print("\n" + "=" * 80)
        print("STEP 2: GENERATING REPORTS")
        print("=" * 80)
        
        generator = MongoDBReportGenerator()
        excel_file, pdf_file = generator.generate_all_reports()
        
        print("\n" + "=" * 80)
        print("PROCESS COMPLETE")
        print("=" * 80)
        
        if excel_file:
            print(f"📊 EXCEL REPORT: {os.path.abspath(excel_file)}")
        
        if pdf_file:
            print(f"📄 PDF REPORT: {os.path.abspath(pdf_file)}")
        
        print(f"\n💾 MONGODB DATABASE: vendor_quotes_db")
        
    else:
        print("\n⚠️ No data extracted from emails")
    
    print("\n" + "=" * 80)
    print("✅ DONE!")
    print("=" * 80)

if __name__ == "__main__":
    main()