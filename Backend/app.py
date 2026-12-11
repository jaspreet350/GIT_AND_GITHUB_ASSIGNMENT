import json
import os
from bson import ObjectId
import certifi
from dotenv import load_dotenv
from flask import Flask, jsonify, request
import pymongo
from pymongo.errors import PyMongoError

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

client = (
    pymongo.MongoClient(
        MONGO_URI,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=5000,
    )
    if MONGO_URI
    else None
)
db = client.test if client is not None else None
collection = db["flask-tutorials"] if db is not None else None

app = Flask(__name__)


@app.route("/api", methods=["GET"])
def api():
    data_path = os.path.join(app.root_path, "data.json")
    try:
        with open(data_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            return jsonify({"error": "data.json must contain a JSON list"}), 500
        return jsonify(data), 200
    except FileNotFoundError:
        return jsonify({"error": "data.json not found"}), 404
    except json.JSONDecodeError:
        return jsonify({"error": "Invalid JSON in data.json"}), 500


@app.route("/submit", methods=["POST"])
def submit():
    if collection is None or not MONGO_URI:
        return jsonify({"error": "MONGO_URI is not configured on backend."}), 500

    form_data = request.get_json(silent=True) or dict(request.form)
    if not form_data:
        return jsonify({"error": "No form data provided."}), 400

    try:
        collection.insert_one(form_data)
        return jsonify({"message": "Data submitted successfully"}), 200
    except PyMongoError as exc:
        return jsonify({"error": f"MongoDB error: {exc}"}), 500


@app.route("/view", methods=["GET"])
def view():
    if collection is None or not MONGO_URI:
        return jsonify({"error": "MONGO_URI is not configured on backend."}), 500

    try:
        records = list(collection.find())
        for item in records:
            print(item)
            item.pop("_id", None)
            for key, value in item.items():
                if isinstance(value, ObjectId):
                    item[key] = str(value)
        return jsonify({"data": records}), 200
    except PyMongoError as exc:
        return jsonify({"error": f"Database error: {exc}"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000, debug=True)