"""Appliances fill their picture: each SKU's drawing covers half the product area (#1211).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow. A fan sold in
several blade sizes draws each size at its own scale (``size_ladder``), so every rung of its
ladder is measured. Slice 1 is ``kit_appliances``' five fans: ceiling, handheld, desk, tower and
pedestal; slice 2 the countertop appliances: kettle, heater and toaster (``kit_appliances``), air
fryer, coffee maker and blender (``kit_kitchen_appliances``); slice 3 ``kit_large_appliances``'
fridge thermometer, anti-vibration mat, tumble dryer, washing machine and washer-dryer."""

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
    ("Ceiling Fan", "ceiling_fan"): 14,
    ("Handheld Fan", "handheld_fan"): 14,
    ("Desk Fan", "desk_fan"): 32,
    ("Tower Fan", "tower_fan"): 12,
    ("Pedestal Fan", "pedestal_fan"): 12,
    ("Kettle", "kettle"): 24,
    ("Heater", "heater"): 19,
    ("Toaster", "toaster"): 28,
    ("Air Fryer", "air_fryer"): 96,
    ("Coffee Maker", "coffee_maker"): 60,
    ("Blender", "blender"): 60,
    ("Fridge Thermometer", "fridge_thermometer"): 2,
    ("Anti-Vibration Mat", "anti_vibration_mat"): 2,
    ("Laundry Appliance", "tumble_dryer"): 224,
    ("Laundry Appliance", "washing_machine"): 183,
    ("Laundry Appliance", "washer_dryer"): 112,
}
FLOOR = 0.50
#: The named exceptions, each at its measured floor: a three-bladed ceiling fan is three paddles
#: across its span with open air between them, and a bladeless tower fan an open loop on a base,
#: about a fifth as wide as it is tall (``docs/retail-prototype/appliance-fill-1211.md``).
FLOORS = {("Ceiling Fan", "ceiling_fan"): 0.31, ("Tower Fan", "tower_fan"): 0.25}


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    floor = FLOORS.get(pair, FLOOR)
    short, checked = [], 0
    for rec in scale.templates():
        if rec["product_type"] != kind or rec["drawing"]["shape"] != shape:
            continue
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], floor, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_an_exception_names_a_type_the_catalogue_sells():
    sold = {(rec["product_type"], rec["drawing"]["shape"]) for rec in scale.templates()}
    assert set(FLOORS) <= sold
