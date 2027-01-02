"""World foods."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("WLD", "Korma Paste"): "water, sunflower oil, cashew nuts ({8-12}%), cream ({3-5}%), onion, sugar, ginger, garlic, ground coriander, salt, turmeric, cumin",
    ("WLD", "Red Thai Curry Paste"): "red chilli, lemongrass, garlic, galangal, shallot, salt, kaffir lime peel, sunflower oil",
    ("WLD", "Mango Chutney"): "mango ({35-45}%), sugar, spirit vinegar, water, salt, ginger, chilli, spices",
    ("WLD", "Harissa"): "red peppers, tomato puree, rapeseed oil, chilli, garlic, salt, caraway, cumin, coriander",
    ("WLD", "Coconut & Lemongrass Paste"): "water, coconut extract ({20-26}%), lemongrass ({6-9}%), galangal, sunflower oil, garlic, sugar, salt, lime juice",
    ("WLD", "Miso Paste"): "soya beans ({40-50}%), water, rice, salt, koji",
}  # fmt: skip

BASE_ROWS = """
limes: kaffir lime peel
soya: soya bean
caraway: caraway
galangal: galangal
koji: koji
"""
