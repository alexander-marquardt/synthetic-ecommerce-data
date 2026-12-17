"""Tableware and kitchenware fill their picture: each SKU's drawing covers half the product area
(#1208).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow. A pan, a
casserole, a bin or a box sold in several sizes draws each size at its own scale
(``size_ladder``), so every rung of its ladder is measured. Slice 1 is ``kit_household``'s eleven
pairs: the clothes airers, saucepans, casseroles, frying pans, kitchen bins, storage boxes and
baskets, mops and buckets, and laundry baskets."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

#: Each (product type, shape) of the issue's list this test holds, and the fewest SKUs the
#: built templates hold of it, so an emptied type cannot pass unseen.
TYPES = {
    ("Drying Racks", "clothes_airer"): 5,
    ("Clothes Airer", "clothes_airer"): 12,
    ("Saucepan", "saucepan"): 37,
    ("Casserole Dish", "casserole"): 27,
    ("Frying Pan", "frying_pan"): 32,
    ("Kitchen Bin", "kitchen_bin"): 30,
    ("Storage Basket", "storage_box"): 27,
    ("Storage Box", "storage_box"): 32,
    ("Mop and Bucket", "mop"): 12,
    ("Storage Boxes", "storage_box"): 9,
    ("Laundry Basket", "laundry_basket"): 14,
}
FLOOR = 0.50
#: The named exceptions, by (type, shape, the drawing's ``kind``), each at its measured floor.
#: An airer is open bars with air between them, drawn across the whole picture; a flat mop and a
#: sponge mop are a pole and a head with no bucket, laid across it
#: (``docs/retail-prototype/tableware-fill-1208.md``).
FLOORS = {
    ("Drying Racks", "clothes_airer", None): 0.18,
    ("Clothes Airer", "clothes_airer", "folding"): 0.18,
    ("Clothes Airer", "clothes_airer", "heated"): 0.20,
    ("Clothes Airer", "clothes_airer", "tower"): 0.34,
    ("Clothes Airer", "clothes_airer", "wall-mounted"): 0.23,
    ("Mop and Bucket", "mop", "flat"): 0.27,
    ("Mop and Bucket", "mop", "sponge"): 0.34,
}


def _floor(rec: dict) -> float:
    d = rec["drawing"]
    return FLOORS.get((rec["product_type"], d["shape"], d.get("params", {}).get("kind")), FLOOR)


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    short, checked = [], 0
    for rec in scale.templates():
        if rec["product_type"] != kind or rec["drawing"]["shape"] != shape:
            continue
        floor = _floor(rec)
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], floor, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_an_exception_names_a_kind_the_catalogue_sells():
    sold = {
        (r["product_type"], r["drawing"]["shape"], r["drawing"].get("params", {}).get("kind"))
        for r in scale.templates()
    }
    assert set(FLOORS) <= sold
