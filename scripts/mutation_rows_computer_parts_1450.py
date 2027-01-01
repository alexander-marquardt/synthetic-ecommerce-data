"""Mutation rows for the drives, graphics cards, boards and mouse pads (gen#1450, slice 3).

Each row plants one defect in the specs or their drawings and names the test that must go red.
``mutation_check.py`` finds this file by glob (``--only "computer parts:"`` re-runs the rows).
A row is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_retail_computer_parts_1450.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "disc drives share the USB flash drives' leaf",
        "computer_parts_rows.py",
        'DISC = (*STORAGE, "Disc Drives")',
        'DISC = (*STORAGE, "USB Flash Drives")',
        f"{_T} -k has_a_leaf_of_its_own",
        "each example type has a category leaf of its own",
        _ROOT,
    ),
    (
        "two hard drive styles share a picture",
        "kit_computer_parts.py",
        '"rugged": _rugged_hdd,',
        '"rugged": _portable_hdd,',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "a low-profile graphics card is drawn as a narrow strip",
        "kit_computer_parts.py",
        "_card(paint, base, 54, 366, 100, 284, 1)",
        "_card(paint, base, 54, 366, 170, 214, 1)",
        f"{_T} -k fills_half_its_picture",
        "every style fills half its picture",
        _ROOT,
    ),
    (
        "no USB flash drive is green",
        "type_specs/usb_flash_drive.py",
        "(cp.BLACK, cp.GREEN, cp.YELLOW), 16,",
        "(cp.BLACK, cp.YELLOW), 16,",
        f"{_T} -k six_main_colors",
        "each type sold by color offers the six main colors",
        _ROOT,
    ),
    (
        "a graphics card states a color its one finish does not offer",
        "type_specs/graphics_card.py",
        'a("connection", "Connection", connection), colorless=True)',
        'a("connection", "Connection", connection))',
        f"{_T} -k carries_no_color",
        "a type in one finish carries no color",
        _ROOT,
    ),
    (
        "a decoy is sold in the color its title only names",
        "type_specs/hard_drive.py",
        'easy to find in a bag.", cp.BLACK)),',
        'easy to find in a bag.", cp.RED)),',
        f"{_T} -k names_a_word_its_fields",
        "a decoy's query word is in its title alone",
        _ROOT,
    ),
]

PREFIX = "computer parts"


def rows() -> list[Row]:
    """The rows, for ``scripts/mutation_check.py`` to turn into mutations."""
    return [Row(*r) for r in ROWS]
