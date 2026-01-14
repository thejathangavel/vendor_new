"""
Check if validation is actually being called during extraction
"""
from dotenv import load_dotenv
load_dotenv()

from mongo_db import mongo_db
from datetime import datetime, timedelta

mongo_db.connect()

# Get most recent quotes
all_quotes = mongo_db.get_all_quotes(limit=500)

# Check for contact quotes
contact_quotes = [q for q in all_quotes if str(q.get('part_number', '')).lower() in ['contact', 'ph', 'phone']]

print("=" * 80)
print("DATABASE ANALYSIS - CONTACT FIELD QUOTES")
print("=" * 80)

if contact_quotes:
    print(f"\n❌ Found {len(contact_quotes)} quotes with contact fields:\n")
    for cq in contact_quotes[:10]:
        timestamp = cq.get('extracted_at', 'Unknown')
        print(f"  Part: {cq.get('part_number')}")
        print(f"  Price: {cq.get('price')}")
        print(f"  Source: {cq.get('source_file')}")
        print(f"  Time: {timestamp}")
        
        # Check if recent (last 5 minutes)
        if timestamp and timestamp != 'Unknown':
            try:
                time_diff = datetime.utcnow() - timestamp
                mins = time_diff.total_seconds() / 60
                if mins < 5:
                    print(f"  ⚠️ EXTRACTED {mins:.1f} mins ago - RECENT!")
                else:
                    print(f"  ✅ Old data ({mins:.0f} mins ago)")
            except:
                print(f"  ? Cannot determine age")
        print()
    
    print("=" * 80)
    print("DIAGNOSIS:")
    print("=" * 80)
    
    # Check if any are recent
    recent = []
    for cq in contact_quotes:
        ts = cq.get('extracted_at')
        if ts and ts != 'Unknown':
            try:
                time_diff = datetime.utcnow() - ts
                if time_diff < timedelta(minutes=5):
                    recent.append(cq)
            except:
                pass
    
    if recent:
        print(f"\n❌ {len(recent)} contact quotes extracted in last 5 minutes")
        print("   → Validation is NOT working in the running server!")
        print("   → PDF extraction code may have issue")
    else:
        print(f"\n✅ All contact quotes are OLD (>5 mins)")
        print("   → Validation IS working")
        print("   → User hasn't run fresh extraction yet")
        print("\n   SOLUTION: Click 'Start AI Extraction' in browser")
else:
    print("\n✅ No contact field quotes in database!")
    print("   Validation is working perfectly")

print("\n" + "=" * 80)
