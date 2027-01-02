"""Breakfast cereals, oats and cereal bars."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "CBR": "emulsifier (sunflower lecithin), natural flavoring",
    "CER": "salt, vitamins (niacin, b6, folic acid)",
}

HEAD = {
    ("CBR", "Oat & Honey"): "rolled oats ({30-40}%), glucose syrup, honey ({5-10}%), sunflower oil, sugar",
    ("CBR", "Chocolate Chip"): "rolled oats, glucose syrup, milk chocolate chips ({8-14}%), sugar, soya flour",
    ("CBR", "Peanut Butter"): "rolled oats, glucose syrup, peanut paste ({12-20}%), roasted peanuts, sugar",
    ("CBR", "Apple & Cinnamon"): "rolled oats, glucose syrup, dried apple ({10-15}%), sugar, cinnamon",
    ("CBR", "Coconut & Cashew"): "puffed rice, glucose syrup, coconut chips, cashew nuts, sugar",
    ("CBR", "Lemon & Poppy"): "rolled oats, glucose syrup, sugar, poppy seeds, lemon peel, lemon oil",
    ("CER", "Honey Oat Crunch"): "wholegrain oats ({40-50}%), sugar, honey ({3-6}%), sunflower oil, wheat flour",
    ("CER", "Chocolate Hoops"): "wholegrain wheat, sugar, cocoa powder ({4-8}%), skimmed milk powder, sunflower oil",
    ("CER", "Bran Flakes"): "wholegrain wheat ({60-70}%), wheat bran ({10-20}%), sugar, barley malt extract",
    ("CER", "Fruit & Nut Muesli"): "rolled oats, raisins ({10-15}%), hazelnuts ({4-8}%), dried apple, sunflower seeds",
    ("CER", "Corn Flakes"): "maize grits, sugar, glucose syrup, caramelised sugar",
    ("CER", "Coconut Granola"): "rolled oats, coconut chips ({8-14}%), sugar, sunflower oil, glucose syrup",
    ("OAT", "Original"): "rolled oats, oat bran, oat flour, sugar, salt",
    ("OAT", "Golden Syrup"): "rolled oats, golden syrup ({6-10}%), sugar, oat bran, salt",
    ("OAT", "Apple & Blueberry"): "rolled oats, dried apple ({4-8}%), blueberry pieces ({2-4}%), sugar, cinnamon",
    ("OAT", "Gluten Free Oat"): "gluten free rolled oats, gluten free oat bran, sugar, salt, natural flavoring",
}  # fmt: skip

BASE_ROWS = """
oats: gluten free oat bran; gluten free rolled oat
rice: puffed rice
maize: maize grit
blueberries: blueberry piece
"""
