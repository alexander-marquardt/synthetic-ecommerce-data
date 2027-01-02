"""Mutation rows for soups, dips and sandwiches and their check against Open Food Facts (#1517).

Each row plants one defect and names the test that must go red. ``mutation_check.py`` finds this
file by glob (``--only "lunch:"`` re-runs the rows). A row is
``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

PREFIX = "lunch"
_T = "tests/test_lunch_gaps_1517.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

_ROWS = [
    Row(
        "lunch: a family's stated count is ignored",
        "grocery.py",
        "        if f.styles\n",
        "        if False\n",
        f"{_T} -k takes_no_budget",
        "a family holds the count it states",
        _ROOT,
    ),
    Row(
        "lunch: a soup's bowl ignores its flavor",
        "kit_lunch.py",
        "color, bits = FOODS[flavor]",
        'color, bits = FOODS["Hummus"]',
        f"{_T} -k flavors_own_color",
        "the food shown is its flavor's own color",
        _ROOT,
    ),
    Row(
        "lunch: a decoy takes a dealt range name",
        "grocery.py",
        "        if named:  #",
        "        if False:  #",
        f"{_T} -k text_match_decoys",
        "a decoy's title holds a word of its query",
        _ROOT,
    ),
    Row(
        "lunch: the off check ignores a product's brand",
        "off_check.py",
        '[("brand", title, b)',
        '[("title", title, b)',
        f"{_T} -k off_check",
        "a real brand is found where it stands",
        "scripts",
    ),
    Row(
        "lunch: the brand check reads no brand of the dump",
        "off_check.py",
        "uses.update(held(brands))",
        "uses.update(())",
        f"{_T} -k brand_check",
        "each brand the dump holds is named",
        "scripts",
    ),
]


def rows() -> list[Row]:
    return list(_ROWS)
