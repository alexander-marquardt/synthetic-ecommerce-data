"""Mutation rows for the costumes and dress-up types (gen#1450, slice 1).

Each row plants one defect in the costume specs, their drawings or their size ladder and names
the test that must go red. ``mutation_check.py`` finds this file by glob (``--only "costumes:"``
re-runs the rows). A row is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_retail_costumes_1450.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "art masks share the character masks' leaf",
        "costumes_rows.py",
        'ART_MASKS = (*ROOT, "Costume Masks", "Art Masks")',
        "ART_MASKS = CHARACTER_MASKS",
        f"{_T} -k has_a_leaf_of_its_own",
        "each example type has a category leaf of its own",
        _ROOT,
    ),
    (
        "two themes share a picture",
        "kit_costumes.py",
        '"witch": _witch,',
        '"witch": _wizard,',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "a small costume shrinks to the shared smallest rung",
        "size_ladder_families/costumes.py",
        '    "costume": 0.86,\n',
        "",
        f"{_T} -k fills_half_its_picture",
        "every style fills half its picture at its smallest size",
        _ROOT,
    ),
    (
        "a costume's size is no axis",
        "size_axes.py",
        '    "Costume": ("size",),\n',
        "",
        f"{_T} -k sized_by_letter",
        "a costume's size ranks its SKUs",
        _ROOT,
    ),
]

PREFIX = "costumes"


def rows() -> list[Row]:
    """The rows, for ``scripts/mutation_check.py`` to turn into mutations."""
    return [Row(*r) for r in ROWS]
