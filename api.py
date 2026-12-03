from fastapi import FastAPI, HTTPException, status, Query
from recipes import create_recipe, get_all_recipes, get_recipe_by_name, delete_recipe, add_rating, update_recipe, search_recipes, DuplicateRecipeError, get_category_stats, get_top_rated, get_top_ingredients
from schemas import RecipeCreate, RecipeUpdate, RatingCreate
from pathlib import Path
from fastapi.responses import FileResponse

app = FastAPI(title="Cookbook API")

INDEX_FILE = Path(__file__).parent / "front" / "index.html"
@app.get("/", include_in_schema=False)
def home():
    return FileResponse(INDEX_FILE)

def serialize(recipe):
    recipe["_id"] = str(recipe["_id"])
    return recipe


@app.get("/recipes")
def list_recipes(
    category: str | None = None,
    tag: str | None = None,
    max_time: int | None = Query(default=None, gt=0),
    ingredient: str | None = None,
    q: str | None = None,
):
    recipes = search_recipes(
        category=category,
        tag=tag,
        max_time=max_time,
        ingredient=ingredient,
        q=q,
    )
    return [serialize(r) for r in recipes]


@app.get("/recipes/{name}")
def read_recipe(name: str):
    recipe = get_recipe_by_name(name)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return serialize(recipe)


@app.post("/recipes", status_code=status.HTTP_201_CREATED)
def add_recipe(recipe: RecipeCreate):
    ingredients = [i.model_dump() for i in recipe.ingredients]
    try:
        recipe_id = create_recipe(
            recipe.name,
            recipe.category,
            recipe.prep_time_min,
            ingredients,
            recipe.steps,
            recipe.tags,
        )
    except DuplicateRecipeError as error:
        raise HTTPException(status_code=409, detail=str(error))
    return {"id": str(recipe_id), "message": "Recipe created"}

@app.put("/recipes/{name}")
def edit_recipe(name: str, data: RecipeUpdate):
    recipe = get_recipe_by_name(name)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")

    changes = data.model_dump(exclude_unset=True)
    if len(changes) == 0:
        raise HTTPException(status_code=400, detail="No fields to update")

    try:
        updated = update_recipe(recipe["_id"], changes)
    except DuplicateRecipeError as error:
        raise HTTPException(status_code=409, detail=str(error))

    if updated:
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

@app.get("/stats")
def stats(limit: int = Query(default=5, ge=1, le=50)):
    return {
        "categories": get_category_stats(),
        "top_rated": get_top_rated(limit),
        "top_ingredients": get_top_ingredients(limit),
    }