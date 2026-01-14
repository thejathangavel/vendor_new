"""
Show what PDFs were processed and what was extracted/rejected
"""
from dotenv import load_dotenv
load_dotenv()

from mongo_db import mongo_db

mongo_db.connect()

# Get all quotes
all_quotes = mongo_db.get_all_quotes(limit=300)

print(f"Total quotes in DB: {len(all_quotes)}\n")

# Group by source to see what was extracted
from collections import defaultdict
by_source = defaultdict(int)
by_extension = defaultdict(int)

for q in all_quotes:
    source = q.get('source_file', 'Unknown')
    by_source[source] += 1
    
    ext = source.split('.')[-1] if '.' in source else 'unknown'
    by_extension[ext] += 1

print("=" * 80)
print("QUOTES BY FILE TYPE")
print("=" * 80)
for ext, count in sorted(by_extension.items()):
    print(f"  .{ext}: {count} quotes")

print("\n" + "=" * 80)
print("QUOTES BY SOURCE FILE (showing PDF files)")
print("=" * 80)

pdf_sources = {k: v for k, v in by_source.items() if k.lower().endswith('.pdf')}

if pdf_sources:
    for source, count in sorted(pdf_sources.items()):
        print(f"  {source}: {count} quote(s)")
        
        # Show sample
        sample = [q for q in all_quotes if q.get('source_file') == source][0]
        print(f"    Part: {sample.get('part_number')}, Price: {sample.get('price')}, Qty: {sample.get('quantity')}")
else:
    print("  ⚠️ NO PDF QUOTES FOUND!")
    print("\n  This means PDFs are either:")
    print("    1. Not being extracted (check System Log)")
    print("    2. Being rejected by validation")
    print("    3. Not being sent to the email")

print("\n" + "=" * 80)
print("RECOMMENDATIONS")
print("=" * 80)
print("Check the System Log in the UI during extraction for messages like:")
print("  ⛔ Rejected quote from... (validation blocking)")
print("  ⛔ Skipping blacklisted file... (file in blacklist)")
print("  📝 Using regex extraction... (extraction happening)")
print("  Extracted X quotes from... (success)")
