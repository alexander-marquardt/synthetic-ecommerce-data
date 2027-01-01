"""Bottled water, iced tea, energy drinks, kombucha and flavored milk (gen#1517, slice 2).

The second group of the gaps against Open Food Facts, which gave the list of kinds and how common
each is, and nothing else: every name, recipe and description here is written fresh. Each family
states its product count (``styles``), so adding it moves no other family's styles.
"""

# ruff: noqa: E501 -- one flavor and its recipe read better on one line than wrapped (data only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.grocery_model import F, Family

_FD = "Food & Drink"
#: The grocery brands that sell them. The soft drinks' brand is not one of them: when these kinds
#: were added it was "Vine & Valley", a real brand in Open Food Facts, since renamed (#1566).
COLD_DRINK_BRANDS = ("Freshfold", "Pantry Mill")

COLD_DRINK_FAMILIES: tuple[Family, ...] = (
    Family("WAT", (_FD, "Drinks", "Water"), "{line} {flavor}", "Bottled Water", "still_water", "Water", "ambient", "A", 0.7,
           ("500ml", "1L", "1.5L"),
           (F("Still Spring Water", "#3f8fc4"), F("Gently Sparkling Spring Water", "#2f9a8a"),
            F("Still Mineral Water", "#4a6fb0"), F("Gently Sparkling Mineral Water", "#2a7a9a"),
            F("Lemon & Lime Sparkling Water", "#a8b83a"), F("Raspberry Sparkling Water", "#c8406a"),
            F("Black Cherry Sparkling Water", "#7a2a4a"), F("Peach Still Water", "#e09a5a"),
            F("Cucumber & Mint Still Water", "#5a9a5a"), F("Orange & Mango Still Water", "#e0852e")),
           COLD_DRINK_BRANDS, 0.0, depth=True, styles=41,
           decoys=(("sparkling water", "Sparkling Brook", "Still Spring Water"),
                   ("lemon water", "Lemon Hollow", "Raspberry Sparkling Water"))),
    Family("ICT", (_FD, "Drinks", "Tea", "Iced Tea"), "{line} {flavor}", "Iced Tea", "iced_tea", "Iced Tea", "ambient", "BC", 1.4,
           ("500ml", "1L", "1.5L"),
           (F("Lemon Iced Tea", "#d9b82e"), F("Peach Iced Tea", "#e08a4a"),
            F("Raspberry Iced Tea", "#c03a5a"), F("Mango Iced Tea", "#e8a02e"),
            F("Green Iced Tea with Mint", "#5a9a5a"), F("Lime & Ginger Iced Tea", "#8aa83a"),
            F("Hibiscus Iced Tea", "#a82a4a"), F("Unsweetened Iced Tea", "#8a5a34", grade="A")),
           COLD_DRINK_BRANDS, 0.0, depth=True, styles=24,
           decoys=(("peach iced tea", "Peach Orchard", "Lemon Iced Tea"),
                   ("mint iced tea", "Mint Terrace", "Raspberry Iced Tea"))),
    Family("ENG", (_FD, "Drinks", "Energy Drinks"), "{line} {flavor}", "Energy Drink", "slim_can", "Energy", "ambient", "DE", 1.3,
           ("250ml", "355ml", "500ml"),
           (F("Original Energy Drink", "#2f5fb0"), F("Zero Sugar Energy Drink", "#5a6672", grade="C"),
            F("Citrus Energy Drink", "#b8b82a"), F("Tropical Energy Drink", "#e8862e"),
            F("Cherry Energy Drink", "#a82038"), F("Mango Energy Drink", "#e8a52a"),
            F("Blueberry Energy Drink", "#4a4a9a"), F("Watermelon Energy Drink", "#d9506a")),
           COLD_DRINK_BRANDS, 0.0, depth=True, styles=24,
           decoys=(("cherry energy drink", "Cherry Circuit", "Original Energy Drink"),
                   ("mango energy drink", "Mango Sprint", "Citrus Energy Drink"))),
    Family("KOM", (_FD, "Drinks", "Kombucha"), "{line} {flavor}", "Kombucha", "kombucha", "Kombucha", "chilled", "BC", 2.3,
           ("330ml", "500ml", "750ml"),
           (F("Original Kombucha", "#b8863a"), F("Ginger & Lemon Kombucha", "#d9a52e"),
            F("Raspberry Kombucha", "#c03a5a"), F("Hibiscus Kombucha", "#a82a5a"),
            F("Apple & Mint Kombucha", "#7a9a3a"), F("Passion Fruit Kombucha", "#d98a2a"),
            F("Blueberry Kombucha", "#5a4a8a"), F("Peach Kombucha", "#e0905a")),
           COLD_DRINK_BRANDS, 0.0, depth=True, styles=24,
           decoys=(("ginger kombucha", "Ginger Yard", "Raspberry Kombucha"),
                   ("apple kombucha", "Apple Loft", "Hibiscus Kombucha"))),
    Family("FMK", (_FD, "Drinks", "Flavored Milk"), "{line} {flavor}", "Flavored Milk", "flavored_milk", "Milk Drink", "chilled", "BC", 1.5,
           ("330ml", "500ml", "1L"),
           (F("Chocolate Milk", "#7a4a2e"), F("Strawberry Milk", "#d9607a"),
            F("Banana Milk", "#d9b83a"), F("Vanilla Milk", "#c9a85a"),
            F("Coffee Milk", "#8a6242"), F("Caramel Milk", "#c07a2e"),
            F("Raspberry Milk", "#b83a62"), F("Mint Chocolate Milk", "#3f8a6a")),
           COLD_DRINK_BRANDS, 0.0, base="M", depth=True, styles=24,
           decoys=(("chocolate milk", "Chocolate Corner", "Strawberry Milk"),
                   ("banana milk", "Banana Bay", "Vanilla Milk"))),
)  # fmt: skip

_MILK = "pasteurised semi-skimmed cows' milk ({88-93}%)"
_ENERGY = "taurine, acidity regulator (sodium citrate), caffeine, vitamins (niacin, b6, folic acid)"
_CULTURE = "live kombucha culture"

#: Each flavor's own recipe, in the form of ``grocery_ingredients.HEAD``.
COLD_DRINK_INGREDIENTS: dict[tuple[str, str], str] = {
    ("WAT", "Still Spring Water"): "spring water, calcium, magnesium, potassium, bicarbonate",
    ("WAT", "Gently Sparkling Spring Water"): "carbonated spring water, calcium, magnesium, potassium, bicarbonate",
    ("WAT", "Still Mineral Water"): "natural mineral water, calcium, magnesium, potassium, bicarbonate",
    ("WAT", "Gently Sparkling Mineral Water"): "carbonated mineral water, calcium, magnesium, potassium, bicarbonate",
    ("WAT", "Lemon & Lime Sparkling Water"): "carbonated spring water, lemon juice from concentrate, lime juice, natural flavoring, vitamin c",
    ("WAT", "Raspberry Sparkling Water"): "carbonated spring water, raspberry juice, citric acid, natural flavoring, vitamin c",
    ("WAT", "Black Cherry Sparkling Water"): "carbonated spring water, cherry juice from concentrate, citric acid, natural flavoring, vitamin c",
    ("WAT", "Peach Still Water"): "spring water, peach puree, citric acid, natural flavoring, vitamin c",
    ("WAT", "Cucumber & Mint Still Water"): "spring water, cucumber, mint extract, citric acid, natural flavoring, vitamin c",
    ("WAT", "Orange & Mango Still Water"): "spring water, orange juice from concentrate, mango puree, citric acid, natural flavoring, vitamin c",
    ("ICT", "Lemon Iced Tea"): "water, sugar, black tea extract, lemon juice from concentrate ({1-2}%), citric acid, natural flavoring",
    ("ICT", "Peach Iced Tea"): "water, sugar, black tea extract, peach puree ({1-2}%), citric acid, natural flavoring",
    ("ICT", "Raspberry Iced Tea"): "water, sugar, black tea extract, raspberry juice ({1-2}%), citric acid, natural flavoring",
    ("ICT", "Mango Iced Tea"): "water, sugar, black tea extract, mango puree ({1-2}%), citric acid, natural flavoring",
    ("ICT", "Green Iced Tea with Mint"): "water, sugar, green tea extract, mint extract, lime juice, citric acid",
    ("ICT", "Lime & Ginger Iced Tea"): "water, sugar, black tea extract, lime juice ({1-2}%), ginger extract, citric acid",
    ("ICT", "Hibiscus Iced Tea"): "water, sugar, black tea extract, hibiscus extract, citric acid, natural flavoring",
    ("ICT", "Unsweetened Iced Tea"): "water, black tea extract, citric acid, vitamin c, natural flavoring",
    ("ENG", "Original Energy Drink"): f"carbonated water, sugar, citric acid, {_ENERGY}, natural flavoring",
    ("ENG", "Zero Sugar Energy Drink"): f"carbonated water, citric acid, {_ENERGY}, sweeteners (sucralose, acesulfame k), natural flavoring",
    ("ENG", "Citrus Energy Drink"): f"carbonated water, sugar, orange juice from concentrate, lemon juice from concentrate, citric acid, {_ENERGY}",
    ("ENG", "Tropical Energy Drink"): f"carbonated water, sugar, pineapple juice from concentrate, passion fruit juice, citric acid, {_ENERGY}",
    ("ENG", "Cherry Energy Drink"): f"carbonated water, sugar, cherry juice from concentrate, citric acid, {_ENERGY}",
    ("ENG", "Mango Energy Drink"): f"carbonated water, sugar, mango puree, citric acid, {_ENERGY}",
    ("ENG", "Blueberry Energy Drink"): f"carbonated water, sugar, blueberry juice, citric acid, {_ENERGY}",
    ("ENG", "Watermelon Energy Drink"): f"carbonated water, sugar, watermelon juice, citric acid, {_ENERGY}",
    ("KOM", "Original Kombucha"): f"water, green tea, sugar, {_CULTURE}, natural flavoring",
    ("KOM", "Ginger & Lemon Kombucha"): f"water, green tea, sugar, {_CULTURE}, ginger ({{1-2}}%), lemon juice",
    ("KOM", "Raspberry Kombucha"): f"water, green tea, sugar, {_CULTURE}, raspberry juice ({{3-5}}%)",
    ("KOM", "Hibiscus Kombucha"): f"water, green tea, sugar, {_CULTURE}, hibiscus extract, lemon juice",
    ("KOM", "Apple & Mint Kombucha"): f"water, green tea, sugar, {_CULTURE}, apple juice ({{3-5}}%), mint",
    ("KOM", "Passion Fruit Kombucha"): f"water, green tea, sugar, {_CULTURE}, passion fruit juice ({{3-5}}%)",
    ("KOM", "Blueberry Kombucha"): f"water, green tea, sugar, {_CULTURE}, blueberry juice ({{3-5}}%)",
    ("KOM", "Peach Kombucha"): f"water, green tea, sugar, {_CULTURE}, peach puree ({{3-5}}%)",
    ("FMK", "Chocolate Milk"): f"{_MILK}, sugar, cocoa powder ({{1-2}}%), stabiliser (gellan gum), salt",
    ("FMK", "Strawberry Milk"): f"{_MILK}, sugar, strawberry puree ({{2-4}}%), stabiliser (gellan gum), natural flavoring",
    ("FMK", "Banana Milk"): f"{_MILK}, sugar, banana puree ({{2-4}}%), stabiliser (gellan gum), natural flavoring",
    ("FMK", "Vanilla Milk"): f"{_MILK}, sugar, vanilla extract, stabiliser (gellan gum), natural flavoring",
    ("FMK", "Coffee Milk"): f"{_MILK}, sugar, coffee extract ({{1-2}}%), stabiliser (gellan gum), natural flavoring",
    ("FMK", "Caramel Milk"): f"{_MILK}, sugar, caramelised sugar, stabiliser (gellan gum), salt, natural flavoring",
    ("FMK", "Raspberry Milk"): f"{_MILK}, sugar, raspberry puree ({{2-4}}%), stabiliser (gellan gum), natural flavoring",
    ("FMK", "Mint Chocolate Milk"): f"{_MILK}, sugar, cocoa powder ({{1-2}}%), mint extract, stabiliser (gellan gum), salt",
}  # fmt: skip

#: The intro sentence of each kind (``grocery_rows.INTRO``).
COLD_DRINK_INTRO = {
    "Bottled Water": "{name}, bottled for the desk, the gym bag and the dinner table.",
    "Iced Tea": "{name}, brewed, cooled and ready to pour over ice.",
    "Energy Drink": "{name}, a caffeinated can for long drives and late shifts.",
    "Kombucha": "{name}, tea fermented slowly until it turns tangy and lightly fizzy.",
    "Flavored Milk": "{name}, a cold milk drink to shake, open and sip.",
}

#: The storage sentence of a kind kept in the cupboard: the store's own one stands in Open Food Facts.
COLD_DRINK_STORAGE = {
    "Bottled Water": "Stand the bottles upright in a cupboard, away from the sun.",
    "Iced Tea": "Stand the bottles upright in a cupboard and chill one before you pour.",
    "Energy Drink": "Leave the cans in a cupboard and chill one before you open it.",
}
