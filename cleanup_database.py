"""
Clean bad data from database
Removes entries where part_number is a contact field
"""
from dotenv import load_dotenv
load_dotenv()

from mongo_db import mongo_db

print("=" * 80)
print("DATABASE CLEANUP: Removing Contact Field Entries")
print("=" * 80)

# Connect
if not mongo_db.connect():
    print("❌ Cannot connect to MongoDB")
    exit(1)

# Get current data
all_quotes = mongo_db.get_all_quotes(limit=1000)
print(f"\nTotal quotes in DB: {len(all_quotes)}")

# Identify bad entries
invalid_part_numbers = ['contact', 'phone', 'ph', 'email', 'address', 'fax', 'tel', '']
bad_quotes = [
    q for q in all_quotes 
    if str(q.get('part_number', '')).lower() in invalid_part_numbers
]

print(f"Bad entries found: {len(bad_quotes)}")

if bad_quotes:
    print("\nBad entries:")
    for q in bad_quotes[:10]:  # Show first 10
        print(f"  - Vendor: {q.get('vendor_name')}, Part: {q.get('part_number')}, Source: {q.get('source_file')}")
    
    response = input(f"\nDelete {len(bad_quotes)} bad entries? (yes/no): ")
    
    if response.lower() == 'yes':
        # Delete by part_number
        for part in invalid_part_numbers:
            mongo_db.collection.delete_many({'part_number': part})
            mongo_db.collection.delete_many({'part_number': part.capitalize()})
            mongo_db.collection.delete_many({'part_number': part.upper()})
        
        print(f"\n✅ Deleted bad entries")
        
        # Verify
        remaining = mongo_db.get_all_quotes(limit=1000)
        print(f"✅ Remaining quotes: {len(remaining)}")
    else:
        print("❌ Cancelled")
else:
    print("✅ No bad entries found")

print("\n" + "=" * 80)
