# backend/mongo_client.py
from pymongo import MongoClient
import os
from dotenv import load_dotenv
from bson.objectid import ObjectId

load_dotenv()

MONGO_URI = os.getenv("MONGO_HOST", "mongodb://127.0.0.1:27017")
MONGO_DBNAME = os.getenv("MONGO_NAME", "student_notify_db")

# Create single MongoDB client
_client = MongoClient(MONGO_URI)
db = _client[MONGO_DBNAME]

# helper: convert ObjectId to string for JSON responses
def oid_to_str(doc):
    if not doc:
        return None
    doc = dict(doc)
    doc["_id"] = str(doc["_id"])
    return doc
