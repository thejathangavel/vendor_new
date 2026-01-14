import io
import pandas as pd
from imap_tools import MailBox, AND

# 1. Connect and Login
# Use an App Password if using Gmail or Outlook
with MailBox('imap.gmail.com').login('your_email@gmail.com', 'your_app_password') as mailbox:
    
    # 2. Fetch unseen emails
    for msg in mailbox.fetch(AND(seen=False)):
        for att in msg.attachments:
            
            # 3. Filter for Excel file types
            if att.filename.endswith(('.xlsx', '.xls')):
                print(f"Reading Excel file: {att.filename}")
                
                # 4. Load into Pandas directly from memory (bytes)
                excel_data = io.BytesIO(att.payload)
                df = pd.read_excel(excel_data)
                
                # Now you can work with the data (e.g., print first 5 rows)
                print(df.head())
