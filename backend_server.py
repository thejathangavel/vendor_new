#!/usr/bin/env python3
"""
Backend Server for Vendor Intelligence Platform
Serves JSON data from MongoDB/parsed files
"""
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
from datetime import datetime
import subprocess
import sys

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Configuration
DATA_FILE = "parsed_quotes.json"
PARSER_SCRIPT = "mongodb_simple_parser.py"

def get_latest_data():
    """Load the latest parsed data from JSON file"""
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data
        else:
            return {
                "timestamp": datetime.now().isoformat(),
                "total_quotes": 0,
                "quotes": []
            }
    except Exception as e:
        print(f"Error loading data: {e}")
        return {
            "timestamp": datetime.now().isoformat(),
            "total_quotes": 0,
            "quotes": []
        }

@app.route('/')
def serve_index():
    """Serve the main HTML file"""
    return send_from_directory('.', 'index.html')

@app.route('/api/data')
def get_data():
    """Get all parsed data"""
    data = get_latest_data()
    return jsonify(data)

@app.route('/api/stats')
def get_stats():
    """Get statistics"""
    data = get_latest_data()
    stats = {
        "total_quotes": data["total_quotes"],
        "unique_vendors": len(set(q.get("vendor", "") for q in data["quotes"])),
        "timestamp": data["timestamp"],
        "sources": {}
    }
    
    # Count by source
    for quote in data["quotes"]:
        source = quote.get("source", "unknown")
        stats["sources"][source] = stats["sources"].get(source, 0) + 1
    
    return jsonify(stats)

@app.route('/api/parse', methods=['POST'])
def trigger_parse():
    """Trigger email parsing"""
    try:
        print("🚀 Starting email parser...")
        
        # Run the parser
        result = subprocess.run(
            [sys.executable, PARSER_SCRIPT],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        
        print(f"Parser output: {result.stdout[:500]}...")
        
        if result.returncode == 0:
            # Reload data after parsing
            data = get_latest_data()
            return jsonify({
                "success": True,
                "message": f"Parsing completed. Found {data['total_quotes']} quotes.",
                "data": data
            })
        else:
            return jsonify({
                "success": False,
                "message": f"Parser error: {result.stderr[:200]}",
                "data": get_latest_data()
            }), 500
            
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Server error: {str(e)}",
            "data": get_latest_data()
        }), 500

@app.route('/api/test')
def test_api():
    """Test endpoint"""
    return jsonify({
        "status": "ok",
        "message": "Vendor Intelligence API is running",
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("=" * 70)
    print("VENDOR INTELLIGENCE PLATFORM - BACKEND API")
    print("=" * 70)
    print(f"📁 Data file: {DATA_FILE}")
    print(f"🐍 Parser script: {PARSER_SCRIPT}")
    print(f"🌐 API running on http://localhost:5000")
    print(f"📊 Loaded {get_latest_data()['total_quotes']} quotes")
    print("=" * 70)
    
    app.run(host='0.0.0.0', port=5000, debug=True)