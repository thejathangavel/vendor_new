"""
Check what data is ACTUALLY in the database
Show which sources have good data vs bad data
"""
from dotenv import load_dotenv
load_dotenv()

from mongo_db import mongo_db

mongo_db.connect()

# Get all quotes
quotes = mongo_db.get_all_quotes(limit=200)

print(f"Total quotes in DB: {len(quotes)}\n")

# Group by source file
from collections import defaultdict
by_source = defaultdict(list)

for q in quotes:
    source = q.get('source_file', 'Unknown')
    by_source[source].append(q)

# Show summary by source
print("=" * 80)
print("QUOTES BY SOURCE FILE")
print("=" * 80)

for source, source_quotes in sorted(by_source.items()):
    print(f"\n{source} ({len(source_quotes)} quotes):")
    
    # Show first quote as sample
    if source_quotes:
        sample = source_quotes[0]
        part = sample.get('part_number', '')
        price = sample.get('price', '')
        qty = sample.get('quantity', '')
        vendor = sample.get('vendor_name', '')
        
        print(f"  Sample: Vendor={vendor}, Part={part}, Price={price}, Qty={qty}")
        
        # Check if it's bad data
        if part.lower() in ['contact', 'ph', 'phone', 'email']:
            print(f"  ❌ BAD DATA - has contact field as part number")
        else:
            print(f"  ✅ GOOD DATA")

# Find which sources have the "good" data like ACC-M21
print("\n" + "=" * 80)
print("LOOKING FOR GOOD PART NUMBERS (like ACC-M21, LKF-32, etc.)")
print("=" * 80)

good_patterns = ['ACC', 'LKF', 'ARX', 'TYU', 'ABV', 'SAR']
for q in quotes:
    part = q.get('part_number', '')
    if any(pattern in part for pattern in good_patterns):
        print(f"  ✅ Found: {part} from {q.get('source_file')}")
