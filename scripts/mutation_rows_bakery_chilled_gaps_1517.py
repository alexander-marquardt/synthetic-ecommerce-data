"""Mutation rows for eggs, cream, pastries, bagels, flatbreads, salads and burgers (#1517).

Each row plants one defect and names the test that must go red. ``mutation_check.py`` finds this
file by glob (``--only "bakery chilled gaps:"`` re-runs the rows). A row is
``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

PREFIX = "bakery chilled gaps"
_T = "tests/test_bakery_chilled_gaps_1517.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

_ROWS = [
    Row(
        "bakery chilled gaps: every burger is drawn as one flavor",
        "kit_bakery_chilled.py",
        'LOOKS["burger_pack"][flavor]',
        'next(iter(LOOKS["burger_pack"].values()))',
        f"{_T} -k changes_with_the_flavor_and_the_pack",
        "each flavor has its own drawing",
        _ROOT,
    ),
    Row(
        "bakery chilled gaps: every bagel bag shows two bagels",
        "kit_bakery_chilled.py",
        "(_bagel(x, y + 4, r, *look) for x, y, r in _cells(_units(pack_size)))",
        "(_bagel(x, y + 4, r, *look) for x, y, r in _cells(2))",
        f"{_T} -k as_many_pieces",
        "a count pack shows the pieces it holds",
        _ROOT,
    ),
    Row(
        "bakery chilled gaps: an egg box is laid out once for each egg it holds",
        "pack_copies.py",
        '        "egg_carton",\n',
        "",
        "tests/test_pack_own_count_1517.py -k never_laid_out_again",
        "a drawing that shows its own count is drawn once",
        _ROOT,
    ),
    Row(
        "bakery chilled gaps: the bakery kinds take the stock storage sentence",
        "grocery.py",
        "OWN_STORAGE = COLD_DRINK_STORAGE | BAKERY_CHILLED_STORAGE",
        "OWN_STORAGE = COLD_DRINK_STORAGE",
        f"{_T} -k found_in_open_food_facts",
        "no sentence of a bakery kind stands in Open Food Facts",
        _ROOT,
    ),
]


def rows() -> list[Row]:
    return list(_ROWS)
