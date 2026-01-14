#!/usr/bin/env python3
"""
Fixed Backend Server with all required endpoints
"""
from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
import json
import os
import subprocess
import sys
from datetime import datetime

app = Flask(__name__)
CORS(app)

DATA_FILE = "parsed_quotes.json"
PARSER_SCRIPT = "fixed_parser.py"

def load_data():
    """Load data from JSON file"""
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Ensure quotes exist
                if 'quotes' not in data:
                    data['quotes'] = []
                if 'total_quotes' not in data:
                    data['total_quotes'] = len(data['quotes'])
                if 'timestamp' not in data:
                    data['timestamp'] = datetime.now().isoformat()
                return data
        # Return empty data if file doesn't exist
        return {
            "quotes": [],
            "total_quotes": 0,
            "timestamp": datetime.now().isoformat(),
            "message": "No data yet. Run parser first."
        }
    except Exception as e:
        print(f"Error loading data: {e}")
        return {
            "quotes": [],
            "total_quotes": 0,
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('.', path)

@app.route('/api/data')
def get_data():
    return jsonify(load_data())

@app.route('/api/stats')
def get_stats():
    data = load_data()
    quotes = data.get('quotes', [])
    
    stats = {
        "total_quotes": len(quotes),
        "unique_vendors": len(set(q.get('vendor', '') for q in quotes)),
        "timestamp": data.get('timestamp', ''),
        "sources": {},
        "total_value": 0
    }
    
    # Calculate total value
    for quote in quotes:
        if quote.get('unit_price') and quote.get('quantity'):
            try:
                price = float(str(quote['unit_price']).replace('$', '').replace(',', ''))
                qty = float(str(quote['quantity']).replace(',', ''))
                stats['total_value'] += price * qty
            except:
                pass
        
        # Count by source
        source = quote.get('source', 'unknown')
        stats['sources'][source] = stats['sources'].get(source, 0) + 1
    
    return jsonify(stats)

@app.route('/api/parse', methods=['POST', 'OPTIONS'])
def parse_emails():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        print("🚀 Starting email parser...")
        
        # Check if parser script exists
        if not os.path.exists(PARSER_SCRIPT):
            return jsonify({
                "success": False,
                "message": f"Parser script {PARSER_SCRIPT} not found",
                "data": load_data()
            }), 500
        
        # Run the parser with timeout
        result = subprocess.run(
            [sys.executable, PARSER_SCRIPT],
            capture_output=True,
            text=True,
            timeout=120,  # 2 minute timeout
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        
        print(f"Parser output: {result.stdout[:500]}...")
        
        if result.returncode == 0:
            data = load_data()
            return jsonify({
                "success": True,
                "message": f"Success! Found {data.get('total_quotes', 0)} quotes",
                "data": data
            })
        else:
            print(f"Parser error: {result.stderr}")
            return jsonify({
                "success": False,
                "message": f"Parser error: {result.stderr[:200]}",
                "data": load_data()
            }), 500
            
    except subprocess.TimeoutExpired:
        return jsonify({
            "success": False,
            "message": "Parser timed out after 2 minutes",
            "data": load_data()
        }), 500
    except Exception as e:
        print(f"Server error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "success": False,
            "message": f"Server error: {str(e)}",
            "data": load_data()
        }), 500

@app.route('/api/test')
def test_api():
    """Test endpoint"""
    return jsonify({
        "status": "ok",
        "message": "Vendor Intelligence API is running",
        "endpoints": {
            "/api/data": "Get all parsed quotes",
            "/api/stats": "Get statistics",
            "/api/parse": "POST to trigger email parsing",
            "/api/test": "Test endpoint"
        },
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/config', methods=['POST', 'OPTIONS'])
def update_config():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.json
        return jsonify({
            "success": True,
            "message": "Configuration updated (simulated)",
            "config": data
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 400

if __name__ == '__main__':
    print("=" * 70)
    print("VENDOR INTELLIGENCE PLATFORM - BACKEND API")
    print("=" * 70)
    print(f"📁 Working directory: {os.getcwd()}")
    print(f"📊 Data file: {DATA_FILE}")
    print(f"🐍 Parser script: {PARSER_SCRIPT}")
    print(f"🌐 Server running on http://localhost:5000")
    
    # Check if data exists
    data = load_data()
    print(f"📈 Loaded {data.get('total_quotes', 0)} quotes")
    
    if data.get('quotes'):
        print("\n📋 Sample quotes:")
        for i, q in enumerate(data['quotes'][:3], 1):
            print(f"   {i}. {q.get('vendor', 'Unknown')}: {q.get('part_number', 'N/A')} - {q.get('unit_price', 'N/A')}")
    
    print("=" * 70)
    app.run(host='0.0.0.0', port=5000, debug=True)