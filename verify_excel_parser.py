
import pandas as pd
import os
import sys
from parsers.excel_parser import ExcelParser

def create_valid_excel():
    df = pd.DataFrame([
        {'Vendor': 'Test Vendor', 'Part': 'TEST-123', 'Price': 100, 'Qty': 5}
    ])
    path = 'valid_test_file.xlsx'
    df.to_excel(path, index=False)
    return path

def verify_excel():
    print("--- Verifying Excel Parser ---")
    
    # 1. Test Valid File
    valid_path = create_valid_excel()
    print(f"\n[1] Testing Valid File: {valid_path}")
    try:
        p = ExcelParser()
        quotes = p.parse(valid_path, {'vendor_name': 'Test'})
        print(f"Quotes found: {len(quotes)}")
        for q in quotes:
            print(f"  {q}")
            
        if len(quotes) == 1:
            print("SUCCESS: Valid file parsed correctly.")
        else:
            print("FAILURE: Valid file yielded no quotes.")
    except Exception as e:
        print(f"FAILURE: Exception on valid file: {e}")
        import traceback
        traceback.print_exc()

    # 2. Test User's 'details.xlsx'
    book_path = r'd:/calbuy/vendor_new/calbuy_attachments/details.xlsx'
    print(f"\n[2] Testing User File: {book_path}")
    if os.path.exists(book_path):
        try:
            # Debug: what are the columns?
            df = pd.read_excel(book_path, engine='openpyxl')
            print(f"Columns in details.xlsx: {df.columns.tolist()}")
            
            p = ExcelParser()
            quotes = p.parse(book_path, {'vendor_name': 'Debug'})

            print(f"Quotes found: {len(quotes)}")
            for q in quotes:
                print(f"  {q}")
        except Exception as e:
            print(f"Expected Error on details.xlsx: {e}")
    else:
        print("details.xlsx not found.")

if __name__ == "__main__":
    with open('verify_excel_output.txt', 'w', encoding='utf-8') as f:
        sys.stdout = f
        verify_excel()
