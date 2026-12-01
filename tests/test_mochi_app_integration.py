from pathlib import Path
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch
import pytest

from streamlit.testing.v1 import AppTest

from modules.recall_checker import (
    build_pantry_recall_fingerprint,
)


APP_PATH = (
    Path(__file__).resolve().parent.parent
    / "app"
    / "app.py"
)


def build_test_pantry():
    return [
        {
            "id": 1,
            "name": "Rice",
            "quantity": 1,
            "unit": "bag",
            "storage_location": "PANTRY",
        },
        {
            "id": 2,
            "name": "Spinach",
            "quantity": 2,
            "unit": "bag",
            "storage_location": "REFRIGERATOR",
        },
    ]


def build_test_screening(pantry_items):
    return {
        "screened_at": datetime.now(timezone.utc).isoformat(),
        "pantry_fingerprint": build_pantry_recall_fingerprint(
            pantry_items
        ),
        "status": "INCOMPLETE",
        "item_recall_results": {
            1: {
                "status": "NO_MATCH",
                "check_status": "INCOMPLETE",
                "fda_retrieval_failed": False,
                "usda_retrieval_failed": False,
            },
            2: {
                "status": "POSSIBLE_MATCH",
                "check_status": "INCOMPLETE",
                "fda_retrieval_failed": False,
                "usda_retrieval_failed": False,
            },
        },
    }


def build_mock_supabase_client():
    client = MagicMock()
    client.auth.get_user.return_value.user.id = "test-user"
    return client


def build_mochi_app(client, screening=None):
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=30,
    )

    app.session_state["supabase_client"] = client
    app.session_state["authenticated"] = True
    app.session_state["user_id"] = "test-user"
    app.session_state["main_navigation"] = "🍡 Mochi AI"

    if screening is not None:
        app.session_state["pantry_recall_screening"] = screening

    return app

def test_mochi_requires_recall_screening():
    pantry_items = build_test_pantry()
    client = build_mock_supabase_client()

    with (
        patch(
            "modules.supabase_client.get_supabase_client",
            return_value=client,
        ),
        patch(
            "modules.supabase_pantry.load_user_pantry",
            return_value=pantry_items,
        ),
        patch("modules.ai_assistant.ask_ai") as mock_ai,
    ):
        app = build_mochi_app(client)
        app.run()

        assert not app.exception

        app.button(
            key="mochi_pantry_recommendation"
        ).click().run()

        assert not app.exception

        response = app.session_state["mochi_messages"][-1]

        assert response["role"] == "assistant"
        assert "Food Safety" in response["content"]
        assert "Check Pantry Recalls" in response["content"]

        mock_ai.assert_not_called()

def test_mochi_recommendation_requires_acknowledgment():
    pantry_items = build_test_pantry()
    client = build_mock_supabase_client()
    screening = build_test_screening(pantry_items)

    with (
        patch(
            "modules.supabase_client.get_supabase_client",
            return_value=client,
        ),
        patch(
            "modules.supabase_pantry.load_user_pantry",
            return_value=pantry_items,
        ),
        patch("modules.ai_assistant.ask_ai") as mock_ai,
    ):
        app = build_mochi_app(client, screening)
        app.run()

        assert not app.exception

        app.button(
            key="mochi_pantry_recommendation"
        ).click().run()

        assert not app.exception

        response = app.session_state["mochi_messages"][-1]

        assert "acknowledge" in response["content"]
        assert "Other eligible ingredients" not in response["content"]

        app.checkbox(
            key=f"mochi_ack_{screening['screened_at']}"
        ).check().run()

        assert not app.exception

        app.button(
            key="mochi_pantry_recommendation"
        ).click().run()

        assert not app.exception

        response = app.session_state["mochi_messages"][-1]

        assert "Rice" in response["content"]
        assert "Spinach" not in response["content"]
        assert "Other eligible ingredients" in response["content"]
        assert "coverage is limited" in response["content"]

        mock_ai.assert_not_called()

def test_mochi_typed_recommendation():
    pantry_items = build_test_pantry()
    client = build_mock_supabase_client()
    screening = build_test_screening(pantry_items)

    with (
        patch(
            "modules.supabase_client.get_supabase_client",
            return_value=client,
        ),
        patch(
            "modules.supabase_pantry.load_user_pantry",
            return_value=pantry_items,
        ),
        patch("modules.ai_assistant.ask_ai") as mock_ai,
    ):
        app = build_mochi_app(client, screening)
        app.run()

        assert not app.exception

        app.chat_input(
            key="mochi_shared_chat"
        ).set_value("What can I cook with my pantry?").run()

        assert not app.exception

        response = app.session_state["mochi_messages"][-1]

        assert "acknowledge" in response["content"]

        app.checkbox(
            key=f"mochi_ack_{screening['screened_at']}"
        ).check().run()

        app.chat_input(
            key="mochi_shared_chat"
        ).set_value("What should I use first?").run()

        assert not app.exception

        response = app.session_state["mochi_messages"][-1]

        assert "Rice" in response["content"]
        assert "Spinach" not in response["content"]
        assert "Other eligible ingredients" in response["content"]

        mock_ai.assert_not_called()

def test_mochi_general_conversation_isolates_pantry_history():
    pantry_items = build_test_pantry()
    client = build_mock_supabase_client()
    screening = build_test_screening(pantry_items)

    with (
        patch(
            "modules.supabase_client.get_supabase_client",
            return_value=client,
        ),
        patch(
            "modules.supabase_pantry.load_user_pantry",
            return_value=pantry_items,
        ),
        patch(
            "modules.ai_assistant.ask_ai",
            return_value="A roux combines flour and fat.",
        ) as mock_ai,
    ):
        app = build_mochi_app(client, screening)
        app.run()

        assert not app.exception

        app.chat_input(
            key="mochi_shared_chat"
        ).set_value("What is in my pantry?").run()

        assert not app.exception

        inventory_response = (
            app.session_state["mochi_messages"][-1]["content"]
        )

        assert "Rice" in inventory_response
        assert "Spinach" in inventory_response

        app.checkbox(
            key=f"mochi_ack_{screening['screened_at']}"
        ).check().run()

        app.button(
            key="mochi_pantry_recommendation"
        ).click().run()

        assert not app.exception
        assert app.session_state["mochi_ai_messages"] == []

        mock_ai.assert_not_called()

        app.chat_input(
            key="mochi_shared_chat"
        ).set_value("How do I make a roux?").run()

        assert not app.exception

        mock_ai.assert_called_once()

        submitted_history = (
            mock_ai.call_args.kwargs["conversation_history"]
        )

        assert submitted_history == [
            {
                "role": "user",
                "content": "How do I make a roux?",
            }
        ]

        assert len(
            app.session_state["mochi_ai_messages"]
        ) == 2

        assert (
            app.session_state["mochi_messages"][-1]["content"]
            == "A roux combines flour and fat."
        )

def test_mochi_rejects_screening_after_pantry_change():
    pantry_items = build_test_pantry()
    client = build_mock_supabase_client()
    screening = build_test_screening(pantry_items)

    with (
        patch(
            "modules.supabase_client.get_supabase_client",
            return_value=client,
        ),
        patch(
            "modules.supabase_pantry.load_user_pantry",
            return_value=pantry_items,
        ),
        patch("modules.ai_assistant.ask_ai") as mock_ai,
    ):
        app = build_mochi_app(client, screening)
        app.run()

        assert not app.exception

        app.checkbox(
            key=f"mochi_ack_{screening['screened_at']}"
        ).check().run()

        app.button(
            key="mochi_pantry_recommendation"
        ).click().run()

        assert not app.exception

        assert "Rice" in (
            app.session_state["mochi_messages"][-1]["content"]
        )

        pantry_items.append({
            "id": 3,
            "name": "Apple",
            "quantity": 1,
            "unit": "item",
            "storage_location": "REFRIGERATOR",
        })

        app.button(
            key="mochi_pantry_recommendation"
        ).click().run()

        assert not app.exception

        response = app.session_state["mochi_messages"][-1]

        assert "Food Safety" in response["content"]
        assert "Check Pantry Recalls" in response["content"]
        assert "Other eligible ingredients" not in response["content"]

        mock_ai.assert_not_called()

def test_mochi_handles_pantry_retrieval_failure():
    pantry_items = build_test_pantry()
    client = build_mock_supabase_client()
    screening = build_test_screening(pantry_items)

    with (
        patch(
            "modules.supabase_client.get_supabase_client",
            return_value=client,
        ),
        patch(
            "modules.supabase_pantry.load_user_pantry",
            return_value=pantry_items,
        ) as mock_load_pantry,
        patch("modules.ai_assistant.ask_ai") as mock_ai,
    ):
        app = build_mochi_app(client, screening)
        app.run()

        assert not app.exception

        app.checkbox(
            key=f"mochi_ack_{screening['screened_at']}"
        ).check().run()

        mock_load_pantry.side_effect = RuntimeError(
            "Simulated pantry retrieval failure"
        )

        app.button(
            key="mochi_pantry_recommendation"
        ).click().run()

        assert not app.exception

        response = app.session_state["mochi_messages"][-1]

        assert "couldn't evaluate your pantry" in response["content"]
        assert "Please try again" in response["content"]
        assert "Other eligible ingredients" not in response["content"]

        mock_ai.assert_not_called()

@pytest.mark.parametrize(
    "message, ingredient, quantity, unit",
    [
        ("I bought 3 apples today", "apples", 3, "item"),
        ("I just bought 2 tomatoes", "tomatoes", 2, "item"),
        ("I purchased 1 bag of rice", "rice", 1, "bag"),
        ("Add 3 apples to my pantry", "apples", 3, "item"),
    ],
)
def test_mochi_natural_language_pantry_addition(
    message, ingredient, quantity, unit
):
    pantry_items = build_test_pantry()
    client = build_mock_supabase_client()

    command = {
        "action": "add",
        "ingredient": ingredient,
        "quantity": quantity,
        "unit": unit,
    }

    with (
        patch(
            "modules.supabase_client.get_supabase_client",
            return_value=client,
        ),
        patch(
            "modules.supabase_pantry.load_user_pantry",
            return_value=pantry_items,
        ),
        patch(
            "modules.ai_assistant.interpret_pantry_request",
            return_value=command,
        ) as mock_interpret,
        patch(
            "modules.ai_assistant.ask_ai"
        ) as mock_ai,
        patch(
            "modules.ai_assistant.handle_supabase_pantry_command"
        ) as mock_save,
    ):
        app = build_mochi_app(client)
        app.run()

        assert not app.exception

        app.chat_input(
            key="mochi_shared_chat"
        ).set_value(message).run()

        assert not app.exception

        mock_interpret.assert_called_once_with(message)

        assert (
            app.session_state["mochi_pending_pantry_command"]
            == command
        )

        assert app.button(
            key="mochi_confirm_add"
        ).label == "✅ Confirm Add"

        assert app.button(
            key="mochi_cancel_add"
        ).label == "Cancel"

        mock_ai.assert_not_called()
        mock_save.assert_not_called()