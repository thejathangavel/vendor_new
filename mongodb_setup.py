"""
Setup MongoDB - Run this FIRST
"""
from pymongo import MongoClient

def setup_mongodb():
    print("🔧 MONGODB SETUP")
    print("="*60)
    
    try:
        # Connect
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=3000)
        client.admin.command('ping')
        print("✅ MongoDB is running!")
        
        # Create database and collection
        db = client['vendor_quotes_db']
        quotes = db['quotes']
        
        # Create index
        quotes.create_index([('vendor_email', 1), ('part_number', 1)], unique=False)
        
        print("✅ Database 'vendor_quotes_db' created")
        print("✅ Collection 'quotes' created")
        
        # Show stats
        count = quotes.count_documents({})
        print(f"✅ Currently has {count} documents")
        
        client.close()
        print("\n🎉 MongoDB setup complete!")
        print("\nNext: Run 'python run_mongodb.py'")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n🔧 Install MongoDB Compass from:")
        print("https://www.mongodb.com/try/download/compass")

if __name__ == "__main__":
    setup_mongodb()