"""What the picture of a bouquet, a pair of earrings, a powder or a pair of gel socks shows of its
record (gen#1192).

Their shapes' params hold part of it (a hoop's stone, the gold of a foliage). The rest is in the
words of the record: how many roses and how they are wrapped, what a stud is made of, a powder's
shimmer, and the gel a Foot Cream's socks are lined with. :func:`params` adds them as the image is
drawn (``export.drawing_spec``).
"""

from __future__ import annotations

import re

#: (product type, shape) -> its rows: (the words of the title or the description, the param and its
#: value). For each param the first row whose words are found wins.
ROWS: dict[tuple[str, str], tuple[tuple[str, str, str], ...]] = {
    ("Bouquet", "bouquet"): (
        ("gift box", "wrap", "gift box"),
        ("in water", "wrap", "water"),
        ("hand tied", "wrap", "collar"),
        ("gerberas", "flowers", "rose, gerbera"),
        ("eucalyptus", "leaves", "eucalyptus"),
        ("ruscus", "leaves", "ruscus"),
        ("twelve", "stems", "12"),
        ("gold ribbon", "ribbon", "gold"),
        ("gift box", "ribbon", "gold"),
    ),
    ("Earrings", "earrings"): (("resin", "material", "resin"),),
    ("Highlighter", "compact"): (("shimmer", "shimmer", "yes"),),
    ("Foot Cream", "socks"): (("gel", "lining", "gel"),),
}
#: The gray green of eucalyptus that its record does not say is sprayed gold.
EUCALYPTUS = "#8fae9a"


def params(rec: dict) -> dict[str, str]:
    """What ``rec``'s words add to its drawing params; nothing for any other product."""
    drawing = rec.get("drawing", {})
    rows = ROWS.get((rec.get("product_type", ""), drawing.get("shape", "")), ())
    words = f"{rec.get('title', '')} {rec.get('description', '')}".lower()
    out: dict[str, str] = {}
    for word, key, value in rows:
        if re.search(rf"\b{re.escape(word)}\b", words):
            out.setdefault(key, value)
    if out.get("leaves") == "eucalyptus" and "foliage" not in (drawing.get("params") or {}):
        out["foliage"] = EUCALYPTUS
    return out
