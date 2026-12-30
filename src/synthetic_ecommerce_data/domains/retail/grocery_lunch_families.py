"""Soups, dips and sandwiches: the three largest gaps against Open Food Facts (gen#1517, slice 1).

Open Food Facts gave the list of kinds and how common each is, and nothing else: every name,
recipe and description here is written fresh. Each family states its product count (``styles``),
so it sits outside every budget's total and adding it moves no other family's styles.
"""

# ruff: noqa: E501 -- one flavor and its recipe read better on one line than wrapped (data only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.grocery_model import F, Family

_FD = "Food & Drink"
#: The brands that sell the ready meals (``grocery_families._MEAL``), so the 50K tier's join too.
_MEAL = ("Barrowby Kitchen", "Hearth & Table", "Pantry Mill")

LUNCH_FAMILIES: tuple[Family, ...] = (
    Family("SOU", (_FD, "Chilled", "Soups"), "{line} {flavor}", "Soup", "soup_pot", "Soup", "chilled", "AB", 2.2,
           ("300g", "600g"),
           (F("Tomato & Basil Soup", "#c8402e"), F("Leek & Potato Soup", "#7a9a4a", "M"),
            F("Chicken & Sweetcorn Soup", "#d9a53a", "Mx"), F("Carrot & Ginger Soup", "#d9772e"),
            F("Mushroom Soup", "#8a6a4e", "M"), F("Red Lentil Soup", "#c8662a"),
            F("Butternut Squash Soup", "#d98a2b", "M"), F("Pea & Mint Soup", "#5a9a4a"),
            F("Minestrone Soup", "#b84a2e", "G"), F("Spicy Black Bean Soup", "#5a3a3a"),
            F("Broccoli & Cheddar Soup", "#4a7a3a", "M"), F("Beef & Barley Soup", "#6e4028", "Gx")),
           _MEAL, 0.0, depth=True, styles=45,
           decoys=(("chicken soup", "Chicken Lane", "Tomato & Basil Soup"),
                   ("mushroom soup", "Mushroom Row", "Carrot & Ginger Soup"))),
    Family("DIP", (_FD, "Chilled", "Dips"), "{line} {flavor}", "Dip", "dip_tub", "Dip", "chilled", "BC", 1.8,
           ("200g", "300g"),
           (F("Hummus", "#c9a24a"), F("Red Pepper Hummus", "#c8502e"), F("Caramelized Onion Hummus", "#8a5a34"),
            F("Guacamole", "#5a8a3a"), F("Tomato Salsa", "#c8352e"), F("Tzatziki", "#4a8a9a", "M"),
            F("Sour Cream & Chive Dip", "#3f7a5a", "M"), F("Garlic & Herb Dip", "#5a7aa0", "ME"),
            F("Beetroot & Mint Dip", "#9a2a5a", "M"), F("Smoky Eggplant Dip", "#5a3f6a"),
            F("Nacho Cheese Dip", "#d98a1e", "M"), F("Spinach & Artichoke Dip", "#3a6a3a", "M")),
           _MEAL, 0.0, depth=True, styles=44,
           decoys=(("avocado dip", "Avocado Grove", "Hummus"),
                   ("cheese dip", "Cheese Meadow", "Tomato Salsa"))),
    Family("SDW", (_FD, "Chilled", "Sandwiches"), "{line} {flavor}", "Sandwich", "sandwich_pack", "Sandwich", "chilled", "BC", 2.9,
           ("180g", "270g"),
           (F("Egg & Cress Sandwich", "#d9b03a", "GE"), F("Cheese & Pickle Sandwich", "#b8742a", "GM"),
            F("Chicken & Bacon Sandwich", "#a8452e", "GExp"), F("Ham & Cheese Sandwich", "#c8607a", "GMxp"),
            F("Tuna & Cucumber Sandwich", "#3a7a9a", "GEFx"), F("Prawn Mayonnaise Sandwich", "#d9705a", "GEsx"),
            F("Chicken Salad Sandwich", "#5a8a3a", "GEx"), F("Roast Beef & Horseradish Sandwich", "#7a2e2a", "GMx"),
            F("Hummus & Carrot Sandwich", "#d9822b", "G"), F("Turkey & Cranberry Sandwich", "#9a2a3a", "Gx"),
            F("Smoked Salmon & Soft Cheese Sandwich", "#d97a6a", "GMFx"), F("Mozzarella & Tomato Sandwich", "#b8342e", "GM")),
           _MEAL, 0.0, depth=True, styles=42,
           decoys=(("tuna sandwich", "Tuna Quay", "Cheese & Pickle Sandwich"),
                   ("salmon sandwich", "Salmon Wharf", "Mozzarella & Tomato Sandwich"))),
)  # fmt: skip

_MALTED = "malted wheat bread (wheat flour, water, malted wheat flakes, yeast, salt)"
_WHITE = "white bread (wheat flour, water, yeast, salt)"
_MAYO = "mayonnaise (rapeseed oil, water, egg yolk, white wine vinegar)"

#: Each flavor's own recipe, in the form of ``grocery_ingredients.HEAD``.
LUNCH_INGREDIENTS: dict[tuple[str, str], str] = {
    (
        "SOU",
        "Tomato & Basil Soup",
    ): "tomato ({58-68}%), water, onion, carrot, rapeseed oil, basil, garlic, sugar, salt",
    (
        "SOU",
        "Leek & Potato Soup",
    ): "water, potato ({22-28}%), leek ({14-18}%), onion, cream, butter, salt, white pepper",
    (
        "SOU",
        "Chicken & Sweetcorn Soup",
    ): "water, sweetcorn ({16-22}%), cooked chicken breast ({8-12}%), potato, onion, cream, maize starch, salt, white pepper",
    (
        "SOU",
        "Carrot & Ginger Soup",
    ): "carrot ({40-48}%), water, onion, potato, ginger, rapeseed oil, garlic, salt",
    (
        "SOU",
        "Mushroom Soup",
    ): "water, mushroom ({28-36}%), onion, cream, maize starch, butter, garlic, thyme, salt",
    (
        "SOU",
        "Red Lentil Soup",
    ): "water, red lentils ({14-20}%), tomato, onion, carrot, rapeseed oil, cumin, garlic, salt",
    (
        "SOU",
        "Butternut Squash Soup",
    ): "butternut squash ({38-46}%), water, onion, carrot, cream, garlic, nutmeg, salt",
    (
        "SOU",
        "Pea & Mint Soup",
    ): "peas ({36-44}%), water, onion, potato, rapeseed oil, mint, garlic, salt",
    (
        "SOU",
        "Minestrone Soup",
    ): "water, tomato ({24-30}%), carrot, cooked pasta (water, durum wheat semolina), haricot beans, onion, celery, olive oil, garlic, oregano, salt",
    (
        "SOU",
        "Spicy Black Bean Soup",
    ): "water, black beans ({24-30}%), tomato, onion, red pepper, garlic, cumin, chilli powder, lime juice, salt",
    (
        "SOU",
        "Broccoli & Cheddar Soup",
    ): "water, broccoli ({26-32}%), potato, onion, cheddar cheese ({6-9}%), cream, garlic, salt",
    (
        "SOU",
        "Beef & Barley Soup",
    ): "water, beef ({10-14}%), carrot, pearl barley ({6-9}%), onion, tomato, celery, thyme, salt, black pepper",
    (
        "DIP",
        "Hummus",
    ): "cooked chickpeas ({52-60}%), rapeseed oil, sesame seed paste ({10-14}%), water, lemon juice, garlic, salt",
    (
        "DIP",
        "Red Pepper Hummus",
    ): "cooked chickpeas ({44-50}%), red pepper ({14-18}%), rapeseed oil, sesame seed paste, water, lemon juice, garlic, salt",
    (
        "DIP",
        "Caramelized Onion Hummus",
    ): "cooked chickpeas ({44-50}%), onion ({12-16}%), rapeseed oil, sesame seed paste, water, sugar, lemon juice, garlic, salt",
    (
        "DIP",
        "Guacamole",
    ): "avocado ({72-82}%), tomato, onion, lime juice, coriander, garlic, green chilli, salt",
    (
        "DIP",
        "Tomato Salsa",
    ): "tomato ({60-70}%), onion, red pepper, green chilli, lime juice, coriander, garlic, sugar, salt",
    (
        "DIP",
        "Tzatziki",
    ): "yoghurt ({62-70}%), cucumber ({20-26}%), olive oil, garlic, mint, lemon juice, salt",
    (
        "DIP",
        "Sour Cream & Chive Dip",
    ): "sour cream ({60-70}%), yoghurt, onion, chives ({2-3}%), garlic, lemon juice, salt",
    (
        "DIP",
        "Garlic & Herb Dip",
    ): "yoghurt, rapeseed oil, water, garlic ({3-5}%), egg yolk, parsley, chives, white wine vinegar, salt",
    (
        "DIP",
        "Beetroot & Mint Dip",
    ): "beetroot ({46-54}%), yoghurt, rapeseed oil, mint ({1-2}%), lemon juice, garlic, salt",
    (
        "DIP",
        "Smoky Eggplant Dip",
    ): "eggplant ({60-68}%), sesame seed paste, olive oil, lemon juice, garlic, smoked paprika, salt",
    (
        "DIP",
        "Nacho Cheese Dip",
    ): "water, cheddar cheese ({24-30}%), cream, maize starch, red pepper, green chilli, paprika, salt",
    (
        "DIP",
        "Spinach & Artichoke Dip",
    ): "soft cheese, spinach ({20-26}%), artichoke ({14-18}%), yoghurt, onion, garlic, lemon juice, salt",
    (
        "SDW",
        "Egg & Cress Sandwich",
    ): f"{_MALTED}, boiled egg ({{32-38}}%), {_MAYO}, cress, black pepper",
    (
        "SDW",
        "Cheese & Pickle Sandwich",
    ): f"{_MALTED}, cheddar cheese ({{24-30}}%), carrot, onion, spirit vinegar, sugar, dates",
    (
        "SDW",
        "Chicken & Bacon Sandwich",
    ): f"{_WHITE}, cooked chicken breast ({{22-28}}%), {_MAYO}, bacon ({{8-12}}%), lettuce, black pepper",
    (
        "SDW",
        "Ham & Cheese Sandwich",
    ): f"{_WHITE}, ham ({{20-26}}%), cheddar cheese ({{14-18}}%), butter, tomato, black pepper",
    (
        "SDW",
        "Tuna & Cucumber Sandwich",
    ): f"{_MALTED}, tuna ({{26-32}}%), {_MAYO}, cucumber ({{12-16}}%), lemon juice, black pepper",
    (
        "SDW",
        "Prawn Mayonnaise Sandwich",
    ): f"{_MALTED}, prawns ({{30-36}}%), {_MAYO}, lemon juice, tomato paste, black pepper",
    (
        "SDW",
        "Chicken Salad Sandwich",
    ): f"{_MALTED}, cooked chicken breast ({{22-28}}%), {_MAYO}, tomato, cucumber, lettuce, black pepper",
    (
        "SDW",
        "Roast Beef & Horseradish Sandwich",
    ): f"{_WHITE}, beef ({{26-32}}%), sour cream, horseradish ({{2-4}}%), rocket, black pepper",
    (
        "SDW",
        "Hummus & Carrot Sandwich",
    ): f"{_MALTED}, cooked chickpeas ({{18-24}}%), carrot ({{16-20}}%), sesame seed paste, rapeseed oil, spinach, lemon juice, garlic",
    (
        "SDW",
        "Turkey & Cranberry Sandwich",
    ): f"{_MALTED}, cooked turkey breast ({{28-34}}%), cranberry ({{8-12}}%), sugar, lettuce, black pepper",
    (
        "SDW",
        "Smoked Salmon & Soft Cheese Sandwich",
    ): f"{_MALTED}, smoked salmon ({{22-28}}%), soft cheese ({{18-22}}%), lemon juice, dill, black pepper",
    (
        "SDW",
        "Mozzarella & Tomato Sandwich",
    ): f"{_WHITE}, mozzarella cheese ({{24-30}}%), tomato ({{18-22}}%), basil, olive oil, black pepper",
}

#: The intro sentence of each kind (``grocery_rows.INTRO``).
LUNCH_INTRO = {
    "Soup": "{name}, simmered in small pans and ready to heat for lunch.",
    "Dip": "{name}, made for scooping with bread, crisps or cut vegetables.",
    "Sandwich": "{name}, cut on the diagonal and packed for lunch on the go.",
}
