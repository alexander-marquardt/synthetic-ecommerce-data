"""Syrup, noodles, baking decorations, creamer, barbecue sauce, ready-made pastry, olives and filled
pasta (gen#1517, slice 4, the cupboard half).

The last group of the gaps against Open Food Facts, which gave the list of kinds and how common
each is, and nothing else: every name, recipe and description here is written fresh. Each family
states its product count (``styles``), so adding it moves no other family's styles.
"""

# ruff: noqa: E501 -- one flavor and its recipe read better on one line than wrapped (data only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.grocery_model import F, Family

_FD = "Food & Drink"
_CUPBOARD = (_FD, "Food Cupboard")
#: The brands of the cupboard, dairy and ready meal families (``grocery_families._CUP``, ``_DAIRY``
#: and ``_MEAL``), so the 50K tier's brands join by the same tuples (``TIER_BRANDS``).
_CUP = ("Pantry Mill", "Olivar Grove", "Copper Hill Preserves", "Hearth & Table")
_DAIRY = ("Meadowgate Dairy", "Mossgill Dairy", "Pantry Mill")
_MEAL = ("Barrowby Kitchen", "Hearth & Table", "Pantry Mill")

CUPBOARD_FAMILIES: tuple[Family, ...] = (
    Family("SYR", (*_CUPBOARD, "Syrups"), "{line} {flavor}", "Syrup", "syrup_bottle", "Syrup", "ambient", "DE", 2.6,
           ("250ml", "500ml", "750ml"),
           (F("Maple & Vanilla Syrup", "#b8622a"), F("Golden Pancake Syrup", "#d99a2a"),
            F("Agave & Ginger Syrup", "#c8a040"), F("Date & Cinnamon Syrup", "#7a4428"),
            F("Chocolate Syrup", "#5a3020"), F("Salted Caramel Syrup", "#c07a30"),
            F("Hazelnut Coffee Syrup", "#8a6038", "T"), F("Strawberry Dessert Syrup", "#c8344a")),
           _CUP, 0.0, depth=True, styles=24,
           decoys=(("maple syrup", "Maple Landing", "Chocolate Syrup"),
                   ("agave syrup", "Agave Steps", "Salted Caramel Syrup"))),
    Family("NDL", (*_CUPBOARD, "Noodles"), "{line} {flavor}", "Noodles", "noodle_pack", "Noodles", "ambient", "AB", 1.3,
           ("200g", "300g", "400g"),
           (F("Medium Egg Noodles", "#d9a02e", "GE"), F("Fine Egg Noodles", "#c8502e", "GE"),
            F("Flat Rice Noodles", "#3f8a6a"), F("Brown Rice Noodles", "#8a5a34"),
            F("Udon Noodles", "#3a6a9a", "G"), F("Soba Noodles", "#6a4a5a", "G"),
            F("Ramen Noodles", "#b82e2a", "G"), F("Glass Noodles", "#4a9aa8")),
           _CUP, 0.0, depth=True, styles=24,
           decoys=(("rice noodles", "Rice Harbor", "Udon Noodles"),
                   ("soba noodles", "Soba Lantern", "Medium Egg Noodles"))),
    Family("DEC", (*_CUPBOARD, "Baking Decorations"), "{line} {flavor}", "Baking Decorations", "sprinkle_jar", "Sprinkles", "ambient", "E", 1.7,
           ("60g", "120g", "180g"),
           (F("Rainbow Sprinkles", "#d9487a"), F("Chocolate Sprinkles", "#6a3a22", "MS"),
            F("Pastel Sugar Pearls", "#8a7ac0"), F("Sugar Stars", "#d9a82e"),
            F("Sugar Hearts", "#c8304a"), F("Sugar Snowflakes", "#4a8ac0"),
            # Gelatine comes from an animal: neither vegan nor vegetarian.
            F("Mini Marshmallows", "#e07a9a", "x"), F("White Chocolate Curls", "#a8845a", "MS")),
           _CUP, 0.0, depth=True, styles=24,
           decoys=(("pastel sprinkles", "Pastel Landing", "Rainbow Sprinkles"),
                   ("rainbow sprinkles", "Rainbow Ridge", "Chocolate Sprinkles"))),
    Family("CRR", (_FD, "Dairy & Alternatives", "Creamer"), "{line} {flavor}", "Creamer", "creamer_bottle", "Creamer", "chilled", "CD", 1.9,
           ("250ml", "500ml", "750ml"),
           (F("Original Dairy Creamer", "#3f6fb0", "M"), F("Vanilla Creamer", "#d9a83a", "M"),
            F("Caramel Creamer", "#c07a2e", "M"), F("Hazelnut Creamer", "#8a5a3a", "MT"),
            F("Mocha Creamer", "#5a3426", "M"), F("Oat Creamer", "#b89a5a", "G"),
            F("Almond Creamer", "#a8744a", "T"), F("Coconut Creamer", "#3a9a8a")),
           _DAIRY, 0.0, depth=True, styles=24,
           decoys=(("mocha creamer", "Mocha Veranda", "Oat Creamer"),
                   ("hazelnut creamer", "Hazelnut Hollow", "Coconut Creamer"))),
    Family("BBQ", (*_CUPBOARD, "Sauces & Condiments", "Barbecue Sauce"), "{line} {flavor}", "Barbecue Sauce", "barbecue_bottle", "Barbecue", "ambient", "CD", 1.9,
           ("250ml", "500ml", "750ml"),
           (F("Original Barbecue Sauce", "#a82e22"), F("Hickory Smoked Barbecue Sauce", "#4a3a34"),
            F("Honey Barbecue Sauce", "#d9982e", "h"), F("Hot Chipotle Barbecue Sauce", "#c8401e"),
            F("Maple Barbecue Sauce", "#a8602a"), F("Apple & Molasses Barbecue Sauce", "#6a8a3a"),
            F("Sweet Mustard Barbecue Sauce", "#c8a82a"), F("Korean Style Barbecue Sauce", "#7a2a4a", "GS")),
           _CUP, 0.0, depth=True, styles=24,
           decoys=(("mustard barbecue sauce", "Mustard Thicket", "Original Barbecue Sauce"),
                   ("hickory barbecue sauce", "Hickory Yard", "Hot Chipotle Barbecue Sauce"))),
    Family("RMP", (_FD, "Chilled", "Ready-Made Pastry"), "{line} {flavor}", "Ready-Made Pastry", "pastry_roll", "Pastry", "chilled", "DE", 1.6,
           ("320g", "375g", "500g"),
           (F("Puff Pastry", "#3f7ab0", "G"), F("All Butter Puff Pastry", "#d9a82e", "GM"),
            F("Shortcrust Pastry", "#5a8a4a", "G"), F("Sweet Shortcrust Pastry", "#c85a7a", "GM"),
            F("Filo Pastry", "#3a9a9a", "G"), F("Wholemeal Shortcrust Pastry", "#8a5a34", "G"),
            F("Chocolate Shortcrust Pastry", "#5a3426", "GM"), F("Gluten Free Puff Pastry", "#7a5aa0")),
           _MEAL, 0.0, depth=True, styles=24,
           decoys=(("filo pastry", "Filo Yard", "Shortcrust Pastry"),
                   ("wholemeal pastry", "Wholemeal Court", "Puff Pastry"))),
    Family("OLV", (*_CUPBOARD, "Olives"), "{line} {flavor}", "Olives", "olive_jar", "Olives", "ambient", "BC", 2.1,
           ("160g", "340g", "550g"),
           (F("Pitted Green Olives", "#6a8a2e"), F("Pitted Black Olives", "#4a3a4a"),
            F("Kalamata Olives", "#6a2a4a"), F("Pimento Stuffed Olives", "#c8382a"),
            F("Garlic Stuffed Olives", "#8a9a4a"), F("Lemon & Herb Olives", "#c8a82a"),
            F("Almond Stuffed Olives", "#a8703a", "T"), F("Anchovy Stuffed Olives", "#3a6a9a", "Fx")),
           _CUP, 0.0, depth=True, styles=24,
           decoys=(("kalamata olives", "Kalamata Gate", "Pitted Green Olives"),
                   ("pimento olives", "Pimento Terrace", "Pitted Black Olives"))),
    Family("FPA", (_FD, "Chilled", "Filled Pasta"), "{line} {flavor}", "Filled Pasta", "filled_pasta_tray", "Filled Pasta", "chilled", "BC", 2.4,
           ("250g", "300g", "600g"),
           (F("Spinach & Ricotta Tortellini", "#4a8a3e", "ME"), F("Four Cheese Ravioli", "#d9a02e", "ME"),
            F("Mushroom Ravioli", "#7a6248", "ME"), F("Beef Ragu Tortellini", "#a8302a", "Ex"),
            F("Chicken & Basil Tortellini", "#3f8a7a", "MEx"), F("Tomato & Mozzarella Ravioli", "#d0482e", "ME"),
            F("Butternut Squash & Sage Ravioli", "#d9822a"), F("Salmon & Dill Ravioli", "#e0806a", "FMEx")),
           _MEAL, 0.0, base="G", depth=True, styles=24,
           decoys=(("squash ravioli", "Squash Manor", "Four Cheese Ravioli"),
                   ("spinach tortellini", "Spinach Steps", "Beef Ragu Tortellini"))),
)  # fmt: skip

#: The words a pack prints: each keeps what sets its flavor apart (the last words of the name alone
#: would print "Syrup" on every syrup, gen#1659).
CUPBOARD_LABELS: dict[tuple[str, str], str] = {
    ("SYR", "Maple & Vanilla Syrup"): "Maple & Vanilla Syrup",
    ("SYR", "Golden Pancake Syrup"): "Pancake Syrup",
    ("SYR", "Agave & Ginger Syrup"): "Agave & Ginger Syrup",
    ("SYR", "Date & Cinnamon Syrup"): "Date & Cinnamon Syrup",
    ("SYR", "Chocolate Syrup"): "Chocolate Syrup",
    ("SYR", "Salted Caramel Syrup"): "Salted Caramel Syrup",
    ("SYR", "Hazelnut Coffee Syrup"): "Hazelnut Syrup",
    ("SYR", "Strawberry Dessert Syrup"): "Strawberry Syrup",
    ("NDL", "Medium Egg Noodles"): "Medium Egg Noodles",
    ("NDL", "Fine Egg Noodles"): "Fine Egg Noodles",
    ("NDL", "Flat Rice Noodles"): "Flat Rice Noodles",
    ("NDL", "Brown Rice Noodles"): "Brown Rice Noodles",
    ("NDL", "Udon Noodles"): "Udon Noodles",
    ("NDL", "Soba Noodles"): "Soba Noodles",
    ("NDL", "Ramen Noodles"): "Ramen Noodles",
    ("NDL", "Glass Noodles"): "Glass Noodles",
    ("DEC", "Rainbow Sprinkles"): "Rainbow Sprinkles",
    ("DEC", "Chocolate Sprinkles"): "Chocolate Sprinkles",
    ("DEC", "Pastel Sugar Pearls"): "Sugar Pearls",
    ("DEC", "Sugar Stars"): "Sugar Stars",
    ("DEC", "Sugar Hearts"): "Sugar Hearts",
    ("DEC", "Sugar Snowflakes"): "Sugar Snowflakes",
    ("DEC", "Mini Marshmallows"): "Mini Marshmallows",
    ("DEC", "White Chocolate Curls"): "White Chocolate Curls",
    ("CRR", "Original Dairy Creamer"): "Original Creamer",
    ("CRR", "Vanilla Creamer"): "Vanilla Creamer",
    ("CRR", "Caramel Creamer"): "Caramel Creamer",
    ("CRR", "Hazelnut Creamer"): "Hazelnut Creamer",
    ("CRR", "Mocha Creamer"): "Mocha Creamer",
    ("CRR", "Oat Creamer"): "Oat Creamer",
    ("CRR", "Almond Creamer"): "Almond Creamer",
    ("CRR", "Coconut Creamer"): "Coconut Creamer",
    ("BBQ", "Original Barbecue Sauce"): "Original Barbecue Sauce",
    ("BBQ", "Hickory Smoked Barbecue Sauce"): "Hickory Barbecue Sauce",
    ("BBQ", "Honey Barbecue Sauce"): "Honey Barbecue Sauce",
    ("BBQ", "Hot Chipotle Barbecue Sauce"): "Chipotle Barbecue Sauce",
    ("BBQ", "Maple Barbecue Sauce"): "Maple Barbecue Sauce",
    ("BBQ", "Apple & Molasses Barbecue Sauce"): "Apple Barbecue Sauce",
    ("BBQ", "Sweet Mustard Barbecue Sauce"): "Mustard Barbecue Sauce",
    ("BBQ", "Korean Style Barbecue Sauce"): "Korean Barbecue Sauce",
    ("RMP", "Puff Pastry"): "Puff Pastry",
    ("RMP", "All Butter Puff Pastry"): "All Butter Puff Pastry",
    ("RMP", "Shortcrust Pastry"): "Shortcrust Pastry",
    ("RMP", "Sweet Shortcrust Pastry"): "Sweet Shortcrust Pastry",
    ("RMP", "Filo Pastry"): "Filo Pastry",
    ("RMP", "Wholemeal Shortcrust Pastry"): "Wholemeal Pastry",
    ("RMP", "Chocolate Shortcrust Pastry"): "Chocolate Pastry",
    ("RMP", "Gluten Free Puff Pastry"): "Gluten Free Puff Pastry",
    ("OLV", "Pitted Green Olives"): "Green Olives",
    ("OLV", "Pitted Black Olives"): "Black Olives",
    ("OLV", "Kalamata Olives"): "Kalamata Olives",
    ("OLV", "Pimento Stuffed Olives"): "Pimento Olives",
    ("OLV", "Garlic Stuffed Olives"): "Garlic Olives",
    ("OLV", "Lemon & Herb Olives"): "Lemon & Herb Olives",
    ("OLV", "Almond Stuffed Olives"): "Almond Olives",
    ("OLV", "Anchovy Stuffed Olives"): "Anchovy Olives",
    ("FPA", "Spinach & Ricotta Tortellini"): "Spinach & Ricotta Tortellini",
    ("FPA", "Four Cheese Ravioli"): "Four Cheese Ravioli",
    ("FPA", "Mushroom Ravioli"): "Mushroom Ravioli",
    ("FPA", "Beef Ragu Tortellini"): "Beef Ragu Tortellini",
    ("FPA", "Chicken & Basil Tortellini"): "Chicken & Basil Tortellini",
    ("FPA", "Tomato & Mozzarella Ravioli"): "Mozzarella Ravioli",
    ("FPA", "Butternut Squash & Sage Ravioli"): "Squash & Sage Ravioli",
    ("FPA", "Salmon & Dill Ravioli"): "Salmon & Dill Ravioli",
}

_COFFEE_SYRUP = "sugar, water"
_RICE = "tapioca starch, water, salt, rapeseed oil"
_BBQ = "sugar, water, spirit vinegar"
_BBQ_END = "modified maize starch, salt, smoke flavoring"
_BRINE = "water, salt, acidity regulator (citric acid), antioxidant (ascorbic acid)"
_FAT = "palm oil, rapeseed oil"
_PASTA = "durum wheat semolina, pasteurised egg ({8-12}%)"
_COLORS = "color (anthocyanins), color (carotenes)"

#: Each flavor's own recipe, in the form of ``grocery_ingredients.HEAD``.
CUPBOARD_INGREDIENTS: dict[tuple[str, str], str] = {
    ("SYR", "Maple & Vanilla Syrup"): "maple syrup ({70-80}%), sugar, water, vanilla extract, sea salt",
    ("SYR", "Golden Pancake Syrup"): "sugar syrup, glucose syrup, water, molasses, sea salt",
    ("SYR", "Agave & Ginger Syrup"): "agave syrup ({80-88}%), water, ginger extract, lemon juice, citric acid",
    ("SYR", "Date & Cinnamon Syrup"): "dates ({62-70}%), water, lemon juice, cinnamon, sea salt",
    ("SYR", "Chocolate Syrup"): "sugar, water, cocoa powder ({10-14}%), glucose syrup, vanilla extract, salt",
    ("SYR", "Salted Caramel Syrup"): f"{_COFFEE_SYRUP}, caramelised sugar ({{12-16}}%), sea salt, natural flavoring",
    ("SYR", "Hazelnut Coffee Syrup"): f"{_COFFEE_SYRUP}, hazelnut extract ({{1-2}}%), caramelised sugar, citric acid",
    ("SYR", "Strawberry Dessert Syrup"): "sugar, strawberry puree ({25-32}%), water, glucose syrup, citric acid",
    ("NDL", "Medium Egg Noodles"): "wheat flour, water, dried egg ({4-6}%), salt, turmeric",
    ("NDL", "Fine Egg Noodles"): "wheat flour, water, dried egg ({5-7}%), salt, turmeric",
    ("NDL", "Flat Rice Noodles"): f"rice flour ({{80-88}}%), {_RICE}",
    ("NDL", "Brown Rice Noodles"): f"brown rice flour ({{82-90}}%), {_RICE}",
    ("NDL", "Udon Noodles"): "wheat flour, water, tapioca starch, salt, rapeseed oil",
    ("NDL", "Soba Noodles"): "wheat flour, buckwheat flour ({28-34}%), water, tapioca starch, salt",
    ("NDL", "Ramen Noodles"): "wheat flour, water, salt, raising agents (sodium carbonates), turmeric",
    ("NDL", "Glass Noodles"): "mung bean starch ({60-68}%), pea starch, potato starch, water, salt",
    ("DEC", "Rainbow Sprinkles"): f"sugar, maize starch, sunflower oil, {_COLORS}, glazing agent (carnauba wax)",
    ("DEC", "Chocolate Sprinkles"): "sugar, cocoa mass, cocoa powder ({12-16}%), cocoa butter, whole milk powder, emulsifier (soya lecithin)",
    ("DEC", "Pastel Sugar Pearls"): f"sugar, rice flour, glucose syrup, {_COLORS}, glazing agent (carnauba wax)",
    ("DEC", "Sugar Stars"): "sugar, maize starch, rice flour, sunflower oil, color (carotenes)",
    ("DEC", "Sugar Hearts"): "sugar, maize starch, rice flour, sunflower oil, color (anthocyanins)",
    ("DEC", "Sugar Snowflakes"): "sugar, maize starch, rice flour, glucose syrup, sunflower oil",
    ("DEC", "Mini Marshmallows"): "glucose syrup, sugar, water, gelatine, maize starch, color (anthocyanins)",
    ("DEC", "White Chocolate Curls"): "sugar, cocoa butter, whole milk powder ({20-24}%), emulsifier (soya lecithin), vanilla extract",
    ("CRR", "Original Dairy Creamer"): "whole milk, cream ({18-24}%), sugar, stabiliser (gellan gum), salt",
    ("CRR", "Vanilla Creamer"): "whole milk, cream ({16-20}%), sugar, vanilla extract, stabiliser (gellan gum)",
    ("CRR", "Caramel Creamer"): "whole milk, cream ({16-20}%), sugar, caramelised sugar, stabiliser (gellan gum), salt",
    ("CRR", "Hazelnut Creamer"): "whole milk, cream ({16-20}%), sugar, hazelnut extract, stabiliser (gellan gum)",
    ("CRR", "Mocha Creamer"): "whole milk, cream ({14-18}%), sugar, cocoa powder, coffee extract, stabiliser (gellan gum)",
    ("CRR", "Oat Creamer"): "water, oats ({10-13}%), rapeseed oil, sugar, sea salt, stabiliser (gellan gum)",
    ("CRR", "Almond Creamer"): "water, ground almonds ({5-8}%), rapeseed oil, sugar, sea salt, stabiliser (gellan gum)",
    ("CRR", "Coconut Creamer"): "water, coconut milk ({24-30}%), sugar, tapioca starch, sea salt, stabiliser (guar gum)",
    ("BBQ", "Original Barbecue Sauce"): f"tomato puree ({{28-34}}%), {_BBQ}, molasses, onion powder, paprika, {_BBQ_END}",
    ("BBQ", "Hickory Smoked Barbecue Sauce"): f"tomato puree ({{26-32}}%), {_BBQ}, smoked paprika, garlic, black pepper, {_BBQ_END}",
    ("BBQ", "Honey Barbecue Sauce"): f"tomato puree ({{24-30}}%), {_BBQ}, honey ({{8-12}}%), onion powder, garlic, {_BBQ_END}",
    ("BBQ", "Hot Chipotle Barbecue Sauce"): f"tomato puree ({{26-32}}%), {_BBQ}, chipotle chilli ({{2-4}}%), garlic, cumin, {_BBQ_END}",
    ("BBQ", "Maple Barbecue Sauce"): f"tomato puree ({{24-30}}%), {_BBQ}, maple syrup ({{6-10}}%), smoked paprika, {_BBQ_END}",
    ("BBQ", "Apple & Molasses Barbecue Sauce"): f"tomato puree ({{20-26}}%), apple puree ({{14-18}}%), {_BBQ}, molasses ({{6-9}}%), {_BBQ_END}",
    ("BBQ", "Sweet Mustard Barbecue Sauce"): f"mustard ({{24-30}}%), {_BBQ}, turmeric, paprika, {_BBQ_END}",
    ("BBQ", "Korean Style Barbecue Sauce"): "soya sauce (water, soya beans, wheat, salt) ({26-32}%), sugar, water, pear puree, garlic, ginger, red chilli, modified maize starch",
    ("RMP", "Puff Pastry"): f"wheat flour, water, {_FAT}, salt, lemon juice",
    ("RMP", "All Butter Puff Pastry"): "wheat flour, butter ({30-34}%), water, salt, lemon juice",
    ("RMP", "Shortcrust Pastry"): f"wheat flour, {_FAT}, water, salt",
    ("RMP", "Sweet Shortcrust Pastry"): "wheat flour, butter ({22-26}%), sugar, water, salt",
    ("RMP", "Filo Pastry"): "wheat flour, water, sunflower oil, maize starch, salt",
    ("RMP", "Wholemeal Shortcrust Pastry"): f"wholemeal wheat flour, {_FAT}, water, salt",
    ("RMP", "Chocolate Shortcrust Pastry"): "wheat flour, butter ({20-24}%), sugar, cocoa powder ({6-9}%), water, salt",
    ("RMP", "Gluten Free Puff Pastry"): f"rice flour, maize starch, {_FAT}, water, psyllium husk, xanthan gum, salt",
    ("OLV", "Pitted Green Olives"): f"green olives, {_BRINE}",
    ("OLV", "Pitted Black Olives"): f"black olives, {_BRINE}",
    ("OLV", "Kalamata Olives"): "kalamata olives, water, red wine vinegar, olive oil ({2-4}%), salt",
    ("OLV", "Pimento Stuffed Olives"): f"green olives, pimento paste ({{6-9}}%), {_BRINE}",
    ("OLV", "Garlic Stuffed Olives"): f"green olives, garlic ({{6-9}}%), {_BRINE}",
    ("OLV", "Lemon & Herb Olives"): "green olives, water, lemon peel ({2-4}%), olive oil, oregano, thyme, salt",
    ("OLV", "Almond Stuffed Olives"): f"green olives, almonds ({{7-10}}%), {_BRINE}",
    ("OLV", "Anchovy Stuffed Olives"): f"green olives, anchovy paste ({{5-8}}%), {_BRINE}",
    ("FPA", "Spinach & Ricotta Tortellini"): f"{_PASTA}, ricotta cheese ({{18-22}}%), spinach ({{10-14}}%), water, nutmeg, salt",
    ("FPA", "Four Cheese Ravioli"): f"{_PASTA}, ricotta cheese ({{14-18}}%), mozzarella cheese, emmental cheese, hard cheese, water, salt",
    ("FPA", "Mushroom Ravioli"): f"{_PASTA}, mushroom ({{18-24}}%), ricotta cheese, water, garlic, thyme, salt",
    ("FPA", "Beef Ragu Tortellini"): f"{_PASTA}, beef ({{18-22}}%), tomato puree, water, onion, carrot, salt",
    ("FPA", "Chicken & Basil Tortellini"): f"{_PASTA}, cooked chicken ({{16-20}}%), ricotta cheese, water, basil ({{2-3}}%), salt",
    ("FPA", "Tomato & Mozzarella Ravioli"): f"{_PASTA}, tomato puree, mozzarella cheese ({{14-18}}%), water, basil, salt",
    ("FPA", "Butternut Squash & Sage Ravioli"): "durum wheat semolina, water, butternut squash ({24-30}%), potato, rapeseed oil, sage, salt",
    ("FPA", "Salmon & Dill Ravioli"): f"{_PASTA}, salmon ({{14-18}}%), ricotta cheese, water, dill, lemon juice, salt",
}  # fmt: skip

#: Base-ingredient rows of the label ingredients only these kinds list (``grocery_ingredients.BASE``).
CUPBOARD_BASE_ROWS = """
agave: agave syrup
hazelnuts: hazelnut extract
mung beans: mung bean starch
peas: pea starch
carnauba wax: glazing agent (carnauba wax)
chillies: chipotle chilli
soya: soya sauce (water, soya beans, wheat, salt)
olives: green olive; black olive; kalamata olive
peppers: pimento paste
anchovies: anchovy paste
cheese: ricotta cheese; hard cheese
sage: sage
"""

#: The intro sentence of each kind (``grocery_rows.INTRO``).
CUPBOARD_INTRO = {
    "Syrup": "{name}, thick and glossy, to pour over pancakes, porridge or a scoop of ice cream.",
    "Noodles": "{name}, done in minutes for a stir-fry, a broth or a cold salad.",
    "Baking Decorations": "{name}, a last flourish for cupcakes, biscuits and birthday cakes.",
    "Creamer": "{name}, a smooth splash for the first coffee of the day.",
    "Barbecue Sauce": "{name}, sticky enough to glaze ribs and bold enough to dip fries in.",
    "Ready-Made Pastry": "{name}, rolled and ready for pies, tarts and weekend bakes.",
    "Olives": "{name}, plump and briny, for a sharing board, a salad or a pizza.",
    "Filled Pasta": "{name}, folded around a generous filling and cooked in a few minutes.",
}

#: The storage sentence of a kind kept in the cupboard: the store's own one stands in Open Food Facts.
CUPBOARD_STORAGE = {
    "Syrup": "Stand the bottle in a dark cupboard and wipe its neck after each pour.",
    "Noodles": "Leave the pack in the cupboard and fold it shut between suppers.",
    "Baking Decorations": "Leave the jar in the baking cupboard with its lid twisted tight.",
    "Barbecue Sauce": "Stand the bottle in the cupboard, then move it to the fridge door once it is open.",
    "Olives": "Leave the jar in the cupboard, then move it to the fridge once its lid has popped.",
}

#: The kinds whose titles may end on an ingredient or a claim (``food_title_words``).
CUPBOARD_SWEET = frozenset({"Baking Decorations", "Creamer", "Ready-Made Pastry", "Syrup"})
CUPBOARD_SAVORY = frozenset({"Barbecue Sauce", "Filled Pasta", "Noodles", "Olives"})

#: The style words a model of each kind may carry (``line_grammar_families.pantry.STYLES``).
CUPBOARD_STYLES = {
    "Syrup": (
        "Slow Simmered", "Pouring Style", "Breakfast", "Small Batch", "Barista Style", "Velvety",
        "Squeezy",
    ),
    "Noodles": (
        "Quick Cook", "Street Style", "Restaurant Style", "Wok Ready", "Slow Dried", "Springy",
        "Traditional",
    ),
    "Baking Decorations": (
        "Birthday", "Home Baking", "Celebration", "Cake Making", "Weekend Baking", "Cookie Making",
        "Old Fashioned",
    ),
    "Creamer": (
        "Barista Style", "Silky", "Velvety", "Rich & Creamy", "Smooth & Creamy", "Cafe Style",
        "Pouring Style",
    ),
    "Barbecue Sauce": (
        "Slow Cooked", "Sticky", "Pitmaster Style", "Squeezy", "Bold", "Family Recipe",
        "Small Batch",
    ),
    "Ready-Made Pastry": (
        "Ready Rolled", "Hand Folded", "Flaky", "Patisserie Style", "Home Baking",
        "Weekend Baking", "Pie Making",
    ),
    "Olives": (
        "Hand Picked", "Slow Brined", "Grove Picked", "Tapas Style", "Market Selected", "Sharing",
        "Traditional",
    ),
    "Filled Pasta": (
        "Hand Folded", "Trattoria Style", "Italian Style", "Freshly Made", "Hand Rolled",
        "Quick Cook", "Hand Crimped",
    ),
}  # fmt: skip
