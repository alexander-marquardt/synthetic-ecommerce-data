"""Packaged meat and fish."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("MEA", "Chicken Breast Fillets"): "chicken breast ({92-97}%), water, salt, stabiliser (sodium triphosphate), rapeseed oil",
    ("MEA", "Beef Mince"): "beef ({90-95}%), beef fat, water, salt, black pepper",
    ("MEA", "Pork Sausages"): "pork ({70-80}%), water, wheat rusk, salt, spices, dextrose, antioxidant (ascorbic acid)",
    ("MEA", "Smoked Bacon"): "pork belly, salt, sugar, preservative (sodium nitrite), antioxidant (sodium ascorbate)",
    ("MEA", "Lemon & Herb Chicken Thighs"): "chicken thighs ({80-88}%), lemon juice, rapeseed oil, herbs (parsley, thyme), salt, garlic",
    ("FSH", "Salmon Fillets"): "salmon ({93-97}%), sea salt, sunflower oil, black pepper, lemon juice",
    ("FSH", "Cod Loins"): "cod ({85-92}%), water, salt, stabiliser (sodium triphosphate), antioxidant (ascorbic acid)",
    ("FSH", "Smoked Mackerel"): "mackerel, salt, oak smoke, sugar, sunflower oil",
    ("FSH", "Lemon & Pepper Haddock"): "haddock, lemon juice, black pepper, rapeseed oil, salt, lemon zest",
}  # fmt: skip

BASE_ROWS = """
wheat: wheat rusk
beef: beef fat
chicken: chicken thigh
mackerel: mackerel
sodium ascorbate: antioxidant (sodium ascorbate)
sodium triphosphate: stabiliser (sodium triphosphate)
"""
