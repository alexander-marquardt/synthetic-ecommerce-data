"""Amish Oats (#1380): oats lead every list, so a product of the brand always holds its word.

Its bars, granola and drinks end as the family of their kind does.
"""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "AOB": "emulsifier (sunflower lecithin), natural flavoring",
    "AOG": "salt, antioxidant (rosemary extract)",
    "AOD": "calcium carbonate, sea salt, vitamins (b12, d2), stabiliser (gellan gum)",
}

HEAD = {
    ("AOP", "Original"): "rolled oats ({90-96}%), oat bran, oat flour, sugar, salt",
    ("AOP", "Golden Syrup"): "rolled oats, golden syrup ({6-10}%), sugar, oat bran, salt",
    ("AOP", "Apple & Cinnamon"): "rolled oats, dried apple ({4-8}%), sugar, cinnamon, salt",
    ("AOB", "Honey"): "rolled oats ({40-50}%), glucose syrup, honey ({5-10}%), sunflower oil, sugar",
    ("AOB", "Apple & Cinnamon"): "rolled oats ({40-50}%), glucose syrup, dried apple ({10-15}%), sugar, cinnamon",
    ("AOB", "Chocolate Chip"): "rolled oats ({35-45}%), glucose syrup, milk chocolate chips ({8-14}%), sugar, soya flour",
    ("AOG", "Honey & Almond"): "rolled oats ({50-60}%), honey ({6-10}%), almonds ({5-8}%), sunflower oil, sugar",
    ("AOG", "Apple & Cinnamon"): "rolled oats ({55-65}%), dried apple ({6-10}%), sunflower oil, sugar, cinnamon",
    ("AOG", "Fruit & Nut"): "rolled oats ({50-60}%), raisins ({8-12}%), hazelnuts ({4-8}%), sunflower oil, sugar",
    ("AOD", "Oat"): "water, oats ({10-12}%), rapeseed oil",
    ("AOD", "Barista Oat"): "water, oats ({10-12}%), rapeseed oil, acidity regulator (dipotassium phosphate)",
    ("AOD", "Chocolate Oat"): "water, oats ({10-12}%), sugar, cocoa powder ({1-2}%), rapeseed oil",
}  # fmt: skip
