"""
FIXED MongoDB Handler - Correct Collection checking
"""
from pymongo import MongoClient
from datetime import datetime
import re

class MongoDBHandler:
    def __init__(self):
        self.client = None
        self.db = None
        self.collection = None
        self.connected = False
    
    def connect(self):
        """Connect to MongoDB"""
        try:
            print("🔗 Connecting to MongoDB...")
            self.client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=3000)
            self.client.admin.command('ping')
            
            self.db = self.client['vendor_quotes_db']
            self.collection = self.db['quotes']
            self.connected = True
            
            print("✅ Connected to MongoDB: vendor_quotes_db.quotes")
            return True
            
        except Exception as e:
            print(f"❌ MongoDB Error: {e}")
            self.connected = False
            return False
    
    def save_vendor_quotes(self, vendor_quotes):
        """Save vendor quotes to MongoDB - FIXED"""
        # FIX: Check if collection is None (not bool)
        if self.collection is None:
            print("❌ MongoDB not connected")
            return False
        
        try:
            saved_count = 0
            
            for quote in vendor_quotes:
                # Extract vendor name from email
                vendor_email = quote.get('vendor_email', '')
                vendor_name = self.extract_vendor_name(vendor_email)
                
                # Create document
                doc = {
                    'vendor_name': vendor_name,
                    'vendor_email': self.extract_clean_email(vendor_email),
                    'part_number': quote.get('part_number', ''),
                    'price': quote.get('price', ''),
                    'quantity': quote.get('quantity', ''),
                    'lead_time': quote.get('lead_time', ''),
                    'min_order': quote.get('min_order', ''),
                    'email_subject': quote.get('email_subject', ''),
                    'extracted_date': datetime.now(),
                    'source': 'email_extraction'
                }
                
                # Remove empty fields
                doc = {k: v for k, v in doc.items() if v}
                
                # Save to MongoDB
                self.collection.insert_one(doc)
                saved_count += 1
            
            print(f"✅ Saved {saved_count} quotes to MongoDB")
            return True
            
        except Exception as e:
            print(f"❌ Error saving to MongoDB: {e}")
            return False
    
    def get_all_quotes(self):
        """Get all quotes from MongoDB"""
        if self.collection is None:
            return []
        
        try:
            quotes = list(self.collection.find({}, {'_id': 0}))
            return quotes
        except Exception as e:
            print(f"❌ Error fetching: {e}")
            return []
    
    def display_table(self):
        """Display MongoDB data in table format"""
        quotes = self.get_all_quotes()
        
        if not quotes:
            print("📭 No data in MongoDB")
            return
        
        print("\n" + "="*90)
        print("📋 VENDOR QUOTES FROM MONGODB")
        print("="*90)
        
        # Header
        print(f"\n{'No.':<4} {'Vendor':<20} {'Part No.':<15} {'Price':<12} {'Qty':<10} {'Lead':<10} {'Min':<10}")
        print("-" * 90)
        
        # Data rows
        for i, quote in enumerate(quotes, 1):
            vendor = quote.get('vendor_name', 'Unknown')[:18]
            part = quote.get('part_number', 'N/A')[:13]
            price = f"${quote.get('price', 'N/A')}" if quote.get('price') else 'N/A'
            qty = quote.get('quantity', 'N/A')
            lead = f"{quote.get('lead_time', 'N/A')}d" if quote.get('lead_time') else 'N/A'
            min_order = quote.get('min_order', '')
            
            print(f"{i:<4} {vendor:<20} {part:<15} {price:<12} {qty:<10} {lead:<10} {min_order:<10}")
        
        print("-" * 90)
        print(f"📊 Total records: {len(quotes)}")
    
    def extract_vendor_name(self, email_str):
        """Extract vendor name from email"""
        if '<' in email_str and '>' in email_str:
            name = email_str.split('<')[0].strip().strip('"\'')
            return name if name else "Unknown"
        return email_str.split('@')[0].title()
    
    def extract_clean_email(self, email_str):
        """Extract clean email address"""
        if '<' in email_str and '>' in email_str:
            match = re.search(r'<(.+?)>', email_str)
            if match:
                return match.group(1)
        return email_str
    
    def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()