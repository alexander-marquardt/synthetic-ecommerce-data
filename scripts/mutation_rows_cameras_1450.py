"""Mutation rows for the cameras and camera accessories (gen#1450, slice 2).

Each row plants one defect in the camera specs or their drawings and names the test that must go
red. ``mutation_check.py`` finds this file by glob (``--only "cameras:"`` re-runs the rows). A row
is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_retail_cameras_1450.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "action cameras share the digital cameras' leaf",
        "cameras_rows.py",
        'ACTION = (*ROOT, "Action Cameras")',
        "ACTION = DIGITAL",
        f"{_T} -k has_a_leaf_of_its_own",
        "each example type has a category leaf of its own",
        _ROOT,
    ),
    (
        "two camera styles share a picture",
        "kit_cameras.py",
        '"dslr": _dslr,',
        '"dslr": _bridge,',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "a macro lens is drawn narrow",
        "kit_cameras.py",
        '"macro": ((110, 40, "body"), (122, 118, "grip"), (110, 48, "scale"), (118, 40, "body")),',
        '"macro": ((60, 40, "body"), (62, 118, "grip"), (60, 48, "scale"), (58, 40, "body")),',
        f"{_T} -k fills_half_its_picture",
        "every style fills half its picture",
        _ROOT,
    ),
]

PREFIX = "cameras"


def rows() -> list[Row]:
    """The rows, for ``scripts/mutation_check.py`` to turn into mutations."""
    return [Row(*r) for r in ROWS]
