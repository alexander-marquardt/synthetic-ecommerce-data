"""Soft drinks and juice. A ginger beer or a root beer (``GNB``) holds the word beer, not the drink."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("SFT", "Cloudy Lemonade"): "carbonated water, sugar, lemon juice from concentrate ({4-8}%), citric acid, natural flavoring",
    ("SFT", "Orange Crush"): "carbonated water, orange juice from concentrate ({5-10}%), sugar, citric acid, natural flavoring, color (carotenes)",
    ("SFT", "Cola"): "carbonated water, sugar, color (caramel e150d), phosphoric acid, natural flavoring, caffeine",
    ("SFT", "Ginger Beer"): "carbonated water, sugar, ginger extract ({1-2}%), citric acid, natural flavoring",
    ("SFT", "Elderflower Presse"): "carbonated water, apple juice from concentrate, sugar, elderflower extract, citric acid, natural flavoring",
    ("SFT", "Sparkling Mint Water"): "carbonated water, mint extract, lime juice, citric acid, natural flavoring",
    ("JUI", "Smooth Orange"): "orange juice, orange puree, orange oil, orange flavoring, vitamin c",
    ("JUI", "Orange with Bits"): "orange juice from concentrate, orange pulp, orange juice cells, orange oil, vitamin c",
    ("JUI", "Apple"): "apple juice from concentrate, apple puree, malic acid, vitamin c, antioxidant (ascorbic acid)",
    ("JUI", "Pineapple"): "pineapple juice from concentrate, pineapple puree, citric acid, vitamin c, natural flavoring",
    ("JUI", "Coconut Water"): "coconut water ({95-99}%), coconut water concentrate, vitamin c, citric acid, natural flavoring",
    ("GJU", "Red Grape Juice"): "concentrated grape juice ({90-99}%), water, vitamin c, antioxidant (ascorbic acid), citric acid",
    ("GJU", "White Grape Juice"): "concentrated grape juice ({90-99}%), water, vitamin c, citric acid, natural flavoring",
    ("GNB", "Ginger Beer"): "carbonated water, sugar, ginger extract ({1-2}%), lemon juice from concentrate, citric acid, natural flavoring",
    ("GNB", "Fiery Ginger Beer"): "carbonated water, sugar, ginger extract ({3-5}%), chilli extract, lemon juice from concentrate, citric acid",
    ("GNB", "Root Beer"): "carbonated water, sugar, caramel color, sarsaparilla extract, vanilla extract, natural flavoring",
}  # fmt: skip

BASE_ROWS = """
coconut: coconut water; coconut water concentrate
oranges: orange juice cell; orange pulp; orange puree
caramel: caramel color
elderflower: elderflower extract
"""
