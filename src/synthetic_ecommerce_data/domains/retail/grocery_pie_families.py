"""Pies, a Bakery leaf beside Cakes (gen#1460): sweet pies on the shelf, savoury pies chilled.

Apple pies are among them, so the query ``apple pie`` names two categories, Apples and Pies, and
its last word names the product. Each family states its product count (``styles``), so it sits
outside every budget's total and adding it moves no other family's styles.
"""

# ruff: noqa: E501 -- one flavor and its recipe read better on one line than wrapped (data only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.grocery_model import F, Family

_FD = "Food & Drink"
_PIES = (_FD, "Bakery", "Pies")
#: The bakery brands (``grocery_families._BAKE``) bake the sweet pies, the ready-meal brands
#: (``grocery_families._MEAL``) the savoury ones, so each tier's brands join them too.
_BAKE = ("Crofter's Bakehouse", "Hearth & Table", "Wheatsheaf Lane")
_MEAL = ("Barrowby Kitchen", "Hearth & Table", "Pantry Mill")

#: Half of the sweet flavors are apple pies, so a build holds several for ``apple pie`` to find.
PIE_FAMILIES: tuple[Family, ...] = (
    Family("PIE", _PIES, "{line} {flavor}", "Pie", "pie", "Pie", "ambient", "DE", 3.0,
           ("550g", "6 pack"),
           (F("Bramley Apple Pie", "#7ab648", "GM"), F("Apple & Blackberry Pie", "#5a2a4a", "G"),
            F("Dutch Apple Pie", "#c98a3a", "GM"), F("Apple & Cinnamon Lattice Pie", "#b8572e", "GE"),
            F("Cherry Pie", "#a8203a", "G"), F("Mince Pie", "#6a3a2a", "GM"),
            F("Lemon Meringue Pie", "#f2d14b", "GME"), F("Pecan Pie", "#8a5a30", "GMET")),
           _BAKE, 0.0, item_g=60, may=((2, ""), (1, "T")), depth=True, styles=28, in_turn=True),
    Family("SVP", _PIES, "{line} {flavor}", "Pie", "pie", "Pie", "chilled", "CD", 2.4,
           ("200g", "550g"),
           (F("Steak Pie", "#7a3a2a", "Gx"), F("Steak & Ale Pie", "#5a2a1a", "Gx"),
            F("Chicken & Mushroom Pie", "#d9c08a", "GMx"), F("Chicken & Leek Pie", "#c8d08a", "GMx"),
            F("Minced Beef & Onion Pie", "#8a4a2a", "Gx"), F("Cheese & Onion Pie", "#f2c14b", "GME"),
            F("Pork Pie", "#c8905a", "Gpx")),
           _MEAL, 0.0, may=((3, ""), (1, "E")), depth=True, styles=24, in_turn=True),
)  # fmt: skip

#: Each flavor's own recipe, in the form of ``grocery_ingredients.HEAD``.
PIE_INGREDIENTS: dict[tuple[str, str], str] = {
    (
        "PIE",
        "Bramley Apple Pie",
    ): "apples ({34-40}%), wheat flour, sugar, palm oil, butter, water, modified maize starch, salt",
    (
        "PIE",
        "Apple & Blackberry Pie",
    ): "apples ({26-32}%), wheat flour, sugar, blackberries ({8-12}%), palm oil, water, modified maize starch, salt",
    (
        "PIE",
        "Dutch Apple Pie",
    ): "apples ({30-36}%), wheat flour, sugar, butter, sultanas ({6-9}%), palm oil, cinnamon, salt",
    (
        "PIE",
        "Apple & Cinnamon Lattice Pie",
    ): "apples ({30-36}%), wheat flour, sugar, palm oil, pasteurised egg, water, cinnamon, salt",
    (
        "PIE",
        "Cherry Pie",
    ): "morello cherries ({30-36}%), wheat flour, sugar, palm oil, water, modified maize starch, lemon juice, salt",
    (
        "PIE",
        "Mince Pie",
    ): "sugar, wheat flour, raisins ({10-14}%), sultanas ({8-12}%), apples, palm oil, vegetable suet, orange peel, butter, cinnamon, nutmeg",
    (
        "PIE",
        "Lemon Meringue Pie",
    ): "sugar, lemon curd ({22-28}%), wheat flour, butter, egg white, pasteurised egg, water, maize starch, salt",
    (
        "PIE",
        "Pecan Pie",
    ): "pecans ({16-22}%), golden syrup, sugar, wheat flour, butter, pasteurised egg, vanilla extract, salt",
    (
        "SVP",
        "Steak Pie",
    ): "beef ({28-34}%), wheat flour, water, palm oil, onion, modified maize starch, yeast extract, salt, black pepper",
    (
        "SVP",
        "Steak & Ale Pie",
    ): "beef ({26-32}%), wheat flour, water, palm oil, beer (water, barley malt) ({6-9}%), onion, modified maize starch, salt, black pepper",
    (
        "SVP",
        "Chicken & Mushroom Pie",
    ): "cooked chicken breast ({22-28}%), wheat flour, water, mushrooms ({8-12}%), palm oil, cream, butter, maize starch, salt, white pepper",
    (
        "SVP",
        "Chicken & Leek Pie",
    ): "cooked chicken breast ({20-26}%), wheat flour, water, leek ({8-12}%), palm oil, whole milk, butter, maize starch, salt, white pepper",
    (
        "SVP",
        "Minced Beef & Onion Pie",
    ): "beef ({24-30}%), wheat flour, water, onion ({8-12}%), palm oil, modified maize starch, yeast extract, salt, black pepper",
    (
        "SVP",
        "Cheese & Onion Pie",
    ): "wheat flour, cheddar cheese ({20-26}%), potato, onion ({10-14}%), palm oil, butter, pasteurised egg, water, salt, white pepper",
    (
        "SVP",
        "Pork Pie",
    ): "pork ({30-36}%), wheat flour, water, palm oil, gelatine, salt, white pepper, thyme",
}

#: The intro sentence of a pie (``grocery_rows.INTRO``).
PIE_INTRO = {"Pie": "{name}, baked in golden shortcrust pastry."}
