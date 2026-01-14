
import sys
# Mock the EmailService and API response logic
from api import extraction_progress

print("Testing Incremental Updates...")

# Simulate extraction job callback logic
def update_progress(percent, message, quotes=None):
    extraction_progress['percent'] = percent
    extraction_progress['message'] = message
    
    if quotes:
        current_results = extraction_progress['results']
        current_results.extend(quotes)
        extraction_progress['results'] = current_results
        
        extraction_progress['stats']['quotes'] = len(current_results)
        extraction_progress['stats']['vendors'] = len(set(q.get('vendor_name', '') for q in current_results))
    
    print(f"Callback ({percent}%): Results count={len(extraction_progress['results'])}")

# 1. Initial State
print(f"Initial: {len(extraction_progress['results'])}")

# 2. First Update (10%)
update_progress(10, "Connecting...", [])
if len(extraction_progress['results']) == 0:
    print("✅ Initial update ok")
else:
    print("❌ Failed initial update")

# 3. Found Quote (50%)
quote1 = [{'vendor_name': 'TestVendor', 'source_file': 'test.pdf'}]
update_progress(50, "Found quote", quote1)

if len(extraction_progress['results']) == 1:
     print("✅ Incremental update worked (1 quote)")
else:
     print(f"❌ Failed incremental update. Count: {len(extraction_progress['results'])}")

# 4. Found More (80%)
quote2 = [{'vendor_name': 'TestVendor2', 'source_file': 'test2.xls'}]
update_progress(80, "Found another", quote2)

if len(extraction_progress['results']) == 2:
     print("✅ Second incremental update worked (2 quotes)")
else:
     print(f"❌ Failed second update. Count: {len(extraction_progress['results'])}")

print("Verification complete.")
