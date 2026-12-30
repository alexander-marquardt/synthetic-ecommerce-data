"""Mutation rows for wall art drawn as a lit canvas (gen#1546), kept out of ``mutation_check.py``.

Each row takes one property off the redraw (its light, its weave, its shadow, its brush marks) and
names the test that must go red. A row is ``(name, file, old, new, tests, property)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_wall_art_1546.py"

ROWS: list[tuple[str, str, str, str, str, str]] = [
    (
        "a picture is narrow",
        "kit_decor_pieces.py",
        "pw = (312 - (n - 1) * gap) / n",
        "pw = (212 - (n - 1) * gap) / n",
        f"{_T}::test_every_wall_art_sku_fills_half_the_product_area_lit_and_shaded",
        "a picture fills half of the product area",
    ),
    (
        "a canvas is not woven",
        "kit_decor_pieces.py",
        "        out += art.surface(ix, iy, iw, ih)\n",
        "",
        f"{_T}::test_every_variant_is_lit_shaded_and_woven_on_each_panel",
        "each panel shows its weave",
    ),
    (
        "the shadow falls toward the light",
        "kit_wall_art.py",
        'x="{x + 9 + s:.1f}"',
        'x="{x - 9 + s:.1f}"',
        f"{_T}::test_the_shadow_falls_down_and_right_of_the_picture_and_the_fill_does_not_count_it",
        "the shadow falls away from the light",
    ),
    (
        "every panel is brushed alike",
        "kit_wall_art.py",
        'random.Random(f"ground:{i}")',
        'random.Random("ground")',
        f"{_T}::test_the_panels_of_a_set_are_brushed_apart_and_draw_the_same_every_time",
        "no two panels of a set have one set of brush marks",
    ),
    (
        "the light brush marks are the ground's own color",
        "kit_wall_art.py",
        "(_tint(base, 0.4), 0.3)",
        "(_tint(base, 0.0), 0.3)",
        f"{_T}::test_the_brush_marks_show_on_a_light_and_on_a_dark_ground",
        "the brush marks show on the ground",
    ),
]

# Found by ``mutation_row.discover``: the prefix of the rows' names and the rows in one shape.
PREFIX = "wall art"


def rows() -> list[Row]:
    return [Row(*r, "src/synthetic_ecommerce_data/domains/retail") for r in ROWS]
