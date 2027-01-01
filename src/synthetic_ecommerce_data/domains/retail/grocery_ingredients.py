"""Invented ingredient lists for the grocery build (gen#154): data and a small expander.

A food SKU's list is its flavor's ``HEAD`` (the main ingredients, heaviest first) and
its family's ``TAIL`` (the small print), 5 to 20 strings in descending-weight order as
on a label. Everything is invented: Open Food Facts inspired only the label shape
(a bracketed percentage on a named ingredient, an additive written ``class (name)``).

Two marks in a string are drawn once per product, so every variant of a product reads
the same: ``a|b`` picks one alternative, and ``{lo-hi}`` an integer in the range.

A flavor's head must name a source of exactly the allergens its codes list
(``grocery_rows.F.codes``): ``tests/test_grocery_ingredients_154.py`` holds every list
to its SKU's ``contains``. Fresh whole fruit and vegetables carry no list, as on a
shop shelf. Plain staples (tea, coffee, milk, pasta, honey) are written as a blend of
origins or as their fortification so that a list reaches five.
"""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

import re
import zlib

from synthetic_ecommerce_data.domains.retail.grocery_bakery_chilled_families import (
    BAKERY_CHILLED_INGREDIENTS,
)
from synthetic_ecommerce_data.domains.retail.grocery_cold_drink_families import (
    COLD_DRINK_INGREDIENTS,
)
from synthetic_ecommerce_data.domains.retail.grocery_cupboard_families import (
    CUPBOARD_BASE_ROWS,
    CUPBOARD_INGREDIENTS,
)
from synthetic_ecommerce_data.domains.retail.grocery_lunch_families import LUNCH_INGREDIENTS
from synthetic_ecommerce_data.domains.retail.grocery_snack_gap_families import (
    SNACK_GAP_BASE_ROWS,
    SNACK_GAP_INGREDIENTS,
)

#: Families whose products are sold loose or whole, or are wine and cider (no label list), and carry no ingredients list.
NO_LIST = frozenset({"ORA", "LEM", "APP", "VEG", "LIM", "STR", "WRD", "WWH", "WRS", "WSP", "WCH", "CDR",
                     "SWH", "SGN", "SVD", "SRM", "STQ", "FPT", "FSY", "FVM", "PRY", "MED",
                     "GRF", "MAN", "CLM", "SAT", "RSP", "BLU", "BLK", "GRP",
                     "TOM", "ONI", "POT", "CAR", "BAN", "CHY", "EGG", "PEP"})

_MARK = re.compile(r"\{(\d+)-(\d+)\}")
_VAT = "vitamin d3, vitamin a, calcium, riboflavin"

#: Family code -> the small print every flavor of the family ends with.
TAIL: dict[str, str] = {
    "CHB": "emulsifier (soya lecithin), natural flavoring",
    "CHX": "emulsifier (soya lecithin), natural flavoring",
    "PNT": "emulsifier (soya lecithin), natural flavoring",
    "PNH": "emulsifier (soya lecithin), natural flavoring",
    "PNF": "emulsifier (soya lecithin), natural flavoring",
    "CMP": "emulsifier (soya lecithin), natural flavoring",
    "CSB": "emulsifier (soya lecithin), natural flavoring",
    "SWT": "natural flavoring, color (anthocyanins)",
    "BIS": "salt, raising agent (sodium bicarbonate), natural flavoring",
    "ORB": "salt, raising agent (sodium bicarbonate), natural flavoring",
    "CHO": "emulsifier (soya lecithin), natural flavoring",
    "PAN": "salt, preservative (potassium sorbate), natural flavoring",
    "CRS": "antioxidant (rosemary extract)",
    "CBR": "emulsifier (sunflower lecithin), natural flavoring",
    "CER": "salt, vitamins (niacin, b6, folic acid)",
    "BRD": "yeast, salt, preservative (calcium propionate)",
    "CAK": "raising agents (diphosphates, sodium carbonates), salt",
    "MLK": _VAT,
    "PLM": "calcium carbonate, sea salt, vitamins (b12, d2), stabiliser (gellan gum)",
    "YOG": "live yoghurt cultures",
    "FRV": "sunflower oil, sea salt, black pepper",
    "PAS": "niacin, iron, thiamin, riboflavin",
    # Amish Oats (#1380): its bars, granola and drinks end as the family of their kind does.
    "AOB": "emulsifier (sunflower lecithin), natural flavoring",
    "AOG": "salt, antioxidant (rosemary extract)",
    "AOD": "calcium carbonate, sea salt, vitamins (b12, d2), stabiliser (gellan gum)",
    # Cotton (#1380): its drinks end as the plant milks do, and no item names the fabric.
    "CTD": "calcium carbonate, sea salt, vitamins (b12, d2), stabiliser (gellan gum)",
    # Goga Cola and Schlepsi Cola (#1462).
    "GGC": "natural flavoring, caffeine",
    "SLC": "natural flavoring, caffeine",
}

#: (family code, flavor name) -> the flavor's main ingredients, heaviest first.
HEAD: dict[tuple[str, str], str] = {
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
    ("SWT", "Fruit Gums"): "glucose syrup, sugar, modified maize starch, fruit juice from concentrate ({1-3}%), glazing agent (beeswax)",
    ("SWT", "Lemon Sherbets"): "sugar, glucose syrup, dextrose, lemon oil, sodium bicarbonate",
    ("SWT", "Mint Imperials"): "sugar, glucose syrup, peppermint oil, maize starch, citric acid",
    ("SWT", "Fizzy Cola"): "glucose syrup, sugar, modified maize starch, cola flavoring, glazing agent (beeswax)",
    ("SWT", "Toffee"): "sugar, glucose syrup, condensed skimmed milk, butter ({4-8}%), salt",
    ("SWT", "Vegan Jellies"): "glucose syrup, sugar, modified maize starch, fruit juice from concentrate, citric acid",
    ("BIS", "Chocolate Chip"): "wheat flour, sugar, butter, milk chocolate chips ({10-16}%), emulsifier (soya lecithin)",
    ("BIS", "Ginger Snap"): "wheat flour, sugar, sunflower oil, ground ginger ({1-3}%), golden syrup",
    ("BIS", "Shortbread"): "wheat flour, butter ({20-30}%), sugar, rice flour",
    ("BIS", "Oat & Coconut"): "rolled oats ({20-30}%), wheat flour, sugar, sunflower oil, desiccated coconut ({4-8}%)",
    ("BIS", "Lemon Puff"): "wheat flour, sugar, butter, lemon curd filling ({6-10}%), pasteurised egg, lemon oil",
    ("BIS", "Milk Chocolate Digestive"): "wheat flour, milk chocolate ({20-30}%), sugar, wholemeal wheat flour, vegetable oil, emulsifier (soya lecithin)",
    ("CRS", "Sea Salt"): "potatoes ({70-80}%), sunflower oil|rapeseed oil|palm oil, sea salt, potato starch, sugar",
    ("CRS", "Cheese & Onion"): "potatoes, sunflower oil|rapeseed oil|palm oil, cheese powder ({3-6}%), onion powder, whey powder, sea salt",
    ("CRS", "Salt & Vinegar"): "potatoes, sunflower oil|rapeseed oil|palm oil, salt, white wine vinegar powder, acidity regulator (sodium diacetate)",
    ("CRS", "Sweet Chilli"): "potatoes, sunflower oil|rapeseed oil|palm oil, sugar, chilli powder, paprika extract, sea salt",
    ("CRS", "Smoky Bacon"): "potatoes, sunflower oil|rapeseed oil|palm oil, smoked paprika, yeast extract, sea salt, smoke flavoring",
    ("CRS", "Sour Cream & Chive"): "potatoes, sunflower oil|rapeseed oil|palm oil, sour cream powder ({2-4}%), chives, sea salt, whey powder",
    ("NUT", "Salted Peanuts"): "peanuts ({88-94}%), sunflower oil, sea salt, rice flour, natural flavoring",
    ("NUT", "Honey Roast Cashews"): "cashew nuts ({55-65}%), honey ({8-14}%), sugar, sunflower oil, sea salt",
    ("NUT", "Mixed Nuts"): "peanuts, almonds, cashew nuts, hazelnuts, brazil nuts, sunflower oil, sea salt",
    ("NUT", "Sweet & Salty Popcorn"): "popcorn kernels ({50-60}%), sugar, sunflower oil, sea salt, natural flavoring",
    ("NUT", "Coconut Chips"): "coconut chips ({85-92}%), sugar, sea salt, sunflower oil, natural flavoring",
    ("NUT", "Toffee Popcorn"): "popcorn kernels, sugar, butter, glucose syrup, sunflower oil, skimmed milk powder, salt",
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
    ("MLK", "Whole"): "pasteurised whole cows' milk",
    ("MLK", "Semi Skimmed"): "pasteurised semi-skimmed cows' milk",
    ("MLK", "Skimmed"): "pasteurised skimmed cows' milk",
    ("MLK", "Lactose Free"): "pasteurised semi-skimmed cows' milk, lactase enzyme",
    ("PLM", "Oat"): "water, oats ({10-12}%), rapeseed oil",
    ("PLM", "Almond"): "water, almonds ({2-3}%)",
    ("PLM", "Soya"): "water, hulled soya beans ({8-10}%)",
    ("PLM", "Coconut"): "water, coconut milk ({5-8}%), rice ({3-4}%)",
    # Amish Oats (#1380): oats lead every list, so a product of the brand always holds its word.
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
    # Cotton (#1380): plant milks, so no list names the fabric the brand shares a word with.
    ("CTD", "Oat"): "water, oats ({10-12}%), rapeseed oil",
    ("CTD", "Almond"): "water, almonds ({2-3}%)",
    ("CTD", "Soya"): "water, hulled soya beans ({8-10}%)",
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
    ("RDY", "Chicken Tikka Masala"): "cooked chicken breast ({22-28}%), water, tomato, cream ({6-9}%), onion, yoghurt, rapeseed oil, ginger, garlic, ground coriander, cumin, sugar, salt, turmeric, chilli powder",
    ("RDY", "Beef Lasagne"): "beef ({18-24}%), water, tomato, cooked lasagne pasta (water, durum wheat semolina), milk, onion, carrot, cheddar cheese, butter, wheat flour, salt, garlic, oregano",
    ("RDY", "Vegetable Chilli"): "kidney beans, tomato, water, onion, red pepper, sweetcorn, rapeseed oil, garlic, cumin, chilli powder, salt",
    ("RDY", "Macaroni Cheese"): "cooked macaroni (water, durum wheat semolina), milk, cheddar cheese ({16-22}%), wheat flour, butter, mustard powder, salt, nutmeg",
    ("RDY", "Thai Green Curry"): "cooked chicken, coconut milk ({14-20}%), water, green beans, bamboo shoots, green curry paste, sugar, lime leaf, salt, rapeseed oil",
    ("RDY", "Lemon Chicken"): "cooked chicken breast ({30-38}%), water, lemon juice, sugar, maize starch, rapeseed oil, garlic, salt, lemon zest, ginger",
    ("PIZ", "Margherita"): "wheat flour, tomato, mozzarella cheese ({18-24}%), water, rapeseed oil, yeast, salt, basil, sugar",
    ("PIZ", "Pepperoni"): "wheat flour, mozzarella cheese, tomato, pepperoni ({10-15}%), water, rapeseed oil, yeast, salt, sugar, oregano",
    ("PIZ", "Vegan Garden"): "wheat flour, tomato, water, red pepper, courgette, aubergine, rapeseed oil, yeast, dairy free topping (coconut oil, potato starch), salt, basil",
    ("PIZ", "Four Cheese"): "wheat flour, tomato, mozzarella cheese ({12-16}%), cheddar cheese, edam cheese, emmental cheese, water, rapeseed oil, yeast, salt",
    ("PIZ", "Ham & Pineapple"): "wheat flour, mozzarella cheese, tomato, cooked ham ({8-12}%), pineapple ({8-12}%), water, rapeseed oil, yeast, salt",
    ("ICE", "Vanilla"): "whole milk, cream, sugar, skimmed milk powder, egg yolk, vanilla extract, stabiliser (locust bean gum)",
    ("ICE", "Mint Choc Chip"): "milk, sugar, cream, chocolate chips ({6-9}%), skimmed milk powder, peppermint oil, emulsifier (soya lecithin), stabiliser (guar gum)",
    ("ICE", "Honeycomb"): "milk, cream, sugar, honeycomb pieces ({8-12}%), skimmed milk powder, honey, stabiliser (guar gum)",
    ("ICE", "Lemon Sorbet"): "water, sugar, lemon juice from concentrate ({18-24}%), glucose syrup, lemon zest, stabiliser (pectin)",
    ("ICE", "Coconut Dairy Free"): "water, coconut milk ({12-18}%), sugar, coconut oil, glucose syrup, stabiliser (locust bean gum)",
    ("ICE", "Salted Caramel"): "milk, cream, sugar, caramel sauce ({8-12}%), skimmed milk powder, sea salt, stabiliser (guar gum)",
    ("FRV", "Garden Peas"): "garden peas ({88-94}%), water",
    ("FRV", "Sweetcorn"): "sweetcorn kernels ({88-94}%), water",
    ("FRV", "Mixed Vegetables"): "carrots, sweetcorn, garden peas, green beans",
    ("FRV", "Broccoli Florets"): "broccoli florets ({88-94}%), water",
    ("FRV", "Edamame Beans"): "edamame soya beans ({88-94}%), water",
    ("TIN", "Chopped Tomatoes with Basil"): "tomatoes ({90-95}%), tomato juice, firming agent (calcium chloride), acidity regulator (citric acid), basil",
    ("TIN", "Baked Beans"): "haricot beans ({50-55}%), tomatoes, water, sugar, maize starch, salt, spirit vinegar, onion powder",
    ("TIN", "Coconut Milk"): "coconut extract ({55-60}%), water, guar gum, citric acid, sea salt",
    ("TIN", "Chickpeas"): "chickpeas ({55-60}%), water, salt, firming agent (calcium chloride), antioxidant (ascorbic acid)",
    ("TIN", "Tuna in Spring Water"): "yellowfin tuna ({70-75}%), spring water, salt, citric acid, ascorbic acid",
    ("TIN", "Peach Slices"): "peaches ({50-55}%), water, apple juice from concentrate, acidity regulator (citric acid), antioxidant (ascorbic acid)",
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
    ("SAU", "Tomato Ketchup"): "tomatoes, spirit vinegar, sugar, salt, spice extracts",
    ("SAU", "Mayonnaise"): "rapeseed oil ({60-70}%), water, pasteurised egg yolk ({5-8}%), spirit vinegar, salt, mustard, sugar",
    ("SAU", "Brown Sauce"): "tomatoes, barley malt vinegar, sugar, dates, molasses, salt, spices",
    ("SAU", "Sweet Chilli Sauce"): "sugar, water, red chilli ({8-12}%), garlic, white wine vinegar, salt, maize starch",
    ("SAU", "Mint Sauce"): "spirit vinegar, mint ({20-30}%), sugar, water, salt",
    ("SAU", "Honey & Mustard Dressing"): "rapeseed oil, honey ({6-9}%), water, mustard, spirit vinegar, sugar, salt",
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
    ("WLD", "Korma Paste"): "water, sunflower oil, cashew nuts ({8-12}%), cream ({3-5}%), onion, sugar, ginger, garlic, ground coriander, salt, turmeric, cumin",
    ("WLD", "Red Thai Curry Paste"): "red chilli, lemongrass, garlic, galangal, shallot, salt, kaffir lime peel, sunflower oil",
    ("WLD", "Mango Chutney"): "mango ({35-45}%), sugar, spirit vinegar, water, salt, ginger, chilli, spices",
    ("WLD", "Harissa"): "red peppers, tomato puree, rapeseed oil, chilli, garlic, salt, caraway, cumin, coriander",
    ("WLD", "Coconut & Lemongrass Paste"): "water, coconut extract ({20-26}%), lemongrass ({6-9}%), galangal, sunflower oil, garlic, sugar, salt, lime juice",
    ("WLD", "Miso Paste"): "soya beans ({40-50}%), water, rice, salt, koji",
    ("TEA", "English Breakfast"): "black tea (assam), black tea (kenya), black tea (ceylon), black tea (rwanda), black tea (malawi)",
    ("TEA", "Earl Grey"): "black tea (ceylon), black tea (assam), bergamot flavoring ({1-2}%), cornflower petals, orange peel",
    ("TEA", "Peppermint"): "peppermint leaves, spearmint leaves, natural mint flavoring, liquorice root, lemon balm",
    ("TEA", "Lemon & Ginger"): "ginger root, lemon peel, lemongrass, natural lemon flavoring, liquorice root",
    ("TEA", "Green"): "green tea (sencha), green tea (gunpowder), jasmine petals, lemon verbena, natural flavoring",
    ("TEA", "Honey & Vanilla Rooibos"): "rooibos, honey granules ({3-5}%), vanilla pieces, natural flavoring, cinnamon",
    ("COF", "Medium Roast Instant"): "freeze-dried arabica coffee, freeze-dried robusta coffee, roasted coffee granules, natural coffee aroma, coffee oil",
    ("COF", "Dark Roast Ground"): "dark roasted arabica coffee (brazil), dark roasted arabica coffee (colombia), dark roasted robusta coffee (vietnam), roasted coffee (honduras), roasted coffee (peru)",
    ("COF", "Decaf Instant"): "decaffeinated arabica coffee, decaffeinated robusta coffee, roasted coffee granules, natural coffee aroma, coffee oil",
    ("COF", "Hazelnut Flavored Ground"): "roasted arabica coffee (brazil), roasted arabica coffee (colombia), roasted robusta coffee (vietnam), natural flavorings, coffee oil",
    ("COF", "Colombian Ground"): "roasted arabica coffee (huila), roasted arabica coffee (narino), roasted arabica coffee (cauca), roasted arabica coffee (tolima), roasted arabica coffee (santander)",
    ("SFT", "Cloudy Lemonade"): "carbonated water, sugar, lemon juice from concentrate ({4-8}%), citric acid, natural flavoring",
    ("SFT", "Orange Crush"): "carbonated water, orange juice from concentrate ({5-10}%), sugar, citric acid, natural flavoring, color (carotenes)",
    ("SFT", "Cola"): "carbonated water, sugar, color (caramel e150d), phosphoric acid, natural flavoring, caffeine",
    ("SFT", "Ginger Beer"): "carbonated water, sugar, ginger extract ({1-2}%), citric acid, natural flavoring",
    ("SFT", "Elderflower Presse"): "carbonated water, apple juice from concentrate, sugar, elderflower extract, citric acid, natural flavoring",
    ("SFT", "Sparkling Mint Water"): "carbonated water, mint extract, lime juice, citric acid, natural flavoring",
    # Goga Cola and Schlepsi Cola (#1462): a sugar-free cola lists sweeteners and no sugar.
    ("GGC", "Original"): "carbonated water, sugar, color (caramel e150d), phosphoric acid",
    ("GGC", "Zero Sugar"): "carbonated water, color (caramel e150d), phosphoric acid, sweeteners (aspartame, acesulfame k)",
    ("GGC", "Diet"): "carbonated water, color (caramel e150d), phosphoric acid, sweeteners (sucralose, acesulfame k), citric acid",
    ("GGC", "Cherry"): "carbonated water, sugar, cherry juice from concentrate ({1-2}%), color (caramel e150d), phosphoric acid",
    ("GGC", "Vanilla"): "carbonated water, sugar, color (caramel e150d), phosphoric acid, vanilla extract",
    ("SLC", "Original"): "carbonated water, sugar, color (caramel e150d), phosphoric acid",
    ("SLC", "Zero Sugar"): "carbonated water, color (caramel e150d), phosphoric acid, sweeteners (aspartame, acesulfame k)",
    ("SLC", "Diet"): "carbonated water, color (caramel e150d), phosphoric acid, sweeteners (sucralose, acesulfame k), citric acid",
    ("SLC", "Cherry"): "carbonated water, sugar, cherry juice from concentrate ({1-2}%), color (caramel e150d), phosphoric acid",
    ("SLC", "Vanilla"): "carbonated water, sugar, color (caramel e150d), phosphoric acid, vanilla extract",
    ("JUI", "Smooth Orange"): "orange juice, orange puree, orange oil, orange flavoring, vitamin c",
    ("JUI", "Orange with Bits"): "orange juice from concentrate, orange pulp, orange juice cells, orange oil, vitamin c",
    ("JUI", "Apple"): "apple juice from concentrate, apple puree, malic acid, vitamin c, antioxidant (ascorbic acid)",
    ("JUI", "Pineapple"): "pineapple juice from concentrate, pineapple puree, citric acid, vitamin c, natural flavoring",
    ("JUI", "Coconut Water"): "coconut water ({95-99}%), coconut water concentrate, vitamin c, citric acid, natural flavoring",
    ("BAB", "Apple & Pear"): "apple puree ({50-60}%), pear puree ({25-35}%), water, rice flour, vitamin c",
    ("BAB", "Sweet Potato & Carrot"): "sweet potato ({40-50}%), carrot ({30-40}%), water, sunflower oil, vitamin c",
    ("BAB", "Banana & Mango"): "banana puree, mango puree, water, apple juice, vitamin c",
    ("BAB", "Creamy Porridge"): "oat flour, skimmed milk powder, water, sunflower oil, iron, vitamin d",
    ("FRE", "Chocolate Brownies"): "sugar, rice flour, rapeseed oil, cocoa powder ({8-12}%), water, potato starch, tapioca starch, raising agents (sodium carbonates)",
    ("FRE", "Lemon Slices"): "sugar, rice flour, rapeseed oil, lemon juice ({4-8}%), maize starch, water, xanthan gum, lemon oil",
    ("FRE", "Oat Cookies"): "gluten free oats ({30-40}%), sugar, rapeseed oil, rice flour, golden syrup, raising agent (sodium bicarbonate)",
    ("FRE", "Orange Shortbread"): "rice flour, maize starch, sunflower oil, sugar, orange peel, orange oil",
    ("MEA", "Chicken Breast Fillets"): "chicken breast ({92-97}%), water, salt, stabiliser (sodium triphosphate), rapeseed oil",
    ("MEA", "Beef Mince"): "beef ({90-95}%), beef fat, water, salt, black pepper",
    ("MEA", "Pork Sausages"): "pork ({70-80}%), water, wheat rusk, salt, spices, dextrose, antioxidant (ascorbic acid)",
    ("MEA", "Smoked Bacon"): "pork belly, salt, sugar, preservative (sodium nitrite), antioxidant (sodium ascorbate)",
    ("MEA", "Lemon & Herb Chicken Thighs"): "chicken thighs ({80-88}%), lemon juice, rapeseed oil, herbs (parsley, thyme), salt, garlic",
    ("SKS", "Sirloin Steak"): "beef sirloin ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKR", "Ribeye Steak"): "beef ribeye ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKU", "Rump Steak"): "beef rump ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKF", "Fillet Steak"): "beef fillet ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKC", "Chuck Steak"): "beef chuck ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKT", "T-Bone Steak"): "beef t-bone ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKL", "Flank Steak"): "beef flank ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKW", "Skirt Steak"): "beef skirt ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SSA", "Steak Sauce"): "tomatoes, barley malt vinegar, sugar, dates, molasses, salt, spices",
    ("SSA", "Peppercorn Steak Sauce"): "tomatoes, barley malt vinegar, sugar, black pepper, molasses, salt, spices",
    ("SSN", "Steak Seasoning"): "sea salt, black pepper, garlic, smoked paprika, onion powder",
    ("SSN", "Smoky Steak Rub"): "smoked paprika, sea salt, sugar, black pepper, onion powder",
    ("GJU", "Red Grape Juice"): "concentrated grape juice ({90-99}%), water, vitamin c, antioxidant (ascorbic acid), citric acid",
    ("GJU", "White Grape Juice"): "concentrated grape juice ({90-99}%), water, vitamin c, citric acid, natural flavoring",
    ("GCH", "Grape Fruit Chews"): "glucose syrup, sugar, gelatine, concentrated grape juice ({2-5}%), citric acid, natural flavoring",
    ("GCH", "Grape Jellies"): "glucose syrup, sugar, modified maize starch, concentrated grape juice ({2-5}%), citric acid, natural flavoring",
    ("TUS", "Tuna Steaks in Brine"): "yellowfin tuna ({70-75}%), water, sea salt, acidity regulator (citric acid), antioxidant (ascorbic acid)",
    ("TUS", "Tuna Steaks in Sunflower Oil"): "yellowfin tuna ({70-75}%), sunflower oil, sea salt, water, antioxidant (ascorbic acid)",
    ("FSH", "Salmon Fillets"): "salmon ({93-97}%), sea salt, sunflower oil, black pepper, lemon juice",
    ("FSH", "Cod Loins"): "cod ({85-92}%), water, salt, stabiliser (sodium triphosphate), antioxidant (ascorbic acid)",
    ("FSH", "Smoked Mackerel"): "mackerel, salt, oak smoke, sugar, sunflower oil",
    ("FSH", "Lemon & Pepper Haddock"): "haddock, lemon juice, black pepper, rapeseed oil, salt, lemon zest",
    ("BRD", "Malted Beer"): "wheat flour, water, beer (water, barley malt), malted barley flour, treacle, rapeseed oil",
    # Beer: every list names barley malt, the source of its gluten.
    ("BLG", "Premium Lager"): "water, barley malt, maize, hops, hop extract, yeast",
    ("BLG", "Helles Lager"): "water, pilsner malt, caramalt, hop pellets, hop extract, yeast",
    ("BLG", "Pilsner"): "water, pilsner malt (barley), saaz hops, malted barley, hop extract, yeast",
    ("BLG", "Golden Table Beer"): "water, barley malt, caramalt, english hops, hop extract, yeast",
    ("BLG", "Export Lager"): "water, barley malt, rice, hops, hop extract, yeast",
    ("BPA", "Session Pale Ale"): "water, pale malt (barley), crystal malt, citra hops, hop extract, yeast",
    ("BPA", "American Pale Ale"): "water, pale malt (barley), crystal malt, cascade hops, centennial hops, yeast",
    ("BPA", "Hazy Pale Ale"): "water, pale malt (barley), oats, wheat malt, mosaic hops, yeast",
    ("BPA", "Hazy Wheat Beer"): "water, wheat malt, barley malt, coriander seed, orange peel, hops, yeast",
    ("BSO", "Tropical Pineapple Sour Beer"): "water, barley malt, wheat malt, pineapple juice ({3-6}%), passion fruit juice, lactic acid, hops, yeast",
    ("BSO", "Raspberry Sour Beer"): "water, barley malt, wheat malt, raspberry puree ({4-8}%), lactic acid, hops, yeast",
    ("BSO", "Passion Fruit Sour Beer"): "water, barley malt, wheat malt, passion fruit juice ({4-8}%), lactic acid, hops, yeast",
    ("BSO", "Salted Gose Sour Beer"): "water, wheat malt, barley malt, sea salt, coriander seed, lactic acid, hops, yeast",
    ("BFR", "Raspberry Fruit Beer"): "water, barley malt, raspberry juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Cherry Fruit Beer"): "water, barley malt, cherry juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Blood Orange Fruit Beer"): "water, barley malt, blood orange juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Peach Fruit Beer"): "water, barley malt, peach puree ({8-12}%), sugar, hops, yeast",
    ("BAF", "Alcohol Free Lager"): "water, barley malt, maize, hops, hop extract, yeast",
    ("BAF", "Alcohol Free Pale Ale"): "water, pale malt (barley), crystal malt, citra hops, hop extract, yeast",
    ("BAF", "Low Alcohol Pilsner"): "water, pilsner malt (barley), saaz hops, malted barley, hop extract, yeast",
    ("BAF", "Alcohol Free Wheat Beer"): "water, wheat malt, barley malt, coriander seed, hops, yeast",
    ("BSO", "Blackcurrant Sour Beer"): "water, barley malt, wheat malt, blackcurrant juice ({4-8}%), lactic acid, hops, yeast",
    ("BSO", "Mango Sour Beer"): "water, barley malt, wheat malt, mango puree ({4-8}%), lactic acid, hops, yeast",
    ("BSO", "Cherry Sour Beer"): "water, barley malt, wheat malt, cherry juice ({4-8}%), lactic acid, hops, yeast",
    ("BSO", "Lemon & Lime Sour Beer"): "water, barley malt, wheat malt, lemon juice ({3-6}%), lime juice, lactic acid, hops, yeast",
    ("BFR", "Strawberry Fruit Beer"): "water, barley malt, strawberry juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Apricot Fruit Beer"): "water, barley malt, apricot puree ({8-12}%), sugar, hops, yeast",
    ("BFR", "Blackcurrant Fruit Beer"): "water, barley malt, blackcurrant juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Elderflower Fruit Beer"): "water, barley malt, elderflower cordial ({8-12}%), sugar, hops, yeast",
    ("BAF", "Alcohol Free Amber Ale"): "water, pale malt (barley), crystal malt, caramalt, fuggle hops, yeast",
    ("BAF", "Alcohol Free Stout"): "water, pale malt (barley), roasted barley, chocolate malt, hops, yeast",
    ("BAF", "Low Alcohol Golden Ale"): "water, pale malt (barley), crystal malt, goldings hops, hop extract, yeast",
    ("BAF", "Alcohol Free Citrus Lager"): "water, barley malt, maize, lemon juice, hops, hop extract, yeast",
    ("BFR", "Pineapple Fruit Beer"): "water, barley malt, pineapple juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Plum Fruit Beer"): "water, barley malt, plum puree ({8-12}%), sugar, hops, yeast",
    ("BFR", "Pear Fruit Beer"): "water, barley malt, pear juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Mango Fruit Beer"): "water, barley malt, mango puree ({8-12}%), sugar, hops, yeast",
    ("BFR", "Gooseberry Fruit Beer"): "water, barley malt, gooseberry puree ({8-12}%), sugar, hops, yeast",
    ("BFR", "Lychee Fruit Beer"): "water, barley malt, lychee juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Damson Fruit Beer"): "water, barley malt, damson puree ({8-12}%), sugar, hops, yeast",
    ("BFR", "Rhubarb Fruit Beer"): "water, barley malt, rhubarb juice ({8-12}%), sugar, hops, yeast",
    ("BAF", "Alcohol Free Session IPA"): "water, pale malt (barley), crystal malt, citra hops, mosaic hops, yeast",
    ("BAF", "Alcohol Free Dark Lager"): "water, barley malt, roasted barley, munich malt, hops, yeast",
    ("BAF", "Low Alcohol Amber Lager"): "water, barley malt, caramalt, maize, hops, yeast",
    ("BAF", "Alcohol Free Hazy Pale Ale"): "water, pale malt (barley), oats, wheat malt, mosaic hops, yeast",
    ("BAF", "Alcohol Free Blonde Ale"): "water, pale malt (barley), wheat malt, goldings hops, hop extract, yeast",
    ("BAF", "Low Alcohol Pale Lager"): "water, pilsner malt (barley), maize, hops, hop extract, yeast",
    ("BAF", "Alcohol Free Porter"): "water, pale malt (barley), brown malt, chocolate malt, hops, yeast",
    ("BAF", "Alcohol Free Lime Lager"): "water, barley malt, maize, lime juice, hops, hop extract, yeast",
    # The word beer, not the drink.
    ("GNB", "Ginger Beer"): "carbonated water, sugar, ginger extract ({1-2}%), lemon juice from concentrate, citric acid, natural flavoring",
    ("GNB", "Fiery Ginger Beer"): "carbonated water, sugar, ginger extract ({3-5}%), chilli extract, lemon juice from concentrate, citric acid",
    ("GNB", "Root Beer"): "carbonated water, sugar, caramel color, sarsaparilla extract, vanilla extract, natural flavoring",
    ("BBF", "Beer Battered Scottish Haddock"): "haddock ({45-55}%), wheat flour, water, beer (water, barley malt), rapeseed oil, maize starch, salt, raising agents (diphosphates, sodium carbonates)",
    ("BBF", "Beer Battered Cod Fillets"): "cod ({45-55}%), wheat flour, water, beer (water, barley malt), rapeseed oil, maize starch, salt, raising agents (diphosphates, sodium carbonates)",
    ("BBF", "Crispy Battered Haddock"): "haddock ({45-55}%), wheat flour, water, rapeseed oil, maize starch, salt, raising agents (diphosphates, sodium carbonates)",
    ("VIN", "Cider Vinegar"): "cider vinegar, apple juice concentrate, water, acidity regulator (acetic acid), natural cloudiness",
    ("VIN", "Raw Cider Vinegar"): "unfiltered cider vinegar, apple juice concentrate, water, the mother, acidity regulator (acetic acid)",
    ("VIN", "Balsamic Vinegar"): "wine vinegar, grape must ({20-30}%), concentrated grape juice, water, color (caramel)",
    ("VIN", "White Wine Vinegar"): "white wine vinegar, water, grape must, acidity regulator (acetic acid), natural flavoring",
    ("WGM", "Wine Gums"): "glucose syrup, sugar, gelatine, wine flavoring, acid (citric acid), color (anthocyanins)",
    ("WGM", "Sour Wine Gums"): "glucose syrup, sugar, gelatine, citric acid, wine flavoring, color (anthocyanins)",
    ("WGM", "Vegan Wine Gums"): "glucose syrup, sugar, modified maize starch, wine flavoring, citric acid, color (anthocyanins)",
    # The word orange, not the fruit.
    ("CHO", "Milk Chocolate Orange"): "sugar, cocoa butter, whole milk powder, cocoa mass, orange oil, orange flakes ({2-4}%)",
    ("CHO", "Dark Chocolate Orange"): "cocoa mass ({50-60}%), sugar, cocoa butter, orange oil, orange flakes ({2-4}%)",
    ("PAN", "Cranberry & Orange Panettone"): "wheat flour, sugar, butter, egg yolk, candied orange peel ({5-9}%), dried cranberries ({4-8}%), yeast",
    ("PAN", "Lemon & Orange Panettone"): "wheat flour, sugar, butter, egg yolk, candied orange peel ({4-7}%), candied lemon peel ({3-5}%), yeast",
    ("PAN", "Cherry & Orange Christmas Pudding"): "vine fruit ({30-40}%), sugar, vegetable suet, wheat flour, glace cherries ({4-8}%), orange peel, egg",
    ("PAN", "Chocolate Panettone"): "wheat flour, sugar, butter, egg yolk, chocolate chips ({10-15}%), yeast",
    ("ORB", "Orange Shortbread"): "wheat flour, butter, sugar, orange peel ({1-3}%), orange oil",
    ("ORB", "Chocolate & Orange Cookies"): "wheat flour, sugar, butter, dark chocolate chips ({12-18}%), egg, orange oil",
    ("ORB", "Orange Cream Sandwich Biscuits"): "wheat flour, sugar, palm oil, butter, orange flavoring, emulsifier (soya lecithin)",
    ("HOT", "Orange Drinking Chocolate"): "sugar, cocoa powder ({18-25}%), skimmed milk powder, orange oil, natural flavoring, salt",
    ("HOT", "Classic Drinking Chocolate"): "sugar, cocoa powder ({18-25}%), skimmed milk powder, natural flavoring, salt",
    ("HOT", "Salted Caramel Hot Chocolate"): "sugar, cocoa powder ({15-20}%), skimmed milk powder, caramel pieces, sea salt, natural flavoring",
}  # fmt: skip


HEAD |= LUNCH_INGREDIENTS | COLD_DRINK_INGREDIENTS | BAKERY_CHILLED_INGREDIENTS
HEAD |= CUPBOARD_INGREDIENTS | SNACK_GAP_INGREDIENTS


def _split(text: str) -> list[str]:
    """Split on the commas outside brackets."""
    out, depth, cur = [], 0, ""
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return [*out, cur.strip()] if cur.strip() else out


def _draw(text: str, pid: str) -> str:
    """One ingredient with its marks resolved, from ``pid`` and the text alone."""
    key = zlib.crc32(f"{pid}:{text}".encode())
    if "|" in text:
        options = text.split("|")
        text = options[key % len(options)]
    return _MARK.sub(lambda m: str(int(m[1]) + key % (int(m[2]) - int(m[1]) + 1)), text)


def label_list(text: str, pid: str) -> list[str]:
    """The comma-separated list ``text`` with its marks drawn for product ``pid``."""
    return list(dict.fromkeys(_draw(i, pid) for i in _split(text)))


def ingredients(family: str, flavor: str, pid: str) -> list[str] | None:
    """A flavor's list for product ``pid``: its head then its family's tail, or ``None``
    when the family carries no list."""
    if family in NO_LIST:
        return None
    items = [*_split(HEAD[family, flavor]), *_split(TAIL.get(family, ""))]
    return list(dict.fromkeys(_draw(i, pid) for i in items))


def shared(lists: list[list[str]]) -> list[str]:
    """A product's list: the items every variant lists (the base recipe), in the first
    variant's order. Never longer than a variant's list, so never over 20."""
    return [i for i in lists[0] if all(i in lst for lst in lists[1:])]


_PERCENT = re.compile(r"\s*\(\d+(?:\.\d+)?%\)")


def facet_value(item: str) -> str:
    """The filterable form of one label ingredient: lower-case, the percentage dropped
    ("Roasted Peanuts (94%)" -> "roasted peanuts"), the last word singularised when it
    is a regular plural ("red peppers" -> "red pepper", "cherries" -> "cherry"). A word
    ending in ss, us, is or ses is left alone ("molasses", "hummus")."""
    text = _PERCENT.sub("", item).strip().lower()
    head, sep, last = text.rpartition(" ")
    if last.endswith("ies") and len(last) > 4:
        last = last[:-3] + "y"
    elif last.endswith("s") and not last.endswith(("ss", "us", "is", "ses")) and len(last) > 3:
        last = last[:-1]
    return head + sep + last


#: Base ingredient -> the label values (``facet_value`` forms, the ``facets.ingredients`` strings) it is the
#: head of (gen#295). The committed table behind ``facets.ingredient_base``: no heuristic. One number form:
#: the plural for a countable (peanuts, oranges), the mass noun otherwise (salt, sugar). A label value with
#: no row keeps its own value and is reported by :func:`unmapped`. Several forms of one ingredient read as
#: one: "orange peel" and "orange juice" are both oranges, "emulsifier (soya lecithin)" is soya.
_BASE_ROWS = """
almonds: almond; roasted almond; toasted almond; ground almond; flaked almond
brazil nuts: brazil nut
cashews: cashew nut; roasted cashew nut
hazelnuts: hazelnut; hazelnut paste; hazelnut praline; roasted hazelnut
peanuts: peanut; peanut paste; peanut piece; roasted peanut
walnuts: walnut
pecans: pecan; pecan nut
pine nuts: pine nut
coconut: coconut; coconut chip; coconut extract; coconut milk; coconut oil; coconut water; coconut water concentrate; desiccated coconut
oranges: orange peel; candied orange peel; orange flake; orange flavoring; orange juice; orange juice cell; orange juice from concentrate; orange oil; orange pulp; orange puree; seville orange; blood orange juice; orange zest; candied orange; mandarin orange; pressed orange; blood orange
lemons: candied lemon peel; freeze-dried lemon; lemon curd; lemon curd filling; lemon juice; lemon juice from concentrate; lemon oil; lemon peel; lemon powder; lemon zest; natural lemon flavoring; lemon extract; lemon
limes: kaffir lime peel; lime juice
lime leaves: lime leaf
honey: acacia honey; clover honey; heather honey; honey; honey granule; honeycomb piece; orange blossom honey; wildflower honey
maple syrup: maple syrup
cocoa: cocoa butter; cocoa mass; cocoa mass (70% cocoa solids); cocoa powder
chocolate: chocolate chip; dark chocolate chip; milk chocolate; milk chocolate chip; dark chocolate; white chocolate chip
milk: milk; whole milk; condensed skimmed milk; skimmed milk powder; whole milk powder; milk protein concentrate; pasteurised cows' milk; pasteurised semi-skimmed cows' milk; pasteurised skimmed cows' milk; pasteurised whole cows' milk; skimmed milk
cream: cream; double cream; pasteurised cream; cream powder; sour cream powder; sour cream
cheese: cheese; cheddar cheese; cheese powder; edam cheese; emmental cheese; mozzarella cheese; soft cheese; feta cheese; goat's cheese; halloumi cheese; hard cheese
butter: butter
whey: whey powder
lactose: lactose
lactase: lactase enzyme
yoghurt: yoghurt; live yoghurt culture; natural yoghurt
eggs: egg; egg white; egg yolk; pasteurised egg; pasteurised egg yolk; dried egg; boiled egg
wheat: wheat bran; wheat flour; wheat malt; wheat rusk; wholegrain wheat; wholemeal wheat flour; durum wheat semolina; cooked lasagne pasta (water, durum wheat semolina); cooked macaroni (water, durum wheat semolina); wheat protein; malted wheat bread (wheat flour, water, malted wheat flakes, yeast, salt); white bread (wheat flour, water, yeast, salt); breadcrumbs (wheat flour, water, yeast, salt); cooked couscous (durum wheat semolina, water); croutons (wheat flour, water, yeast, salt)
barley: barley malt; brown malt; chocolate malt; barley malt extract; barley malt vinegar; malted barley; malted barley flour; munich malt; caramalt; crystal malt; pale malt (barley); pilsner malt; pilsner malt (barley); roasted barley; pearl barley
beer: beer (water, barley malt)
oats: oat; oat bran; oat flour; rolled oat; wholegrain oat; gluten free oat; gluten free oat bran; gluten free rolled oat
rice: rice; rice flour; brown rice flour; cooked basmati rice; cooked brown rice; cooked jasmine rice; cooked long grain rice; puffed rice
maize: maize; maize flour; maize grit; maize starch; modified maize starch; popcorn kernel
sweetcorn: sweetcorn; sweetcorn kernel
rye: rye flour
buckwheat: buckwheat flake; buckwheat flour
spelt: spelt flake; wholemeal spelt flour
quinoa: cooked quinoa
soya: soya bean; soya flour; hulled soya bean; edamame soya bean; emulsifier (soya lecithin); soya protein
sunflower: emulsifier (sunflower lecithin)
sunflower seeds: sunflower seed
tomatoes: tomato; tomatoe; tomato juice; tomato puree; roasted tomatoe; sun-dried tomatoe; tomato paste
potatoes: potatoe; potato starch; new potatoe; potato
sweet potatoes: sweet potato
peppers: red pepper; jalapeno pepper
black pepper: black pepper; black peppercorn
paprika: paprika extract; smoked paprika; paprika
chillies: chilli; chilli extract; chilli powder; red chilli
sugar: sugar; icing sugar; caramelised sugar; sugar crystal; vanilla sugar; demerara sugar; brown sugar
glucose: dextrose; glucose syrup
syrup: golden syrup; sugar syrup
treacle: treacle
molasses: molasses
fudge: fudge piece
tapioca: tapioca starch
caramel: caramel color; caramel piece; caramel sauce; salted caramel piece; color (caramel); color (caramel e150d); salted caramel sauce
toffee: toffee piece
apples: apple juice; apple juice concentrate; apple juice from concentrate; apple puree; dried apple; apple; pressed apple
apricots: apricot puree; apricot
bananas: banana puree; dried banana
blackcurrants: blackcurrant juice; blackcurrant
blueberries: blueberry piece; blueberry juice; dried blueberry
cranberries: cranberry; dried cranberry
cherries: cherry juice; glace cherry; black cherry; cherry; morello cherry; cherry juice from concentrate; natural cherry flavoring
dates: date
gooseberries: gooseberry puree
grapes: concentrated grape juice; grape must
mangoes: mango; mango puree; dried mango
lychees: lychee juice
passion fruit: passion fruit juice
peaches: peache; peach puree
pears: pear juice; pear puree
pineapples: pineapple; pineapple juice; pineapple juice from concentrate; pineapple puree; dried pineapple
papayas: dried papaya
plums: plum puree; damson puree; damson
raspberries: raspberry; raspberry juice; raspberry puree; freeze-dried raspberry; dried raspberry; raspberry jam
strawberries: strawberry; strawberry jam; strawberry juice; strawberry piece; strawberry puree; dried strawberry; freeze-dried strawberry
raisins: raisin
vine fruit: vine fruit
rhubarb: rhubarb juice
fruit juice: fruit juice from concentrate; dried lemon juice; dried lime juice; mandarin juice
elderflower: elderflower cordial; elderflower extract
cornflower: cornflower petal
jasmine: jasmine petal
hibiscus: hibiscus extract
olives: olive extract; olive
aubergines: aubergine
broccoli: broccoli floret; broccoli
carrots: carrot; roasted carrot
chickpeas: chickpea; cooked chickpea; chickpea flour
courgettes: courgette
peas: garden pea; pea protein; pea
green beans: green bean
haricot beans: haricot bean
kidney beans: kidney bean
onions: onion; onion powder; caramelised onion; pickled onion; red onion
shallots: shallot
pumpkin seeds: pumpkin seed
poppy seeds: poppy seed
linseed: linseed
psyllium: psyllium husk
bamboo shoots: bamboo shoot
curry paste: green curry paste
mustard: mustard; mustard powder
herbs: herbs (parsley, thyme)
basil: basil
caraway: caraway
chives: chive
cinnamon: cinnamon
coriander: coriander; coriander seed; ground coriander
cumin: cumin
galangal: galangal
garlic: garlic
ginger: ginger; ginger extract; ginger root; ground ginger; stem ginger
nutmeg: nutmeg
oregano: oregano
parsley: parsley
turmeric: turmeric
spice: spice; spice extract
mint: mint; mint extract; natural mint flavoring
peppermint: peppermint leave; peppermint oil
spearmint: spearmint leave
vanilla: vanilla extract; vanilla piece; vanillin
bergamot: bergamot flavoring
rooibos: rooibo
lemon balm: lemon balm
lemon verbena: lemon verbena
lemongrass: lemongrass
liquorice: liquorice root
sarsaparilla: sarsaparilla extract
beef: beef; beef chuck; beef fat; beef fillet; beef flank; beef ribeye; beef rump; beef sirloin; beef skirt; beef t-bone
chicken: chicken breast; chicken thigh; cooked chicken; cooked chicken breast; chicken
pork: pork; pork belly
ham: cooked ham; ham
pepperoni: pepperoni
cod: cod
haddock: haddock
mackerel: mackerel
salmon: salmon; smoked salmon
sardines: sardine
tuna: yellowfin tuna; skipjack tuna; tuna
coffee: coffee extract; coffee oil; natural coffee aroma; dark roasted arabica coffee (brazil); dark roasted arabica coffee (colombia); dark roasted robusta coffee (vietnam); decaffeinated arabica coffee; decaffeinated robusta coffee; freeze-dried arabica coffee; freeze-dried robusta coffee; roasted arabica coffee (brazil); roasted arabica coffee (cauca); roasted arabica coffee (colombia); roasted arabica coffee (huila); roasted arabica coffee (narino); roasted arabica coffee (santander); roasted arabica coffee (tolima); roasted coffee (honduras); roasted coffee (peru); roasted coffee granule; roasted robusta coffee (vietnam); 100% arabica coffee
black tea: black tea (assam); black tea (ceylon); black tea (kenya); black tea (malawi); black tea (rwanda); black tea; black tea extract
green tea: green tea (gunpowder); green tea (sencha); green tea; green tea extract
hops: cascade hop; centennial hop; citra hop; english hop; fuggle hop; goldings hop; hop; hop extract; hop pellet; mosaic hop; saaz hop
water: water; spring water; carbonated water; carbonated mineral water; carbonated spring water; natural mineral water
salt: salt; sea salt
yeast: yeast; yeast extract
sourdough: sourdough culture
the mother: the mother
starter culture: starter culture; lactic culture
koji: koji
rennet: vegetable rennet
suet: vegetable suet
vinegar: cider vinegar; unfiltered cider vinegar; spirit vinegar; white wine vinegar; white wine vinegar powder; wine vinegar; malt vinegar; vinegar; red wine vinegar
wine: wine flavoring; red wine; red wine powder
cola: cola flavoring
smoke: oak smoke; smoke flavoring
natural flavoring: natural flavoring
natural cloudiness: natural cloudiness
palm oil: palm oil
olive oil: olive oil
rapeseed oil: rapeseed oil
sunflower oil: sunflower oil
vegetable oil: vegetable oil
dairy free topping: dairy free topping (coconut oil, potato starch)
citric acid: acid (citric acid); acidity regulator (citric acid); citric acid
acetic acid: acidity regulator (acetic acid)
dipotassium phosphate: acidity regulator (dipotassium phosphate)
sodium citrate: acidity regulator (sodium citrate)
sodium diacetate: acidity regulator (sodium diacetate)
ascorbic acid: antioxidant (ascorbic acid); ascorbic acid
rosemary: antioxidant (rosemary extract); rosemary
sodium ascorbate: antioxidant (sodium ascorbate)
annatto: color (annatto)
anthocyanins: color (anthocyanins)
carotenes: color (carotenes)
mono- and diglycerides of fatty acids: emulsifier (mono- and diglycerides of fatty acids)
calcium chloride: firming agent (calcium chloride)
pectin: gelling agent (pectin); stabiliser (pectin)
gellan gum: stabiliser (gellan gum)
guar gum: guar gum; stabiliser (guar gum)
locust bean gum: stabiliser (locust bean gum)
sodium triphosphate: stabiliser (sodium triphosphate)
xanthan gum: xanthan gum
gelatine: gelatine
beeswax: glazing agent (beeswax)
calcium propionate: preservative (calcium propionate)
potassium sorbate: preservative (potassium sorbate)
sodium nitrite: preservative (sodium nitrite)
sodium bicarbonate: raising agent (sodium bicarbonate); sodium bicarbonate
diphosphates: raising agents (diphosphates, sodium carbonates)
sodium carbonates: raising agents (sodium carbonates)
malic acid: malic acid
lactic acid: lactic acid
phosphoric acid: phosphoric acid
penicillium roqueforti: penicillium roqueforti
vitamins: vitamins (b12, d2); vitamins (niacin, b6, folic acid)
vitamin a: vitamin a
vitamin c: vitamin c
vitamin d: vitamin d; vitamin d3
niacin: niacin
lavender: lavender bud; lavender essential oil; lavender flower; lavender oil
lentils: lentil; red lentil
shea: shea butter
soy wax: soy wax
sultanas: sultana
riboflavin: riboflavin
thiamin: thiamin
iron: iron
magnesium: magnesium
potassium: potassium
bicarbonate: bicarbonate
calcium: calcium; calcium carbonate
caffeine: caffeine
aspartame: sweeteners (aspartame, acesulfame k)
sucralose: sweeteners (sucralose, acesulfame k)
acidity regulator: acidity regulator
goose fat: goose fat
leeks: leek
beetroot: beetroot juice; beetroot
gherkins: gherkin
nigella seeds: nigella seed
squid ink: squid ink
whisky: whisky
milk powder: milk powder
tahini: tahini
vegetable stock: vegetable stock
yogurt: yogurt
artichokes: artichoke
avocados: avocado
bacon: bacon
black beans: black bean
squash: butternut squash
celery: celery
pasta: cooked pasta (water, durum wheat semolina); cooked pasta (durum wheat semolina, water)
turkey: cooked turkey breast
cress: cress
cucumbers: cucumber
dill: dill
eggplants: eggplant
chilli: green chilli
horseradish: horseradish
lettuce: lettuce
mayonnaise: mayonnaise (rapeseed oil, water, egg yolk, white wine vinegar)
mushrooms: mushroom
prawns: prawn
rocket: rocket
sesame: sesame seed paste; sesame seed
spinach: spinach
thyme: thyme
pepper: white pepper
kombucha culture: live kombucha culture
taurine: taurine
watermelons: watermelon juice
lamb: lamb
carrageenan: stabiliser (carrageenan)
cabbages: white cabbage
sage: sage
"""


def _rows() -> dict[str, str]:
    out: dict[str, str] = {}
    extra = CUPBOARD_BASE_ROWS.rstrip() + SNACK_GAP_BASE_ROWS.rstrip()
    for line in f"{_BASE_ROWS.strip()}{extra}".splitlines():
        base, _, labels = line.partition(": ")
        for label in labels.split("; "):
            if out.get(label, base) != base:
                raise ValueError(f"label {label!r} has two base rows ({out[label]!r}, {base!r})")
            out[label] = base
    return out


BASE: dict[str, str] = _rows()


def base_value(item: str) -> str:
    """The base ingredient of one label row (its raw text or its ``facet_value`` form): its row in
    :data:`BASE`, else its own filterable value."""
    value = facet_value(item)
    return BASE.get(value, value)


def unmapped(values) -> list[str]:  # noqa: ANN001
    """The label values with no row in :data:`BASE`, sorted: the build reports them."""
    return sorted(set(values) - set(BASE))


#: The allergen a ``contains`` / ``may_contain`` value names -> its canonical facet value
#: (gen#294). The same value ``facets.ingredient_base`` holds for that ingredient (``peanuts``,
#: ``milk``, ``eggs``, ``soya``). Singular and plural spellings are the vocabulary's job, not
#: the data's (elastic/prism#12043).
ALLERGEN_BASE: dict[str, str] = {
    "Peanuts": "peanuts", "Tree Nuts": "tree nuts", "Milk": "milk", "Gluten": "gluten",
    "Soy": "soya", "Egg": "eggs", "Fish": "fish",
}

#: Allergens that name a group of ingredients (almonds, hazelnuts ...; wheat, barley, rye, oats;
#: salmon, tuna ...), so no single base ingredient is theirs: their own value, in the same
#: lower-case form, and the only values of ``facets.contains`` the base table has no row for.
#: ``nuts`` groups both nut allergens (#909).
ALLERGEN_GROUPS: frozenset[str] = frozenset({"tree nuts", "gluten", "fish", "nuts"})

#: The allergen and ingredient value a row with any nut also holds (#909): "any product that has
#: peanuts, also has an allergen that is nuts" (the maintainer, 2026-11-08,
#: elastic/prism-retail-and-industrial-old#832), so a "without nuts" filter has a value to read.
NUTS = "nuts"
#: The ``contains`` / ``may_contain`` values that are a nut.
NUT_ALLERGENS: frozenset[str] = frozenset({"peanuts", "tree nuts"})
#: The ``ingredient_base`` values that are a nut: peanuts and the tree-nut rows of :data:`BASE`.
NUT_BASES: frozenset[str] = frozenset(
    {"peanuts", "almonds", "brazil nuts", "cashews", "hazelnuts", "walnuts", "pecans",
     "pine nuts"}
)


def with_nuts(values: list[str], nuts: frozenset[str]) -> list[str]:
    """``values`` with :data:`NUTS` last when one of them is in ``nuts`` (#909)."""
    return [*values, NUTS] if nuts & set(values) and NUTS not in values else values


def allergen_value(allergen: str) -> str:
    """The canonical facet value of one allergen name (``Soy`` -> ``soya``)."""
    return ALLERGEN_BASE[allergen]
