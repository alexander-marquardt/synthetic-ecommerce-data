"""Which drawing each product sold in the ``jar`` shape gets, for seven of its types (gen#1196).

Coffee, seasoning, baby food, bath salts, scented candles, air fresheners and storage jars share
the one shape, and one type can hold unlike things: a jar of instant coffee and one of ground, a
pillar candle and a boxed set of three. So the look is read from the product's type and, within the
type, from the words of its title. A derived style keeps the title of the template it came from
after its brand and range, so it keeps the look too. The last row of each type names no word: it is
the drawing of any other product of that type.

:func:`textured_looks.look` asks here for a jar, and draws what :func:`drawings` holds. A type not
in :data:`LOOKS` is drawn as it was.
"""

from __future__ import annotations

from typing import Any

#: Product type -> its (words of the title, look) rows, read in order.
LOOKS: dict[str, tuple[tuple[str, str], ...]] = {
    "Air Freshener": (("", "reed diffuser"),),
    "Baby Food": (
        ("Mango", "baby food, banana and mango"),
        ("Sweet Potato", "baby food, root vegetables"),
        ("Pear", "baby food, apple and pear"),
        ("", "baby food, porridge"),
    ),
    "Bath Salts": (("Relaxing", "lavender soak"), ("", "bath salts")),
    "Coffee": (
        ("Hazelnut", "hazelnut coffee"),
        ("Ground", "ground coffee"),
        ("", "instant coffee"),
    ),
    "Scented Candle": (
        ("Three-Wick", "three-wick candle"),
        ("Gift Set", "votive set"),
        ("Pot Candle", "pot candle"),
        ("Pillar", "pillar candle"),
        ("Tool Shed", "candle trio"),
        ("", "jar candle"),
    ),
    "Seasoning": (
        ("Peppercorns", "peppercorns"),
        ("Fried Onions", "fried onions"),
        ("", "rub shaker"),
    ),
    "Storage Jar": (("", "storage jar"),),
}
#: The looks drawn lit, or open with a liquid in them, which no angle turns (:mod:`orientation`).
LEVEL = frozenset(
    {
        "candle trio",
        "jar candle",
        "pillar candle",
        "pot candle",
        "reed diffuser",
        "three-wick candle",
        "votive set",
    }
)
#: The scale the smallest size on a size ladder is drawn at (:data:`textured_looks.BOTTOMS`), where
#: the largest is drawn at ``size_ladder.TOP``, 0.90.
BOTTOMS = {"jar candle": 0.84, "storage jar": 0.82}
#: The scale the smallest pack is drawn at (:data:`textured_looks.PACK_BOTTOMS`).
PACK_BOTTOMS = {
    "baby food, apple and pear": 0.94,
    "baby food, banana and mango": 0.94,
    "baby food, porridge": 0.94,
    "baby food, root vegetables": 0.94,
    "ground coffee": 0.94,
    "hazelnut coffee": 0.94,
    "instant coffee": 0.94,
    "rub shaker": 0.94,
}


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    rows = LOOKS.get(rec.get("product_type", ""), ())
    return next((own for words, own in rows if words in rec.get("title", "")), None)


def params(rec: dict) -> dict[str, str]:
    """The scent printed on the label of a candle or a diffuser: the record's own, so two of one
    color can be told apart (gen#1023). Nothing for any other jar."""
    if look(rec) not in LEVEL:
        return {}
    scents = [a["value"] for a in rec.get("attributes", ()) if a["key"] == "scent"]
    return {"scent": scents[0]} if scents else {}


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_jar_goods, kit_jar_scents

    return kit_jar_goods.DRAWINGS | kit_jar_scents.DRAWINGS
