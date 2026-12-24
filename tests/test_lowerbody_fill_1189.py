"""Lower-body clothes and dresses fill their frame: half the product area each (#1189).

The first slice of #1189: the six shapes of ``kit_lowerbody`` (leggings, joggers, shorts, cycling
shorts, tracksuits, skirts) and ``mens_pants``. The second: ``trousers`` (jeans and trousers),
``dress`` and ``shirt_dress``. Every SKU of every built template that draws one of
these shapes is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), as ``tests/test_bags_fill_1372.py`` does for the bags: it fills
half the product area, with a highlight and a shadow, and no one solid color paints most of it. A
derived style may state any value of a param, so every form is drawn and measured too."""

from __future__ import annotations

import functools
import itertools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    dress_features,
    export,
    image_release,
    kit,
    kit_garments,
    scale,
    size_ladder,
)

#: Minutes of independent cases: they spread over the workers (tests/xdist_groups.py).
XDIST_SPREAD = True

FLOOR = 0.50
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "mens_pants": 150,
    "cycling_shorts": 90,
    "shorts": 150,
    "leggings": 120,
    "joggers": 350,
    "tracksuit": 400,
    "skirt": 800,
    "trousers": 7000,
    "dress": 2200,
    "shirt_dress": 80,
}
_YES_NO = ("yes", "no")
_LENGTHS = ("mini", "mid", "knee")
_RISES = ("high", "mid")
#: Every value of every param each shape draws.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "mens_pants": {"cut": ("brief", "low_rise", "hipster")},
    "cycling_shorts": {"length": _LENGTHS, "rise": _RISES, "pad": _YES_NO, "pocket": _YES_NO},
    "shorts": {
        "length": _LENGTHS,
        "style": ("denim", "chino", "cargo", "tailored", "bermuda", "sweat"),
        "pocket": _YES_NO,
    },
    "leggings": {"length": ("full", "7_8", "cropped"), "rise": _RISES, "pocket": _YES_NO},
    "joggers": {
        "fit": ("slim", "regular", "relaxed", "oversized"),
        "cuff": ("elastic", "open"),
        "rise": _RISES,
        "pocket": _YES_NO,
        "cargo": _YES_NO,
    },
    "tracksuit": {
        "top": ("hooded", "zip", "half_zip"),
        "pieces": ("2", "3"),
        "fit": ("slim", "regular", "relaxed"),
    },
    "skirt": {
        "shape": ("a_line", "pleated", "pencil", "wrap", "tiered", "tennis"),
        "hem": ("mini", "midi", "maxi"),
    },
    "trousers": {
        "fit": tuple(kit_garments.FITS),
        "rise": tuple(kit_garments.RISES),
        "style": ("jeans", "tailored", "chino"),
        "waist": ("standard", "elasticated"),
        "cargo": ("", "yes"),
    },
    "dress": {
        "neckline": tuple(kit.DRESS_NECKS),
        "features": ("", *sorted(dress_features.DRAWN["dress"])),
    },
    "shirt_dress": {"features": ("", *sorted(dress_features.DRAWN["shirt_dress"]))},
}


def _short(got: pf.Measure) -> bool:
    return got.cover < FLOOR or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [r for r in scale.templates() if r["drawing"]["shape"] == shape]


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    return pf.measure(svg, pf.TURN_AREA)


@pytest.mark.timeout(900)  # 14,573 trousers SKUs take over 300 s when the shard is busy
@pytest.mark.parametrize("shape", FEWEST)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    drawn: set[str] = set()
    for rec in _templates(shape):
        for sku in rec["skus"]:
            checked += 1
            drawing = export.drawing_id(rec, sku)  # equal specs, one drawing: a color's leg lengths
            if drawing in drawn:
                continue
            drawn.add(drawing)
            got = _measured(image_release.render(rec, sku, styled=False))
            if _short(got):
                short.append((sku["sku"], got))
    assert checked >= FEWEST[shape], (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


@functools.cache
def _forms(shape: str) -> list[tuple[dict[str, str], bytes]]:
    """``shape`` drawn on the plain sheet in every form, over its first built template at that
    template's first (smallest) size."""
    rec = _templates(shape)[0]
    out = []
    for values in itertools.product(*PARAMS[shape].values()):
        params = dict(zip(PARAMS[shape], values, strict=True))
        one = rec | {"drawing": rec["drawing"] | {"params": params}}
        out.append((params, image_release.render(one, rec["skus"][0], styled=False)))
    return out


@pytest.mark.parametrize("shape", PARAMS)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short = [(p, got) for p, svg in _forms(shape) if _short(got := _measured(svg))]
    assert short == [], f"{len(short)} {shape} forms: {short[:3]}"


@pytest.mark.parametrize("shape", PARAMS)
def test_every_form_lies_on_one_ground_shadow(shape):
    assert [p for p, svg in _forms(shape) if svg.count(b'class="ground"') != 1] == []


@pytest.mark.parametrize("shape", PARAMS)
def test_the_smallest_size_is_drawn_a_little_under_the_largest(shape: str) -> None:
    assert size_ladder.BOTTOMS.get(shape) == 0.86
