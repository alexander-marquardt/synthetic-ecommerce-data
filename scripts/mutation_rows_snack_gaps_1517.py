"""Mutation rows for crackers, tortilla chips, dried fruit, jerky, protein bars and powder (#1517).

Each row plants one defect and names the test that must go red. ``mutation_check.py`` finds this
file by glob (``--only "snack gaps:"`` re-runs the rows). A row is
``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

PREFIX = "snack gaps"
_T = "tests/test_snack_gaps_1517.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

_ROWS = [
    Row(
        "snack gaps: turkey jerky is marked vegetarian",
        "grocery_snack_gap_families.py",
        'F("Honey Turkey Jerky", "#d09a2e", "hx")',
        'F("Honey Turkey Jerky", "#d09a2e", "h")',
        f"{_T} -k dietary_marks_agree",
        "a dietary mark agrees with the ingredients",
        _ROOT,
    ),
    Row(
        "snack gaps: a pack prints the two-word label",
        "grocery.py",
        "LABELS |= SNACK_GAP_LABELS\n",
        "",
        f"{_T} -k keeps_the_whole_flavor",
        "the word that makes a product different stays on its pack",
        _ROOT,
    ),
    Row(
        "snack gaps: every cracker box holds the same crackers",
        "kit_snack_gaps.py",
        'LOOKS["cracker_box"][flavor]',
        'next(iter(LOOKS["cracker_box"].values()))',
        f"{_T} -k changes_with_the_flavor_and_the_pack",
        "each flavor has its own drawing",
        _ROOT,
    ),
    Row(
        "snack gaps: a snack takes the stock storage sentence",
        "grocery.py",
        "OWN_STORAGE = COLD_DRINK_STORAGE | SNACK_GAP_STORAGE",
        "OWN_STORAGE = COLD_DRINK_STORAGE",
        f"{_T} -k found_in_open_food_facts",
        "no sentence of a snack stands in Open Food Facts",
        _ROOT,
    ),
]


def rows() -> list[Row]:
    return list(_ROWS)
