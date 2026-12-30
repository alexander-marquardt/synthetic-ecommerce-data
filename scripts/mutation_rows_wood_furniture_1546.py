"""Mutation rows for the furniture drawn as timber (gen#1546), kept out of ``mutation_check.py``.

Each row takes one property off the redraw (its light, its fill, its grain, its shadow) and names
the test that must go red. A row is ``(name, file, old, new, tests, property)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_wood_furniture_1546.py"

ROWS: list[tuple[str, str, str, str, str, str]] = [
    (
        "a tall chest is narrow",
        "kit_furniture.py",
        '"tall": (212.0, 262.0)',
        '"tall": (132.0, 262.0)',
        f"{_T} -k test_every_sku_fills_half",
        "a tall chest fills half of the product area",
    ),
    (
        "a drinks cabinet is narrow",
        "kit_storage_furniture.py",
        "BAR = (216.0, 266.0, 38.0)",
        "BAR = (136.0, 266.0, 38.0)",
        f"{_T} -k test_every_sku_fills_half",
        "a drinks cabinet fills half of the product area",
    ),
    (
        "every board has one grain",
        "wood_finish.py",
        'random.Random(f"grain:{seed}")',
        'random.Random("grain")',
        f"{_T}::test_each_front_is_a_board_with_a_grain_of_its_own",
        "no two fronts of a piece have one grain",
    ),
    (
        "the grain of a dark finish is darker still",
        "wood_finish.py",
        "ink = _tint(base, 0.3) if dark else _shade(base, 0.38)",
        "ink = _shade(base, 0.38)",
        f"{_T}::test_the_grain_shows_on_a_light_and_on_a_dark_finish",
        "the grain shows on a dark finish",
    ),
    (
        "a chest has no ground shadow",
        "kit_furniture.py",
        "out = [wood.DEFS, _ground(200, floor, (w + d) / 2 + 6), ",
        "out = [wood.DEFS, ",
        f"{_T}::test_the_piece_stands_on_a_ground_shadow_the_fill_does_not_count",
        "a chest stands on a ground shadow",
    ),
]

# Found by ``mutation_row.discover``: the prefix of the rows' names and the rows in one shape.
PREFIX = "wood furniture"


def rows() -> list[Row]:
    return [Row(*r, "src/synthetic_ecommerce_data/domains/retail") for r in ROWS]
