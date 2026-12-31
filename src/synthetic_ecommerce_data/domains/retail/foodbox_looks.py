"""Which drawing each food sold in a carton, a roll or a wrapper gets, and what is on it (gen#1195).

Nine product types shared four flat packs: ``box``, ``sleeve``, ``bar`` and ``carton``.
:data:`LOOKS` names the pack of each (product type, shape); a type that is not in it, such as Tea
or a Lunch Box, keeps the flat drawing of its shape. :data:`KINDS` names the food shown on it, by
words of the SKU's own flavor, or of the product's title where it has none. :func:`params` reads
the rest: the name, the size, the brand and how many a box is stated to hold.
"""

from __future__ import annotations

import re
from typing import Any

#: (product type, shape) -> the look its pack is drawn in.
LOOKS = {
    ("Biscuits", "sleeve"): "biscuit roll",
    ("Cereal Bar", "bar"): "bar wrapper",
    ("Juice", "carton"): "juice carton",
    ("Cereal", "box"): "cereal box",
    ("Porridge", "box"): "porridge box",
    ("Free From Snack", "box"): "free from box",
    ("Pasta", "box"): "pasta box",
    ("Chips", "box"): "chips box",
    ("Snack Bar", "box"): "snack bar box",
}
#: Product type -> (words of the food's name, the food drawn), read in order. The last row of a
#: type names no word: it is any other food of that type.
KINDS: dict[str, tuple[tuple[str, str], ...]] = {
    "Biscuits": (
        ("Chocolate & Orange", "chocolate orange"),
        ("Orange Cream", "orange sandwich"),
        ("Orange Shortbread", "orange shortbread"),
        ("Digestive", "chocolate digestive"),
        ("Ginger", "ginger snap"),
        ("Shortbread", "shortbread"),
        ("Coconut", "oat coconut"),
        ("Lemon", "lemon puff"),
        ("", "chocolate chip"),
    ),
    "Cereal Bar": (
        ("Chocolate", "chocolate chip"),
        ("Peanut", "peanut butter"),
        ("Apple", "apple and cinnamon"),
        ("Coconut", "coconut and cashew"),
        ("Lemon", "lemon and poppy"),
        ("Oat & Honey", "oat and honey"),
        ("Honey", "honey"),
        ("", "oat"),
    ),
    "Juice": (
        ("Blood Orange", "blood orange"),
        ("with Bits", "orange with bits"),
        ("Orange", "orange"),
        ("Cloudy", "cloudy apple"),
        ("Pressed Apple", "cloudy apple"),
        ("Apple", "apple"),
        ("Pineapple", "pineapple"),
        ("Coconut", "coconut water"),
        ("Red Grape", "red grape"),
        ("White Grape", "white grape"),
        ("Strawberries", "strawberry and banana"),
        ("", "plain"),
    ),
    "Cereal": (
        ("Corn Flakes", "corn flakes"),
        ("Bran Flakes", "bran flakes"),
        ("Hoops", "chocolate hoops"),
        ("Honey Oat", "honey oat crunch"),
        ("Coconut", "coconut granola"),
        ("Muesli", "muesli"),
        ("Raspberries", "raspberry almond granola"),
        ("", "granola"),
    ),
    "Porridge": (
        ("Syrup", "golden syrup"),
        ("Blueberry", "apple and blueberry"),
        ("Apple", "apple and cinnamon"),
        ("", "original"),
    ),
    "Free From Snack": (
        ("Brownie", "brownie"),
        ("Lemon", "lemon slice"),
        ("Orange", "orange shortbread"),
        ("", "oat cookie"),
    ),
    "Pasta": (
        ("Fusilli", "fusilli"),
        ("Rigatoni", "rigatoni"),
        ("Farfalle", "farfalle"),
        ("Bow Tie", "farfalle"),
        ("Conchiglie", "conchiglie"),
        ("Linguine", "linguine"),
        ("Shoe String", "shoe string"),
        ("Spaghetti", "spaghetti"),
        ("", "penne"),
    ),
    "Chips": (
        ("Battered", "battered"),
        ("Crinkle", "crinkle"),
        ("Skinny", "skinny"),
        ("Sweet Potato", "sweet potato"),
        ("Wedges", "wedges"),
        ("Hash Browns", "hash browns"),
        ("Roast", "roast"),
        ("Waffles", "waffles"),
        ("Salt", "salt and pepper"),
        ("Triple", "triple cooked"),
        ("Thick", "thick"),
        ("Rosti", "rosti"),
        ("Croquettes", "croquettes"),
        ("Bites", "bites"),
        ("", "straight"),
    ),
    "Snack Bar": (
        ("Apple", "apple and cinnamon"),
        ("Banana", "banana"),
        ("strawberr", "strawberry"),
        ("", "oat"),
    ),
}
#: The scale the smallest size of a line is drawn at (:data:`textured_looks.PACK_BOTTOMS`).
PACK_BOTTOMS = {
    "biscuit roll": 0.95,
    "juice carton": 0.96,
    "cereal box": 0.92,
    "porridge box": 0.92,
    "free from box": 0.95,
}
#: The looks no angle turns (:func:`level`): loose biscuits lie before a roll of them.
LEVEL = frozenset({"biscuit roll"})
#: The long pastas, whose box lies on its side with some of its strands before it.
LONG = frozenset({"spaghetti", "linguine", "shoe string"})
#: A net weight or volume in a title or a description. ``1 litre`` is printed ``1L``.
_SIZE = re.compile(r"\b(\d+(?:\.\d+)?)\s?(kg|g|ml|L|litre)\b")
_BOX_OF = re.compile(r"\bbox of (\d+)\b")


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is one of the types above in its shape."""
    return LOOKS.get((rec.get("product_type", ""), rec.get("drawing", {}).get("shape", "")))


def name(rec: dict, sku: dict) -> str:
    """The food as its pack names it: the SKU's own flavor, else the title with no brand and no
    size."""
    if sku.get("flavor"):
        return str(sku["flavor"])
    return str(rec["title"]).split(",")[0].removeprefix(rec["brand"]).strip()


def kind(rec: dict, sku: dict) -> str:
    """The food drawn on the pack. A title can leave it out ("Oat Bar Multipack"), so the
    description of a product with no flavor is read after its name."""
    rows = KINDS[rec["product_type"]]
    named = name(rec, sku)
    for text in (named, "" if sku.get("flavor") else rec.get("description") or ""):
        for words, food in rows[:-1]:
            if words in text:
                return food
    return rows[-1][1]


def size(rec: dict, sku: dict) -> str:
    """The size of one pack as the record states it: the SKU's own (of a multipack, one item's),
    else its title's or its description's; empty where neither states one."""
    stated = str(sku.get("pack_size") or sku.get("size") or "")
    if stated:
        return stated.split(" x ")[-1]
    found = _SIZE.search(f"{rec.get('title', '')} {rec.get('description') or ''}")
    return f"{found[1]}{found[2].replace('litre', 'L')}" if found else ""


def _held(rec: dict) -> str:
    """How many the description says a box holds, or ""."""
    found = _BOX_OF.search(rec.get("description") or "")
    return found[1] if found else ""


def level(rec: dict) -> bool:
    """Whether no angle turns ``rec``'s picture: food lying before its pack, or bars standing in
    an open box, would fall."""
    own = look(rec)
    if own == "pasta box":
        return kind(rec, rec["skus"][0]) in LONG
    return own in LEVEL or (own == "snack bar box" and bool(_held(rec)))


def params(rec: dict, sku: dict) -> dict[str, str]:
    """What one SKU's pack shows besides its label word and its range; nothing for a product with
    no look of its own here."""
    if look(rec) is None:
        return {}
    own = {
        "food": kind(rec, sku),
        "name": name(rec, sku),
        "size": size(rec, sku),
        "brand": rec["brand"],
        "one": "yes" if int(sku.get("units_per_pack") or 1) > 1 else "",
        "holds": _held(rec),
    }
    return {key: value for key, value in own.items() if value}


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_foodbox_packs

    return kit_foodbox_packs.DRAWINGS
