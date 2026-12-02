import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")

if MONGO_URI is None:
    raise RuntimeError("MONGO_URI is not set in .env file")

client = MongoClient(MONGO_URI)
db = client["cookbook"]
recipes_collection = db["recipes"]