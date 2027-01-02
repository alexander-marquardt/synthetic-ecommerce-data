"""Mutation rows for the eight cupboard kinds (#1517).

Each row plants one defect and names the test that must go red. ``mutation_check.py`` finds this
file by glob (``--only "cupboard gaps:"`` re-runs the rows). A row is
``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

PREFIX = "cupboard gaps"
_T = "tests/test_cupboard_gaps_1517.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

_ROWS = [
    Row(
        "cupboard gaps: every syrup is poured in one color",
        "kit_cupboard.py",
        'LOOKS["syrup_bottle"][flavor]',
        'next(iter(LOOKS["syrup_bottle"].values()))',
        f"{_T} -k changes_with_the_flavor_and_the_pack",
        "each flavor has its own drawing",
        _ROOT,
    ),
    Row(
        "cupboard gaps: marshmallows are marked vegetarian",
        "grocery_cupboard_families.py",
        'F("Mini Marshmallows", "#e07a9a", "x")',
        'F("Mini Marshmallows", "#e07a9a")',
        f"{_T} -k dietary_mark_agrees",
        "no product that lists gelatine is marked vegetarian",
        _ROOT,
    ),
    Row(
        "cupboard gaps: a pack prints the title's last words",
        "grocery.py",
        "LABELS |= CUPBOARD_LABELS",
        "CUPBOARD_LABELS",
        f"{_T} -k prints_what_sets",
        "each flavor's pack prints a word of its own",
        _ROOT,
    ),
    Row(
        "cupboard gaps: the cupboard kinds take the stock storage sentence",
        "grocery.py",
        " | CUPBOARD_STORAGE",
        "",
        f"{_T} -k found_in_open_food_facts",
        "no cupboard kind carries a sentence of Open Food Facts",
        _ROOT,
    ),
    Row(
        "cupboard gaps: a creamer's label drops its noun",
        "grocery_cupboard_families.py",
        '"Vanilla Creamer"): "Vanilla Creamer"',
        '"Vanilla Creamer"): "Vanilla"',
        f"{_T} -k names_the_flavor",
        "a label ends on the product's noun",
        _ROOT,
    ),
    Row(
        "cupboard gaps: a label stays on one row",
        "kit_cupboard_chilled.py",
        "    for cut in cuts:",
        "    for cut in cuts[:1]:",
        f"{_T} -k printed_whole",
        "a label prints in letters a shopper can read",
        _ROOT,
    ),
]


def rows() -> list[Row]:
    return list(_ROWS)
