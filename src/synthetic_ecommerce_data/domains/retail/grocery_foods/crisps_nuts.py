"""Crisps, nuts and popcorn."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "CRS": "antioxidant (rosemary extract)",
}

HEAD = {
    ("CRS", "Sea Salt"): "potatoes ({70-80}%), sunflower oil|rapeseed oil|palm oil, sea salt, potato starch, sugar",
    ("CRS", "Cheese & Onion"): "potatoes, sunflower oil|rapeseed oil|palm oil, cheese powder ({3-6}%), onion powder, whey powder, sea salt",
    ("CRS", "Salt & Vinegar"): "potatoes, sunflower oil|rapeseed oil|palm oil, salt, white wine vinegar powder, acidity regulator (sodium diacetate)",
    ("CRS", "Sweet Chilli"): "potatoes, sunflower oil|rapeseed oil|palm oil, sugar, chilli powder, paprika extract, sea salt",
    ("CRS", "Smoky Bacon"): "potatoes, sunflower oil|rapeseed oil|palm oil, smoked paprika, yeast extract, sea salt, smoke flavoring",
    ("CRS", "Sour Cream & Chive"): "potatoes, sunflower oil|rapeseed oil|palm oil, sour cream powder ({2-4}%), chives, sea salt, whey powder",
    ("NUT", "Salted Peanuts"): "peanuts ({88-94}%), sunflower oil, sea salt, rice flour, natural flavoring",
    ("NUT", "Honey Roast Cashews"): "cashew nuts ({55-65}%), honey ({8-14}%), sugar, sunflower oil, sea salt",
    ("NUT", "Mixed Nuts"): "peanuts, almonds, cashew nuts, hazelnuts, brazil nuts, sunflower oil, sea salt",
    ("NUT", "Sweet & Salty Popcorn"): "popcorn kernels ({50-60}%), sugar, sunflower oil, sea salt, natural flavoring",
    ("NUT", "Coconut Chips"): "coconut chips ({85-92}%), sugar, sea salt, sunflower oil, natural flavoring",
    ("NUT", "Toffee Popcorn"): "popcorn kernels, sugar, butter, glucose syrup, sunflower oil, skimmed milk powder, salt",
}  # fmt: skip

BASE_ROWS = """
brazil nuts: brazil nut
maize: popcorn kernel
paprika: paprika extract
"""
