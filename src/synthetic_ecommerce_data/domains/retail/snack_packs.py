"""Which brand's bag, and what is in it, for each nuts and popcorn drawing (gen#1515).

A scaled style takes its template's drawing under another brand, so the brand is read from the
record as its image is drawn, as :mod:`chocolate_brands` reads a chocolate pack's.
"""

from __future__ import annotations

SHAPES = frozenset({"snack_bag"})


def params(rec: dict) -> dict[str, str]:
    """The bag's brand and, where its row names none, its contents by its label; for any other
    shape, nothing."""
    drawing = rec["drawing"]
    if drawing["shape"] not in SHAPES:
        return {}
    snack = drawing.get("params", {}).get("snack") or drawing["label"]
    return {"brand": rec["brand"], "snack": snack}
