"""Mutation rows for bottled water, iced tea, energy drinks, kombucha and flavored milk (#1517).

Each row plants one defect and names the test that must go red. ``mutation_check.py`` finds this
file by glob (``--only "drinks gaps:"`` re-runs the rows). A row is
``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

PREFIX = "drinks gaps"
_T = "tests/test_drinks_gaps_1517.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

_ROWS = [
    Row(
        "drinks gaps: every drink is poured in one color",
        "kit_cold_drinks.py",
        "PACKS[shape], DRINKS[shape][flavor]",
        "PACKS[shape], next(iter(DRINKS[shape].values()))",
        f"{_T} -k flavors_own_color",
        "the drink shown is its flavor's own color",
        _ROOT,
    ),
    Row(
        "drinks gaps: the two sizes are drawn alike",
        "kit_cold_drinks.py",
        "top, half = pack.sizes[pack_size]",
        "top, half = next(iter(pack.sizes.values()))",
        f"{_T} -k changes_with_the_flavor_and_the_pack",
        "each size has its own drawing",
        _ROOT,
    ),
    Row(
        "drinks gaps: the shade ignores the container's wall",
        "kit_cold_drinks.py",
        "_half_at(pack, t) * half) for t in steps",
        "half) for t in steps",
        f"{_T} -k shade_stays_inside",
        "the shade stays inside the outline",
        _ROOT,
    ),
    Row(
        "drinks gaps: a drink takes the stock storage sentence",
        "grocery.py",
        "COLD_DRINK_STORAGE.get(fam.product_type) or STORAGE_TEXT",
        "STORAGE_TEXT",
        f"{_T} -k found_in_open_food_facts",
        "no sentence of a drink stands in Open Food Facts",
        _ROOT,
    ),
]


def rows() -> list[Row]:
    return list(_ROWS)
