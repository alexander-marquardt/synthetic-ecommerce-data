"""Jam, honey and nut butters."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("HON", "Clear Honey"): "clover honey, wildflower honey, orange blossom honey, heather honey, acacia honey",
    ("HON", "Set Honey"): "clover honey, wildflower honey, orange blossom honey, heather honey, acacia honey",
    ("JAM", "Strawberry Jam"): "strawberries, sugar, glucose syrup, gelling agent (pectin), acidity regulator (citric acid)",
    ("JAM", "Lemon Curd"): "sugar, butter, lemon juice, pasteurised egg ({8-12}%), lemon zest, maize starch",
    ("JAM", "Seville Orange Marmalade"): "sugar, seville oranges ({33-40}%), water, gelling agent (pectin), acidity regulator (sodium citrate), orange peel",
    ("JAM", "Raspberry Jam"): "raspberries, sugar, glucose syrup, gelling agent (pectin), acidity regulator (citric acid)",
    ("SPR", "Smooth Peanut Butter"): "roasted peanuts ({92-98}%), palm oil, sugar, sea salt, rapeseed oil",
    ("SPR", "Crunchy Peanut Butter"): "roasted peanuts ({85-92}%), peanut pieces, palm oil, sugar, sea salt",
    ("SPR", "Almond Butter"): "roasted almonds ({92-98}%), sunflower oil, sea salt, sugar, palm oil",
    ("SPR", "Chocolate Hazelnut Spread"): "sugar, palm oil, hazelnuts ({13-20}%), skimmed milk powder, cocoa powder, emulsifier (soya lecithin), vanillin",
    ("SPR", "Cashew Butter"): "roasted cashew nuts ({92-98}%), sunflower oil, sea salt, sugar, palm oil",
    ("SPR", "Smooth Chocolate Spread"): "sugar, sunflower oil, skimmed milk powder, cocoa powder ({6-10}%), whey powder, vanilla extract",
}  # fmt: skip

BASE_ROWS = """
cashews: roasted cashew nut
peanuts: peanut piece
honey: acacia honey; clover honey; heather honey; orange blossom honey; wildflower honey
vanilla: vanillin
"""
