"""Sauces, seasonings and vinegar."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("SAU", "Tomato Ketchup"): "tomatoes, spirit vinegar, sugar, salt, spice extracts",
    ("SAU", "Mayonnaise"): "rapeseed oil ({60-70}%), water, pasteurised egg yolk ({5-8}%), spirit vinegar, salt, mustard, sugar",
    ("SAU", "Brown Sauce"): "tomatoes, barley malt vinegar, sugar, dates, molasses, salt, spices",
    ("SAU", "Sweet Chilli Sauce"): "sugar, water, red chilli ({8-12}%), garlic, white wine vinegar, salt, maize starch",
    ("SAU", "Mint Sauce"): "spirit vinegar, mint ({20-30}%), sugar, water, salt",
    ("SAU", "Honey & Mustard Dressing"): "rapeseed oil, honey ({6-9}%), water, mustard, spirit vinegar, sugar, salt",
    ("SSA", "Steak Sauce"): "tomatoes, barley malt vinegar, sugar, dates, molasses, salt, spices",
    ("SSA", "Peppercorn Steak Sauce"): "tomatoes, barley malt vinegar, sugar, black pepper, molasses, salt, spices",
    ("SSN", "Steak Seasoning"): "sea salt, black pepper, garlic, smoked paprika, onion powder",
    ("SSN", "Smoky Steak Rub"): "smoked paprika, sea salt, sugar, black pepper, onion powder",
    ("VIN", "Cider Vinegar"): "cider vinegar, apple juice concentrate, water, acidity regulator (acetic acid), natural cloudiness",
    ("VIN", "Raw Cider Vinegar"): "unfiltered cider vinegar, apple juice concentrate, water, the mother, acidity regulator (acetic acid)",
    ("VIN", "Balsamic Vinegar"): "wine vinegar, grape must ({20-30}%), concentrated grape juice, water, color (caramel)",
    ("VIN", "White Wine Vinegar"): "white wine vinegar, water, grape must, acidity regulator (acetic acid), natural flavoring",
}  # fmt: skip

BASE_ROWS = """
eggs: pasteurised egg yolk
barley: barley malt vinegar
molasses: molasses
grapes: grape must
mustard: mustard
the mother: the mother
vinegar: unfiltered cider vinegar; wine vinegar
natural cloudiness: natural cloudiness
acetic acid: acidity regulator (acetic acid)
"""
