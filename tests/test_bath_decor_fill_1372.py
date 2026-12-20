"""Bathroom, decor and bench pictures fill their frame: each covers half the product area (#1372).

Slice 2 of gen#1372: the faucet, canister, bathroom storage and vanity of ``kit_bath_kitchen``,
the artificial flowers, water feature, decorative accessory and garden statue of
``kit_decor_pieces``, and the bench and vanity light of ``kit_home_variants``. Every SKU of every
built template that draws one of these shapes is rendered as the plain sheet and measured with
#1129's sweep (``picture_fill_1129.measure``), as ``tests/test_home_furniture_fill_1372.py`` does
for the first slice."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

#: The shape each type of the slice draws, and the type.
TYPES = {
    "sink_faucet": "Faucet",
    "canister": "Storage Canister",
    "bath_storage": "Bathroom Storage",
    "vanity": "Vanity Unit",
    "faux_floral": "Artificial Flowers",
    "fountain": "Water Feature",
    "decor_object": "Decorative Accessory",
    "garden_statue": "Garden Statue",
    "bench": "Bench",
    "vanity_light": "Vanity Light",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = 150
FLOOR = 0.50


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    for rec in scale.templates():
        if rec["drawing"]["shape"] != shape or rec["product_type"] != TYPES[shape]:
            continue
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False)
            got = pf.measure(svg, pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST, (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"
