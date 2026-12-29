"""Mutation rows for the tires, wheels, car parts and trailer parts (gen#1450, slice 3).

Each row plants one defect in the part specs or their drawings and names the test that must go
red. ``mutation_check.py`` finds this file by glob (``--only "vehicle parts:"`` re-runs the rows).
A row is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_retail_vehicle_parts_1450.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "car wheels share the tires' leaf",
        "vehicle_parts_rows.py",
        'WHEELS = (DEPARTMENT, "Tires & Wheels", "Car Wheels")',
        "WHEELS = TIRES",
        f"{_T} -k has_a_leaf_of_its_own",
        "each example type has a category leaf of its own",
        _ROOT,
    ),
    (
        "two brake pad fits share a picture",
        "kit_vehicle_parts.py",
        '"rear axle": (_rear_pad, ((104, 112), (296, 112), (104, 288), (296, 288))),',
        '"rear axle": (_front_pad, ((200, 112), (200, 292))),',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "a motorcycle tire is drawn narrow",
        "kit_vehicle_parts.py",
        '"motorcycle": (84, 136, 0.68, ()),',
        '"motorcycle": (30, 60, 0.68, ()),',
        f"{_T} -k fills_half_its_picture",
        "every style fills half its picture",
        _ROOT,
    ),
    (
        "a set's rows lose their count, so the pack layout multiplies the set",
        "vehicle_parts_rows.py",
        "if count > 1 else ()",
        "if count > 99 else ()",
        f"{_T} -k count_its_title_states",
        "a picture shows the count its title states",
        _ROOT,
    ),
    (
        "a set of four pads is drawn as two",
        "type_specs/car_part.py",
        '"Semi-Metallic", count=4)',
        '"Semi-Metallic", count=2)',
        f"{_T} -k count_its_title_states",
        "a picture shows the count its title states",
        _ROOT,
    ),
]

PREFIX = "vehicle parts"


def rows() -> list[Row]:
    """The rows, for ``scripts/mutation_check.py`` to turn into mutations."""
    return [Row(*r) for r in ROWS]
