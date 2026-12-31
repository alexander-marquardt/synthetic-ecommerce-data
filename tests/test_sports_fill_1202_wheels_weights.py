"""Wheeled, weight and strap sports products fill half of their picture, drawn textured
(#1202, slice 5).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow, and whether
it is flat (one solid color over most of it, with gradients painting under a tenth). So every
pack and size each type sells is measured, and every form each is sold in is drawn.

Slice 5 is ten shapes of ``kit_sports``: a bicycle, a skateboard, a baseball bat, a kick
scooter, a dumbbell, a kayak, a yoga strap, a kettlebell, a bike pump and a roll mat.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import export, image_release, scale  # noqa: E402

#: Each (product type, shape) this test holds, and the fewest SKUs the built templates hold of
#: it, so an emptied type cannot pass unseen.
TYPES = {
    ("Bicycle", "bicycle"): 492,
    ("Skateboard", "skateboard"): 28,
    ("Baseball Bat", "baseball_bat"): 24,
    ("Kick Scooter", "kick_scooter"): 12,
    ("Dumbbell", "dumbbell"): 20,
    ("Kayak", "kayak"): 32,
    ("Yoga Strap", "yoga_strap"): 16,
    ("Kettlebell", "kettlebell"): 20,
    ("Bike Pump", "bike_pump"): 8,
    ("Roll Mat", "roll_mat"): 20,
}
#: The drawing param that names each shape's form, and the forms it is sold in: every one is
#: drawn and measured. A kettlebell has one form.
FORMS = {
    "bicycle": ("style", {"road", "mountain", "kids", "electric"}),
    "skateboard": ("style", {"street", "cruiser", "longboard"}),
    "baseball_bat": ("material", {"wood", "alloy"}),
    "kick_scooter": ("style", {"folding", "stunt", "commuter"}),
    "dumbbell": ("style", {"hex", "round"}),
    "kayak": ("style", {"sit_on_top", "inflatable"}),
    "yoga_strap": ("buckle", {"ring", "clip"}),
    "kettlebell": ("none", {"none"}),
    "bike_pump": ("style", {"floor", "hand"}),
    "roll_mat": ("form", {"rolled", "folded"}),
}
FLOOR = 0.50
#: The named exceptions, keyed by (shape, form), each held at its measured floor (#1202).
FLOORS: dict[tuple[str, str], float] = {}


def _templates(pair: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == pair]
    assert found, f"no built template is {pair}"
    return found


def _form(rec: dict, sku: dict) -> str:
    params = export.drawing_spec(rec, sku)["drawing"].get("params") or {}
    return str(params.get(FORMS[rec["drawing"]["shape"]][0], "none")).lower()


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_half_textured_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    short, checked, forms = [], 0, set()
    for rec in _templates(pair):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            form = _form(rec, sku)
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            forms.add(form)
            floor = FLOORS.get((shape, form), FLOOR)
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], form, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert forms == FORMS[shape][1], (pair, forms)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"
