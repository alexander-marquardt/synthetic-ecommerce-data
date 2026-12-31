"""Which drawing each food sold in a bag gets, and what its picture shows (gen#1195).

Six types share the ``bag`` shape and are unlike products: flour in a folded paper bag, pasta and
rice behind clear film, granola in a stand-up pouch, frozen vegetables in a glossy pillow bag,
sweets under a header card. Crisps (``crisps_bag``) and battered fish (``fish_bag``) have shapes of
their own. :func:`textured_looks.look` asks here for the three shapes; a type not in :data:`LOOKS`
keeps its shape's flat drawing.

:func:`params` reads what a SKU's bag holds from its record as the image is drawn, since a scaled
style takes its template's drawing under another brand: the food, its cut, the weight on the pack,
the flavor's own color and the brand whose mark is printed on it.
"""

from __future__ import annotations

import re
from typing import Any

SHAPES = frozenset({"bag", "crisps_bag", "fish_bag"})
#: (product type, shape) -> its (words of the food, look) rows, read in order.
LOOKS: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {
    ("Rice & Grains", "bag"): (("", "grain bag"),),
    ("Pasta", "bag"): (
        ("Spaghetti", "long pasta bag"),
        ("Linguine", "long pasta bag"),
        ("", "pasta bag"),
    ),
    ("Flour", "bag"): (("", "flour bag"),),
    ("Frozen Vegetables", "bag"): (("", "frozen bag"),),
    ("Granola", "bag"): (("", "granola pouch"),),
    ("Sweets", "bag"): (("", "sweets bag"),),
    ("Battered Fish", "fish_bag"): (("", "fish bag"),),
    ("Crisps", "crisps_bag"): (("", "crisps bag"),),
}
#: The scale the smallest pack of a look is drawn at (:data:`textured_looks.PACK_BOTTOMS`).
PACK_BOTTOMS = {
    "grain bag": 0.9,
    "long pasta bag": 0.94,
    "pasta bag": 0.9,
    "flour bag": 0.9,
    "frozen bag": 0.9,
    "granola pouch": 0.9,
    "sweets bag": 0.9,
    "fish bag": 0.9,
    "crisps bag": 0.9,
}
#: The attributes that name the food in a bag, first found first, else its title.
FOOD_KEYS = ("variety", "flavor", "flour_type")
#: Product type -> its (words of the food's name, kind) rows, read in order: the kind is what the
#: bag shows. The last row is what any other food of the type draws.
KINDS: dict[str, tuple[tuple[str, str], ...]] = {
    "Rice & Grains": (
        ("Quinoa", "quinoa"),
        ("Couscous", "couscous"),
        ("Brown", "brown"),
        ("Basmati", "basmati"),
        ("Jasmine", "jasmine"),
        ("", "long"),
    ),
    "Pasta": (
        ("Fusilli", "fusilli"),
        ("Tagliatelle", "tagliatelle"),
        ("Spaghetti", "spaghetti"),
        ("Lemon & Pepper Linguine", "pepper linguine"),
        ("Linguine", "linguine"),
        ("", "penne"),
    ),
    "Flour": (
        ("Buckwheat", "buckwheat"),
        ("Chickpea", "chickpea"),
        ("Rye", "rye"),
        ("Spelt", "spelt"),
        ("Wholemeal", "wholemeal"),
        ("", "wheat"),
    ),
    "Frozen Vegetables": (
        ("Sweetcorn", "sweetcorn"),
        ("Peas", "peas"),
        ("Edamame", "edamame"),
        ("Broccoli", "broccoli"),
        ("Roast Potatoes", "roast potatoes"),
        ("Fries", "fries"),
        ("", "mixed"),
    ),
    "Granola": (
        ("Honey & Almond", "almond"),
        ("Fruit & Nut", "fruit and nut"),
        ("Pecan", "pecan"),
        ("Apple", "apple"),
        ("Coconut", "coconut"),
        ("Tropical", "tropical"),
        ("Seed", "seed"),
        ("", "oat"),
    ),
    "Sweets": (
        ("Toffee", "toffee"),
        ("Cola", "cola"),
        ("Mint Imperial", "mint"),
        ("Lemon Sherbet", "sherbet"),
        ("Sherbet Lemon", "sherbet"),
        ("Lemons & Limes", "citrus"),
        ("Fruit Gums", "gums"),
        ("Sour Wine Gums", "sour gums"),
        ("Wine Gums", "wine gums"),
        ("Grape Jellies", "grape"),
        ("Fruit Chews", "chews"),
        ("Tablet", "tablet"),
        ("Sour Gummy", "sour banana"),
        ("Gummy Sweets", "banana"),
        ("Owls", "owl"),
        ("Star", "star"),
        ("Rose", "rose"),
        ("Duck", "duck"),
        ("Jewel", "jewel"),
        ("Bubblegum", "bubblegum"),
        ("Robot", "robot"),
        ("Fizzy", "fizzy"),
        ("Treat", "treats"),
        ("", "jellies"),
    ),
    "Battered Fish": (("Beer", "beer batter"), ("", "crispy batter")),
    "Crisps": (
        ("Crinkle", "crinkle"),
        ("Ridged", "ridged"),
        ("Lattice", "lattice"),
        ("Cheese Crisps", "cheese"),
        ("Thick", "thick"),
        ("", "plain"),
    ),
}
_WEIGHT = re.compile(r"\b(\d+(?:\.\d+)?)\s?(k?g)\b")


def _values(rec: dict, key: str) -> list[str]:
    return [str(a["value"]) for a in rec.get("attributes", ()) if a["key"] == key]


def food(rec: dict, sku: dict | None = None) -> str:
    """The name of the food in the bag: the SKU's own variety or flavor, its product's, or the
    title."""
    for key in FOOD_KEYS:
        if sku and sku.get(key):
            return str(sku[key])
        if found := _values(rec, key):
            return found[0]
    return str(rec.get("title", ""))


def kind(rec: dict, sku: dict | None = None) -> str:
    """The row of :data:`KINDS` a SKU's food is drawn as. A crisp's cut stands in
    the title, and its flavor is printed on the bag."""
    ptype = rec["product_type"]
    name = rec["title"] if ptype == "Crisps" else food(rec, sku)
    return next(own for words, own in KINDS[ptype] if words in name)


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is one of the types above in its shape."""
    shape = rec.get("drawing", {}).get("shape", "")
    rows = LOOKS.get((rec.get("product_type", ""), shape), ())
    holds = food(rec)
    return next((own for words, own in rows if words in holds), None)


def weight(rec: dict, sku: dict) -> str:
    """The weight printed on one bag: its pack size (of a multipack, one item's), its net weight,
    or the weight its title or description states; "" where the record names none."""
    stated = str(sku.get("pack_size") or sku.get("size") or "")
    if stated:
        return stated.split(" x ")[-1]
    if grams := int(sku.get("net_weight_g") or 0):
        return f"{grams / 1000:g}kg" if grams >= 1000 else f"{grams}g"
    found = _WEIGHT.search(f"{rec.get('title', '')} {rec.get('description', '')}")
    return f"{found[1]}{found[2]}" if found else ""


def tone(rec: dict, sku: dict) -> str:
    """The color of the SKU's own flavor on a product that sells several, else ""."""
    chips = (rec["drawing"].get("params") or {}).get("chips", "").split(",")
    flavors = _values(rec, "flavor")
    own = sku.get("flavor")
    return chips[flavors.index(own)] if own in flavors and len(chips) == len(flavors) else ""


def params(rec: dict, sku: dict) -> dict[str, str]:
    """The drawing params of a SKU's bag; nothing for any other category."""
    if not look(rec):
        return {}
    # deferred: the films' rows are written with the kit, which imports this module
    from synthetic_ecommerce_data.domains.retail import film_emblems

    label = rec["drawing"].get("label") or ""
    named = food(rec, sku) if label and food(rec, sku) not in label else ""
    own = {
        "food": kind(rec, sku),
        "flavor": named if named != rec["title"] else "",  # a label can be cut short of its food
        "pack": weight(rec, sku),
        "tone": tone(rec, sku),
        "brand": rec["brand"],
        "film": "yes" if film_emblems.emblem_of_id(rec["product_id"]) else "",
        "seal": "yes" if "resealable" in rec.get("description", "") else "",
    }
    if not label:  # its pack carries its name, without brand or weight
        own["name"] = rec["title"].split(",")[0].removeprefix(rec["brand"]).strip()
    return {k: v for k, v in own.items() if v}


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_foodbag_dry, kit_foodbag_film

    return kit_foodbag_dry.DRAWINGS | kit_foodbag_film.DRAWINGS
