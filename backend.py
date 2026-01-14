from flask import Flask, jsonify, request
from flask_cors import CORS
from mongo_db import mongo_db
from email_service import EmailService

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

@app.route('/api/connect', methods=['POST'])
def connect():
    """Test connection and set credentials (in a real app, use session/token)"""
    data = request.json
    email = data.get('username')
    password = data.get('password')
    
    # Simple connection test
    service = EmailService(email, password, mongo_db)
    if service.connect():
        return jsonify({"success": True, "message": "Connected to Gmail"})
    else:
        return jsonify({"success": False, "message": "Connection failed"}), 401

@app.route('/api/extract', methods=['POST'])
def extract():
    """Trigger extraction process"""
    data = request.json
    email = data.get('username')
    password = data.get('password')
    days = data.get('days', 7)
    
    if not email or not password:
        return jsonify({"error": "Missing credentials"}), 400

    service = EmailService(email, password, mongo_db)
    result = service.fetch_and_process(days)
    
    if "error" in result:
        return jsonify(result), 500
        
    return jsonify({
        "success": True, 
        "message": f"Processed {result['processed']} emails, Saved {result['saved']} quotes",
        "stats": result
    })

@app.route('/api/results', methods=['GET'])
def get_results():
    """Get all quotes from MongoDB"""
    quotes = mongo_db.get_all_quotes()
    stats = mongo_db.get_stats()
    return jsonify({
        "quotes": quotes,
        "stats": stats
    })

@app.route('/api/test-connection', methods=['POST'])
def test_connection():
    return connect() # Reuse connect logic

if __name__ == '__main__':
    print("🚀 Starting Flask API on http://localhost:5000")
    app.run(port=5000, debug=True)