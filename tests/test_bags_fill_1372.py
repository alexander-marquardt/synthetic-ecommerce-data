"""Bag pictures fill their frame: half the product area each (#1372).

The sixth round of gen#1372: the crossbody, shoulder and clutch bags of ``kit_bags``, the messenger,
laptop and belt bags of ``kit_bags_carry``, and the card holder. Every SKU of every built template
that draws one of these shapes is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), as ``tests/test_plants_fill_1372.py`` does for the fifth round: it
fills half the product area, with a highlight and a shadow, and no one solid color paints most of
it. A derived style may swap its material, so every form is drawn and measured in every material
too."""

from __future__ import annotations

import functools
import itertools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    scale,
    size_ladder,
)

FLOOR = 0.50
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "crossbody_bag": 35,
    "shoulder_bag": 35,
    "clutch_bag": 15,
    "messenger_bag": 35,
    "laptop_bag": 50,
    "belt_bag": 15,
    "card_holder": 20,
}
_CARRY = ("leather", "faux leather", "canvas", "nylon")
#: Every value of every param each shape draws.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "crossbody_bag": {"bag_shape": ("saddle", "camera", "satchel"), "material": _CARRY},
    "shoulder_bag": {
        "bag_shape": ("hobo", "baguette", "crescent"),
        "material": ("leather", "faux leather", "suede"),
    },
    "clutch_bag": {
        "bag_shape": ("envelope", "foldover", "frame"),
        "material": ("satin", "velvet", "faux leather"),
    },
    "messenger_bag": {"bag_shape": ("courier", "satchel", "utility"), "material": _CARRY},
    "laptop_bag": {"bag_shape": ("briefcase", "top load", "folio"), "material": _CARRY},
    "belt_bag": {"bag_shape": ("crescent", "box", "pouch"), "material": _CARRY},
    "card_holder": {
        "holder_style": ("slim", "zip", "bifold"),
        "material": ("leather", "faux leather", "suede", "canvas"),
    },
}
#: The shapes sold in more than one size, each size drawn on the ladder.
SIZED = ("crossbody_bag", "shoulder_bag", "messenger_bag", "laptop_bag")


def _short(got: pf.Measure) -> bool:
    return got.cover < FLOOR or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [r for r in scale.templates() if r["drawing"]["shape"] == shape]


@pytest.mark.parametrize("shape", FEWEST)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    for rec in _templates(shape):
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if _short(got):
                short.append((sku["sku"], got))
    assert checked >= FEWEST[shape], (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _drawn(shape: str, **params: str) -> str:
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template,
    at that template's first (smallest) size."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("shape", PARAMS)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short = []
    for values in itertools.product(*PARAMS[shape].values()):
        params = dict(zip(PARAMS[shape], values, strict=True))
        got = pf.measure(_drawn(shape, **params), pf.TURN_AREA)
        if _short(got):
            short.append((params, got))
    assert short == []


@pytest.mark.parametrize("shape", SIZED)
def test_the_smallest_size_of_a_bag_is_drawn_a_little_under_the_largest(shape: str) -> None:
    assert size_ladder.BOTTOMS.get(shape) == 0.86


@pytest.mark.parametrize("shape", PARAMS)
def test_every_form_stands_on_a_shadow(shape: str) -> None:
    [key, *_] = PARAMS[shape]
    bare = [
        form for form in PARAMS[shape][key] if 'class="ground"' not in _drawn(shape, **{key: form})
    ]
    assert bare == []
