from datetime import date
from db import recipes_collection
import re
from pymongo.errors import DuplicateKeyError

class DuplicateRecipeError(Exception):
    pass

def create_recipe(name, category, prep_time_min, ingredients, steps, tags):
    recipe = {
        "name": name,
        "category": category,
        "prep_time_min": prep_time_min,
        "ingredients": ingredients,
        "steps": steps,
        "tags": tags,
        "ratings": [],
        "created_at": date.today().isoformat(),
    }
    try:
        result = recipes_collection.insert_one(recipe)
    except DuplicateKeyError:
        raise DuplicateRecipeError(f"Recipe '{name}' already exists.")
    return result.inserted_id


def get_all_recipes():
    return list(recipes_collection.find())


def get_recipe_by_name(name):
    return recipes_collection.find_one({"name": name})

def delete_recipe(name):
    result=recipes_collection.delete_one({"name": name})
    if result.deleted_count==0:
        return False
    else:
        return True

def add_rating(name, rating):
    if rating < 1 or rating > 10:
        raise ValueError("Rating must be between 1 and 10!!!")

    res = recipes_collection.update_one(
            {"name": name},
            {"$push": {"ratings": rating}}
        )

    if res.matched_count == 0:
        return False
    else:
        return True

def update_recipe(recipe_id, changes):
    try:
        result = recipes_collection.update_one(
            {"_id": recipe_id},
            {"$set": changes}
            )
    except DuplicateKeyError:
        raise DuplicateRecipeError(f"Recipe '{changes.get('name')}' already exists.")
    return result.modified_count == 1

def search_recipes(category=None, tag=None, max_time=None, ingredient=None, q=None):
    query = {}

    if category is not None:
        query["category"] = category

    if tag is not None:
        query["tags"] = tag

    if max_time is not None:
        query["prep_time_min"] = {"$lte": max_time}

    if ingredient is not None:
        query["ingredients.name"] = {"$regex": re.escape(ingredient), "$options": "i"}

    if q is not None:
        query["name"] = {"$regex": re.escape(q), "$options": "i"}

    return list(recipes_collection.find(query))

def get_category_stats():
    pipeline = [
        {"$group": {
            "_id": "$category",
            "recipes_count": {"$sum": 1},
            "avg_prep_time_min": {"$avg": "$prep_time_min"},
        }},
        {"$sort": {"recipes_count": -1, "_id": 1}},
        {"$project": {
            "_id": 0,
            "category": "$_id",
            "recipes_count": 1,
            "avg_prep_time_min": {"$round": ["$avg_prep_time_min", 1]},
        }},
    ]
    return list(recipes_collection.aggregate(pipeline))


def get_top_rated(limit=5):
    pipeline = [
        {"$match": {"ratings": {"$ne": []}}},
        {"$project": {
            "_id": 0,
            "name": 1,
            "avg_rating": {"$round": [{"$avg": "$ratings"}, 2]},
            "ratings_count": {"$size": "$ratings"},
        }},
        {"$sort": {"avg_rating": -1, "ratings_count": -1}},
        {"$limit": limit},
    ]
    return list(recipes_collection.aggregate(pipeline))


def get_top_ingredients(limit=5):
    pipeline = [
        {"$unwind": "$ingredients"},
        {"$group": {"_id": "$ingredients.name", "recipes_count": {"$sum": 1}}},
        {"$sort": {"recipes_count": -1, "_id": 1}},
        {"$limit": limit},
        {"$project": {"_id": 0, "ingredient": "$_id", "recipes_count": 1}},
    ]
    return list(recipes_collection.aggregate(pipeline))