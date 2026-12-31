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
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale, size_ladder  # noqa: E402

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
