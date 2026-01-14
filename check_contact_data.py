"""Check database for contact data being parsed as quotes"""
import requests

r = requests.get('http://localhost:5000/api/results')
data = r.json()
quotes = data.get('quotes', [])

print(f"Total quotes in DB: {len(quotes)}\n")

# Find quotes with suspicious data
suspicious = []
for q in quotes:
    part = str(q.get('part_number', '')).lower()
    price = str(q.get('price', ''))
    
    # Check if part number looks like contact field
    contact_keywords = ['contact', 'phone', 'ph', 'email', 'address', 'fax', 'tel']
    if any(kw in part for kw in contact_keywords):
        suspicious.append(q)
        continue
    
    # Check if price is too large (phone number)
    try:
        price_val = float(price.replace(',', ''))
        if price_val > 10000:
            suspicious.append(q)
    except:
        pass

print(f"Found {len(suspicious)} suspicious quotes:\n")
for i, q in enumerate(suspicious[:10], 1):
    print(f"{i}. Source: {q.get('source_file')}")
    print(f"   Part: {q.get('part_number')}")
    print(f"   Price: {q.get('price')}")
    print(f"   Qty: {q.get('quantity')}")
    print(f"   Vendor: {q.get('vendor_name')}\n")
