import os
from datetime import datetime, timezone
from flask import Flask, jsonify, request
from pymongo import MongoClient

app = Flask(__name__)

MONGO_URI = os.getenv("MONGO_URI", "")
DB_NAME = os.getenv("MONGO_DB_NAME", "flask_assignment")
COLLECTION_NAME = os.getenv("MONGO_TODO_COLLECTION", "todo_items")

client = MongoClient(MONGO_URI) if MONGO_URI else None
todo_collection = client[DB_NAME][COLLECTION_NAME] if client else None


@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():
    data = request.get_json(silent=True) or request.form.to_dict() or {}
    item_name = str(data.get("itemName", "")).strip()
    item_description = str(data.get("itemDescription", "")).strip()

    if not item_name or not item_description:
        return jsonify({
            "error": "Both 'itemName' and 'itemDescription' are required."
        }), 400

    if todo_collection is None:
        return jsonify({
            "error": "MongoDB connection is not configured (MONGO_URI missing)."
        }), 500

    document = {
        "itemName": item_name,
        "itemDescription": item_description,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }

    result = todo_collection.insert_one(document)
    return jsonify({
        "message": "To-Do item saved to MongoDB successfully!",
        "id": str(result.inserted_id),
    }), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000, debug=True)