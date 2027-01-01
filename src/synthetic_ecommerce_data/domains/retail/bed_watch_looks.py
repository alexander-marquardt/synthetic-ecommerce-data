"""What a bed, mattress, bodysuit, watch, keyring or key clip's picture shows of its record
(gen#1192).

Their shapes' params hold part of it (a bed's headboard, a watch's strap, a mattress's depth). The
rest is in the words of the record: a bed's timber, metal or cloth, a mattress's make, a
bodysuit's fabric, which charm hangs on a keyring and which clip holds the keys. A derived style
keeps the title of the template it came from after its range, so it reads the same. :func:`params`
adds them as the image is drawn (``export.drawing_spec``), with the SKU's bed size.
"""

from __future__ import annotations

import re

#: Product type -> its rows: (the words of the title or the description, the param and its value).
#: The first row whose words are found wins; the last names no words, and is any other product's.
ROWS: dict[str, tuple[tuple[str, str, str], ...]] = {
    "Bed": (
        ("velvet", "finish", "velvet"),
        ("boucle", "finish", "boucle"),
        ("painted wooden", "finish", "painted"),
        ("", "finish", "natural"),
    ),
    "Mattress": (
        ("pocket", "make", "pocket"),
        ("open coil", "make", "coil"),
        ("memory foam", "make", "foam"),
        ("orthopaedic", "make", "orthopedic"),
        ("hybrid", "make", "hybrid"),
        ("rolled", "make", "rolled"),
        ("gel", "make", "gel"),
        ("", "make", "pocket"),
    ),
    "Bodysuit": (
        ("corset", "fabric", "corset"),
        ("cami", "fabric", "cami"),
        ("leather", "fabric", "leather"),
        ("suede", "fabric", "suede"),
        ("cashmere", "fabric", "cashmere"),
        ("ribbed", "fabric", "ribbed"),
        ("modal", "fabric", "modal"),
        ("", "fabric", "cotton"),
    ),
    "Watch": (
        ("water resistance", "dial", "diver"),
        ("sunray", "dial", "sunray"),
        ("", "dial", "slim"),
    ),
    "Keyring": (
        ("fox", "kind", "fox"),
        ("hare", "kind", "hare"),
        ("wooden owl", "kind", "wooden owl"),
        ("owl", "kind", "owl"),
        ("bee", "kind", "bee"),
        ("hedgehog", "kind", "hedgehog"),
        ("", "kind", "fob"),
    ),
    "Key Clips": (
        ("belt", "kind", "belt clip"),
        ("leather", "kind", "leather clip"),
        ("carabiner", "kind", "carabiner"),
        ("", "kind", "brass clip"),
    ),
}
#: The types sold by bed size: each size is drawn at its own width.
SIZED = ("Bed", "Mattress")


def params(rec: dict, sku: dict) -> dict[str, str]:
    """What ``rec``'s words and ``sku``'s bed size add to its drawing params; nothing for any
    other product type."""
    rows = ROWS.get(rec.get("product_type", ""))
    if rows is None:
        return {}
    words = f"{rec.get('title', '')} {rec.get('description', '')}".lower()
    out = next(
        {key: value}
        for word, key, value in rows
        if not word or re.search(rf"\b{re.escape(word)}\b", words)
    )
    if rec["product_type"] in SIZED and "bed_size" in sku:
        out["size"] = str(sku["bed_size"]).split(" (")[0].removesuffix(" Size").lower()
    return out
