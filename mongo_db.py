try:
    import pymongo
    HAS_PYMONGO = True
except ImportError:
    HAS_PYMONGO = False
from datetime import datetime
import os

class MongoDBHandler:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            if HAS_PYMONGO:
                cls._instance = super(MongoDBHandler, cls).__new__(cls)
                cls._instance.client = None
                cls._instance.db = None
                cls._instance.collection = None
            else:
                return DummyMongoDBHandler()
        return cls._instance

    def connect(self, uri="mongodb://localhost:27017/", db_name="vendor_quotes_db", collection_name="vendor_quotes"):
        """Connect to MongoDB"""
        try:
            if not self.client:
                print(f"🔗 Connecting to MongoDB at {uri}...")
                self.client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000)
                self.client.admin.command('ping') # Test connection
                self.db = self.client[db_name]
                self.collection = self.db[collection_name]
                print(f"✅ Connected to MongoDB: {db_name}.{collection_name}")
            return True
        except Exception as e:
            print(f"❌ MongoDB Connection Error: {e}")
            return False

    def save_quote(self, quote_data):
        """Save a single quote to the database"""
        if self.collection is None:
            if not self.connect():
                return None # Return None if connection fails (memory mode)
        
        try:
            # Add timestamp if missing
            if 'extracted_at' not in quote_data:
                quote_data['extracted_at'] = datetime.now()
            
            result = self.collection.insert_one(quote_data)
            return str(result.inserted_id)
        except Exception as e:
            print(f"❌ Error saving quote: {e}")
            return None

    def get_all_quotes(self, limit=100, sort_by='extracted_at', order=-1):
        """Get quotes with optional sorting and limiting"""
        if self.collection is None:
            if not self.connect():
                return []
        
        try:
            cursor = self.collection.find({}, {'_id': 0}).sort(sort_by, order).limit(limit)
            return list(cursor)
        except Exception as e:
            print(f"❌ Error fetching quotes: {e}")
            return []

    def clear_database(self):
        """Clear all data (useful for testing)"""
        if self.collection is not None:
            self.collection.delete_many({})
            print("🧹 Database cleared")

    def get_stats(self):
        """Get basic statistics"""
        if self.collection is None:
            return {}
        
        try:
            total_docs = self.collection.count_documents({})
            unique_vendors = len(self.collection.distinct('vendor_name'))
            return {
                'total_quotes': total_docs,
                'unique_vendors': unique_vendors
            }
        except Exception:
            return {}

class DummyMongoDBHandler:
    """Mock handler for when PyMongo is missing"""
    def connect(self, *args, **kwargs):
        print("⚠️ MongoDB not available (pymongo missing). Running in memory mode.")
        return False
    
    def save_quote(self, *args, **kwargs):
        return None
        
    def get_all_quotes(self, *args, **kwargs):
        return []
        
    def get_stats(self):
        return {}
    
    def clear_database(self):
        pass

# Global instance
mongo_db = MongoDBHandler()
