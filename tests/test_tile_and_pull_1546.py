"""Tiles are drawn glazed and in relief, cabinet pulls as lit metal (gen#1546, slice 3).

Both were flat shapes with an ink outline. Every Tile and Cabinet Hardware SKU in the built
templates is measured here with #1129's sweep, so a product or a pack added later is held to it
too, and so is every variant either shape draws, whether or not a product sells it yet.
"""

from __future__ import annotations

import functools
import itertools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    kit_bath_kitchen,
    scale,
)

FLOOR = 0.50
BLUE, BLACK, WHITE = "#2f6db5", "#26262a", "#f2efe8"
SHAPES = {"Tile": "tile", "Cabinet Hardware": "cabinet_pull"}
#: How many tiles a panel of each form lays.
TILES = {"square": 16, "subway": 36, "hexagon": 33}
VARIANTS = [
    (shape, dict(zip(table, values, strict=True)))
    for shape in SHAPES.values()
    for table in [kit_bath_kitchen.PARAMS[shape]]
    for values in itertools.product(*table.values())
]


@functools.cache
def _records(product_type: str) -> tuple[dict, ...]:
    return tuple(r for r in scale.templates() if r["product_type"] == product_type)


def _draw(shape: str, color: str = BLUE, **params: str) -> str:
    kit.register_all()
    fill = kit.Fill("solid", color, "#333333", "#f2d14b")
    return kit.render(shape, fill, params=params or None)


def _tags(svg: str, cls: str) -> list[str]:
    return re.findall(rf'<\w+[^>]*class="{cls}"[^>]*>', svg)


def _points(tag: str) -> list[tuple[float, float]]:
    (d,) = re.findall(r' d="([^"]+)"', tag)
    return [(float(x), float(y)) for x, y in re.findall(r"([\d.]+),([\d.]+)", d)]


def _lit_and_shaded(got: pf.Measure) -> bool:
    return got.highlight and got.shadow and not got.flat


@pytest.mark.parametrize("product_type", SHAPES)
def test_every_sku_fills_half_the_product_area_lit_and_shaded(product_type: str) -> None:
    short, checked = [], 0
    records = _records(product_type)
    assert records, f"the templates hold no {product_type}"
    for rec in records:
        assert rec["drawing"]["shape"] == SHAPES[product_type], rec["product_id"]
        for sku in rec["skus"]:
            checked += 1
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            if got.cover < FLOOR or not _lit_and_shaded(got):
                short.append(sku["sku"])
    assert checked >= 200
    assert short == [], f"{len(short)} of {checked}: {short[:3]}"


@pytest.mark.parametrize(
    ("shape", "params"), VARIANTS, ids=lambda v: v if isinstance(v, str) else "-".join(v.values())
)
def test_every_variant_fills_half_the_product_area_lit_and_shaded(shape: str, params: dict) -> None:
    for color in (BLUE, BLACK, WHITE):
        svg = _draw(shape, color, **params)
        got = pf.measure(svg, pf.TURN_AREA)
        assert got.cover >= FLOOR and _lit_and_shaded(got), color
        if shape == "cabinet_pull":  # the metal itself, not only the door it is on
            assert _lit_and_shaded(pf.measure(svg, pf.TURN_AREA, only="pull")), color


@pytest.mark.parametrize("form", TILES)
def test_each_tile_is_raised_its_upper_left_lit_and_its_lower_right_in_shade(form: str) -> None:
    svg = _draw("tile", form=form)
    tiles = _tags(svg, "tile")
    assert len(tiles) == TILES[form]
    lit, dark = _tags(svg, "lit-edge"), _tags(svg, "dark-edge")
    sides = len(_points(tiles[0]))
    assert len(lit) == len(dark) == len(tiles) * sides // 2
    middle = [
        sum(p[1] for p in _points(tiles[0])) / sides,
        sum(p[0] for p in _points(tiles[0])) / sides,
    ]
    for edges, sign in ((lit, -1), (dark, 1)):
        for tag in edges[: sides // 2]:
            corners = _points(tag)
            x, y = (sum(p[k] for p in corners) / len(corners) for k in (0, 1))
            assert sign * ((x - middle[1]) * 0.5 + (y - middle[0])) > 0, "the light is up and left"


def test_the_tiles_shade_the_grout_and_the_pull_shades_the_door() -> None:
    svg = _draw("tile")
    (shadow,) = _tags(svg, "tile-shadow")
    tile = _tags(svg, "tile")[0]
    (sx, sy), (x, y) = _points(shadow)[0], _points(tile)[0]
    assert sx > x and sy > y
    assert svg.index(shadow) < svg.index(tile), "the shadow lies under the tiles"
    styles = kit_bath_kitchen.PARAMS["cabinet_pull"]["style"]
    assert len(styles) == 5
    for style in styles:
        svg = _draw("cabinet_pull", style=style)
        moves = re.findall(r'class="cast-shadow" transform="translate\(([\d.-]+) ([\d.-]+)\)"', svg)
        assert moves, style
        assert all(float(dx) > 0 and float(dy) > 0 for dx, dy in moves), style
        assert svg.index("cast-shadow") < svg.index(f'fill="{BLUE}"'), "it lies behind the metal"


def test_a_knobs_backplate_is_square_on_it_and_a_rings_reaches_up_to_its_rose() -> None:
    boxes = {}
    for style in ("knob", "ring"):
        (plate,) = _tags(_draw("cabinet_pull", style=style, backplate="yes"), "backplate")
        xs, ys = zip(*_points(plate), strict=True)
        boxes[style] = (min(xs), min(ys), max(xs), max(ys))
    assert boxes == {"knob": (154, 154, 246, 246), "ring": (154, 138, 246, 256)}


def test_no_two_tiles_side_by_side_are_alike_and_a_panel_draws_the_same_every_time() -> None:
    svg = _draw("tile")
    origins = [_points(t)[0] for t in _tags(svg, "tile")]
    specks = [
        tuple((round(px - x), round(py - y)) for px, py in _points(t))
        for t, (x, y) in zip(_tags(svg, "speckle"), origins, strict=True)
    ]
    assert len(set(specks)) == len(specks) == TILES["square"]
    assert svg == _draw("tile")


@pytest.mark.parametrize("product_type", SHAPES)
def test_a_product_keeps_its_brand_name_and_its_own_color(product_type: str) -> None:
    seen = {rec["drawing"]["base"]: rec for rec in _records(product_type)}
    assert len(seen) >= 5
    for base, rec in seen.items():
        svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
        assert rec["brand"].replace("&", "&amp;") in svg
        assert f'fill="{base}"' in svg
