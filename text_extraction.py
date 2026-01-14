# test_extraction.py
from email_processor import VendorEmailProcessor
from datetime import datetime

def test_extraction():
    print("🧪 Testing Part Number and Quantity Extraction")
    print("=" * 60)
    
    # Create processor without email config (we'll test extraction only)
    processor = VendorEmailProcessor({'email': '', 'password': ''})
    
    # Test email bodies
    test_emails = [
        {
            'body': """
            Dear Buyer,
            
            Thank you for your inquiry. Here is our quotation:
            
            Part Number: ABC-6788
            Price: $25.75 per unit
            Quantity: 1000 units
            Lead Time: 14 days
            
            Best regards,
            KeerthiSree Electronics
            """,
            'description': 'Normal quote with part number ABC-6788 and quantity 1000'
        },
        {
            'body': """
            QUOTATION
            
            Item: RESISTOR 10K OHM
            Part: 123-456
            Cost: $0.10 each
            Qty: 5000 pcs
            Delivery: 7 days
            
            Vendor: Global Parts Co
            """,
            'description': 'Quote with part 123-456 and quantity 5000'
        },
        {
            'body': """
            Hello,
            
            Please find our quote below:
            
            SKU: XYZ789
            Price: $150.00
            Quantity Required: 250 units
            Lead Time: 21 days
            
            Thanks,
            Tech Suppliers
            """,
            'description': 'Quote with SKU XYZ789 and quantity 250'
        },
        {
            'body': """
            Part: Number
            Price: $50
            Quantity: 10
            """,
            'description': 'Problematic email with "Part: Number" (should not extract "Number" as part number)'
        }
    ]
    
    for i, test in enumerate(test_emails, 1):
        print(f"\nTest {i}: {test['description']}")
        print("-" * 50)
        
        extracted = processor.extract_vendor_data(test['body'])
        
        print(f"Part Number: {extracted.get('part_number', 'Not found')}")
        print(f"Price: {extracted.get('price', 'Not found')}")
        print(f"Quantity: {extracted.get('quantity', 'Not found')}")
        print(f"Lead Time: {extracted.get('lead_time', 'Not found')}")
        
        # Add metadata
        extracted['vendor_name'] = extracted.get('vendor_name', 'Test Vendor')
        extracted['vendor_email'] = 'test@vendor.com'
        extracted['email_subject'] = f'Test Quote {i}'
        extracted['extracted_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Store for PDF generation
        if i == 1:
            sample_data = [extracted]
    
    # Generate PDF to test formatting
    print("\n" + "=" * 60)
    print("📄 Testing PDF Generation with Formatted Data")
    print("=" * 60)
    
    try:
        from pdf_generator import PDFTableGenerator
        from table_generator import SimpleTableGenerator
        
        pdf_gen = PDFTableGenerator()
        table_gen = SimpleTableGenerator()
        
        # Generate reports
        pdf_path = pdf_gen.generate_pdf(sample_data)
        excel_path = pdf_gen.generate_excel(sample_data)
        table_path = table_gen.create_vendor_table(sample_data)
        
        print(f"\n✅ Test Reports Generated:")
        print(f"   PDF: {pdf_path}")
        print(f"   Excel (detailed): {excel_path}")
        print(f"   Excel (simple): {table_path}")
        
        # Verify data
        print("\n📋 Verifying Data Formatting:")
        print(f"   Original Quantity: 1000")
        print(f"   Expected in PDF/Excel: 1,000 (with comma)")
        print(f"   Part Number should be: ABC-6788 (not 'NUMBER')")
        
    except Exception as e:
        print(f"❌ Error generating reports: {e}")

if __name__ == "__main__":
    test_extraction()