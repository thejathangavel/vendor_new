# table_generator.py - FIXED
import pandas as pd
import os
from datetime import datetime

class SimpleTableGenerator:
    def __init__(self, output_folder="data/output"):
        os.makedirs(output_folder, exist_ok=True)
        self.output_folder = output_folder
    
    def create_vendor_table(self, vendor_data_list):
        if not vendor_data_list:
            return None
        
        df = pd.DataFrame(vendor_data_list)
        
        # Ensure columns
        required = ['vendor_name', 'vendor_email', 'email_subject', 
                   'part_number', 'price', 'quantity', 'lead_time']
        for col in required:
            if col not in df.columns:
                df[col] = ''
        
        # Convert price to float for sorting
        df['price_num'] = df['price'].apply(
            lambda x: float(str(x).replace(',', '').replace('$', '')) 
            if str(x).replace('.', '').isdigit() else 0
        )
        
        # Convert quantity to integer - CRITICAL: NO DIVISION!
        def convert_qty(q):
            try:
                q_str = str(q).replace(',', '').strip()
                if q_str:
                    return int(float(q_str))  # float first to handle "25.0"
                return 0
            except:
                return 0
        
        df['quantity_num'] = df['quantity'].apply(convert_qty)
        df['extracted_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Sort by price
        df = df.sort_values('price_num', ascending=True)
        
        # Create display version with formatting
        display_df = df.copy()
        display_df['price'] = display_df['price_num'].apply(lambda x: f"${x:,.2f}" if x > 0 else 'N/A')
        display_df['quantity'] = display_df['quantity_num'].apply(lambda x: f"{x:,}" if x > 0 else 'N/A')
        
        # Save to Excel
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"vendor_quotes_{timestamp}.xlsx"
        filepath = os.path.join(self.output_folder, filename)
        
        # Save both numeric and display versions
        save_df = df.copy()
        save_df['price'] = save_df['price_num']
        save_df['quantity'] = save_df['quantity_num']
        save_df = save_df[['vendor_name', 'vendor_email', 'email_subject', 'part_number', 
                          'price', 'quantity', 'lead_time', 'extracted_at']]
        
        save_df.to_excel(filepath, index=False)
        
        print(f"✅ Excel saved: {filepath}")
        print(f"   Records: {len(df)}")
        
        # Display
        print("\n" + "="*80)
        print("VENDOR QUOTES")
        print("="*80)
        display_cols = ['vendor_name', 'part_number', 'price', 'quantity', 'lead_time']
        print(display_df[display_cols].to_string(index=False))
        print("="*80)
        
        # DEBUG: Show actual values
        print("\n📊 DEBUG - Actual values in Excel:")
        for i, row in save_df.iterrows():
            print(f"Row {i+1}: Qty={row['quantity']}, Price={row['price']}")
        
        return filepath
        