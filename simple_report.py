# simple_report.py
import pandas as pd
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors

def generate_attachment_reports(extracted_data):
    """Simple function to generate reports"""
    if not extracted_data:
        print("⚠️ No data to generate reports")
        return None, None
    
    # Convert to DataFrame
    df = pd.DataFrame(extracted_data)
    
    print(f"\n📊 Creating reports for {len(df)} records...")
    
    # Create reports directory
    os.makedirs('reports', exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. Generate Excel
    excel_file = f"reports/email_data_{timestamp}.xlsx"
    try:
        df.to_excel(excel_file, index=False)
        print(f"✅ Excel saved: {excel_file}")
    except Exception as e:
        print(f"❌ Excel error: {e}")
        excel_file = None
    
    # 2. Generate PDF
    pdf_file = f"reports/email_data_{timestamp}.pdf"
    try:
        doc = SimpleDocTemplate(pdf_file, pagesize=letter)
        data = [df.columns.tolist()] + df.values.tolist()
        
        table = Table(data)
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ])
        table.setStyle(style)
        
        doc.build([table])
        print(f"✅ PDF saved: {pdf_file}")
    except Exception as e:
        print(f"❌ PDF error: {e}")
        pdf_file = None
    
    return excel_file, pdf_file