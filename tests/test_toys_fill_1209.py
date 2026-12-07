"""Toys fill their picture: each SKU's drawing covers half the product area (#1209).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow. These types
build at one pack each, apart from a box of 100 card sleeves, so each SKU is each pack it sells.
Slice 1 is ``kit_toys_play``: a marble run, a water gun, a kite and a trading card game's
products, every form of each."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import export, image_release, scale  # noqa: E402

#: Each (product type, shape) of the issue's list this test holds, and the fewest SKUs the
#: built templates hold of it, so an emptied type cannot pass unseen.
TYPES = {
    ("Marble Run", "marble_run"): 23,
    ("Water Gun", "water_gun"): 36,
    ("Kite", "kite"): 44,
    ("Card Game", "trading_cards"): 8,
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
}
FLOOR = 0.50


def _form(rec: dict, sku: dict) -> str:
    params = export.drawing_spec(rec, sku)["drawing"].get("params") or {}
    return str(params.get("kind") or params.get("form") or params.get("tiers")).lower()


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    short, checked, forms = [], 0, set()
    for rec in scale.templates():
        if rec["product_type"] != kind or rec["drawing"]["shape"] != shape:
            continue
        for sku in rec["skus"]:
            form = _form(rec, sku)
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            forms.add(form)
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], form, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert forms == FORMS[shape], (pair, forms)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"
