"""Shared visual styling for SmartPantry AI."""

import streamlit as st


COLORS = {
    "forest": "#255541",
    "cream": "#F8F3E9",
    "lavender": "#C9B1E8",
    "sage": "#C5D9AD",
    "peach": "#F3C8B8",
    "honey": "#F4DB96",
    "blue": "#DCE9F2",
    "soft_lavender": "#EEE8F4",
    "text": "#243B30",
    "scan_card": "#E1EACF",
    "pantry_card": "#F6E4C3",
    "recipe_card": "#F4D8D1",
    "mochi_card": "#E8DCF5",
}

def apply_global_theme():
    """Apply shared typography, spacing, and component styling."""

    st.markdown(
        f"""
        <style>
        [data-testid="stSidebar"] {{
            background-color: {COLORS["forest"]};
        }}

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] p {{
            color: #FFFFFF;
        }}

        [data-testid="stSidebar"] .stButton > button {{
            background-color: {COLORS["soft_lavender"]};
            color: {COLORS["forest"]};
            border: none;
            font-weight: 700;
        }}

        [data-testid="stSidebar"] .stButton > button p {{
            color: {COLORS["forest"]};
        }}

        [data-testid="stSidebar"] .stButton > button:hover {{
            background-color: {COLORS["sage"]};
        }}

        [data-testid="stSidebar"] [role="radiogroup"] {{
            gap: 8px;
        }}

        [data-testid="stSidebar"] [role="radiogroup"] label {{
            width: 100%;
            padding: 10px 14px;
            border-radius: 12px;
            cursor: pointer;
            transition: background-color 0.2s ease;
        }}

        [data-testid="stSidebar"] [role="radiogroup"] label:hover {{
            background-color: rgba(255, 255, 255, 0.12);
        }}

        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
            background-color: {COLORS["sage"]};
        }}

        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{
            color: {COLORS["text"]};
            font-weight: 800;
        }}

        [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{
            position: absolute;
            opacity: 0;
        }}

        h1, h2, h3 {{
            color: {COLORS["forest"]};
            font-weight: 750;
        }}

        [data-testid="stCaptionContainer"] {{
            color: {COLORS["text"]};
            opacity: 0.85;
        }}

        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-radius: 16px;
        }}

        .stButton > button {{
            border-radius: 12px;
            font-weight: 600;
        }}

        [data-testid="stChatMessage"] {{
            border-radius: 16px;
        }}

        [class*="st-key-pantry_card_0_"] {{
            background-color: {COLORS["pantry_card"]};
            border-radius: 16px;
        }}

        [class*="st-key-pantry_card_1_"] {{
            background-color: {COLORS["scan_card"]};
            border-radius: 16px;
        }}

        [class*="st-key-pantry_card_2_"] {{
            background-color: {COLORS["recipe_card"]};
            border-radius: 16px;
        }}

        [class*="st-key-pantry_card_3_"] {{
            background-color: {COLORS["mochi_card"]};
            border-radius: 16px;
        }}

        [class*="st-key-recipe_card_"] {{
            background-color: {COLORS["recipe_card"]};
            border-radius: 16px;
        }}

        [class*="st-key-recipe_card_"] [data-testid="stImage"] {{
            width: 100%;
        }}

        [class*="st-key-recipe_card_"] [data-testid="stImage"] img {{
            border-radius: 16px;
            width: 100%;
            height: 240px;
            object-fit: contain;
        }}

        [class*="st-key-recipe_card_"] [data-testid="stVerticalBlock"] {{
            gap: 0.5rem;
        }}

        .st-key-quick_pantry button {{
            background-color: {COLORS["pantry_card"]};
        }}

        .st-key-quick_scan button {{
            background-color: {COLORS["scan_card"]};
        }}

        .st-key-quick_safety button {{
            background-color: {COLORS["blue"]};
        }}

        .st-key-quick_recipes button {{
            background-color: {COLORS["recipe_card"]};
        }}

        .st-key-quick_mochi button {{
            background-color: {COLORS["mochi_card"]};
        }}

        [class*="st-key-quick_"] button {{
            color: {COLORS["text"]};
            border: 1px solid rgba(37, 85, 65, 0.15);
            min-height: 54px;
            font-weight: 700;
            transition: filter 0.2s ease;
        }}

        [class*="st-key-quick_"] button p {{
            color: {COLORS["text"]};
            font-weight: 700;
        }}

        .st-key-quick_pantry button:hover {{
            background-color: {COLORS["pantry_card"]};
        }}

        .st-key-quick_scan button:hover {{
            background-color: {COLORS["scan_card"]};
        }}

        .st-key-quick_safety button:hover {{
            background-color: {COLORS["blue"]};
        }}

        .st-key-quick_recipes button:hover {{
            background-color: {COLORS["recipe_card"]};
        }}

        .st-key-quick_mochi button:hover {{
            background-color: {COLORS["mochi_card"]};
        }}

        [class*="st-key-quick_"] button:hover {{
            color: {COLORS["text"]};
            border-color: {COLORS["forest"]};
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(37, 85, 65, 0.12);
        }}

        .st-key-home_current_page button:disabled {{
            background-color: {COLORS["forest"]};
            color: #FFFFFF;
            min-height: 54px;
            opacity: 1;
        }}

        .st-key-home_current_page button:disabled p {{
            color: #FFFFFF;
        }}

        .st-key-dashboard_entries {{
            background-color: {COLORS["pantry_card"]};
            border-radius: 16px;
        }}

        .st-key-dashboard_foods {{
            background-color: {COLORS["scan_card"]};
            border-radius: 16px;
        }}

        [class*="st-key-dashboard_"] [data-testid="stMetricValue"] {{
            color: {COLORS["forest"]};
            font-weight: 800;
        }}

                [class*="st-key-pantry_preview_0_"] {{
            background-color: {COLORS["pantry_card"]};
            border-radius: 12px;
        }}

        [class*="st-key-pantry_preview_1_"] {{
            background-color: {COLORS["scan_card"]};
            border-radius: 12px;
        }}

        [class*="st-key-pantry_preview_2_"] {{
            background-color: {COLORS["recipe_card"]};
            border-radius: 12px;
        }}

        [class*="st-key-pantry_preview_3_"] {{
            background-color: {COLORS["mochi_card"]};
            border-radius: 12px;
        }}

        .st-key-scan_workflow {{
            background-color: {COLORS["soft_lavender"]};
            border-radius: 16px;
            padding: 8px;
        }}

        .st-key-scan_image_card {{
            background-color: {COLORS["scan_card"]};
            border-radius: 16px;
            padding: 12px;
        }}

        .st-key-scan_barcode_card {{
            background-color: {COLORS["pantry_card"]};
            border-radius: 16px;
            padding: 12px;
        }}

        [class*="st-key-mochi_tip_"] {{
            background-color: {COLORS["mochi_card"]};
            border-radius: 16px;
            padding: 12px;
        }}

        .st-key-food_safety_storage {{
            background-color: {COLORS["scan_card"]};
            border-radius: 16px;
            padding: 12px;
        }}

        .st-key-food_safety_recall {{
            background-color: {COLORS["blue"]};
            border-radius: 16px;
            padding: 12px;
        }}

        .st-key-recipes_welcome {{
            background-color: {COLORS["recipe_card"]};
            border-radius: 16px;
            padding: 16px;
        }}

        .st-key-recipes_matching {{
            background-color: {COLORS["pantry_card"]};
            border-radius: 16px;
            min-height: 130px;
        }}

        .st-key-recipes_priority {{
            background-color: {COLORS["scan_card"]};
            border-radius: 16px;
            min-height: 130px;
        }}

        .st-key-recipes_safety {{
            background-color: {COLORS["blue"]};
            border-radius: 16px;
            min-height: 130px;
        }}

        .st-key-recipes_mochi_tip {{
            background-color: {COLORS["mochi_card"]};
            border-radius: 16px;
        }}

        .st-key-mochi_profile {{
            background-color: {COLORS["mochi_card"]};
            border-radius: 16px;
            padding: 16px;
        }}

        .st-key-mochi_profile [data-testid="stImage"] {{
            display: flex;
            justify-content: center;
        }}

        .st-key-mochi_suggestions {{
            background-color: {COLORS["pantry_card"]};
            border-radius: 16px;
            padding: 16px;
        }}

        .st-key-mochi_chat_panel {{
            border-radius: 16px;
            padding: 12px;
        }}

        .st-key-mochi_chat_panel [data-testid="stChatMessage"]:has(
            [data-testid="stChatMessageAvatarAssistant"]
        ) {{
            background-color: {COLORS["mochi_card"]};
            border-radius: 16px;
            padding: 12px;
        }}

        .st-key-mochi_chat_panel .st-key-mochi_pantry_recommendation button {{
            background-color: {COLORS["forest"]};
            color: white;
            border-radius: 12px;
        }}

        .st-key-mochi_chat_panel .st-key-mochi_pantry_recommendation button:hover {{
            background-color: {COLORS["sage"]};
            color: {COLORS["forest"]};
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )

def render_mochi_tip(message, key):
    """Display a contextual tip from Mochi."""

    with st.container(
        border=True,
        key=f"mochi_tip_{key}"
    ):
        st.markdown("**🍡 Mochi's Tip**")
        st.write(message)

def get_food_icon(food_name):
    """Return an icon based on the ingredient name."""

    name = food_name.strip().casefold()

    food_icons = {
        "apple": "🍎",
        "banana": "🍌",
        "carrot": "🥕",
        "tomato": "🍅",
        "spinach": "🥬",
        "lettuce": "🥬",
        "asparagus": "🌱",
        "onion": "🧅",
        "garlic": "🧄",
        "rice": "🍚",
        "penne": "🍝",
        "pasta": "🍝",
        "mac & cheese": "🧀",
        "cheez-it": "🧀",
        "cheese": "🧀",
        "honey wheat": "🍞",
        "bread": "🍞",
        "bay lea": "🌿",
        "chicken": "🍗",
        "egg": "🥚",
        "milk": "🥛",
        "potato": "🥔",
        "strawberr": "🍓",
        "avocado": "🥑",
        "mushroom": "🍄",
        "lemon": "🍋",
        "broccoli": "🥦",
    }

    for keyword, icon in food_icons.items():
        if keyword in name:
            return icon

    return "🛒"

