#!/usr/bin/env python3
"""
Email Parser for Vendor Intelligence Platform
"""
import imaplib
import email
import os
import json
from datetime import datetime, timedelta
import re
from email.header import decode_header

def save_to_json(quotes, filename="parsed_quotes.json"):
    """Save parsed quotes to JSON file"""
    data = {
        "timestamp": datetime.now().isoformat(),
        "total_quotes": len(quotes),
        "quotes": quotes
    }
    
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"✅ Data saved to {filename}")
    return filename

def extract_vendor_name(from_header):
    """Extract vendor name from email header"""
    name = re.sub(r'<[^>]+>', '', from_header)
    name = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '', name)
    name = re.sub(r'["\']', '', name)
    name = name.strip()
    
    if not name:
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', from_header)
        if email_match:
            username = email_match.group(0).split('@')[0]
            name = username.replace('.', ' ').title()
    
    return name if name else "Unknown Vendor"

def extract_quote_data(text, source="email"):
    """Extract quote data from text"""
    data = {
        'vendor': '',
        'part_number': '',
        'quantity': '',
        'price': '',
        'source': source
    }
    
    if not text:
        return data
    
    text_upper = str(text).upper()
    
    # Extract part number patterns
    part_patterns = [
        r'(?:PART\s*(?:NO|#|NUMBER)?|ITEM\s*(?:NO|#|NUMBER)?)[\s:]*([A-Z0-9\-\.]{3,30})',
        r'\b([A-Z]{2,4}[\-\s]?\d{3,8}[A-Z]?)\b',
        r'\b(\d{3,6}[\-\s]?[A-Z]{1,3})\b',
    ]
    
    for pattern in part_patterns:
        match = re.search(pattern, text_upper)
        if match:
            data['part_number'] = match.group(1)
            break
    
    # Extract quantity
    qty_match = re.search(r'QUANTITY[\s:]*(\d+(?:,\d+)*)', text_upper)
    if qty_match:
        data['quantity'] = qty_match.group(1).replace(',', '')
    
    # Extract price
    price_match = re.search(r'PRICE[\s:]*[\$]?\s*([\d,]+\.?\d*)', text_upper)
    if price_match:
        data['price'] = f"${price_match.group(1)}"
    
    return data

def parse_email(msg, vendor_name):
    """Parse a single email for quote data"""
    quotes = []
    
    try:
        # Get email body
        body_text = ""
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))
                
                if "attachment" not in content_disposition.lower():
                    if content_type == "text/plain":
                        try:
                            body_data = part.get_payload(decode=True)
                            if body_data:
                                body_text += body_data.decode('utf-8', errors='ignore')
                        except:
                            pass
        else:
            try:
                body_data = msg.get_payload(decode=True)
                if body_data:
                    body_text = body_data.decode('utf-8', errors='ignore')
            except:
                pass
        
        # Extract from email body
        if body_text:
            quote_data = extract_quote_data(body_text, "email")
            if quote_data['part_number'] or quote_data['price']:
                quote_data['vendor'] = vendor_name
                quotes.append(quote_data)
        
        return quotes
        
    except Exception as e:
        print(f"   ❌ Error parsing email: {e}")
        return []

def main():
    """Main function to parse emails"""
    print("=" * 70)
    print("VENDOR EMAIL PARSER")
    print("=" * 70)
    
    # Configuration
    EMAIL_HOST = 'imap.gmail.com'
    EMAIL_USER = 'calbuy2@gmail.com'  # Your email
    EMAIL_PASS = 'wefnapphffwcfuyo'   # Your app password
    DAYS_TO_SEARCH = 7
    
    all_quotes = []
    
    try:
        print(f"\n🔗 Connecting to {EMAIL_USER}...")
        mail = imaplib.IMAP4_SSL(EMAIL_HOST)
        mail.login(EMAIL_USER, EMAIL_PASS)
        print("✅ Connected successfully")
        
        mail.select('inbox')
        
        date_since = (datetime.now() - timedelta(days=DAYS_TO_SEARCH)).strftime("%d-%b-%Y")
        print(f"📅 Searching emails since: {date_since}")
        
        status, messages = mail.search(None, f'(SINCE "{date_since}")')
        
        if status != 'OK':
            print("❌ No emails found")
            return []
        
        email_ids = messages[0].split()
        print(f"📨 Found {len(email_ids)} emails")
        
        print("\n🔍 Processing emails...")
        
        for i, email_id in enumerate(email_ids[::-1], 1):
            try:
                status, msg_data = mail.fetch(email_id, '(RFC822)')
                
                if status != 'OK':
                    continue
                
                msg = email.message_from_bytes(msg_data[0][1])
                
                # Get sender info
                from_header = msg.get("From", "")
                vendor_name = extract_vendor_name(from_header)
                
                # Parse email
                email_quotes = parse_email(msg, vendor_name)
                
                if email_quotes:
                    all_quotes.extend(email_quotes)
                    print(f"   ✅ Found {len(email_quotes)} quote(s) from {vendor_name}")
                
            except Exception as e:
                print(f"   ❌ Error processing email: {e}")
                continue
        
        mail.logout()
        
        print(f"\n✅ Total quotes found: {len(all_quotes)}")
        
        # Save to JSON
        if all_quotes:
            save_to_json(all_quotes)
        
        return all_quotes
        
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        return []

if __name__ == "__main__":
    quotes = main()
    
    # Print JSON for frontend
    print("\n=== PARSED_DATA_JSON ===")
    print(json.dumps({"quotes": quotes}, indent=2))
    print("=== END_DATA ===")