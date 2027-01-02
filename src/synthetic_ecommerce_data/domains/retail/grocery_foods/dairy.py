"""Milk, plant milk, yogurt, butter and cheese."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "MLK": "vitamin d3, vitamin a, calcium, riboflavin",
    "PLM": "calcium carbonate, sea salt, vitamins (b12, d2), stabiliser (gellan gum)",
    "YOG": "live yoghurt cultures",
}

HEAD = {
    ("MLK", "Whole"): "pasteurised whole cows' milk",
    ("MLK", "Semi Skimmed"): "pasteurised semi-skimmed cows' milk",
    ("MLK", "Skimmed"): "pasteurised skimmed cows' milk",
    ("MLK", "Lactose Free"): "pasteurised semi-skimmed cows' milk, lactase enzyme",
    ("PLM", "Oat"): "water, oats ({10-12}%), rapeseed oil",
    ("PLM", "Almond"): "water, almonds ({2-3}%)",
    ("PLM", "Soya"): "water, hulled soya beans ({8-10}%)",
    ("PLM", "Coconut"): "water, coconut milk ({5-8}%), rice ({3-4}%)",
    ("PLM", "Barista Oat"): "water, oats ({10-12}%), rapeseed oil, acidity regulator (dipotassium phosphate)",
    ("YOG", "Natural"): "whole milk, cream, skimmed milk powder, milk protein concentrate",
    ("YOG", "Strawberry"): "whole milk, strawberries ({6-9}%), sugar, skimmed milk powder, maize starch",
    ("YOG", "Lemon Curd"): "whole milk, sugar, lemon curd ({6-9}%), egg yolk, skimmed milk powder",
    ("YOG", "Coconut"): "whole milk, coconut ({4-7}%), sugar, skimmed milk powder, maize starch",
    ("YOG", "Honey"): "whole milk, honey ({5-8}%), skimmed milk powder, cream, maize starch",
    ("YOG", "Vanilla"): "whole milk, sugar, skimmed milk powder, vanilla extract, maize starch",
    ("BUT", "Salted Butter"): "pasteurised cream, water, salt, lactic culture, color (carotenes)",
    ("BUT", "Unsalted Butter"): "pasteurised cream, water, lactic culture, color (carotenes), vitamin a",
    ("BUT", "Spreadable Butter"): "butter ({75-80}%), rapeseed oil, water, salt, natural flavoring",
    ("BUT", "Plant Spread"): "sunflower oil, water, rapeseed oil, palm oil, salt, emulsifier (sunflower lecithin), vitamin d",
    ("CHE", "Mature Cheddar"): "pasteurised cows' milk, salt, starter culture, vegetable rennet, color (annatto)",
    ("CHE", "Red Leicester"): "pasteurised cows' milk, salt, starter culture, vegetable rennet, color (annatto)",
    ("CHE", "Wensleydale & Cranberry"): "pasteurised cows' milk, cranberries ({8-12}%), sugar, salt, starter culture",
    ("CHE", "Blue Stilton"): "pasteurised cows' milk, salt, starter culture, vegetable rennet, penicillium roqueforti",
    ("CHE", "Smoked Applewood"): "pasteurised cows' milk, salt, starter culture, vegetable rennet, smoked paprika",
    ("CHE", "Vegan Cheddar Style"): "coconut oil ({20-24}%), potato starch, water, sea salt, olive extract, natural flavoring",
}  # fmt: skip

BASE_ROWS = """
coconut: coconut
lemons: lemon curd
milk: milk protein concentrate; pasteurised cows' milk; pasteurised skimmed cows' milk; pasteurised whole cows' milk
cream: pasteurised cream
lactase: lactase enzyme
olives: olive extract
starter culture: starter culture; lactic culture
rennet: vegetable rennet
annatto: color (annatto)
penicillium roqueforti: penicillium roqueforti
"""
