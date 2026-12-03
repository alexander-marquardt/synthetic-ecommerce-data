"""Household goods fill their picture: each SKU's drawing covers half the product area (#1212).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow. Every SKU of
these types builds at one pack, so each SKU is each pack it sells (a pack of three wash bags
included). Slice 1 is ``kit_goods``' stroke-drawn shapes: hangers, a coat stand, shoe laces, jump
leads, a hook rail and a pump, and a foot pump's own drawing apart from the bike pump's. Slice 2
is its four body shapes: a wash bag, a sofa cover, a garment bag and a throw, and a cable pulling
grip's own drawing apart from the wash bag's. Slice 3 is ``kit_plain_goods``' plant pot, battery
and picture hook, and ``kit_sewing``'s thread and yarn; a pack of batteries or of picture hooks is
drawn as the card it is sold on, its own count of items on it."""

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
    ("Clothes Hangers", "hangers"): 12,
    ("Hallway Stands", "coat_stand"): 6,
    ("Shoe Laces", "shoe_laces"): 8,
    ("Jump Leads", "jumper_cables"): 4,
    ("Wall Hooks", "hook_rail"): 7,
    ("Bike Pump", "pump"): 1,
    ("Foot Pumps", "foot_pump"): 4,
    ("Wash Bags", "mesh_bag"): 9,
    ("Cable", "cable_grip"): 1,
    ("Sofa Covers", "sofa_cover"): 4,
    ("Garment Bags", "garment_bag"): 12,
    ("Throws", "throw"): 5,
    ("Plant Pot", "plant_pot"): 5,
    ("Battery", "battery"): 2,
    ("Picture Hook", "picture_hook"): 2,
    ("Sewing Thread", "sewing_thread"): 26,
    ("Yarn", "yarn"): 78,
}
FLOOR = 0.50
#: The named exceptions, each at its measured floor: a coat stand is a pole on a foot, about
#: 180 cm tall and 50 cm across, drawn to the product area's full height.
FLOORS = {("Hallway Stands", "coat_stand"): 0.31}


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


def test_a_foot_pump_is_not_drawn_as_a_bike_pump():
    drawn = {
        rec["product_type"]: rec["drawing"]["shape"]
        for rec in scale.templates()
        if rec["product_type"] in ("Foot Pumps", "Bike Pump")
        and rec["drawing"]["shape"] != "bike_pump"
    }
    assert drawn == {"Foot Pumps": "foot_pump", "Bike Pump": "pump"}


def test_a_cable_pulling_grip_is_not_drawn_as_a_wash_bag():
    drawn = {
        rec["product_type"]: rec["drawing"]["shape"]
        for rec in scale.templates()
        if rec["title"] in ("Cable Pulling Socks", "Mesh Wash Bag, Large")
    }
    assert drawn == {"Cable": "cable_grip", "Wash Bags": "mesh_bag"}


def test_an_exception_names_a_type_the_catalogue_sells():
    sold = {(rec["product_type"], rec["drawing"]["shape"]) for rec in scale.templates()}
    assert set(FLOORS) <= sold


#: Each carded pack and the class its every item is drawn under.
CARDED = {"battery": "cell", "picture_hook": "hook"}


@pytest.mark.parametrize("shape", CARDED)
def test_a_carded_pack_draws_every_item_its_title_counts_once(shape):
    from synthetic_ecommerce_data.domains.retail import pack_copies

    checked = 0
    for rec in scale.templates():
        if rec["drawing"]["shape"] != shape:
            continue
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False).decode()
            n = pack_copies.count(rec, sku)
            assert n > 1 and "pack-copy" not in svg, (sku["sku"], n)
            assert svg.count(f'class="{CARDED[shape]}"') == n, sku["sku"]
            checked += 1
    assert checked >= 2
