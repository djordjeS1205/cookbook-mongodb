import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")

if MONGO_URI is None:
    raise RuntimeError("MONGO_URI is not set in .env file")

client = MongoClient(MONGO_URI)
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "cookbook")
db = client[MONGO_DB_NAME]
recipes_collection = db["recipes"]
recipes_collection.create_index("name", unique=True)
recipes_collection.create_index("tags")
recipes_collection.create_index("ingredients.name")
recipes_collection.create_index([("category", 1), ("prep_time_min", 1)])