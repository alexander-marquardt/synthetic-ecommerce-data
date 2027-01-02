"""Pasta, rice and grains."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "PAS": "niacin, iron, thiamin, riboflavin",
}

HEAD = {
    ("PAS", "Penne"): "durum wheat semolina",
    ("PAS", "Fusilli"): "durum wheat semolina",
    ("PAS", "Spaghetti"): "durum wheat semolina",
    ("PAS", "Egg Tagliatelle"): "durum wheat semolina, pasteurised egg ({20-25}%)",
    ("PAS", "Gluten Free Penne"): "maize flour, rice flour, maize starch, emulsifier (mono- and diglycerides of fatty acids)",
    ("PAS", "Lemon & Pepper Linguine"): "durum wheat semolina, lemon powder, black pepper, parsley",
    ("RIC", "Basmati Rice"): "cooked basmati rice ({80-90}%), water, sunflower oil, salt, natural flavoring",
    ("RIC", "Long Grain Rice"): "cooked long grain rice ({80-90}%), water, sunflower oil, salt, natural flavoring",
    ("RIC", "Brown Rice"): "cooked brown rice ({80-90}%), water, sunflower oil, salt, natural flavoring",
    ("RIC", "Coconut Jasmine Rice"): "cooked jasmine rice ({70-80}%), water, coconut extract, sunflower oil, salt",
    ("RIC", "Quinoa"): "cooked quinoa ({80-90}%), water, sunflower oil, salt, lemon juice",
    ("RIC", "Couscous"): "durum wheat semolina, water, sunflower oil, sea salt, natural flavoring",
}  # fmt: skip

BASE_ROWS = """
lemons: lemon powder
rice: cooked basmati rice; cooked brown rice; cooked jasmine rice; cooked long grain rice
maize: maize flour
quinoa: cooked quinoa
mono- and diglycerides of fatty acids: emulsifier (mono- and diglycerides of fatty acids)
"""
