"""The grocery catalog: Food & Drink styles whose SKUs are flavor x pack size (gen#154).

Usage::

    python3 -m synthetic_ecommerce_data.domains.retail.grocery --skus 10000 [--seed 0] [--out DIR]

prints the build's counts as JSON, checks every document against the output standard
(:func:`synthetic_ecommerce_data.core.standard.check_catalog`) and, with ``--out``,
writes ``nested.jsonl`` and ``flat.jsonl`` into DIR.

:func:`build` plants :data:`grocery_rows.ANCHORS` first, so every demo case exists at
any size. It then draws styles per family until the family holds its share of the
target SKUs. A style is a range name, a brand, an organic flag, its flavors, its packs
and its may-contain codes. A style whose family title names the flavor carries one
flavor; any other style carries several, as a selector. Each SKU states, from its own
flavor and pack:

- ``contains`` (the allergens its ingredients name) and ``may_contain`` (factory
  traces) over the seven allergens of :data:`grocery_rows.ALLERGENS`. "Free from X" is a
  query over these two, not a fact, so there is no ``free_from``;
- ``dietary``: Vegan (no milk, no egg, no animal ingredient), Vegetarian (no meat or
  fish), Gluten Free and Nut Free (the allergen neither contained nor traced),
  Organic (the style's flag, which its title also states), and Halal and Kosher (a
  certification drawn per product, :func:`certified`, kept by each variant that passes
  their rules: gen#1131);
- ``pack_size``, ``units_per_pack`` and the net weight or volume.

At product level, ``contains`` and ``may_contain`` are the union over the variants
and ``dietary`` the intersection. ``ingredients`` is the base
recipe every variant shares (the intersection, so at most 20 and possibly under 5); a
SKU carries its flavor's full 5 to 20 list. Fresh fruit and vegetables carry none. A
non-food overlap style (a cleaner, a body milk) carries a ``scent`` and none of the
food facts.

One drawing per style (``export.image_id``): a pack shape from the kit, or
:mod:`kit_grocery`'s ``bar`` and ``bag``.
"""

from __future__ import annotations

import argparse
import functools
import json
import random
import re
import zlib
from collections import Counter
from pathlib import Path
from typing import Any

from synthetic_ecommerce_data.core import standard
from synthetic_ecommerce_data.core.emit import write_jsonl
from synthetic_ecommerce_data.core.letter_case import sentence_case
from synthetic_ecommerce_data.domains.retail import (
    food_title_words,
    grocery_rows,
    kit_beer,  # noqa: E402 -- registers beer (gen#1127)
    kit_biscuits,  # noqa: E402,F401 -- registers sleeve
    kit_bread,  # noqa: E402,F401 -- registers loaf
    kit_chocolate,  # noqa: E402,F401 -- registers chocolate_box
    kit_drinks,  # noqa: E402,F401 -- registers wine_bottle (gen#1142)
    kit_grocery,  # noqa: E402,F401 -- registers bar and bag
    kit_pile_look,
    kit_punnet,  # noqa: E402,F401 -- registers punnet
    kit_snacks,  # noqa: E402,F401 -- registers snack_bag (gen#1515)
    kit_soft_drinks,  # noqa: E402,F401 -- registers soft_drink (gen#1127)
    line_grammar,
    range_ownership,
)
from synthetic_ecommerce_data.domains.retail.departments import (
    check as check_departments,
)
from synthetic_ecommerce_data.domains.retail.export import (
    NUMERIC_FACTS,
    drawing_id,
    standard_document,
)
from synthetic_ecommerce_data.domains.retail.grocery_bakery_chilled_families import (
    BAKERY_CHILLED_STORAGE,
)
from synthetic_ecommerce_data.domains.retail.grocery_cold_drink_families import COLD_DRINK_STORAGE
from synthetic_ecommerce_data.domains.retail.grocery_cupboard_families import (
    CUPBOARD_LABELS,
    CUPBOARD_STORAGE,
)
from synthetic_ecommerce_data.domains.retail.grocery_ingredients import (
    NUT_ALLERGENS,
    NUT_BASES,
    NUTS,
    allergen_value,
    base_value,
    facet_value,
    ingredients,
    shared,
    unmapped,
    with_nuts,
)
from synthetic_ecommerce_data.domains.retail.grocery_model import CERTIFICATION
from synthetic_ecommerce_data.domains.retail.grocery_rows import (
    ALLERGENS,
    ANCHORS,
    CUT_NOTES,
    DECOY_ANCHORS,
    FAMILIES,
    INTRO,
    INTRO_MULTI,
    LINES,
    OWNERS,
    PACKS_PER_STYLE,
    F,
    Family,
    chocolate_of,
)
from synthetic_ecommerce_data.domains.retail.grocery_snack_gap_families import (
    SNACK_GAP_LABELS,
    SNACK_GAP_STORAGE,
)
from synthetic_ecommerce_data.domains.retail.kit_bakery_chilled import (
    SKU_PARAMS as BAKERY_CHILLED_PARAMS,
)
from synthetic_ecommerce_data.domains.retail.kit_cold_drinks import SKU_PARAMS as COLD_DRINK_PARAMS
from synthetic_ecommerce_data.domains.retail.kit_cupboard import SKU_PARAMS as CUPBOARD_PARAMS
from synthetic_ecommerce_data.domains.retail.kit_dairy import SKU_PARAMS as DAIRY_PARAMS
from synthetic_ecommerce_data.domains.retail.kit_lunch import SKU_PARAMS as LUNCH_PARAMS
from synthetic_ecommerce_data.domains.retail.kit_produce import sku_pile
from synthetic_ecommerce_data.domains.retail.kit_snack_gaps import SKU_PARAMS as SNACK_GAP_PARAMS
from synthetic_ecommerce_data.domains.retail.range_ownership import Deal
from synthetic_ecommerce_data.domains.retail.variants import attr, drawing, product

HERE = Path(__file__).resolve().parent


TARGET = 10_000
ORGANIC_SHARE = 0.12
#: Seeds where in its true words a brand's model starts (gen#729); a seed that keeps every build's
#: food styles and SKUs at or above what the numbered titles gave.
ENDING_SALT = "q"
#: The word overlap (Jaccard, over brand and title) at which two same-leaf food listings read as
#: one; ``scale.NEAR_DUPLICATE_JACCARD`` is this value (gen#665).
NEAR_DUPLICATE_JACCARD = 0.8
ATTEMPTS = 40
#: The 50K tier (gen#376) has a larger pool of titles to miss on, so a family gives up later.
TIER_ATTEMPTS = 400
STORAGE_TEXT = {
    "ambient": "Store in a cool, dry place.",
    "chilled": "Keep refrigerated.",
    "frozen": "Keep frozen.",
}
#: A fresh fruit variety -> the kit fruit that draws it (``kit_produce.FRUIT``).
FRUIT = {"Unwaxed Lemons": "lemon", "Lemons": "lemon", "Meyer Lemons": "lemon",
         "Oranges": "orange", "Blood Oranges": "orange", "Orange Segments": "orange",
         "Easy Peelers": "clementine", "Gala Apples": "apple", "Bramley Apples": "apple",
         "Braeburn Apples": "apple", "Fuji Apples": "apple",
         "Limes": "lime", "Unwaxed Limes": "lime", "Key Limes": "lime",
         "Ripe Strawberries": "strawberry", "Large Strawberries": "strawberry",
         "Spanish Strawberries": "strawberry", "Sweet Strawberries": "strawberry",
         "Ruby Red Grapefruit": "grapefruit", "Pink Grapefruit": "grapefruit",
         "White Grapefruit": "grapefruit", "Mandarins": "mandarin",
         "Easy Peel Mandarins": "mandarin", "Baby Mandarins": "mandarin",
         "Clementines": "clementine", "Seedless Clementines": "clementine",
         "Spanish Clementines": "clementine", "Satsumas": "satsuma",
         "Seedless Satsumas": "satsuma", "Easy Peel Satsumas": "satsuma",
         "Ripe Raspberries": "raspberry", "Sweet Raspberries": "raspberry",
         "Large Raspberries": "raspberry", "Plump Blueberries": "blueberry",
         "Sweet Blueberries": "blueberry", "Large Blueberries": "blueberry",
         "Juicy Blackberries": "blackberry", "Sweet Blackberries": "blackberry",
         "Large Blackberries": "blackberry",
         "Red Seedless Grapes": "grape", "Green Seedless Grapes": "grape",
         "Black Seedless Grapes": "grape", "Sweet Red Grapes": "grape",
         "Crisp Green Grapes": "grape", "Midnight Black Grapes": "grape",
         "Vine Ripened Tomatoes": "tomato", "Baby Plum Tomatoes": "tomato",
         "Large Beef Tomatoes": "tomato", "Sweet Salad Tomatoes": "tomato",
         "Large Brown Onions": "onion", "Sweet Red Onions": "onion", "Crisp White Onions": "onion",
         "Mild Spanish Onions": "onion", "Maris Piper Potatoes": "potato",
         "Baby New Potatoes": "potato", "King Edward Potatoes": "potato",
         "Large Baking Potatoes": "potato", "Large Loose Carrots": "carrot",
         "Sweet Baby Carrots": "carrot", "Washed Chantenay Carrots": "carrot",
         "Crunchy Rainbow Carrots": "carrot", "Ripe Fairtrade Bananas": "banana",
         "Large Ripe Bananas": "banana", "Sweet Baby Bananas": "banana",
         "Loose Ripe Bananas": "banana", "Sweet Red Cherries": "cherry",
         "Large Dark Cherries": "cherry", "Ripe British Cherries": "cherry",
         "Juicy Morello Cherries": "cherry"}  # fmt: skip

#: Product entries that are a union over the flavors, so a flat SKU must not inherit them.
UNIONED = frozenset({"contains", "may_contain"})
#: Entries that are an allergen warning or a pack claim: facets, but never search text.
WARNINGS = frozenset({"contains", "may_contain", "dietary"})
#: A flavor whose pack label differs from its family's: the honey jar reads Honey, not Clear Honey.
LABELS = {("HON", "Clear Honey"): "Honey", ("HON", "Set Honey"): "Honey"}
LABELS |= CUPBOARD_LABELS
LABELS |= SNACK_GAP_LABELS
#: A flavor whose pack is not its family's: butter is a foil-wrapped block, a spread a tub.
SHAPES = {
    ("BUT", "Salted Butter"): "butter_block",
    ("BUT", "Unsalted Butter"): "butter_block",
    ("BUT", "Spreadable Butter"): "lidded_tub",
    ("BUT", "Plant Spread"): "lidded_tub",
    ("PNT", "Chocolate Peanut Butter Cups"): "peanut_butter_cups",
    ("PNT", "Chocolate Coated Peanuts"): "chocolate_bag",
}
#: The chocolate shapes a SKU draws at its own weight, in its own chocolate (gen#1125).
CHOCOLATE_SHAPES = frozenset(
    {
        "chocolate_bar",
        "chocolate_box",
        "chocolate_bag",
        "hot_chocolate",
        "chocolate_orange",
        "peanut_butter_cups",
    }
)
#: What a punnet holds, by the VEG or PEP variety (``kit_punnet.PRODUCE`` or ``MIXED``).
PUNNET = {
    "Cherry Tomatoes": "tomato",
    "Baby Carrots": "carrot",
    "Mint": "herb",
    "Button Mushrooms": "mushroom",
    "Green Beans": "bean",
    "Sweet Peppers": "pepper",
    "Baby Spinach": "herb",
    # PEP's peppers, each in its own color (#1512)
    "Green Peppers": "green_pepper", "Green Bell Peppers": "green_pepper",
    "Red Peppers": "pepper", "Red Bell Peppers": "pepper",
    "Yellow Peppers": "yellow_pepper", "Yellow Bell Peppers": "yellow_pepper",
    "Mixed Peppers": "mixed_pepper",
}  # fmt: skip
#: A wine family's bottle style (``kit_drinks.STYLES``), which its ``wine_bottle`` draws (gen#1127).
WINE_STYLES = {
    "WRD": "red", "WWH": "white", "WRS": "rose", "WSP": "sparkling", "WCH": "champagne",
    "FPT": "port", "FSY": "sherry", "FVM": "vermouth",
}  # fmt: skip
#: What a soft drink family's 330ml single is sold in (``kit_soft_drinks.container``): a brewed
#: ginger beer in a glass bottle; any other line's 330ml in a can (gen#1127).
SMALL_DRINK = {"GNB": "glass"}
#: A beer family's line (``kit_beer.container``): whether it is sold in cans or bottles, and its
#: bottles' glass: a pale ale in brown glass, a fruit beer in clear, a cider or perry in green
#: (its 2L a PET bottle; gen#1127).
BEER_LINES = {
    "BLG": ("can", "brown"), "BSO": ("can", "brown"), "BAF": ("can", "brown"),
    "BPA": ("bottle", "brown"), "BFR": ("bottle", "clear"),
    "CDR": ("bottle", "green"), "PRY": ("bottle", "green"),
}  # fmt: skip
#: Where a title's noun phrase ends (the honesty test's rule: "Tuna in Spring Water" is tuna).
_CUT = re.compile(r",|\d| for | with | of | in | to ")
LABEL_CHARS = 14
#: Words that modify the noun after them: a label never starts on one ("Free Penne").
DANGLING = frozenset({"Free", "Low", "No", "Reduced", "Light"})
#: Phrases kept whole past :data:`LABEL_CHARS`: "Selection" alone names no product.
WHOLE = frozenset({"Chocolate Selection", "Chocolate Orange"})

_PACK = re.compile(r"^(?:(\d+) x )?([\d.]+) ?(g|kg|ml|L|pint)$")
_COUNT = re.compile(r"^(\d+) (pack|bags)$")
_UNIT = {"g": ("g", 1), "kg": ("g", 1000), "ml": ("ml", 1), "L": ("ml", 1000), "pint": ("ml", 568)}


def parse_pack(label: str) -> dict[str, Any]:
    """``"4 x 35g"`` -> units 4, 140 g net; ``"6 pack"`` -> units 6; ``"Single"`` -> 1."""
    if m := _PACK.match(label):
        units = int(m[1] or 1)
        kind, factor = _UNIT[m[3]]
        net = round(units * float(m[2]) * factor, 1)
        net = int(net) if net == int(net) else net
        key = "net_weight_g" if kind == "g" else "net_volume_ml"
        return {"pack_size": label, "units_per_pack": units, key: net}
    if m := _COUNT.match(label):
        return {"pack_size": label, "units_per_pack": int(m[1])}
    if label in ("Single", "10 inch", "12 inch"):
        return {"pack_size": label, "units_per_pack": 1}
    raise ValueError(f"unknown pack {label!r}")


def stocked(fam: Family, packs: list[str], index: int) -> list[str]:
    """The packs style number ``index`` of ``fam`` sells: all of them, or the window of
    :data:`PACKS_PER_STYLE` packs that starts at ``index`` and wraps (kept in the family's
    order), so the family's styles together span every pack (gen#347)."""
    n = PACKS_PER_STYLE.get(fam.code, len(packs))
    if n >= len(packs):
        return packs
    return [packs[i] for i in sorted((index + k) % len(packs) for k in range(n))]


def _size(pack: dict[str, Any], item_g: float = 0.0) -> float:
    """A pack's size for pricing. A count pack of a family that declares ``item_g`` counts in
    grams (items x item weight), so a "1kg" pack sits beside "Single" as about 14 limes."""
    if item_g and "net_weight_g" not in pack:
        return pack["units_per_pack"] * item_g
    return float(pack.get("net_weight_g") or pack.get("net_volume_ml") or pack["units_per_pack"])


def _price(fam: Family, pack: dict, first: dict, flavor_i: int, brand: str) -> float:
    """The family's first-pack price, scaled by pack size (economies of scale), the
    flavor's step and the brand's tier, on a 5p point ending in 9 above a pound."""
    ratio = _size(pack, fam.item_g) / _size(first, fam.item_g)
    p = fam.price * ratio**0.8 * (1 + 0.05 * (flavor_i % 3))
    p *= 0.92 if OWNERS[brand] == "own" else 1.1
    p = max(0.35, round(p * 20) / 20)
    return round(p - 0.01, 2) if p >= 1 and round(p * 100) % 10 == 0 else p


def allergens(fam: Family, flavor: F, may_codes: str) -> dict[str, list[str]]:
    """One variant's ``contains`` and ``may_contain``, in ALLERGENS order."""
    have = set(fam.base) | {c for c in flavor.codes if c.isupper()}
    may = set(may_codes) - have
    pick = lambda codes: [ALLERGENS[c] for c in ALLERGENS if c in codes]  # noqa: E731
    return {
        "contains": pick(have),
        "may_contain": pick(may),
    }


#: An alcohol an ingredient names: a drink, or a food made with one. A vinegar is none (gen#1131).
_ALCOHOL = re.compile(
    r"\b(?:wine|beer|lager|stout|cider|perry|mead|rum|brandy|cognac|whisky|whiskey|bourbon"
    r"|vodka|gin|liqueur|sherry|port wine|champagne|prosecco|kirsch|sake)\b(?! vinegar)",
    re.IGNORECASE,
)


def certified(fam: Family, pid: str) -> frozenset[str]:
    """The certifications product ``pid`` holds as a line: Halal and Kosher, each drawn once from
    the product id at its category's :data:`CERTIFICATION` share, so every SKU of the line holds
    the same draw. A variant then keeps only what :func:`dietary`'s rules allow (gen#1131)."""
    shares = CERTIFICATION.get((fam.path[1], fam.path[2]) if len(fam.path) > 2 else (), (0, 0))
    return frozenset(
        name
        for name, share in zip(("Halal", "Kosher"), shares, strict=True)
        if zlib.crc32(f"{name}:{pid}".encode()) % 100 < share
    )


def alcoholic(fam: Family, flavor: F, listed: list[str] | None) -> bool:
    """A drink of the Beer, Wine & Spirits aisle, one with a strength, or a food whose
    ingredients name an alcohol (gen#1131)."""
    return (
        fam.path[1] == "Beer, Wine & Spirits"
        or flavor.abv is not None
        or any(_ALCOHOL.search(i) for i in listed or ())
    )


def dietary(flavor: F, facts: dict[str, list[str]], organic: bool,
            certs: frozenset[str] = frozenset(), alcohol: bool = False) -> list[str]:  # fmt: skip
    """One variant's dietary labels, from its allergens, its animal flags and the line's
    certifications ``certs``: never Halal on pork (``p``) or alcohol, never Kosher on pork,
    shellfish (``s``) or meat (``x``, not fish) with milk (gen#1131)."""
    have, traced = set(facts["contains"]), set(facts["contains"]) | set(facts["may_contain"])
    flags = set(flavor.codes)
    out = []
    if not {"Milk", "Egg"} & have and not {"h", "x"} & flags:
        out.append("Vegan")
    if "x" not in flavor.codes:
        out.append("Vegetarian")
    if "Gluten" not in traced:
        out.append("Gluten Free")
    if "Milk" not in traced:
        out.append("Dairy Free")
    if not {"Peanuts", "Tree Nuts"} & traced:
        out.append("Nut Free")
    if organic:
        out.append("Organic")
    if "Halal" in certs and "p" not in flags and not alcohol:
        out.append("Halal")
    meat = "x" in flags and "Fish" not in have
    if "Kosher" in certs and not {"p", "s"} & flags and not (meat and "Milk" in have):
        out.append("Kosher")
    return out


def _union(lists) -> list[str]:
    return list(dict.fromkeys(v for lst in lists for v in lst))


def _common(lists) -> list[str]:
    lists = list(lists)
    return [v for v in lists[0] if all(v in lst for lst in lists[1:])]


def _available(packs: list[dict]) -> str:
    """ "Available as 100g, 4 x 35g and 200g.": the pack sizes in a sentence, never a field list."""
    sizes = [p["pack_size"].replace("Single", "single") for p in packs]
    if len(sizes) == 1:
        return f"Sold as {sizes[0]}."
    return f"Available as {', '.join(sizes[:-1])} and {sizes[-1]}."


#: The kinds that filled the gaps against Open Food Facts (gen#1517): their own storage
#: sentences, and the shapes that draw each SKU's flavor and size.
OWN_STORAGE = COLD_DRINK_STORAGE | BAKERY_CHILLED_STORAGE | CUPBOARD_STORAGE | SNACK_GAP_STORAGE
GAP_PARAMS = (
    LUNCH_PARAMS | COLD_DRINK_PARAMS | BAKERY_CHILLED_PARAMS | CUPBOARD_PARAMS | SNACK_GAP_PARAMS
)


def _description(fam: Family, flavors: list[F], packs: list[dict], skus: list[dict]) -> str:
    """One sentence of copy for the product, then its pack sizes, then the storage and allergen
    lines (gen#449: the old text was the fields read back, "Pineapple, in 1L, 330ml.")."""
    names = [f.name for f in flavors]
    if not fam.food:
        noun = fam.noun or (
            "multi-surface spray that cuts through grease"
            if fam.axis == "scent" and fam.department.startswith("Cleaning")
            else "light body milk that absorbs quickly"
        )
        scent = names[0].lower()
        closing = fam.fits.format(x=scent) if fam.fits else f"Scented with {scent}."
        return f"A {noun}. {closing} {_available(packs)}"
    if len(names) > 1:
        head = f"{INTRO_MULTI[fam.product_type]} Includes {', '.join(names[:-1])} and {names[-1]}."
    else:
        name = f"{fam.brands[0]} {names[0]}" if fam.brand_range else names[0]
        head = INTRO[fam.product_type].format(name=name)
    out = [head]
    if len(names) == 1 and (fam.code, names[0]) in CUT_NOTES:
        out.append(CUT_NOTES[fam.code, names[0]])
    out.append(_available(packs))
    out.append(OWN_STORAGE.get(fam.product_type) or STORAGE_TEXT[fam.storage])
    # The text is the style's and the allergens are each SKU's: a line names only what every SKU
    # holds, so a Nut Free flavor never reads "Contains: Peanuts" for another flavor's (#913).
    contains = _common(s.get("contains", []) for s in skus)
    held = _common([*s.get("contains", []), *s.get("may_contain", [])] for s in skus)
    may = [a for a in ALLERGENS.values() if a in held and a not in contains]
    if contains:
        out.append(f"Contains: {', '.join(contains)}.")
    if may:
        out.append(f"May contain: {', '.join(may)}.")
    if "Vegan" in _common(s.get("dietary", []) for s in skus):
        out.append("Suitable for vegans.")
    return " ".join(out)


def pack_label(title: str, head: str) -> str:
    """The word a pack carries: the title's product noun phrase after the range name, cut where
    the phrase ends, its last two words when they fit :data:`LABEL_CHARS` ("Cereal Bars", "Tikka
    Masala"). It ends in the title's product noun, never a category fragment, and never starts
    on a modifier: "Gluten Free Penne" is "Penne", "Chocolate Selection" stays whole."""
    words = _CUT.split(title.removeprefix(head).strip())[0].split()
    label = words[-1]
    if len(words) > 1 and words[-2] not in {"&", "and"} | DANGLING:
        two = f"{words[-2]} {label}"
        label = two if len(two) <= LABEL_CHARS or two in WHOLE else label
    return label


def _drawing(
    fam: Family,
    flavors: list[F],
    pid: str,
    packs: list[dict],
    title: str,
    head: str,
    lead: str = "",
    ending: str = "",
) -> dict:
    """One style's drawing: the first flavor's color, the title's noun, and the marks that make
    a sibling's picture differ: the range name and a band of the style's flavor colors."""
    lead = lead or head  # what the title starts with: the range, or the brand and the range
    flavor, pack = flavors[0], packs[0]
    color = (flavor.name, "solid", flavor.hex, "#ffffff")
    marks = {"line": head, "chips": ",".join(f.hex for f in flavors)}
    if ending:  # two rounds of one model draw apart by the word the title ends on (gen#729)
        marks["ending"] = ending
    shape = SHAPES.get((fam.code, flavor.name), fam.shape)
    if fam.shape == "produce_pile":
        # the first pack's pile; each other SKU draws its own (pack_copies.pile_count, gen#1111)
        weights = [p["net_weight_g"] for p in packs if "net_weight_g" in p]
        fruit = FRUIT[flavor.name]  # the kind its title names wins over the id (gen#1387)
        params = sku_pile(fruit, pid, pack, weights, kit_pile_look.kind_of(fruit, title))
        return drawing(shape, color, pack_label(title, lead), **params)
    label = LABELS.get((fam.code, flavor.name)) or pack_label(title, lead)
    if shape == "pizza":  # a SKU draws its own flavour and size (export.drawing_spec, gen#604)
        marks |= {"flavor": flavor.name, "pack_size": pack["pack_size"]}
    if shape in CHOCOLATE_SHAPES:  # a SKU draws its own weight or its multipack (gen#1125)
        marks["pack_size"] = pack["pack_size"]
        if choc := chocolate_of(flavor):  # the chocolate is its own, not the flavour's color
            marks["chocolate"] = choc
    if shape == "chocolate_bag":  # a sharing bag shows the buttons, peanuts or bites it holds
        marks["piece"] = next(
            (p for w, p in (("Buttons", "buttons"), ("Peanuts", "peanuts")) if w in flavor.name),
            "bites",
        )
    if shape in GAP_PARAMS:  # a SKU draws its own flavor and size (gen#1517)
        marks |= {"flavor": flavor.name, "pack_size": pack["pack_size"]}
    if shape == "snack_bag":  # a bag shows the nuts or popcorn it holds and its size (gen#1515)
        marks |= {"snack": flavor.name, "pack_size": pack["pack_size"]}
    if shape in DAIRY_PARAMS:  # a SKU draws its own fat level and size (gen#1128)
        own = {"flavor": flavor.name, "pack_size": pack["pack_size"]}
        marks |= {k: own[k] for k in DAIRY_PARAMS[shape]}
    if shape == "punnet":
        marks |= {"produce": PUNNET[flavor.name], "seed": pid}  # its own produce (gen#1311)
    if shape == "loaf":  # a loaf is drawn by its crust and the form its line names (gen#1126)
        marks |= {"flavor": flavor.name, "form": kit_bread.form_of(head, flavor.name)}
    if shape == "wine_bottle":  # each SKU draws its own size against the line's largest (gen#1127)
        largest = max(packs, key=_size)["pack_size"]
        marks |= {"wine": WINE_STYLES[fam.code], "pack_size": pack["pack_size"], "largest": largest}
    if shape == "soft_drink":  # each SKU its own flavor and pack (gen#1127)
        singles = [p for p in packs if " x " not in p["pack_size"]] or packs
        largest = max(singles, key=_size)["pack_size"]
        marks |= {"flavor": flavor.name, "pack_size": pack["pack_size"], "largest": largest,
                  "small": SMALL_DRINK.get(fam.code, "can")}  # fmt: skip
        if fam.brand_range:  # printed in the brand's own label (#1462)
            marks["livery"] = fam.brands[0]
    if shape == "beer":  # each SKU its own pack, in its line's cans or bottles (gen#1127)
        sold_in, glass = BEER_LINES[fam.code]
        singles = [p for p in packs if kit_beer.container(p["pack_size"], sold_in)[1] == 1]
        bottles = [p for p in singles if kit_beer.container(p["pack_size"], sold_in)[0] != "can"]
        largest = max(bottles, key=_size)["pack_size"] if bottles else ""
        marks |= {"pack_size": pack["pack_size"], "largest": largest, "sold_in": sold_in,
                  "glass": glass}  # fmt: skip
    return drawing(shape, color, label, **marks)


def _abv_text(pid: str, flavor: F) -> str:
    """A beer's strength as a title suffix (" 4.8%") for about half the styles, else "".
    It trails the noun: :func:`pack_label` cuts a label at the first digit. Real titles are
    inconsistent here (some state it, some leave it to the can), so the choice is the id's."""
    if flavor.abv is None or zlib.crc32(f"abv:{pid}".encode()) % 2:
        return ""
    return f" {flavor.abv:g}%"


def style(fam: Family, pid: str, line: str, brand: str, flavors: list[F], packs: list[str],
          may_codes: str, organic: bool, grade: str, turn: int = 0) -> dict:  # fmt: skip
    """One style's record (the retail build's shape, for :func:`export.standard_document`).

    ``turn`` is how far past its model words a food style's slot went (:meth:`Deal.round`): the
    title then ends on the ingredient or claim of that turn that its recipe backs, or on none."""
    check_departments([fam.department], pid)
    parsed = [parse_pack(p) for p in packs]
    first = parse_pack(fam.packs[0])
    skus = []
    certs = certified(fam, pid) if fam.food else frozenset()
    for flavor in flavors:
        fi = fam.flavors.index(flavor)
        food: dict[str, list[str]] = {}
        listed = ingredients(fam.code, flavor.name, pid) if fam.food else None
        if fam.food:
            facts = allergens(fam, flavor, may_codes)
            drink = alcoholic(fam, flavor, listed)
            food = {**facts, "dietary": dietary(flavor, facts, organic, certs, drink)}
        for pack in parsed:
            sku = {fam.axis: flavor.name, **pack, **{k: v for k, v in food.items() if v}}
            if listed:
                sku["ingredients"] = listed
            skus.append(sku | {"price": _price(fam, pack, first, fi, brand), "in_stock": True})
    # Two in three food styles lead with the brand, then the model (gen#665); the rest keep the
    # range alone, as the other families do.
    # A decoy's range (#1517) is no dealt word, so it always follows its brand, never reads as one.
    owned = fam.models or line in {name for _query, name, _flavor in fam.decoys}
    head = f"{brand} {line}" if fam.food and (owned or line_grammar.brand_led(pid)) else line
    head = brand if fam.brand_range else head  # the brand is the range (#1462)
    head = f"{head} Organic" if organic else head
    title = fam.title.format(line=head, flavor=flavors[0].name, abv=_abv_text(pid, flavors[0]))
    ending = ""
    if turn:
        lists = [s["ingredients"] for s in skus if "ingredients" in s]
        words = food_title_words.true_words(
            fam.product_type, title, [f.name for f in flavors], lists
        )
        # A brand's model starts at a place of its own, so one true word is not every title's.
        start = zlib.crc32(f"{brand} {line}{ENDING_SALT}".encode())
        # A word that names a flavor of the family is no ending ("Sea Salt" is a crisps flavor),
        # so the pick moves on to the next true word.
        said = " ".join(f.name for f in fam.flavors).casefold()
        first = (start + turn - 1) % len(words) if words else 0
        order = [words[(first + k) % len(words)] for k in range(len(words))]
        words = [w for w in order if w.removeprefix("with ").casefold() not in said]
        if words:
            ending = words[0]
            title = f"{title} {ending}"
    lead = head
    if line_grammar.FAMILIES.get(fam.product_type) in line_grammar.CARE:
        lead = f"{brand} {head}"  # a cleaning or beauty title leads with its brand (gen#666)
        title = f"{brand} {title}"
    attrs = [attr("line", "Line", line)]  # the range the title leads with (gen#623)
    attrs += [attr(fam.axis, fam.axis_name or fam.axis.capitalize(), f.name) for f in flavors]
    attrs += [attr("pack_size", "Pack size", p) for p in packs]
    if flavors[0].abv is not None:  # a beer's strength: always an attribute, in some titles
        attrs.append(attr("abv", "ABV (%)", flavors[0].abv))
    for key, name, value in dict.fromkeys(x for f in flavors for x in f.extras):
        attrs.append(attr(key, name, value))  # a wine's grape and country, a fruit's origin
    if fam.food:
        contains = _union(s.get("contains", []) for s in skus)
        may = [a for a in _union(s.get("may_contain", []) for s in skus) if a not in contains]
        attrs += [attr("contains", "Contains", a) for a in contains]
        attrs += [attr("may_contain", "May contain", a) for a in may]
        attrs += [
            attr("dietary", "Dietary", d) for d in _common(s.get("dietary", []) for s in skus)
        ]
        attrs += [
            attr("storage", "Storage", fam.storage),
            attr("nutrition_grade", "Nutrition grade", f"Grade {grade}"),
        ]
    base = shared([s["ingredients"] for s in skus]) if "ingredients" in skus[0] else None
    extra = {"ingredients": base} if base is not None else {}
    h = zlib.crc32(pid.encode())
    prices = [s["price"] for s in skus]
    path = fam.path_of(flavors)
    return product(
        pid, skus, {},
        title=title, brand=brand, brand_owner=OWNERS[brand], department=[fam.department],
        product_type=fam.product_type, category_path=list(path), category_leaf=path[-1],
        description=_description(fam, flavors, parsed, skus), attributes=attrs,
        drawing=_drawing(fam, flavors, pid, parsed, title, head, lead, ending),
        collections=[], currency="GBP",
        audience="baby" if fam.code == "BAB" else "adult",
        sold_last_5_days=5 + h % 90, rating=round(3.8 + (h >> 8) % 11 / 10, 1),
        review_count=3 + (h >> 16) % 400, price_min=min(prices), price_max=max(prices), **extra,
    )  # fmt: skip


def _single(fam: Family) -> bool:
    return "{flavor}" in fam.title


def _weighted(rng: random.Random, options: tuple[tuple[int, str], ...]) -> str:
    return rng.choices([o for _, o in options], [w for w, _ in options])[0]


def budgets(skus: int) -> dict[str, int]:
    """Each family's SKU budget for a build of ``skus``."""
    # A depth family is sized against the core families' weight and drawn from its own stream,
    # so adding one never moves a core family's budget, ids or draws (gen#154). The tier
    # (gen#376) shares ``skus`` over every family, so the total is the target.
    # A one-brand family with its own range words (#1380) is outside the total at every size,
    # and keeps its build-size share in the tier too: its few flavors hold no more titles.
    shared = [f for f in FAMILIES if not (f.models or f.styles)]
    total = sum(f.weight for f in shared if skus > TARGET or not f.depth)
    core = sum(f.weight for f in shared if not f.depth)
    return {
        # A family that states its own count (#1517) holds it from TARGET up, a share of it below.
        f.code: max(1, round(f.styles * len(f.packs) * min(1, skus / TARGET)))
        if f.styles
        else max(1, round(min(skus, TARGET) * f.weight / core))
        if f.models
        else max(1, round(skus * f.weight / total))
        for f in FAMILIES
    }


@functools.cache
def range_names() -> Deal:
    """The grocery half of the range-name pool, dealt over every grocery brand (gen#623): the
    range a brand's styles lead with is one it owns and no other brand carries. The deal holds
    the append-only ``range_ownership.GROCERY`` roster, so a grocery brand new to the build must
    be appended to it and moves no other grocery brand's names (#1052)."""
    brands = {b for f in FAMILIES if not f.models for b in f.brands}
    brands |= {b for extra in grocery_rows.TIER_BRANDS.values() for b in extra}
    reserved = {w for b in brands for w in re.findall(r"[A-Za-z]+", b)}
    return Deal("grocery", brands, reserved, roster=range_ownership.GROCERY)


@functools.cache
def care_names(kind: str) -> line_grammar.Deal:
    """The grocery half of a cleaning or beauty family's model words, dealt over the grocery
    brands that sell it (gen#666): "Soapwell Total Lemon Floor Cleaner". The scale build deals
    the other half, so a word belongs to one brand across both."""
    brands = {
        b
        for f in FAMILIES
        if line_grammar.FAMILIES.get(f.product_type) == kind
        for b in (*f.brands, *grocery_rows.TIER_BRANDS.get(f.brands, ()))
    }
    return line_grammar.Deal(kind, brands, {}, "grocery")


@functools.cache
def food_names(food: str) -> line_grammar.Deal:
    """The grocery half of a food family's model words (gen#665), dealt over the brands of the
    family's grocery kinds (the tier's too), so a model word is one brand's."""
    brands: set[str] = set()
    for f in FAMILIES:
        if f.food and not f.models and line_grammar.FAMILIES[f.product_type] == food:
            brands |= {*f.brands, *grocery_rows.TIER_BRANDS.get(f.brands, ())}
    return line_grammar.Deal(food, brands, {}, "grocery")


def build(skus: int = TARGET, seed: int = 0) -> list[dict]:
    """The grocery records: the anchors, then each family's share of ``skus``.

    A build of more than :data:`TARGET` SKUs is the 50K tier (gen#376): it draws its range names
    from :data:`LINES` plus ``grocery_rows.TIER_LINES``, its brands from the family's own plus
    ``grocery_rows.TIER_BRANDS``, and gives every family its share of ``skus``, from a stream of
    its own. ``build()`` and any build of ``TARGET`` or fewer read none of it, so no 10K style, id
    or draw moves.
    """
    tier = skus > TARGET
    slots = len(LINES) + (len(grocery_rows.TIER_LINES) if tier else 0)
    owned = range_names().owned
    attempts = TIER_ATTEMPTS if tier else ATTEMPTS
    rng = random.Random(f"grocery:{seed}")
    fams = {f.code: f for f in FAMILIES}
    budget = budgets(skus)
    held: Counter[str] = Counter()
    titles: set[str] = set()
    listed: dict[str, list[frozenset[str]]] = {}
    recs: list[dict] = []

    def add(fam: Family, slot: int, brand: str, flavors: list[F], packs: list[str], may: str,
            organic: bool, decoy: bool = False, named: str = "") -> bool:  # fmt: skip
        grade = flavors[0].grade or (rng.choice(fam.grades) if fam.grades else "")
        packs = stocked(fam, packs, held[fam.code + "#"])
        pid = f"GRC-{fam.code}-{held[fam.code + '#'] + 1:04d}"
        kind = line_grammar.FAMILIES.get(fam.product_type)
        turn = 0
        if named:  # a decoy's range is named for a word of its query (#1517)
            model = named
        elif fam.models:
            # A one-brand family names a style from its own words (#1380), so no dealt word moves.
            model = fam.models[slot % len(fam.models)]
        elif fam.food:
            deal = food_names(line_grammar.FAMILIES[fam.product_type])
            model = deal.owned(brand, slot, fam.product_type)
            # A planted decoy keeps the short title its rank test reads (gen#294), no ending.
            turn = 0 if decoy else deal.round(brand, slot, fam.product_type)
        elif kind in line_grammar.CARE:
            model = care_names(kind).owned(brand, slot)
        else:
            model = owned(brand, slot)
        rec = style(fam, pid, model, brand, flavors, packs, may, organic, grade, turn)
        # A style word its flavor also says would be doubled ("Cask Traditional Traditional
        # Perry", gen#729): that draw is no product, so another is made.
        said = re.findall(r"[\w']+", rec["title"])
        if fam.food and any(w != "&" and said.count(w) > 1 for w in model.split()[1:]):
            return False
        # A depth family's twin is the same title bar the strength suffix: one drawing, two ids.
        key = re.sub(r" [\d.]+%$", "", rec["title"]) if fam.depth else rec["title"]
        # A one-brand family's range word names no new listing (#1380): with it taken out, two
        # styles of one flavor are twins (``scale.twin_key``), so each title differs by more.
        if fam.models and not fam.brand_range:
            key = re.sub(rf"\b{re.escape(model)} ", "", key)
        if key in titles:
            return False
        # A brand's few model words must not give a listing another's twin (gen#665); the tier has
        # families of three brands and four flavors that would run out of titles (gen#376).
        if fam.food and not tier:
            tokens = frozenset(standard.words(f"{rec['brand']} {rec['title']}").split())
            seen = listed.setdefault(fam.path[-1], [])
            if any(len(tokens & o) / len(tokens | o) >= NEAR_DUPLICATE_JACCARD for o in seen):
                return False
            seen.append(tokens)
        titles.add(key)
        held[fam.code + "#"] += 1
        held[fam.code] += rec["sku_count"]
        recs.append(rec)
        return True

    for n, (code, names, may) in enumerate(ANCHORS):
        fam = fams[code]
        flavors = [next(f for f in fam.flavors if f.name == name) for name in names]
        packs = list(fam.packs)
        add(fam, n, fam.brands[n % len(fam.brands)], flavors, packs, may, False)

    # The text-match decoys (gen#294) draw from a stream of their own, so no other draw moves.
    decoy_rng = random.Random(f"grocery-decoys:{seed}")
    if tier:
        rng = random.Random(f"grocery-tier:{seed}")
    depth_rng = random.Random(f"grocery-tier-depth:{seed}" if tier else f"grocery-depth:{seed}")
    for fam in sorted(FAMILIES, key=lambda f: f.depth):
        misses = 0
        # A family's decoys are planted just before its own styles, so a family built earlier (the
        # core, whatever depth families are dropped) never sees them.
        rng, dealt = decoy_rng, rng
        for code, names, may, offset in DECOY_ANCHORS:
            if code == fam.code:
                flavors = [next(f for f in fam.flavors if f.name == name) for name in names]
                add(fam, offset, fam.brands[offset % len(fam.brands)], flavors, list(fam.packs),
                    may, False, decoy=True)  # fmt: skip
        for k, (_query, name, flavor_name) in enumerate(fam.decoys):
            own = [next(f for f in fam.flavors if f.name == flavor_name)]
            add(fam, k, fam.brands[k % len(fam.brands)], own, list(fam.packs), "", False,
                decoy=True, named=name)  # fmt: skip
        rng = dealt
        if fam.depth:
            rng = depth_rng
        if fam.brand_range:  # one product per flavor at every build size, with no draw (#1462)
            for slot, flavor in enumerate(fam.flavors):
                add(fam, slot, fam.brands[0], [flavor], list(fam.packs), "", False)
            continue
        extra = grocery_rows.TIER_BRANDS.get(fam.brands, ()) if tier else ()
        brands = (*fam.brands, *extra)
        while held[fam.code] < budget[fam.code] and misses < attempts:
            if _single(fam):
                flavors = [rng.choice(fam.flavors)]
                packs = list(fam.packs)
            else:
                lo, hi = fam.per_style
                # A family with children draws a style's flavors from one child (gen#298); one
                # without draws as before, so its stream does not move.
                pool = fam.kin(rng.choice(fam.flavors)) if fam.children else fam.flavors
                flavors = rng.sample(pool, min(rng.randint(lo, hi), len(pool)))
                flavors.sort(key=fam.flavors.index)
                packs = list(fam.packs)
            organic = fam.food and rng.random() < ORGANIC_SHARE
            ok = add(fam, rng.randrange(slots), rng.choice(brands), flavors, packs,
                     _weighted(rng, fam.may), organic)  # fmt: skip
            misses = 0 if ok else misses + 1
    return recs


def documents(recs: list[dict]) -> list[dict[str, Any]]:
    """The records as the standard's nested documents."""
    return [standard_document(r) for r in recs]


def flat(docs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One flat document per SKU (:func:`synthetic_ecommerce_data.core.standard.flat_documents`).

    The standard fills a key a variant does not state from its product's entries. For
    ``contains`` and ``may_contain`` the product states the UNION over its flavors, so a
    SKU with none of its own would inherit another flavor's (Fruit Gums "Contains: Milk"
    though the Toffee in the style has milk). Each SKU is flattened with the product's
    entries for those two keys left out when it states none.

    The four food facts are facets, because only a facet can be a hard filter:
    ``facets.ingredients`` (the SKU's label list as ``facet_value`` forms; the
    top-level ``ingredients`` keeps the label text), ``facets.ingredient_base`` (the
    base ingredient of each of those, from the committed table
    ``grocery_ingredients.BASE``, gen#295), ``facets.contains``,
    ``facets.may_contain`` and ``facets.dietary``, each a keyword list. A row with peanuts or
    a tree nut in ``ingredient_base``, ``contains`` or ``may_contain`` also holds ``nuts`` there,
    last, and a trace it already contains is not stated again (#909).
    ``contains``, ``may_contain`` and ``dietary`` are warnings and claims, not description
    (:data:`WARNINGS`): they stay out of ``text``, so a "peanut"
    query cannot match a product through its allergen warning. ``contains`` and
    ``may_contain`` also leave the flat ``attributes`` and ``attribute_names`` (a
    searchable surface); they live in their facets only. ``dietary`` stays in both.
    """
    out = []
    for doc in docs:
        for variant in doc["variants"]:
            own = {e["key"] for e in variant["attributes"]}
            kept = [e for e in doc["attributes"] if e["key"] not in UNIONED - own]
            one = doc | {"attributes": kept, "variants": [variant]}
            for row in standard.flat_documents(one, NUMERIC_FACTS, text_skip=WARNINGS):
                # An allergen warning is a facet only: the attributes are a searchable
                # surface in the industrial field map, so it must not stay in them.
                row["attributes"] = [e for e in row["attributes"] if e["key"] not in UNIONED]
                row["attribute_names"] = sorted({e["name"] for e in row["attributes"]})
                if row.get("ingredients"):
                    row["facets"]["ingredients"] = list(
                        dict.fromkeys(facet_value(i) for i in row["ingredients"])
                    )
                    row["facets"]["ingredient_base"] = with_nuts(
                        list(dict.fromkeys(base_value(v) for v in row["facets"]["ingredients"])),
                        NUT_BASES,
                    )
                for key in UNIONED:
                    if key in row["facets"]:
                        row["facets"][key] = with_nuts(
                            [allergen_value(v) for v in row["facets"][key]], NUT_ALLERGENS
                        )
                # Peanuts contained and tree nuts traced: a trace already contained is not stated.
                traces = row["facets"].get("may_contain", [])
                if NUTS in traces and NUTS in row["facets"].get("contains", ()):
                    traces.remove(NUTS)
                out.append(row)
    return out


def report(recs: list[dict]) -> dict[str, Any]:
    """Styles, SKUs and drawings, overall and per group (the path's second level)."""
    groups: Counter[str] = Counter()
    styles: Counter[str] = Counter()
    for r in recs:
        groups[r["category_path"][1]] += r["sku_count"]
        styles[r["category_path"][1]] += 1
    drawings = {drawing_id(r, s) for r in recs for s in r["skus"]}  # each SKU has its own file
    return {
        "styles": len(recs),
        "skus": sum(r["sku_count"] for r in recs),
        "drawings": len(drawings),
        "leaves": len({tuple(r["category_path"]) for r in recs}),
        "skus_per_group": dict(groups.most_common()),
        "styles_per_group": dict(styles.most_common()),
    }


def coverage_report(recs: list[dict]) -> dict[str, Any]:
    """The share of the food rows (one per SKU) with ``facets.contains`` filled (gen#296)."""
    food = sentence_case("Food & Drink")  # the published (sentence case) root, gen#499
    rows = [r for r in flat(documents(recs)) if r["category_path"][0] == food]
    filled = sum(bool(r["facets"].get("contains")) for r in rows)
    return {
        "food_rows": len(rows),
        "contains_filled": filled,
        "contains_share": round(filled / len(rows), 4) if rows else 0.0,
    }


def ingredient_report(recs: list[dict]) -> dict[str, Any]:
    """The distinct label values and base ingredients of ``recs`` (gen#295), and the label
    values the base table has no row for: the build prints them, it never guesses a base."""
    rows = flat(documents(recs))
    labels = {v for r in rows for v in r["facets"].get("ingredients", ())}
    bases = {v for r in rows for v in r["facets"].get("ingredient_base", ())}
    return {
        "ingredients_distinct": len(labels),
        "ingredient_base_distinct": len(bases),
        "ingredients_unmapped": unmapped(labels),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--skus", type=int, default=TARGET)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    recs = build(args.skus, args.seed)
    docs = documents(recs)
    problems = standard.check_catalog(docs)
    print(
        json.dumps(
            {
                **report(recs),
                **ingredient_report(recs),
                **coverage_report(recs),
                "standard_problems": len(problems),
            },
            indent=1,
        )
    )
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        write_jsonl(iter(docs), args.out / "nested.jsonl")
        write_jsonl(iter(flat(docs)), args.out / "flat.jsonl")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
