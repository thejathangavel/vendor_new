"""
TEST SCRIPT - Verify extraction works
"""
from extractor import VendorDataExtractor

def test_extractor():
    print("🧪 TESTING EXTRACTOR")
    print("="*60)
    
    # Test email
    test_email = """
    Part Number: ABC-6788
    Price: $125.50
    Quantity: 1000 units
    Lead Time: 14 days
    Minimum Order: 100 units
    """
    
    print("Test Email:")
    print("-" * 40)
    print(test_email)
    print("-" * 40)
    
    # Extract
    extractor = VendorDataExtractor()
    result = extractor.extract_from_email(test_email)
    
    print("\n📊 EXTRACTED:")
    print(f"Part Number: {result['part_number']}")
    print(f"Price: ${result['price']}")
    print(f"Quantity: {result['quantity']}")
    print(f"Lead Time: {result['lead_time']} days")
    print(f"Min Order: {result['min_order']}")
    
    # Verify
    if (result['part_number'] == 'ABC-6788' and 
        result['price'] == '125.50' and
        result['quantity'] == '1000'):
        print("\n✅ TEST PASSED!")
    else:
        print("\n❌ TEST FAILED!")

if __name__ == "__main__":
    test_extractor()