"""
Check database timestamps to see if data is old or new
"""
from dotenv import load_dotenv
load_dotenv()
from mongo_db import mongo_db
from datetime import datetime, timedelta

mongo_db.connect()
all_quotes = mongo_db.get_all_quotes(limit=500)

print("=" * 80)
print("DATABASE TIMESTAMP ANALYSIS")
print("=" * 80)

# Check for contact field quotes
contact_quotes = [q for q in all_quotes if str(q.get('part_number', '')).lower() in ['contact', 'ph', 'phone']]

if contact_quotes:
    print(f"\n❌ Found {len(contact_quotes)} quotes with contact fields:")
    for cq in contact_quotes:
        timestamp = cq.get('extracted_at', 'Unknown')
        print(f"  - {cq.get('source_file')}: {timestamp}")
    
    # Check if they're recent (within last 5 minutes)
    recent = []
    for cq in contact_quotes:
        ts = cq.get('extracted_at')
        if ts:
            try:
                # ts is datetime object
                time_diff = datetime.utcnow() - ts
                if time_diff < timedelta(minutes=5):
                    recent.append(cq)
            except:
                pass
    
    if recent:
        print(f"\n❌ {len(recent)} contact quotes are RECENT (extracted in last 5 min)")
        print("   → Validation is NOT working!")
    else:
        print(f"\n✅ All contact quotes are OLD")
        print("   → User hasn't re-extracted yet, looking at old data")
else:
    print("\n✅ No contact field quotes in database!")

# Check most recent extraction time
if all_quotes:
    newest = max(all_quotes, key=lambda q: q.get('extracted_at', datetime.min))
    print(f"\n Most recent quote extracted: {newest.get('extracted_at')}")
    print(f" From: {newest.get('source_file')}")
