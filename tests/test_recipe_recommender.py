from unittest.mock import patch, Mock
from modules.recipe_recommender import (
    rank_recipes,
    ingredients_match,
    get_expiration_points,
    convert_spoonacular_recipe,
    rank_spoonacular_recipes,
    fetch_spoonacular_recipes,
    fetch_spoonacular_recipe_details,
    filter_recipes_by_recall_status,
    rank_recall_checked_recipes,
    suggest_verified_recipe_alternatives,
    build_ingredient_recall_results,
    filter_pantry_by_recall_status,
    have_distinct_product_identities,
    is_pantry_batch_recipe_eligible,
    parse_recipe_priority_date,
    evaluate_recipe_priority,
    is_storage_eligible_for_recipe,
    filter_pantry_by_recipe_eligibility,
    calculate_recipe_expiration_score,
    calculate_total_expiration_points,
    convert_spoonacular_recipe_details,
)

from modules.pantry_manager import PantryManager
from datetime import date

import pytest
from unittest.mock import patch

import requests


def test_recipe_ranking():
    pantry = [
         {
            "name": "chicken breast",
            "quantity": 2,
            "unit": "pieces",
            "days_until_expiration": 2
        },
        {
            "name": "spinach",
            "quantity": 1,
            "unit": "bag",
            "days_until_expiration": 1
        },
        {
            "name": "rice",
            "quantity": 2,
            "unit": "cups",
            "days_until_expiration": 30
        }
    ]

    recipes = [
        {
            "name": "Chicken Rice Bowl",
            "ingredients": ["chicken breast", "rice"]
        },
        {
            "name": "Chicken Spinach Rice Bowl",
            "ingredients": ["chicken breast", "spinach", "rice", "garlic"]
        }
    ]

    ranked_recipes = rank_recipes(
        recipes,
        pantry,
        0.60,
        0.40
    )

    assert ranked_recipes[0]["name"] == "Chicken Spinach Rice Bowl"
    assert ranked_recipes[0]["score"] == 85
    assert ranked_recipes[1]["name"] == "Chicken Rice Bowl"
    assert ranked_recipes[1]["score"] == 76

def test_ingredient_matching():
    assert ingredients_match("spinach", "baby spinach") is True
    assert ingredients_match("rice", "rice vinegar") is False
    assert ingredients_match("chicken breast", "chicken breasts") is True
    assert ingredients_match("rice", "rice") is True

def test_expiration_priority():
    assert get_expiration_points(0) == 3
    assert get_expiration_points(1) == 3
    assert get_expiration_points(2) == 2
    assert get_expiration_points(3) == 2
    assert get_expiration_points(4) == 0
    assert get_expiration_points(30) == 0

def test_empty_pantry():
    recipes = [
        {
            "name": "Chicken Rice Bowl",
            "ingredients": ["chicken breast", "rice"]
        }
    ]

    ranked_recipes = rank_recipes(
        recipes,
        [],
        0.60,
        0.40
    )

    assert ranked_recipes[0]["name"] == "Chicken Rice Bowl"
    assert ranked_recipes[0]["score"] == 0    

def test_empty_recipe_list():
    pantry = [
        {
            "name": "spinach",
            "quantity": 1,
            "unit": "bag",
            "days_until_expiration": 1
        }
    ]

    ranked_recipes = rank_recipes(
        [],
        pantry,
        0.60,
        0.40
    )

    assert ranked_recipes == []

def test_spoonacular_conversion():
    spoonacular_recipe = {
        "title": "Chicken Spinach Rice Bowl",
        "usedIngredients": [
            {"name": "chicken breast"},
            {"name": "spinach"},
            {"name": "rice"}
        ],
        "missedIngredients": [
            {"name": "garlic"}
        ]
    }

    converted_recipe = convert_spoonacular_recipe(
        spoonacular_recipe
    )

    assert converted_recipe == {
        "name": "Chicken Spinach Rice Bowl",
        "ingredients": [
            "chicken breast",
            "spinach",
            "rice",
            "garlic"
        ],
        "id": None,
        "image": None,
    }

def test_spoonacular_ranking_integration():
    spoonacular_recipes = [
        {
            "title": "Chicken Rice Bowl",
            "usedIngredients": [
                {"name": "chicken breast"},
                {"name": "rice"}
            ],
            "missedIngredients": []
        },
        {
            "title": "Chicken Spinach Rice Bowl",
            "usedIngredients": [
                {"name": "chicken breast"},
                {"name": "spinach"},
                {"name": "rice"}
            ],
            "missedIngredients": [
                {"name": "garlic"}
            ]
        }
    ]

    pantry = [
        {"name": "chicken breast", "days_until_expiration": 2},
        {"name": "spinach", "days_until_expiration": 1},
        {"name": "rice", "days_until_expiration": 30}
    ]

    converted_recipes = [
        convert_spoonacular_recipe(recipe)
        for recipe in spoonacular_recipes
    ]

    ranked_recipes = rank_recipes(
        converted_recipes,
        pantry,
        0.60,
        0.40
    )

    assert [recipe["name"] for recipe in ranked_recipes] == [
        "Chicken Spinach Rice Bowl",
        "Chicken Rice Bowl"
        
    ]

    assert [recipe["score"] for recipe in ranked_recipes] == [85, 76]

    assert ranked_recipes[0]["available_count"] == 3
    assert ranked_recipes[0]["missing_count"] == 1

    assert ranked_recipes[0]["ingredients"] == [
        "chicken breast",
        "spinach",
        "rice",
        "garlic"
    ]



def test_rank_spoonacular_recipes():
    spoonacular_recipes = [
        {
            "title": "Chicken Rice Bowl",
            "usedIngredients": [
                {"name": "chicken breast"},
                {"name": "rice"}
            ],
            "missedIngredients": []
        },
        {
            "title": "Chicken Spinach Rice Bowl",
            "usedIngredients": [
                {"name": "chicken breast"},
                {"name": "spinach"},
                {"name": "rice"}
            ],
            "missedIngredients": [
                {"name": "garlic"}
            ]
        }
    ]

    pantry = [
        {"name": "chicken breast", "days_until_expiration": 2},
        {"name": "spinach", "days_until_expiration": 1},
        {"name": "rice", "days_until_expiration": 30}
    ]

    ranked_recipes = rank_spoonacular_recipes(
        spoonacular_recipes,
        pantry
    )

    assert [recipe["name"] for recipe in ranked_recipes] == [
        "Chicken Spinach Rice Bowl",
        "Chicken Rice Bowl"
    ]

    assert [recipe["score"] for recipe in ranked_recipes] == [85, 76]

    assert ranked_recipes[0]["available_count"] == 3
    assert ranked_recipes[0]["missing_count"] == 1

    assert ranked_recipes[1]["available_count"] == 2
    assert ranked_recipes[1]["missing_count"] == 0

    assert rank_spoonacular_recipes([], pantry) == []

def test_fetch_spoonacular_recipes():
    mock_recipes = [
        {
            "title": "Chicken Rice Bowl",
            "usedIngredients": [
                {"name": "chicken breast"},
                {"name": "rice"}
            ],
            "missedIngredients": []
        }
    ]

    mock_response = Mock()
    mock_response.json.return_value = mock_recipes

    with patch(
        "modules.recipe_recommender.requests.get",
        return_value=mock_response
    ) as mock_get:
        result = fetch_spoonacular_recipes(
            ["chicken breast", "rice"]
        )

    assert result == mock_recipes
    mock_response.raise_for_status.assert_called_once()
    mock_get.assert_called_once()

def test_fetch_spoonacular_api_error():
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("429 Too Many Requests")
    )

    with patch(
        "modules.recipe_recommender.requests.get",
        return_value=mock_response
    ) as mock_get:
        with pytest.raises(
            requests.exceptions.HTTPError,
            match="429 Too Many Requests"
        ):
            fetch_spoonacular_recipes(["chicken breast"])

    mock_get.assert_called_once()

def test_fetch_spoonacular_invalid_response():
    mock_response = Mock()
    mock_response.json.return_value = {
        "message": "Unexpected response format"
    }

    with patch(
        "modules.recipe_recommender.requests.get",
        return_value=mock_response
    ) as mock_get:
        with pytest.raises(
            ValueError,
            match="expected a list of recipes"
        ):
            fetch_spoonacular_recipes(["chicken breast"])

    mock_response.raise_for_status.assert_called_once()
    mock_get.assert_called_once()

def test_spoonacular_missing_recipe_fields():
    incomplete_recipe = {
        "title": "Chicken Rice Bowl",
        "usedIngredients": []
    }

    with pytest.raises(
        ValueError,
        match="Incomplete Spoonacular recipe: missing missedIngredients"
    ):
        convert_spoonacular_recipe(incomplete_recipe)


def test_recall_filter_all_clear():
    recipes = [
        {
            "name": "Spinach Tomato Pasta",
            "ingredients": ["spinach", "tomatoes", "pasta"],
        }
    ]

    pantry = [
        {"name": "spinach"},
        {"name": "tomatoes"},
        {"name": "pasta"},
    ]

    recall_results = {
        name: {"status": "CLEAR", "check_status": "COMPLETE"}
        for name in ["spinach", "tomatoes", "pasta"]
    }

    eligible_recipes = filter_recipes_by_recall_status(
        recipes,
        pantry,
        recall_results,
    )

    assert eligible_recipes == recipes

def test_recall_filter_recalled_ingredient():
    recipes = [
        {
            "name": "Spinach Tomato Pasta",
            "ingredients": ["spinach", "tomatoes", "pasta"],
        }
    ]

    pantry = [
        {"name": "spinach"},
        {"name": "tomatoes"},
        {"name": "pasta"},
    ]

    recall_results = {
        name: {"status": "CLEAR", "check_status": "COMPLETE"}
        for name in ["spinach", "tomatoes", "pasta"]
    }

    recall_results["tomatoes"]["status"] = "RECALLED"

    eligible_recipes = filter_recipes_by_recall_status(
        recipes,
        pantry,
        recall_results,
    )

    assert eligible_recipes == []

def test_recall_filter_incomplete_verification():
    recipes = [
        {
            "name": "Spinach Tomato Pasta",
            "ingredients": ["spinach", "tomatoes", "pasta"],
        }
    ]

    pantry = [
        {"name": "spinach"},
        {"name": "tomatoes"},
        {"name": "pasta"},
    ]

    recall_results = {
        name: {"status": "CLEAR", "check_status": "COMPLETE"}
        for name in ["spinach", "tomatoes", "pasta"]
    }

    recall_results["tomatoes"]["check_status"] = "INCOMPLETE"

    eligible_recipes = filter_recipes_by_recall_status(
        recipes,
        pantry,
        recall_results,
    )

    assert eligible_recipes == []

def test_recall_filter_missing_result():
    recipes = [
        {
            "name": "Spinach Tomato Pasta",
            "ingredients": ["spinach", "tomatoes", "pasta"],
        }
    ]

    pantry = [
        {"name": "spinach"},
        {"name": "tomatoes"},
        {"name": "pasta"},
    ]

    recall_results = {
        name: {"status": "CLEAR", "check_status": "COMPLETE"}
        for name in ["spinach", "pasta"]
    }

    eligible_recipes = filter_recipes_by_recall_status(
        recipes,
        pantry,
        recall_results,
    )

    assert eligible_recipes == []


def test_recall_filter_runs_before_ranking():
    recipes = [
        {
            "name": "Spinach Pasta",
            "ingredients": ["spinach", "pasta"]
        },
        {
            "name": "Tomato Pasta",
            "ingredients": ["tomatoes", "pasta"]
        }
    ]

    pantry = [
        {"name": "spinach", "days_until_expiration": 2},
        {"name": "tomatoes", "days_until_expiration": 2},
        {"name": "pasta", "days_until_expiration": 30}
    ]

    recall_results = {
        "spinach": {"status": "CLEAR", "check_status": "COMPLETE"},
        "tomatoes": {"status": "RECALLED", "check_status": "COMPLETE"},
        "pasta": {"status": "CLEAR", "check_status": "COMPLETE"}
    }

    ranked_recipes = rank_recall_checked_recipes(
        recipes,
        pantry,
        recall_results
    )

    assert len(ranked_recipes) == 1
    assert ranked_recipes[0]["name"] == "Spinach Pasta"


def test_recipe_ranking_with_shared_pantry():
    pantry_manager = PantryManager()
    pantry_manager.add_item("spinach", 1, "bag")

    recipes = [
        {
            "name": "Spinach Salad",
            "ingredients": ["spinach"]
        }
    ]

    ranked_recipes = rank_recipes(
        recipes,
        pantry_manager.get_items(),
        0.60,
        0.40
    )

    assert ranked_recipes[0]["name"] == "Spinach Salad"
    assert ranked_recipes[0]["score"] == 60

def test_optional_unverified_ingredient_can_be_removed():
    recipe = {
        "name": "Spinach Tomato Pasta",
        "ingredients": ["spinach", "tomatoes", "pasta"],
        "optional_ingredients": ["tomatoes"]
    }

    pantry = [
        {"name": "spinach", "days_until_expiration": 2},
        {"name": "tomatoes", "days_until_expiration": 3},
        {"name": "pasta", "days_until_expiration": 30}
    ]

    recall_results = {
        "spinach": {"status": "CLEAR", "check_status": "COMPLETE"},
        "tomatoes": {"status": "UNKNOWN", "check_status": "INCOMPLETE"},
        "pasta": {"status": "CLEAR", "check_status": "COMPLETE"}
    }

    alternatives = suggest_verified_recipe_alternatives(
        [recipe],
        pantry,
        recall_results
    )

    assert alternatives == [
        {
            "name": "Spinach Tomato Pasta",
            "ingredients": ["spinach", "pasta"],
            "removed_ingredients": ["tomatoes"]
        }
    ]


def test_unverified_required_ingredient_blocks_alternative():
    recipe = {
        "name": "Spinach Tomato Pasta",
        "ingredients": ["spinach", "tomatoes", "pasta"],
        "optional_ingredients": ["tomatoes"]
    }

    pantry = [
        {"name": "spinach", "days_until_expiration": 2},
        {"name": "tomatoes", "days_until_expiration": 3},
        {"name": "pasta", "days_until_expiration": 30}
    ]

    recall_results = {
        "spinach": {"status": "UNKNOWN", "check_status": "INCOMPLETE"},
        "tomatoes": {"status": "UNKNOWN", "check_status": "INCOMPLETE"},
        "pasta": {"status": "CLEAR", "check_status": "COMPLETE"}
    }

    alternatives = suggest_verified_recipe_alternatives(
        [recipe],
        pantry,
        recall_results
    )

    assert alternatives == []


def test_missing_required_ingredient_blocks_alternative():
    recipe = {
        "name": "Spinach Tomato Pasta",
        "ingredients": ["spinach", "tomatoes", "pasta"],
        "optional_ingredients": ["tomatoes"]
    }

    pantry = [
        {"name": "tomatoes", "days_until_expiration": 3},
        {"name": "pasta", "days_until_expiration": 30}
    ]

    recall_results = {
        "tomatoes": {"status": "UNKNOWN", "check_status": "INCOMPLETE"},
        "pasta": {"status": "CLEAR", "check_status": "COMPLETE"}
    }

    alternatives = suggest_verified_recipe_alternatives(
        [recipe],
        pantry,
        recall_results
    )

    assert alternatives == [] 


def test_recipe_filter_with_incomplete_acknowledgment():
    from modules.recipe_recommender import filter_recipes_by_recall_status

    recipes = [
        {
            "name": "Spinach Salad",
            "ingredients": ["Spinach"],
        }
    ]

    pantry = [
        {
            "name": "Spinach",
        }
    ]

    recall_results = {
        "Spinach": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        }
    }

    # Incomplete checks block recipes by default.
    assert filter_recipes_by_recall_status(
        recipes, pantry, recall_results
    ) == []

    # Explicit acknowledgment allows the recipe.
    assert filter_recipes_by_recall_status(
        recipes,
        pantry,
        recall_results,
        acknowledge_incomplete=True
    ) == recipes

    # A potential recall match remains blocked.
    recall_results["Spinach"]["status"] = "POSSIBLE_MATCH"

    assert filter_recipes_by_recall_status(
        recipes,
        pantry,
        recall_results,
        acknowledge_incomplete=True
    ) == []

    
def test_build_ingredient_recall_results_no_match():
    pantry = [{"id": 101, "name": "Rice"}]

    results = {
        101: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        }
    }

    assert build_ingredient_recall_results(
        pantry, results
    ) == {
        "rice": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        }
    }

def test_ingredient_recall_results_blocks_flagged_batch():
    pantry = [
        {"id": 101, "name": "Spinach"},
        {"id": 102, "name": "Spinach"},
        {"id": 103, "name": "Rice"},
    ]

    results = {
        101: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
        102: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        103: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    aggregated = build_ingredient_recall_results(
        pantry, results
    )

    assert aggregated["spinach"]["status"] == "POSSIBLE_MATCH"
    assert aggregated["rice"]["status"] == "NO_MATCH"

    assert build_ingredient_recall_results(
        list(reversed(pantry)), results
    ) == aggregated

def test_ingredient_recall_results_blocks_unscreened_item():
    pantry = [{"id": 101, "name": "Apple"}]

    aggregated = build_ingredient_recall_results(
        pantry, {}
    )

    assert aggregated["apple"]["status"] == "POSSIBLE_MATCH"

def test_ingredient_recall_results_blocks_confirmed_recall():
    pantry = [{"id": 101, "name": "Chicken Breast"}]

    results = {
        101: {
            "status": "RECALLED",
            "check_status": "COMPLETE",
        }
    }

    aggregated = build_ingredient_recall_results(
        pantry, results
    )

    assert (
        aggregated["chicken breast"]["status"]
        == "POSSIBLE_MATCH"
    )

def test_ingredient_recall_results_normalizes_names():
    pantry = [
        {"id": 101, "name": "Spinach"},
        {"id": 102, "name": "spinach"},
        {"id": 103, "name": " SPINACH "},
    ]

    results = {
        101: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
        102: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        103: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    aggregated = build_ingredient_recall_results(
        pantry, results
    )

    assert len(aggregated) == 1
    assert aggregated["spinach"]["status"] == "POSSIBLE_MATCH"

    assert build_ingredient_recall_results(
        list(reversed(pantry)), results
    ) == aggregated

def test_recipe_filter_preserves_blocked_normalized_keys():
    pantry = [
        {"name": "Spinach"},
        {"name": "Rice"},
    ]

    recipes = [
        {
            "name": "Spinach Rice",
            "ingredients": ["spinach", "rice"],
        },
        {
            "name": "Plain Rice",
            "ingredients": ["rice"],
        },
    ]

    recall_results = {
        "Spinach": {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        " spinach ": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
        "Rice": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    eligible = filter_recipes_by_recall_status(
        recipes,
        pantry,
        recall_results,
        acknowledge_incomplete=True
    )

    assert eligible == [recipes[1]]

    reversed_results = dict(
        reversed(list(recall_results.items()))
    )

    assert filter_recipes_by_recall_status(
        recipes,
        pantry,
        reversed_results,
        acknowledge_incomplete=True
    ) == eligible

def test_ingredient_recall_results_combines_aliases():
    pantry = [
        {"id": 101, "name": "Spinach"},
        {"id": 102, "name": "Baby Spinach"},
    ]

    results = {
        101: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
        102: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    aggregated = build_ingredient_recall_results(
        pantry, results
    )

    assert len(aggregated) == 1
    assert aggregated["spinach"]["status"] == "POSSIBLE_MATCH"

    assert build_ingredient_recall_results(
        list(reversed(pantry)), results
    ) == aggregated

def test_recipe_filter_blocks_aliases_in_both_directions():
    for pantry_name, recipe_name in [
        ("Spinach", "baby spinach"),
        ("Baby Spinach", "spinach"),
        ("Chicken Breasts", "chicken breast"),
        ("Brown Rice", "rice"),
    ]:
        pantry = [
            {"name": pantry_name},
            {"name": "Tomato"},
        ]

        recipes = [
            {
                "name": "Blocked Recipe",
                "ingredients": [recipe_name, "tomato"],
            },
            {
                "name": "Tomato Salad",
                "ingredients": ["tomato"],
            },
        ]

        recall_results = {
            pantry_name: {
                "status": "POSSIBLE_MATCH",
                "check_status": "INCOMPLETE",
            },
            "Tomato": {
                "status": "NO_MATCH",
                "check_status": "INCOMPLETE",
            },
        }

        eligible = filter_recipes_by_recall_status(
            recipes,
            pantry,
            recall_results,
            acknowledge_incomplete=True
        )

        assert eligible == [recipes[1]]

def test_filter_pantry_excludes_blocked_ingredients():
    pantry = [
        {"id": 101, "name": "Spinach"},
        {"id": 102, "name": "Baby Spinach"},
        {"id": 103, "name": "Rice"},
        {"id": 104, "name": "Apple"},
    ]

    results = {
        101: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
        102: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        103: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    eligible = filter_pantry_by_recall_status(
        pantry,
        results,
        acknowledge_incomplete=True
    )

    assert eligible == [pantry[2]]

def test_filter_pantry_requires_acknowledgment():
    pantry = [
        {
            "id": 101,
            "name": "Rice",
            "quantity": 2,
            "unit": "bags",
            "storage_location": "PANTRY",
            "expiration_date": "2026-12-15",
        }
    ]

    results = {
        101: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        }
    }

    assert filter_pantry_by_recall_status(
        pantry, results
    ) == []

    assert filter_pantry_by_recall_status(
        pantry,
        results,
        acknowledge_incomplete=True
    ) == pantry

def test_filter_pantry_handles_retrieval_failures():
    pantry = [
        {"id": 101, "name": "Rice"},
        {"id": 102, "name": "Tomato"},
    ]

    results = {
        101: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
            "fda_retrieval_failed": True,
            "usda_retrieval_failed": True,
        },
        102: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
            "fda_retrieval_failed": True,
            "usda_retrieval_failed": False,
        },
    }

    eligible = filter_pantry_by_recall_status(
        pantry,
        results,
        acknowledge_incomplete=True
    )

    assert eligible == [pantry[1]]

def test_recall_checked_ranking_excludes_blocked_priority_points():
    pantry = [
        {
            "name": "Spinach",
            "days_until_expiration": 1,
        },
        {
            "name": "Rice",
            "days_until_expiration": 3,
        },
        {
            "name": "Tomato",
            "days_until_expiration": 1,
        },
    ]

    recipes = [
        {
            "name": "Tomato Rice",
            "ingredients": ["tomato", "rice"],
        },
        {
            "name": "Spinach Rice",
            "ingredients": ["spinach", "rice"],
        },
    ]

    recall_results = {
        "spinach": {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        "rice": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
        "tomato": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    ranked = rank_recall_checked_recipes(
        recipes,
        pantry,
        recall_results,
        pantry_weight=0.60,
        expiration_weight=0.40,
        acknowledge_incomplete=True
    )

    assert len(ranked) == 1
    assert ranked[0]["name"] == "Tomato Rice"
    assert ranked[0]["score"] == 100.0
    assert ranked[0]["available_count"] == 2
    assert ranked[0]["missing_count"] == 0

def test_recall_checked_ranking_handles_conflicting_aliases():
    pantry = [
        {
            "name": "Baby Spinach",
            "days_until_expiration": 1,
        },
        {
            "name": "Rice",
            "days_until_expiration": 3,
        },
    ]

    recipes = [
        {
            "name": "Spinach Rice",
            "ingredients": ["spinach", "rice"],
        },
        {
            "name": "Rice Bowl",
            "ingredients": ["rice"],
        },
    ]

    recall_results = {
        "Baby Spinach": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
        "spinach": {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        "rice": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    for results in (
        recall_results,
        dict(reversed(list(recall_results.items())))
    ):
        ranked = rank_recall_checked_recipes(
            recipes,
            pantry,
            results,
            acknowledge_incomplete=True
        )

        assert len(ranked) == 1
        assert ranked[0]["name"] == "Rice Bowl"
        assert ranked[0]["score"] == 100.0

def test_distinct_product_identities_different_brands():
    first = {"brand": "Dole"}
    second = {"brand": "H-E-B"}

    assert have_distinct_product_identities(first, second) is True

def test_distinct_product_identities_different_upcs():
    first = {"upc": "012345678901"}
    second = {"upc": "098765432109"}

    assert have_distinct_product_identities(first, second) is True

def test_distinct_product_identities_missing_metadata():
    first = {"brand": "Dole"}
    second = {"brand": None}

    assert have_distinct_product_identities(first, second) is False
    assert have_distinct_product_identities({}, {}) is False

def test_distinct_product_identities_normalized_brands():
    first = {"brand": " Dole "}
    second = {"brand": "DOLE"}

    assert have_distinct_product_identities(first, second) is False

def test_distinct_product_identities_different_lots_only():
    first = {"brand": "Dole", "lot_code": "A123"}
    second = {"brand": "Dole", "lot_code": "B456"}

    assert have_distinct_product_identities(first, second) is False

def test_distinct_product_identities_same_upc_different_brands():
    first = {
        "brand": "Dole",
        "upc": "012345678901",
    }

    second = {
        "brand": "H-E-B",
        "upc": "012345678901",
    }

    assert have_distinct_product_identities(first, second) is False


def test_distinct_product_identities_same_brand_different_upcs():
    first = {
        "brand": "Dole",
        "upc": "012345678901",
    }

    second = {
        "brand": "Dole",
        "upc": "098765432109",
    }

    assert have_distinct_product_identities(first, second) is True


def test_batch_eligibility_distinct_brands():
    pantry = [
        {"id": 1, "name": "Baby Spinach", "brand": "Dole"},
        {"id": 2, "name": "Spinach", "brand": "H-E-B"},
    ]

    results = {
        1: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        2: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    assert is_pantry_batch_recipe_eligible(
        pantry[0], pantry, results,
        acknowledge_incomplete=True
    ) is False

    assert is_pantry_batch_recipe_eligible(
        pantry[1], pantry, results,
        acknowledge_incomplete=True
    ) is True

def test_batch_eligibility_ambiguous_identity():
    pantry = [
        {"id": 1, "name": "Baby Spinach", "brand": "Dole"},
        {"id": 2, "name": "Spinach", "brand": None},
    ]

    results = {
        1: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        2: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    assert is_pantry_batch_recipe_eligible(
        pantry[1], pantry, results,
        acknowledge_incomplete=True
    ) is False

def test_batch_eligibility_requires_screening_and_acknowledgment():
    pantry = [
        {"id": 1, "name": "Spinach", "brand": "Dole"},
    ]

    results = {
        1: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    assert is_pantry_batch_recipe_eligible(
        pantry[0], pantry, results,
        acknowledge_incomplete=False
    ) is False

    assert is_pantry_batch_recipe_eligible(
        pantry[0], pantry, results,
        acknowledge_incomplete=True
    ) is True

    assert is_pantry_batch_recipe_eligible(
        pantry[0], pantry, {},
        acknowledge_incomplete=True
    ) is False

def test_batch_eligibility_distinct_upcs():
    pantry = [
        {
            "id": 1,
            "name": "Spinach",
            "brand": "Dole",
            "upc": "012345678901",
        },
        {
            "id": 2,
            "name": "Baby Spinach",
            "brand": "Dole",
            "upc": "098765432109",
        },
    ]

    results = {
        1: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        2: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    assert is_pantry_batch_recipe_eligible(
        pantry[1], pantry, results,
        acknowledge_incomplete=True
    ) is True


def test_batch_eligibility_multiple_blocked_batches():
    pantry = [
        {"id": 1, "name": "Spinach", "brand": "Dole"},
        {"id": 2, "name": "Spinach", "brand": None},
        {"id": 3, "name": "Baby Spinach", "brand": "H-E-B"},
    ]

    results = {
        1: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        2: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        3: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    assert is_pantry_batch_recipe_eligible(
        pantry[2], pantry, results,
        acknowledge_incomplete=True
    ) is False


def test_batch_eligibility_unrelated_ingredients():
    pantry = [
        {"id": 1, "name": "Spinach"},
        {"id": 2, "name": "Tomato"},
    ]

    results = {
        1: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        2: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    assert is_pantry_batch_recipe_eligible(
        pantry[1], pantry, results,
        acknowledge_incomplete=True
    ) is True

def test_mixed_batch_ingredient_aggregation():
    pantry = [
        {"id": 1, "name": "Baby Spinach", "brand": "Dole"},
        {"id": 2, "name": "Spinach", "brand": "H-E-B"},
    ]

    results = {
        1: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        2: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    for items in (pantry, list(reversed(pantry))):
        ingredient_results = build_ingredient_recall_results(
            items, results
        )

        eligible_pantry = filter_pantry_by_recall_status(
            items, results,
            acknowledge_incomplete=True
        )

        assert ingredient_results["spinach"]["status"] == "NO_MATCH"
        assert len(eligible_pantry) == 1
        assert eligible_pantry[0]["id"] == 2
        assert eligible_pantry[0]["brand"] == "H-E-B"

def test_ambiguous_batch_ingredient_aggregation():
    pantry = [
        {"id": 1, "name": "Baby Spinach", "brand": "Dole"},
        {"id": 2, "name": "Spinach", "brand": None},
    ]

    results = {
        1: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        2: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    for items in (pantry, list(reversed(pantry))):
        ingredient_results = build_ingredient_recall_results(
            items, results
        )

        eligible_pantry = filter_pantry_by_recall_status(
            items, results,
            acknowledge_incomplete=True
        )

        assert ingredient_results["spinach"]["status"] == "POSSIBLE_MATCH"
        assert eligible_pantry == []

def test_batch_aware_ranking_excludes_blocked_priority_points():
    pantry = [
        {
            "id": 1,
            "name": "Baby Spinach",
            "brand": "Dole",
            "days_until_expiration": 1,
        },
        {
            "id": 2,
            "name": "Spinach",
            "brand": "H-E-B",
            "days_until_expiration": 5,
        },
        {
            "id": 3,
            "name": "Rice",
            "days_until_expiration": 3,
        },
    ]

    item_recall_results = {
        1: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
        2: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
        3: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    recipes = [
        {
            "name": "Spinach Salad",
            "ingredients": ["spinach"],
        },
        {
            "name": "Rice Bowl",
            "ingredients": ["rice"],
        },
    ]

    ranked = rank_recall_checked_recipes(
        recipes,
        pantry,
        {},
        acknowledge_incomplete=True,
        item_recall_results=item_recall_results
    )

    assert len(ranked) == 2
    assert ranked[0]["name"] == "Rice Bowl"
    assert ranked[0]["score"] == 100.0
    assert ranked[1]["name"] == "Spinach Salad"
    assert ranked[1]["score"] == 60.0

def test_batch_aware_ranking_overrides_conflicting_ingredient_results():
    pantry = [
        {
            "id": 1,
            "name": "Spinach",
            "days_until_expiration": 1,
        },
    ]

    recipes = [
        {
            "name": "Spinach Salad",
            "ingredients": ["spinach"],
        },
    ]

    ingredient_results = {
        "spinach": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    item_recall_results = {
        1: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    ranked = rank_recall_checked_recipes(
        recipes,
        pantry,
        ingredient_results,
        acknowledge_incomplete=True,
        item_recall_results=item_recall_results
    )

    assert ranked == []

def test_batch_aware_ranking_blocks_empty_screening_results():
    pantry = [
        {
            "id": 1,
            "name": "Spinach",
            "days_until_expiration": 1,
        },
    ]

    recipes = [
        {
            "name": "Spinach Salad",
            "ingredients": ["spinach"],
        },
    ]

    ingredient_results = {
        "spinach": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    ranked = rank_recall_checked_recipes(
        recipes,
        pantry,
        ingredient_results,
        acknowledge_incomplete=True,
        item_recall_results={}
    )

    assert ranked == []

def test_expiration_points_past_dates():
    assert get_expiration_points(-1) == 0
    assert get_expiration_points(-10) == 0
    assert get_expiration_points(-365) == 0

def test_expiration_points_unknown_date():
    assert get_expiration_points(None) == 0

def test_expiration_points_priority_boundaries():
    assert get_expiration_points(0) == 3
    assert get_expiration_points(1) == 3
    assert get_expiration_points(2) == 2
    assert get_expiration_points(3) == 2
    assert get_expiration_points(4) == 0
    assert get_expiration_points(30) == 0

def test_parse_recipe_priority_date_valid_string():
    assert parse_recipe_priority_date("2026-11-30") == date(2026, 11, 30)


def test_parse_recipe_priority_date_date_object():
    value = date(2026, 11, 30)
    assert parse_recipe_priority_date(value) == value


def test_parse_recipe_priority_date_invalid_strings():
    assert parse_recipe_priority_date("2026-02-30") is None
    assert parse_recipe_priority_date("Unknown") is None
    assert parse_recipe_priority_date("") is None

def test_parse_recipe_priority_date_unsupported_values():
    assert parse_recipe_priority_date(None) is None
    assert parse_recipe_priority_date(20261130) is None
    assert parse_recipe_priority_date([]) is None
    assert parse_recipe_priority_date({}) is None

def test_recipe_priority_package_date_only():
    item = {
        "id": 1,
        "name": "Test product",
        "expiration_date": "2026-11-30",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] == "2026-11-30"
    assert result["priority_source"] == "Package date"
    assert result["days_until_expiration"] == 2
    assert result["package_date_passed"] is False

def test_recipe_priority_past_package_date():
    item = {
        "id": 1,
        "name": "Test product",
        "expiration_date": "2026-11-25",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] == "2026-11-25"
    assert result["days_until_expiration"] == -3
    assert result["package_date_passed"] is True
    assert get_expiration_points(
        result["days_until_expiration"]
    ) == 0

def test_recipe_priority_invalid_package_date():
    item = {
        "id": 1,
        "name": "Test product",
        "expiration_date": "invalid-date",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] is None
    assert result["priority_source"] is None
    assert result["days_until_expiration"] is None
    assert result["package_date_passed"] is False

def test_recipe_priority_foodkeeper_only():
    item = {
        "id": 1,
        "name": "boneless chicken breast",
        "storage_location": "REFRIGERATOR",
        "purchase_date": "2026-11-28",
        "food_classification": "REGULAR",
        "preparation_state": "RAW",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] == "2026-11-29"
    assert result["days_until_expiration"] == 1
    assert result["package_date_passed"] is False
    assert result["priority_source"] == (
        result["foodkeeper_result"]["source"]
    )
    assert get_expiration_points(
        result["days_until_expiration"]
    ) == 3

def test_recipe_priority_foodkeeper_earlier_than_package():
    item = {
        "id": 1,
        "name": "boneless chicken breast",
        "storage_location": "REFRIGERATOR",
        "purchase_date": "2026-11-28",
        "expiration_date": "2026-12-02",
        "food_classification": "REGULAR",
        "preparation_state": "RAW",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] == "2026-11-29"
    assert result["days_until_expiration"] == 1
    assert result["priority_source"] == (
        result["foodkeeper_result"]["source"]
    )
    assert result["package_date_passed"] is False

def test_recipe_priority_foodkeeper_missing_metadata():
    item = {
        "id": 1,
        "name": "boneless chicken breast",
        "storage_location": "REFRIGERATOR",
        "purchase_date": "2026-11-28",
        "food_classification": "REGULAR",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] is None
    assert result["priority_source"] is None
    assert result["days_until_expiration"] is None
    assert result["foodkeeper_result"]["reminder_status"] == "UNKNOWN"

def test_recipe_priority_leftovers_only():
    item = {
        "id": 1,
        "name": "cooked meat or poultry",
        "storage_location": "REFRIGERATOR",
        "prepared_date": "2026-11-26",
        "food_classification": "COOKED",
        "preparation_state": "COOKED",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] == "2026-11-29"
    assert result["days_until_expiration"] == 1
    assert result["package_date_passed"] is False
    assert result["priority_source"] == (
        result["leftovers_result"]["source"]
    )
    assert get_expiration_points(
        result["days_until_expiration"]
    ) == 3

def test_recipe_priority_package_earlier_than_leftovers():
    item = {
        "id": 1,
        "name": "cooked meat or poultry",
        "storage_location": "REFRIGERATOR",
        "prepared_date": "2026-11-28",
        "expiration_date": "2026-11-30",
        "food_classification": "COOKED",
        "preparation_state": "COOKED",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] == "2026-11-30"
    assert result["priority_source"] == "Package date"
    assert result["days_until_expiration"] == 2
    assert result["leftovers_result"]["recommended_use_date"] == (
        "2026-12-01"
    )

def test_recipe_priority_leftovers_missing_prepared_date():
    item = {
        "id": 1,
        "name": "cooked meat or poultry",
        "storage_location": "REFRIGERATOR",
        "purchase_date": "2026-11-26",
        "food_classification": "COOKED",
        "preparation_state": "COOKED",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] is None
    assert result["priority_source"] is None
    assert result["days_until_expiration"] is None
    assert result["leftovers_result"]["reminder_status"] == "UNKNOWN"

def test_recipe_priority_overdue_storage_reminder():
    item = {
        "id": 1,
        "name": "boneless chicken breast",
        "storage_location": "REFRIGERATOR",
        "purchase_date": "2026-11-26",
        "food_classification": "REGULAR",
        "preparation_state": "RAW",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] == "2026-11-27"
    assert result["days_until_expiration"] == -1
    assert result["package_date_passed"] is False
    assert get_expiration_points(
        result["days_until_expiration"]
    ) == 0

def test_recipe_priority_past_package_with_future_reminder():
    item = {
        "id": 1,
        "name": "boneless chicken breast",
        "storage_location": "REFRIGERATOR",
        "purchase_date": "2026-11-28",
        "expiration_date": "2026-11-27",
        "food_classification": "REGULAR",
        "preparation_state": "RAW",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] == "2026-11-27"
    assert result["priority_source"] == "Package date"
    assert result["package_date_passed"] is True
    assert result["foodkeeper_result"]["recommended_use_date"] == (
        "2026-11-29"
    )

def test_recipe_priority_invalid_package_with_valid_reminder():
    item = {
        "id": 1,
        "name": "boneless chicken breast",
        "storage_location": "REFRIGERATOR",
        "purchase_date": "2026-11-28",
        "expiration_date": "invalid-date",
        "food_classification": "REGULAR",
        "preparation_state": "RAW",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["priority_date"] == "2026-11-29"
    assert result["days_until_expiration"] == 1
    assert result["priority_source"] == (
        result["foodkeeper_result"]["source"]
    )
    assert result["package_date_passed"] is False

def test_recipe_priority_foodkeeper_range_exceeded():
    item = {
        "id": 1,
        "name": "boneless chicken breast",
        "storage_location": "REFRIGERATOR",
        "purchase_date": "2026-11-25",
        "food_classification": "REGULAR",
        "preparation_state": "RAW",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["storage_range_exceeded"] is True
    assert result["package_date_passed"] is False

def test_recipe_priority_storage_range_boundary():
    item = {
        "id": 1,
        "name": "boneless chicken breast",
        "storage_location": "REFRIGERATOR",
        "purchase_date": "2026-11-26",
        "food_classification": "REGULAR",
        "preparation_state": "RAW",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["days_until_expiration"] == -1
    assert result["storage_range_exceeded"] is False

def test_recipe_priority_leftovers_range_exceeded():
    item = {
        "id": 1,
        "name": "cooked meat or poultry",
        "storage_location": "REFRIGERATOR",
        "prepared_date": "2026-11-23",
        "food_classification": "COOKED",
        "preparation_state": "COOKED",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["storage_range_exceeded"] is True
    assert result["package_date_passed"] is False

def test_recipe_priority_unknown_storage_range():
    item = {
        "id": 1,
        "name": "Test product",
    }

    result = evaluate_recipe_priority(
        item, as_of=date(2026, 11, 28)
    )

    assert result["storage_range_exceeded"] is False
    assert result["priority_date"] is None
    assert result["days_until_expiration"] is None


def test_storage_eligibility_past_package_date():
    result = {
        "package_date_passed": True,
        "storage_range_exceeded": False,
    }

    assert is_storage_eligible_for_recipe(result) is False

def test_storage_eligibility_exceeded_range():
    result = {
        "package_date_passed": False,
        "storage_range_exceeded": True,
    }

    assert is_storage_eligible_for_recipe(result) is False

def test_storage_eligibility_overdue_reminder():
    result = {
        "package_date_passed": False,
        "storage_range_exceeded": False,
        "days_until_expiration": -1,
    }

    assert is_storage_eligible_for_recipe(result) is True

def test_storage_eligibility_unknown_guidance():
    result = {
        "package_date_passed": False,
        "storage_range_exceeded": False,
        "days_until_expiration": None,
    }

    assert is_storage_eligible_for_recipe(result) is True

def test_combined_recipe_eligibility():
    pantry = [
        {"id": 1, "name": "apple"},
        {"id": 2, "name": "rice"},
        {"id": 3, "name": "spinach"},
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
        2: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
        3: {"status": "POSSIBLE_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
        },
        2: {
            "package_date_passed": True,
            "storage_range_exceeded": False,
        },
        3: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
        },
    }

    result = filter_pantry_by_recipe_eligibility(
        pantry,
        recall_results,
        priority_results,
        acknowledge_incomplete=True
    )

    assert [item["id"] for item in result] == [1]

def test_combined_recipe_eligibility_missing_evaluation():
    pantry = [{"id": 1, "name": "apple"}]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    result = filter_pantry_by_recipe_eligibility(
        pantry,
        recall_results,
        {},
        acknowledge_incomplete=True
    )

    assert result == []

def test_combined_recipe_eligibility_requires_acknowledgment():
    pantry = [{"id": 1, "name": "apple"}]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
        },
    }

    result = filter_pantry_by_recipe_eligibility(
        pantry,
        recall_results,
        priority_results,
        acknowledge_incomplete=False
    )

    assert result == []

def test_combined_recipe_eligibility_preserves_recall_protection():
    pantry = [
        {"id": 1, "name": "spinach"},
        {"id": 2, "name": "spinach"},
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
        2: {"status": "POSSIBLE_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
        },
        2: {
            "package_date_passed": True,
            "storage_range_exceeded": False,
        },
    }

    result = filter_pantry_by_recipe_eligibility(
        pantry,
        recall_results,
        priority_results,
        acknowledge_incomplete=True
    )

    assert result == []

def test_ingredient_aggregation_all_storage_excluded():
    pantry = [
        {"id": 1, "name": "spinach"},
        {"id": 2, "name": "baby spinach"},
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
        2: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": True,
            "storage_range_exceeded": False,
        },
        2: {
            "package_date_passed": False,
            "storage_range_exceeded": True,
        },
    }

    result = build_ingredient_recall_results(
        pantry,
        recall_results,
        item_priority_results=priority_results
    )

    assert result["spinach"]["status"] == "POSSIBLE_MATCH"

def test_ingredient_aggregation_one_storage_eligible_batch():
    pantry = [
        {"id": 1, "name": "apple"},
        {"id": 2, "name": "apple"},
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
        2: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
        },
        2: {
            "package_date_passed": True,
            "storage_range_exceeded": False,
        },
    }

    result = build_ingredient_recall_results(
        pantry,
        recall_results,
        item_priority_results=priority_results
    )

    assert result["apple"]["status"] == "NO_MATCH"

def test_ingredient_aggregation_missing_storage_evaluations():
    pantry = [
        {"id": 1, "name": "rice"},
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    result = build_ingredient_recall_results(
        pantry,
        recall_results,
        item_priority_results={}
    )

    assert result["rice"]["status"] == "POSSIBLE_MATCH"

def test_recipe_ranking_blocks_storage_excluded_ingredient():
    pantry = [
        {"id": 1, "name": "rice"},
        {"id": 2, "name": "spinach"},
    ]

    recipes = [
        {
            "name": "Rice Bowl",
            "ingredients": ["rice"],
        },
        {
            "name": "Spinach Rice",
            "ingredients": ["rice", "spinach"],
        },
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
        2: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
        },
        2: {
            "package_date_passed": False,
            "storage_range_exceeded": True,
        },
    }

    result = rank_recall_checked_recipes(
        recipes,
        pantry,
        {},
        acknowledge_incomplete=True,
        item_recall_results=recall_results,
        item_priority_results=priority_results
    )

    assert [recipe["name"] for recipe in result] == ["Rice Bowl"]

def test_recipe_ranking_excludes_storage_blocked_points():
    pantry = [
        {
            "id": 1,
            "name": "rice",
            "days_until_expiration": 1,
        },
        {
            "id": 2,
            "name": "spinach",
            "days_until_expiration": 1,
        },
    ]

    recipes = [
        {
            "name": "Rice Bowl",
            "ingredients": ["rice"],
        },
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
        2: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
            "days_until_expiration": 1,
        },
        2: {
            "package_date_passed": True,
            "storage_range_exceeded": False,
            "days_until_expiration": 1,
        },
    }

    result = rank_recall_checked_recipes(
        recipes,
        pantry,
        {},
        acknowledge_incomplete=True,
        item_recall_results=recall_results,
        item_priority_results=priority_results
    )

    assert len(result) == 1
    assert result[0]["score"] == 100.0
    assert result[0]["available_count"] == 1
    assert result[0]["missing_count"] == 0

def test_recipe_ranking_missing_storage_evaluations():
    pantry = [
        {"id": 1, "name": "rice"},
    ]

    recipes = [
        {
            "name": "Rice Bowl",
            "ingredients": ["rice"],
        },
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    result = rank_recall_checked_recipes(
        recipes,
        pantry,
        {},
        acknowledge_incomplete=True,
        item_recall_results=recall_results,
        item_priority_results={}
    )

    assert result == []

def test_expiration_score_does_not_double_count_ingredients():
    pantry = [
        {"name": "spinach", "days_until_expiration": 1},
    ]

    recipe = {
        "ingredients": ["spinach", "spinach"],
    }

    assert calculate_recipe_expiration_score(recipe, pantry) == 3

def test_expiration_score_does_not_double_count_aliases():
    pantry = [
        {"name": "spinach", "days_until_expiration": 1},
        {"name": "rice", "days_until_expiration": 2},
    ]

    recipe = {
        "ingredients": ["spinach", "baby spinach"],
    }

    recipe_points = calculate_recipe_expiration_score(recipe, pantry)
    total_points = calculate_total_expiration_points(pantry)

    assert recipe_points == 3
    assert total_points == 5
    assert recipe_points <= total_points

def test_expiration_score_preserves_separate_batch_points():
    pantry = [
        {"id": 1, "name": "spinach", "days_until_expiration": 1},
        {"id": 2, "name": "spinach", "days_until_expiration": 2},
    ]

    recipe = {
        "ingredients": ["spinach", "baby spinach"],
    }

    assert calculate_recipe_expiration_score(recipe, pantry) == 5


def test_recipe_ranking_uses_calculated_priority():
    pantry = [
        {"id": 1, "name": "rice", "days_until_expiration": 10},
        {"id": 2, "name": "spinach", "days_until_expiration": 1},
    ]

    recipes = [
        {"name": "Rice Bowl", "ingredients": ["rice"]},
        {"name": "Spinach Salad", "ingredients": ["spinach"]},
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
        2: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
            "days_until_expiration": 1,
        },
        2: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
            "days_until_expiration": 10,
        },
    }

    result = rank_recall_checked_recipes(
        recipes,
        pantry,
        {},
        acknowledge_incomplete=True,
        item_recall_results=recall_results,
        item_priority_results=priority_results
    )

    assert result[0]["name"] == "Rice Bowl"
    assert result[0]["score"] == 100.0
    assert result[1]["score"] == 60.0

def test_recipe_ranking_unknown_priority_does_not_fallback():
    pantry = [
        {"id": 1, "name": "rice", "days_until_expiration": 1},
    ]

    recipes = [
        {"name": "Rice Bowl", "ingredients": ["rice"]},
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
            "days_until_expiration": None,
        },
    }

    result = rank_recall_checked_recipes(
        recipes,
        pantry,
        {},
        acknowledge_incomplete=True,
        item_recall_results=recall_results,
        item_priority_results=priority_results
    )

    assert len(result) == 1
    assert result[0]["score"] == 60.0

def test_recipe_ranking_preserves_original_pantry():
    pantry = [
        {"id": 1, "name": "rice", "days_until_expiration": 10},
    ]

    original_pantry = [item.copy() for item in pantry]

    recipes = [
        {"name": "Rice Bowl", "ingredients": ["rice"]},
    ]

    recall_results = {
        1: {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
            "days_until_expiration": 1,
        },
    }

    result = rank_recall_checked_recipes(
        recipes,
        pantry,
        {},
        acknowledge_incomplete=True,
        item_recall_results=recall_results,
        item_priority_results=priority_results
    )

    assert result[0]["score"] == 100.0
    assert pantry == original_pantry

def test_storage_aware_ranking_requires_batch_recall_results():
    pantry = [
        {"id": 1, "name": "rice"},
    ]

    recipes = [
        {"name": "Rice Bowl", "ingredients": ["rice"]},
    ]

    recall_results = {
        "rice": {"status": "NO_MATCH", "check_status": "INCOMPLETE"},
    }

    priority_results = {
        1: {
            "package_date_passed": False,
            "storage_range_exceeded": False,
            "days_until_expiration": 1,
        },
    }

    result = rank_recall_checked_recipes(
        recipes,
        pantry,
        recall_results,
        acknowledge_incomplete=True,
        item_priority_results=priority_results
    )

    assert result == []

     
def test_common_ingredient_aliases():
    ingredient_pairs = [
        ("carrots", "carrot"),
        ("onion", "onions"),
        ("garlic", "garlic clove"),
        ("garlic", "garlic cloves"),
        ("tomatoes", "tomato"),
        ("bay leaf", "bay leaves"),
        ("asparagus", "asparagus spears"),
    ]

    for pantry_name, recipe_name in ingredient_pairs:
        assert ingredients_match(pantry_name, recipe_name)
        assert ingredients_match(recipe_name, pantry_name)

def test_distinct_ingredients_remain_separate():
    ingredient_pairs = [
        ("tomatoes", "canned tomatoes"),
        ("garlic", "garlic powder"),
        ("onion", "onion powder"),
        ("chicken breast", "chicken broth"),
        ("rice", "quinoa and brown rice mix"),
    ]

    for pantry_name, recipe_name in ingredient_pairs:
        assert not ingredients_match(pantry_name, recipe_name)
        assert not ingredients_match(recipe_name, pantry_name)

def test_recipe_alias_cannot_bypass_recall_exclusion():
    pantry = [
        {"id": 1, "name": "rice"},
        {"id": 2, "name": "asparagus"},
    ]

    recipes = [
        {
            "name": "Rice Bowl",
            "ingredients": ["rice"],
        },
        {
            "name": "Asparagus Rice Bowl",
            "ingredients": ["rice", "asparagus spears"],
        },
    ]

    recall_results = {
        1: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
        2: {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    result = rank_recall_checked_recipes(
        recipes,
        pantry,
        {},
        acknowledge_incomplete=True,
        item_recall_results=recall_results
    )

    assert [recipe["name"] for recipe in result] == [
        "Rice Bowl"
    ]


def test_recipe_metadata_preserved_after_ranking():
    spoonacular_recipe = {
        "id": 12345,
        "title": "Chicken Rice Bowl",
        "image": "https://example.com/chicken-rice.jpg",
        "usedIngredients": [
            {"name": "chicken breast"},
            {"name": "rice"},
        ],
        "missedIngredients": [
            {"name": "garlic"},
        ],
    }

    pantry = [
        {"name": "chicken breast"},
        {"name": "rice"},
    ]

    converted_recipe = convert_spoonacular_recipe(
        spoonacular_recipe
    )

    ranked_recipes = rank_recipes(
        [converted_recipe],
        pantry,
        pantry_weight=0.60,
        expiration_weight=0.40,
    )

    result = ranked_recipes[0]

    assert result["id"] == 12345
    assert result["image"] == spoonacular_recipe["image"]
    assert result["available_count"] == 2
    assert result["missing_count"] == 1
    assert round(result["pantry_coverage"], 2) == 66.67
    assert round(result["score"], 2) == 40.00

def test_fetch_spoonacular_recipe_details():
    recipe_data = {
        "id": 12345,
        "title": "Chicken Rice Bowl",
        "readyInMinutes": 30,
        "servings": 2,
        "extendedIngredients": [
            {"original": "1 cup rice"},
            {"original": "2 chicken breasts"},
        ],
        "analyzedInstructions": [
            {
                "steps": [
                    {
                        "number": 1,
                        "step": "Cook the rice.",
                    },
                    {
                        "number": 2,
                        "step": "Cook the chicken.",
                    },
                ]
            }
        ],
        "sourceUrl": "https://example.com/chicken-rice",
    }

    with patch(
        "modules.recipe_recommender.requests.get"
    ) as mock_get:

        mock_response = mock_get.return_value
        mock_response.json.return_value = recipe_data

        result = fetch_spoonacular_recipe_details(12345)

        assert result == recipe_data

        mock_get.assert_called_once()

        assert mock_get.call_args.args[0] == (
            "https://api.spoonacular.com/recipes/"
            "12345/information"
        )

        assert mock_get.call_args.kwargs["timeout"] == 10

        assert (
            mock_get.call_args.kwargs["params"]["includeNutrition"]
            is False
        )

        mock_response.raise_for_status.assert_called_once()

def test_fetch_spoonacular_recipe_details_invalid_response():
    with patch(
        "modules.recipe_recommender.requests.get"
    ) as mock_get:

        mock_get.return_value.json.return_value = []

        with pytest.raises(
            ValueError,
            match="expected a recipe information dictionary"
        ):
            fetch_spoonacular_recipe_details(12345)

def test_fetch_spoonacular_recipe_details_invalid_id():
    with patch(
        "modules.recipe_recommender.requests.get"
    ) as mock_get:

        with pytest.raises(
            ValueError,
            match="A valid recipe ID is required"
        ):
            fetch_spoonacular_recipe_details(None)

        mock_get.assert_not_called()

def test_convert_spoonacular_recipe_details():
    """Verify detailed ingredients are preserved for eligibility checks."""

    details = {
        "id": 12345,
        "title": "Test Vegetable Rice Bowl",
        "image": "https://example.com/recipe.jpg",
        "extendedIngredients": [
            {"name": "rice", "original": "1 cup rice"},
            {"name": "garlic", "original": "2 cloves garlic"},
            {"name": "spinach", "original": "1 cup spinach"},
        ],
    }

    result = convert_spoonacular_recipe_details(details)

    assert result == {
        "name": "Test Vegetable Rice Bowl",
        "ingredients": ["rice", "garlic", "spinach"],
        "id": 12345,
        "image": "https://example.com/recipe.jpg",
    }


def test_convert_spoonacular_recipe_details_missing_ingredients():
    """Reject recipes without complete ingredient information."""

    details = {
        "id": 12345,
        "title": "Test Rice Bowl",
        "extendedIngredients": [],
    }

    with pytest.raises(ValueError):
        convert_spoonacular_recipe_details(details)


def test_convert_spoonacular_recipe_details_invalid_ingredient():
    """Reject ingredients without a usable name."""

    details = {
        "id": 12345,
        "title": "Test Rice Bowl",
        "extendedIngredients": [
            {"name": "rice"},
            {"name": ""},
        ],
    }

    with pytest.raises(ValueError):
        convert_spoonacular_recipe_details(details)

def test_detailed_recipe_recall_eligibility():
    """Reject detailed recipes containing excluded pantry ingredients."""

    pantry = [
        {"name": "Rice"},
        {"name": "Spinach"},
    ]

    recall_results = {
        "rice": {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
        },
        "spinach": {
            "status": "POSSIBLE_MATCH",
            "check_status": "INCOMPLETE",
        },
    }

    details = {
        "id": 12345,
        "title": "Test Rice Bowl",
        "extendedIngredients": [
            {"name": "rice"},
            {"name": "garlic"},
        ],
    }

    converted_recipe = convert_spoonacular_recipe_details(details)

    eligible_recipes = filter_recipes_by_recall_status(
        [converted_recipe],
        pantry,
        recall_results,
        acknowledge_incomplete=True,
    )

    assert eligible_recipes == [converted_recipe]

    # Simulate an additional ingredient in the detailed response
    details["extendedIngredients"].append(
        {"name": "baby spinach"}
    )

    converted_recipe = convert_spoonacular_recipe_details(details)

    eligible_recipes = filter_recipes_by_recall_status(
        [converted_recipe],
        pantry,
        recall_results,
        acknowledge_incomplete=True,
    )

    assert eligible_recipes == []

