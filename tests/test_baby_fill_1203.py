"""Baby clothes and nursery pictures fill their frame: half the product area (#1203).

Slice 1 of gen#1203: the eight shapes of ``kit_baby``. Every SKU of every built template that
draws one of them is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), as ``tests/test_garden_fill_1201.py`` does for the garden: it
fills half the product area, with a highlight and a shadow, and no one solid color paints most of
it. The built templates draw only some forms of each shape, so every other combination of its
params is drawn and measured too, at the smallest size of the first template."""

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
    scale,
    sheet_extent,
    size_ladder,
)

#: The shape each type of the slice draws, and the type.
TYPES = {
    "all_in_one": "All-in-One",
    "baby_blanket": "Baby Blanket",
    "baby_bodysuit": "Baby Bodysuit",
    "nappy_caddy": "Nappy Caddy",
    "nursery_storage": "Nursery Storage",
    "puddlesuit": "Puddlesuit",
    "sleepsuit": "Sleepsuit",
    "snowsuit": "Snowsuit",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "all_in_one": 200, "baby_blanket": 15, "baby_bodysuit": 400, "nappy_caddy": 15,
    "nursery_storage": 15, "puddlesuit": 100, "sleepsuit": 400, "snowsuit": 120,
}  # fmt: skip
FLOOR = 0.50
#: Every value of every param each shape draws.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "all_in_one": {"hood": ("yes", "no"), "fabric": ("fleece", "teddy", "jersey")},
    "baby_blanket": {
        "type": ("cellular", "fleece", "knit", "swaddle"),
        "size": ("pram", "cot"),
    },
    "baby_bodysuit": {"sleeve": ("short", "long"), "neck": ("envelope", "crew")},
    "nappy_caddy": {"compartments": ("2", "3", "4")},
    "nursery_storage": {"kind": ("basket", "cube", "hanging")},
    "puddlesuit": {"hood": ("yes", "no"), "lining": ("none", "fleece")},
    "sleepsuit": {
        "feet": ("footed", "footless"),
        "sleeve": ("long", "short"),
        "fastening": ("poppers", "zip"),
    },
    "snowsuit": {"hood": ("yes", "no"), "mitts": ("yes", "no"), "feet": ("yes", "no")},
}


def _short(got: pf.Measure) -> bool:
    return got.cover < FLOOR or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [
        r
        for r in scale.templates()
        if r["drawing"]["shape"] == shape and r["product_type"] == TYPES[shape]
    ]


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked, recs = [], 0, _templates(shape)
    assert recs, f"the built templates draw no {shape}"
    for rec in recs:
        # NON-EMPTY-BY: a built template holds at least one SKU, and FEWEST counts them below.
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if _short(got):
                short.append((sku["sku"], got))
    assert checked >= FEWEST[shape], (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _drawn(shape: str, **params: str) -> str:
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template,
    at that template's smallest size."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    sku = min(rec["skus"], key=lambda s: size_ladder.size_scale(rec, s) or size_ladder.TOP)
    return image_release.render(rec, sku, styled=False).decode()


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, forms = [], list(itertools.product(*PARAMS[shape].values()))
    assert forms
    for values in forms:
        params = dict(zip(PARAMS[shape], values, strict=True))
        got = pf.measure(_drawn(shape, **params), pf.TURN_AREA)
        if _short(got):
            short.append((params, got))
    assert short == []


def test_a_fitted_drawing_fills_the_frame_and_stands_on_a_ground_shadow_as_wide_as_it_is():
    from synthetic_ecommerce_data.domains.retail import kit_baby

    got = kit_baby._fitted(['<rect x="0" y="0" width="100" height="100"/>'], stretch=1.0)
    assert 'class="ground"' in got[0]
    side = min(kit_baby.FRAME[2] - kit_baby.FRAME[0], kit_baby.FRAME[3] - kit_baby.FRAME[1])
    k = f"{side / 100:.4f}"
    assert f"scale({k} {k})" in got[1]
    assert f'cy="{kit_baby.FRAME[3] + 6:.1f}" rx="{side * 0.42:.1f}"' in got[0]


def test_a_hanging_drawing_is_fitted_without_a_ground_shadow():
    from synthetic_ecommerce_data.domains.retail import kit_baby

    got = kit_baby._fitted(['<rect x="0" y="0" width="100" height="200"/>'], ground=False)
    assert got[0].startswith("<g transform=")
    assert 'class="ground"' not in "".join(got)
    hanging = _drawn("nursery_storage", kind="hanging")
    basket = _drawn("nursery_storage", kind="basket")
    assert 'class="ground"' not in hanging
    assert 'class="ground"' in basket


def test_a_drawing_with_nothing_to_measure_is_left_as_it_is():
    from synthetic_ecommerce_data.domains.retail import kit_baby

    assert kit_baby._fitted([]) == []
    assert kit_baby._fitted(['<g class="empty"></g>']) == ['<g class="empty"></g>']


@pytest.mark.parametrize("shape", ["sleepsuit", "baby_bodysuit"])
def test_a_long_sleeve_reaches_further_than_a_short_one(shape):
    def sleeve_length(sleeve: str) -> float:
        svg = _drawn(shape, sleeve=sleeve)
        group = re.search(r'<g class="sleeve">.*?</g>', svg)
        assert group, (shape, sleeve)
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{group[0]}</svg>')
        assert box is not None
        return max(box[2] - box[0], box[3] - box[1])

    assert sleeve_length("long") > 1.5 * sleeve_length("short")
