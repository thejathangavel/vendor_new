import os
import pandas as pd
from reportlab.pdfgen import canvas
from docx import Document
from mongo_db import mongo_db
from parsers import ExcelParser, PdfParser, DocxParser, EmailBodyParser
from datetime import datetime

# Setup
TEST_DIR = "test_samples"
os.makedirs(TEST_DIR, exist_ok=True)

def create_sample_files():
    print("Creating sample files...")
    
    # 1. Create Excel
    excel_data = {
        'vendor_name': ['pooja', 'Rahul'],
        'vendor_email': ['pooja@gmail.com', 'raahul@gmail.com'],
        'part_no': ['KEE-125', 'THE-123'],
        'quantity': [23, 21],
        'price': [3400, 6400],
        'lead_time': [3, 6]
    }
    df = pd.DataFrame(excel_data)
    df.to_excel(os.path.join(TEST_DIR, "sample.xlsx"), index=False)
    print("✅ Created sample.xlsx")

    # 2. Create PDF
    pdf_path = os.path.join(TEST_DIR, "sample.pdf")
    c = canvas.Canvas(pdf_path)
    c.drawString(100, 800, "vendor_name vendor_email quantity price lead_time part_number")
    c.drawString(100, 780, "Sam sam@gmail.com 12 4000 4 DEF-12")
    c.drawString(100, 760, "Alex Traders alex@traders.com 50 12500 7 AX-778")
    c.save()
    print("✅ Created sample.pdf")

    # 3. Create DOCX
    doc = Document()
    doc.add_paragraph("vendor_name vendor_email quantity price lead_time part_number")
    doc.add_paragraph("Sam sam@gmail.com 12 4000 4 DEF-12")
    doc.add_paragraph("Alex Traders alex@traders.com 50 12500 7 AX-778")
    doc.save(os.path.join(TEST_DIR, "sample.docx"))
    print("✅ Created sample.docx")

def verify_parsers():
    print("\nVerifying Parsers...")
    mongo_db.clear_database()
    
    # Metadata used for all
    metadata = {'vendor_name': 'TestVendor', 'vendor_email': 'test@test.com'}
    
    # 1. Test Excel
    parser = ExcelParser()
    quotes = parser.parse(os.path.join(TEST_DIR, "sample.xlsx"), metadata)
    print(f"Excel Quotes Found: {len(quotes)}")
    for q in quotes: mongo_db.save_quote(q)
    
    # 2. Test PDF
    parser = PdfParser()
    quotes = parser.parse(os.path.join(TEST_DIR, "sample.pdf"), metadata)
    print(f"PDF Quotes Found: {len(quotes)}")
    for q in quotes: mongo_db.save_quote(q)
    
    # 3. Test DOCX
    parser = DocxParser()
    quotes = parser.parse(os.path.join(TEST_DIR, "sample.docx"), metadata)
    print(f"DOCX Quotes Found: {len(quotes)}")
    for q in quotes: mongo_db.save_quote(q)
    
    # 4. Test Email Body
    parser = EmailBodyParser()
    sample_text = """
    Part Number: ABC-125
    Unit Price: $25.75
    Quantity Available: 1250 units
    Lead Time: 9 business days
    """
    quotes = parser.parse(sample_text, metadata)
    print(f"Email Body Quotes Found: {len(quotes)}")
    for q in quotes: mongo_db.save_quote(q)

    # Verify DB
    saved_quotes = mongo_db.get_all_quotes()
    print(f"\nTotal Quotes in MongoDB: {len(saved_quotes)}")
    if len(saved_quotes) > 0:
        print("✅ MongoDB Verification Successful")
        print(f"Sample Quote: {saved_quotes[0]}")
    else:
        print("❌ MongoDB Verification Failed")

if __name__ == "__main__":
    create_sample_files()
    verify_parsers()
