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

        [class*="st-key-recipe_card_"] [data-testid="stImage"] img {{
            border-radius: 12px;
            width: 100%;
            height: 180px;
            object-fit: contain;
        }}

        [class*="st-key-recipe_card_"] [data-testid="stVerticalBlock"] {{
            gap: 0.5rem;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )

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

