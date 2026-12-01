# SmartPantry AI
# Main Streamlit application

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from modules.pantry_manager import PantryManager

from modules.supabase_client import get_supabase_client
from modules.pantry_grouping import group_pantry_items

from modules.supabase_auth import sign_in_user, sign_out_user

from modules.supabase_pantry import (
    load_user_pantry,
    add_pantry_item,
    delete_user_pantry_item,
    update_pantry_item_quantity,
)

import streamlit as st
import requests

from modules.image_recognition import recognize_food
import tempfile
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from modules.storage_guidance import (
    adapt_pantry_item,
    evaluate_foodkeeper,
    evaluate_leftovers,
    find_osu_rule,
)


from modules.recall_checker import (
    get_fda_recalls,
    get_usda_recalls,
    match_recall_to_product,
    build_pantry_recall_fingerprint,
    is_recall_screening_current,
    preserve_previous_recall_concerns,
    preserve_previous_recall_notices,
    is_recipe_eligible,
)

from modules.recipe_recommender import (
    rank_recall_checked_recipes,
    fetch_spoonacular_recipes,
    convert_spoonacular_recipe,
    rank_recipes,
    ingredients_match,
    build_ingredient_recall_results,
    filter_pantry_by_recall_status,
    canonical_ingredient_name,
    evaluate_recipe_priority,
    filter_pantry_by_recipe_eligibility,
    is_pantry_batch_recipe_eligible,
    fetch_spoonacular_recipe_details,
    convert_spoonacular_recipe_details,
    filter_recipes_by_recall_status,
)

from modules.ai_assistant import (
    ask_ai,
    interpret_pantry_request,
    handle_supabase_pantry_command,
    format_pantry_inventory,
    build_mochi_eligibility_context,
    build_mochi_pantry_recommendation,
    is_mochi_recommendation_request,
)

from modules.barcode_lookup import identify_product

from components.theme import (
    apply_global_theme,
    get_food_icon,
    render_mochi_tip,
)


def render_pantry_item_identity(item, compact=False):
    """Display recognizable identifying details for a pantry batch."""

    st.markdown(f"**{item['name']}**")

    details = []

    if item.get("quantity") is not None and item.get("unit"):
        details.append(
            f"Quantity: {item['quantity']} {item['unit']}"
        )

    storage_labels = {
        "REFRIGERATOR": "Refrigerator",
        "FREEZER": "Freezer",
        "PANTRY": "Pantry / room temperature",
    }

    storage_location = item.get("storage_location")

    details.append(
        "Stored in: "
        + storage_labels.get(
            storage_location,
            storage_location or "Not specified"
        )
    )

    identity_fields = {
        "brand": "Brand",
        "upc": "UPC",
        "lot_code": "Lot code",
        "purchase_date": "Purchased",
        "expiration_date": "Package expiration / use-by",
        "prepared_date": "Prepared",
        "opened_date": "Opened",
        "thawed_date": "Thawed",
    }

    for field, label in identity_fields.items():
        if item.get(field):
            details.append(f"{label}: {item[field]}")

    if not all(
        item.get(field)
        for field in ("brand", "upc", "lot_code")
    ):
        details.append(
            "Product identification details are incomplete."
        )

    if compact:
        st.caption("  \n".join(details))
    else:
        for detail in details:
            st.caption(detail)


def render_pantry_batch(item):
    """Display one pantry record and its storage guidance."""

    st.caption(f"📦 Batch quantity: {item['quantity']} {item['unit']}")

    storage_labels = {
        "REFRIGERATOR": "Refrigerator",
        "FREEZER": "Freezer",
        "PANTRY": "Pantry / room temperature",
    }

    storage_location = item.get("storage_location")

    if storage_location:
        st.caption(
            f"📦 Stored in: {storage_labels.get(storage_location, storage_location)}"
        )
    else:
        st.caption("📦 Stored in: Not specified")


    if item.get("purchase_date"):
        st.caption(f"📅 Purchased: {item['purchase_date']}")

    if item.get("expiration_date"):
        st.caption(f"🏷️ Package expiration / use-by: {item['expiration_date']}")

    classification_labels = {
        "REGULAR": "Regular ingredient",
        "COOKED": "Cooked food / leftovers",
    }

    preparation_labels = {
        "WHOLE": "Whole",
        "CUT": "Cut",
        "RAW": "Raw",
        "COOKED": "Cooked",
    }

    package_labels = {
        "OPENED": "Opened",
        "UNOPENED": "Unopened",
    }

    food_classification = item.get("food_classification")
    preparation_state = item.get("preparation_state")
    package_state = item.get("package_state")

    if food_classification:
        st.caption(
            f"Food classification: "
            f"{classification_labels.get(food_classification, food_classification)}"
        )

    if preparation_state:
        st.caption(
            f"Preparation state: "
            f"{preparation_labels.get(preparation_state, preparation_state)}"
        )

    if package_state:
        st.caption(
            f"Package state: "
            f"{package_labels.get(package_state, package_state)}"
        )

    if item.get("prepared_date"):
        st.caption(f"📅 Prepared: {item['prepared_date']}")

    if item.get("opened_date"):
        st.caption(f"📅 Opened: {item['opened_date']}")

    if item.get("thawed_date"):
        st.caption(f"📅 Thawed: {item['thawed_date']}")

    adapted_item = adapt_pantry_item(item)

    foodkeeper_result = evaluate_foodkeeper(
        adapted_item,
        as_of=date.today(),
    )

    if foodkeeper_result["recommended_use_date"]:
        st.caption(
            f"🌱 FoodKeeper use-soon reminder: "
            f"{foodkeeper_result['recommended_use_date']}"
        )
        st.caption(
            f"Priority: {foodkeeper_result['use_priority']}"
        )

        storage_range = foodkeeper_result.get("storage_range_days")

        if storage_range:
            min_days, max_days = storage_range

            if min_days == max_days:
                st.caption(f"Storage guidance: {min_days} days")
            else:
                st.caption(
                    f"Storage guidance: {min_days}–{max_days} days"
                )

        if foodkeeper_result.get("calculation_basis"):
            st.caption(
                f"Calculation basis: "
                f"{foodkeeper_result['calculation_basis']}"
            )
        
        if foodkeeper_result["reminder_status"] == "PAST_REMINDER":
            st.warning("⚠️ FoodKeeper reminder is overdue.")
        elif foodkeeper_result["reminder_status"] == "TODAY":
            st.info("📅 FoodKeeper reminder is due today.")

        if foodkeeper_result["source"]:
            st.caption(
                f"Source: {foodkeeper_result['source']}"
            )

    leftovers_result = evaluate_leftovers(
        adapted_item,
        as_of=date.today(),
    )

    if leftovers_result["recommended_use_date"]:
        st.caption(
            f"🧊 FoodSafety.gov use-soon reminder: "
            f"{leftovers_result['recommended_use_date']}"
        )
        st.caption(
            f"Priority: {leftovers_result['use_priority']}"
        )
        storage_range = leftovers_result.get("storage_range_days")

        if storage_range:
                min_days, max_days = storage_range

                if min_days == max_days:
                    st.caption(f"Storage guidance: {min_days} days")
                else:
                    st.caption(
                        f"Storage guidance: {min_days}–{max_days} days"
                    )

        if leftovers_result.get("calculation_basis"):
            st.caption(
                f"Calculation basis: "
                f"{leftovers_result['calculation_basis']}"
            )

        if leftovers_result["reminder_status"] == "PAST_REMINDER":
            st.warning("⚠️ FoodSafety.gov reminder is overdue.")
        elif leftovers_result["reminder_status"] == "TODAY":
            st.info("📅 FoodSafety.gov reminder is due today.")

        if leftovers_result["source"]:
            st.caption(
                f"Source: {leftovers_result['source']}"
            )

    if (
        not foodkeeper_result["recommended_use_date"]
        and not leftovers_result["recommended_use_date"]
    ):
        st.caption("Use-soon reminder: Not calculated")
        st.caption("Priority: UNKNOWN")

        if (
            adapted_item.get("food_type", "").strip().casefold()
            == "cooked meat or poultry"
        ):
            guidance_reason = leftovers_result["reason"]
        else:
            guidance_reason = foodkeeper_result["reason"]

        if guidance_reason:
            st.caption(f"Reason: {guidance_reason}")

    st.caption(
        "Use-soon reminders are not food safety determinations. "
        "Follow applicable package instructions and food safety guidance."
    )


    osu_rule = find_osu_rule(item["name"])

    if (
        osu_rule is not None
        and storage_location == osu_rule["storage_location"]
    ):
        st.caption(
            f"🌿 OSU Extension storage guidance: "
            f"{osu_rule['duration_raw']}"
        )
        st.caption(
            f"Recommended temperature: "
            f"{osu_rule['storage_temperature_raw']}"
        )
        st.caption(
            "Approximate storage time for best quality; "
            "not a calculated expiration date."
        )
        st.caption(
            f"Source: {osu_rule['source_url']}"
        )
   

st.set_page_config(
    page_title="SmartPantry AI",
    page_icon="🥗",
    layout="wide"
)

apply_global_theme()

def generate_mochi_pantry_response(
    screening,
    acknowledge_incomplete,
):
    """Generate a recommendation using current pantry records."""

    try:
        pantry_items = load_user_pantry(
            st.session_state.supabase_client
        )

        context = build_mochi_eligibility_context(
            pantry_items,
            screening,
            as_of=date.today(),
            acknowledge_incomplete=acknowledge_incomplete,
        )

        return build_mochi_pantry_recommendation(context)

    except Exception:
        return (
            "I couldn't evaluate your pantry right now. "
            "Please try again."
        )


def render_mochi_chat():
    """Display Mochi's chat interface."""

    if st.session_state.pop("mochi_storage_reset", False):
        for key in (
            "mochi_storage_location",
            "mochi_purchase_date",
            "mochi_expiration_date",
            "mochi_food_classification",
            "mochi_preparation_state",
            "mochi_package_state",
            "mochi_prepared_date",
            "mochi_opened_date",
            "mochi_thawed_date",
        ):
            st.session_state.pop(key, None)

    if "mochi_messages" not in st.session_state:
        st.session_state.mochi_messages = []

    if "mochi_ai_messages" not in st.session_state:
        st.session_state.mochi_ai_messages = []

    if not st.session_state.mochi_messages:
        with st.chat_message(
            "assistant",
            avatar=str(PROJECT_ROOT / "assets" / "mochi_avatar_transparent.png")
        ):
            st.markdown(
                "Hi! I'm Mochi! 🍡💜 Ask me about recipes, "
                "food storage, or anything happening in your kitchen!"
            )

    for message in st.session_state.mochi_messages:
        with st.chat_message(
            message["role"],
            avatar=(
                str(PROJECT_ROOT / "assets" / "mochi_avatar_transparent.png")
                if message["role"] == "assistant"
                else "👤"
            )
        ):
            st.markdown(message["content"])

    pending_command = st.session_state.get("mochi_pending_pantry_command")

    if pending_command:
        st.info(
            f"Pending pantry addition: "
            f"{pending_command['quantity']:g} "
            f"{pending_command['unit']} of "
            f"{pending_command['ingredient']}"
        )

        with st.expander("Optional storage details", expanded=False):
            st.caption(
                "Add storage information for more accurate "
                "use-soon reminders. Leave unknown details blank."
            )

            mochi_storage_location = st.selectbox(
                "Storage location",
                options=["", "REFRIGERATOR", "FREEZER", "PANTRY"],
                format_func=lambda value: {
                    "": "Not specified",
                    "REFRIGERATOR": "Refrigerator",
                    "FREEZER": "Freezer",
                    "PANTRY": "Pantry",
                }[value],
                key="mochi_storage_location",
            )

            mochi_purchase_date = st.date_input(
                "Purchase date (optional)",
                value=None,
                max_value=date.today(),
                format="MM/DD/YYYY",
                key="mochi_purchase_date",
            )

            mochi_expiration_date = st.date_input(
                "Package expiration date (optional)",
                value=None,
                format="MM/DD/YYYY",
                key="mochi_expiration_date",
            )

            mochi_food_classification = st.selectbox(
                "Food classification",
                options=["", "REGULAR", "COOKED"],
                format_func=lambda value: {
                    "": "Not specified",
                    "REGULAR": "Regular ingredient",
                    "COOKED": "Cooked food / leftovers",
                }[value],
                key="mochi_food_classification",
            )

            mochi_preparation_state = st.selectbox(
                "Preparation state",
                options=["", "WHOLE", "CUT", "RAW", "COOKED"],
                format_func=lambda value: {
                    "": "Not specified",
                    "WHOLE": "Whole",
                    "CUT": "Cut",
                    "RAW": "Raw",
                    "COOKED": "Cooked",
                }[value],
                key="mochi_preparation_state",
            )

            mochi_prepared_date = None

            if mochi_food_classification == "COOKED":
                mochi_prepared_date = st.date_input(
                    "Date prepared",
                    value=None,
                    max_value=date.today(),
                    format="MM/DD/YYYY",
                    key="mochi_prepared_date",
                )

            mochi_package_state = st.selectbox(
                "Package state",
                options=["", "UNOPENED", "OPENED"],
                format_func=lambda value: {
                    "": "Not specified / not applicable",
                    "UNOPENED": "Unopened",
                    "OPENED": "Opened",
                }[value],
                key="mochi_package_state",
            )

            mochi_opened_date = None

            if mochi_package_state == "OPENED":
                mochi_opened_date = st.date_input(
                    "Date opened",
                    value=None,
                    max_value=date.today(),
                    format="MM/DD/YYYY",
                    key="mochi_opened_date",
                )

            mochi_thawed_date = st.date_input(
                "Date thawed (optional)",
                value=None,
                max_value=date.today(),
                format="MM/DD/YYYY",
                help="Leave blank if not applicable or unknown.",
                key="mochi_thawed_date",
            )

        confirm_col, cancel_col = st.columns(2)

        with confirm_col:
            if st.button("✅ Confirm Add", key="mochi_confirm_add"):
                try:
                    result = handle_supabase_pantry_command(
                        pending_command,
                        st.session_state.supabase_client,
                        storage_metadata={
                            "storage_location": mochi_storage_location or None,
                            "purchase_date": mochi_purchase_date.isoformat() if mochi_purchase_date else None,
                            "expiration_date": mochi_expiration_date.isoformat() if mochi_expiration_date else None,
                            "food_classification": mochi_food_classification or None,
                            "preparation_state": mochi_preparation_state or None,
                            "package_state": mochi_package_state or None,
                            "prepared_date": mochi_prepared_date.isoformat() if mochi_prepared_date else None,
                            "opened_date": mochi_opened_date.isoformat() if mochi_opened_date else None,
                            "thawed_date": mochi_thawed_date.isoformat() if mochi_thawed_date else None,
                        },
                    )

                    if not result:
                        raise RuntimeError("Pantry addition was not confirmed.")

                    st.session_state.mochi_messages.append({
                        "role": "assistant",
                        "content": (
                            f"Added {pending_command['quantity']:g} "
                            f"{pending_command['unit']} of "
                            f"{pending_command['ingredient']} to your pantry."
                        ),
                    })

                    del st.session_state["mochi_pending_pantry_command"]
                    st.session_state["mochi_storage_reset"] = True
                    st.session_state.pop("pantry_manager", None)
                    st.rerun()

                except ValueError as error:
                    st.warning(str(error))

                except Exception:
                    st.error(
                        "I couldn't save that item. "
                        "Your pantry may not have been updated."
                    )

        with cancel_col:
            if st.button("Cancel", key="mochi_cancel_add"):
                del st.session_state["mochi_pending_pantry_command"]
                st.session_state["mochi_storage_reset"] = True

                st.session_state.mochi_messages.append({
                    "role": "assistant",
                    "content": "Pantry addition canceled.",
                })

                st.rerun()

    screening = st.session_state.get("pantry_recall_screening")

    acknowledge_incomplete = False

    if screening and screening.get("screened_at"):
        acknowledge_incomplete = st.checkbox(
            "I understand that recall screening is limited "
            "to available data.",
            key=f"mochi_ack_{screening['screened_at']}"
        )

    if st.button(
        "🍡 What should I use first?",
        key="mochi_pantry_recommendation"
    ):
        mochi_response = generate_mochi_pantry_response(
            screening,
            acknowledge_incomplete,
        )

        st.session_state.mochi_messages.extend([
            {
                "role": "user",
                "content": "What should I use first?",
            },
            {
                "role": "assistant",
                "content": mochi_response,
            },
        ])

        st.rerun()

    mochi_question = st.chat_input(
        "Ask Mochi anything about your kitchen...",
        key="mochi_shared_chat"
    )

    if mochi_question and mochi_question.strip():
        st.session_state.mochi_messages.append({
            "role": "user",
            "content": mochi_question.strip()
        })

        message_text = mochi_question.strip()

        is_pantry_add_request = (
            message_text.lower().startswith((
                "add ",
                "mochi, add ",
                "mochi add ",
                "please add ",
                "can you add ",
                "could you add ",
                "mochi, can you add ",
                "mochi, could you add ",
                "mochi can you add ",
                "mochi could you add ",
                "i bought ",
                "i just bought ",
                "i purchased ",
                "i just purchased ",
                "mochi, i bought ",
                "mochi i bought ",
                "mochi, i purchased ",
                "mochi i purchased ",
            ))
        )

        if is_pantry_add_request:
            try:
                command = interpret_pantry_request(message_text)
                st.session_state["mochi_pending_pantry_command"] = command
                st.session_state["mochi_storage_reset"] = True

                mochi_response = (
                    f"Would you like me to add "
                    f"{command['quantity']:g} {command['unit']} of "
                    f"{command['ingredient']} to your pantry?"
                )

            except (ValueError, KeyError, TypeError):
                mochi_response = (
                    "I couldn't understand that pantry request. "
                    "Try something like 'Add 2 cups of rice.'"
                )

            st.session_state.mochi_messages.append({
                "role": "assistant",
                "content": mochi_response,
            })
            st.rerun()

        is_pantry_read_request = (
            "what's in my pantry" in message_text.lower()
            or "what is in my pantry" in message_text.lower()
            or "show my pantry" in message_text.lower()
            or "list my pantry" in message_text.lower()
        )

        if is_pantry_read_request:
            try:
                pantry_items = load_user_pantry(
                    st.session_state.supabase_client
                )

                mochi_response = format_pantry_inventory(pantry_items)

            except Exception:
                mochi_response = (
                    "I couldn't retrieve your pantry right now. "
                    "Please try again."
                )

            st.session_state.mochi_messages.append({
                "role": "assistant",
                "content": mochi_response,
            })
            st.rerun()

        if is_mochi_recommendation_request(message_text):
            mochi_response = generate_mochi_pantry_response(
                screening,
                acknowledge_incomplete,
            )

            st.session_state.mochi_messages.append({
                "role": "assistant",
                "content": mochi_response,
            })

            st.rerun()

        ai_history = st.session_state.mochi_ai_messages + [
            {
                "role": "user",
                "content": message_text,
            }
        ]

        with st.spinner("Mochi is thinking..."):
            mochi_response = ask_ai(
                message_text,
                conversation_history=ai_history,
            )

        if mochi_response == "Sorry, Mochi is temporarily unavailable.":
            st.error(mochi_response)
        else:
            assistant_message = {
                "role": "assistant",
                "content": mochi_response,
            }

            st.session_state.mochi_ai_messages = (
                ai_history + [assistant_message]
            )

            st.session_state.mochi_messages.append(
                assistant_message
            )

        st.rerun()

if "supabase_client" not in st.session_state:
    st.session_state.supabase_client = get_supabase_client()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if st.session_state.authenticated:
    try:
        user_response = st.session_state.supabase_client.auth.get_user()

        if (
            user_response.user is None
            or user_response.user.id != st.session_state.get("user_id")
        ):
            st.session_state.clear()
            st.rerun()

    except Exception:
        st.session_state.clear()
        st.rerun()


if not st. session_state.authenticated:
    st.subheader("🔐 Sign in to SmartPantry")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        login_button = st.form_submit_button("Sign In")

    if login_button:
        if not email.strip() or not password:
            st.error("Please enter your email and password.")
        else:
            try:
                response = sign_in_user(
                    st.session_state.supabase_client,
                    email.strip(),
                    password,
                )

                if response.user is None or response.session is None:
                    st.error("Unable to sign in.")
                else:
                    st.session_state.authenticated = True
                    st.session_state.user_id = response.user.id
                    st.rerun()
                    

            except Exception:
                st.error("Unable to sign in. Please check your crednetials.")

    st.stop()

if st.sidebar.button("🚪 Sign Out"):
    try:
        sign_out_user(st.session_state.supabase_client)
    finally:
        st.session_state.clear()
        st.rerun()    


with st.sidebar:
    st.title("🥗 SmartPantry")
    st.caption("Your intelligent kitchen companion")

    st.divider()

    selected_page = st.radio(
        "Navigation",
        [
           "🏠 Home",
            "🥕 My Pantry",
            "📷 Scan Food",
            "🧊 Food Safety",
            "🍳 Recipes",
            "🍡 Mochi AI"  
        ],
        label_visibility="collapsed",
        key="main_navigation"
    )

st.title("🥗 SmartPantry AI")
st.write("Your intelligent kitchen assistant.")



if "pantry_manager" not in st.session_state:
    st.session_state.pantry_manager = PantryManager()

    saved_items = load_user_pantry(
        st.session_state.supabase_client
    )

    for item in saved_items:
        st.session_state.pantry_manager.add_item(
            item["name"],
            item["quantity"],
            item["unit"]
        )

if selected_page == "🏠 Home":
    st.header("🏠 Your Kitchen Dashboard")
    st.caption("Your kitchen, organized. Here's what's happening in your pantry today. 🌿")

    home_main, home_mochi = st.columns(
        [2.3, 1],
        gap="large"
    )


    with home_mochi:
        st.subheader("🍡 Chat with Mochi")
        st.caption("Your AI kitchen companion")
    
        with st.container(height=650, border=True):
            render_mochi_chat()

    with home_main:
        pantry_items = st.session_state.pantry_manager.get_items()


        with st.container(border=True):
            welcome_text, welcome_art = st.columns(
                [1.7, 1.3],
                gap="medium",
                vertical_alignment="center"
            )

            with welcome_text:
                st.subheader("Welcome to your kitchen! 💜")
                st.write(
                    "Know what you have, discover what to cook, "
                    "and make the most of your food."
                )
                st.caption(
                    "Smarter choices. Less waste. More possibilities."
                )

            with welcome_art:
                st.image(
                    PROJECT_ROOT / "assets" / "mochi_avatar_transparent.png",
                    width=220
                )

        unique_foods = len({
            item["name"].strip().lower()
            for item in pantry_items
        })

        items_column, quantity_column = st.columns(2, gap="large")

        with items_column:
            with st.container(border=True, key="dashboard_entries"):
                st.metric("🥕 Pantry Entries", len(pantry_items))
                st.caption("Inventory entries grouped by food and unit")

        with quantity_column:
            with st.container(border=True, key="dashboard_foods"):
                st.metric("🌿 Unique Foods", unique_foods)
                st.caption("Different foods in your pantry")

        st.divider()
        st.subheader("⚡ Quick Actions")

        home_action, pantry_action, scan_action = st.columns(
            3, gap="medium"
        )

        safety_action, recipes_action, mochi_action = st.columns(
            3, gap="medium"
        )

        with home_action:
            st.button(
                "🏠 Home",
                use_container_width=True,
                disabled=True,
                key="home_current_page"
            )

        with pantry_action:
            st.button(
                "🥕 My Pantry",
                use_container_width=True,
                type="primary",
                key="quick_pantry",
                on_click=lambda: st.session_state.update(
                    main_navigation="🥕 My Pantry"
                )
            )

        with scan_action:
            st.button(
                "📷 Scan Food",
                use_container_width=True,
                type="primary",
                key="quick_scan",
                on_click=lambda: st.session_state.update(
                    main_navigation="📷 Scan Food"
                )
            )

        with safety_action:
            st.button(
                "🧊 Food Safety",
                use_container_width=True,
                type="primary",
                key="quick_safety",
                on_click=lambda: st.session_state.update(
                    main_navigation="🧊 Food Safety"
                )
            )

        with recipes_action:
            st.button(
                "🍳 Recipes",
                use_container_width=True,
                type="primary",
                key="quick_recipes",
                on_click=lambda: st.session_state.update(
                    main_navigation="🍳 Recipes"
                )
            )

        with mochi_action:
            st.button(
                "🍡 Mochi AI",
                use_container_width=True,
                type="primary",
                key="quick_mochi",
                on_click=lambda: st.session_state.update(
                    main_navigation="🍡 Mochi AI"
                )
            )

        
        st.divider()
        st.subheader("🥕 Your Pantry at a Glance")

        if pantry_items:
            st.caption(
                f"Showing {min(len(pantry_items), 5)} of {len(pantry_items)} pantry entries"
            )

        if pantry_items:
            for index, item in enumerate(pantry_items[:5]):
                food_icon = get_food_icon(item["name"])

                with st.container(
                    border=True,
                    key=f"pantry_preview_{index % 4}_{index}"
                ):
                    food_column, amount_column = st.columns(
                        [2, 1],
                        vertical_alignment="center"
                    )

                    with food_column:
                        st.markdown(
                            f"{food_icon} **{item['name'].title()}**"
                        )

                    with amount_column:
                        quantity = item["quantity"]
                        unit = item["unit"]

                        if unit == "item" and quantity != 1:
                            unit = "items"

                        st.markdown(
                            f"**{quantity:g} {unit}**"
                        )
        else:
            st.info("Your pantry is empty. Add your first ingredient!")

        st.button(
            "View Full Pantry →",
            use_container_width=True,
            on_click=lambda: st.session_state.update(
                main_navigation="🥕 My Pantry"
            )
        )

        

if selected_page == "🥕 My Pantry":
    st.header("🥕 My Pantry")
    st.caption("Keep track of your ingredients and manage your kitchen inventory.")
    st.divider()

    st.subheader("📦 Current Inventory")

    st.caption(
        "ℹ️ Storage guidance and use-soon reminders are informational "
        "estimates, not guarantees of food safety. Follow package "
        "instructions and official food-safety recommendations. "
        "When in doubt, throw it out."
    )

    inventory_items = load_user_pantry(
        st.session_state.supabase_client
    )

    grouped_inventory = group_pantry_items(inventory_items)

    if inventory_items:
        st.caption(
            f"You have {len(inventory_items)} pantry "
            f"{'entry' if len(inventory_items) == 1 else 'entries'}."
        )

        inventory_columns = st.columns(3, gap="medium")

        for card_index, (ingredient_name, batches) in enumerate(
            grouped_inventory.items()
        ):
            with inventory_columns[card_index % 3].container(
                border=True,
                key=f"pantry_card_{card_index % 4}_{card_index}"
            ):
                food_icon = get_food_icon(batches[0]["name"])
                st.subheader(f"{food_icon} {batches[0]['name'].title()}")

                if len(batches) == 1:
                    quantity = batches[0]["quantity"]
                    unit = batches[0]["unit"]

                    if unit == "item" and quantity != 1:
                        unit = "items"

                    st.markdown(f"**{quantity} {unit}**")

                if len(batches) > 1:
                    units = {item["unit"] for item in batches}

                    if len(units) == 1:
                        total_quantity = sum(item["quantity"] for item in batches)
                        unit = batches[0]["unit"]

                        display_unit = unit

                        if unit == "item" and total_quantity != 1:
                            display_unit = "items"

                        st.caption(f"Total quantity: {total_quantity} {display_unit}")

                    else:
                        st.caption(f"{len(batches)} batches with different units")

                storage_labels = {
                    "REFRIGERATOR": "🧊 Refrigerator",
                    "FREEZER": "❄️ Freezer",
                    "PANTRY": "🫙 Pantry / room temperature",
                }

                locations = {
                    storage_labels.get(
                        item.get("storage_location"),
                        "📦 Not specified"
                    )
                    for item in batches
                }

                st.caption(" · ".join(sorted(locations)))

                reminder_days = []

                for item in batches:
                    adapted_item = adapt_pantry_item(item)

                    for result in (
                        evaluate_foodkeeper(adapted_item, as_of=date.today()),
                        evaluate_leftovers(adapted_item, as_of=date.today()),
                    ):
                        days = result.get("days_remaining")

                        if days is not None:
                            reminder_days.append(days)

                if reminder_days:
                    nearest_reminder = min(reminder_days)

                    if nearest_reminder < 0:
                        st.warning("Storage reminder overdue")
                    elif nearest_reminder == 0:
                        st.info("🌱 Use-soon reminder: Today")
                    elif nearest_reminder <= 3:
                        st.info(
                            f"🌱 Use-soon reminder: "
                            f"{nearest_reminder} day(s)"
                        )

                with st.expander(
                    f"View batch details ({len(batches)})",
                    expanded=False
                ):
                    for index, item in enumerate(batches):
                        if index > 0:
                            st.divider()

                        render_pantry_batch(item)

                
    else:
        st.info("Your pantry is empty. Add your first ingredient below!")

    st.divider()

    if st.session_state.pop("reset_manual_entry", False):
        st.session_state["manual_ingredient_name"] = ""
        st.session_state["manual_quantity"] = 1
        st.session_state["manual_unit"] = "item"
        st.session_state["manual_purchase_date"] = None
        st.session_state["manual_expiration_date"] = None
        st.session_state["manual_storage_location"] = ""
        st.session_state["manual_food_classification"] = ""
        st.session_state["manual_preparation_state"] = ""
        st.session_state["manual_package_state"] = ""
        st.session_state["manual_opened_date"] = None
        st.session_state["manual_thawed_date"] = None
        st.session_state["manual_prepared_date"] = None

    if st.session_state.pop("manual_entry_success", False):
        st.success("Ingredient added to your pantry successfully!")


    st.subheader("➕ Add Ingredient")
    st.caption("Add a new ingredient to your kitchen inventory.")

    ingredient_name = st.text_input(
        "Ingredient name",
        key="manual_ingredient_name",
    )

    food_classification = st.selectbox(
        "Food classification",
        options=["", "REGULAR", "COOKED"],
        format_func=lambda value: {
            "": "Select food classification",
            "REGULAR": "Regular ingredient",
            "COOKED": "Cooked food / leftovers",
        }[value],
        key="manual_food_classification",
    )

    preparation_state = st.selectbox(
        "Preparation state",
        options=["", "WHOLE", "CUT", "RAW", "COOKED"],
        format_func=lambda value: {
            "": "Select preparation state",
            "WHOLE": "Whole",
            "CUT": "Cut / sliced",
            "RAW": "Raw",
            "COOKED": "Cooked",
        }[value],
        key="manual_preparation_state",
    )

    prepared_date = None

    if food_classification == "COOKED":
        prepared_date = st.date_input(
            "Date prepared",
            value=None,
            max_value=date.today(),
            format="MM/DD/YYYY",
            key="manual_prepared_date",
        )

    package_state = st.selectbox(
        "Package state",
        options=["", "UNOPENED", "OPENED"],
        format_func=lambda value: {
            "": "Not specified / not applicable",
            "UNOPENED": "Unopened",
            "OPENED": "Opened",
        }[value],
        key="manual_package_state",
    )

    opened_date = None

    if package_state == "OPENED":
        opened_date = st.date_input(
            "Date opened",
            value=None,
            max_value=date.today(),
            format="MM/DD/YYYY",
            key="manual_opened_date",
        )

    thawed_date = st.date_input(
        "Date thawed (if previously frozen)",
        value=None,
        max_value=date.today(),
        format="MM/DD/YYYY",
        key="manual_thawed_date",
        help="Leave blank if not applicable or unknown.",
    )

    quantity_column, unit_column = st.columns(2, gap="large")

    with quantity_column:
        quantity = st.number_input(
            "Quantity",
            min_value=1,
            value=1,
            step=1,
            key="manual_quantity"
        )

    with unit_column:
        unit = st.selectbox(
            "Unit",
            ["item", "bag", "box", "can", "bottle", "lb", "oz", "g", "kg"],
            key="manual_unit",
        )

    st.caption("Optional dates for storage reminders")

    purchase_date = st.date_input(
        "Purchase date",
        value=None,
        format="MM/DD/YYYY",
        key="manual_purchase_date",
    )

    expiration_date = st.date_input(
        "Package expiration / use-by date",
        value=None,
        format="MM/DD/YYYY",
        key="manual_expiration_date",
    )

    storage_location = st.selectbox(
        "Storage location",
        options=["", "REFRIGERATOR", "FREEZER", "PANTRY"],
        format_func=lambda value: {
            "": "Select storage location",
            "REFRIGERATOR": "Refrigerator",
            "FREEZER": "Freezer",
            "PANTRY": "Pantry / room temperature",
        }[value],
        key="manual_storage_location",
    )

    if st.button(
        "➕ Add Ingredient",
        type="primary",
        use_container_width=True
    ):

        if (
            food_classification == "COOKED"
            and preparation_state in ("WHOLE", "CUT", "RAW")
        ):
            st.warning(
                "For cooked food, select Cooked as the preparation "
                "state or leave it unspecified."
            )
            st.stop()

        if (
            food_classification == "REGULAR"
            and preparation_state == "COOKED"
        ):
            st.warning(
                "Please select Cooked food / leftovers "
                "as the food classification."
            )
            st.stop()

        if purchase_date and purchase_date > date.today():
            st.warning("Purchase date cannot be in the future.")
            st.stop()

        if purchase_date and opened_date:
            if opened_date < purchase_date:
                st.warning(
                    "Opening date cannot precede the purchase date."
                )
                st.stop()

        if purchase_date and thawed_date:
            if thawed_date < purchase_date:
                st.warning(
                    "Thawing date cannot precede the purchase date."
                )
                st.stop()

        if ingredient_name.strip():
            try:
                add_pantry_item(
                    st.session_state.supabase_client,
                    ingredient_name.strip(),
                    quantity,
                    unit,
                    purchase_date=purchase_date.isoformat() if purchase_date else None,
                    expiration_date=expiration_date.isoformat() if expiration_date else None,
                    storage_location=storage_location or None,
                    prepared_date=prepared_date.isoformat() if prepared_date else None,
                    food_classification=food_classification or None,
                    preparation_state=preparation_state or None,
                    package_state=package_state or None,
                    opened_date=opened_date.isoformat() if opened_date else None,
                    thawed_date=thawed_date.isoformat() if thawed_date else None,
                )   

                st.session_state.pantry_manager.add_item(
                    ingredient_name.strip(),
                    quantity,
                    unit
                )

                st.session_state["manual_entry_success"] = True
                st.session_state["reset_manual_entry"] = True
                st.rerun()

            except Exception:
                st.error("Unable to save ingredient. Please try again.")

        else:
            st.warning("Please enter an ingredient name.")

    st.divider()
    st.subheader("⚙️ Manage Ingredients")
    st.caption("Update quantities or remove ingredients from your pantry.")

    with st.expander("🗑️ Remove Ingredient", expanded=False):
        st.write("Select an ingredient to remove from your pantry.")



        saved_pantry_items = load_user_pantry(
            st.session_state.supabase_client
        )

        if saved_pantry_items:
            selected_item = st.selectbox(
                "Select an ingredient to remove",
                options=saved_pantry_items,
                format_func=lambda item: (
                    f"{item['name']} ({item['quantity']} {item['unit']})"
                ),
            )

            if st.button("🗑️ Delete Selected Ingredient"):
                st.session_state.pending_delete_id = selected_item["id"]
                
        if st.session_state.get("pending_delete_id") is not None:
            pending_item = next(
                (
                    item for item in saved_pantry_items
                    if item["id"] == st.session_state.pending_delete_id
                ),
                None
            )

            if pending_item:
                st.warning(
                    f"Are you sure you want to delete {pending_item['name']}?"
                )

                if st.button("✅ Yes, Delete Ingredient"):
                    try:
                        deleted = delete_user_pantry_item(
                            st.session_state.supabase_client,
                            pending_item["id"]
                        )

                        if deleted:
                            st.session_state.pantry_manager = PantryManager()

                            for item in load_user_pantry(
                                st.session_state.supabase_client
                            ):
                                st.session_state.pantry_manager.add_item(
                                    item["name"],
                                    item["quantity"],
                                    item["unit"]
                                )
                            st.session_state.pending_delete_id = None
                            st.rerun()
                        else:
                            st.warning("Ingredient was not deleted.")

                    except Exception:
                        st.error("Unable to delete ingredient. Please try again.")
            else:
                st.session_state.pending_delete_id = None

    with st.expander("✏️ Update Quantity", expanded=False):
        st.write("Adjust the quantity of an ingredient in your pantry.")

        quantity_items = load_user_pantry(
            st.session_state.supabase_client
        )

        if quantity_items:
            selected_quantity_item = st.selectbox(
                "Select an ingredient to update",
                options=quantity_items,
                format_func=lambda item: (
                    f"{item['name']} "
                    f"({item['quantity']} {item['unit']})"
                    f"[ID: {item['id']}]"
                ),
                key="quantity_item_selection"
            )

            new_quantity = st.number_input(
                "New quantity",
                min_value=1,
                value=int(selected_quantity_item["quantity"]),
                step=1,
                key=f"new_quantity_{selected_quantity_item['id']}"
            )

            if st.button("💾 Update Quantity"):
                try:
                    updated = update_pantry_item_quantity(
                        st.session_state.supabase_client,
                        selected_quantity_item["id"],
                        new_quantity
                    )

                    if updated:
                        st.session_state.pantry_manager = PantryManager()

                        for item in load_user_pantry(
                            st.session_state.supabase_client
                        ):
                            st.session_state.pantry_manager.add_item(
                                item["name"],
                                item["quantity"],
                                item["unit"]
                            )
                        st.success("Quantity updated successfully!")
                        st.rerun()
                    else:
                        st.warning("Quantity was not updated.")

                except Exception:
                    st.error("Unable to update quantity. Please try again.")


        else:
            st.info("Add an ingredient before updating quantities.")

if selected_page == "📷 Scan Food":
    st.header("📷 Scan Food")
    st.caption(
        "From your groceries to your digital pantry in just a few steps."
    )

    with st.container(border=True, key="scan_workflow"):
        st.markdown("**✨ Adding food is easy!**")

        capture_step, identify_step, verify_step, save_step = st.columns(4)

        with capture_step:
            st.markdown("**📷 1. Capture**")
            st.caption("Upload a photo")

        with identify_step:
            st.markdown("**🔍 2. Identify**")
            st.caption("Recognize your food")

        with verify_step:
            st.markdown("**✅ 3. Verify**")
            st.caption("Review the details")

        with save_step:
            st.markdown("**📦 4. Save**")
            st.caption("Add to your pantry")

    st.divider()

    render_mochi_tip(
        "Good lighting makes all the difference! Use a clear photo "
        "of your food or barcode, and always double-check the "
        "results before adding anything to your pantry.",
        key="scan"
    )

    image_column, barcode_column = st.columns(2, gap="large")

    with image_column, st.container(
        border=True, key="scan_image_card"
    ):
        st.subheader("📷 Food Image Recognition")
        st.caption(
            "Perfect for fresh fruits, vegetables, and unpackaged "
            "ingredients. Upload a photo and let AI identify your food."
        )

        if st.session_state.pop("image_entry_success", False):
            st.success("Ingredient successfully saved to your pantry!")

        def clear_image_recognition():
            st.session_state.recognized_food = None

            for key in (
                "confirmed_image_name",
                "confirmed_image_quantity",
                "confirmed_image_unit",
                "confirmed_image_storage",
                "confirmed_image_purchase_date",
                "confirmed_image_expiration_date",
                "confirmed_image_food_classification",
                "confirmed_image_preparation_state",
                "confirmed_image_package_state",
                "confirmed_image_prepared_date",
                "confirmed_image_opened_date",
                "confirmed_image_thawed_date",
            ):
                st.session_state.pop(key, None)


        if st.session_state.pop("reset_image_entry", False):
            clear_image_recognition()
            
        if "food_image_upload_version" not in st.session_state:
            st.session_state.food_image_upload_version = 0


        uploaded_image = st.file_uploader(
            "Upload a food image",
            type=["jpg", "jpeg", "png"],
            key=f"food_image_upload_{st.session_state.food_image_upload_version}",
            on_change=clear_image_recognition,
        )


        if uploaded_image is not None:
            st.image(uploaded_image, caption="Uploaded food image")

            if st.button(
                "🔍 Identify Food",
                type="primary",
                use_container_width=True
            ):
                temporary_path = None

                try:
                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=Path(uploaded_image.name).suffix
                    ) as temporary_file:
                        temporary_file.write(uploaded_image.getvalue())
                        temporary_path = Path(temporary_file.name)

                    with st.spinner("Identifying food..."):
                        recognized_food = recognize_food(temporary_path)

                    if not recognized_food or recognized_food.strip().casefold() == "unknown":
                        st.session_state.recognized_food = None
                        st.warning("Food could not be identified.")
                    else:
                        st.session_state.recognized_food = recognized_food.strip()
                       

                except Exception as error:
                    st.error(f"Image recognition failed: {error}")

                finally:
                    if temporary_path is not None:
                        temporary_path.unlink(missing_ok=True)

            
            if st.session_state.get("recognized_food"):
                st.success(
                    f"Recognized ingredient: {st.session_state.recognized_food}"
                )

                st.markdown("#### Confirm Ingredient")

                if not st.session_state.get("confirmed_image_name"):
                    st.session_state.confirmed_image_name = (
                        st.session_state.recognized_food
                    )

                confirmed_image_name = st.text_input(
                    "Ingredient name",
                    key="confirmed_image_name",
                )

                quantity_column, unit_column = st.columns(2, gap="large")

                with quantity_column:
                    confirmed_image_quantity = st.number_input(
                        "Quantity",
                        min_value=1,
                        value=1,
                        step=1,
                        key="confirmed_image_quantity",
                    )

                with unit_column:
                    confirmed_image_unit = st.selectbox(
                        "Unit",
                        ["item", "bag", "box", "can", "bottle", "lb", "oz", "g", "kg"],
                        key="confirmed_image_unit",
                    )

                confirmed_image_storage = st.selectbox(
                    "Storage location",
                    options=["", "REFRIGERATOR", "FREEZER", "PANTRY"],
                    format_func=lambda value: {
                        "": "Select storage location",
                        "REFRIGERATOR": "Refrigerator",
                        "FREEZER": "Freezer",
                        "PANTRY": "Pantry / room temperature",
                    }[value],
                    key="confirmed_image_storage",
                )

                st.caption("Optional dates for storage reminders")

                confirmed_image_purchase_date = st.date_input(
                    "Purchase date",
                    value=None,
                    format="MM/DD/YYYY",
                    key="confirmed_image_purchase_date",
                )

                confirmed_image_expiration_date = st.date_input(
                    "Package expiration / use-by date",
                    value=None,
                    format="MM/DD/YYYY",
                    key="confirmed_image_expiration_date",
                )

                confirmed_image_food_classification = st.selectbox(
                    "Food classification",
                    options=["", "REGULAR", "COOKED"],
                    format_func=lambda value: {
                        "": "Not specified",
                        "REGULAR": "Regular ingredient",
                        "COOKED": "Cooked food / leftovers",
                    }[value],
                    key="confirmed_image_food_classification",
                )

                confirmed_image_prepared_date = None

                if confirmed_image_food_classification == "COOKED":
                    confirmed_image_prepared_date = st.date_input(
                        "Date prepared",
                        value=None,
                        max_value=date.today(),
                        format="MM/DD/YYYY",
                        key="confirmed_image_prepared_date",
                    )

                confirmed_image_preparation_state = st.selectbox(
                    "Preparation state",
                    options=["", "WHOLE", "CUT", "RAW", "COOKED"],
                    format_func=lambda value: {
                        "": "Not specified",
                        "WHOLE": "Whole",
                        "CUT": "Cut / sliced",
                        "RAW": "Raw",
                        "COOKED": "Cooked",
                    }[value],
                    key="confirmed_image_preparation_state",
                )

                confirmed_image_package_state = st.selectbox(
                    "Package state",
                    options=["", "UNOPENED", "OPENED"],
                    format_func=lambda value: {
                        "": "Not specified / not applicable",
                        "UNOPENED": "Unopened",
                        "OPENED": "Opened",
                    }[value],
                    key="confirmed_image_package_state",
                )

                confirmed_image_opened_date = None

                if confirmed_image_package_state == "OPENED":
                    confirmed_image_opened_date = st.date_input(
                        "Date opened",
                        value=None,
                        max_value=date.today(),
                        format="MM/DD/YYYY",
                        key="confirmed_image_opened_date",
                    )

                confirmed_image_thawed_date = st.date_input(
                    "Date thawed (optional)",
                    value=None,
                    max_value=date.today(),
                    format="MM/DD/YYYY",
                    help="Leave blank if not applicable or unknown.",
                    key="confirmed_image_thawed_date",
                )

                if st.button(
                    "➕ Save Recognized Ingredient to Pantry",
                    use_container_width=True,
                    key="save_recognized_ingredient",
                ):
                    if not confirmed_image_name.strip():
                        st.warning("Please enter an ingredient name.")

                    elif (
                        confirmed_image_food_classification == "COOKED"
                        and confirmed_image_preparation_state in ["WHOLE", "CUT", "RAW"]
                    ):
                        st.warning(
                            "For cooked food, select Cooked as the preparation "
                            "state or leave it unspecified."
                        )

                    elif (
                        confirmed_image_food_classification == "REGULAR"
                        and confirmed_image_preparation_state == "COOKED"
                    ):
                        st.warning(
                            "Please select Cooked food / leftovers "
                            "as the food classification."
                        )

                    elif (
                        confirmed_image_purchase_date
                        and confirmed_image_purchase_date > date.today()
                    ):
                        st.warning("Purchase date cannot be in the future.")

                    elif (
                        confirmed_image_purchase_date
                        and confirmed_image_opened_date
                        and confirmed_image_opened_date < confirmed_image_purchase_date
                    ):
                        st.warning("Opening date cannot precede the purchase date.")

                    elif (
                        confirmed_image_purchase_date
                        and confirmed_image_thawed_date
                        and confirmed_image_thawed_date < confirmed_image_purchase_date
                    ):
                        st.warning("Thawing date cannot precede the purchase date.")

                    else:
                        try:
                            add_pantry_item(
                                st.session_state.supabase_client,
                                confirmed_image_name.strip(),
                                confirmed_image_quantity,
                                confirmed_image_unit,
                                purchase_date=(
                                    confirmed_image_purchase_date.isoformat()
                                    if confirmed_image_purchase_date else None
                                ),
                                expiration_date=(
                                    confirmed_image_expiration_date.isoformat()
                                    if confirmed_image_expiration_date else None
                                ),
                                storage_location=confirmed_image_storage or None,
                                prepared_date=(
                                    confirmed_image_prepared_date.isoformat()
                                    if confirmed_image_prepared_date else None
                                ),
                                food_classification=confirmed_image_food_classification or None,
                                preparation_state=confirmed_image_preparation_state or None,
                                package_state=confirmed_image_package_state or None,
                                opened_date=(
                                    confirmed_image_opened_date.isoformat()
                                    if confirmed_image_opened_date else None
                                ),
                                thawed_date=(
                                    confirmed_image_thawed_date.isoformat()
                                    if confirmed_image_thawed_date else None
                                ),
                            )

                            st.session_state.pantry_manager.add_item(
                                confirmed_image_name.strip(),
                                confirmed_image_quantity,
                                confirmed_image_unit,
                            )

                            st.session_state["reset_image_entry"] = True
                            st.session_state["image_entry_success"] = True
                            st.session_state.food_image_upload_version += 1
                            st.rerun()

                        except Exception as error:
                            st.error(f"Could not save ingredient: {error}")

    with barcode_column, st.container(
        border=True, key="scan_barcode_card"
    ):
        st.subheader("📦 Barcode Product Lookup")
        st.caption(
            "Perfect for packaged groceries. Upload a readable barcode "
            "to retrieve product information from Open Food Facts."
        )

        def clear_barcode_recognition():
            st.session_state.identified_barcode_product = None

            for key in (
                "confirmed_barcode_name",
                "confirmed_barcode_quantity",
                "confirmed_barcode_unit",
                "confirmed_barcode_purchase_date",
                "confirmed_barcode_expiration_date",
                "confirmed_barcode_storage_location",
                "confirmed_barcode_lot_code",
                "confirmed_barcode_food_classification",
                "confirmed_barcode_preparation_state",
                "confirmed_barcode_package_state",
                "confirmed_barcode_prepared_date",
                "confirmed_barcode_opened_date",
                "confirmed_barcode_thawed_date",
            ):
                st.session_state.pop(key, None)

        barcode_image = st.file_uploader(
            "Upload a photo of a product barcode",
            type=["jpg", "jpeg", "png"],
            key="barcode_upload",
            on_change=clear_barcode_recognition,
        )

        if barcode_image is not None:
            st.image(
                barcode_image,
                caption="Uploaded barcode image",
                width=250
            )
            if "identified_barcode_product" not in st.session_state:
                st.session_state.identified_barcode_product = None

            if st.button(
                "🔍 Identify Product",
                type="primary",
                use_container_width=True
            ):
                barcode_path = None

                try:
                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=Path(barcode_image.name).suffix
                    ) as temporary_file:
                        temporary_file.write(barcode_image.getvalue())
                        barcode_path = Path(temporary_file.name)

                    with st.spinner("Identifying product..."):
                        product, error = identify_product(str(barcode_path))

                    if error:
                        st.session_state.identified_barcode_product = None
                        st.warning(error)
                    elif product:
                        st.session_state.identified_barcode_product = product

                        st.session_state.confirmed_barcode_name = (
                            product.get("product_name") or ""
                        )
                        st.session_state.confirmed_barcode_quantity = 1
                        st.session_state.confirmed_barcode_unit = "item"
                        st.session_state.confirmed_barcode_purchase_date = None
                        st.session_state.confirmed_barcode_expiration_date = None
                        st.session_state.confirmed_barcode_storage_location = ""
                        st.session_state.confirmed_barcode_lot_code = ""

                        st.session_state.confirmed_barcode_food_classification = ""
                        st.session_state.confirmed_barcode_preparation_state = ""
                        st.session_state.confirmed_barcode_package_state = ""
                        st.session_state.confirmed_barcode_prepared_date = None
                        st.session_state.confirmed_barcode_opened_date = None
                        st.session_state.confirmed_barcode_thawed_date = None

                        st.success("Product identified!")
                        st.write("Product:", product.get("product_name"))
                        st.write("Brand:", product.get("brand"))
                        st.write("Barcode:", product.get("barcode"))
                        st.write("Quantity:", product.get("quantity"))
                        st.caption(
                            "Product data provided by [Open Food Facts](https://world.openfoodfacts.org/) "
                            "contributors under the [Open Database License (ODbL)]"
                            "(https://opendatacommons.org/licenses/odbl/1-0/). "
                            "Review the details before adding anything to your pantry."
                        )

                except Exception as error:
                    st.error(f"Barcode lookup failed: {error}")

                finally:
                    if barcode_path is not None:
                        barcode_path.unlink(missing_ok=True)
        
        product_to_confirm = st.session_state.get("identified_barcode_product")

        if product_to_confirm:
            st.markdown("#### Confirm Product")

            st.caption(
                "Product information provided by "
                "[Open Food Facts](https://world.openfoodfacts.org/) "
                "contributors under the [ODbL 1.0 license]"
                "(https://opendatacommons.org/licenses/odbl/1-0/)."
            )

            confirmed_name = st.text_input(
                "Product name",
                value=product_to_confirm.get("product_name") or "",
                key="confirmed_barcode_name"
            )

            quantity_column, unit_column = st.columns(2, gap="large")

            with quantity_column:
                confirmed_quantity = st.number_input(
                    "Quantity to add",
                    min_value=1,
                    value=1,
                    step=1,
                    key="confirmed_barcode_quantity"
                )

            with unit_column:
                confirmed_unit = st.selectbox(
                    "Unit",
                    ["item", "bag", "box", "can", "bottle", "lb", "oz", "g", "kg"],
                    key="confirmed_barcode_unit"
                )

            confirmed_purchase_date = st.date_input(
                "Purchase date (optional)",
                value=None,
                key="confirmed_barcode_purchase_date"
            )

            confirmed_expiration_date = st.date_input(
                "Expiration date (optional)",
                value=None,
                key="confirmed_barcode_expiration_date"
            )

            confirmed_storage_location = st.selectbox(
                "Storage location (optional)",
                ["", "PANTRY", "REFRIGERATOR", "FREEZER"],
                key="confirmed_barcode_storage_location"
            )

            confirmed_lot_code = st.text_input(
                "Lot code (optional)",
                key="confirmed_barcode_lot_code"
            )

            confirmed_food_classification = st.selectbox(
                "Food classification",
                options=["", "REGULAR", "COOKED"],
                format_func=lambda value: {
                    "": "Not specified",
                    "REGULAR": "Regular ingredient",
                    "COOKED": "Cooked food / leftovers",
                }[value],
                key="confirmed_barcode_food_classification",
            )

            confirmed_prepared_date = None

            if confirmed_food_classification == "COOKED":
                confirmed_prepared_date = st.date_input(
                    "Date prepared",
                    value=None,
                    max_value=date.today(),
                    key="confirmed_barcode_prepared_date",
                )

            confirmed_preparation_state = st.selectbox(
                "Preparation state",
                options=["", "WHOLE", "CUT", "RAW", "COOKED"],
                format_func=lambda value: {
                    "": "Not specified",
                    "WHOLE": "Whole",
                    "CUT": "Cut / sliced",
                    "RAW": "Raw",
                    "COOKED": "Cooked",
                }[value],
                key="confirmed_barcode_preparation_state",
            )

            confirmed_package_state = st.selectbox(
                "Package state",
                options=["", "UNOPENED", "OPENED"],
                format_func=lambda value: {
                    "": "Not specified / not applicable",
                    "UNOPENED": "Unopened",
                    "OPENED": "Opened",
                }[value],
                key="confirmed_barcode_package_state",
            )

            confirmed_opened_date = None

            if confirmed_package_state == "OPENED":
                confirmed_opened_date = st.date_input(
                    "Date opened",
                    value=None,
                    max_value=date.today(),
                    key="confirmed_barcode_opened_date",
                )

            confirmed_thawed_date = st.date_input(
                "Date thawed (optional)",
                value=None,
                max_value=date.today(),
                help="Leave blank if the product was not previously frozen.",
                key="confirmed_barcode_thawed_date",
            )

            if st.button(
                "✅ Confirm and Add to Pantry",
                type="primary",
                use_container_width=True
            ):
                if not confirmed_name.strip():
                    st.warning("Please enter a product name.")

                elif (
                    confirmed_food_classification == "COOKED"
                    and confirmed_preparation_state in ["WHOLE", "CUT", "RAW"]
                ):
                    st.warning(
                        "For cooked food, select Cooked as the preparation "
                        "state or leave it unspecified."
                    )

                elif (
                    confirmed_food_classification == "REGULAR"
                    and confirmed_preparation_state == "COOKED"
                ):
                    st.warning(
                        "Please select Cooked food / leftovers "
                        "as the food classification."
                    )

                elif (
                    confirmed_purchase_date
                    and confirmed_purchase_date > date.today()
                ):
                    st.warning("Purchase date cannot be in the future.")

                elif (
                    confirmed_purchase_date
                    and confirmed_opened_date
                    and confirmed_opened_date < confirmed_purchase_date
                ):
                    st.warning("Opening date cannot precede the purchase date.")

                elif (
                    confirmed_purchase_date
                    and confirmed_thawed_date
                    and confirmed_thawed_date < confirmed_purchase_date
                ):
                    st.warning("Thawing date cannot precede the purchase date.")

                else:
                    try:
                        add_pantry_item(
                            st.session_state.supabase_client,
                            confirmed_name.strip(),
                            confirmed_quantity,
                            confirmed_unit,
                            purchase_date=(
                                confirmed_purchase_date.isoformat()
                                if confirmed_purchase_date else None
                            ),
                            expiration_date=(
                                confirmed_expiration_date.isoformat()
                                if confirmed_expiration_date else None
                            ),
                            storage_location=confirmed_storage_location or None,
                            brand=product_to_confirm.get("brand"),
                            upc=product_to_confirm.get("barcode"),
                            lot_code=confirmed_lot_code.strip() or None,
                            prepared_date=(
                                confirmed_prepared_date.isoformat()
                                if confirmed_prepared_date else None
                            ),
                            food_classification=confirmed_food_classification or None,
                            preparation_state=confirmed_preparation_state or None,
                            package_state=confirmed_package_state or None,
                            opened_date=(
                                confirmed_opened_date.isoformat()
                                if confirmed_opened_date else None
                            ),
                            thawed_date=(
                                confirmed_thawed_date.isoformat()
                                if confirmed_thawed_date else None
                            ),
                        )

                        st.session_state.pantry_manager = PantryManager()

                        for item in load_user_pantry(
                            st.session_state.supabase_client
                        ):
                            st.session_state.pantry_manager.add_item(
                                item["name"],
                                item["quantity"],
                                item["unit"]
                            )

                    except Exception:
                        st.error("Unable to save product to your pantry.")
                        st.stop()
                
                    st.session_state.identified_barcode_product = None

                    st.success(
                        f"{confirmed_name.strip()} added to your pantry!"
                    )

                    st.rerun() 

def format_screening_timestamp(timestamp):
    """Format a screening timestamp in the user's local timezone."""

    try:
        screened_at = datetime.fromisoformat(timestamp)
    except (TypeError, ValueError):
        return "Not available"

    if screened_at.utcoffset() is None:
        return "Not available"

    browser_timezone = st.context.timezone
    display_time = screened_at.astimezone(timezone.utc)

    if browser_timezone:
        try:
            display_time = screened_at.astimezone(
                ZoneInfo(browser_timezone)
            )
        except (ZoneInfoNotFoundError, ValueError):
            pass

    return display_time.strftime(
        "%B %d, %Y at %I:%M %p %Z"
    )

def render_pantry_recall_results(screening, pantry_items):
    """Display saved pantry recall screening results."""

    st.caption(
        "Last screening: "
        + format_screening_timestamp(screening.get("screened_at"))
    )

    if screening.get("screening_interrupted"):
        st.info(
            "The latest screening did not finish. "
            "Your previous results are still available for review. "
            "Please complete a new screening to resume "
            "recipe recommendations."
        )
    elif is_recall_screening_current(screening, pantry_items):
        st.info(
            "Screening is current for your saved pantry. "
            "Recall coverage remains incomplete."
        )
    else:
        st.info(
            "Your previous screening results are available for review. "
            "Please run a new screening to refresh "
            "your recipe recommendations."
        )

    st.write(
        "Pantry items retrieved:",
        len(screening["pantry_item_ids"])
    )

    st.write(
        "USDA records retrieved:",
        screening["usda_records_checked"]
    )

    st.write(
        "USDA records flagged for review:",
        screening["usda_name_overlaps"]
    )

    st.write(
        "FDA recall records retrieved:",
        screening["fda_records_checked"]
    )

    st.write(
        "FDA potential recall matches requiring verification:",
        screening["fda_name_overlaps"]
    )

    st.write(
        "FDA searches that could not be completed:",
        screening["fda_searches_failed"]
    )

    retained_matches = screening.get(
        "retained_recall_matches", []
    )

    if retained_matches:
        st.info(
            "Some potential matches from previous screenings "
            "are still available for review. "
            "Please compare the recall details with your product "
            "packaging to determine whether they apply."
        )

        st.write(
            "Previous matches awaiting verification:",
            len(retained_matches)
        )

    if screening["usda_retrieval_failed"]:
        st.warning(
            "USDA recall retrieval encountered a problem. "
            "Screening remains incomplete."
        )

    if screening["usda_matches"]:
        with st.expander("Review USDA screening results"):
            for match in screening["usda_matches"]:
                st.markdown("**Your pantry item**")

                item_details = screening.get(
                    "pantry_item_details", {}
                ).get(match["item_id"])

                if item_details:
                    render_pantry_item_identity(item_details)
                else:
                    st.write(match["product"])
                    st.caption(
                        "Detailed pantry information was not saved "
                        "with this screening."
                    )

                st.markdown("**Potential recall notice**")
                st.write(
                    "Recall:",
                    match["recall"].get("product_description")
                )
                st.write(
                    "Official notice:",
                    match["recall"].get("source_url")
                )
                st.divider()

    if screening["fda_matches"]:
        with st.expander("Review FDA potential recall matches"):
            for match in screening["fda_matches"]:
                st.markdown("**Your pantry item**")

                item_details = screening.get(
                    "pantry_item_details", {}
                ).get(match["item_id"])

                if item_details:
                    render_pantry_item_identity(item_details)
                else:
                    st.write(match["product"])
                    st.caption(
                        "Detailed pantry information was not saved "
                        "with this screening."
                    )

                st.markdown("**Potential recall notice**")
                st.write(
                    "Recall:",
                    match["recall"].get("product_description")
                )
                st.write(
                    "Recall number:",
                    match["recall"].get("recall_number")
                )
                st.write(
                    "Recall status:",
                    match["recall"].get("recall_status", "UNKNOWN")
                )

                if match["recall"].get("upcs"):
                    st.write(
                        "Recalled UPCs:",
                        ", ".join(match["recall"]["upcs"])
                    )

                if match["recall"].get("lot_codes"):
                    st.write(
                        "Recalled lot codes:",
                        ", ".join(match["recall"]["lot_codes"])
                    )

                st.divider()

    if retained_matches:
        with st.expander("Review previous potential matches"):
            for match in retained_matches:
                st.markdown("**Your pantry item at the time of screening**")

                item_details = match.get("pantry_item_details")

                if item_details:
                    render_pantry_item_identity(item_details)
                else:
                    st.write(match["product"])

                st.markdown("**Previous recall notice**")

                st.write("Source:", match["source"])

                st.caption(
                    "Previously retrieved on: "
                    + format_screening_timestamp(
                        match.get("detected_at")
                    )
                )

                st.write(
                    "Recall:",
                    match["recall"].get("product_description")
                )

                if match["recall"].get("recall_number"):
                    st.write(
                        "Recall number:",
                        match["recall"]["recall_number"]
                    )

                if match["recall"].get("recall_status"):
                    st.write(
                        "Reported recall status:",
                        match["recall"]["recall_status"]
                    )

                if match["recall"].get("upcs"):
                    st.write(
                        "Recalled UPCs:",
                        ", ".join(match["recall"]["upcs"])
                    )

                if match["recall"].get("lot_codes"):
                    st.write(
                        "Recalled lot codes:",
                        ", ".join(match["recall"]["lot_codes"])
                    )

                if match["recall"].get("source_url"):
                    st.write(
                        "Official notice:",
                        match["recall"]["source_url"]
                    )

                st.caption(
                    "This notice was retrieved during a previous "
                    "screening. Please verify the product details "
                    "against the official recall information."
                )

                st.divider()

    if screening["fda_failed_product_names"]:
        st.warning(
            "FDA searches could not be completed for: "
            + ", ".join(screening["fda_failed_product_names"])
        )

    st.caption(
        f"FDA screening searched "
        f"{screening['distinct_product_name_count']} distinct "
        "pantry product names and retrieved up to ten recall records "
        "per name."
    )

    st.caption(
        "Preliminary screening of retrieved records only. "
        "Potential matches require independent product verification. "
        "Zero detected matches does not establish food safety."
    )

if selected_page == "🧊 Food Safety":
    st.header("🧊 Food Safety")
    st.caption(
        "Review food storage guidance and screen your saved pantry "
        "against FDA and USDA recall records."
    )
    st.divider()

    render_mochi_tip(
        "Every little detail matters! When checking recalls, "
        "compare the product name, brand, barcode, and lot "
        "number with the official recall notice.",
        key="food_safety"
    )

    with st.container(border=True, key="food_safety_recall"):
        st.subheader("🚨 Pantry Recall Screening")
        st.caption(
            "Check your saved pantry against available FDA and USDA recall records. "
            "Screening runs only when you request it."
        )

    pantry_items = load_user_pantry(
        st.session_state.supabase_client
    )

    if st.button(
        "🔍 Check My Pantry for Recalls",
        use_container_width=True,
        key="check_pantry_recalls"
    ):
        previous_screening = st.session_state.get(
            "pantry_recall_screening"
        )

        if previous_screening is not None:
            st.session_state["pantry_recall_screening"] = {
                **previous_screening,
                "screening_interrupted": True,
            }
    
        if pantry_items:
            usda_matches = []
            seen_matches = set()

            with st.spinner("Retrieving USDA recall records..."):
                usda_result = get_usda_recalls()

            if usda_result["records"]:

                for item in pantry_items:
                    product = {
                        "product_name": item["name"],
                        "brand": item.get("brand"),
                        "upc": item.get("upc"),
                        "lot_code": item.get("lot_code"),
                    }

                    for recall in usda_result["records"]:
                        result = match_recall_to_product(product, recall)

                        if result["status"] == "POSSIBLE_MATCH":
                            match_key = (
                                item["id"],
                                recall.get("recall_id"),
                            )

                            if match_key not in seen_matches:
                                seen_matches.add(match_key)
                                usda_matches.append({
                                    "item_id": item["id"],
                                    "product": item["name"],
                                    "recall": recall,
                                })

            unique_product_names = sorted({
                item["name"].strip()
                for item in pantry_items
                if item.get("name") and item["name"].strip()
            })

            fda_records = []
            fda_errors = []

            with st.spinner("Searching FDA recalls for pantry products..."):
                for product_name in unique_product_names:
                    result = get_fda_recalls(product_name, limit=10)

                    fda_records.extend(result["records"])

                    if result["error"]:
                        fda_errors.append(product_name)

            fda_matches = []
            seen_fda_matches = set()

            for item in pantry_items:
                if item["name"].strip() not in unique_product_names:
                    continue

                product = {
                    "product_name": item["name"],
                    "brand": item.get("brand"),
                    "upc": item.get("upc"),
                    "lot_code": item.get("lot_code"),
                }

                for recall in fda_records:
                    result = match_recall_to_product(product, recall)

                    if result["status"] == "POSSIBLE_MATCH":
                        match_key = (
                            item["id"],
                            recall.get("recall_number"),
                        )

                        if match_key not in seen_fda_matches:
                            seen_fda_matches.add(match_key)
                            fda_matches.append({
                                "item_id": item["id"],
                                "product": item["name"],
                                "recall": recall,
                            })

            recall_status_priority = {
                "ongoing": 0,
                "unknown": 1,
                "completed": 2,
                "terminated": 3,
            }

            fda_matches.sort(
                key=lambda match: recall_status_priority.get(
                    str(
                        match["recall"].get("recall_status", "UNKNOWN")
                    ).strip().casefold(),
                    1
                )
            )

            flagged_item_ids = {
                match["item_id"]
                for match in usda_matches + fda_matches
            }

            item_recall_results = {
                item["id"]: {
                    "status": (
                        "POSSIBLE_MATCH"
                        if item["id"] in flagged_item_ids
                        else "NO_MATCH"
                    ),
                    "check_status": "INCOMPLETE",
                    "fda_retrieval_failed": item["name"].strip() in fda_errors,
                    "usda_retrieval_failed": bool(usda_result["error"]),
                }
                for item in pantry_items
            }

            item_recall_results = preserve_previous_recall_concerns(
                previous_screening,
                pantry_items,
                item_recall_results,
            )

            retained_recall_matches = preserve_previous_recall_notices(
                previous_screening,
                pantry_items,
                usda_matches=usda_matches,
                fda_matches=fda_matches,
            )

            st.session_state["pantry_recall_screening"] = {
                "screened_at": datetime.now(timezone.utc).isoformat(),
                "pantry_item_ids": sorted(
                    item["id"] for item in pantry_items
                ),
                "pantry_fingerprint": build_pantry_recall_fingerprint(
                    pantry_items
                ),
                "usda_records_checked": len(usda_result["records"]),
                "usda_name_overlaps": len(usda_matches),
                "usda_retrieval_failed": bool(usda_result["error"]),
                "fda_records_checked": len(fda_records),
                "fda_name_overlaps": len(fda_matches),
                "fda_searches_failed": len(fda_errors),
                "pantry_item_details": {
                    item["id"]: item.copy()
                    for item in pantry_items
                },
                "usda_matches": usda_matches,
                "fda_matches": fda_matches,
                "retained_recall_matches": retained_recall_matches,
                "fda_failed_product_names": fda_errors,
                "distinct_product_name_count": len(unique_product_names),
                "item_recall_results": item_recall_results,
                "status": "INCOMPLETE",
            }

        else:
            st.info("Your pantry is empty. Add an item before screening.")

    screening = st.session_state.get("pantry_recall_screening")

    if screening:
        render_pantry_recall_results(
            screening,
            pantry_items
        )

    storage_column = st.container(
        border=True,
        key="food_safety_storage"
    )

    with storage_column:
        st.subheader("🧊 Food Storage Recommendations")
        st.caption(
            "Explore available storage guidance without "
            "adding an item to your pantry."
        )
        st.caption(
            "Provide known storage details. "
            "Leave unknown information unspecified."
        )

        storage_left, storage_right = st.columns(
            2, gap="medium"
        )

        with storage_left:
            storage_food = st.text_input(
                "Ingredient for storage guidance",
                placeholder="e.g., apple, carrots, cheddar cheese",
                key="storage_checker_food",
            )

            purchase_date = st.date_input(
                "Purchase date (optional)",
                value=None,
                max_value=date.today(),
                format="MM/DD/YYYY",
                key="storage_checker_purchase_date",
            )

            food_classification = st.selectbox(
                "Food classification",
                options=["", "REGULAR", "COOKED"],
                format_func=lambda value: {
                    "": "Not specified",
                    "REGULAR": "Regular ingredient",
                    "COOKED": "Cooked food / leftovers",
                }[value],
                key="storage_checker_food_classification",
            )

            prepared_date = None

            if food_classification == "COOKED":
                prepared_date = st.date_input(
                    "Date prepared",
                    value=None,
                    max_value=date.today(),
                    format="MM/DD/YYYY",
                    key="storage_checker_prepared_date",
                )

        with storage_right:
            storage_location = st.selectbox(
                "Storage location",
                options=["", "REFRIGERATOR", "FREEZER", "PANTRY"],
                format_func=lambda value: {
                    "": "Not specified",
                    "REFRIGERATOR": "Refrigerator",
                    "FREEZER": "Freezer",
                    "PANTRY": "Pantry / room temperature",
                }[value],
                key="storage_checker_location",
            )

            preparation_state = st.selectbox(
                "Preparation state",
                options=["", "WHOLE", "CUT", "RAW", "COOKED"],
                format_func=lambda value: {
                    "": "Not specified",
                    "WHOLE": "Whole",
                    "CUT": "Cut",
                    "RAW": "Raw",
                    "COOKED": "Cooked",
                }[value],
                key="storage_checker_preparation_state",
            )

            package_state = st.selectbox(
                "Package state",
                options=["", "UNOPENED", "OPENED"],
                format_func=lambda value: {
                    "": "Not specified / not applicable",
                    "UNOPENED": "Unopened",
                    "OPENED": "Opened",
                }[value],
                key="storage_checker_package_state",
            )

            opened_date = None

            if package_state == "OPENED":
                opened_date = st.date_input(
                    "Date opened",
                    value=None,
                    max_value=date.today(),
                    format="MM/DD/YYYY",
                    key="storage_checker_opened_date",
                )

        thawed_date = st.date_input(
            "Date thawed (optional)",
            value=None,
            max_value=date.today(),
            format="MM/DD/YYYY",
            help="Leave blank if not applicable or unknown.",
            key="storage_checker_thawed_date",
        )

        if st.button(
            "🧊 Check Storage Guidance",
            type="primary",
            use_container_width=True
        ):

            if not storage_food.strip():
                st.warning("Please enter an ingredient name.")

            elif (
                food_classification == "COOKED"
                and preparation_state in ("WHOLE", "CUT", "RAW")
            ):
                st.warning(
                    "For cooked food, select Cooked as the "
                    "preparation state or leave it unspecified."
                )

            elif (
                food_classification == "REGULAR"
                and preparation_state == "COOKED"
            ):
                st.warning(
                    "Please select Cooked food / leftovers "
                    "as the food classification."
                )

            elif purchase_date and purchase_date > date.today():
                st.warning("Purchase date cannot be in the future.")

            elif purchase_date and opened_date and opened_date < purchase_date:
                st.warning("Opening date cannot precede the purchase date.")

            elif purchase_date and thawed_date and thawed_date < purchase_date:
                st.warning("Thawing date cannot precede the purchase date.")

            else:

                item = {
                    "item_id": "storage-demo-001",
                    "food_type": storage_food.strip(),
                    "storage_location": storage_location or None,
                    "purchase_date": purchase_date.isoformat() if purchase_date else None,
                    "food_classification": food_classification or None,
                    "preparation_state": preparation_state or None,
                    "package_state": package_state or None,
                    "prepared_date": prepared_date.isoformat() if prepared_date else None,
                    "opened_date": opened_date.isoformat() if opened_date else None,
                    "thawed_date": thawed_date.isoformat() if thawed_date else None,
                }

                foodkeeper_result = evaluate_foodkeeper(
                    item,
                    as_of=date.today()
                )

                leftovers_result = evaluate_leftovers(
                    item,
                    as_of=date.today()
                )

                if storage_food.strip().casefold() == "cooked meat or poultry":
                    result = leftovers_result
                else:
                    result = foodkeeper_result

                st.markdown("#### 📋 Storage Guidance Results")

                if result["use_priority"] == "UNKNOWN":
                    st.warning("Use-soon reminder: Not calculated")
                    st.caption("Priority: UNKNOWN")
                    st.caption(f"Reason: {result['reason']}")

                else:
                    st.success(
                        f"Recommended use reminder: "
                        f"{result['recommended_use_date']}"
                    )

                    priority_column, days_column = st.columns(2, gap="large")

                    with priority_column:
                        st.metric("Use Priority", result["use_priority"])

                    with days_column:
                        st.metric("Days Remaining", result["days_remaining"])

                    storage_range = result.get("storage_range_days")

                    if storage_range:
                        min_days, max_days = storage_range

                        if min_days == max_days:
                            st.caption(f"Storage guidance: {min_days} days")
                        else:
                            st.caption(
                                f"Storage guidance: {min_days}–{max_days} days"
                            )

                    if result.get("calculation_basis"):
                        st.caption(
                            f"Calculation basis: "
                            f"{result['calculation_basis']}"
                        )

                    if result["reminder_status"] == "PAST_REMINDER":
                        st.warning(
                            "The recommended use reminder has passed."
                        )

                    elif result["days_remaining"] == 0:
                        st.info(
                            "The recommended use reminder is due today."
                        )

                    if result.get("source"):
                        st.caption(f"Source: {result['source']}")

                st.caption(
                    "Use-soon reminders are not food safety determinations. "
                    "Follow applicable package instructions and food safety guidance."
                )
                osu_rule = find_osu_rule(storage_food.strip())

                if (
                    osu_rule is not None
                    and storage_location == osu_rule["storage_location"]
                ):
                    st.caption(
                        f"🌿 OSU Extension storage guidance: "
                        f"{osu_rule['duration_raw']}"
                    )
                    st.caption(
                        f"Recommended temperature: "
                        f"{osu_rule['storage_temperature_raw']}"
                    )
                    st.caption(
                        "Approximate storage time for best quality; "
                        "not a calculated expiration date."
                    )
                    st.caption(
                        f"Source: {osu_rule['source_url']}"
                    )

if selected_page == "🍳 Recipes":
    st.header("🍳 What's cooking today?")
    st.caption(
        "Turn the ingredients you already have into something delicious."
    )

    with st.container(border=True, key="recipes_welcome"):
        st.subheader("🍲 Your next meal starts here!")
        st.write(
            "Discover new recipes, make the most of your pantry, "
            "and give forgotten ingredients a second chance."
        )
        st.caption("Less waste. More delicious possibilities.")

    matching_column, priority_column, safety_column = st.columns(
        3, gap="medium"
    )

    with matching_column:
        with st.container(border=True, key="recipes_matching"):
            st.markdown("**🥕 Pantry Matching**")
            st.caption(
                "Discover recipes using ingredients you already have."
            )

    with priority_column:
        with st.container(border=True, key="recipes_priority"):
            st.markdown("**🌿 Use Food Sooner**")
            st.caption(
                "Prioritize eligible ingredients with use-soon reminders."
            )

    with safety_column:
        with st.container(border=True, key="recipes_safety"):
            st.markdown("**🧊 Recall-Aware Recommendations**")
            st.caption(
                "Exclude pantry batches that do not meet "
                "recommendation eligibility requirements."
            )

    with st.container(border=True, key="recipes_mochi_tip"):
        st.markdown("**🍡 Mochi's Tip**")
        st.write(
            "A higher ingredient match means you already have more "
            "of the ingredients listed for a recipe. Always check "
            "the full ingredient list and required quantities "
            "before cooking!"
        )

    st.divider()
    st.subheader("🔎 Discover your next meal")

    pantry_items = load_user_pantry(
        st.session_state.supabase_client
    )

    screening = st.session_state.get(
        "pantry_recall_screening"
    )

    screening_current = is_recall_screening_current(
        screening, pantry_items
    )

    acknowledge_incomplete = False
    ingredient_recall_results = {}
    item_priority_results = {}
    eligible_pantry_items = []

    if not pantry_items:
        st.info(
            "Add ingredients to your pantry to discover recipes."
        )

    elif not screening_current:
        st.warning(
            "Current recall screening is required. "
            "Visit Food Safety to screen your pantry."
        )

    else:
        st.info(
            "Your pantry has been screened using available "
            "FDA and USDA recall data. Recipe recommendations "
            "exclude pantry batches with detected recall concerns. "
            "Recall screening does not guarantee food safety."
        )

        if screening.get("usda_retrieval_failed"):
            st.warning(
                "Some USDA recall data could not be retrieved."
            )

        if screening.get("fda_searches_failed", 0) > 0:
            st.warning(
                "Some FDA recall searches could not be completed."
            )

        if (
            screening.get("usda_retrieval_failed")
            or screening.get("fda_searches_failed", 0) > 0
        ):
            st.caption(
                "Recommendations use available screening results. "
                "Pantry batches affected by retrieval problems "
                "from both sources are excluded."
            )

        acknowledge_incomplete = st.checkbox(
            "I understand that recall screening is limited "
            "to available data.",
            key=f"recipe_ack_{screening['screened_at']}"
        )

        item_recall_results = screening.get(
            "item_recall_results", {}
        )

        item_priority_results = {
            item["id"]: evaluate_recipe_priority(
                item,
                as_of=date.today()
            )
            for item in pantry_items
        }

        ingredient_recall_results = build_ingredient_recall_results(
            pantry_items,
            item_recall_results,
            item_priority_results=item_priority_results
        )

        eligible_pantry_items = filter_pantry_by_recipe_eligibility(
            pantry_items,
            item_recall_results,
            item_priority_results,
            acknowledge_incomplete=acknowledge_incomplete
        )

        screened_eligible_items = filter_pantry_by_recipe_eligibility(
            pantry_items,
            item_recall_results,
            item_priority_results,
            acknowledge_incomplete=True
        )

        eligible_item_ids = {
            item["id"] for item in screened_eligible_items
        }

        excluded_pantry_items = [
            item
            for item in pantry_items
            if item["id"] not in eligible_item_ids
        ]

        if excluded_pantry_items:
            st.info(
                f"{len(excluded_pantry_items)} pantry batch(es) "
                "are temporarily excluded from recipe recommendations. "
                "Expand the details below for more information."
            )

            with st.expander(
                f"View excluded batch details ({len(excluded_pantry_items)})",
                expanded=False
            ):


                for item in excluded_pantry_items:
                    render_pantry_item_identity(item)

                    recall_result = item_recall_results.get(item["id"], {})

                    if recall_result.get("previous_concern_retained"):
                        st.caption(
                            "A potential recall concern from a previous "
                            "screening still requires verification."
                        )

                    elif recall_result.get("status") == "RECALLED":
                        st.caption(
                            "A recall concern has been identified "
                            "for this product."
                        )

                    elif recall_result.get("status") == "POSSIBLE_MATCH":
                        st.caption(
                            "A potential recall match requires "
                            "verification against your product details."
                        )

                    if (
                        recall_result.get("fda_retrieval_failed")
                        and recall_result.get("usda_retrieval_failed")
                    ):
                        st.caption(
                            "Recall information could not be retrieved "
                            "from either source. Please repeat screening."
                        )

                    if not recall_result:
                        st.caption(
                            "Recall screening information is unavailable "
                            "for this pantry item."
                        )

                    if (
                        is_recipe_eligible(
                            recall_result,
                            acknowledge_incomplete=True,
                        )
                        and not is_pantry_batch_recipe_eligible(
                            item,
                            pantry_items,
                            item_recall_results,
                            acknowledge_incomplete=True,
                        )
                    ):
                        st.caption(
                            "Additional product identification details "
                            "may help distinguish this item from another "
                            "excluded batch of the same ingredient."
                        )

                    priority_result = item_priority_results.get(item["id"])

                    if priority_result is None:
                        st.caption("Storage evaluation unavailable.")

                    else:
                        if priority_result.get("package_date_passed"):
                            st.caption("Package date has passed.")

                        if priority_result.get("storage_range_exceeded"):
                            st.caption("Supported storage range exceeded.")
                    st.divider()

            st.caption(
                "Batches may be excluded due to recall concerns, "
                "insufficient screening results, ambiguous product "
                "identities, passed package dates, or exceeded "
                "supported storage ranges."
            )

        if acknowledge_incomplete and not eligible_pantry_items:
            st.warning(
                "No pantry ingredients currently meet "
                "the recipe eligibility requirements."
            )

    recipe_search_context = None

    if (
        screening_current
        and acknowledge_incomplete
        and eligible_pantry_items
    ):
        recipe_search_context = {
            "user_id": st.session_state.get("user_id"),
            "screened_at": screening["screened_at"],
            "pantry_items": sorted(
                pantry_items,
                key=lambda item: str(item["id"])
            ),
            "as_of": date.today().isoformat(),
        }

    if (
        recipe_search_context is None
        or st.session_state.get("recipe_search_context")
        != recipe_search_context
    ):
        st.session_state.pop("recipe_search_context", None)
        st.session_state.pop("recipe_search_candidates", None)
        st.session_state.pop("recipe_details_cache", None)

    find_recipes_clicked = st.button(
        "🍽️ Find Recipes",
        type="primary",
        use_container_width=True,
        disabled=not (
            screening_current
            and acknowledge_incomplete
            and eligible_pantry_items
        )
    )

    if find_recipes_clicked:
        st.session_state.pop("recipe_search_candidates", None)
        st.session_state.pop("recipe_details_cache", None)

    if recipe_search_context is not None and (
        find_recipes_clicked
        or "recipe_search_candidates" in st.session_state
    ):
        

        st.subheader("🥗 Recipes for Your Pantry")
        st.caption(
            "Discover recipe ideas from Spoonacular using "
            "eligible pantry ingredients, ranked by pantry "
            "coverage and use-soon priority."
        )


        ingredient_names = sorted({
            canonical_ingredient_name(item["name"])
            for item in eligible_pantry_items
            if item.get("name") and item["name"].strip()
        })

        ranked_recipes = []

        if ingredient_names:
            try:
                if find_recipes_clicked:
                    with st.spinner(
                        "Finding recipes using your pantry ingredients..."
                    ):
                        spoonacular_results = fetch_spoonacular_recipes(
                            ingredient_names
                        )

                    live_recipes = [
                        convert_spoonacular_recipe(recipe)
                        for recipe in spoonacular_results
                    ]

                    st.session_state["recipe_search_candidates"] = live_recipes
                    st.session_state["recipe_search_context"] = recipe_search_context

                else:
                    live_recipes = st.session_state[
                        "recipe_search_candidates"
                    ]

                ranked_recipes = rank_recall_checked_recipes(
                    live_recipes,
                    pantry_items,
                    ingredient_recall_results,
                    pantry_weight=0.60,
                    expiration_weight=0.40,
                    acknowledge_incomplete=acknowledge_incomplete,
                    item_recall_results=item_recall_results,
                    item_priority_results=item_priority_results
                )

                excluded_recipe_count = (
                    len(live_recipes) - len(ranked_recipes)
                )

                if not live_recipes:
                    st.info(
                        "No recipes were found using your "
                        "eligible pantry ingredients."
                    )

                elif not ranked_recipes:
                    st.warning(
                        "None of the returned recipes meet "
                        "the current recall and storage "
                        "eligibility requirements."
                    )

                elif excluded_recipe_count > 0:
                    st.caption(
                        f"{excluded_recipe_count} returned recipe(s) "
                        "did not meet the recall and storage "
                        "eligibility requirements."
                    )

            except (ValueError, requests.RequestException):
                st.error(
                    "Recipe search is temporarily unavailable. "
                    "Please try again."
                )
        else:
            st.info("Add some ingredients to your pantry to discover recipes.")

        for index, recipe in enumerate(ranked_recipes, start=1):

            if (index - 1) % 3 == 0:
                recipe_columns = st.columns(3, gap="medium")

            available_ingredients = [
                ingredient
                for ingredient in recipe["ingredients"]
                if any(
                    ingredients_match(item["name"], ingredient)
                    for item in eligible_pantry_items
                )
            ]

            missing_ingredients = [
                ingredient
                for ingredient in recipe["ingredients"]
                if not any(
                    ingredients_match(item["name"], ingredient)
                    for item in eligible_pantry_items
                )
            ]

            recipe_eligible_batches = [
                item
                for item in eligible_pantry_items
                if any(
                    ingredients_match(item["name"], ingredient)
                    for ingredient in recipe["ingredients"]
                )
            ]

            use_soon_batches = []

            for item in recipe_eligible_batches:
                priority = item_priority_results.get(
                    item["id"], {}
                )

                days_remaining = priority.get(
                    "days_until_expiration"
                )

                if (
                    days_remaining is not None
                    and 0 <= days_remaining <= 3
                ):
                    use_soon_batches.append({
                        "item": item,
                        "priority": priority,
                    })

            use_soon_batches.sort(
                key=lambda batch: batch["priority"][
                    "days_until_expiration"
                ]
            )

            with recipe_columns[(index - 1) % 3]:
                with st.container(
                    border=True,
                    key=f"recipe_card_{index}"
                ):
                    if recipe.get("image"):
                        st.image(
                            recipe["image"],
                            use_container_width=True
                        )
                    else:
                        st.markdown("## 🍽️")

                    st.subheader(recipe["name"])

                    st.markdown(
                        f"**{recipe['pantry_coverage']:.0f}% "
                        f"ingredient match**"
                    )

                    st.progress(
                        recipe["pantry_coverage"] / 100
                    )

                    if use_soon_batches:
                        st.markdown("**⏳ Use-soon ingredients**")

                        for batch in use_soon_batches:
                            item = batch["item"]
                            priority = batch["priority"]

                            days = priority["days_until_expiration"]
                            source = priority["priority_source"]

                            if days == 0:
                                timing = "Today"
                            elif days == 1:
                                timing = "Tomorrow"
                            else:
                                timing = f"In {days} days"

                            st.caption(
                                f"⏳ {item['name']} · "
                                f"{timing} · {source}"
                            )

                    st.markdown(
                        f"**🥕 In your pantry "
                        f"({recipe['available_count']})**  \n"
                        + (
                            ", ".join(available_ingredients)
                            or "No matching ingredients."
                        )
                    )

                    st.markdown(
                        f"**🛒 You'll need "
                        f"({recipe['missing_count']})**  \n"
                        + (
                            ", ".join(missing_ingredients)
                            or "You have all required ingredients."
                        )
                    )

                    if recipe_eligible_batches:
                        with st.expander(
                            f"View eligible pantry batches "
                            f"({len(recipe_eligible_batches)})"
                        ):
                            for item in recipe_eligible_batches:
                                render_pantry_item_identity(
                                    item,
                                    compact=True
                                )

                        st.caption(
                            "Use only the listed eligible pantry batches. "
                            "Recall screening does not guarantee food safety."
                        )

                    recipe_id = recipe.get("id")

                    if type(recipe_id) is int and recipe_id > 0:
                        if st.button(
                            "📖 View Recipe",
                            key=f"view_recipe_{index}_{recipe_id}",
                            use_container_width=True,
                        ):
                            details_cache = st.session_state.setdefault(
                                "recipe_details_cache", {}
                            )

                            if recipe_id not in details_cache:
                                try:
                                    with st.spinner(
                                        "Retrieving recipe details..."
                                    ):
                                        details = fetch_spoonacular_recipe_details(
                                            recipe_id
                                        )

                                    details_cache[recipe_id] = details

                                except (ValueError, requests.RequestException):
                                    st.error(
                                        "Recipe details are temporarily "
                                        "unavailable. Please try again."
                                    )
                    details = st.session_state.get(
                        "recipe_details_cache", {}
                    ).get(recipe_id)

                    if details is not None:
                        try:
                            if details.get("id") != recipe_id:
                                raise ValueError(
                                    "Recipe identity mismatch."
                                )

                            detailed_recipe = (
                                convert_spoonacular_recipe_details(details)
                            )

                            eligible_details = filter_recipes_by_recall_status(
                                [detailed_recipe],
                                pantry_items,
                                ingredient_recall_results,
                                acknowledge_incomplete=acknowledge_incomplete,
                            )

                            if not eligible_details:
                                st.warning(
                                    "The full ingredient list does not meet "
                                    "current pantry eligibility requirements."
                                )
                            else:
                                with st.expander(
                                    "📖 Recipe Details",
                                    expanded=True
                                ):
                                    ready_time = details.get("readyInMinutes")
                                    servings = details.get("servings")

                                    if ready_time:
                                        st.markdown(
                                            f"**⏱️ Ready in:** {ready_time} minutes"
                                        )

                                    if servings:
                                        st.markdown(
                                            f"**🍽️ Servings:** {servings}"
                                        )

                                    st.markdown("**📝 Ingredients**")

                                    for ingredient in details["extendedIngredients"]:
                                        ingredient_text = (
                                            ingredient.get("original")
                                            or ingredient["name"]
                                        )

                                        st.text(f"• {ingredient_text}")

                                    st.markdown("**👩‍🍳 Cooking Instructions**")

                                    instruction_groups = (
                                        details.get("analyzedInstructions") or []
                                    )

                                    has_instructions = False

                                    for group in instruction_groups:
                                        for step in group.get("steps", []):
                                            instruction = step.get("step")

                                            if instruction:
                                                has_instructions = True

                                                st.write(
                                                    f"{step.get('number', '')}. "
                                                    f"{instruction}"
                                                )

                                    if not has_instructions:
                                        st.caption(
                                            "Step-by-step instructions are "
                                            "unavailable. Visit the original "
                                            "recipe when a source link is provided."
                                        )

                                    source_name = (
                                        details.get("sourceName")
                                        or details.get("creditsText")
                                        or "Spoonacular"
                                    )

                                    source_url = details.get("sourceUrl")
                                    license_name = details.get("license")

                                    st.caption(f"Recipe source: {source_name}")

                                    st.caption(
                                        "Recipe data retrieved through the "
                                        "[Spoonacular Food API](https://spoonacular.com/food-api)."
                                    )

                                    if license_name:
                                        st.caption(f"License: {license_name}")

                                    if isinstance(source_url, str) and source_url.startswith(
                                        ("https://", "http://")
                                    ):
                                        st.link_button(
                                            "🔗 Original Recipe",
                                            source_url,
                                            use_container_width=True,
                                        )

                                    st.caption(
                                        "Use only eligible pantry batches. "
                                        "Ingredients not in your pantry "
                                        "have not been recall screened."
                                    )

                        except (ValueError, KeyError, TypeError):
                            st.warning(
                                "Complete recipe ingredient information "
                                "could not be verified."
                            )

        st.caption(
            "Recipes are retrieved from Spoonacular and ranked "
            "using eligible pantry batches, package dates, and "
            "supported storage reminders. Recommendations use "
            "available FDA and USDA recall data. Recall screening "
            "and storage reminders do not guarantee food safety."
        )

if selected_page == "🍡 Mochi AI":
    st.header("🍡 Chat with Mochi")
    st.caption(
        "Your friendly AI kitchen companion for food storage, "
        "recipes, and pantry questions."
    )
    st.divider()

    left_panel, right_panel = st.columns([1, 2.3], gap="large")

    with left_panel:
        with st.container(border=True, key="mochi_profile"):
            st.image(
                PROJECT_ROOT / "assets" / "mochi_avatar_transparent.png",
                width=220
            )

            st.subheader("Meet Mochi 🍡")
            st.write(
                "Your friendly kitchen companion! "
                "I'm here to help with recipes, food storage, "
                "and making the most of your pantry."
            )

            st.caption("A little help. A little inspiration. 💜")

        with st.container(border=True, key="mochi_suggestions"):
            st.markdown("**✨ Try asking me...**")

            st.markdown(
                "🥕 What's in my pantry?\n\n"
                "🍳 What can I cook with my ingredients?\n\n"
                "🧊 How should I store strawberries?\n\n"
                "🍎 I bought 3 apples."
            )

            st.caption(
                "Mochi asks for your confirmation before "
                "adding items to your pantry."
            )

   
    with right_panel:
        st.subheader("💬 Mochi Chat")
        st.caption("Your kitchen companion is ready to help!")

        with st.container(
            height=750,
            border=True,
            key="mochi_chat_panel"
        ):
            render_mochi_chat()



