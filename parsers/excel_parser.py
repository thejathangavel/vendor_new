import pandas as pd
from .base_parser import BaseParser
import re
import os

class ExcelParser(BaseParser):
    def parse(self, file_path, metadata=None):
        quotes = []
        try:
            # Read Excel file
            try:
                if file_path.lower().endswith('.xls'):
                    df = pd.read_excel(file_path) # Use default/xlrd for legacy Excel
                else:
                    df = pd.read_excel(file_path, engine='openpyxl')
            except Exception as read_err:
                print(f"Standard read failed ({read_err}), attempting robust read...")
                try:
                    # Fallback 1: Openpyxl direct read
                    from openpyxl import load_workbook
                    wb = None
                    try:
                        wb = load_workbook(file_path, read_only=True, data_only=True)
                        ws = wb.active
                        data = ws.values
                        columns = next(data)
                        df = pd.DataFrame(data, columns=columns)
                    finally:
                        if wb: wb.close()
                except Exception as openpyxl_err:
                    print(f"Openpyxl read failed ({openpyxl_err}). Attempting xlrd...")
                    try:
                        # Fallback 2: xlrd (ignore extension check)
                        df = pd.read_excel(file_path, engine='xlrd')
                    except Exception as xlrd_err:
                        print(f"CRITICAL: Could not read Excel file. Format may be corrupt. ({xlrd_err})")
                        raise xlrd_err


            
            # Normalize Headers: lowercase, remove special chars
            df.columns = [str(col).strip().lower() for col in df.columns]
            
            filename = os.path.basename(file_path)
            
            for _, row in df.iterrows():
                # Initialize with standard keys
                quote = {
                    'vendor_name': metadata.get('vendor_name', ''),
                    'price': '',
                    'quantity': '',
                    'lead_time': '',
                    'part_number': '',
                    'vendor_email': metadata.get('vendor_email', ''),
                    'source_file': filename
                }
                
                # Heuristic Column Matching
                for col in df.columns:
                    val = str(row[col]) if pd.notna(row[col]) else ""
                    
                    if 'vendor' in col and 'name' in col:
                        quote['vendor_name'] = val
                    elif 'vendor' in col and 'email' in col:
                        quote['vendor_email'] = val
                    elif any(k in col for k in ['part', 'item', 'sku']):
                        quote['part_number'] = val
                    elif any(k in col for k in ['price', 'cost', 'rate']):
                        # Extract number
                        match = re.search(r'[\d,.]+', val)
                        if match: quote['price'] = match.group()
                    elif any(k in col for k in ['qty', 'quantity', 'count']):
                        match = re.search(r'[\d]+', val)
                        if match: quote['quantity'] = match.group()
                    elif any(k in col for k in ['lead', 'time', 'delivery']):
                       match = re.search(r'[\d]+', val)
                       if match: quote['lead_time'] = match.group()
                
                # Only add if we have at least a part number or price
                if quote['part_number'] or quote['price']:
                    quotes.append(quote)
            
            # Fallback: If no attributes found via columns, try "Excel Form" mode
            # Scan entire dataframe for Key-Value pairs (e.g. cell A1="Price", cell B1="100")
            if not quotes:
                print("  No table data found in Excel, reloading without headers for Form/KV extraction...")
                # Reload with header=None to see the first row
                try:
                    df = pd.read_excel(file_path, header=None, engine='openpyxl')
                except:
                    # If reload fails, just use current DF (imperfect but safe)
                    pass
                    
                kv_quote = self._extract_kv_from_dataframe(df, metadata, filename)
                if kv_quote:
                    quotes.append(kv_quote)


        except Exception as e:
            print(f"Excel Parsing Error: {e}")
            
        return quotes

    def _extract_kv_from_dataframe(self, df, metadata, filename):
        quote = {
            'vendor_name': metadata.get('vendor_name', ''),
            'price': '',
            'quantity': '',
            'lead_time': '',
            'part_number': '',
            'vendor_email': metadata.get('vendor_email', ''),
            'source_file': filename
        }
        
        # Convert entire DF to string to search
        # We'll just iterate over all values simply
        for r_idx, row in df.iterrows():
            for c_idx, val in enumerate(row):
                if pd.isna(val): continue
                cell_str = str(val).strip().lower()
                
                # Look for keys. Value is usually in next column (c_idx + 1) OR further if empty
                if c_idx + 1 < len(row):
                    next_val = ""
                    # Search forward for first non-NA value
                    for next_c in range(c_idx+1, len(row)):
                        curr = row.iloc[next_c]
                        if pd.notna(curr) and str(curr).strip() and str(curr).strip() != ":":
                             next_val = str(curr)
                             break
                    
                    if not next_val: continue

                    if 'vendor' in cell_str and 'name' in cell_str:
                         quote['vendor_name'] = next_val
                    elif 'part' in cell_str or 'item' in cell_str: # Matches part_number:
                         quote['part_number'] = next_val
                    elif 'price' in cell_str or 'cost' in cell_str:
                         quote['price'] = next_val
                    elif 'qty' in cell_str or 'quantity' in cell_str:
                         quote['quantity'] = next_val


        # Clean up price (remove currency symbols)
        if quote['price']:
            import re
            m = re.search(r'[\d\.,]+', str(quote['price']))
            if m: quote['price'] = m.group()

        if quote['part_number'] or quote['price']:
            return quote
        return None

