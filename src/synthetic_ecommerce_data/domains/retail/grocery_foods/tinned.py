"""Tinned food."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("TIN", "Chopped Tomatoes with Basil"): "tomatoes ({90-95}%), tomato juice, firming agent (calcium chloride), acidity regulator (citric acid), basil",
    ("TIN", "Baked Beans"): "haricot beans ({50-55}%), tomatoes, water, sugar, maize starch, salt, spirit vinegar, onion powder",
    ("TIN", "Coconut Milk"): "coconut extract ({55-60}%), water, guar gum, citric acid, sea salt",
    ("TIN", "Chickpeas"): "chickpeas ({55-60}%), water, salt, firming agent (calcium chloride), antioxidant (ascorbic acid)",
    ("TIN", "Tuna in Spring Water"): "yellowfin tuna ({70-75}%), spring water, salt, citric acid, ascorbic acid",
    ("TIN", "Peach Slices"): "peaches ({50-55}%), water, apple juice from concentrate, acidity regulator (citric acid), antioxidant (ascorbic acid)",
    ("TUS", "Tuna Steaks in Brine"): "yellowfin tuna ({70-75}%), water, sea salt, acidity regulator (citric acid), antioxidant (ascorbic acid)",
    ("TUS", "Tuna Steaks in Sunflower Oil"): "yellowfin tuna ({70-75}%), sunflower oil, sea salt, water, antioxidant (ascorbic acid)",
}  # fmt: skip

BASE_ROWS = """
peaches: peache
tuna: yellowfin tuna
calcium chloride: firming agent (calcium chloride)
guar gum: guar gum
"""
