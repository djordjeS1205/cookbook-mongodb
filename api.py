from fastapi import FastAPI, HTTPException, status
from recipes import create_recipe, get_all_recipes, get_recipe_by_name, delete_recipe, add_rating, update_recipe
from schemas import RecipeCreate, RecipeUpdate, RatingCreate

app = FastAPI(title="Cookbook API")


def serialize(recipe):
    recipe["_id"] = str(recipe["_id"])
    return recipe


@app.get("/recipes")
def list_recipes():
    recipes = get_all_recipes()
    return [serialize(r) for r in recipes]


@app.get("/recipes/{name}")
def read_recipe(name: str):
    recipe = get_recipe_by_name(name)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return serialize(recipe)


@app.post("/recipes", status_code=status.HTTP_201_CREATED)
def add_recipe(recipe: RecipeCreate):
    if get_recipe_by_name(recipe.name) is not None:
        raise HTTPException(status_code=409, detail="Recipe with this name already exists")

    ingredients = [i.model_dump() for i in recipe.ingredients]
    recipe_id = create_recipe(
        recipe.name,
        recipe.category,
        recipe.prep_time_min,
        ingredients,
        recipe.steps,
        recipe.tags,
    )
    return {"id": str(recipe_id), "message": "Recipe created"}


@app.put("/recipes/{name}")
def edit_recipe(name: str, data: RecipeUpdate):
    recipe = get_recipe_by_name(name)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")

    changes = data.model_dump(exclude_unset=True)
    if len(changes) == 0:
        raise HTTPException(status_code=400, detail="No fields to update")

    if update_recipe(recipe["_id"], changes):
        return {"message": "Recipe updated"}
    return {"message": "Values are the same, nothing changed"}


@app.delete("/recipes/{name}")
def remove_recipe(name: str):
    if not delete_recipe(name):
        raise HTTPException(status_code=404, detail="Recipe not found")
    return {"message": "Recipe deleted"}


@app.post("/recipes/{name}/ratings", status_code=status.HTTP_201_CREATED)
def rate_recipe(name: str, data: RatingCreate):
    if not add_rating(name, data.rating):
        raise HTTPException(status_code=404, detail="Recipe not found")
    return {"message": "Rating saved"}