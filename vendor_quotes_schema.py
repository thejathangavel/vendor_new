# show_mongodb.py - SIMPLE VERSION
from pymongo import MongoClient

def show_mongodb_data():
    print("📊 SHOWING MONGODB DATA")
    print("=" * 60)
    
    try:
        # Connect to MongoDB
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=3000)
        client.admin.command('ping')
        print("✅ Connected to MongoDB")
        
        # List databases
        databases = client.list_database_names()
        print(f"📁 Databases: {databases}")
        
        # Connect to vendor_quotes_db
        if 'vendor_quotes_db' in databases:
            db = client['vendor_quotes_db']
            
            # List collections
            collections = db.list_collection_names()
            print(f"📊 Collections in vendor_quotes_db: {collections}")
            
            # Show vendor_quotes collection
            if 'vendor_quotes' in collections:
                collection = db['vendor_quotes']
                
                # Count documents
                count = collection.count_documents({})
                print(f"\n📈 Total documents in vendor_quotes: {count}")
                
                # Get all documents
                quotes = list(collection.find())
                
                if quotes:
                    print("\n" + "="*80)
                    print("ALL QUOTES IN MONGODB:")
                    print("="*80)
                    
                    for i, quote in enumerate(quotes, 1):
                        print(f"\nQUOTE #{i}:")
                        print(f"  ID: {quote.get('_id')}")
                        print(f"  Vendor: {quote.get('vendor_name', 'N/A')}")
                        print(f"  Part #: {quote.get('part_number', 'N/A')}")
                        print(f"  Price: ${quote.get('price', 'N/A')}")
                        print(f"  Quantity: {quote.get('quantity', 'N/A')}")
                        
                        # Check if it's one of your existing records
                        vendor = quote.get('vendor_name', '')
                        if 'Keerthi' in vendor or 'Theja' in vendor:
                            print(f"  ⭐ EXISTING RECORD")
                        
                else:
                    print("📭 No quotes found in the collection")
            else:
                print("❌ 'vendor_quotes' collection not found")
        else:
            print("❌ 'vendor_quotes_db' database not found")
            
        client.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MongoDB is running")
        print("2. Run: mongod (in terminal)")
        print("3. Or run: net start MongoDB (in Windows CMD as admin)")

if __name__ == "__main__":
    show_mongodb_data()