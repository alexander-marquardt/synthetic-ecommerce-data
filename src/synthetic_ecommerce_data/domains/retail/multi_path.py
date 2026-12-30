"""A retail product filed at more than one category path (gen#602).

A mug is both a piece of Home > Kitchen & Dining > Drinkware and a gift: it sat at one of the two
paths, so a shopper who browsed the other tree never met it. A product document now carries
``category_paths``: its primary ``category_path`` first, then each further path it is also filed
at. The mugs are the worked example (``docs/retail-prototype.md``, "A product at several category
paths"). The court shoes are the other pair (gen#606): a retailer keeps Heels as its own group and
treats dress as an occasion across types, so a court shoe stays under Heels and is under Formal
Shoes too. Its second path ends in ``Court Shoes`` because a leaf is never a parent. A sofa sold
with a corner version (:mod:`sofa_groups`, gen#808) sits at ``Sofas`` and is filed at ``Sofas >
Corner Sofas`` too, so a shopper who narrows to corner sofas finds its corner version. The
eyewear already in the catalog is filed under the Eyewear department too (gen#1520): sunglasses
at ``Eyewear > Sunglasses > Womens Sunglasses``, ski and swimming goggles at ``Eyewear > Sports
Eyewear``, each beside its own place, which stays primary (the industrial protective glasses join
them from :mod:`...industrial.multi_path`). A leather gardening glove is filed at Hand Protection >
Work Gloves too (gen#1521). Nothing else in the catalog is filed twice yet.

A pair is keyed by the path the build record sits at. The decoy mugs of :mod:`decor_rows` (an
ornament, a thank-you card) sit at the Home path too, and keep that one path: they are the wrong
answer to "mug". A decoy court shoe is a court shoe, so it is filed at both.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import decor_rows

MUG_HOME = ("Home", "Kitchen & Dining", "Drinkware", "Mugs")
MUG_GIFTS = ("Gifts", "Mugs & Drinkware")
COURT_HEELS = ("Womens", "Shoes", "Heels", "Court Shoes")
COURT_FORMAL = ("Womens", "Shoes", "Formal Shoes", "Court Shoes")
#: The pair a mug is filed at, whichever of the two its build record sits at.
MUG_PATHS = (MUG_HOME, MUG_GIFTS)
#: The pair a court shoe is filed at; the build record sits at the Heels path.
COURT_PATHS = (COURT_HEELS, COURT_FORMAL)
SOFAS = ("Home", "Furniture", "Sofas")
CORNER_SOFAS = (*SOFAS, "Corner Sofas")
#: A leather gardening glove is a work glove too (gen#1521): filed at the trade section as well.
GARDENING_GLOVES = ("Garden", "Garden Tools", "Gardening Gloves")
WORK_GLOVES = ("Workshop & Safety", "Safety", "Hand Protection", "Work Gloves")
LEATHER_GLOVE_STYLES = frozenset({"Leather", "Gauntlet"})
#: A path whose every product is also filed under Eyewear -> that Eyewear path (gen#1520).
EYEWEAR = {
    ("Womens", "Accessories", "Sunglasses"): ("Eyewear", "Sunglasses", "Womens Sunglasses"),
    ("Sports & Outdoors", "Winter Sports", "Ski Goggles"): (
        "Eyewear", "Sports Eyewear", "Ski Goggles",
    ),
    ("Sports & Outdoors", "Swimming", "Swimming Goggles"): (
        "Eyewear", "Sports Eyewear", "Swimming Goggles",
    ),
}  # fmt: skip


def other_paths(rec: dict) -> list[tuple[str, ...]]:
    """The further paths ``rec`` is also filed at: empty for a product with one path."""
    here = tuple(rec["category_path"])
    if here in MUG_PATHS and rec["product_id"] in decor_rows.decoy_ids():
        return []
    for pair in (MUG_PATHS, COURT_PATHS):
        if here in pair:
            return [p for p in pair if p != here]
    if here == SOFAS and any(s.get("configuration") == "Corner" for s in rec["skus"]):
        return [CORNER_SOFAS]
    if here == GARDENING_GLOVES and _glove_style(rec) in LEATHER_GLOVE_STYLES:
        return [WORK_GLOVES]
    if here in EYEWEAR:
        return [EYEWEAR[here]]
    return []


def _glove_style(rec: dict) -> str | None:
    return next((e["value"] for e in rec["attributes"] if e["key"] == "glove_style"), None)
