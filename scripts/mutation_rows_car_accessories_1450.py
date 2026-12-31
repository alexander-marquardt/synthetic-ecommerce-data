"""Mutation rows for the car accessories and care types (gen#1450, slice 3).

Each row plants one defect in the car accessory paths, their drawings, their colors or their
decoys and names the test that must go red. ``mutation_check.py`` finds this file by glob
(``--only "car accessories:"`` re-runs the rows). A row is ``(name, file, old, new, test, prop,
root)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_retail_car_accessories_1450.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "cup holder coasters share the seat organizers' leaf",
        "car_accessories_rows.py",
        'COASTERS = (DEPARTMENT, "Interior", "Cup Holder Coasters")',
        "COASTERS = SEAT_ORGANIZERS",
        f"{_T} -k has_a_leaf_of_its_own",
        "each example type has a category leaf of its own",
        _ROOT,
    ),
    (
        "two sticker designs share a picture",
        "kit_car_accessories.py",
        '"paw prints": _paw_prints,',
        '"paw prints": _mountains,',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "a dent repair kit is sold by color",
        "car_accessories_rows.py",
        "colorless=colors in ((CASE,), (BOTTLE,))",
        "colorless=colors in ((BOTTLE,),)",
        f"{_T} -k offers_its_colors",
        "a kit and a bottle carry no color a shopper picks",
        _ROOT,
    ),
    (
        "a decoy's class is not the one its query names",
        "type_specs/dent_repair_kit.py",
        'Decoy(6, "silver dent repair kit"',
        'Decoy(4, "silver dent repair kit"',
        f"{_T} -k decoy_names",
        "each type has a class 4 and a class 6 decoy",
        _ROOT,
    ),
    (
        "tail light repair tape loses its lens colors exception",
        "main_colors.py",
        '    "Tail Light Repair Tape": "the lens it mends: red, amber, clear or smoked grey'
        ' (gen#1450)",\n',
        "",
        "tests/test_retail_main_colors_275.py",
        "a type sold by color offers the six main colors unless it is an exception",
        _ROOT,
    ),
]

PREFIX = "car accessories"


def rows() -> list[Row]:
    """The rows, for ``scripts/mutation_check.py`` to turn into mutations."""
    return [Row(*r) for r in ROWS]
