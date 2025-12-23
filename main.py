from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Read Mongo URI from environment; fall back to local MongoDB for dev
MONGO_URI = os.environ.get("MONGO_URI", "mongodb+srv://VishnuGanagoni:6U5DyXEocEyvJsvA@cluster0.tcf110f.mongodb.net/?appName=Cluster0")

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    # trigger server selection to detect bad URI quickly
    client.server_info()
    db = client["text_analyzer_db"]
    collection = db["analysis_logs"]
    mongo_available = True
except Exception:
    collection = None
    mongo_available = False


@app.route("/analyze", methods=["POST"])
def analyze_text():
    data = request.get_json(silent=True)
    if not data or "text" not in data:
        return jsonify({"error": "Request JSON must include 'text' field"}), 400

    text = data.get("text", "")
    if text.strip() == "":
        return jsonify({"error": "Text is empty"}), 400

    word_count = len(text.split())
    char_count = len(text)

    log = {
        "text": text,
        "word_count": word_count,
        "char_count": char_count,
        "created_at": datetime.utcnow()
    }

    if mongo_available and collection is not None:
        try:
            insert_result = collection.insert_one(log)
        except PyMongoError as e:
            return jsonify({"error": "Database error", "details": str(e)}), 500

    # Return only the analysis numbers to avoid serializing ObjectId
    return jsonify({
        "word_count": word_count,
        "char_count": char_count
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
