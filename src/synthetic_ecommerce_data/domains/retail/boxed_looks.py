"""Which drawing each lunch box, coffee, laundry, biscuit, chocolate, sugar, fish, mug cake, socket
set and car organizer product gets (gen#1195).

Eleven product types shared two plain cartons, ``box`` and ``box_wide``, and one type can hold
unlike things: its Laundry Detergents are a box of powder, a sleeve of sheets and some sachets.
:data:`LOOKS` picks the drawing by product type, shape and words of the product's title and
description. A derived style keeps its template's description, so it keeps the look too. A product
none of whose words is listed keeps the plain carton: a picture of the wrong biscuit is worse.

:func:`textured_looks.look` asks :func:`look`, :func:`export.drawing_spec` adds :func:`params`, and
:mod:`pack_copies` reads :func:`count`: a box of 30 pods lays out its own pods.
"""

from __future__ import annotations

import re
from typing import Any

#: (product type, shape) -> its (words of the title or description, look) rows, read in order.
LOOKS: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {
    ("Battered Fish", "box"): (("two haddock fillets", "battered fish carton"),),
    ("Biscuit", "box"): (
        ("chocolate coins", "chocolate coin box"),
        ("lavender", "lavender shortbread"),
        ("stem ginger", "lemon ginger shortbread"),
        ("filled with raspberries", "raspberry shortbread"),
        ("strawberries and cream filling", "strawberry cream biscuits"),
        ("strawberry cream filling", "jam cream biscuits"),
    ),
    ("Cake", "box"): (("mug in ninety seconds", "mug cake box"),),
    ("Car Boot Organiser", "box_wide"): (
        ("glove box", "glove box organizer"),
        ("three compartments", "boot organizer"),
    ),
    ("Chocolate Box", "box"): (
        ("tablet", "tablet gift box"),
        ("dark chocolate engine", "dark chocolate train"),
        ("milk chocolate engine", "milk chocolate train"),
    ),
    ("Coffee", "box"): (("beans", "coffee bean bag"),),
    ("Coffee", "box_wide"): (("pods", "coffee pod box"),),
    ("Cookies", "box"): (("orange", "orange cookie carton"),),
    ("Laundry Detergent", "box"): (
        ("powder", "laundry powder box"),
        ("sheets", "laundry sheet sleeve"),
        ("sachets", "descaler sachets"),
    ),
    ("Lunch Box", "box"): (
        ("clip lid", "clip lunch box"),
        ("three compartments", "compartment lunch box"),
        ("ice pack", "ice lunch cooler"),
    ),
    ("Socket Set", "box"): (("metric sockets", "socket case"),),
    ("Sugar", "box"): (("caster", "sugar carton"), ("demerara", "sugar carton")),
}
#: The scale the smaller size of a look is drawn at (:func:`pack_scale.factor`).
PACK_BOTTOMS = {"coffee bean bag": 0.9}
#: The looks that print the product's whole name, so no word that says what it is is dropped.
NAMED = frozenset(
    {
        "battered fish carton", "chocolate coin box", "dark chocolate train", "descaler sachets",
        "jam cream biscuits", "lavender shortbread", "lemon ginger shortbread",
        "milk chocolate train", "mug cake box", "orange cookie carton", "raspberry shortbread",
        "strawberry cream biscuits", "tablet gift box",
    }
)  # fmt: skip
_PACK = re.compile(r"\bpack of (\d+)\b", re.IGNORECASE)
_WEIGHT = re.compile(r"\b(\d+) ?(kg|g)\b|\b(one) (kilogram)\b", re.IGNORECASE)
#: What a socket set's description counts -> the param its drawing reads.
PIECES = {
    "metric": r"(\d+) metric sockets?",
    "imperial": r"(\d+) imperial sockets?",
    "ratchets": r"(\d+) ratchets?",
    "extensions": r"(\d+) extension bars?",
    "adaptors": r"(\d+) bit adaptors?",
}


def _text(rec: dict[str, Any]) -> str:
    return f"{rec.get('title', '')}. {rec.get('description', '')}".lower()


def look(rec: dict[str, Any]) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    pair = (rec.get("product_type", ""), rec.get("drawing", {}).get("shape", ""))
    text = _text(rec)
    return next((own for words, own in LOOKS.get(pair, ()) if words in text), None)


def count(rec: dict[str, Any]) -> int | None:
    """The pods of a box, which its drawing lays out; ``None`` for any other product."""
    if look(rec) != "coffee pod box":
        return None
    stated = _PACK.search(rec["title"])
    return int(stated[1]) if stated else None


def weight(rec: dict[str, Any], sku: dict[str, Any]) -> str:
    """The net weight the SKU or its product states, as a pack prints it, or ``""``."""
    grams = sku.get("net_weight_g")
    if grams is None and rec.get("unit_measure") == "g":
        grams = rec.get("unit_size")
    if grams:
        return f"{grams / 1000:g} kg" if grams >= 1000 else f"{grams:g} g"
    stated = _WEIGHT.search(_text(rec))
    if stated is None:
        return ""
    return "1 kg" if stated[3] else f"{stated[1]} {stated[2]}"


def _named(rec: dict[str, Any]) -> str:
    """The product's title without its brand, or the gift box that the picture shows."""
    title: str = rec["title"].removeprefix(rec.get("brand") or "").strip()
    return title.removesuffix(" Gift Box")


def _value(rec: dict[str, Any], sku: dict[str, Any], key: str) -> str:
    """The SKU's own value of ``key``, or its product's one value."""
    values = {a["value"] for a in rec.get("attributes", ()) if a["key"] == key}
    return str(sku.get(key) or (next(iter(values)) if len(values) == 1 else ""))


def params(rec: dict[str, Any], sku: dict[str, Any]) -> dict[str, str]:
    """What a look draws besides its colors: the name, origin, scent or kind, the weight and the
    pieces its record states. Nothing for a product with no look, or a value nobody states."""
    own, text = look(rec), _text(rec)
    out: dict[str, str] = {}
    if own in NAMED:
        out["name"] = _named(rec)
    if own in ("battered fish carton", "orange cookie carton", "coffee bean bag", "sugar carton"):
        out["weight"] = weight(rec, sku)
    if own in ("coffee bean bag", "coffee pod box"):
        out["origin"] = _value(rec, sku, "origin")
    if own == "coffee bean bag":
        out["roast"] = "Dark Roast Espresso Beans" if "dark roast espresso" in text else ""
        out["valve"] = "yes" if "one-way valve" in text else ""
    if own == "coffee pod box":
        out["count"] = str(count(rec) or "")
        out["roast"] = "Medium Roast" if "medium roast" in text else ""
    if own in ("laundry powder box", "laundry sheet sleeve"):
        out["scent"] = _value(rec, sku, "scent")
    if own == "laundry powder box":
        washes = re.search(r"\b(\d+) washes\b", text)
        out["washes"] = washes[1] if washes else ""
    if own == "sugar carton":
        out["kind"] = _value(rec, sku, "sugar_type")
        out["spout"] = "yes" if "resealable" in text else ""
    if own == "socket case":
        for key, pattern in PIECES.items():
            stated = re.search(pattern, text)
            out[key] = stated[1] if stated else ""
    return {key: value for key, value in out.items() if value}


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import (
        kit_boxed_bakes,
        kit_boxed_car,
        kit_boxed_chocolate,
        kit_boxed_drinks,
        kit_boxed_laundry,
        kit_boxed_lunch,
        kit_boxed_sockets,
    )

    return (
        kit_boxed_bakes.DRAWINGS
        | kit_boxed_car.DRAWINGS
        | kit_boxed_chocolate.DRAWINGS
        | kit_boxed_drinks.DRAWINGS
        | kit_boxed_laundry.DRAWINGS
        | kit_boxed_lunch.DRAWINGS
        | kit_boxed_sockets.DRAWINGS
    )
