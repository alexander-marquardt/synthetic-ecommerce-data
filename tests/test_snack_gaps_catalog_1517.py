"""The six snack kinds of gen#1517 in the shared catalogue build, each in a leaf of its own.

Apart from ``test_snack_gaps_1517.py`` because it reads the shared catalogue build, and the
changed-line mutants gate runs no file that does.
"""

from __future__ import annotations

import collections

from retail_ceiling import ceiling_build

AISLES = {
    "Crackers": "Biscuits & Snacks",
    "Tortilla Chips": "Biscuits & Snacks",
    "Dried Fruit": "Biscuits & Snacks",
    "Jerky": "Biscuits & Snacks",
    "Protein Bars": "Sports Nutrition",
    "Protein Powder": "Sports Nutrition",
}


def test_the_catalogue_holds_24_of_each_snack_alone_in_its_leaf():
    leaves: dict[tuple[str, ...], collections.Counter[str]] = collections.defaultdict(
        collections.Counter
    )
    for rec in ceiling_build().records:
        leaves[tuple(rec["category_path"])][rec["product_type"]] += 1
    for kind, aisle in AISLES.items():
        assert leaves["Food & Drink", aisle, kind] == {kind: 24}, kind
