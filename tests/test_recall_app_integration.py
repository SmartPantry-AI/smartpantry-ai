from pathlib import Path
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from modules.recall_checker import normalize_fda_recall
from modules.recall_checker import build_pantry_recall_fingerprint

from streamlit.testing.v1 import AppTest


APP_PATH = (
    Path(__file__).resolve().parent.parent
    / "app"
    / "app.py"
)

def build_test_pantry():
    """Create synthetic pantry records for application testing."""

    return [
        {
            "id": 1,
            "name": "Spinach",
            "quantity": 2,
            "unit": "bag",
            "brand": "Test Produce",
            "upc": "012345678905",
            "lot_code": "TEST-LOT-001",
            "storage_location": "REFRIGERATOR",
            "food_classification": "REGULAR",
            "preparation_state": "WHOLE",
        },
        {
            "id": 2,
            "name": "Rice",
            "quantity": 1,
            "unit": "bag",
            "brand": "Test Grains",
            "upc": None,
            "lot_code": None,
            "storage_location": "PANTRY",
            "food_classification": "REGULAR",
        },
    ]

def build_mock_supabase_client():
    """Simulate an authenticated Supabase client."""

    client = MagicMock()

    client.auth.get_user.return_value.user.id = "test-user"

    return client

def build_test_fda_recall():
    """Create a synthetic FDA recall using actual normalization."""

    record = {
        "recall_number": "TEST-RECALL-001",
        "product_description": "Test Produce Spinach",
        "code_info": (
            "UPC: 012345678905, "
            "Lot Code: TEST-LOT-001"
        ),
        "more_code_info": "",
        "status": "Ongoing",
        "recalling_firm": "Test Produce",
    }

    return normalize_fda_recall(record)

def build_mock_fda_retrieval():
    """Simulate a successful screening followed by a retrieval failure."""

    spinach_searches = 0

    def retrieve(search_term, limit=None):
        nonlocal spinach_searches

        if search_term.strip().lower() == "spinach":
            spinach_searches += 1

            if spinach_searches == 1:
                return {
                    "records": [build_test_fda_recall()],
                    "error": None,
                    "status": "INCOMPLETE",
                }

            return {
                "records": [],
                "error": "Simulated FDA retrieval failure.",
                "status": "INCOMPLETE",
            }

        return {
            "records": [],
            "error": None,
            "status": "INCOMPLETE",
        }

    return retrieve

def test_mocked_food_safety_page():
    """Verify Food Safety loads with mocked authentication."""

    pantry_items = build_test_pantry()
    client = build_mock_supabase_client()

    with patch(
        "modules.supabase_client.get_supabase_client",
        return_value=client,
    ), patch(
        "modules.supabase_pantry.load_user_pantry",
        return_value=pantry_items,
    ) as mock_load_pantry:

        app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=30,
        )

        app.session_state["supabase_client"] = client
        app.session_state["authenticated"] = True
        app.session_state["user_id"] = "test-user"
        app.session_state["main_navigation"] = "🧊 Food Safety"

        app.run()

        assert not app.exception

        assert any(
            header.value == "🧊 Food Safety"
            for header in app.header
        )

        mock_load_pantry.assert_called()

def test_recall_concern_survives_retrieval_failure():
    """Verify previous recall concerns survive failed retrieval."""

    pantry_items = build_test_pantry()
    client = build_mock_supabase_client()

    with patch(
        "modules.supabase_client.get_supabase_client",
        return_value=client,
    ), patch(
        "modules.supabase_pantry.load_user_pantry",
        return_value=pantry_items,
    ), patch(
        "modules.recall_checker.get_usda_recalls",
        return_value={
            "records": [],
            "error": None,
            "status": "INCOMPLETE",
        },
    ), patch(
        "modules.recall_checker.get_fda_recalls",
        side_effect=build_mock_fda_retrieval(),
    
    ) as mock_fda, patch(
        "modules.recipe_recommender.fetch_spoonacular_recipes",
        return_value=[
            {
                "title": "Test Rice Bowl",
                "usedIngredients": [
                    {"name": "rice"},
                ],
                "missedIngredients": [],
            },
            {
                "title": "Test Spinach Rice Bowl",
                "usedIngredients": [
                    {"name": "rice"},
                ],
                "missedIngredients": [
                    {"name": "spinach"},
                ],
            },
        ],
    ) as mock_recipes:

        app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=30,
        )

        app.session_state["supabase_client"] = client
        app.session_state["authenticated"] = True
        app.session_state["user_id"] = "test-user"
        app.session_state["main_navigation"] = "🧊 Food Safety"

        app.run()

        assert not app.exception

        # First screening
        app.button(key="check_pantry_recalls").click().run()

        assert not app.exception

        first_screening = app.session_state[
            "pantry_recall_screening"
        ]

        assert first_screening["item_recall_results"][1][
            "status"
        ] == "POSSIBLE_MATCH"

        assert first_screening["item_recall_results"][2][
            "status"
        ] == "NO_MATCH"

        assert len(first_screening["fda_matches"]) == 1

        # Second screening
        app.button(key="check_pantry_recalls").click().run()

        assert not app.exception

        second_screening = app.session_state[
            "pantry_recall_screening"
        ]

        spinach_result = second_screening[
            "item_recall_results"
        ][1]

        assert spinach_result["status"] == "POSSIBLE_MATCH"
        assert spinach_result["fda_retrieval_failed"] is True
        assert spinach_result["previous_concern_retained"] is True

        assert second_screening["item_recall_results"][2][
            "status"
        ] == "NO_MATCH"

        assert len(second_screening["fda_matches"]) == 0
        assert len(second_screening["retained_recall_matches"]) == 1

        assert mock_fda.call_count == 4

        # Verify historical recall notice visibility
        assert any(
            expander.label == "Review previous potential matches"
            for expander in app.expander
        )

        assert any(
            "TEST-RECALL-001" in str(element.value)
            for element in app.markdown
        )

        assert any(
            "Previously retrieved on:" in caption.value
            for caption in app.caption
        )

        retained_match = second_screening[
            "retained_recall_matches"
        ][0]

        assert retained_match["item_id"] == 1
        assert retained_match["source"] == "FDA"

        assert (
            retained_match["detected_at"]
            == first_screening["screened_at"]
        )

        # Navigate to Recipes without repeating screening
        app.radio(key="main_navigation").set_value(
            "🍳 Recipes"
        ).run()

        assert not app.exception

        recipe_button = next(
            button
            for button in app.button
            if button.label == "🍽️ Find Recipes"
        )

        assert recipe_button.disabled is True

        # Acknowledge incomplete recall coverage
        acknowledgment_key = (
            f"recipe_ack_{second_screening['screened_at']}"
        )

        app.checkbox(
            key=acknowledgment_key
        ).check().run()

        assert not app.exception

        recipe_button = next(
            button
            for button in app.button
            if button.label == "🍽️ Find Recipes"
        )

        assert recipe_button.disabled is False

        # Verify excluded pantry item presentation
        displayed_captions = "\n".join(
            str(caption.value)
            for caption in app.caption
        )

        assert (
            "A potential recall concern from a previous "
            "screening still requires verification."
            in displayed_captions
        )

        assert "Quantity: 2 bag" in displayed_captions
        assert "Stored in: Refrigerator" in displayed_captions
        assert "Brand: Test Produce" in displayed_captions
        assert "UPC: 012345678905" in displayed_captions
        assert "Lot code: TEST-LOT-001" in displayed_captions

        assert not any(
            "Batch ID:" in str(element.value)
            for element in app.markdown
        )

        # Navigation must not trigger additional FDA retrieval
        assert mock_fda.call_count == 4

        # Request recipes using eligible ingredients
        recipe_button.click().run()

        assert not app.exception

        mock_recipes.assert_called_once()

        submitted_ingredients = mock_recipes.call_args.args[0]

        assert {
            name.strip().lower()
            for name in submitted_ingredients
        } == {"rice"}

        # Verify returned recipe filtering
        displayed_markdown = "\n".join(
            str(element.value)
            for element in [
                *app.markdown,
                *app.subheader,
            ]
        )

        assert "Test Rice Bowl" in displayed_markdown
        assert "Test Spinach Rice Bowl" not in displayed_markdown

        # Verify recipe results persist across ordinary reruns
        app.run()

        assert not app.exception

        displayed_markdown = "\n".join(
            str(element.value)
            for element in [
                *app.markdown,
                *app.subheader,
            ]
        )

        assert "Test Rice Bowl" in displayed_markdown
        assert "Test Spinach Rice Bowl" not in displayed_markdown

        # Rerunning must not trigger additional API requests
        mock_recipes.assert_called_once()
        assert mock_fda.call_count == 4

        # Verify recipe candidates remain in session state
        assert len(
            app.session_state["recipe_search_candidates"]
        ) == 2

        # Withdraw acknowledgment of incomplete recall coverage
        app.checkbox(
            key=acknowledgment_key
        ).uncheck().run()

        assert not app.exception

        # Verify previously displayed recommendations are hidden
        assert not any(
            element.value == "Test Rice Bowl"
            for element in app.subheader
        )

        # Verify cached recipe results are invalidated
        assert "recipe_search_candidates" not in app.session_state
        assert "recipe_search_context" not in app.session_state

        recipe_button = next(
            button
            for button in app.button
            if button.label == "🍽️ Find Recipes"
        )

        assert recipe_button.disabled is True

        # Verify acknowledgment alone does not restore old results
        app.checkbox(
            key=acknowledgment_key
        ).check().run()

        assert not app.exception

        assert "recipe_search_candidates" not in app.session_state

        assert not any(
            element.value == "Test Rice Bowl"
            for element in app.subheader
        )

        mock_recipes.assert_called_once()
        assert mock_fda.call_count == 4

        # Return to Food Safety without repeating screening
        app.radio(key="main_navigation").set_value(
            "🧊 Food Safety"
        ).run()

        assert not app.exception

        restored_screening = app.session_state[
            "pantry_recall_screening"
        ]

        assert (
            restored_screening["screened_at"]
            == second_screening["screened_at"]
        )

        assert restored_screening["item_recall_results"][1][
            "status"
        ] == "POSSIBLE_MATCH"

        assert len(
            restored_screening["retained_recall_matches"]
        ) == 1

        assert any(
            expander.label == "Review previous potential matches"
            for expander in app.expander
        )

        assert any(
            "TEST-RECALL-001" in str(element.value)
            for element in app.markdown
        )

        assert mock_fda.call_count == 4
        mock_recipes.assert_called_once()


def build_exclusion_test_pantry():
    """Create pantry batches with different exclusion conditions."""

    return [
        *build_test_pantry(),
        {
            "id": 3,
            "name": "Spinach",
            "quantity": 1,
            "unit": "bag",
            "storage_location": "REFRIGERATOR",
        },
        {
            "id": 4,
            "name": "Carrots",
            "quantity": 2,
            "unit": "item",
            "storage_location": "REFRIGERATOR",
            "expiration_date": "2020-01-01",
        },
        {
            "id": 5,
            "name": "Cooked meat or poultry",
            "quantity": 1,
            "unit": "container",
            "storage_location": "REFRIGERATOR",
            "food_classification": "COOKED",
            "preparation_state": "COOKED",
            "prepared_date": "2020-01-01",
        },
        {
            "id": 6,
            "name": "Tomato",
            "quantity": 1,
            "unit": "item",
            "storage_location": "REFRIGERATOR",
        },
    ]

def build_exclusion_test_screening(pantry_items):
    """Create controlled recall results for exclusion presentation."""

    item_recall_results = {
        item["id"]: {
            "status": "NO_MATCH",
            "check_status": "INCOMPLETE",
            "fda_retrieval_failed": False,
            "usda_retrieval_failed": False,
        }
        for item in pantry_items
    }

    item_recall_results[1]["status"] = "POSSIBLE_MATCH"

    item_recall_results[6]["fda_retrieval_failed"] = True
    item_recall_results[6]["usda_retrieval_failed"] = True

    return {
        "screened_at": datetime.now(timezone.utc).isoformat(),
        "pantry_fingerprint": build_pantry_recall_fingerprint(
            pantry_items
        ),
        "item_recall_results": item_recall_results,
        "status": "INCOMPLETE",
    }

def test_recipe_exclusion_explanations():
    """Verify specific explanations for excluded pantry batches."""

    pantry_items = build_exclusion_test_pantry()
    screening = build_exclusion_test_screening(pantry_items)
    client = build_mock_supabase_client()

    with patch(
        "modules.supabase_client.get_supabase_client",
        return_value=client,
    ), patch(
        "modules.supabase_pantry.load_user_pantry",
        return_value=pantry_items,
    ):

        app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=30,
        )

        app.session_state["supabase_client"] = client
        app.session_state["authenticated"] = True
        app.session_state["user_id"] = "test-user"
        app.session_state["main_navigation"] = "🍳 Recipes"

        app.session_state["pantry_recall_screening"] = screening

        app.run()

        assert not app.exception

        displayed_captions = "\n".join(
            str(caption.value)
            for caption in app.caption
        )

        assert (
            "A potential recall match requires "
            "verification against your product details."
            in displayed_captions
        )

        assert (
            "Additional product identification details "
            "may help distinguish this item from another "
            "excluded batch of the same ingredient."
            in displayed_captions
        )

        assert "Package date has passed." in displayed_captions

        assert (
            "Supported storage range exceeded."
            in displayed_captions
        )

        assert (
            "Recall information could not be retrieved "
            "from either source. Please repeat screening."
            in displayed_captions
        )

def test_recipe_use_soon_highlighting():
    """Verify use-soon highlighting respects dates and recall eligibility."""

    pantry_items = build_test_pantry()

    for item_id, name in [
        (3, "Carrots"),
        (4, "Onion"),
        (5, "Garlic"),
        (6, "Tomatoes"),
    ]:
        pantry_items.append({
            "id": item_id,
            "name": name,
            "quantity": 1,
            "unit": "item",
            "storage_location": "PANTRY",
            "food_classification": "REGULAR",
            "preparation_state": "WHOLE",
        })

    priority_days = {
        1: 1,
        2: 0,
        3: 1,
        4: 3,
        5: 4,
        6: None,
    }

    def mock_priority(item, *, as_of):
        days = priority_days[item["id"]]

        return {
            "priority_date": None,
            "priority_source": (
                "Package date" if days is not None else None
            ),
            "days_until_expiration": days,
            "package_date_passed": False,
            "storage_range_exceeded": False,
            "foodkeeper_result": {},
            "leftovers_result": {},
        }

    client = build_mock_supabase_client()

    with patch(
        "modules.supabase_client.get_supabase_client",
        return_value=client,
    ), patch(
        "modules.supabase_pantry.load_user_pantry",
        return_value=pantry_items,
    ), patch(
        "modules.recall_checker.get_usda_recalls",
        return_value={
            "records": [],
            "error": None,
            "status": "INCOMPLETE",
        },
    ), patch(
        "modules.recall_checker.get_fda_recalls",
        side_effect=build_mock_fda_retrieval(),
    ), patch(
        "modules.recipe_recommender.evaluate_recipe_priority",
        side_effect=mock_priority,
    ), patch(
        "modules.recipe_recommender.fetch_spoonacular_recipes",
        return_value=[
            {
                "title": "Test Vegetable Rice Bowl",
                "usedIngredients": [
                    {"name": "rice"},
                    {"name": "carrots"},
                    {"name": "onion"},
                    {"name": "garlic"},
                    {"name": "tomatoes"},
                ],
                "missedIngredients": [],
            }
        ],
    ) as mock_recipes:

        app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=30,
        )

        app.session_state["supabase_client"] = client
        app.session_state["authenticated"] = True
        app.session_state["user_id"] = "test-user"
        app.session_state["main_navigation"] = "🧊 Food Safety"

        app.run()

        assert not app.exception

        app.button(
            key="check_pantry_recalls"
        ).click().run()

        assert not app.exception

        screening = app.session_state[
            "pantry_recall_screening"
        ]

        assert screening["item_recall_results"][1][
            "status"
        ] == "POSSIBLE_MATCH"

        app.radio(
            key="main_navigation"
        ).set_value("🍳 Recipes").run()

        assert not app.exception

        acknowledgment_key = (
            f"recipe_ack_{screening['screened_at']}"
        )

        app.checkbox(
            key=acknowledgment_key
        ).check().run()

        assert not app.exception

        recipe_button = next(
            button
            for button in app.button
            if button.label == "🍽️ Find Recipes"
        )

        assert not recipe_button.disabled

        recipe_button.click().run()

        assert not app.exception

        mock_recipes.assert_called_once()

        submitted_ingredients = {
            name.strip().lower()
            for name in mock_recipes.call_args.args[0]
        }

        assert "spinach" not in submitted_ingredients

        use_soon_captions = [
            str(caption.value)
            for caption in app.caption
            if str(caption.value).startswith("⏳ ")
        ]

        assert use_soon_captions == [
            "⏳ Rice · Today · Package date",
            "⏳ Carrots · Tomorrow · Package date",
            "⏳ Onion · In 3 days · Package date",
        ]


def test_recipe_cache_invalidation():
    """Verify pantry changes and new screening invalidate recipes."""

    pantry_items = build_exclusion_test_pantry()
    screening = build_exclusion_test_screening(pantry_items)
    client = build_mock_supabase_client()

    with patch(
        "modules.supabase_client.get_supabase_client",
        return_value=client,
    ), patch(
        "modules.supabase_pantry.load_user_pantry",
        return_value=pantry_items,
    ) as mock_load_pantry, patch(
        "modules.recipe_recommender.fetch_spoonacular_recipes",
        return_value=[
            {
                "id": 12345,
                "title": "Test Rice Bowl",
                "usedIngredients": [
                    {"name": "rice"},
                ],
                "missedIngredients": [],
            }
        ],
    ) as mock_recipes, patch(
        "modules.recipe_recommender.fetch_spoonacular_recipe_details",
        return_value={
            "id": 12345,
            "title": "Test Rice Bowl",
            "readyInMinutes": 25,
            "servings": 2,
            "extendedIngredients": [
                {
                    "name": "rice",
                    "original": "1 cup rice",
                }
            ],
            "analyzedInstructions": [],
        },
    ) as mock_details:

        app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=30,
        )

        app.session_state["supabase_client"] = client
        app.session_state["authenticated"] = True
        app.session_state["user_id"] = "test-user"
        app.session_state["main_navigation"] = "🍳 Recipes"
        app.session_state["pantry_recall_screening"] = screening

        app.run()

        assert not app.exception

        acknowledgment_key = (
            f"recipe_ack_{screening['screened_at']}"
        )

        app.checkbox(
            key=acknowledgment_key
        ).check().run()

        recipe_button = next(
            button
            for button in app.button
            if button.label == "🍽️ Find Recipes"
        )

        recipe_button.click().run()

        assert not app.exception
        mock_recipes.assert_called_once()

        assert "recipe_search_candidates" in app.session_state

        assert any(
            element.value == "Test Rice Bowl"
            for element in app.subheader
        )

        # Recipe details must not be retrieved automatically
        mock_details.assert_not_called()

        app.button(
            key="view_recipe_1_12345"
        ).click().run()

        assert not app.exception

        mock_details.assert_called_once_with(12345)

        assert 12345 in app.session_state["recipe_details_cache"]

        assert any(
            element.label == "📖 Recipe Details"
            for element in app.expander
        )

        assert any(
            "1 cup rice" in str(element.value)
            for element in [*app.markdown, *app.text]
        )

        assert any(
            "25 minutes" in str(element.value)
            for element in app.markdown
        )

        assert any(
            "**🍽️ Servings:** 2" in str(element.value)
            for element in app.markdown
        )

        assert any(
            "Step-by-step instructions are unavailable."
            in str(element.value)
            for element in app.caption
        )

        # Verify cached details persist across reruns
        app.run()

        assert not app.exception

        mock_details.assert_called_once_with(12345)
        mock_recipes.assert_called_once()

        assert any(
            element.label == "📖 Recipe Details"
            for element in app.expander
        )

        assert any(
            "1 cup rice" in str(element.value)
            for element in [*app.markdown, *app.text]
        )

        assert any(
            "25 minutes" in str(element.value)
            for element in app.markdown
        )

        assert any(
            "**🍽️ Servings:** 2" in str(element.value)
            for element in app.markdown
        )

        assert any(
            "Step-by-step instructions are unavailable."
            in str(element.value)
            for element in app.caption
        )

        # Repeated clicks must reuse cached recipe details
        app.button(
            key="view_recipe_1_12345"
        ).click().run()

        assert not app.exception

        mock_details.assert_called_once_with(12345)
        mock_recipes.assert_called_once()

        # Simulate a detailed recipe containing an excluded ingredient
        app.session_state["recipe_details_cache"][12345] = {
            "id": 12345,
            "title": "Test Rice Bowl",
            "extendedIngredients": [
                {"name": "rice", "original": "1 cup rice"},
                {"name": "baby spinach", "original": "1 cup baby spinach"},
            ],
        }

        app.run()

        assert not app.exception

        # Verify the detailed recipe is rejected
        assert any(
            "The full ingredient list does not meet "
            "current pantry eligibility requirements."
            in element.value
            for element in app.warning
        )

        assert not any(
            element.value
            == "Detailed ingredient eligibility check passed."
            for element in app.success
        )

        mock_details.assert_called_once_with(12345)
        mock_recipes.assert_called_once()

        # Simulate a pantry modification
        updated_pantry = [
            dict(item) for item in pantry_items
        ]

        updated_pantry[1]["quantity"] = 3

        mock_load_pantry.return_value = updated_pantry

        app.run()

        assert not app.exception

        # Verify previous recipe candidates are discarded
        assert "recipe_search_candidates" not in app.session_state
        assert "recipe_search_context" not in app.session_state
        assert "recipe_details_cache" not in app.session_state
        mock_details.assert_called_once_with(12345)

        # Verify previous recommendations are hidden
        assert not any(
            element.value == "Test Rice Bowl"
            for element in app.subheader
        )

        # Verify no automatic recipe retrieval occurs
        mock_recipes.assert_called_once()

        # Restore the original pantry
        mock_load_pantry.return_value = pantry_items

        app.run()

        assert not app.exception

        app.checkbox(
            key=acknowledgment_key
        ).check().run()

        recipe_button = next(
            button
            for button in app.button
            if button.label == "🍽️ Find Recipes"
        )

        recipe_button.click().run()

        assert not app.exception
        assert mock_recipes.call_count == 2
        assert "recipe_search_candidates" in app.session_state

        # Simulate a new recall screening
        new_screening = build_exclusion_test_screening(
            pantry_items
        )

        assert (
            new_screening["screened_at"]
            != screening["screened_at"]
        )

        app.session_state[
            "pantry_recall_screening"
        ] = new_screening

        app.run()

        assert not app.exception

        # Verify previous recommendations are invalidated
        assert "recipe_search_candidates" not in app.session_state
        assert "recipe_search_context" not in app.session_state

        assert not any(
            element.value == "Test Rice Bowl"
            for element in app.subheader
        )

        # Verify no automatic recipe retrieval
        assert mock_recipes.call_count == 2



