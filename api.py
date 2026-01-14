#!/usr/bin/env python3
"""
FLASK API FOR VENDOR QUOTE EXTRACTOR
Connects HTML UI to Python backend using EmailService
"""
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
import sys
import threading
from datetime import datetime
import pandas as pd

# Load environment variables from .env
from dotenv import load_dotenv
load_dotenv()

# Import the actual logic
from email_service import EmailService
from mongo_db import mongo_db

app = Flask(__name__, static_folder='.', template_folder='.')
CORS(app)  # Enable CORS

# Global state
extraction_progress = {
    'status': 'idle',
    'percent': 0,
    'message': 'Ready to connect',
    'stats': {'emails': 0, 'attachments': 0, 'quotes': 0, 'vendors': 0},
    'results': [],
    'attachments': []
}

@app.route('/')
def index():
    """Serve the HTML UI"""
    return render_template('index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve any other static files (css/js)"""
    return app.send_static_file(path)

@app.route('/api/connect', methods=['POST'])
def connect_to_email():
    """Test connection credentials"""
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Email credentials required'}), 400
            
        # Try to connect without processing
        service = EmailService(username, password, db_handler=None)
        if service.connect():
            return jsonify({
                'success': True,
                'message': f'Successfully connected to {username}'
            })
        else:
            return jsonify({'error': 'Connection failed. Check credentials.'}), 401
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/extract', methods=['POST'])
def start_extraction():
    """Start the extraction process in background"""
    try:
        data = request.json
        username = data.get('username')
        password = data.get('password')
        days = int(data.get('days', 7))
        
        if not username or not password:
            return jsonify({'error': 'Email credentials required'}), 400

        def extraction_job():
            try:
                extraction_progress.update({
                    'status': 'extracting',
                    'percent': 0,
                    'message': 'Starting extraction...',
                    'stats': {'emails': 0, 'attachments': 0, 'quotes': 0, 'vendors': 0},
                    'results': [],
                    'attachments': []
                })
                
                # Progress callback
                def update_progress(percent, message, quotes=None):
                    extraction_progress['percent'] = percent
                    extraction_progress['message'] = message
                    
                    if quotes:
                        # Sanitize quotes (convert ObjectId to string)
                        for q in quotes:
                            if '_id' in q:
                                q['_id'] = str(q['_id'])

                        # Append new quotes to results
                        current_results = extraction_progress['results']
                        current_results.extend(quotes)
                        extraction_progress['results'] = current_results
                        
                        # Update stats
                        extraction_progress['stats']['quotes'] = len(current_results)
                        extraction_progress['stats']['vendors'] = len(set(q.get('vendor_name', '') for q in current_results))
                        
                    print(f"Progress: {percent}% - {message}")
                
                # Initialize service with DB
                try:
                    mongo_db.connect()
                    print("Connected to MongoDB")
                except:
                    print("MongoDB connection failed - continuing in memory only")

                service = EmailService(username, password, db_handler=mongo_db)
                
                # Run extraction
                result = service.fetch_and_process(days=days, callback=update_progress)
                
                if "error" in result:
                    raise Exception(result["error"])
                
                quotes = result.get('quotes', [])
                attachments = result.get('attachments', [])
                
                # Update final state (ensure everything is synced)
                extraction_progress.update({
                    'status': 'completed',
                    'percent': 100,
                    'message': f'Extracted {len(quotes)} quotes',
                    'stats': {
                        'emails': result.get('processed', 0),
                        'attachments': len(attachments),
                        'quotes': len(quotes),
                        'vendors': len(set(q.get('vendor_name', '') for q in quotes))
                    },
                    'results': quotes,
                    'attachments': attachments
                })
                
                # Generate reports
                generate_reports(quotes)
                
            except Exception as e:
                extraction_progress.update({
                    'status': 'error',
                    'percent': 0,
                    'message': f'Error: {str(e)}'
                })
                print(f"Extraction failed: {e}")

        # Start background thread
        thread = threading.Thread(target=extraction_job)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'message': 'Extraction started in background'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/progress', methods=['GET'])
def get_progress():
    """Get current extraction progress"""
    return jsonify(extraction_progress)

@app.route('/api/results', methods=['GET'])
def get_results():
    """Get extraction results"""
    # Return structure matching frontend expectation (data.quotes)
    return jsonify({
        'quotes': extraction_progress.get('results', []),
        'attachments': extraction_progress.get('attachments', []),
        'stats': extraction_progress.get('stats', {}),
        'reports': {}
    })

@app.route('/api/export', methods=['POST'])
def export_data():
    """Export data"""
    try:
        data = request.json
        fmt = data.get('format', 'json')
        quotes = extraction_progress.get('results', [])
        
        if not quotes:
            return jsonify({'error': 'No data to export'}), 400
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"export_{timestamp}.{fmt}"
        path = os.path.join('static', 'reports', filename)
        
        if fmt == 'excel' or fmt == 'xlsx':
            df = pd.DataFrame(quotes)
            df.to_excel(path, index=False)
        elif fmt == 'csv':
             df = pd.DataFrame(quotes)
             df.to_csv(path, index=False)
        else:
             return jsonify({'error': 'Unsupported format'}), 400
             
        return jsonify({
            'success': True,
            'url': f'/static/reports/{filename}'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_reports(quotes):
    try:
        if not quotes: return
        os.makedirs('static/reports', exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        df = pd.DataFrame(quotes)
        df.to_excel(f'static/reports/quotes_{timestamp}.xlsx', index=False)
        df.to_csv(f'static/reports/quotes_{timestamp}.csv', index=False)
    except Exception as e:
        print(f"Report generation error: {e}")

if __name__ == '__main__':
    # Ensure reports directory exists
    os.makedirs('static/reports', exist_ok=True)
    
    # Load historical data from MongoDB if available
    try:
        if mongo_db.connect():
            print("📦 Loading historical data from MongoDB...")
            existing_quotes = mongo_db.get_all_quotes(limit=1000)
            if existing_quotes:
                extraction_progress['results'] = existing_quotes
                
                # Update stats
                extraction_progress['stats']['quotes'] = len(existing_quotes)
                extraction_progress['stats']['vendors'] = len(set(q.get('vendor_name', '') for q in existing_quotes))
                # Approximate attachments count based on distinct source files that are not 'Email Body'
                extraction_progress['stats']['attachments'] = len(set(q.get('source_file') for q in existing_quotes if q.get('source_file') != 'Email Body'))
                
                extraction_progress['status'] = 'completed'
                extraction_progress['message'] = f'Loaded {len(existing_quotes)} historical quotes'
                print(f"✅ Loaded {len(existing_quotes)} quotes from DB.")
    except Exception as e:
        print(f"⚠️ Failed to load historical data: {e}")

    print(f"🚀 Unified Server running on http://localhost:5000")

    # Using specific host to ensure visibility
    app.run(debug=True, host='0.0.0.0', port=5000)

    