#!/usr/bin/env python3
"""
MONGODB REPORT GENERATOR
Generates Excel and PDF reports from MongoDB
"""
import pandas as pd
import os
from datetime import datetime
from fpdf import FPDF
from pymongo import MongoClient

class MongoDBReportGenerator:
    def __init__(self, db_name='vendor_quotes_db'):
        self.db_name = db_name
        self.reports_dir = 'reports'
        self.client = None
        self.db = None
        
        # Create reports directory
        os.makedirs(self.reports_dir, exist_ok=True)
        self.connect_mongodb()
    
    def connect_mongodb(self):
        """Connect to MongoDB"""
        try:
            self.client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
            self.client.admin.command('ping')
            self.db = self.client[self.db_name]
            print("✅ Connected to MongoDB for reporting")
        except Exception as e:
            print(f"❌ MongoDB connection failed: {e}")
            raise
    
    def generate_all_reports(self):
        """Generate both Excel and PDF reports"""
        print("📊 Generating reports from MongoDB...")
        
        # Generate Excel report
        excel_file = self.generate_excel_report()
        
        # Generate PDF report
        pdf_file = self.generate_pdf_report()
        
        return excel_file, pdf_file
    
    def generate_excel_report(self):
        """Generate Excel report"""
        try:
            # Get all data from MongoDB
            cursor = self.db.vendor_quotes.find({})
            data = list(cursor)
            
            if not data:
                print("❌ No data in MongoDB for Excel report")
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Remove MongoDB _id column
            if '_id' in df.columns:
                df = df.drop(columns=['_id'])
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            excel_file = os.path.join(self.reports_dir, f'mongodb_vendor_report_{timestamp}.xlsx')
            
            # Save to Excel
            df.to_excel(excel_file, index=False)
            print(f"✅ Excel report saved: {excel_file}")
            print(f"   Total records: {len(df)}")
            
            return excel_file
            
        except Exception as e:
            print(f"❌ Error generating Excel: {e}")
            return None
    
    def generate_pdf_report(self):
        """Generate PDF report"""
        try:
            # Get data for PDF
            cursor = self.db.vendor_quotes.find({}).limit(50)  # First 50 records
            data = list(cursor)
            
            if not data:
                print("❌ No data for PDF report")
                return None
            
            # Create PDF
            pdf = FPDF()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.add_page()
            
            # Title
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(200, 10, "Vendor Quotes Report (MongoDB)", ln=True, align='C')
            pdf.ln(5)
            
            # Summary
            pdf.set_font("Arial", '', 10)
            pdf.cell(200, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
            pdf.cell(200, 6, f"Total quotes: {self.db.vendor_quotes.count_documents({})}", ln=True)
            pdf.ln(10)
            
            # Table header
            pdf.set_font("Arial", 'B', 10)
            headers = ['Vendor', 'Item', 'Price', 'Qty', 'Date', 'Source']
            col_widths = [35, 40, 20, 15, 25, 25]
            
            for i, header in enumerate(headers):
                pdf.cell(col_widths[i], 10, header, border=1, align='C')
            pdf.ln()
            
            # Table data
            pdf.set_font("Arial", '', 8)
            for record in data[:30]:  # First 30 records
                # Vendor
                vendor = str(record.get('vendor_name', ''))[:20]
                pdf.cell(col_widths[0], 8, vendor, border=1)
                
                # Item
                item = str(record.get('item_name', ''))[:25]
                pdf.cell(col_widths[1], 8, item, border=1)
                
                # Price
                price = str(record.get('price', ''))[:10]
                pdf.cell(col_widths[2], 8, price, border=1, align='C')
                
                # Quantity
                qty = str(record.get('quantity', ''))[:8]
                pdf.cell(col_widths[3], 8, qty, border=1, align='C')
                
                # Date
                date_str = str(record.get('email_date', ''))[:15]
                pdf.cell(col_widths[4], 8, date_str, border=1)
                
                # Source
                source = str(record.get('source_type', ''))[:10]
                pdf.cell(col_widths[5], 8, source, border=1)
                pdf.ln()
            
            # Save PDF
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            pdf_file = os.path.join(self.reports_dir, f'mongodb_summary_{timestamp}.pdf')
            pdf.output(pdf_file)
            
            print(f"✅ PDF report saved: {pdf_file}")
            return pdf_file
            
        except Exception as e:
            print(f"❌ Error generating PDF: {e}")
            return None

if __name__ == "__main__":
    # Test the report generator
    generator = MongoDBReportGenerator()
    excel, pdf = generator.generate_all_reports()
    
    if excel:
        print(f"\n📊 Excel: {excel}")
    if pdf:
        print(f"📄 PDF: {pdf}")