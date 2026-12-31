"""Which drawing each cupcake, screwdriver, doughnut, strawberry and mushroom product gets.

One motif shape stood for unlike products (gen#1197): a ``cupcake`` for six iced cakes and for fifty
foil cases, a ``screwdriver`` for a roll of drivers and for a case of bits, a ``strawberry`` for a
punnet and for plants, a ``mushroom`` for a growing box, a log and a bag of dowels. :data:`LOOKS`
picks the drawing by product type, shape and words of the product's title and description. A derived
style keeps its template's description, so it keeps the look too. The last row of a type names no
word: it is the drawing of any other product of that type. A type not listed keeps the motif of
:mod:`kit_motifs`, as a print does.

:func:`textured_looks.look` asks :func:`look`, :func:`export.drawing_spec` adds :func:`params`, and
:mod:`pack_copies` reads :func:`count`: these drawings lay out a pack's own items.
"""

from __future__ import annotations

import re
from typing import Any

#: (product type, shape) -> its (words of the title or description, look) rows, read in order.
LOOKS: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {
    ("Bit Set", "screwdriver"): (("", "bit case"),),
    ("Cake", "cupcake"): (("cherry", "cherry cupcakes"), ("", "swirl cupcakes")),
    ("Cupcake Cases", "cupcake"): (("", "foil cases"),),
    ("Doughnut", "doughnut"): (("", "sugar rings"),),
    ("Fresh Fruit", "strawberry"): (("", "berry punnet"),),
    ("Growing Kit", "mushroom"): (
        ("ready-seeded box", "mushroom box"),
        ("boxed block", "mushroom starter"),
        ("hardwood log", "mushroom log"),
        ("grow bag", "mushroom bag"),
        ("dowels", "spawn dowels"),
        ("", "mushroom block"),
    ),
    ("Plant", "strawberry"): (
        ("hanging basket", "berry basket"),
        ("tower planter", "berry tower"),
        ("bare-root", "berry runners"),
        ("plug plants", "berry plugs"),
        ("", "berry pots"),
    ),
    ("Screwdriver Set", "screwdriver"): (("", "driver roll"),),
}
_STATED = re.compile(r"\bpack of (\d+)\b|\b(\d+) piece\b", re.IGNORECASE)


def look(rec: dict[str, Any]) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    rows = LOOKS.get((rec.get("product_type", ""), rec.get("drawing", {}).get("shape", "")), ())
    title, text = rec.get("title", "").lower(), rec.get("description", "").lower()
    # the title first: young plants in pots are "for beds, bags or hanging baskets"
    for words, own in rows:
        if words in title or (words in text and words != "hanging basket"):
            return own
    return None


def count(rec: dict[str, Any]) -> int | None:
    """The count the title of a product with a look states, which its drawing lays out."""
    stated = _STATED.search(rec.get("title", "")) if look(rec) else None
    return int(stated[1] or stated[2]) if stated else None


def params(rec: dict[str, Any], sku: dict[str, Any]) -> dict[str, str]:
    """What a look draws besides its colors: the count of a pack, the variety of its mushrooms
    or its strawberry plants, and the weight of a punnet. Nothing for a product with no look."""
    own = look(rec)
    if own is None:
        return {}
    stated, ptype = count(rec), rec["product_type"]
    out = {"count": str(stated)} if stated else {}
    if ptype in ("Growing Kit", "Plant"):
        varieties = [a["value"] for a in rec.get("attributes", ()) if a["key"] == "variety"]
        out["variety"] = str(sku.get("variety") or next(iter(varieties), ""))
    if ptype == "Fresh Fruit":
        out["weight"] = str(sku["size"])
    return out


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import (
        kit_berry_plants,
        kit_mushroom_kits,
        kit_tool_cases,
        kit_treats,
    )

    return (
        kit_treats.DRAWINGS
        | kit_tool_cases.DRAWINGS
        | kit_berry_plants.DRAWINGS
        | kit_mushroom_kits.DRAWINGS
    )
