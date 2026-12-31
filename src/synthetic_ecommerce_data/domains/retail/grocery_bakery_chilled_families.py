"""Eggs, cream, pastries, bagels, flatbreads, prepared salads and burgers (gen#1517, slice 3).

The third group of the gaps against Open Food Facts, which gave the list of kinds and how common
each is, and nothing else: every name, recipe and description here is written fresh. Each family
states its product count (``styles``), so adding it moves no other family's styles.
"""

# ruff: noqa: E501 -- one flavor and its recipe read better on one line than wrapped (data only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.grocery_model import F, Family

_FD = "Food & Drink"
#: The bread brands less Crofter's Bakehouse: "Crofter's" is a brand in Open Food Facts. The 50K
#: tier adds its bread brand by this tuple (``grocery_families.TIER_BRANDS``).
BAKERY_GAP_BRANDS = ("Hearth & Table", "Pantry Mill", "Wheatsheaf Lane")
#: The brands of the dairy and ready meal families (``grocery_families._DAIRY`` and ``_MEAL``), so
#: the 50K tier's join too.
_DAIRY = ("Meadowgate Dairy", "Mossgill Dairy", "Pantry Mill")
_MEAL = ("Barrowby Kitchen", "Hearth & Table", "Pantry Mill")
#: A bakery's traces: some lines share a floor with nuts. One allergen a line: the sentence that
#: names both nuts and soy stands in Open Food Facts.
_TRACES = ((3, "S"), (1, "T"))

BAKERY_CHILLED_FAMILIES: tuple[Family, ...] = (
    Family("EGG", (_FD, "Dairy & Alternatives", "Eggs"), "{line} {flavor}", "Eggs", "egg_carton", "Eggs", "chilled", "AB", 1.6,
           ("6 pack", "10 pack", "12 pack"),
           (F("Large Free Range Eggs", "#5a8a4a"), F("Medium Free Range Eggs", "#7a9a3a"),
            F("Mixed Size Free Range Eggs", "#3f7a6a"), F("Large Barn Eggs", "#b8742a"),
            F("Large White Eggs", "#4a7ab0"), F("Blue Shell Eggs", "#3a8a9a"),
            F("Duck Eggs", "#c8a02e"), F("Quail Eggs", "#8a5a3a")),
           _DAIRY, 0.0, base="E", depth=True, styles=24,
           decoys=(("duck eggs", "Duck Pond", "Large Free Range Eggs"),
                   ("quail eggs", "Quail Hollow", "Large White Eggs"))),
    Family("CRM", (_FD, "Dairy & Alternatives", "Cream"), "{line} {flavor}", "Cream", "cream_pot", "Cream", "chilled", "DE", 1.1,
           ("150ml", "300ml", "600ml"),
           (F("Double Cream", "#3f6fb0"), F("Single Cream", "#c8404e"),
            F("Whipping Cream", "#2f9a8a"), F("Clotted Cream", "#c8962e"),
            F("Sour Cream", "#5a9a4a"), F("Creme Fraiche", "#7a5aa0"),
            F("Extra Thick Double Cream", "#2f4a8a"), F("Vanilla Whipping Cream", "#d9a83a")),
           _DAIRY, 0.0, base="M", depth=True, styles=24,
           decoys=(("sour cream", "Sour Cherry", "Single Cream"),
                   ("vanilla cream", "Vanilla Orchid", "Double Cream"))),
    Family("PTY", (_FD, "Bakery", "Pastries"), "{line} {flavor}", "Pastries", "pastry_tray", "Pastries", "ambient", "DE", 1.8,
           ("2 pack", "4 pack", "6 pack"),
           (F("Butter Croissants", "#d9a02e", "M"), F("Almond Croissants", "#b8864a", "MET"),
            F("Chocolate Croissants", "#6a3a22", "MS"), F("Cinnamon Swirls", "#a8542a", "M"),
            F("Raisin Swirls", "#7a3a5a", "ME"), F("Maple & Pecan Plaits", "#b8662a", "MT"),
            F("Apple Turnovers", "#7a9a3a", "M"), F("Vanilla Custard Danishes", "#d9b83a", "ME"),
            F("Raspberry Danishes", "#c03a5a", "ME"), F("Apricot Danishes", "#e08a3a", "ME")),
           BAKERY_GAP_BRANDS, 0.0, base="G", may=_TRACES, depth=True, styles=24,
           decoys=(("almond pastries", "Almond Grove", "Apple Turnovers"),
                   ("raspberry pastries", "Raspberry Row", "Cinnamon Swirls"))),
    Family("BGL", (_FD, "Bakery", "Bagels"), "{line} {flavor}", "Bagels", "bagel_bag", "Bagels", "ambient", "BC", 1.5,
           ("2 pack", "4 pack", "6 pack"),
           (F("Plain Bagels", "#c9963e"), F("Sesame Bagels", "#b87a2e"),
            F("Poppy Seed Bagels", "#4a5a7a"), F("Wholemeal Bagels", "#8a5a34"),
            F("Cinnamon & Raisin Bagels", "#a8482e"), F("Blueberry Bagels", "#4a4a9a"),
            F("Red Onion Bagels", "#8a3a6a"), F("Cheddar & Jalapeno Bagels", "#5a8a3a", "M")),
           BAKERY_GAP_BRANDS, 0.0, base="G", may=_TRACES, depth=True, styles=24,
           decoys=(("onion bagels", "Onion Yard", "Plain Bagels"),
                   ("blueberry bagels", "Blueberry Hill", "Sesame Bagels"))),
    Family("FLB", (_FD, "Bakery", "Flatbreads"), "{line} {flavor}", "Flatbreads", "flatbread_pack", "Flatbreads", "ambient", "BC", 1.3,
           ("2 pack", "4 pack", "6 pack"),
           (F("Plain Naan Breads", "#d98a2e", "M"), F("Garlic & Coriander Naan Breads", "#5a8a3a", "M"),
            F("White Pitta Breads", "#4a7ab0"), F("Wholemeal Pitta Breads", "#8a5a34"),
            F("Plain Tortilla Wraps", "#c8502e"), F("Wholemeal Tortilla Wraps", "#7a6a3a"),
            F("Rosemary & Sea Salt Flatbreads", "#3f7a6a"), F("Seeded Flatbreads", "#a8742e")),
           BAKERY_GAP_BRANDS, 0.0, base="G", may=_TRACES, depth=True, styles=24,
           decoys=(("garlic flatbreads", "Garlic Acre", "White Pitta Breads"),
                   ("seeded flatbreads", "Seeded Field", "Plain Naan Breads"))),
    Family("SLD", (_FD, "Chilled", "Prepared Salads"), "{line} {flavor}", "Prepared Salad", "salad_bowl", "Salad", "chilled", "AB", 2.0,
           ("200g", "400g", "600g"),
           (F("Potato Salad", "#d9b03a", "E"), F("Coleslaw", "#e0823a", "E"),
            F("Feta & Olive Salad", "#3a7a9a", "M"), F("Tomato & Basil Pasta Salad", "#c8402e", "G"),
            F("Roasted Pepper Couscous Salad", "#d9662a", "G"), F("Chicken Caesar Salad", "#5a8a3a", "GMEx"),
            F("Three Bean Salad", "#8a3a3a"), F("Beetroot & Goat's Cheese Salad", "#8a2a5a", "M")),
           _MEAL, 0.0, depth=True, styles=24,
           decoys=(("chicken salad", "Chicken Lane", "Three Bean Salad"),
                   ("potato salad", "Potato Field", "Tomato & Basil Pasta Salad"))),
    Family("BGR", (_FD, "Chilled", "Burgers"), "{line} {flavor}", "Burgers", "burger_pack", "Burgers", "chilled", "CD", 3.2,
           ("2 x 114g", "4 x 114g", "6 x 114g"),
           (F("Beef Burgers", "#a82e2a", "x"), F("Beef & Red Onion Burgers", "#7a2a4a", "x"),
            F("Cheddar Beef Burgers", "#d98a1e", "Mx"), F("Crispy Chicken Burgers", "#d9a53a", "Gx"),
            F("Lamb & Mint Burgers", "#3f8a5a", "x"), F("Pork & Apple Burgers", "#8a9a3a", "xp"),
            F("Spicy Bean Burgers", "#b8502a", "G"), F("Mushroom & Halloumi Burgers", "#7a6248", "M")),
           _MEAL, 0.0, depth=True, styles=24,
           decoys=(("chicken burgers", "Chicken Coop", "Beef Burgers"),
                   ("lamb burgers", "Lamb Hill", "Spicy Bean Burgers"))),
)  # fmt: skip

_DOUGH = "wheat flour, water, butter ({16-20}%), sugar, yeast, salt"
_BAGEL = "water, sugar, yeast, rapeseed oil, salt"
_WRAP = "water, rapeseed oil, raising agent (sodium bicarbonate), salt"
_MAYO = "mayonnaise (rapeseed oil, water, egg yolk, white wine vinegar)"

#: Each flavor's own recipe, in the form of ``grocery_ingredients.HEAD``. Whole eggs have none.
BAKERY_CHILLED_INGREDIENTS: dict[tuple[str, str], str] = {
    ("CRM", "Double Cream"): "double cream ({92-96}%), whole milk, vitamin a, vitamin d3, calcium",
    ("CRM", "Single Cream"): "cream ({70-80}%), whole milk, vitamin a, vitamin d3, calcium",
    ("CRM", "Whipping Cream"): "cream ({90-95}%), whole milk, stabiliser (carrageenan), vitamin a, vitamin d3",
    ("CRM", "Clotted Cream"): "cream ({94-98}%), whole milk, salt, vitamin a, vitamin d3",
    ("CRM", "Sour Cream"): "cream ({80-88}%), skimmed milk, live yoghurt culture, maize starch, salt",
    ("CRM", "Creme Fraiche"): "cream ({88-94}%), whole milk, live yoghurt culture, vitamin a, vitamin d3",
    ("CRM", "Extra Thick Double Cream"): "double cream ({95-98}%), whole milk, stabiliser (carrageenan), vitamin a, vitamin d3",
    ("CRM", "Vanilla Whipping Cream"): "cream ({86-92}%), whole milk, sugar, vanilla extract, stabiliser (carrageenan)",
    ("PTY", "Butter Croissants"): _DOUGH,
    ("PTY", "Almond Croissants"): f"{_DOUGH}, ground almonds ({{8-12}}%), egg, flaked almonds",
    ("PTY", "Chocolate Croissants"): f"{_DOUGH}, dark chocolate ({{10-14}}%), emulsifier (soya lecithin)",
    ("PTY", "Cinnamon Swirls"): f"{_DOUGH}, brown sugar, cinnamon",
    ("PTY", "Raisin Swirls"): f"{_DOUGH}, raisins ({{12-16}}%), egg, vanilla extract",
    ("PTY", "Maple & Pecan Plaits"): f"{_DOUGH}, pecan nuts ({{6-10}}%), maple syrup ({{4-7}}%)",
    ("PTY", "Apple Turnovers"): f"apple ({{28-34}}%), {_DOUGH}, lemon juice, cinnamon",
    ("PTY", "Vanilla Custard Danishes"): f"{_DOUGH}, whole milk, egg, maize starch, vanilla extract",
    ("PTY", "Raspberry Danishes"): f"{_DOUGH}, raspberry ({{12-16}}%), egg, maize starch",
    ("PTY", "Apricot Danishes"): f"{_DOUGH}, apricot ({{14-18}}%), egg, maize starch",
    ("BGL", "Plain Bagels"): f"wheat flour, {_BAGEL}",
    ("BGL", "Sesame Bagels"): f"wheat flour, {_BAGEL}, sesame seeds ({{4-6}}%)",
    ("BGL", "Poppy Seed Bagels"): f"wheat flour, {_BAGEL}, poppy seeds ({{4-6}}%)",
    ("BGL", "Wholemeal Bagels"): f"wholemeal wheat flour, {_BAGEL}",
    ("BGL", "Cinnamon & Raisin Bagels"): f"wheat flour, raisins ({{12-15}}%), {_BAGEL}, cinnamon",
    ("BGL", "Blueberry Bagels"): f"wheat flour, dried blueberries ({{8-11}}%), {_BAGEL}",
    ("BGL", "Red Onion Bagels"): f"wheat flour, red onion ({{7-10}}%), {_BAGEL}",
    ("BGL", "Cheddar & Jalapeno Bagels"): f"wheat flour, cheddar cheese ({{9-12}}%), jalapeno pepper ({{3-5}}%), {_BAGEL}",
    ("FLB", "Plain Naan Breads"): "wheat flour, water, natural yoghurt ({6-9}%), rapeseed oil, yeast, salt",
    ("FLB", "Garlic & Coriander Naan Breads"): "wheat flour, water, natural yoghurt ({6-9}%), garlic ({2-3}%), coriander, rapeseed oil, yeast, salt",
    ("FLB", "White Pitta Breads"): "wheat flour, water, yeast, sugar, salt",
    ("FLB", "Wholemeal Pitta Breads"): "wholemeal wheat flour, water, yeast, sugar, salt",
    ("FLB", "Plain Tortilla Wraps"): f"wheat flour, {_WRAP}",
    ("FLB", "Wholemeal Tortilla Wraps"): f"wholemeal wheat flour, {_WRAP}",
    ("FLB", "Rosemary & Sea Salt Flatbreads"): "wheat flour, water, olive oil ({4-6}%), rosemary, yeast, sea salt",
    ("FLB", "Seeded Flatbreads"): "wheat flour, water, sunflower seeds ({4-6}%), linseed ({3-4}%), rapeseed oil, yeast, salt",
    ("SLD", "Potato Salad"): f"potato ({{62-70}}%), {_MAYO}, onion, chives, salt, white pepper",
    ("SLD", "Coleslaw"): f"white cabbage ({{48-54}}%), carrot ({{14-18}}%), {_MAYO}, onion, sugar, salt",
    ("SLD", "Feta & Olive Salad"): "cucumber, tomato, feta cheese ({14-18}%), olives ({8-12}%), red onion, olive oil, oregano",
    ("SLD", "Tomato & Basil Pasta Salad"): "cooked pasta (durum wheat semolina, water), tomato ({22-28}%), rapeseed oil, basil, garlic, salt",
    ("SLD", "Roasted Pepper Couscous Salad"): "cooked couscous (durum wheat semolina, water), red pepper ({18-24}%), courgette, olive oil, lemon juice, parsley, salt",
    ("SLD", "Chicken Caesar Salad"): f"lettuce, cooked chicken breast ({{18-22}}%), croutons (wheat flour, water, yeast, salt), {_MAYO}, hard cheese, garlic",
    ("SLD", "Three Bean Salad"): "kidney beans ({22-26}%), haricot beans ({20-24}%), green beans ({14-18}%), red onion, olive oil, white wine vinegar, parsley, salt",
    ("SLD", "Beetroot & Goat's Cheese Salad"): "beetroot ({44-50}%), goat's cheese ({12-16}%), spinach, red onion, olive oil, white wine vinegar, salt",
    ("BGR", "Beef Burgers"): "beef ({92-96}%), water, onion powder, salt, black pepper",
    ("BGR", "Beef & Red Onion Burgers"): "beef ({82-88}%), red onion ({7-10}%), water, salt, black pepper",
    ("BGR", "Cheddar Beef Burgers"): "beef ({80-86}%), cheddar cheese ({9-12}%), water, onion powder, salt, black pepper",
    ("BGR", "Crispy Chicken Burgers"): "chicken breast ({62-68}%), breadcrumbs (wheat flour, water, yeast, salt), rapeseed oil, wheat flour, salt, white pepper",
    ("BGR", "Lamb & Mint Burgers"): "lamb ({86-90}%), onion, water, mint ({1-2}%), salt, black pepper",
    ("BGR", "Pork & Apple Burgers"): "pork ({80-85}%), apple ({7-10}%), water, sage, salt, black pepper",
    ("BGR", "Spicy Bean Burgers"): "kidney beans ({34-40}%), breadcrumbs (wheat flour, water, yeast, salt), onion, red pepper, rapeseed oil, cumin, chilli powder, salt",
    ("BGR", "Mushroom & Halloumi Burgers"): "mushroom ({40-46}%), halloumi cheese ({24-28}%), potato, chickpea flour, rapeseed oil, garlic, salt",
}  # fmt: skip

#: The intro sentence of each kind (``grocery_rows.INTRO``).
BAKERY_CHILLED_INTRO = {
    "Eggs": "{name}, boxed by hand for boiling, baking and slow weekend breakfasts.",
    "Cream": "{name}, a small luxury for puddings, soups and sauces.",
    "Pastries": "{name}, baked golden and best warmed for a few minutes.",
    "Bagels": "{name}, dense and chewy, ready to split and toast.",
    "Flatbreads": "{name}, soft enough to fold, fill or tear at the table.",
    "Prepared Salad": "{name}, tossed and dressed so that lunch only needs a fork.",
    "Burgers": "{name}, shaped thick for the grill, the griddle or the pan.",
}

#: The storage sentence of a kind kept in the cupboard: the store's own one stands in Open Food Facts.
BAKERY_CHILLED_STORAGE = {
    "Pastries": "Leave the tray in the bread bin and fold the film back over it once opened.",
    "Bagels": "Leave the bag in the bread bin and twist it shut after each breakfast.",
    "Flatbreads": "Leave the pack in the bread bin and fold it shut between meals.",
}
