"""
Clean database and verify no contact fields remain
"""
from dotenv import load_dotenv
load_dotenv()

from mongo_db import mongo_db

mongo_db.connect()

# Delete ALL quotes with contact fields
invalid_parts = ['contact', 'phone', 'ph', 'email', 'address', 'fax', 'tel', '']

print("Cleaning database...")
for part in invalid_parts:
    result = mongo_db.collection.delete_many({'part_number': part})
    if result.deleted_count > 0:
        print(f"  Deleted {result.deleted_count} quotes with part_number='{part}'")
    
    # Case variations
    result = mongo_db.collection.delete_many({'part_number': part.capitalize()})
    if result.deleted_count > 0:
        print(f"  Deleted {result.deleted_count} quotes with part_number='{part.capitalize()}'")

# Also delete quotes with suspiciously large prices (phone numbers)
result = mongo_db.collection.delete_many({'price': {'$regex': r'^\d{6,}$'}})
if result.deleted_count > 0:
    print(f"  Deleted {result.deleted_count} quotes with phone-number-like prices")

quotes = mongo_db.get_all_quotes(limit=1000)
print(f"\n✅ Cleanup complete!")
print(f"✅ Remaining quotes: {len(quotes)}")

# Verify no contact fields
bad = [q for q in quotes if str(q.get('part_number', '')).lower() in invalid_parts]
if bad:
    print(f"⚠️ Warning: {len(bad)} quotes still have contact fields")
else:
    print(f"✅ No contact fields found!")
