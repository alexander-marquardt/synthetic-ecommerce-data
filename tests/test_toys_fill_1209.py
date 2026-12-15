"""Toys fill their picture: each SKU's drawing covers half the product area (#1209).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow. These types
build at one pack each, apart from a box of 100 card sleeves, so each SKU is each pack it sells.
Slice 1 is ``kit_toys_play``: a marble run, a water gun, a kite and a trading card game's
products, every form of each. Slice 2 is ``kit_toys_craft``'s ride-ons (a balance bike, a scooter,
a trike and a ride-on car), at every rung of a bike's or a trike's wheel sizes, and
``kit_toy_word_decoys``' glue gun, caulking gun and kitchen scales. Slice 3 is ``kit_toys``' dolls
(a fashion, baby or rag doll, or a doll's house family) and wooden toys (stacking rings, a shape
sorter, a train, a peg puzzle and a pull-along animal), and ``kit_toys_learning``'s remote-control
car, truck, boat and helicopter."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    kit,
    kit_toys,
    kit_toys_craft,
    scale,
    size_ladder,
)

#: Each (product type, shape) of the issue's list this test holds, and the fewest SKUs the
#: built templates hold of it, so an emptied type cannot pass unseen.
TYPES = {
    ("Marble Run", "marble_run"): 23,
    ("Water Gun", "water_gun"): 36,
    ("Kite", "kite"): 44,
    ("Card Game", "trading_cards"): 8,
    ("Ride-On Toy", "ride_on"): 76,
    ("Glue Gun", "glue_gun"): 2,
    ("Caulking Gun", "caulking_gun"): 2,
    ("Kitchen Scales", "kitchen_scales"): 2,
    ("Doll", "doll"): 24,
    ("Wooden Toy", "wooden_toy"): 17,
    ("Remote-Control Vehicle", "rc_vehicle"): 122,
}
#: The forms each shape is sold in: every one is drawn and measured.
FORMS = {
    "marble_run": {"3", "4"},
    "water_gun": {"pistol", "blaster", "backpack"},
    "kite": {"diamond", "delta", "parafoil", "stunt"},
    "trading_cards": {
        "booster_pack",
        "expansion",
        "booster_box",
        "starter_deck",
        "battle_set",
        "sleeves",
        "deck_box",
    },
    "ride_on": {"balance_bike", "scooter", "trike", "car"},
    "glue_gun": {"none"},
    "caulking_gun": {"none"},
    "kitchen_scales": {"none"},
    "doll": {"fashion", "baby", "rag", "house"},
    # "none": the clockwork robot decoy names no kind and draws the default, stacking rings.
    "wooden_toy": {"stacking", "sorter", "train", "puzzle", "pull_along", "none"},
    "rc_vehicle": {
        "remote-control car",
        "remote-control truck",
        "remote-control boat",
        "remote-control helicopter",
    },
}
#: The size rungs a shape's SKUs draw at (``size_ladder``): a balance bike's three wheel sizes,
#: so the smallest is measured too. A shape not named here has one size.
RUNGS = {"ride_on": 3}
FLOOR = 0.50
#: The named exceptions, keyed by (shape, form), each held at its measured floor (#1209).
#: A kick scooter is a deck and a T-bar on one thin stem: drawn as tall and as wide as the product
#: area it measures 29% (2 wheels) and 31% (3 wheels), the rest is the air between its bars.
#: A caulking gun is a long thin cartridge in a frame: laid across the diagonal it covers 25%, and
#: a fatter one would be a different tool.
FLOORS = {("ride_on", "scooter"): 0.29, ("caulking_gun", "none"): 0.25}


def _form(rec: dict, sku: dict) -> str:
    params = export.drawing_spec(rec, sku)["drawing"].get("params") or {}
    return str(params.get("kind") or params.get("form") or params.get("tiers")).lower()


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    short, checked, forms, rungs = [], 0, set(), set()
    for rec in scale.templates():
        if rec["product_type"] != kind or rec["drawing"]["shape"] != shape:
            continue
        for sku in rec["skus"]:
            form = _form(rec, sku)
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            forms.add(form)
            rungs.add(size_ladder.size_scale(rec, sku))
            floor = FLOORS.get((shape, form), FLOOR)
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], form, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert forms == FORMS[shape], (pair, forms)
    assert len(rungs - {None}) >= RUNGS.get(shape, 0), (pair, rungs)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_every_named_exception_is_a_form_the_test_holds_and_under_the_floor():
    for (shape, form), floor in FLOORS.items():
        assert form in FORMS[shape], (shape, form)
        assert floor < FLOOR, (shape, form, floor)


@pytest.mark.parametrize("wheels", ["2", "3"])
def test_a_scooter_draws_as_many_wheels_as_it_has(wheels):
    fill = kit.Fill("solid", "#2a6fdb", "#ffffff")
    drawn = "".join(kit_toys_craft.ride_on("#2a6fdb", fill, None, "scooter", wheels))
    assert drawn.count('class="wheel"') == int(wheels)


@pytest.mark.parametrize(
    "pattern, frame", [("solid", "#112233"), ("stripe", kit._shade("#2a6fdb", 0.1))]
)
def test_a_balance_bike_frame_takes_the_paint_or_a_patterns_shaded_ground(pattern, frame):
    fill = kit.Fill(pattern, "#2a6fdb", "#ffffff")
    drawn = kit_toys_craft.ride_on("#112233", fill, None, "balance_bike")
    (path,) = [part for part in drawn if 'd="M94,282 ' in part]
    assert f'fill="{frame}"' in path


_SOLID = kit.Fill("solid", "#2a6fdb", "#ffffff")


def test_a_dolls_house_family_alternates_the_outfit_paint_and_its_tint():
    parts = kit_toys.doll("#123456", _SOLID, None, "house", "0", "2,2")
    tint = kit._tint("#2a6fdb", 0.4)
    figures = [p for p in parts if p.startswith('<g class="piece"')]
    assert ['fill="#123456"' in f for f in figures] == [True, False, True, False]
    assert [f'fill="{tint}"' in f for f in figures] == [False, True, False, True]


def test_a_rag_dolls_eyes_are_buttons_and_a_fashion_dolls_are_not():
    assert 'rx="7.3"' in "".join(kit_toys.doll("#123456", _SOLID, None, "rag"))
    assert 'rx="7.3"' not in "".join(kit_toys.doll("#123456", _SOLID, None, "fashion"))


@pytest.mark.parametrize(
    "shape, marker",
    [
        ("circle", "<ellipse"),
        ("square", 'width="46.0"'),
        ("triangle", 'd="M73,121 L100,75'),
        ("star", 'd="M100.0,71.0 L107.7'),
        ("hexagon", 'd="M125.0,100.0 L112.5'),
        ("other", 'width="48.0"'),
    ],
)
def test_a_sorter_shape_is_drawn_as_its_own_form(shape, marker):
    drawn = kit_toys._shape_piece(shape, 100, 100, "#abcdef")
    assert marker in drawn
    others = [
        kit_toys._shape_piece(g, 100, 100, "#abcdef")
        for g in ("circle", "square", "triangle", "star", "hexagon", "other")
        if g != shape
    ]
    assert drawn not in others


def test_a_pull_along_dogs_blocks_alternate_the_paint_and_its_tint():
    drawn = kit_toys.wooden_toy("#123456", _SOLID, None, "pull_along", "", "dog")
    blocks = [p for p in drawn if 'height="160.0" rx="16"' in p]
    assert ['fill="#123456"' in b for b in blocks] == [True, False, True]
