from datetime import date
from db import recipes_collection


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
    result = recipes_collection.insert_one(recipe)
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
    result = recipes_collection.update_one(
        {"_id": recipe_id},
        {"$set": changes}
    )
    if result.matched_count == 0:
        return False
    else:
        return True