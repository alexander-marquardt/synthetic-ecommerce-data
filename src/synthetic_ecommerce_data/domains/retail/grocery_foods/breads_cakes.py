"""Bread, cakes and festive bakes."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "PAN": "salt, preservative (potassium sorbate), natural flavoring",
    "BRD": "yeast, salt, preservative (calcium propionate)",
    "CAK": "raising agents (diphosphates, sodium carbonates), salt",
}

HEAD = {
    ("BRD", "White"): "wheat flour, water, rapeseed oil, sugar, ascorbic acid",
    ("BRD", "Wholemeal"): "wholemeal wheat flour, water, wheat bran, rapeseed oil, sugar",
    ("BRD", "Seeded"): "wheat flour, water, sunflower seeds, linseed, pumpkin seeds, rapeseed oil",
    ("BRD", "Sourdough"): "wheat flour, water, rye flour, sourdough culture, rapeseed oil",
    ("BRD", "Gluten Free Brown"): "water, brown rice flour, tapioca starch, maize starch, egg white, psyllium husk, rapeseed oil",
    ("CAK", "Lemon Drizzle"): "sugar, wheat flour, butter, pasteurised egg, lemon juice, lemon zest",
    ("CAK", "Chocolate Fudge"): "sugar, wheat flour, butter, egg, cocoa powder, fudge pieces, soya flour",
    ("CAK", "Coffee & Walnut"): "sugar, wheat flour, butter, egg, walnuts ({6-10}%), coffee extract",
    ("CAK", "Carrot"): "sugar, wheat flour, carrots ({15-22}%), pasteurised egg, butter, cinnamon",
    ("CAK", "Victoria Sponge"): "sugar, wheat flour, butter, egg, strawberry jam ({8-12}%), icing sugar",
    ("BRD", "Malted Beer"): "wheat flour, water, beer (water, barley malt), malted barley flour, treacle, rapeseed oil",
    ("PAN", "Cranberry & Orange Panettone"): "wheat flour, sugar, butter, egg yolk, candied orange peel ({5-9}%), dried cranberries ({4-8}%), yeast",
    ("PAN", "Lemon & Orange Panettone"): "wheat flour, sugar, butter, egg yolk, candied orange peel ({4-7}%), candied lemon peel ({3-5}%), yeast",
    ("PAN", "Cherry & Orange Christmas Pudding"): "vine fruit ({30-40}%), sugar, vegetable suet, wheat flour, glace cherries ({4-8}%), orange peel, egg",
    ("PAN", "Chocolate Panettone"): "wheat flour, sugar, butter, egg yolk, chocolate chips ({10-15}%), yeast",
}  # fmt: skip

BASE_ROWS = """
lemons: candied lemon peel
eggs: egg white
rice: brown rice flour
treacle: treacle
fudge: fudge piece
psyllium: psyllium husk
sourdough: sourdough culture
calcium propionate: preservative (calcium propionate)
potassium sorbate: preservative (potassium sorbate)
"""
