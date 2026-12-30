"""Mutation rows for the tiles and cabinet pulls (gen#1546), kept out of ``mutation_check.py``.

Each row takes one property off the redraw (its light, its relief, its shadow) and names the test
that must go red. A row is ``(name, file, old, new, tests, property)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_tile_and_pull_1546.py"

ROWS: list[tuple[str, str, str, str, str, str]] = [
    (
        "a tile panel is small",
        "kit_bath_kitchen.py",
        "x0, y0, s = 64, 64, 272",
        "x0, y0, s = 104, 104, 192",
        f"{_T} -k test_every_sku_fills_half",
        "a tile panel fills half of the product area",
    ),
    (
        "a pull is flat metal",
        "kit_glaze_metal.py",
        "return [_path(d, paint, width), _wash(d, gid)]",
        "return [_path(d, paint, width)]",
        f"{_T} -k 'test_every_variant and cabinet_pull'",
        "the metal of a pull is lit and shaded",
    ),
    (
        "a tile's bevels are lit from below",
        "kit_glaze_metal.py",
        "if facing > 0 else (_K",
        "if facing < 0 else (_K",
        f"{_T} -k test_each_tile_is_raised",
        "a tile's upper left edges are lit",
    ),
    (
        "a pull's shadow falls toward the light",
        "kit_glaze_metal.py",
        "translate({far / 2:.1f} {far:.1f})",
        "translate({-far / 2:.1f} {-far:.1f})",
        f"{_T}::test_the_tiles_shade_the_grout_and_the_pull_shades_the_door",
        "a pull's shadow falls away from the light",
    ),
    (
        "every tile is speckled alike",
        "kit_glaze_metal.py",
        'random.Random(f"tile:{i}")',
        'random.Random("tile")',
        f"{_T}::test_no_two_tiles_side_by_side_are_alike_and_a_panel_draws_the_same_every_time",
        "no two tiles of a panel have one set of specks",
    ),
]

# Found by ``mutation_row.discover``: the prefix of the rows' names and the rows in one shape.
PREFIX = "tile and pull"


def rows() -> list[Row]:
    return [Row(*r, "src/synthetic_ecommerce_data/domains/retail") for r in ROWS]
