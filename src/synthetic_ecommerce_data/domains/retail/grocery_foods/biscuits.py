"""Biscuits. An orange biscuit (``ORB``) holds the word orange and not the fruit."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "BIS": "salt, raising agent (sodium bicarbonate), natural flavoring",
    "ORB": "salt, raising agent (sodium bicarbonate), natural flavoring",
}

HEAD = {
    ("BIS", "Chocolate Chip"): "wheat flour, sugar, butter, milk chocolate chips ({10-16}%), emulsifier (soya lecithin)",
    ("BIS", "Ginger Snap"): "wheat flour, sugar, sunflower oil, ground ginger ({1-3}%), golden syrup",
    ("BIS", "Shortbread"): "wheat flour, butter ({20-30}%), sugar, rice flour",
    ("BIS", "Oat & Coconut"): "rolled oats ({20-30}%), wheat flour, sugar, sunflower oil, desiccated coconut ({4-8}%)",
    ("BIS", "Lemon Puff"): "wheat flour, sugar, butter, lemon curd filling ({6-10}%), pasteurised egg, lemon oil",
    ("BIS", "Milk Chocolate Digestive"): "wheat flour, milk chocolate ({20-30}%), sugar, wholemeal wheat flour, vegetable oil, emulsifier (soya lecithin)",
    ("ORB", "Orange Shortbread"): "wheat flour, butter, sugar, orange peel ({1-3}%), orange oil",
    ("ORB", "Chocolate & Orange Cookies"): "wheat flour, sugar, butter, dark chocolate chips ({12-18}%), egg, orange oil",
    ("ORB", "Orange Cream Sandwich Biscuits"): "wheat flour, sugar, palm oil, butter, orange flavoring, emulsifier (soya lecithin)",
}  # fmt: skip

BASE_ROWS = """
lemons: lemon curd filling
"""
