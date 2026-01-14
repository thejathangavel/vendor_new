import pandas as pd
import numpy as np
from datetime import datetime
from pymongo import MongoClient
import os
import re
import glob
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import warnings
warnings.filterwarnings('ignore')

class MultiEmailVendorProcessor:
    def __init__(self, mongodb_uri="mongodb://localhost:27017/", db_name="vendor_quotes"):
        """Initialize the processor with MongoDB connection"""
        self.client = MongoClient(mongodb_uri)
        self.db = self.client[db_name]
        self.quotes_collection = self.db.quotes
        self.emails_collection = self.db.emails
        self.output_dir = "reports"
        
        # Create output directory if it doesn't exist
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        # Store all processed data
        self.all_quotes = []
        self.email_attachments = []
    
    def clean_column_names(self, df):
        """Clean and standardize column names"""
        cleaned_columns = {}
        for col in df.columns:
            if pd.isna(col):
                clean_name = 'unknown_column'
            else:
                clean_name = str(col).strip().lower()
                clean_name = re.sub(r'[^\w\s]', '', clean_name)
                clean_name = clean_name.replace(' ', '_')
            
            # Standardize column names
            if 'vendor' in clean_name:
                cleaned_columns[col] = 'vendor_name'
            elif 'part' in clean_name:
                cleaned_columns[col] = 'part_number'
            elif 'qty' in clean_name or 'quantity' in clean_name:
                cleaned_columns[col] = 'quantity'
            elif 'price' in clean_name:
                cleaned_columns[col] = 'price'
            elif 'lead' in clean_name and 'time' in clean_name:
                cleaned_columns[col] = 'lead_time'
            elif 'email' in clean_name:
                cleaned_columns[col] = 'vendor_email'
            elif 'mail' in clean_name or 'subject' in clean_name:
                cleaned_columns[col] = 'mail_subject'
            else:
                cleaned_columns[col] = clean_name
        
        df = df.rename(columns=cleaned_columns)
        return df
    
    def extract_vendor_info(self, combined_field):
        """Extract vendor name and email from combined field"""
        if pd.isna(combined_field):
            return None, None
        
        text = str(combined_field).strip()
        
        # Extract email using regex
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = re.findall(email_pattern, text)
        
        if emails:
            email = emails[0]
            vendor_name = text.replace(email, '').strip()
            # Clean up extra characters
            vendor_name = re.sub(r'[^\w\s]', ' ', vendor_name)
            vendor_name = re.sub(r'\s+', ' ', vendor_name).strip()
            return vendor_name, email
        
        return text, None
    
    def process_single_email(self, email_data, attachment_files):
        """Process a single email with its attachments"""
        email_id = email_data.get('email_id', f"email_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        sender = email_data.get('sender', 'Unknown')
        subject = email_data.get('subject', 'No Subject')
        received_date = email_data.get('received_date', datetime.now())
        
        print(f"\n📧 Processing Email: {subject}")
        print(f"   From: {sender}")
        print(f"   Date: {received_date}")
        print(f"   Attachments: {len(attachment_files)}")
        
        email_quotes = []
        
        # Store email metadata
        email_record = {
            'email_id': email_id,
            'sender': sender,
            'subject': subject,
            'received_date': received_date,
            'processed_at': datetime.now(),
            'attachment_count': len(attachment_files),
            'attachments': []
        }
        
        # Process each attachment
        for attachment_path in attachment_files:
            try:
                filename = os.path.basename(attachment_path)
                print(f"\n    📎 Processing attachment: {filename}")
                
                # Read Excel file
                try:
                    df = pd.read_excel(attachment_path, engine='openpyxl')
                except:
                    df = pd.read_excel(attachment_path)
                
                print(f"      📊 Rows: {len(df)}, Columns: {len(df.columns)}")
                
                # Clean column names
                df = self.clean_column_names(df)
                
                # Process each row
                for index, row in df.iterrows():
                    try:
                        # Extract vendor information
                        vendor_name = str(row.get('vendor_name', '')).strip()
                        if not vendor_name or vendor_name.lower() == 'nan':
                            continue
                        
                        # Extract email if combined
                        vendor_email = None
                        if pd.isna(row.get('vendor_email')) and '@' in vendor_name:
                            vendor_name, vendor_email = self.extract_vendor_info(vendor_name)
                        elif not pd.isna(row.get('vendor_email')):
                            vendor_email = str(row.get('vendor_email')).strip()
                        
                        # Extract part number
                        part_number = str(row.get('part_number', '')).strip() if not pd.isna(row.get('part_number')) else ''
                        
                        # Extract price
                        price_raw = row.get('price', 0)
                        price = 0.0
                        if not pd.isna(price_raw):
                            if isinstance(price_raw, str):
                                price = float(re.sub(r'[^\d.]', '', price_raw) or 0)
                            else:
                                price = float(price_raw)
                        
                        # Extract quantity
                        quantity_raw = row.get('quantity', 0)
                        quantity = 0
                        if not pd.isna(quantity_raw):
                            if isinstance(quantity_raw, str):
                                quantity = int(re.sub(r'[^\d]', '', quantity_raw) or 0)
                            else:
                                quantity = int(quantity_raw)
                        
                        # Extract lead time
                        lead_time_raw = row.get('lead_time', 0)
                        lead_time = 0
                        if not pd.isna(lead_time_raw):
                            if isinstance(lead_time_raw, str):
                                lead_time = int(re.sub(r'[^\d]', '', lead_time_raw) or 0)
                            else:
                                lead_time = int(lead_time_raw)
                        
                        # Create quote record
                        quote_record = {
                            'email_id': email_id,
                            'vendor_name': vendor_name,
                            'vendor_email': vendor_email,
                            'part_number': part_number,
                            'price': price,
                            'quantity': quantity,
                            'lead_time': lead_time,
                            'email_subject': subject,
                            'email_sender': sender,
                            'received_date': received_date,
                            'attachment_file': filename,
                            'processed_at': datetime.now(),
                            'row_index': index
                        }
                        
                        # Display in console
                        print(f"      ✓ {vendor_name}: {part_number} - ${price:.2f} x {quantity} ({lead_time} days)")
                        
                        email_quotes.append(quote_record)
                        self.all_quotes.append(quote_record)
                        
                    except Exception as row_error:
                        print(f"      ⚠️ Skipping row {index}: {row_error}")
                        continue
                
                # Store attachment info
                attachment_info = {
                    'filename': filename,
                    'path': attachment_path,
                    'row_count': len(df),
                    'processed_rows': len([q for q in email_quotes if q['attachment_file'] == filename])
                }
                email_record['attachments'].append(attachment_info)
                
                self.email_attachments.append({
                    'email_id': email_id,
                    'filename': filename,
                    'quote_count': len([q for q in email_quotes if q['attachment_file'] == filename])
                })
                
            except Exception as e:
                print(f"      ❌ Error processing {attachment_path}: {e}")
                continue
        
        # Save email record to MongoDB
        if email_quotes:
            email_record['quote_count'] = len(email_quotes)
            self.emails_collection.insert_one(email_record)
            
            # Save quotes to MongoDB
            self.quotes_collection.insert_many(email_quotes)
            
            print(f"\n   ✅ Email processed successfully!")
            print(f"   📊 Quotes extracted: {len(email_quotes)}")
        
        return email_quotes
    
    def process_multiple_emails(self, emails_data):
        """Process multiple emails"""
        print("\n" + "="*80)
        print("📨 PROCESSING MULTIPLE EMAILS")
        print("="*80)
        
        total_quotes = 0
        
        for i, email_data in enumerate(emails_data, 1):
            print(f"\n📁 Email {i}/{len(emails_data)}")
            
            attachment_files = email_data.get('attachments', [])
            if not attachment_files:
                print("   ⚠️ No attachments found, skipping...")
                continue
            
            email_quotes = self.process_single_email(email_data, attachment_files)
            total_quotes += len(email_quotes)
        
        print("\n" + "="*80)
        print(f"📈 PROCESSING COMPLETE")
        print(f"   Total Emails Processed: {len(emails_data)}")
        print(f"   Total Quotes Extracted: {total_quotes}")
        print("="*80)
        
        return total_quotes
    
    def generate_comprehensive_report(self):
        """Generate a comprehensive PDF report with ALL emails data"""
        if not self.all_quotes:
            print("⚠️ No quotes data to generate report!")
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_path = os.path.join(self.output_dir, f"all_vendor_quotes_{timestamp}.pdf")
        
        print(f"\n📄 Generating comprehensive report...")
        print(f"   Total quotes to include: {len(self.all_quotes)}")
        
        # Create PDF document
        doc = SimpleDocTemplate(pdf_path, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=20,
            alignment=1
        )
        
        subtitle_style = ParagraphStyle(
            'SubtitleStyle',
            parent=styles['Heading2'],
            fontSize=12,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=15
        )
        
        header_style = ParagraphStyle(
            'HeaderStyle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.white,
            alignment=1
        )
        
        # Title page
        title = Paragraph("VENDOR QUOTES COMPREHENSIVE REPORT", title_style)
        elements.append(title)
        
        elements.append(Spacer(1, 10))
        
        # Report summary
        summary_text = f"""
        <b>Report Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br/>
        <b>Total Emails Processed:</b> {len(set(q['email_id'] for q in self.all_quotes))}<br/>
        <b>Total Quotes:</b> {len(self.all_quotes)}<br/>
        <b>Total Vendors:</b> {len(set(q['vendor_name'] for q in self.all_quotes))}<br/>
        <b>Report Period:</b> All emails received
        """
        summary = Paragraph(summary_text, styles['Normal'])
        elements.append(summary)
        
        elements.append(Spacer(1, 30))
        
        # Email Summary Section
        email_summary_title = Paragraph("EMAILS PROCESSED", subtitle_style)
        elements.append(email_summary_title)
        
        # Get unique emails
        unique_emails = {}
        for quote in self.all_quotes:
            email_id = quote['email_id']
            if email_id not in unique_emails:
                unique_emails[email_id] = {
                    'subject': quote.get('email_subject', 'Unknown'),
                    'sender': quote.get('email_sender', 'Unknown'),
                    'date': quote.get('received_date', 'Unknown'),
                    'count': 0
                }
            unique_emails[email_id]['count'] += 1
        
        # Create email summary table
        email_table_data = [['Email ID', 'Subject', 'Sender', 'Date', 'Quotes']]
        for email_id, info in unique_emails.items():
            date_str = info['date']
            if isinstance(date_str, datetime):
                date_str = date_str.strftime('%Y-%m-%d')
            
            email_table_data.append([
                email_id[:15] + '...' if len(email_id) > 15 else email_id,
                info['subject'][:20] + '...' if len(info['subject']) > 20 else info['subject'],
                info['sender'][:15] + '...' if len(info['sender']) > 15 else info['sender'],
                str(date_str)[:10],
                str(info['count'])
            ])
        
        email_table = Table(email_table_data, colWidths=[80, 120, 100, 60, 50])
        email_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (4, 1), (4, -1), 'CENTER'),
        ]))
        elements.append(email_table)
        
        elements.append(Spacer(1, 30))
        elements.append(PageBreak())
        
        # ALL QUOTES TABLE
        all_quotes_title = Paragraph("ALL VENDOR QUOTES", subtitle_style)
        elements.append(all_quotes_title)
        
        # Prepare data for main table
        table_data = [['Vendor', 'Email', 'Part #', 'Price', 'Quantity', 'Lead Time', 'Email Source', 'Received Date']]
        
        for quote in self.all_quotes:
            vendor_email = quote.get('vendor_email', 'N/A')
            if not vendor_email or vendor_email == 'nan':
                vendor_email = 'N/A'
            
            price = quote.get('price', 0)
            quantity = quote.get('quantity', 0)
            lead_time = quote.get('lead_time', 0)
            
            received_date = quote.get('received_date', '')
            if isinstance(received_date, datetime):
                received_date = received_date.strftime('%Y-%m-%d')
            
            table_data.append([
                quote.get('vendor_name', 'N/A'),
                vendor_email[:20] + '...' if len(vendor_email) > 20 else vendor_email,
                quote.get('part_number', 'N/A'),
                f"${price:.2f}" if price > 0 else "N/A",
                str(quantity) if quantity > 0 else "N/A",
                f"{lead_time} days" if lead_time > 0 else "N/A",
                quote.get('email_sender', 'N/A')[:15] + '...' if len(quote.get('email_sender', '')) > 15 else quote.get('email_sender', 'N/A'),
                str(received_date)[:10]
            ])
        
        # Create main table
        table = Table(table_data, colWidths=[70, 90, 60, 50, 50, 50, 70, 60])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (3, 1), (4, -1), 'RIGHT'),
            ('ALIGN', (5, 1), (5, -1), 'CENTER'),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
        ]))
        elements.append(table)
        
        elements.append(Spacer(1, 30))
        
        # Summary Statistics
        stats_title = Paragraph("SUMMARY STATISTICS", subtitle_style)
        elements.append(stats_title)
        
        # Calculate statistics
        total_value = sum(q.get('price', 0) * q.get('quantity', 0) for q in self.all_quotes)
        avg_price = np.mean([q.get('price', 0) for q in self.all_quotes if q.get('price', 0) > 0])
        avg_lead_time = np.mean([q.get('lead_time', 0) for q in self.all_quotes if q.get('lead_time', 0) > 0])
        total_items = sum(q.get('quantity', 0) for q in self.all_quotes)
        
        stats_text = f"""
        <b>Financial Summary:</b><br/>
        • Total Order Value: <b>${total_value:,.2f}</b><br/>
        • Average Price per Item: <b>${avg_price:.2f}</b><br/>
        • Average Lead Time: <b>{avg_lead_time:.1f} days</b><br/>
        • Total Items Ordered: <b>{total_items:,}</b><br/>
        • Number of Unique Vendors: <b>{len(set(q['vendor_name'] for q in self.all_quotes))}</b><br/>
        • Number of Unique Parts: <b>{len(set(q['part_number'] for q in self.all_quotes))}</b>
        """
        stats = Paragraph(stats_text, styles['Normal'])
        elements.append(stats)
        
        elements.append(Spacer(1, 30))
        
        # Vendor Summary
        vendor_title = Paragraph("VENDOR SUMMARY", subtitle_style)
        elements.append(vendor_title)
        
        # Group by vendor
        vendor_stats = {}
        for quote in self.all_quotes:
            vendor = quote.get('vendor_name', 'Unknown')
            if vendor not in vendor_stats:
                vendor_stats[vendor] = {
                    'total_value': 0,
                    'total_items': 0,
                    'quote_count': 0
                }
            vendor_stats[vendor]['total_value'] += quote.get('price', 0) * quote.get('quantity', 0)
            vendor_stats[vendor]['total_items'] += quote.get('quantity', 0)
            vendor_stats[vendor]['quote_count'] += 1
        
        # Create vendor table
        vendor_table_data = [['Vendor', 'Total Value', 'Total Items', 'Quote Count']]
        for vendor, stats in vendor_stats.items():
            vendor_table_data.append([
                vendor[:25] + '...' if len(vendor) > 25 else vendor,
                f"${stats['total_value']:,.2f}",
                f"{stats['total_items']:,}",
                str(stats['quote_count'])
            ])
        
        vendor_table = Table(vendor_table_data, colWidths=[150, 80, 70, 60])
        vendor_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (1, 1), (2, -1), 'RIGHT'),
            ('ALIGN', (3, 1), (3, -1), 'CENTER'),
        ]))
        elements.append(vendor_table)
        
        # Build PDF
        doc.build(elements)
        
        print(f"   ✅ PDF Report Generated: {pdf_path}")
        return pdf_path
    
    def generate_excel_summary(self):
        """Generate Excel file with all data"""
        if not self.all_quotes:
            print("⚠️ No data to generate Excel file!")
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_path = os.path.join(self.output_dir, f"all_vendor_quotes_{timestamp}.xlsx")
        
        print(f"\n📊 Generating Excel summary...")
        
        # Create DataFrame
        data = []
        for quote in self.all_quotes:
            data.append({
                'Vendor Name': quote.get('vendor_name', ''),
                'Vendor Email': quote.get('vendor_email', ''),
                'Part Number': quote.get('part_number', ''),
                'Price': quote.get('price', 0),
                'Quantity': quote.get('quantity', 0),
                'Total Value': quote.get('price', 0) * quote.get('quantity', 0),
                'Lead Time (days)': quote.get('lead_time', 0),
                'Email Subject': quote.get('email_subject', ''),
                'Email Sender': quote.get('email_sender', ''),
                'Received Date': quote.get('received_date', ''),
                'Email ID': quote.get('email_id', ''),
                'Attachment File': quote.get('attachment_file', ''),
                'Processed Date': quote.get('processed_at', '')
            })
        
        df = pd.DataFrame(data)
        
        # Save to Excel with multiple sheets
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            # All quotes sheet
            df.to_excel(writer, sheet_name='All Quotes', index=False)
            
            # Summary by vendor
            vendor_summary = df.groupby('Vendor Name').agg({
                'Total Value': 'sum',
                'Quantity': 'sum',
                'Price': 'mean',
                'Lead Time (days)': 'mean',
                'Part Number': 'count'
            }).round(2)
            vendor_summary.columns = ['Total Value', 'Total Quantity', 'Avg Price', 'Avg Lead Time', 'Quote Count']
            vendor_summary.to_excel(writer, sheet_name='Vendor Summary')
            
            # Summary by email
            email_summary = df.groupby('Email Sender').agg({
                'Total Value': 'sum',
                'Quantity': 'sum',
                'Vendor Name': 'nunique',
                'Part Number': 'count'
            }).round(2)
            email_summary.columns = ['Total Value', 'Total Quantity', 'Unique Vendors', 'Quote Count']
            email_summary.to_excel(writer, sheet_name='Email Summary')
            
            # Format the workbook
            workbook = writer.book
            
            # Auto-adjust column widths for all sheets
            for sheet_name in writer.sheets:
                worksheet = writer.sheets[sheet_name]
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"   ✅ Excel Summary Generated: {excel_path}")
        return excel_path
    
    def display_processing_summary(self):
        """Display summary of all processed data"""
        print("\n" + "="*80)
        print("📊 PROCESSING SUMMARY")
        print("="*80)
        
        if not self.all_quotes:
            print("No data processed!")
            return
        
        # Group by email
        emails_summary = {}
        for quote in self.all_quotes:
            email_id = quote['email_id']
            if email_id not in emails_summary:
                emails_summary[email_id] = {
                    'subject': quote.get('email_subject', 'Unknown'),
                    'sender': quote.get('email_sender', 'Unknown'),
                    'count': 0,
                    'vendors': set()
                }
            emails_summary[email_id]['count'] += 1
            emails_summary[email_id]['vendors'].add(quote.get('vendor_name', 'Unknown'))
        
        print(f"\n📧 Emails Processed: {len(emails_summary)}")
        for i, (email_id, info) in enumerate(emails_summary.items(), 1):
            print(f"\n  {i}. Email ID: {email_id}")
            print(f"     Subject: {info['subject']}")
            print(f"     From: {info['sender']}")
            print(f"     Quotes: {info['count']}")
            print(f"     Vendors: {len(info['vendors'])}")
        
        print(f"\n📈 Total Quotes: {len(self.all_quotes)}")
        print(f"👥 Unique Vendors: {len(set(q['vendor_name'] for q in self.all_quotes))}")
        print(f"🔧 Unique Parts: {len(set(q['part_number'] for q in self.all_quotes))}")
        
        total_value = sum(q.get('price', 0) * q.get('quantity', 0) for q in self.all_quotes)
        print(f"💰 Total Order Value: ${total_value:,.2f}")
        print("="*80)


# Example usage with simulated email data
def main():
    # Initialize processor
    processor = MultiEmailVendorProcessor()
    
    # SIMULATE MULTIPLE EMAILS DATA
    # In real scenario, you would get this from your email processing system
    print("🔧 Initializing Multi-Email Vendor Quote Processor...")
    print("="*80)
    
    # Example: Simulate 3 different emails with attachments
    emails_data = [
        {
            'email_id': 'email_001',
            'sender': 'vendor1@example.com',
            'subject': 'Quotation for Electronic Parts - January',
            'received_date': datetime(2026, 1, 8, 10, 30),
            'attachments': ['vendor_quotes_20260108_144533.xlsx']  # Your file
        },
        {
            'email_id': 'email_002', 
            'sender': 'vendor2@supplier.com',
            'subject': 'Updated Pricing for Components',
            'received_date': datetime(2026, 1, 8, 11, 45),
            'attachments': ['vendor_quotes_20260108_144533.xlsx']  # Another version
        },
        {
            'email_id': 'email_003',
            'sender': 'procurement@company.com',
            'subject': 'Consolidated Vendor Quotes',
            'received_date': datetime(2026, 1, 8, 14, 20),
            'attachments': ['vendor_quotes_20260108_144533.xlsx']  # Consolidated
        }
    ]
    
    # Process all emails
    total_quotes = processor.process_multiple_emails(emails_data)
    
    if total_quotes > 0:
        # Generate comprehensive reports
        pdf_path = processor.generate_comprehensive_report()
        excel_path = processor.generate_excel_summary()
        
        # Display summary
        processor.display_processing_summary()
        
        print("\n✅ PROCESSING COMPLETE!")
        print(f"📄 PDF Report: {pdf_path}")
        print(f"📊 Excel File: {excel_path}")
        print(f"📈 Total Records Processed: {total_quotes}")
        
        print("\n📁 Check the 'reports' folder for all generated files!")
    else:
        print("❌ No quotes were processed. Please check your email attachments.")


if __name__ == "__main__":
    # Check for required packages
    required_packages = ['pandas', 'openpyxl', 'pymongo', 'reportlab', 'numpy']
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"⚠️ Missing packages: {', '.join(missing_packages)}")
        print("Install with: pip install " + " ".join(missing_packages))
    else:
        main()