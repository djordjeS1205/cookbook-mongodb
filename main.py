from recipes import create_recipe, get_all_recipes, get_recipe_by_name, delete_recipe, add_rating, update_recipe, DuplicateRecipeError

def handle_add_recipe():
    print("\n--- New recipe ---")
    name = input("Name: ")
    category = input("Category (breakfast/lunch/dinner/dessert): ")
    prep_time_min = int(input("Preparation time (minutes): "))

    ingredients = []
    print("Enter ingredients (press Enter to finish):")
    while True:
        ingredient_name = input("  Ingredient: ")
        if ingredient_name == "":
            break
        quantity = float(input("  Quantity: "))
        unit = input("  Unit (g, ml, pcs...): ")
        ingredients.append({"name": ingredient_name, "quantity": quantity, "unit": unit})

    steps = []
    print("Enter preparation steps (press Enter to finish):")
    while True:
        step = input(f"  Step {len(steps) + 1}: ")
        if step == "":
            break
        steps.append(step)

    tags_text = input("Tags (comma separated): ")
    tags = []
    for t in tags_text.split(","):
        t = t.strip()
        if t != "":
            tags.append(t)

    try:
        recipe_id = create_recipe(name, category, prep_time_min, ingredients, steps, tags)
    except DuplicateRecipeError as error:
        print(error)
        return
    print(f"Recipe saved! ID: {recipe_id}")


def handle_show_all():
    print("\n--- All recipes ---")
    recipes = get_all_recipes()
    if len(recipes) == 0:
        print("No recipes yet.")
        return
    for r in recipes:
        print(f"- {r['name']} ({r.get('category', '?')}, {r.get('prep_time_min', '?')} min)")


def handle_show_one():
    name = input("Recipe name: ")
    r = get_recipe_by_name(name)

    if r is None:
        print("Recipe not found.")
        return

    print(f"\n=== {r['name']} ===")
    print(f"Category: {r.get('category', '?')}")
    print(f"Preparation time: {r.get('prep_time_min', '?')} min")

    ratings = r.get("ratings", [])
    if len(ratings) == 0:
        print("Rating: no ratings yet")
    else:
        average = round(sum(ratings) / len(ratings), 2)
        print(f"Rating: {average} ({len(ratings)} ratings)")

    print("\nIngredients:")
    for i in r.get("ingredients", []):
        print(f"  - {i['name']}: {i['quantity']} {i['unit']}")

    print("\nSteps:")
    for number, step in enumerate(r.get("steps", []), start=1):
        print(f"  {number}. {step}")

    if r.get("tags"):
        print("\nTags: " + ", ".join(r["tags"]))


def handle_delete():
    name = input("Recipe name: ")
    if delete_recipe(name):
        print("Recipe deleted.")
    else:
        print("Recipe not found.")


def handle_rate():
    name = input("Recipe name: ")
    rating = int(input("Rating (1-10): "))
    try:
        found = add_rating(name, rating)
    except ValueError as error:
        print(error)
        return

    if found:
        print("Rating saved.")
    else:
        print("Recipe not found.")


def handle_edit():
    name = input("Recipe name to edit: ")
    r = get_recipe_by_name(name)

    if r is None:
        print("Recipe not found.")
        return

    print("Enter a new value or just press Enter to keep the current one.")
    changes = {}

    new_name = input(f"Name [{r['name']}]: ")
    if new_name != "":
        changes["name"] = new_name

    new_category = input(f"Category [{r.get('category', '')}]: ")
    if new_category != "":
        changes["category"] = new_category

    new_time = input(f"Preparation time in minutes [{r.get('prep_time_min', '')}]: ")
    if new_time != "":
        changes["prep_time_min"] = int(new_time)

    if len(changes) == 0:
        print("Nothing changed.")
        return

    try:
        updated = update_recipe(r["_id"], changes)
    except DuplicateRecipeError as error:
        print(error)
        return

    if updated:
        print("Recipe updated.")
    else:
        print("Values are the same, nothing changed.")


def menu():
    while True:
        print("\n=== MY COOKBOOK ===")
        print("1. Add recipe")
        print("2. Show all recipes")
        print("3. Show one recipe")
        print("4. Delete recipe")
        print("5. Rate recipe")
        print("6. Edit recipe")
        print("0. Exit")
        choice = input("Choice: ")

        if choice == "1":
            handle_add_recipe()
        elif choice == "2":
            handle_show_all()
        elif choice == "3":
            handle_show_one()
        elif choice == "4":
            handle_delete()
        elif choice == "5":
            handle_rate()
        elif choice == "6":
            handle_edit()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Unknown option.")


if __name__ == "__main__":
    menu()