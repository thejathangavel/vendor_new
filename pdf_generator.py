# # pdf_generator.py - ADD THIS FUNCTION
# from reportlab.lib.pagesizes import letter
# from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
# from reportlab.lib import colors

# def export_to_pdf(df, filename='combined_vendor_data.pdf'):
#     if df.empty:
#         print("No data to export.")
#         return
    
#     doc = SimpleDocTemplate(filename, pagesize=letter)
#     data = [df.columns.tolist()] + df.values.tolist()
    
#     table = Table(data)
#     style = TableStyle([
#         ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
#         ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
#         ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
#         ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#         ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
#         ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
#         ('GRID', (0, 0), (-1, -1), 1, colors.black)
#     ])
#     table.setStyle(style)
    
#     doc.build([table])
#     print(f"PDF file saved as {filename}")
# # pdf_generator.py - UPDATED
# import pandas as pd
# from reportlab.lib import colors
# from reportlab.lib.pagesizes import letter, landscape
# from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
# from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# from reportlab.lib.units import inch
# from datetime import datetime
# import os

# class PDFTableGenerator:
#     def __init__(self, output_dir="reports"):
#         self.output_dir = output_dir
#         os.makedirs(output_dir, exist_ok=True)
    
#     def create_table_from_data(self, data_list):
#         """Create table with CORRECT quantities"""
#         df = pd.DataFrame(data_list)
        
#         # Ensure columns
#         required = ['vendor_name', 'vendor_email', 'email_subject', 
#                    'part_number', 'price', 'quantity', 'lead_time', 'extracted_at']
#         for col in required:
#             if col not in df.columns:
#                 df[col] = ''
        
#         df = df[required]
        
#         # Format price
#         def format_price(p):
#             try:
#                 if isinstance(p, str):
#                     p = p.replace(',', '').replace('$', '').strip()
#                 return f"${float(p):,.2f}"
#             except:
#                 return str(p)
        
#         # Format quantity - CRITICAL: NO DIVISION
#         def format_quantity(q):
#             try:
#                 if isinstance(q, str):
#                     q = q.replace(',', '').strip()
#                 # Convert to int (not float divided by anything)
#                 q_int = int(float(q))  # Handle "100.0" case
#                 return f"{q_int:,}"
#             except:
#                 return str(q)
        
#         df['price'] = df['price'].apply(format_price)
#         df['quantity'] = df['quantity'].apply(format_quantity)
        
#         # Format date
#         df['extracted_at'] = df['extracted_at'].apply(
#             lambda x: pd.to_datetime(x).strftime('%Y-%m-%d %H:%M:%S') 
#             if isinstance(x, str) else str(x)
#         )
        
#         return df
    
#     def generate_pdf(self, data_list):
#         """Generate PDF report"""
#         if not data_list:
#             print("⚠️ No data for PDF")
#             return None
        
#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         filename = f"vendor_quotes_{timestamp}.pdf"
#         filepath = os.path.join(self.output_dir, filename)
        
#         # Create document
#         doc = SimpleDocTemplate(
#             filepath,
#             pagesize=landscape(letter),
#             rightMargin=0.5*inch,
#             leftMargin=0.5*inch,
#             topMargin=0.5*inch,
#             bottomMargin=0.5*inch
#         )
        
#         # Build content
#         story = []
        
#         # Title
#         styles = getSampleStyleSheet()
#         title = Paragraph("Vendor Quotes Report", 
#                          ParagraphStyle('Title', parent=styles['Title'], fontSize=16, alignment=1))
#         subtitle = Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
#                            ParagraphStyle('Subtitle', parent=styles['Normal'], fontSize=10, alignment=1))
        
#         story.append(title)
#         story.append(subtitle)
#         story.append(Spacer(1, 0.25*inch))
        
#         # Create table
#         df = self.create_table_from_data(data_list)
#         table_data = [df.columns.tolist()] + df.values.tolist()
        
#         table = Table(table_data, repeatRows=1)
#         table.setStyle(TableStyle([
#             ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
#             ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
#             ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
#             ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#             ('FONTSIZE', (0, 0), (-1, 0), 10),
#             ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
#             ('BACKGROUND', (0, 1), (-1, -1), colors.white),
#             ('GRID', (0, 0), (-1, -1), 1, colors.grey),
#             ('ALIGN', (4, 1), (4, -1), 'RIGHT'),  # Price
#             ('ALIGN', (5, 1), (5, -1), 'RIGHT'),  # Quantity
#             ('FONTSIZE', (0, 1), (-1, -1), 9),
#             ('TOPPADDING', (0, 1), (-1, -1), 6),
#             ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
#         ]))
        
#         story.append(table)
        
#         # Footer
#         story.append(Spacer(1, 0.25*inch))
#         footer = Paragraph(f"Total Quotes: {len(data_list)} | Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
#                           ParagraphStyle('Footer', parent=styles['Normal'], fontSize=9, alignment=1))
#         story.append(footer)
        
#         # Build PDF
#         doc.build(story)
#         print(f"✅ PDF generated: {filepath}")
        
#         # Debug: Show first row quantities
#         if len(data_list) > 0:
#             print(f"   Sample quantity in PDF: {df.iloc[0]['quantity']}")
        
#         return filepath
    
#     def generate_excel(self, data_list):
#         """Generate Excel file"""
#         if not data_list:
#             return None
        
#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         filename = f"vendor_quotes_{timestamp}.xlsx"
#         filepath = os.path.join(self.output_dir, filename)
        
#         df = self.create_table_from_data(data_list)
#         df.to_excel(filepath, index=False)
        
#         print(f"✅ Excel generated: {filepath}")
        
#         # Debug output
#         print(f"   Total records: {len(df)}")
#         if len(df) > 0:
#             print(f"   First record quantity: {df.iloc[0]['quantity']}")
        
#         return filepath

# pdf_generator_enhanced.py
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime

def generate_pdf_with_excel_data(df, filename='vendor_report.pdf'):
    """
    Generate PDF report with Excel data
    """
    if df.empty:
        print("⚠️ No data to generate PDF")
        return None
    
    print(f"📄 Generating PDF: {filename}")
    
    # Create document
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        alignment=TA_CENTER,
        spaceAfter=12
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        alignment=TA_CENTER,
        spaceAfter=20
    )
    
    section_style = ParagraphStyle(
        'SectionStyle',
        parent=styles['Heading2'],
        fontSize=12,
        spaceBefore=20,
        spaceAfter=10
    )
    
    # Create story (elements to add to PDF)
    story = []
    
    # Title
    story.append(Paragraph("VENDOR QUOTES REPORT", title_style))
    story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", subtitle_style))
    story.append(Paragraph(f"Total Records: {len(df)}", subtitle_style))
    
    # Summary Section
    story.append(Paragraph("SUMMARY", section_style))
    
    # Calculate summary stats
    total_items = len(df)
    unique_vendors = df['vendor_name'].nunique() if 'vendor_name' in df.columns else 0
    
    summary_text = f"""
    <b>Total Items:</b> {total_items}<br/>
    <b>Unique Vendors:</b> {unique_vendors}<br/>
    <b>Data Sources:</b> Email Attachments + Excel Files<br/>
    """
    
    story.append(Paragraph(summary_text, styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Main Data Table
    story.append(Paragraph("VENDOR DETAILS", section_style))
    
    # Prepare table data
    table_data = []
    
    # Define columns to show
    display_columns = []
    possible_columns = [
        'vendor_name', 'vendor_email', 'part_number', 
        'price', 'quantity', 'lead_time', 'source'
    ]
    
    for col in possible_columns:
        if col in df.columns:
            display_columns.append(col)
    
    # Add headers
    table_data.append([col.replace('_', ' ').title() for col in display_columns])
    
    # Add data rows
    for _, row in df.iterrows():
        row_data = []
        for col in display_columns:
            value = row.get(col, '')
            # Format numeric values
            if col == 'price' and value:
                try:
                    value = f"${float(value):,.2f}"
                except:
                    pass
            elif col == 'quantity' and value:
                try:
                    value = f"{int(value):,}"
                except:
                    pass
            row_data.append(str(value))
        table_data.append(row_data)
    
    # Create table
    table = Table(table_data, repeatRows=1)
    
    # Style the table
    table.setStyle(TableStyle([
        # Header style
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Alternate row colors
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        # Zebra striping
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
    ]))
    
    story.append(table)
    story.append(Spacer(1, 20))
    
    # Vendor Summary Section
    if 'vendor_name' in df.columns:
        story.append(Paragraph("VENDOR SUMMARY", section_style))
        
        # Count items per vendor
        vendor_counts = df['vendor_name'].value_counts()
        vendor_table_data = [['Vendor', 'Number of Items']]
        
        for vendor, count in vendor_counts.items():
            vendor_table_data.append([vendor, str(count)])
        
        vendor_table = Table(vendor_table_data)
        vendor_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
        ]))
        
        story.append(vendor_table)
    
    # Build PDF
    try:
        doc.build(story)
        print(f"✅ PDF generated successfully: {filename}")
        return filename
    except Exception as e:
        print(f"❌ Error generating PDF: {e}")
        return None