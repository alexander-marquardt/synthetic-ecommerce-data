"""Which drawing each product sold in the ``tin`` shape gets (gen#1195).

Nine product types are sold in the one shape, and most hold unlike things: tinned food is beans in
a can and sardines in a flat tin, and the shoe polishes include a sponge. So the look is read from
the product's type and, within the type, from the words of its title. A derived style keeps the
title of the template it came from after its brand and range, so it keeps the look too. The last
row of a type that names no word is the drawing of any other product of that type.

:func:`textured_looks.look` asks here for a tin, and draws what :func:`drawings` holds. A type not
in :data:`LOOKS` keeps the flat can of :mod:`kit`.
"""

from __future__ import annotations

import re
import zlib
from typing import Any

#: Product type -> its (words of the title, look) rows, read in order.
LOOKS: dict[str, tuple[tuple[str, str], ...]] = {
    "Coffee": (("Decaf", "decaf coffee tin"), ("", "coffee tin")),
    "Fabric Softener": (("", "softening cream"),),
    "Olive Oil": (("", "oil tin"),),
    "Paint": (
        ("Matt Emulsion Paint", "paint, wall emulsion"),
        ("Gloss", "paint, gloss"),
        ("Ceiling", "paint, ceiling"),
        ("Top Coat", "paint, top coat"),
        ("Wood", "paint, satin wood"),
        ("Masonry", "paint, masonry"),
        ("", "paint, matt emulsion"),
    ),
    "Scented Candle": (
        ("Refill", "candle refill"),
        ("Sea Salt Travel", "travel candle, sea salt"),
        ("Travel", "travel candle, herbs"),
        ("Amber", "tin candle, amber"),
        ("Cranberry", "tin candle, cranberry"),
        ("", "tin candle, mint"),
    ),
    "Shoe Care Kit": (
        ("Boot Polish", "boot polish kit"),
        ("Black Trainer", "trainer kit tin"),
        ("Leather Boots", "leather boots kit"),
        ("Running Shoes", "running shoes kit"),
        ("Whitening", "sole whitening kit"),
        ("", "trainer foam kit"),
    ),
    "Shoe Polish": (
        ("Sponge", "shine sponge"),
        ("Boot Polish", "polish tin, boot"),
        ("Boot Cream", "cream tin, boot"),
        ("Brogues", "cream tin, brogue"),
        ("Leather Cream", "cream tin, leather"),
        ("Neutral", "polish tin, neutral"),
        ("", "polish tin, shoe"),
    ),
    "Tea": (("Pouch", "tea pouch"), ("Gift", "tea gift tin"), ("", "tea caddy")),
    "Tinned Food": (
        ("Sardines", "sardine tin"),
        ("Tuna Steaks in Brine", "fish can, steaks in brine"),
        ("Tuna Steaks", "fish can, steaks in oil"),
        ("Tuna in Olive Oil", "fish can, tuna in oil"),
        ("Tuna", "fish can, tuna in water"),
        ("Tomatoes Soup", "can, tomato soup"),
        ("Tomatoes in", "can, tomatoes in juice"),
        ("Chopped Tomatoes", "can, chopped tomatoes"),
        ("Leeks", "can, leek soup"),
        ("Coriander Soup", "can, carrot soup"),
        ("Carrots", "can, carrots"),
        ("New Potatoes", "can, new potatoes"),
        ("Baked Beans", "can, baked beans"),
        ("Chickpeas", "can, chickpeas"),
        ("Coconut Milk", "can, coconut milk"),
        ("Peach", "can, peach slices"),
        ("Mandarin", "can, mandarins"),
        ("Apples", "can, stewed apples"),
        ("Sweetcorn", "can, sweetcorn"),
        ("", "can"),
    ),
}
#: The looks no angle turns (:mod:`orientation`): wax in an open tin, a paint tin's handle that
#: hangs over it, a sponge before its cover, and what a kit holds, laid out on the ground.
LEVEL = frozenset(
    {
        "boot polish kit",
        "cream tin, brogue",
        "leather boots kit",
        "running shoes kit",
        "shine sponge",
        "sole whitening kit",
        "tin candle, amber",
        "tin candle, cranberry",
        "tin candle, mint",
        "trainer foam kit",
        "travel candle, herbs",
        "travel candle, sea salt",
        *(look for _, look in LOOKS["Paint"]),
    }
)
#: The scale the smallest pack of a line is drawn at (:data:`textured_looks.PACK_BOTTOMS`): a tin
#: of three sizes, or a single can beside its multipack.
PACK_BOTTOMS = {look: 0.95 for rows in LOOKS.values() for _, look in rows}
#: The borders a brand's food labels can have (``kit_tin_parts.TRIMS``).
TRIMS = ("stripes", "leaves", "scallops", "diamonds", "checks", "dots")
#: A net weight or volume, as a title or a description writes it.
SIZE = re.compile(r"\b\d+(?:\.\d+)?\s?(?:kg|g|ml|L)\b")


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    rows = LOOKS.get(rec.get("product_type", ""), ())
    return next((own for words, own in rows if words in rec.get("title", "")), None)


def size(rec: dict) -> str:
    """The size of one tin as the record's words state it, the title's before the description's;
    empty where neither does. A line sold singly and in fours is ``Available as 400g and
    4 x 400g``, so its first size is one can's."""
    for text in (rec.get("title", ""), rec.get("description") or ""):
        found = SIZE.search(text)
        if found:
            return found[0]
    return ""


def trim(brand: str) -> str:
    """The border of ``brand``'s food labels: always the same one."""
    return TRIMS[zlib.crc32(brand.encode()) % len(TRIMS)]


def params(rec: dict) -> dict[str, str]:
    """What is printed besides the drawing's own words: the size, a food's brand border and a
    candle's scent. Nothing for a product with no look."""
    if look(rec) is None:
        return {}
    printed = {"size": size(rec)}
    if rec["product_type"] == "Tinned Food":
        printed["trim"] = trim(rec["brand"])
    printed |= {a["key"]: a["value"] for a in rec.get("attributes", ()) if a["key"] == "scent"}
    return {key: value for key, value in printed.items() if value}


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import (
        kit_tin_foods,
        kit_tin_goods,
        kit_tin_shoe_care,
    )

    return kit_tin_foods.DRAWINGS | kit_tin_goods.DRAWINGS | kit_tin_shoe_care.DRAWINGS
