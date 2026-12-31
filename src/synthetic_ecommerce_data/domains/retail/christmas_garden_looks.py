"""Which drawing each Christmas decoration, Christmas tree, ornament, tulip, seed and daisy gets
(gen#1197).

These products share the motif shapes of :mod:`kit_motifs` and the ``ornament`` of :mod:`kit_decor`,
and most are not sold as the motif: a carrot seed is a paper packet, a tulip bulb is one of ten in a
net. So the look is read from the product's type and shape and, within them, from the words of its
title. A derived style keeps the words of the template it came from, so it keeps the look too. The
last row of each category names no word: it is the drawing of any other product of it.

:func:`textured_looks.look` asks here for a category it does not name itself, and
:func:`export.drawing_spec` for the facts of a SKU its drawing shows (:func:`params`).
"""

from __future__ import annotations

import re
from typing import Any

#: (product type, shape) -> its (words of the title, look) rows, read in order.
LOOKS: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {
    ("Christmas Decoration", "snowflake"): (
        ("Trio", "snowflake trio"),
        ("Felt", "felt snowflake"),
        ("", "glass snowflake"),
    ),
    ("Christmas Decoration", "star"): (
        ("Wooden", "wooden stars"),
        ("Bauble", "bauble star"),
        ("", "glass star"),
    ),
    ("Christmas Tree", "christmas_tree"): (
        ("Pot-Grown", "pot-grown tree"),
        ("Mini", "mini tree"),
        ("Delivered", "tree in a stand"),
        ("Potted", "potted tree"),
        ("", "cut tree"),
    ),
    ("Bulbs", "tulip"): (
        ("Gift Tin", "bulb tin"),
        ("Ceramic Pot", "bulb pot"),
        ("Pack of 50", "bulb sack"),
        ("", "bulb net"),
    ),
    ("Bedding Plant", "daisy"): (("", "daisy pot"),),
    ("Seeds", "carrot"): (("", "carrot seeds"),),
    ("Seeds", "pumpkin"): (("", "pumpkin seeds"),),
    ("Ornament", "pumpkin"): (("", "ceramic pumpkin"),),
    ("Ornament", "ornament"): (
        ("Wooden Bird", "carved bird"),
        ("Bird", "painted bird"),
        ("Orb", "glass orb"),
        ("", "glazed vase"),
    ),
}
#: The looks no angle turns (:func:`orientation.level_because`): a growing plant in its pot, and
#: what is lettered or stands open.
LEVEL = frozenset({"bulb pot", "bulb tin", "daisy pot", "snowflake trio"})
#: The looks that draw or print the bulbs of a pack themselves (:func:`pack_copies.self_drawn`).
COUNTED = frozenset({"bulb net", "bulb sack", "bulb tin"})
#: The scale the shortest tree is drawn at (:data:`textured_looks.BOTTOMS`), where the tallest is
#: drawn at ``size_ladder.TOP``, 0.90.
BOTTOMS = {"cut tree": 0.86, "pot-grown tree": 0.86, "tree in a stand": 0.86}
#: The fact of a record each look shows, as (its key, the drawing's param).
FACTS = {
    own: fact
    for category, fact in {
        ("Christmas Decoration", "snowflake"): ("finish", "finish"),
        ("Christmas Decoration", "star"): ("finish", "finish"),
        ("Christmas Tree", "christmas_tree"): ("variety", "variety"),
        ("Seeds", "carrot"): ("variety", "variety"),
        ("Seeds", "pumpkin"): ("variety", "variety"),
        ("Bulbs", "tulip"): ("flower_form", "flower"),
    }.items()
    for _, own in LOOKS[category]
}

_PACK = re.compile(r"\bpack of (\d+)\b", re.IGNORECASE)


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the categories above."""
    category = (rec.get("product_type", ""), rec.get("drawing", {}).get("shape", ""))
    return next((own for words, own in LOOKS.get(category, ()) if words in rec["title"]), None)


def bulbs(rec: dict) -> int | None:
    """How many bulbs the pack of ``rec`` holds, as its title or else its description says: a gift
    tin's twelve are only in words."""
    for text in (rec["title"], rec.get("description", "")):
        found = _PACK.search(text)
        if found:
            return int(found[1])
    return 12 if look(rec) == "bulb tin" else None


def params(rec: dict, sku: dict) -> dict[str, str]:
    """What the look of ``rec`` shows of this SKU: a decoration's finish, a tree's or a seed's
    variety, a tulip's flower form and the number of bulbs. Nothing for any other product."""
    own = look(rec)
    out = {}
    if own in FACTS:
        key, param = FACTS[own]
        stated = [str(a["value"]) for a in rec.get("attributes", ()) if a["key"] == key]
        value = sku.get(key) or next(iter(stated), None)
        if value:
            out[param] = str(value)
    if own in COUNTED and bulbs(rec):
        out["held"] = str(bulbs(rec))
    return out


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import (
        kit_christmas_decorations,
        kit_christmas_trees,
        kit_garden_packs,
        kit_ornament_figures,
    )

    return (
        kit_christmas_decorations.DRAWINGS
        | kit_christmas_trees.DRAWINGS
        | kit_garden_packs.DRAWINGS
        | kit_ornament_figures.DRAWINGS
    )
