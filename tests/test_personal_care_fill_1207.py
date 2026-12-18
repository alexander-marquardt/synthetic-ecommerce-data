"""Beauty, hair, grooming and health products fill their picture: each SKU's drawing covers half
the product area, lit and shaded (#1207).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow. A pack sold in
several sizes draws each size, so every size is measured. Slice 1 is ``kit_grooming``,
``kit_hair`` and ``kit_bath_shave``: toothbrushes, razors, toothpaste, hairbrushes, hair
straighteners, hair dryers, shampoo and conditioner, shower gel, shave gel and razor cartridges.
"""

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
    ("Toothbrush", "toothbrush"): 78,
    ("Razor", "razor"): 78,
    ("Toothpaste", "toothpaste"): 24,
    ("Hairbrush", "hairbrush"): 78,
    ("Hair Straightener", "hair_straightener"): 52,
    ("Hair Dryer", "hair_dryer"): 78,
    ("Shampoo", "wash_bottle"): 18,
    ("Conditioner", "wash_bottle"): 18,
    ("Shower Gel", "body_wash_bottle"): 21,
    ("Shave Gel", "shave_gel_can"): 21,
    ("Razor Cartridges", "razor_cartridge_pack"): 18,
}
FLOOR = 0.50
#: The named exceptions, by (type, shape, a drawing param, its value) or (type, shape, None,
#: None) for every SKU of the pair, each at its measured floor
#: (``docs/retail-prototype/personal-care-fill-1207.md``).
#: A toothbrush, a razor, a straightener and a hairbrush are a long thin outline: laid on the
#: diagonal at full length, they cover their own width of it and no more. A toothpaste tube and a
#: shave gel can are drawn at the true aspect of the pack sold.
FLOORS: dict[tuple[str, str, str | None, str | None], float] = {
    ("Toothbrush", "toothbrush", "power", "manual"): 0.13,
    ("Toothbrush", "toothbrush", "power", "battery"): 0.14,
    ("Toothbrush", "toothbrush", "power", "sonic"): 0.15,
    ("Toothbrush", "toothbrush", "power", "electric"): 0.16,
    ("Razor", "razor", "handle", "slim"): 0.14,
    ("Razor", "razor", "handle", "ergonomic"): 0.18,
    ("Razor", "razor", "handle", "rubber grip"): 0.18,
    ("Razor", "razor", "handle", "weighted"): 0.20,
    ("Hair Straightener", "hair_straightener", "kind", "mini"): 0.19,
    ("Hair Straightener", "hair_straightener", "kind", "cordless"): 0.25,
    ("Hair Straightener", "hair_straightener", "kind", "salon"): 0.25,
    ("Hair Straightener", "hair_straightener", "kind", "travel"): 0.25,
    ("Hairbrush", "hairbrush", "head", "round"): 0.23,
    ("Hairbrush", "hairbrush", "head", "vent"): 0.23,
    ("Hairbrush", "hairbrush", "head", "paddle"): 0.26,
    ("Hairbrush", "hairbrush", "head", "detangling"): 0.26,
    ("Toothpaste", "toothpaste", None, None): 0.32,
    ("Shave Gel", "shave_gel_can", None, None): 0.33,
}


def _floor(rec: dict, drawing: dict) -> float:
    params = drawing.get("params", {})
    for (kind, shape, key, value), floor in FLOORS.items():
        if (rec["product_type"], drawing["shape"]) != (kind, shape):
            continue
        if key is None or params.get(key) == value:
            return floor
    return FLOOR


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    short, checked = [], 0
    for rec in scale.templates():
        if rec["product_type"] != kind or rec["drawing"]["shape"] != shape:
            continue
        for sku in rec["skus"]:
            floor = _floor(rec, image_release.colorway_drawing(rec, sku))
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], floor, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_an_exception_names_a_pair_and_a_param_the_catalogue_sells():
    sold: set[tuple[str, str, str | None, str | None]] = set()
    for rec in scale.templates():
        kind, shape = rec["product_type"], rec["drawing"]["shape"]
        sold.add((kind, shape, None, None))
        for key, value in rec["drawing"].get("params", {}).items():
            sold.add((kind, shape, key, str(value)))
    assert set(FLOORS) <= sold
    assert all(floor < FLOOR for floor in FLOORS.values())
