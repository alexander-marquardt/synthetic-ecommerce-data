"""Plant pictures fill their frame: half the product area each (#1372).

The fifth round of gen#1372: the house plant, the bouquet and the plant food of ``kit_flowers``.
Every SKU of every built template that draws one of these shapes is rendered on the plain sheet
and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_appliances_fill_1372.py`` does for the fourth round: it fills half the product area,
with a highlight and a shadow, and no one solid color paints most of it. The built templates draw
only some forms of each shape, so every other combination of its params is drawn and measured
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
    kit_flowers,
    scale,
)

#: The shape each type of the slice draws, and the type.
TYPES = {"house_plant": "House Plant", "cut_flowers": "Bouquet", "plant_food": "Plant Food"}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {"house_plant": 100, "cut_flowers": 70, "plant_food": 15}
FLOOR = 0.50
#: Every value of every param each shape draws.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "house_plant": {"kind": kit_flowers.KINDS, "pot": kit_flowers.POTS},
    "cut_flowers": {"flower": kit_flowers.FLOWERS, "pack": kit_flowers.PACKS},
    "plant_food": {"form": kit_flowers.FORMS, "plant": kit_flowers.PLANTS},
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
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short = []
    for values in itertools.product(*PARAMS[shape].values()):
        params = dict(zip(PARAMS[shape], values, strict=True))
        got = pf.measure(_drawn(shape, **params), pf.TURN_AREA)
        if _short(got):
            short.append((params, got))
    assert short == []
