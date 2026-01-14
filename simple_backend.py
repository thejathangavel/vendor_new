#!/usr/bin/env python3
"""
Simple Backend Server for Vendor Intelligence
"""
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
import subprocess
import sys

app = Flask(__name__)
CORS(app)

DATA_FILE = "parsed_quotes.json"

def load_data():
    """Load data from JSON file"""
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        return {"quotes": [], "total_quotes": 0, "timestamp": ""}
    except:
        return {"quotes": [], "total_quotes": 0, "timestamp": ""}

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/data')
def get_data():
    return jsonify(load_data())

@app.route('/api/parse', methods=['POST'])
def parse_emails():
    try:
        # Run the fixed parser
        result = subprocess.run(
            [sys.executable, "fixed_parser.py"],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            data = load_data()
            return jsonify({
                "success": True,
                "message": f"Found {data.get('total_quotes', 0)} quotes",
                "data": data
            })
        else:
            return jsonify({
                "success": False,
                "message": f"Parser error: {result.stderr[:100]}",
                "data": load_data()
            }), 500
            
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e),
            "data": load_data()
        }), 500

if __name__ == '__main__':
    print("🚀 Starting Vendor Intelligence Backend...")
    print("🌐 Open: http://localhost:8000")
    print("💡 Make sure fixed_parser.py is in the same folder")
    app.run(port=8000, debug=True)