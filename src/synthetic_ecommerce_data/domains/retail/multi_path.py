"""A retail product filed at more than one category path (gen#602).

A product document carries ``category_paths``: its primary ``category_path`` first, then each
further path it is also filed at. The mugs are the worked example (``docs/retail-prototype.md``,
"A product at several category paths"): a gift mug sits at Gifts > Mugs only and an everyday mug
at Home > Kitchen & Dining > Drinkware > Mugs only, and an everyday mug that is a good gift too
(:data:`gift_mug.EVERYDAY`, gen#1522) is filed at both.
The court shoes are the other pair (gen#606): a retailer keeps Heels as its own group and
treats dress as an occasion across types, so a court shoe stays under Heels and is under Formal
Shoes too. Its second path ends in ``Court Shoes`` because a leaf is never a parent. A sofa sold
with a corner version (:mod:`sofa_groups`, gen#808) sits at ``Sofas`` and is filed at ``Sofas >
Corner Sofas`` too, so a shopper who narrows to corner sofas finds its corner version. The
eyewear already in the catalog is filed under the Eyewear department too (gen#1520): sunglasses
at ``Eyewear > Sunglasses > Womens Sunglasses``, ski and swimming goggles at ``Eyewear > Sports
Eyewear``, each beside its own place, which stays primary (the industrial protective glasses join
them from :mod:`...industrial.multi_path`). Every racket sports pair is filed at ``Eyewear > Sports
Eyewear`` too, and one rated for work as well (:func:`racket_sports_eyewear.work_rated`) at both
protective places, the Eyewear one and the Workshop & Safety one (gen#1520). A safety boot
(gen#1519) is sold in a retailer's boots section and in a trade supplier's safety section: the
men's and the women's sit at ``<Root> > Shoes > Boots > Safety Boots`` and are filed at
:data:`FOOT_PROTECTION` too. A leather gardening glove is filed at Hand Protection > Work Gloves
too, and :mod:`...industrial.multi_path` files two kinds of industrial glove in a retail section
(gen#1521). Foot Protection and Work Gloves are only ever a second path for a retail product, so
neither has a pair. Nothing else in the catalog is filed twice yet.

A pair is keyed by the path the build record sits at. The decoy mugs of :mod:`decor_rows` (an
ornament, a thank-you card) sit at the Home path, and keep that one path as every Home mug does.
A decoy court shoe is a court shoe, so it is filed at both, and so is a decoy safety boot.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.gifts_rows import MUG_PATH as MUG_GIFTS
from synthetic_ecommerce_data.domains.retail.type_specs import gift_mug, racket_sports_eyewear

MUG_HOME = ("Home", "Kitchen & Dining", "Drinkware", "Mugs")
COURT_HEELS = ("Womens", "Shoes", "Heels", "Court Shoes")
COURT_FORMAL = ("Womens", "Shoes", "Formal Shoes", "Court Shoes")
#: The pair a court shoe is filed at; the build record sits at the Heels path.
COURT_PATHS = (COURT_HEELS, COURT_FORMAL)
SOFAS = ("Home", "Furniture", "Sofas")
CORNER_SOFAS = (*SOFAS, "Corner Sofas")
SAFETY_BOOTS = tuple((root, "Shoes", "Boots", "Safety Boots") for root in ("Mens", "Womens"))
#: The industrial path every safety boot is also filed at (gen#1519), beside Eye protection.
FOOT_PROTECTION = ("Workshop & Safety", "Safety", "Foot Protection", "Safety Boots")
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
RACKET_EYEWEAR = racket_sports_eyewear.PATH
#: Where a racket sports pair is filed besides its own place; a pair rated for work is a pair of
#: protective glasses too, so it joins the industrial ones in both their places (gen#1520).
RACKET_SPORTS_EYEWEAR = ("Eyewear", "Sports Eyewear", "Racket Sports Eyewear")
PROTECTIVE_PATHS = (
    ("Eyewear", "Protective Glasses"),
    ("Workshop & Safety", "Safety", "Eye Protection", "Protective Glasses"),
)


def other_paths(rec: dict) -> list[tuple[str, ...]]:
    """The further paths ``rec`` is also filed at: empty for a product with one path."""
    here = tuple(rec["category_path"])
    if here == MUG_GIFTS:
        return [MUG_HOME] if rec["product_id"] in gift_mug.everyday_ids() else []
    if here in COURT_PATHS:
        return [p for p in COURT_PATHS if p != here]
    if here in SAFETY_BOOTS:
        return [FOOT_PROTECTION]
    if here == SOFAS and any(s.get("configuration") == "Corner" for s in rec["skus"]):
        return [CORNER_SOFAS]
    if here == GARDENING_GLOVES and _glove_style(rec) in LEATHER_GLOVE_STYLES:
        return [WORK_GLOVES]
    if here in EYEWEAR:
        return [EYEWEAR[here]]
    if here == RACKET_EYEWEAR:
        work = racket_sports_eyewear.work_rated(rec)
        return [RACKET_SPORTS_EYEWEAR, *(PROTECTIVE_PATHS if work else ())]
    return []


def _glove_style(rec: dict) -> str | None:
    return next((e["value"] for e in rec["attributes"] if e["key"] == "glove_style"), None)
