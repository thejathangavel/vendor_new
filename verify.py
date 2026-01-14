import imaplib

print("🔍 Verifying IMAP connection...")

try:
    # Connect to Gmail
    mail = imaplib.IMAP4_SSL('imap.gmail.com', 993)
    
    # Login with YOUR credentials
    mail.login('calbuy2@gmail.com', 'wefnapphffwcfuyo')
    
    print("✅ IMAP Login SUCCESSFUL!")
    
    # List available folders
    status, folders = mail.list()
    if status == 'OK':
        print("📁 Available folders:")
        for folder in folders[:3]:  # Show first 3
            print(f"   - {folder.decode()}")
    
    # Check inbox
    mail.select('inbox')
    status, count = mail.search(None, 'ALL')
    if status == 'OK':
        email_ids = count[0].split()
        print(f"📧 Emails in inbox: {len(email_ids)}")
    
    mail.logout()
    print("🎉 IMAP is WORKING PERFECTLY!")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    print("\nCommon fixes:")
    print("1. Wait 5 minutes after enabling IMAP")
    print("2. Use App Password (16 characters)")
    print("3. Remove spaces from app password: 'abcd efgh' → 'abcdefgh'")