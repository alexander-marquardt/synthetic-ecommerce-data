"""Chests of drawers and drinks cabinets are drawn as lit, shaded timber (gen#1546, slice 1).

Both were flat outlines in one color. Every SKU of both types in the built templates is measured
here with #1129's sweep, so a product or a pack added later is held to it too.
"""

from __future__ import annotations

import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    kit_furniture,
    scale,
)

#: Each type, the shape that draws it, its fronts, and the fewest SKUs the templates hold of it.
TYPES = {
    "Chest of Drawers": ("chest_of_drawers", "drawer", 600),
    "Drinks Cabinet": ("bar_cabinet", "door", 150),
}
FLOOR = 0.50
OAK, BLACK, WHITE = "#c8a064", "#26262a", "#f2efe8"


@functools.cache
def _records(ptype: str) -> tuple[dict, ...]:
    return tuple(r for r in scale.templates() if r["product_type"] == ptype)


def _draw(shape: str, color: str = OAK, **params: str) -> str:
    kit.register_all()
    return kit.render(shape, kit.Fill("solid", color, "#333333", "#f2d14b"), params=params or None)


def _count(svg: str, cls: str) -> int:
    return len(re.findall(rf'class="{cls}"', svg))


@pytest.mark.parametrize("ptype", TYPES)
def test_every_sku_fills_half_the_product_area_lit_and_shaded(ptype: str) -> None:
    shape, _, fewest = TYPES[ptype]
    short, checked = [], 0
    assert _records(ptype), f"the templates hold no {ptype}"
    for rec in _records(ptype):
        assert rec["drawing"]["shape"] == shape, rec["product_id"]
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= fewest
    assert short == [], f"{len(short)} of {checked}: {short[:3]}"


@pytest.mark.parametrize("ptype", TYPES)
def test_a_product_keeps_its_brand_name_and_its_own_color(ptype: str) -> None:
    seen: dict[str, tuple[dict, dict]] = {}
    for rec in _records(ptype):
        for sku in rec["skus"]:
            seen.setdefault(sku["color"], (rec, sku))
    assert len(seen) >= 3
    for rec, sku in seen.values():
        svg = image_release.render(rec, sku, styled=False).decode()
        assert rec["brand"].replace("&", "&amp;") in svg
        front = re.search(rf'<rect class="{TYPES[ptype][1]}"[^>]* fill="(#\w+)"', svg)
        assert front, sku["sku"]
        assert svg.count(front[1]) >= 3, "the body and the top board are in the fronts' color"


@pytest.mark.parametrize(
    ("shape", "key", "cls"),
    [("chest_of_drawers", "drawers", "drawer"), ("bar_cabinet", "doors", "door")],
)
def test_each_front_is_a_board_with_a_grain_of_its_own(shape: str, key: str, cls: str) -> None:
    svg = _draw(shape, **{key: "2"})
    assert _count(svg, cls) == 2
    fronts = svg.split(f'class="{cls}"')[1:]
    grains = [re.search(r'<path[^>]*class="grain"[^>]*>', part) for part in fronts]
    assert all(grains)
    assert grains[0][0] != grains[1][0]  # type: ignore[index]


@pytest.mark.parametrize("shape", ["chest_of_drawers", "bar_cabinet"])
def test_the_grain_shows_on_a_light_and_on_a_dark_finish(shape: str) -> None:
    def luma(color: str) -> float:
        rgb = pf._rgb(color)
        assert rgb
        return pf._luma(rgb)

    for color, lighter in ((OAK, False), (WHITE, False), (BLACK, True)):
        inks = re.findall(r'<path[^>]*class="grain"[^>]*>', _draw(shape, color))
        assert inks
        for path in inks:
            ink = re.search(r'stroke="(#\w+)"', path)
            assert ink
            assert (luma(ink[1]) > luma(color)) == lighter


@pytest.mark.parametrize("form", ["tall", "wide"])
@pytest.mark.parametrize("drawers", [str(n) for n in range(2, 9)])
def test_a_chest_of_every_count_draws_that_many_drawers_inside_its_front(
    form: str, drawers: str
) -> None:
    svg = _draw("chest_of_drawers", drawers=drawers, form=form)
    boxes = re.findall(
        r'<rect class="drawer" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', svg
    )
    assert len(boxes) == int(drawers)
    edges = [(float(x), float(y), float(x) + float(w), float(y) + float(h)) for x, y, w, h in boxes]
    assert edges, "the chest draws no drawer"
    assert all(b > t + 12 for _, t, _, b in edges), "a drawer is taller than its handle"
    top = [t for _, t, _, _ in edges if t == edges[0][1]]
    paired = form == "wide" and int(drawers) in (4, 6, 8)
    assert len(top) == (2 if paired else 1), "a wide chest of an even count has two small drawers"
    for i, (l0, t0, r0, b0) in enumerate(edges):
        for l1, t1, r1, b1 in edges[i + 1 :]:
            assert r0 <= l1 or r1 <= l0 or b0 <= t1 or b1 <= t0, "no two drawers overlap"


@pytest.mark.parametrize("shape", ["chest_of_drawers", "bar_cabinet"])
def test_the_piece_stands_on_a_ground_shadow_the_fill_does_not_count(shape: str) -> None:
    svg = _draw(shape)
    assert 'class="ground"' in svg
    counted = pf.measure(svg, pf.TURN_AREA, skip=()).cover
    assert pf.measure(svg, pf.TURN_AREA).cover < counted


@pytest.mark.parametrize("form", ["tall", "wide"])
def test_a_chest_is_centered_and_its_feet_reach_its_shadow(form: str) -> None:
    # the kit's own figure: the sheet redraws the shadow from the figure's footprint
    fill = kit.Fill("solid", OAK, "#333333", "#f2d14b")
    svg = "".join(kit_furniture.chest_of_drawers(OAK, fill, None, form=form))
    width, height = kit_furniture.CHESTS[form]
    body = re.search(rf'<rect x="([\d.]+)" y="([\d.]+)" width="{width}" height="{height}"', svg)
    ground = re.search(r'class="ground" cx="(\d+)" cy="([\d.]+)"', svg)
    assert body and ground
    middle = float(body[1]) + (width + kit_furniture.CHEST_DEPTH) / 2
    assert middle == float(ground[1]) == 200
    assert float(body[2]) + height == float(ground[2]) - 22, "the feet are 22 tall"


def test_an_unknown_chest_form_is_refused() -> None:
    with pytest.raises(ValueError, match="round"):
        _draw("chest_of_drawers", form="round")
