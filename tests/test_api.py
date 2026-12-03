import pytest

def make_recipe(name, category="breakfast", prep_time_min=10, ingredient_names=None, tags=None):
    if ingredient_names is None:
        ingredient_names = ["eggs"]
    if tags is None:
        tags = []
    return {
        "name": name,
        "category": category,
        "prep_time_min": prep_time_min,
        "ingredients": [{"name": n, "quantity": 1, "unit": "pcs"} for n in ingredient_names],
        "steps": ["Cook it."],
        "tags": tags,
    }

def names(response):
    return sorted(recipe["name"] for recipe in response.json())

def test_list_recipes_empty(client):
    response = client.get("/recipes")
    assert response.status_code == 200
    assert response.json() == []

def test_create_recipe(client):
    response = client.post("/recipes", json=make_recipe("Omelette"))
    assert response.status_code == 201
    assert "id" in response.json()

def test_create_duplicate_recipe_returns_409(client):
    client.post("/recipes", json=make_recipe("Omelette"))
    response = client.post("/recipes", json=make_recipe("Omelette"))
    assert response.status_code == 409

def test_create_recipe_with_negative_time_returns_422(client):
    response = client.post("/recipes", json=make_recipe("Omelette", prep_time_min=-5))
    assert response.status_code == 422

def test_create_recipe_without_name_returns_422(client):
    data = make_recipe("Omelette")
    del data["name"]
    response = client.post("/recipes", json=data)
    assert response.status_code == 422

def test_get_recipe(client):
    client.post("/recipes", json=make_recipe("Omelette"))
    response = client.get("/recipes/Omelette")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Omelette"
    assert data["ratings"] == []
    assert isinstance(data["_id"], str)

def test_get_missing_recipe_returns_404(client):
    response = client.get("/recipes/Nothing")
    assert response.status_code == 404

def test_update_recipe(client):
    client.post("/recipes", json=make_recipe("Omelette"))
    response = client.put("/recipes/Omelette", json={"prep_time_min": 12})
    assert response.status_code == 200
    assert client.get("/recipes/Omelette").json()["prep_time_min"] == 12

def test_update_with_empty_body_returns_400(client):
    client.post("/recipes", json=make_recipe("Omelette"))
    response = client.put("/recipes/Omelette", json={})
    assert response.status_code == 400

def test_rename_to_existing_name_returns_409(client):
    client.post("/recipes", json=make_recipe("Omelette"))
    client.post("/recipes", json=make_recipe("Pancakes"))
    response = client.put("/recipes/Pancakes", json={"name": "Omelette"})
    assert response.status_code == 409

def test_delete_recipe(client):
    client.post("/recipes", json=make_recipe("Omelette"))
    response = client.delete("/recipes/Omelette")
    assert response.status_code == 200
    assert client.get("/recipes/Omelette").status_code == 404

def test_delete_missing_recipe_returns_404(client):
    response = client.delete("/recipes/Nothing")
    assert response.status_code == 404

def test_add_rating(client):
    client.post("/recipes", json=make_recipe("Omelette"))
    response = client.post("/recipes/Omelette/ratings", json={"rating": 8})
    assert response.status_code == 201
    assert client.get("/recipes/Omelette").json()["ratings"] == [8]

@pytest.mark.parametrize("rating", [0, 11, -3])
def test_invalid_rating_returns_422(client, rating):
    client.post("/recipes", json=make_recipe("Omelette"))
    response = client.post("/recipes/Omelette/ratings", json={"rating": rating})
    assert response.status_code == 422

def test_rating_missing_recipe_returns_404(client):
    response = client.post("/recipes/Nothing/ratings", json={"rating": 5})
    assert response.status_code == 404

def test_search_filters(client):
    client.post("/recipes", json=make_recipe("Omelette", "breakfast", 10, ["eggs", "milk"], ["quick"]))
    client.post("/recipes", json=make_recipe("Cake", "dessert", 60, ["eggs", "flour"], ["sweet"]))
    client.post("/recipes", json=make_recipe("Salad", "lunch", 15, ["tomato"], ["quick"]))

    assert names(client.get("/recipes?tag=quick")) == ["Omelette", "Salad"]
    assert names(client.get("/recipes?max_time=15")) == ["Omelette", "Salad"]
    assert names(client.get("/recipes?ingredient=EGG")) == ["Cake", "Omelette"]
    assert names(client.get("/recipes?q=ome")) == ["Omelette"]
    assert names(client.get("/recipes?category=breakfast&tag=quick")) == ["Omelette"]
    assert client.get("/recipes?max_time=abc").status_code == 422

def test_search_with_special_characters_does_not_crash(client):
    response = client.get("/recipes?q=(")
    assert response.status_code == 200

def test_stats(client):
    client.post("/recipes", json=make_recipe("Omelette", "breakfast", 10, ["eggs", "milk"]))
    client.post("/recipes", json=make_recipe("Cake", "dessert", 60, ["eggs", "flour"]))
    client.post("/recipes", json=make_recipe("Salad", "lunch", 15, ["tomato"]))
    client.post("/recipes/Omelette/ratings", json={"rating": 8})
    client.post("/recipes/Omelette/ratings", json={"rating": 6})
    client.post("/recipes/Cake/ratings", json={"rating": 10})

    stats = client.get("/stats").json()

    top_names = [r["name"] for r in stats["top_rated"]]
    assert top_names == ["Cake", "Omelette"]
    assert stats["top_rated"][1]["avg_rating"] == 7.0
    assert stats["top_ingredients"][0] == {"ingredient": "eggs", "recipes_count": 2}
    assert len(stats["categories"]) == 3

def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]