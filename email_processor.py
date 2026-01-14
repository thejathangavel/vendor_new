
"""
COMPLETE EMAIL PROCESSOR (MongoDB Version)
Refactored to use centralized EmailService and MongoDBHandler.
"""
import imaplib
import email
import hashlib
from mongo_db import mongo_db
from email_service import EmailService

class CompleteEmailProcessor:
    def __init__(self, db_name='vendor_quotes'):
        # db_name is ignored in favor of mongo_db singleton, but kept for signature compatibility
        self.db_handler = mongo_db

    def init_database(self):
        """No-op: MongoDB connects lazily"""
        self.db_handler.connect()
        print("✅ MongoDB initialized (legacy wrapper)")
    
    def process_all_emails(self, EMAIL_HOST, EMAIL_USER, EMAIL_PASS, days_back=30):
        """Legacy wrapper around EmailService.fetch_and_process"""
        print(f"🔄 processing emails via EmailService (MongoDB backend)")
        
        # Instantiate service on the fly
        service = EmailService(EMAIL_USER, EMAIL_PASS, self.db_handler)
        result = service.fetch_and_process(days_back)
        
        if "error" in result:
             print(f"❌ Error: {result['error']}")
             return []
        
        # Return a list of dicts to mimic old behavior if possible, 
        # though old return was different. 
        # This is a best-effort compatibility layer.
        return self.db_handler.get_all_quotes(limit=result.get('saved', 100))