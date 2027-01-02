"""Chocolate: bars, boxes, multipacks, sharing bags and peanut butter chocolate.

An orange chocolate (``CHO``) holds the word orange and not the fruit.
"""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "CHB": "emulsifier (soya lecithin), natural flavoring",
    "CHX": "emulsifier (soya lecithin), natural flavoring",
    "PNT": "emulsifier (soya lecithin), natural flavoring",
    "PNH": "emulsifier (soya lecithin), natural flavoring",
    "PNF": "emulsifier (soya lecithin), natural flavoring",
    "CMP": "emulsifier (soya lecithin), natural flavoring",
    "CSB": "emulsifier (soya lecithin), natural flavoring",
    "CHO": "emulsifier (soya lecithin), natural flavoring",
}

HEAD = {
    ("CHB", "Milk"): "sugar, cocoa butter, whole milk powder, cocoa mass, whey powder|lactose",
    ("CHB", "Dark 70%"): "cocoa mass (70% cocoa solids), sugar, cocoa butter",
    ("CHB", "Hazelnut Milk"): "sugar, cocoa butter, whole milk powder, cocoa mass, hazelnut paste ({8-15}%)",
    ("CHB", "Peanut Caramel"): "sugar, cocoa butter, whole milk powder, roasted peanuts ({10-18}%), cocoa mass, caramel pieces",
    ("CHB", "Mint Dark"): "cocoa mass ({55-70}%), sugar, cocoa butter, peppermint oil",
    ("CHB", "Orange Dark"): "cocoa mass ({55-70}%), sugar, cocoa butter, orange oil",
    ("CHB", "Coconut Dark"): "cocoa mass ({55-70}%), sugar, cocoa butter, desiccated coconut ({5-10}%)",
    ("CHB", "Salted Caramel Milk"): "sugar, cocoa butter, whole milk powder, cocoa mass, salted caramel pieces, sea salt",
    ("CHB", "White"): "sugar, cocoa butter, whole milk powder, skimmed milk powder, vanilla extract",
    ("CHB", "Almond Dark"): "cocoa mass ({55-70}%), sugar, cocoa butter, toasted almonds ({8-14}%)",
    ("CHB", "Lemon White"): "sugar, cocoa butter, whole milk powder, freeze-dried lemon, lemon oil",
    ("CHB", "Raspberry Dark"): "cocoa mass ({55-70}%), sugar, cocoa butter, freeze-dried raspberry ({3-6}%)",
    ("CMP", "Milk Chocolate"): "sugar, cocoa butter, whole milk powder, cocoa mass, whey powder|lactose",
    ("CMP", "Dark Chocolate"): "cocoa mass ({55-70}%), sugar, cocoa butter",
    ("CMP", "White Chocolate"): "sugar, cocoa butter, whole milk powder, skimmed milk powder, vanilla extract",
    ("CMP", "Hazelnut Milk Chocolate"): "sugar, cocoa butter, whole milk powder, cocoa mass, hazelnut paste ({8-15}%)",
    ("CMP", "Salted Caramel Milk Chocolate"): "sugar, cocoa butter, whole milk powder, cocoa mass, salted caramel pieces, sea salt",
    ("CMP", "Mint Dark Chocolate"): "cocoa mass ({55-70}%), sugar, cocoa butter, peppermint oil",
    ("CSB", "Milk Chocolate Buttons"): "sugar, cocoa butter, whole milk powder, cocoa mass, whey powder|lactose",
    ("CSB", "White Chocolate Buttons"): "sugar, cocoa butter, whole milk powder, skimmed milk powder, vanilla extract",
    ("CSB", "Dark Chocolate Buttons"): "cocoa mass ({55-70}%), sugar, cocoa butter",
    ("CSB", "Honeycomb Milk Chocolate Bites"): "sugar, cocoa butter, whole milk powder, cocoa mass, honeycomb pieces ({10-20}%)",
    ("CSB", "Caramel Milk Chocolate Bites"): "sugar, cocoa butter, whole milk powder, cocoa mass, caramel pieces ({15-25}%)",
    ("CSB", "Orange Dark Chocolate Bites"): "cocoa mass ({55-70}%), sugar, cocoa butter, orange oil",
    ("PNT", "Chocolate Peanut Butter Cups"): "sugar, cocoa butter, whole milk powder, peanut paste ({18-26}%), cocoa mass, roasted peanuts",
    ("PNT", "Milk Chocolate with Crunchy Peanuts"): "sugar, cocoa butter, whole milk powder, roasted peanuts ({15-25}%), cocoa mass",
    ("PNT", "Chocolate Coated Peanuts"): "roasted peanuts ({45-60}%), sugar, cocoa butter, whole milk powder, cocoa mass",
    ("PNT", "Peanut Caramel Chocolate Bar"): "sugar, cocoa butter, whole milk powder, roasted peanuts ({10-18}%), cocoa mass, caramel pieces",
    ("PNT", "Dark Chocolate Peanut Clusters"): "cocoa mass ({55-70}%), roasted peanuts ({20-30}%), sugar, cocoa butter",
    ("PNT", "Chocolate Peanut Brittle"): "sugar, roasted peanuts ({25-35}%), cocoa butter, whole milk powder, cocoa mass, salt",
    ("PNH", "Milk Chocolate Praline Bar"): "sugar, cocoa butter, whole milk powder, peanut paste ({12-20}%), cocoa mass, vanilla extract",
    ("PNH", "Triple Chocolate Biscuit Bar"): "sugar, wheat flour, cocoa butter, whole milk powder, cocoa mass, peanut paste ({6-10}%)",
    ("PNH", "Dark Chocolate Crunch Bar"): "cocoa mass ({55-70}%), sugar, cocoa butter, roasted peanuts ({5-9}%), salt",
    ("PNF", "Peanut-Free Milk Chocolate Bar"): "sugar, cocoa butter, whole milk powder, cocoa mass, whey powder|lactose",
    ("PNF", "Peanut-Free Dark Chocolate Bar"): "cocoa mass ({55-70}%), sugar, cocoa butter, vanilla extract",
    ("PNF", "No Peanuts Hazelnut Milk Chocolate Bar"): "sugar, cocoa butter, whole milk powder, cocoa mass, hazelnut paste ({8-15}%)",
    ("PNF", "No Peanuts Orange Dark Chocolate Bar"): "cocoa mass ({55-70}%), sugar, cocoa butter, orange oil",
    ("PNF", "Peanut-Free Salted Caramel Chocolate Bar"): "sugar, cocoa butter, whole milk powder, cocoa mass, salted caramel pieces, sea salt",
    ("CHX", "Classic Milk"): "sugar, cocoa butter, whole milk powder, cocoa mass, glucose syrup",
    ("CHX", "Praline"): "sugar, cocoa butter, whole milk powder, hazelnut praline ({10-20}%), cocoa mass",
    ("CHX", "Dark Truffle"): "sugar, cocoa mass, cocoa butter, double cream, butter, glucose syrup",
    ("CHX", "Mint Crisp"): "sugar, cocoa butter, whole milk powder, cocoa mass, peppermint oil, sugar crystals",
    ("CHX", "Orange Cream"): "sugar, cocoa butter, whole milk powder, cocoa mass, orange oil, cream powder",
    ("CHX", "Vegan Dark"): "cocoa mass, sugar, cocoa butter, coconut oil, vanilla extract",
    ("CHO", "Milk Chocolate Orange"): "sugar, cocoa butter, whole milk powder, cocoa mass, orange oil, orange flakes ({2-4}%)",
    ("CHO", "Dark Chocolate Orange"): "cocoa mass ({50-60}%), sugar, cocoa butter, orange oil, orange flakes ({2-4}%)",
}  # fmt: skip

BASE_ROWS = """
almonds: toasted almond
hazelnuts: hazelnut paste; hazelnut praline
oranges: orange flake
lemons: freeze-dried lemon
cocoa: cocoa mass (70% cocoa solids)
lactose: lactose
sugar: sugar crystal
caramel: salted caramel piece
"""
