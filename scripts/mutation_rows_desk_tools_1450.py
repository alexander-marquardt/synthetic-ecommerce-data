"""Mutation rows for the scissors, punches, erasers, sharpeners, pens, mats and boards (gen#1450).

Each row plants one defect in the specs or their drawings and names the test that must go red.
``mutation_check.py`` finds this file by glob (``--only "desk tools:"`` re-runs the rows).
A row is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_retail_desk_tools_1450.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "erasers share the pencil sharpeners' leaf",
        "desk_tools_rows.py",
        'ERASERS = (ROOT, "Pens & Pencils", "Erasers")',
        'ERASERS = (ROOT, "Pens & Pencils", "Pencil Sharpeners")',
        f"{_T} -k has_a_leaf_of_its_own",
        "each example type has a category leaf of its own",
        _ROOT,
    ),
    (
        "kids' scissors are drawn as office scissors",
        "kit_desk_tools.py",
        '"kids": _kids_scissors,',
        '"kids": _office_scissors,',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "no highlighter is green",
        "desk_tools_rows.py",
        "INKS = (HI_YELLOW, HI_GREEN, HI_BLUE, HI_PINK, HI_ORANGE, HI_PURPLE)",
        "INKS = (HI_YELLOW, HI_BLUE, HI_PINK, HI_ORANGE, HI_PURPLE)",
        f"{_T} -k excused_a_main_color",
        "only the highlighter is excused a main color, and it is sold in yellow, green and blue",
        _ROOT,
    ),
    (
        "a decoy is sold in the color its title only names",
        "type_specs/scissors.py",
        'office scissors with grey handles.", dt.GREY)),',
        'office scissors with grey handles.", dt.GREEN)),',
        f"{_T} -k names_a_word_its_fields",
        "a decoy's query word is in its title alone",
        _ROOT,
    ),
    (
        "a pack of markers is drawn as one marker",
        "pack_copies.py",
        'CARDED = frozenset({"cutlery_piece", "highlighter_pen", "marker", "pen", "pencil"})',
        'CARDED = frozenset({"cutlery_piece", "highlighter_pen", "pen", "pencil"})',
        f"{_T} -k shows_the_count",
        "every picture shows the count its SKU sells",
        _ROOT,
    ),
]

PREFIX = "desk tools"


def rows() -> list[Row]:
    """The rows, for ``scripts/mutation_check.py`` to turn into mutations."""
    return [Row(*r) for r in ROWS]
