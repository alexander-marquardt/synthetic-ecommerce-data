"""Pyjamas, jumpers, mugs, baby beakers, aprons, valances, tea towels and wrapping paper are drawn
textured and fill half the product area (#1193).

Each was a flat line drawing of ``kit_surfaces``, and six of them filled 13% to 46% of the product
area. Every SKU of every built template is rendered on the plain sheet and measured with #1129's
sweep, as ``tests/test_textured_looks_1559.py`` does. A Kitchen Roll shares ``wrapping_paper``
and keeps its pictures until its own redraw."""

from __future__ import annotations

import functools
import hashlib
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    kit_textured,
    kit_textured_surfaces,
    pair_looks,
    scale,
    surface_looks,
    textured_looks,
)

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Pyjamas", "pyjamas"): 350,
    ("Jumper", "sweatshirt"): 290,
    ("Mug", "mug"): 100,
    ("Baby Beakers", "mug"): 4,
    ("Apron", "apron"): 50,
    ("Valances", "sheet"): 5,
    ("Tea Towels", "tea_towel"): 25,
    ("Wrapping Paper", "wrapping_paper"): 20,
}
#: The digest of the Kitchen Roll's pictures, in the build's order: it keeps its drawing.
KITCHEN_ROLL = "e54a5afdaa1107f2004bba4471b6c9dc07f037add10197183b1c3ae36a8db5d9"


@functools.cache
def _templates(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: several SKUs of a template draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


def _svg(category: tuple[str, str], title: str) -> str:
    rec = next(r for r in _templates(category) if r["title"] == title)
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    short, checked = [], 0
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST[category], (category, checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


def test_a_baby_beaker_is_not_drawn_as_a_mug():
    beaker = _svg(("Baby Beakers", "mug"), "Weaning Beaker")
    mug = _svg(("Mug", "mug"), "Stoneware Mug")
    assert 'class="spout"' in beaker
    assert 'class="spout"' not in mug


@pytest.mark.parametrize(
    ("title", "collar"),
    [
        ("Crew Neck Knit Jumper", "crew"),
        ("Soft Touch V Neck Jumper", "v_neck"),
        ("Fine Gauge Roll Neck Jumper", "roll_neck"),
    ],
)
def test_a_jumper_is_drawn_with_its_own_neckline(title, collar):
    assert f'data-neckline="{collar}"' in _svg(("Jumper", "sweatshirt"), title)


def test_a_jumpers_contrast_hem_colors_its_rib():
    svg = _svg(("Jumper", "sweatshirt"), "Jumper with Blue Hem")
    part = svg[: svg.index('data-part="hem"')].rpartition("<")[2]
    assert part.startswith("path "), part


def test_each_surface_drawing_is_some_types_look_and_textured_looks_takes_them_all():
    """The rows reach ``textured_looks`` through ``pair_looks``, and no shoe takes one over."""
    assert set(FEWEST) == set(surface_looks.LOOKS)
    assert set(kit_textured_surfaces.DRAWINGS) == set(surface_looks.LOOKS.values())
    assert surface_looks.LOOKS.items() <= textured_looks.LOOKS.items()
    assert surface_looks.BOTTOMS.items() <= textured_looks.BOTTOMS.items()
    assert set(surface_looks.LOOKS) & set(pair_looks.SHOES) == set()


def test_a_kitchen_roll_keeps_its_pictures():
    digest = hashlib.sha256()
    recs = _templates(("Kitchen Roll", "wrapping_paper"))
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            assert "look" not in export.drawing_spec(rec, sku).get("params", {})
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest() == KITCHEN_ROLL


@pytest.mark.parametrize(
    ("title", "rolled"),
    [
        ("Crew Neck Knit Jumper", False),
        ("Soft Touch V Neck Jumper", False),
        ("Fine Gauge Roll Neck Jumper", True),
    ],
)
def test_only_a_roll_neck_is_folded_over_and_hides_the_back(title, rolled):
    """A roll neck is folded over and closed; a crew or V neck shows the inside of the back."""
    svg = _svg(("Jumper", "sweatshirt"), title)
    assert ('class="neck-fold"' in svg) is rolled
    assert ('class="neck-inside"' in svg) is not rolled


def _curve(start, control, end):
    """Points along a quadratic curve."""
    axes = list(zip(start, control, end, strict=True))
    return [
        tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t**2 * c for a, b, c in axes)
        for t in (i / 50 for i in range(51))
    ]


def _inside(point: tuple[float, ...], polygon: list[tuple[float, ...]]) -> bool:
    x, y = point
    edges = zip(polygon, polygon[1:] + polygon[:1], strict=True)
    crossed = sum(
        (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0)
        for (x0, y0), (x1, y1) in edges
    )
    return crossed % 2 == 1


def test_every_sleeve_stroke_of_a_jumper_ends_inside_its_cuff():
    """A knit column stops under its cuff, never below it on the bare sheet."""
    n = [float(v) for v in re.findall(r"\d+", kit_textured._CUFF)]
    p = list(zip(n[::2], n[1::2], strict=True))
    left = _curve(*p[0:3]) + _curve(*p[3:6])
    cuffs = [left, [(400 - x, y) for x, y in left]]
    svg = _svg(("Jumper", "sweatshirt"), "Crew Neck Knit Jumper")
    # the knit's columns are the one path drawn this faint; its straight strokes are the sleeves'
    (knit,) = [tag for tag in re.findall(r"<path[^>]*>", svg) if 'stroke-opacity=".28"' in tag]
    ends = [(float(x), float(y)) for x, y in re.findall(r" L([\d.]+),([\d.]+)", knit)]
    assert len(ends) == 6, knit
    assert [e for e in ends if not any(_inside(e, cuff) for cuff in cuffs)] == []
