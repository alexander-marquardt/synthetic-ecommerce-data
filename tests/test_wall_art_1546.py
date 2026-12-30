"""Wall art is drawn as a lit, woven canvas that throws a shadow on the wall (gen#1546, slice 2).

It was flat shapes with an ink outline. Every Wall Art SKU in the built templates is measured here
with #1129's sweep, so a product or a pack added later is held to it too, and so is every panel
count, subject and frame the shape draws, whether or not a product sells it yet.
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
    kit_decor_pieces,
    scale,
)

FLOOR = 0.50
#: The shadow on the wall is no part of the picture, so the fill does not count it.
NOT_THE_PICTURE = ("ground", "wall-shadow")
BLUE, BLACK, WHITE = "#2f6db5", "#26262a", "#f2efe8"
PARAMS = kit_decor_pieces.PARAMS["wall_art"]
VARIANTS = list(itertools.product(PARAMS["panels"], PARAMS["subject"], PARAMS["frame"]))


@functools.cache
def _records() -> tuple[dict, ...]:
    return tuple(r for r in scale.templates() if r["product_type"] == "Wall Art")


def _draw(color: str = BLUE, **params: str) -> str:
    kit.register_all()
    fill = kit.Fill("solid", color, "#333333", "#f2d14b")
    return kit.render("wall_art", fill, params=params or None)


def _tags(svg: str, cls: str) -> list[str]:
    return re.findall(rf'<\w+[^>]*class="{cls}"[^>]*>', svg)


def _passes(svg: str | bytes) -> bool:
    got = pf.measure(svg, pf.TURN_AREA, skip=NOT_THE_PICTURE)
    return got.cover >= FLOOR and got.highlight and got.shadow and not got.flat


def test_every_wall_art_sku_fills_half_the_product_area_lit_and_shaded() -> None:
    short, checked = [], 0
    records = _records()
    assert records, "the templates hold no wall art"
    for rec in records:
        assert rec["drawing"]["shape"] == "wall_art", rec["product_id"]
        for sku in rec["skus"]:
            checked += 1
            if not _passes(image_release.render(rec, sku, styled=False)):
                short.append(sku["sku"])
    assert checked >= 600
    assert short == [], f"{len(short)} of {checked}: {short[:3]}"


@pytest.mark.parametrize(("panels", "subject", "frame"), VARIANTS)
def test_every_variant_is_lit_shaded_and_woven_on_each_panel(
    panels: str, subject: str, frame: str
) -> None:
    svg = _draw(panels=panels, subject=subject, frame=frame)
    assert _passes(svg)
    assert len(_tags(svg, "weave")) == 2 * int(panels), "threads across and down each panel"
    assert len(_tags(svg, "brush")) == 2 * int(panels), "light and dark brush marks on each panel"


def test_a_product_keeps_its_brand_name_and_its_own_color() -> None:
    seen: dict[str, tuple[dict, dict]] = {}
    for rec in _records():
        for sku in rec["skus"]:
            seen.setdefault(sku["color"], (rec, sku))
    assert len(seen) >= 10
    for color, (rec, sku) in seen.items():
        svg = image_release.render(rec, sku, styled=False).decode()
        assert rec["brand"].replace("&", "&amp;") in svg
        (panel,) = _tags(svg, "panel")
        assert f'fill="{(sku.get("drawing") or rec["drawing"])["base"]}"' in panel, color


def _box(tag: str) -> tuple[float, float, float, float]:
    at = {k: float(v) for k, v in re.findall(r' (x|y|width|height)="([\d.]+)"', tag)}
    return at["x"], at["y"], at["x"] + at["width"], at["y"] + at["height"]


@pytest.mark.parametrize("frame", PARAMS["frame"])
def test_the_shadow_falls_down_and_right_of_the_picture_and_the_fill_does_not_count_it(
    frame: str,
) -> None:
    svg = _draw(frame=frame)
    (piece,) = _tags(svg, "panel" if frame == "canvas" else "frame")
    x0, y0, x1, y1 = _box(piece)
    shadows = [_box(t) for t in _tags(svg, "wall-shadow")]
    assert shadows
    for sx0, sy0, sx1, sy1 in shadows:
        assert sx0 > x0 and sy0 > y0 and sx1 > x1 and sy1 > y1, "the light is up and to the left"
    assert svg.index("wall-shadow") < svg.index(piece), "the shadow lies behind the picture"
    counted = pf.measure(svg, pf.TURN_AREA).cover
    assert pf.measure(svg, pf.TURN_AREA, skip=NOT_THE_PICTURE).cover < counted


@pytest.mark.parametrize("color", [BLUE, BLACK, WHITE])
def test_the_brush_marks_show_on_a_light_and_on_a_dark_ground(color: str) -> None:
    def luma(ink: str) -> float:
        rgb = pf._rgb(ink)
        assert rgb
        return pf._luma(rgb)

    inks = re.findall(r'stroke="(#\w+)"', " ".join(_tags(_draw(color), "brush")))
    assert len(inks) == 2
    assert luma(inks[0]) > luma(color) > luma(inks[1])


def test_the_panels_of_a_set_are_brushed_apart_and_draw_the_same_every_time() -> None:
    svg = _draw(panels="3")
    shapes = {
        tuple(round(float(n) - 44 - 110 * i, 0) for n in re.findall(r"M([\d.]+),", tag))
        for i, tag in enumerate(_tags(svg, "brush")[::2])
    }
    assert len(shapes) == 3, "no two panels have one set of brush marks"
    assert svg == _draw(panels="3")


def test_a_thin_frame_is_a_narrower_moulding_than_a_wide_one() -> None:
    def moulding(frame: str, inside: str) -> float:
        svg = _draw(frame=frame)
        (outer,), (inner,) = _tags(svg, "frame"), _tags(svg, inside)
        return _box(inner)[0] - _box(outer)[0]

    assert 0 < moulding("thin", "panel") < moulding("wide", "mat")
