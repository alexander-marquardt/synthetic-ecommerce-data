"""Mutation rows for the basic clothing types (gen#1450, slice 3, rank 10).

Each row plants one defect in the basic clothing specs or their drawings and names the test that
must go red. ``mutation_check.py`` finds this file by glob (``--only "basic clothing:"`` re-runs
the rows). A row is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_retail_basic_clothing_1450.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "girls' skirts share the leotards' leaf",
        "type_specs/girls_skirt.py",
        '_PATH = ("Kids", "Girls", "Girls Skirts")',
        '_PATH = ("Kids", "Girls", "Leotards")',
        f"{_T} -k has_a_leaf_of_its_own",
        "each example type has a category leaf of its own",
        _ROOT,
    ),
    (
        "a tiered skirt is drawn as a tutu",
        "kit_basic_clothing.py",
        'if style == "tutu":',
        'if style != "pleated":',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "a tiered skirt is drawn pleated",
        "kit_basic_clothing.py",
        'elif style == "pleated":',
        'elif style != "tutu":',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "baby trousers draw no part for a class 1 decoy to name",
        "kit_basic_clothing.py",
        'details.register_parts("baby_trousers", {"waistband": details.WAIST})\n',
        "",
        f"{_T} -k has_a_leaf_of_its_own",
        "the ceiling build plans every clothing type's class 1 decoys",
        _ROOT,
    ),
]

PREFIX = "basic clothing"


def rows() -> list[Row]:
    """The rows, for ``scripts/mutation_check.py`` to turn into mutations."""
    return [Row(*r) for r in ROWS]
