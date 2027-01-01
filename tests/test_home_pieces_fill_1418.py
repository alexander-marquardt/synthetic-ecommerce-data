"""Desks, cushions and changing mats are drawn textured and fill half the product area (gen#1418).

Each was one flat outline per type. Every SKU of every built template is rendered on the plain sheet
and measured with #1129's sweep. A desk is drawn in its own stated proportions, so a long one with
at most one drawer cannot fill half of a nearly square area: :data:`LONG_FLOOR` is its floor.
"""

from __future__ import annotations

import functools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale, sheet_extent  # noqa: E402

FLOOR = 0.50
#: The floor of a rectangular desk 165 cm wide or more with no drawer or one: 180 cm by 72 cm of
#: open frame, drawn as wide as the area, reaches 41.9%.
LONG, LONG_FLOOR = 165, 0.415
#: (product type, shape) -> the fewest SKUs the templates hold of it.
FEWEST = {("Desk", "desk"): 950, ("Cushion", "cushion"): 185, ("Changing Mat", "changing_mat"): 17}


@functools.cache
def _records(ptype: str, shape: str) -> tuple[dict, ...]:
    found = tuple(
        r
        for r in scale.templates()
        if r["product_type"] == ptype and r["drawing"]["shape"] == shape
    )
    assert found, f"the templates hold no {ptype}"
    return found


def _long(rec: dict) -> bool:
    params = rec["drawing"].get("params") or {}
    width = next((a["value"] for a in rec["attributes"] if a["key"] == "item_width"), 0)
    return (
        params.get("outline") == "rectangular"
        and int(params["drawers"]) <= 1
        and float(width) >= LONG
    )


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype: str, shape: str) -> None:
    short, checked = [], 0
    measured: dict[bytes, pf.Measure] = {}
    for rec in _records(ptype, shape):
        floor = LONG_FLOOR if _long(rec) else FLOOR
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False)
            got = measured.get(svg) or measured.setdefault(svg, pf.measure(svg, pf.TURN_AREA))
            checked += 1
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    assert checked >= FEWEST[ptype, shape]
    assert short == [], f"{len(short)} of {checked}: {short[:3]}"


def test_only_a_long_desk_with_one_drawer_or_none_has_a_floor_of_its_own() -> None:
    long = [rec for rec in _records("Desk", "desk") if _long(rec)]
    assert 0 < len(long) <= 20
    covers = [
        pf.measure(image_release.render(rec, rec["skus"][0], styled=False), pf.TURN_AREA).cover
        for rec in long
    ]
    assert LONG_FLOOR <= min(covers) < FLOOR


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_picture_stays_on_the_sheet_and_shows_its_color(ptype: str, shape: str) -> None:
    checked = 0
    for rec in _records(ptype, shape):
        colors = {c["color"]: c["hex"] for c in rec["color_options"]}
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False).decode()
            assert sheet_extent.overrun(svg) == 0, rec["title"]
            assert "Gradient" in svg, f"{rec['title']} is not lit"
            assert colors[sku["color"]] in svg, rec["title"]
            checked += 1
    assert checked >= FEWEST[ptype, shape]


def test_a_cushion_shows_what_its_title_says_is_printed_on_it() -> None:
    printed = [r for r in _records("Cushion", "cushion") if "Print Cushion" in r["title"]]
    assert len(printed) >= 25
    bare = []
    for rec in printed:
        svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
        if 'class="print"' not in svg and 'class="check"' not in svg:
            bare.append(rec["title"])
    assert bare == []


def test_each_desk_keeps_its_stated_drawers_and_return() -> None:
    checked = 0
    for rec in _records("Desk", "desk"):
        params = rec["drawing"]["params"]
        svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
        assert svg.count('class="drawer"') == int(params["drawers"]), rec["title"]
        assert svg.count('class="leg"') >= 4, rec["title"]
        assert svg.count('class="return"') == (params["outline"] == "l_shaped"), rec["title"]
        checked += 1
    assert checked >= 850
