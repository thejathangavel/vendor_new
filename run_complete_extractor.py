# run_complete_processor.py
import os
from complete_email_processor import CompleteEmailProcessor
from mongodb_report_generator import CompleteReportGenerator

def main():
    print("=" * 80)
    print("COMPLETE EMAIL PROCESSING SYSTEM")
    print("Extracts BOTH email body text AND attachments")
    print("Stores in SQLite database + Generates Excel/PDF reports")
    print("=" * 80)
    
    # Configuration
    EMAIL_HOST = 'imap.gmail.com'
    EMAIL_USER = 'calbuy2@gmail.com'  # Replace with your email
    EMAIL_PASS = 'wefnapphffwcfuyo'     # Replace with app password
    
    # Ask for configuration
    try:
        days = int(input("\nHow many days to search back? (default: 30): ") or "30")
    except:
        days = 30
    
    print(f"\n🚀 STARTING COMPLETE EMAIL PROCESSING...")
    print(f"   • Days to search: {days}")
    print(f"   • Processing: Email Bodies + All Attachments")
    print(f"   • Storage: SQLite Database")
    print(f"   • Output: Excel + PDF Reports")
    
    # Step 1: Process ALL emails
    print("\n" + "=" * 80)
    print("STEP 1: PROCESSING EMAILS")
    print("=" * 80)
    
    processor = CompleteEmailProcessor()
    
    all_data = processor.process_all_emails(
        EMAIL_HOST=EMAIL_HOST,
        EMAIL_USER=EMAIL_USER,
        EMAIL_PASS=EMAIL_PASS,
        days_back=days
    )
    
    if all_data:
        print(f"\n✅ EMAIL PROCESSING COMPLETE")
        print(f"   • Total records extracted: {len(all_data)}")
        
        # Get database statistics
        stats = processor.get_database_stats()
        if stats:
            print(f"   • Database records: {stats.get('total_records', 0)}")
            print(f"   • Emails processed: {stats.get('email_count', 0)}")
        
        # Step 2: Generate reports
        print("\n" + "=" * 80)
        print("STEP 2: GENERATING REPORTS")
        print("=" * 80)
        
        report_generator = CompleteReportGenerator()
        excel_file, pdf_file = report_generator.generate_all_reports()
        
        print("\n" + "=" * 80)
        print("PROCESS COMPLETE")
        print("=" * 80)
        
        if excel_file:
            print(f"📊 COMPLETE EXCEL REPORT: {os.path.abspath(excel_file)}")
        
        if pdf_file:
            print(f"📄 COMPLETE PDF REPORT: {os.path.abspath(pdf_file)}")
        
        print(f"\n💾 DATABASE FILE: {os.path.abspath('vendor_quotes.db')}")
        
        # Show detailed statistics
        print(f"\n📊 DETAILED STATISTICS:")
        
        # Get data for display
        import pandas as pd
        df = pd.DataFrame(all_data)
        
        print(f"   • Total Items: {len(df)}")
        
        if 'source_type' in df.columns:
            print(f"   • From Email Body: {len(df[df['source_type'] == 'Email Body'])}")
            print(f"   • From Attachments: {len(df[df['source_type'] == 'Attachment'])}")
        
        if 'data_source' in df.columns:
            print(f"   • Data Sources:")
            sources = df['data_source'].value_counts()
            for source, count in sources.items():
                print(f"      - {source}: {count}")
        
        if 'vendor_name' in df.columns:
            print(f"   • Unique Vendors: {df['vendor_name'].nunique()}")
            print(f"   • Top 5 Vendors:")
            top_vendors = df['vendor_name'].value_counts().head(5)
            for vendor, count in top_vendors.items():
                print(f"      - {vendor}: {count} items")
        
        if 'email_sender' in df.columns:
            print(f"   • Email Senders: {df['email_sender'].nunique()}")
        
    else:
        print("\n⚠️ No data extracted from emails")
    
    print("\n" + "=" * 80)
    print("✅ ALL OPERATIONS COMPLETED SUCCESSFULLY")
    print("=" * 80)

if __name__ == "__main__":
    main()