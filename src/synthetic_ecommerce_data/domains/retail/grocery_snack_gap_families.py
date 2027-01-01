"""Crackers, tortilla chips, dried fruit, jerky, protein bars and protein powder (gen#1517, slice 4).

The snack half of the last group of the gaps against Open Food Facts, which gave the list of kinds
and how common each is, and nothing else: every name, recipe and description here is written fresh.
Each family states its product count (``styles``), so adding it moves no other family's styles.
"""

# ruff: noqa: E501 -- one flavor and its recipe read better on one line than wrapped (data only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.grocery_model import F, Family

_SNACKS = ("Food & Drink", "Biscuits & Snacks")
#: Protein Bars beside Cereal Bars and Snack Bars would need a parent of their own (#283), so the two
#: protein kinds share the aisle a supermarket gives them.
_SPORTS = ("Food & Drink", "Sports Nutrition")
#: The snack brands less Crofter's Bakehouse: "Crofter's" is a brand in Open Food Facts (#1598).
SNACK_GAP_BRANDS = ("Crunchworth", "Pantry Mill", "Wheatsheaf Lane")
#: Some lines share a floor with soy or with nuts. Never gluten: two kinds sell a gluten free flavor.
_TRACES = ((3, ""), (2, "S"), (1, "T"))

SNACK_GAP_FAMILIES: tuple[Family, ...] = (
    Family("CRK", (*_SNACKS, "Crackers"), "{line} {flavor}", "Crackers", "cracker_box", "Crackers", "ambient", "BC", 1.5,
           ("150g", "200g", "300g"),
           (F("Lightly Salted Crackers", "#2f6f9f", "G"), F("Cheddar Crackers", "#e08a1e", "GM"),
            F("Rosemary Crackers", "#4f7f4a", "G"), F("Black Pepper Crackers", "#4a4a52", "G"),
            F("Seeded Rye Crackers", "#8a5a34", "G"), F("Poppy Seed Crackers", "#5a5a8f", "G"),
            F("Wholemeal Crackers", "#a8742e", "G"), F("Gluten Free Rice Crackers", "#c0476a")),
           SNACK_GAP_BRANDS, 0.0, may=_TRACES, depth=True, styles=24,
           decoys=(("cheddar crackers", "Cheddar Barn", "Lightly Salted Crackers"),
                   ("rosemary crackers", "Rosemary Walk", "Wholemeal Crackers"))),
    Family("TOR", (*_SNACKS, "Tortilla Chips"), "{line} {flavor}", "Tortilla Chips", "tortilla_bag", "Tortilla Chips", "ambient", "CD", 1.2,
           ("100g", "200g", "400g"),
           (F("Lightly Salted Tortilla Chips", "#2f7fa8"), F("Nacho Cheese Tortilla Chips", "#e0701e", "M"),
            F("Blue Corn Tortilla Chips", "#3f4f8f"), F("Jalapeno Tortilla Chips", "#4f8f3a"),
            F("Smoky Barbecue Tortilla Chips", "#8f3326"), F("Tomato Salsa Tortilla Chips", "#c8352e"),
            F("Sour Cream & Chive Tortilla Chips", "#5fa08a", "M"), F("Multigrain Tortilla Chips", "#a07a3a", "G")),
           SNACK_GAP_BRANDS, 0.0, may=_TRACES, depth=True, styles=24,
           decoys=(("jalapeno tortilla chips", "Jalapeno Ridge", "Lightly Salted Tortilla Chips"),
                   ("nacho tortilla chips", "Nacho Wharf", "Blue Corn Tortilla Chips"))),
    Family("DRF", (*_SNACKS, "Dried Fruit"), "{line} {flavor}", "Dried Fruit", "fruit_pouch", "Dried Fruit", "ambient", "AB", 1.9,
           ("100g", "250g", "500g"),
           (F("Dried Mango Slices", "#f09a1e"), F("Dried Apricots", "#e0762a"),
            F("Dried Cranberries", "#a8243a"), F("Dried Apple Rings", "#7fa03a"),
            F("Dried Banana Chips", "#d9b02e"), F("Dried Pineapple Chunks", "#3f8f6a"),
            F("Dried Strawberries", "#d03a52"), F("Dried Tropical Fruit Mix", "#2f8f9a")),
           SNACK_GAP_BRANDS, 0.0, may=_TRACES, depth=True, styles=24,
           decoys=(("pineapple chunks", "Pineapple Quay", "Dried Apricots"),
                   ("strawberry snack", "Strawberry Steps", "Dried Banana Chips"))),
    Family("JRK", (*_SNACKS, "Jerky"), "{line} {flavor}", "Jerky", "jerky_pouch", "Jerky", "ambient", "CD", 2.4,
           ("30g", "75g", "150g"),
           (F("Original Beef Jerky", "#8f2f26", "GSx"), F("Peppered Beef Jerky", "#3f3f46", "GSx"),
            F("Teriyaki Beef Jerky", "#a8562a", "GSx"), F("Smoky Barbecue Beef Jerky", "#6f2f2a", "x"),
            F("Sweet & Spicy Beef Jerky", "#d0482a", "GSx"), F("Honey Turkey Jerky", "#d09a2e", "hx"),
            F("Maple Bacon Jerky", "#b04a4f", "px"), F("Lemon Pepper Salmon Jerky", "#e0806a", "Fx")),
           SNACK_GAP_BRANDS, 0.0, may=_TRACES, depth=True, styles=24,
           decoys=(("turkey jerky", "Turkey Ridge", "Peppered Beef Jerky"),
                   ("bacon jerky", "Bacon Weir", "Original Beef Jerky"))),
    Family("PBR", (*_SPORTS, "Protein Bars"), "{line} {flavor}", "Protein Bars", "protein_bar", "Protein Bars", "ambient", "BC", 1.8,
           ("60g", "4 x 60g", "12 x 60g"),
           (F("Chocolate Brownie Protein Bars", "#6a3a26", "MS"), F("Salted Caramel Protein Bars", "#c8822e", "MS"),
            F("Peanut Butter Protein Bars", "#d0a03a", "PM"), F("Cookies & Cream Protein Bars", "#3f4f6a", "GMS"),
            F("White Chocolate & Raspberry Protein Bars", "#c8406a", "MS"), F("Coconut & Almond Protein Bars", "#3a8f9a", "TM"),
            F("Lemon Oat Protein Bars", "#d0b82e", "GM"), F("Vegan Cocoa & Orange Protein Bars", "#4f8f4a")),
           SNACK_GAP_BRANDS, 0.0, may=_TRACES, depth=True, styles=24,
           decoys=(("peanut protein bars", "Peanut Yard", "Salted Caramel Protein Bars"),
                   ("coconut protein bars", "Coconut Cove", "Chocolate Brownie Protein Bars"))),
    Family("PPW", (*_SPORTS, "Protein Powder"), "{line} {flavor}", "Protein Powder", "protein_tub", "Protein Powder", "ambient", "AB", 13.0,
           ("500g", "1kg", "2kg"),
           (F("Chocolate Whey Protein Powder", "#6f4030", "M"), F("Vanilla Whey Protein Powder", "#d0a84a", "M"),
            F("Strawberry Whey Protein Powder", "#d04f6f", "M"), F("Banana Whey Protein Powder", "#d9bf2e", "M"),
            F("Unflavored Whey Protein Powder", "#4f7fa8", "M"), F("Vegan Chocolate Pea Protein Powder", "#4f8f4a"),
            F("Vegan Vanilla Soy Protein Powder", "#7fa04a", "S"), F("Vanilla Egg White Protein Powder", "#e0922e", "E")),
           SNACK_GAP_BRANDS, 0.0, may=_TRACES, depth=True, styles=24,
           decoys=(("whey protein powder", "Whey Yard", "Vegan Vanilla Soy Protein Powder"),
                   ("banana protein powder", "Banana Bend", "Unflavored Whey Protein Powder"))),
)  # fmt: skip

#: A pack prints its flavor's whole name, so the word that makes the product different stays on it:
#: cut to two words, "Gluten Free Rice Crackers" and "Vegan Chocolate Pea Protein Powder" lose theirs.
SNACK_GAP_LABELS: dict[tuple[str, str], str] = {
    (fam.code, flavor.name): flavor.name for fam in SNACK_GAP_FAMILIES for flavor in fam.flavors
}

_CRACKER = "sunflower oil, yeast, barley malt extract, salt"
_CORN = "maize ({70-76}%), sunflower oil, water, sea salt"
_CORN_SPICE = "maize ({66-72}%), sunflower oil, sugar, salt"
_SOFT = "apple juice concentrate, sunflower oil, rice flour, lemon juice"
_BRINE = "soy sauce (water, soya beans, wheat, salt), brown sugar, water, salt"
_BAR = "milk protein ({26-32}%), glucose syrup, chicory root fiber, whey protein concentrate"
_SHAKE = "natural flavoring, thickener (xanthan gum), salt, sweetener (sucralose)"

#: Each flavor's own recipe, in the form of ``grocery_ingredients.HEAD``.
SNACK_GAP_INGREDIENTS: dict[tuple[str, str], str] = {
    ("CRK", "Lightly Salted Crackers"): "wheat flour, sunflower oil, yeast, barley malt extract, sea salt ({2-3}%)",
    ("CRK", "Cheddar Crackers"): f"wheat flour, cheddar cheese ({{12-16}}%), {_CRACKER}",
    ("CRK", "Rosemary Crackers"): f"wheat flour, {_CRACKER}, rosemary ({{1-2}}%)",
    ("CRK", "Black Pepper Crackers"): f"wheat flour, {_CRACKER}, black pepper ({{1-2}}%)",
    ("CRK", "Seeded Rye Crackers"): "wholemeal rye flour ({58-66}%), sunflower seeds ({8-11}%), linseed ({5-7}%), rapeseed oil, yeast, salt",
    ("CRK", "Poppy Seed Crackers"): f"wheat flour, poppy seeds ({{4-6}}%), {_CRACKER}",
    ("CRK", "Wholemeal Crackers"): f"wholemeal wheat flour ({{74-82}}%), {_CRACKER}",
    ("CRK", "Gluten Free Rice Crackers"): "rice flour ({78-86}%), sunflower oil, tapioca starch, linseed, salt",
    ("TOR", "Lightly Salted Tortilla Chips"): f"{_CORN}, lime juice",
    ("TOR", "Nacho Cheese Tortilla Chips"): f"{_CORN_SPICE}, cheese powder ({{3-5}}%), onion powder, paprika, garlic",
    ("TOR", "Blue Corn Tortilla Chips"): "blue maize ({70-76}%), sunflower oil, water, sea salt, lime juice",
    ("TOR", "Jalapeno Tortilla Chips"): f"{_CORN_SPICE}, jalapeno pepper ({{2-4}}%), onion powder, garlic, citric acid",
    ("TOR", "Smoky Barbecue Tortilla Chips"): f"{_CORN_SPICE}, smoked paprika, tomato powder, onion powder, garlic, smoke flavoring",
    ("TOR", "Tomato Salsa Tortilla Chips"): f"{_CORN_SPICE}, tomato powder ({{3-5}}%), red pepper, onion powder, coriander, citric acid",
    ("TOR", "Sour Cream & Chive Tortilla Chips"): f"{_CORN_SPICE}, sour cream powder ({{3-5}}%), onion powder, chives, parsley",
    ("TOR", "Multigrain Tortilla Chips"): "maize ({48-54}%), sunflower oil, wholegrain wheat ({8-11}%), wholegrain oats ({6-9}%), linseed, sea salt",
    ("DRF", "Dried Mango Slices"): f"dried mango ({{90-94}}%), {_SOFT}",
    ("DRF", "Dried Apricots"): f"dried apricots ({{92-95}}%), {_SOFT}",
    ("DRF", "Dried Cranberries"): "dried cranberries ({64-70}%), sugar, sunflower oil, citric acid, elderberry juice concentrate",
    ("DRF", "Dried Apple Rings"): "dried apple ({94-97}%), lemon juice, rice flour, cinnamon, antioxidant (ascorbic acid)",
    ("DRF", "Dried Banana Chips"): "dried banana ({64-70}%), coconut oil, sugar, cane syrup, natural flavoring",
    ("DRF", "Dried Pineapple Chunks"): "dried pineapple ({84-90}%), pineapple juice concentrate, sunflower oil, rice flour, citric acid",
    ("DRF", "Dried Strawberries"): "dried strawberries ({66-72}%), sugar, sunflower oil, citric acid, elderberry juice concentrate",
    ("DRF", "Dried Tropical Fruit Mix"): "dried pineapple ({28-34}%), dried mango ({22-26}%), dried papaya, coconut chips, raisins, sunflower oil, lemon juice",
    ("JRK", "Original Beef Jerky"): f"beef, {_BRINE}, garlic, onion powder, oak smoke",
    ("JRK", "Peppered Beef Jerky"): f"beef, {_BRINE}, black pepper ({{2-3}}%), garlic",
    ("JRK", "Teriyaki Beef Jerky"): f"beef, {_BRINE}, ginger, garlic, spirit vinegar",
    ("JRK", "Smoky Barbecue Beef Jerky"): "beef, brown sugar, tomato powder, cider vinegar, salt, smoked paprika, onion powder, oak smoke",
    ("JRK", "Sweet & Spicy Beef Jerky"): f"beef, {_BRINE}, chilli powder ({{1-2}}%), pineapple juice, garlic",
    ("JRK", "Honey Turkey Jerky"): "turkey breast, honey ({6-9}%), water, salt, garlic, black pepper, oak smoke",
    ("JRK", "Maple Bacon Jerky"): "pork belly, maple syrup ({6-9}%), water, salt, black pepper, preservative (sodium nitrite), oak smoke",
    ("JRK", "Lemon Pepper Salmon Jerky"): "salmon, brown sugar, salt, lemon juice ({2-3}%), lemon peel, black pepper, oak smoke",
    ("PBR", "Chocolate Brownie Protein Bars"): f"{_BAR}, dark chocolate ({{10-14}}%), cocoa powder, emulsifier (soya lecithin), salt",
    ("PBR", "Salted Caramel Protein Bars"): f"{_BAR}, caramel pieces ({{8-11}}%), milk chocolate, emulsifier (soya lecithin), sea salt",
    ("PBR", "Peanut Butter Protein Bars"): f"{_BAR}, peanut paste ({{12-16}}%), roasted peanuts ({{6-8}}%), salt",
    ("PBR", "Cookies & Cream Protein Bars"): f"{_BAR}, cocoa biscuit pieces (wheat flour, sugar, cocoa powder), cream powder, emulsifier (soya lecithin), salt",
    ("PBR", "White Chocolate & Raspberry Protein Bars"): f"{_BAR}, white chocolate ({{9-12}}%), freeze-dried raspberries ({{2-3}}%), emulsifier (soya lecithin)",
    ("PBR", "Coconut & Almond Protein Bars"): f"{_BAR}, desiccated coconut ({{9-12}}%), roasted almonds ({{7-9}}%), salt",
    ("PBR", "Lemon Oat Protein Bars"): f"{_BAR}, rolled oats ({{12-15}}%), lemon juice from concentrate, lemon oil, salt",
    ("PBR", "Vegan Cocoa & Orange Protein Bars"): "pea protein ({24-28}%), dates, chicory root fiber, cocoa powder ({6-8}%), sunflower seeds, orange oil, sea salt",
    ("PPW", "Chocolate Whey Protein Powder"): f"whey protein concentrate ({{78-84}}%), cocoa powder ({{8-11}}%), emulsifier (sunflower lecithin), {_SHAKE}",
    ("PPW", "Vanilla Whey Protein Powder"): f"whey protein concentrate ({{88-92}}%), emulsifier (sunflower lecithin), vanilla extract, {_SHAKE}",
    ("PPW", "Strawberry Whey Protein Powder"): f"whey protein concentrate ({{86-90}}%), freeze-dried strawberries ({{2-4}}%), beetroot powder, emulsifier (sunflower lecithin), {_SHAKE}",
    ("PPW", "Banana Whey Protein Powder"): f"whey protein concentrate ({{86-90}}%), banana powder ({{3-5}}%), turmeric, emulsifier (sunflower lecithin), {_SHAKE}",
    ("PPW", "Unflavored Whey Protein Powder"): "whey protein concentrate ({70-76}%), whey protein isolate ({20-24}%), emulsifier (sunflower lecithin), calcium, magnesium",
    ("PPW", "Vegan Chocolate Pea Protein Powder"): f"pea protein ({{78-84}}%), cocoa powder ({{8-11}}%), coconut milk powder, {_SHAKE}",
    ("PPW", "Vegan Vanilla Soy Protein Powder"): f"soya protein ({{86-90}}%), vanilla extract, sunflower oil, {_SHAKE}",
    ("PPW", "Vanilla Egg White Protein Powder"): f"dried egg white ({{86-90}}%), vanilla extract, emulsifier (sunflower lecithin), {_SHAKE}",
}  # fmt: skip

#: The base ingredient rows of the label values above, as ``grocery_ingredients._BASE_ROWS``.
SNACK_GAP_BASE_ROWS = """
rosemary: rosemary
rye: wholemeal rye flour
maize: blue maize
peppers: jalapeno pepper
tomatoes: tomato powder
apricots: dried apricot
elderberries: elderberry juice concentrate
syrup: cane syrup
pineapples: pineapple juice concentrate
coconut: coconut milk powder
soya: soy sauce (water, soya beans, wheat, salt)
sugar: brown sugar
turkey: turkey breast
milk: milk protein
whey: whey protein concentrate; whey protein isolate
chicory: chicory root fiber
biscuits: cocoa biscuit pieces (wheat flour, sugar, cocoa powder)
chocolate: white chocolate
xanthan gum: thickener (xanthan gum)
sucralose: sweetener (sucralose)
beetroot: beetroot powder
bananas: banana powder
eggs: dried egg white
"""

#: The intro sentence of each kind (``grocery_rows.INTRO``).
SNACK_GAP_INTRO = {
    "Crackers": "{name}, baked until they snap, to carry cheese, chutney or a slice of tomato.",
    "Tortilla Chips": "{name}, cut into triangles and sturdy enough to scoop up a thick dip.",
    "Dried Fruit": "{name}, soft pieces to nibble, bake with or scatter over breakfast.",
    "Jerky": "{name}, marinated overnight, dried in thin strips and ready to chew.",
    "Protein Bars": "{name}, a filling bite to keep in a gym bag or a desk drawer.",
    "Protein Powder": "{name}, two scoops of which shake smooth in a glass of water.",
}

#: The storage sentence of each kind: the store's own cupboard one stands in Open Food Facts (#1567).
SNACK_GAP_STORAGE = {
    "Crackers": "Fold the inner sleeve shut and leave the box in the cupboard.",
    "Tortilla Chips": "Clip the bag shut once opened and finish it within three days.",
    "Dried Fruit": "Press the zip shut after each handful and leave the pouch in the cupboard.",
    "Jerky": "Press the zip shut after opening and eat the strips within three days.",
    "Protein Bars": "Leave the bars in their wrappers, away from sunshine and radiators.",
    "Protein Powder": "Screw the lid down tight and leave the scoop inside the tub.",
}

#: The style words a model of each kind may carry (``line_grammar_families.pantry.STYLES``).
SNACK_GAP_STYLES: dict[str, tuple[str, ...]] = {
    "Crackers": (
        "Thin & Crispy", "Extra Crunchy", "Hand Baked", "Oven Baked", "Twice Baked", "Slow Baked",
        "Lightly Baked",
    ),
    "Tortilla Chips": (
        "Extra Crunchy", "Restaurant Style", "Sharing", "Hand Cut", "Lightly Toasted", "Moreish",
        "Street Style",
    ),
    "Dried Fruit": (
        "Sun Ripened", "Hand Picked", "Hand Selected", "Snacking", "Lunchbox", "Slow Dried",
        "Extra Chewy",
    ),
    "Jerky": (
        "Slow Dried", "Small Batch", "Hand Cut", "Extra Tender", "Thick Cut", "On the Go",
        "Butcher Style",
    ),
    "Protein Bars": (
        "Chewy", "Extra Chewy", "Soft Baked", "Midday", "Lunchbox", "Layered", "Snacking",
    ),
    "Protein Powder": (
        "Smooth Blend", "Rich Blend", "Extra Creamy", "Small Batch", "Quick Mix", "Velvety",
        "Extra Fine",
    ),
}  # fmt: skip
