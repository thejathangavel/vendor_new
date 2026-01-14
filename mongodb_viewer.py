"""
View MongoDB data anytime
"""
from mongodb_handler import MongoDBHandler

def main():
    print("="*60)
    print("👁️  MONGODB DATA VIEWER")
    print("="*60)
    
    mongodb = MongoDBHandler()
    
    if not mongodb.connect():
        return
    
    mongodb.display_table()
    mongodb.close()

if __name__ == "__main__":
    main()