# SmartPantry AI
# Recipe recommendation module

import os
import requests
from dotenv import load_dotenv
from modules.recall_checker import is_recipe_eligible

from datetime import date

from modules.storage_guidance import (
    adapt_pantry_item,
    evaluate_foodkeeper,
    evaluate_leftovers,
)

load_dotenv(".env")

spoonacular_api_key = os.getenv("SPOONACULAR_API_KEY")

def fetch_spoonacular_recipes(ingredients):
    spoonacular_url = "https://api.spoonacular.com/recipes/findByIngredients"

    params = {
        "apiKey": spoonacular_api_key,
        "ingredients": ", ".join(ingredients),
        "number": 5,
        "ranking": 1,
        "ignorePantry": True,
    }

    response = requests.get(
        spoonacular_url,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    recipe_data = response.json()

    if not isinstance(recipe_data, list):
        raise ValueError(
            "Unexpected Spoonacular response: expected a list of recipes"
        )
    return recipe_data


def fetch_spoonacular_recipe_details(recipe_id):
    """Retrieve detailed information for a selected recipe."""

    if not isinstance(recipe_id, int) or recipe_id <= 0:
        raise ValueError("A valid recipe ID is required.")

    spoonacular_url = (
        f"https://api.spoonacular.com/recipes/"
        f"{recipe_id}/information"
    )

    params = {
        "apiKey": spoonacular_api_key,
        "includeNutrition": False,
    }

    response = requests.get(
        spoonacular_url,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    recipe_data = response.json()

    if not isinstance(recipe_data, dict):
        raise ValueError(
            "Unexpected Spoonacular response: "
            "expected a recipe information dictionary"
        )

    return recipe_data


def normalize_ingredient_name(name):
    cleaned_name = name.strip().lower()

    return cleaned_name

ingredient_aliases = {
    "baby spinach": "spinach",
    "chicken breasts": "chicken breast",
    "brown rice": "rice",
    "basmati rice": "rice",
    "regular rice": "rice",
    "jasmine rice": "rice",
    "carrots": "carrot",
    "onions": "onion",
    "garlic clove": "garlic",
    "garlic cloves": "garlic",
    "tomatoes": "tomato",
    "bay leaves": "bay leaf",
    "asparagus spears": "asparagus",
}

def convert_spoonacular_recipe(recipe):
    ingredients = []

    required_fields = (
        "title",
        "usedIngredients",
        "missedIngredients"
    )

    for field in required_fields:
        if field not in recipe:
            raise ValueError(
                f"Incomplete Spoonacular recipe: missing {field}"
            )

    for ingredient in recipe["usedIngredients"]:
        ingredients.append(ingredient["name"])

    for ingredient in recipe["missedIngredients"]:
        ingredients.append(ingredient["name"])

    return {
        "name": recipe["title"],
        "ingredients": ingredients,
        "id": recipe.get("id"),
        "image": recipe.get("image"),
    }

def convert_spoonacular_recipe_details(recipe):
    """Convert detailed recipe ingredients for eligibility checks."""

    detailed_ingredients = recipe.get("extendedIngredients")

    if not isinstance(detailed_ingredients, list) or not detailed_ingredients:
        raise ValueError(
            "Complete recipe ingredient information is unavailable."
        )

    ingredients = []

    for ingredient in detailed_ingredients:
        if not isinstance(ingredient, dict):
            raise ValueError("Invalid detailed recipe ingredient.")

        name = ingredient.get("name")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Detailed recipe ingredient name is missing.")

        ingredients.append(name.strip())

    return {
        "name": recipe["title"],
        "ingredients": ingredients,
        "id": recipe.get("id"),
        "image": recipe.get("image"),
    }


def canonical_ingredient_name(name):
    """Resolve an ingredient to its supported canonical name."""

    cleaned_name = normalize_ingredient_name(name)

    return ingredient_aliases.get(
        cleaned_name, cleaned_name
    )


def ingredients_match(pantry_name, recipe_name):
    return (
        canonical_ingredient_name(pantry_name)
        == canonical_ingredient_name(recipe_name)
    )
    

def get_pantry_names(pantry):
    pantry_names = []

    for item in pantry:
        pantry_names.append(item["name"])
    return pantry_names

def parse_recipe_priority_date(value):
    """Parse a pantry priority date without guessing invalid values."""
    if type(value) is date:
        return value

    if not isinstance(value, str):
        return None

    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def evaluate_recipe_priority(pantry_item, *, as_of):
    """Combine package dates and supported storage reminders."""
    package_date = parse_recipe_priority_date(
        pantry_item.get("expiration_date")
    )

    storage_item = adapt_pantry_item(pantry_item)

    foodkeeper_result = evaluate_foodkeeper(
        storage_item, as_of=as_of
    )

    leftovers_result = evaluate_leftovers(
        storage_item, as_of=as_of
    )

    candidates = []

    if package_date is not None:
        candidates.append((package_date, "Package date"))

    for result in (foodkeeper_result, leftovers_result):
        reminder_date = parse_recipe_priority_date(
            result.get("recommended_use_date")
        )

        if reminder_date is not None and result.get("source"):
            candidates.append(
                (reminder_date, result["source"])
            )

    storage_range_exceeded = False

    for result in (foodkeeper_result, leftovers_result):
        range_end_date = parse_recipe_priority_date(
            result.get("storage_range_end_date")
        )

        if (
            range_end_date is not None
            and result.get("source")
            and range_end_date < as_of
        ):
            storage_range_exceeded = True

    priority_date = None
    priority_source = None
    days_remaining = None

    if candidates:
        priority_date, priority_source = min(
            candidates, key=lambda candidate: candidate[0]
        )

        days_remaining = (priority_date - as_of).days

    return {
        "priority_date": (
            priority_date.isoformat()
            if priority_date is not None
            else None
        ),
        "priority_source": priority_source,
        "days_until_expiration": days_remaining,
        "package_date_passed": (
            package_date is not None
            and package_date < as_of
        ),
        "storage_range_exceeded": storage_range_exceeded,
        "foodkeeper_result": foodkeeper_result,
        "leftovers_result": leftovers_result,
    }

def is_storage_eligible_for_recipe(priority_result):
    """Apply date-based restrictions to recipe recommendations."""
    if priority_result.get("package_date_passed"):
        return False

    if priority_result.get("storage_range_exceeded"):
        return False

    return True


def get_expiration_points(days_until_expiration):
    if days_until_expiration is None:
        return 0
    elif days_until_expiration < 0:
        return 0
    elif days_until_expiration <= 1:
        return 3
    elif days_until_expiration <= 3:
        return 2
    else:
        return 0

def calculate_total_expiration_points(pantry):
    total_points = 0

    for item in pantry:
        days = item.get("days_until_expiration")

        if days is not None:
            total_points += get_expiration_points(days)
        

    return total_points

def check_recipe_ingredients(recipe, pantry_names):
    available_count = 0 
    missing_count = 0

    for ingredient in recipe["ingredients"]:
        ingredient_found = False

        for pantry_name in pantry_names:
            if ingredients_match(pantry_name, ingredient):
                ingredient_found = True  
                break      

        if ingredient_found == True:
            available_count = available_count + 1
        else:
            missing_count = missing_count + 1

    return available_count, missing_count

    
def calculate_recipe_expiration_score(recipe, pantry):
    expiration_score = 0

    for item in pantry:
        if any(
            ingredients_match(item["name"], ingredient)
            for ingredient in recipe["ingredients"]
        ):
            days = item.get("days_until_expiration")

            expiration_score += get_expiration_points(days)

    return expiration_score

def calculate_pantry_coverage(available_count, total_ingredients):
    if total_ingredients > 0:
        pantry_coverage = (available_count / total_ingredients) * 100
    else:
        pantry_coverage = 0
  
    return pantry_coverage

def calculate_expiration_coverage(expiration_score, total_expiration_points):
    if total_expiration_points > 0:
        expiration_coverage = (expiration_score / total_expiration_points) * 100
    else:
        expiration_coverage = 0

    return expiration_coverage

def calculate_final_score(
    pantry_coverage,
    expiration_coverage,
    pantry_weight,
    expiration_weight
):
    final_score = (
        pantry_coverage * pantry_weight
        + expiration_coverage * expiration_weight
    )

    return final_score

def score_recipe(
        recipe,
        pantry,
        pantry_weight,
        expiration_weight
):
    pantry_names = get_pantry_names(pantry)

    available_count, missing_count = check_recipe_ingredients(
        recipe,
        pantry_names
    )

    expiration_score = calculate_recipe_expiration_score(
        recipe,
        pantry
    )

    total_ingredients = len(recipe["ingredients"])

    pantry_coverage = calculate_pantry_coverage(
        available_count,
        total_ingredients
    )

    total_expiration_points = calculate_total_expiration_points(pantry)

    expiration_coverage = calculate_expiration_coverage(
        expiration_score,
        total_expiration_points
    )

    final_score = calculate_final_score(
        pantry_coverage,
        expiration_coverage,
        pantry_weight,
        expiration_weight
    )

    return (
        available_count,
        missing_count,
        expiration_score,
        expiration_coverage,
        final_score,
        pantry_coverage
    )                                                                                                                                                          

def rank_recipes (
    recipes,
    pantry,
    pantry_weight,
    expiration_weight
):
    recipe_results = []

    for recipe in recipes:
        (
            available_count,
            missing_count,
            expiration_score,
            expiration_coverage,
            final_score,
            pantry_coverage
        ) = score_recipe(
            recipe,
            pantry,
            pantry_weight,
            expiration_weight
        )

        recipe_result = {
            "name": recipe["name"],
            "score": final_score,
            "ingredients": recipe["ingredients"],
            "available_count": available_count,
            "missing_count": missing_count,
            "pantry_coverage": pantry_coverage,
            "id": recipe.get("id"),
            "image": recipe.get("image"),
        }

        recipe_results.append(recipe_result)

    recipe_results.sort(
        key=lambda result: result["score"],
        reverse=True
    )

    return recipe_results

def have_distinct_product_identities(first_item, second_item):
    """Check whether pantry batches have distinct product identifiers."""

    for field in ("upc", "brand"):
        first_value = first_item.get(field)
        second_value = second_item.get(field)

        if (
            isinstance(first_value, str)
            and isinstance(second_value, str)
            and first_value.strip()
            and second_value.strip()
        ):
            return (
                first_value.strip().casefold()
                != second_value.strip().casefold()
            )

    return False

def is_pantry_batch_recipe_eligible(
    item,
    pantry,
    item_recall_results,
    acknowledge_incomplete=False
):
    """Evaluate recipe eligibility for an individual pantry batch."""

    result = item_recall_results.get(item["id"], {})

    if not is_recipe_eligible(
        result,
        acknowledge_incomplete=acknowledge_incomplete
    ):
        return False

    ingredient_name = canonical_ingredient_name(item["name"])

    for other_item in pantry:
        if other_item["id"] == item["id"]:
            continue

        if canonical_ingredient_name(other_item["name"]) != ingredient_name:
            continue

        other_result = item_recall_results.get(other_item["id"], {})

        if not is_recipe_eligible(
            other_result,
            acknowledge_incomplete=acknowledge_incomplete
        ):
            if not have_distinct_product_identities(item, other_item):
                return False

    return True


def build_ingredient_recall_results(
    pantry,
    item_recall_results,
    *,
    item_priority_results=None
):
    """Aggregate recall and optional storage eligibility by ingredient."""

    ingredient_results = {}

    if item_priority_results is not None:
        eligible_pantry = filter_pantry_by_recipe_eligibility(
            pantry,
            item_recall_results,
            item_priority_results,
            acknowledge_incomplete=True
        )
    else:
        eligible_pantry = filter_pantry_by_recall_status(
            pantry,
            item_recall_results,
            acknowledge_incomplete=True
        )

    eligible_item_ids = {
        item["id"] for item in eligible_pantry
    }

    for item in pantry:
        name = canonical_ingredient_name(item["name"])

        if name not in ingredient_results:
            ingredient_results[name] = {
                "status": "POSSIBLE_MATCH",
                "check_status": "INCOMPLETE",
            }

        if item["id"] in eligible_item_ids:
            ingredient_results[name]["status"] = "NO_MATCH"

    return ingredient_results


def filter_pantry_by_recall_status(
    pantry,
    item_recall_results,
    acknowledge_incomplete=False
):
    """Return pantry batches eligible for recipe recommendations."""

    return [
        item
        for item in pantry
        if is_pantry_batch_recipe_eligible(
            item,
            pantry,
            item_recall_results,
            acknowledge_incomplete=acknowledge_incomplete
        )
    ]

def filter_pantry_by_recipe_eligibility(
    pantry,
    item_recall_results,
    item_priority_results,
    acknowledge_incomplete=False
):
    """Return batches that meet recall and storage requirements."""

    recall_eligible_pantry = filter_pantry_by_recall_status(
        pantry,
        item_recall_results,
        acknowledge_incomplete=acknowledge_incomplete
    )

    return [
        item
        for item in recall_eligible_pantry
        if item["id"] in item_priority_results
        and is_storage_eligible_for_recipe(
            item_priority_results[item["id"]]
        )
    ]

def normalize_ingredient_recall_results(
    recall_results,
    acknowledge_incomplete=False
):
    """Normalize recall keys while preserving blocking results."""

    normalized_recall_results = {}

    for name, result in recall_results.items():
        key = canonical_ingredient_name(name)

        if key not in normalized_recall_results:
            normalized_recall_results[key] = result

        elif not is_recipe_eligible(
            result,
            acknowledge_incomplete=acknowledge_incomplete
        ):
            normalized_recall_results[key] = result

    return normalized_recall_results

def filter_recipes_by_recall_status(
    recipes,
    pantry,
    recall_results,
    acknowledge_incomplete=False
):
    
    """Exclude recipes using pantry ingredients without verified recall clearance."""
    eligible_recipes = []

    normalized_recall_results = (
        normalize_ingredient_recall_results(
            recall_results,
            acknowledge_incomplete=acknowledge_incomplete
        )
    )

    for recipe in recipes:
        pantry_ingredients = [
            item["name"]
            for item in pantry
            if any(
                ingredients_match(item["name"], ingredient)
                for ingredient in recipe["ingredients"]
            )
        ]

        all_ingredients_clear = all(
            is_recipe_eligible(
                normalized_recall_results.get(
                    canonical_ingredient_name(name), {}
                ),
                acknowledge_incomplete=acknowledge_incomplete
            )
            for name in pantry_ingredients
        )

        if pantry_ingredients and all_ingredients_clear:
            eligible_recipes.append(recipe)

    return eligible_recipes

def suggest_verified_recipe_alternatives(recipes, pantry, recall_results):
    """ Suggest alternatives only when unsafe or unverified ingredients are explicitly optional."""
    alternatives = []

    for recipe in recipes:
        optional_ingredients = recipe.get("optional_ingredients", [])

        if not optional_ingredients:
            continue

        removed_ingredients = []

        for ingredient in optional_ingredients:
            recall_result = recall_results.get(ingredient, {})

            if not is_recipe_eligible(recall_result):
                removed_ingredients.append(ingredient)

        required_ingredients = [
            ingredient
            for ingredient in recipe["ingredients"]
            if ingredient not in optional_ingredients
        ]

        required_pantry_ingredients = [
            item["name"]
            for item in pantry
            if any(
                ingredients_match(item["name"], ingredient)
                for ingredient in required_ingredients
            )
            
        ]

        all_required_clear = all(
            is_recipe_eligible(recall_results.get(name, {}))
            for name in required_pantry_ingredients
        )

        if(
            len(required_pantry_ingredients) != len(required_ingredients)
            or not all_required_clear
        ):
            continue

        if removed_ingredients:
            alternative = {
                "name": recipe["name"],
                "ingredients": [
                    ingredient
                    for ingredient in recipe["ingredients"]
                    if ingredient not in removed_ingredients
                ],
                "removed_ingredients": removed_ingredients
            }

            alternatives.append(alternative)    

    return alternatives


def rank_recall_checked_recipes(
    recipes,
    pantry,
    recall_results,
    pantry_weight=0.60,
    expiration_weight=0.40,
    acknowledge_incomplete=False,
    *,
    item_recall_results=None,
    item_priority_results=None
):

    if item_priority_results is not None and item_recall_results is None:
        return []

    if item_recall_results is not None:
        recall_results = build_ingredient_recall_results(
            pantry,
            item_recall_results,
            item_priority_results=item_priority_results
        )

    eligible_recipes = filter_recipes_by_recall_status(
        recipes,
        pantry,
        recall_results,
        acknowledge_incomplete=acknowledge_incomplete
    )

    if item_recall_results is not None:
        if item_priority_results is not None:
            eligible_pantry = filter_pantry_by_recipe_eligibility(
                pantry,
                item_recall_results,
                item_priority_results,
                acknowledge_incomplete=acknowledge_incomplete
            )
        else:
            eligible_pantry = filter_pantry_by_recall_status(
                pantry,
                item_recall_results,
                acknowledge_incomplete=acknowledge_incomplete
            )

    else:
        normalized_recall_results = (
            normalize_ingredient_recall_results(
                recall_results,
                acknowledge_incomplete=acknowledge_incomplete
            )
        )

        eligible_pantry = [
            item
            for item in pantry
            if is_recipe_eligible(
                normalized_recall_results.get(
                    canonical_ingredient_name(item["name"]), {}
                ),
                acknowledge_incomplete=acknowledge_incomplete
            )
        ]

    if item_priority_results is not None:
        eligible_pantry = [
            {
                **item,
                "days_until_expiration": item_priority_results[
                    item["id"]
                ].get("days_until_expiration"),
            }
            for item in eligible_pantry
        ]

    return rank_recipes(
        eligible_recipes,
        eligible_pantry,
        pantry_weight,
        expiration_weight
    )

def rank_spoonacular_recipes(
        spoonacular_recipes,
        pantry,
        pantry_weight=0.60,
        expiration_weight=0.40
):
        converted_recipes = [
            convert_spoonacular_recipe(recipe)
            for recipe in spoonacular_recipes
        ]

        return rank_recipes(
            converted_recipes,
            pantry,
            pantry_weight,
            expiration_weight
        )

