from datetime import date
from unittest.mock import patch

from modules.recipe_recommender import (
    evaluate_recipe_priority,
    filter_pantry_by_recipe_eligibility,
    build_ingredient_recall_results,
    canonical_ingredient_name,
    fetch_spoonacular_recipes,
    convert_spoonacular_recipe,
    rank_recall_checked_recipes,
)

REFERENCE_DATE = date(2026, 11, 28)

def build_test_pantry():
    return [
        {
            "id": 1,
            "name": "spinach",
            "purchase_date": "2026-11-26",
            "storage_location": "REFRIGERATOR",
            "food_classification": "REGULAR",
        },
        {
            "id": 2,
            "name": "spinach",
            "expiration_date": "2026-11-27",
        },
        {
            "id": 3,
            "name": "chicken breast",
            "expiration_date": "2026-11-27",
        },
        {
            "id": 4,
            "name": "rice",
            "storage_location": "PANTRY",
        },
        {
            "id": 5,
            "name": "cooked meat or poultry",
            "prepared_date": "2026-11-22",
            "storage_location": "REFRIGERATOR",
            "food_classification": "COOKED",
            "preparation_state": "COOKED",
        },
        {
            "id": 6,
            "name": "tomato",
            "brand": "Test Brand",
        },
    ]


def build_test_recall_results():
    return {
        item_id: {
            "status": (
                "POSSIBLE_MATCH" if item_id == 6 else "NO_MATCH"
            ),
            "check_status": "INCOMPLETE",
            "fda_retrieval_failed": False,
            "usda_retrieval_failed": False,
        }
        for item_id in range(1, 7)
    }

def test_integrated_pantry_eligibility():
    pantry = build_test_pantry()
    recall_results = build_test_recall_results()

    priority_results = {
        item["id"]: evaluate_recipe_priority(
            item,
            as_of=REFERENCE_DATE
        )
        for item in pantry
    }

    eligible_pantry = filter_pantry_by_recipe_eligibility(
        pantry,
        recall_results,
        priority_results,
        acknowledge_incomplete=True
    )

    eligible_ids = {
        item["id"] for item in eligible_pantry
    }

    ingredient_names = sorted({
        canonical_ingredient_name(item["name"])
        for item in eligible_pantry
    })

    assert priority_results[1]["days_until_expiration"] == 1
    assert priority_results[2]["package_date_passed"] is True
    assert priority_results[3]["package_date_passed"] is True
    assert priority_results[4]["days_until_expiration"] is None
    assert priority_results[5]["storage_range_exceeded"] is True

    assert eligible_ids == {1, 4}
    assert ingredient_names == ["rice", "spinach"]

def build_test_spoonacular_response():
    return [
        {
            "title": "Rice Bowl",
            "usedIngredients": [
                {"name": "rice"},
            ],
            "missedIngredients": [],
        },
        {
            "title": "Spinach Rice Bowl",
            "usedIngredients": [
                {"name": "spinach"},
                {"name": "rice"},
            ],
            "missedIngredients": [],
        },
        {
            "title": "Chicken Rice Bowl",
            "usedIngredients": [
                {"name": "rice"},
            ],
            "missedIngredients": [
                {"name": "chicken breast"},
            ],
        },
        {
            "title": "Tomato Rice Bowl",
            "usedIngredients": [
                {"name": "rice"},
            ],
            "missedIngredients": [
                {"name": "tomato"},
            ],
        },
        {
            "title": "Leftover Meat Rice Bowl",
            "usedIngredients": [
                {"name": "rice"},
            ],
            "missedIngredients": [
                {"name": "cooked meat or poultry"},
            ],
        },
    ]

def test_integrated_recipe_recommendation_pipeline():
    pantry = build_test_pantry()
    recall_results = build_test_recall_results()

    priority_results = {
        item["id"]: evaluate_recipe_priority(
            item,
            as_of=REFERENCE_DATE
        )
        for item in pantry
    }

    ingredient_results = build_ingredient_recall_results(
        pantry,
        recall_results,
        item_priority_results=priority_results
    )

    eligible_pantry = filter_pantry_by_recipe_eligibility(
        pantry,
        recall_results,
        priority_results,
        acknowledge_incomplete=True
    )

    ingredient_names = sorted({
        canonical_ingredient_name(item["name"])
        for item in eligible_pantry
    })

    with patch.dict(
        "os.environ",
        {"SPOONACULAR_API_KEY": "test-key"}
    ):
        with patch(
            "modules.recipe_recommender.requests.get"
        ) as mock_get:

            mock_get.return_value.raise_for_status.return_value = None

            mock_get.return_value.json.return_value = (
                build_test_spoonacular_response()
            )

            spoonacular_results = fetch_spoonacular_recipes(
                ingredient_names
            )

            mock_get.assert_called_once()

            request_params = mock_get.call_args.kwargs["params"]

            assert request_params["ingredients"] == "rice, spinach"

    converted_recipes = [
        convert_spoonacular_recipe(recipe)
        for recipe in spoonacular_results
    ]

    ranked_recipes = rank_recall_checked_recipes(
        converted_recipes,
        pantry,
        ingredient_results,
        pantry_weight=0.60,
        expiration_weight=0.40,
        acknowledge_incomplete=True,
        item_recall_results=recall_results,
        item_priority_results=priority_results
    )

    assert len(spoonacular_results) == 5
    assert len(converted_recipes) == 5
    assert len(ranked_recipes) == 2

    assert [recipe["name"] for recipe in ranked_recipes] == [
        "Spinach Rice Bowl",
        "Rice Bowl",
    ]

    assert ranked_recipes[0]["score"] == 100.0
    assert ranked_recipes[1]["score"] == 60.0

    assert ranked_recipes[0]["available_count"] == 2
    assert ranked_recipes[0]["missing_count"] == 0

def test_integrated_pipeline_requires_acknowledgment():
    pantry = build_test_pantry()
    recall_results = build_test_recall_results()

    priority_results = {
        item["id"]: evaluate_recipe_priority(
            item,
            as_of=REFERENCE_DATE
        )
        for item in pantry
    }

    ingredient_results = build_ingredient_recall_results(
        pantry,
        recall_results,
        item_priority_results=priority_results
    )

    eligible_pantry = filter_pantry_by_recipe_eligibility(
        pantry,
        recall_results,
        priority_results,
        acknowledge_incomplete=False
    )

    converted_recipes = [
        convert_spoonacular_recipe(recipe)
        for recipe in build_test_spoonacular_response()
    ]

    ranked_recipes = rank_recall_checked_recipes(
        converted_recipes,
        pantry,
        ingredient_results,
        acknowledge_incomplete=False,
        item_recall_results=recall_results,
        item_priority_results=priority_results
    )

    assert eligible_pantry == []
    assert ranked_recipes == []

