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

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import export, image_release, kit, scale  # noqa: E402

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
#: The named exceptions, keyed by (shape, form), each held at its measured floor (#1202). A
#: bicycle's wheels and frame are open: only its tires, rims, saddle and chainring are filled
#: (6% road to 14% mountain). A skateboard deck is about 8 by 32 inches: seen from below on the
#: slant, with its trucks and wheels, it covers 28% to 30%. A bat, at twice its true thickness on
#: the diagonal, covers 13%. A kick scooter is a deck, a stem and two wheels: 12% to 19%. A kayak
#: is long and low: on the slant, seen from above its side with a paddle across, 41% (any
#: fuller and the hull is wider than a kayak). A floor pump is a thin barrel on a wide base
#: (37%); a hand pump is a short barrel on the diagonal (21%). Drawn wider, each would no longer
#: look like what it is.
FLOORS = {
    ("bicycle", "road"): 0.06,
    ("bicycle", "kids"): 0.075,
    ("bicycle", "mountain"): 0.135,
    ("bicycle", "electric"): 0.10,
    ("skateboard", "street"): 0.29,
    ("skateboard", "cruiser"): 0.29,
    ("skateboard", "longboard"): 0.275,
    ("baseball_bat", "wood"): 0.13,
    ("baseball_bat", "alloy"): 0.13,
    ("kick_scooter", "commuter"): 0.185,
    ("kick_scooter", "folding"): 0.155,
    ("kick_scooter", "stunt"): 0.12,
    ("kayak", "sit_on_top"): 0.41,
    ("kayak", "inflatable"): 0.41,
    ("bike_pump", "floor"): 0.37,
    ("bike_pump", "hand"): 0.215,
}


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


def test_each_named_floor_is_a_form_sold_and_under_the_floor():
    assert FLOORS
    for (shape, form), floor in FLOORS.items():
        assert form in FORMS[shape][1], (shape, form)
        assert floor < FLOOR, (shape, form, floor)


def _svg(shape: str, **params: str) -> str:
    return kit.render(shape, kit.Fill("solid", "#123456", "#654321"), params=params)


def _span(svg: str) -> float:
    """The width of the first path drawn inside the turned group: the deck, before it turns."""
    path = re.search(r'd="([^"]+)"', svg[svg.index("rotate(") :])
    assert path, "no path is drawn inside the turned group"
    d = path.group(1)
    xs = [float(x) for x in re.findall(r"(-?[\d.]+),-?[\d.]+", d)]
    return max(xs) - min(xs)


#: Each form's mark, the class it draws and how many: a hex head's bevel, a two-seat kayak's
#: seats, a strap's clip or its two D-rings, a folded mat's dimples or a rolled one's two
#: straps, a kid's bicycle's stabilizer.
MARKS = [
    ("dumbbell", {"style": "hex"}, "bevel", 1),
    ("dumbbell", {"style": "round"}, "bevel", 0),
    ("kayak", {"seats": "1"}, "seat", 1),
    ("kayak", {"seats": "2"}, "seat", 2),
    ("yoga_strap", {"buckle": "clip"}, "clip", 1),
    ("yoga_strap", {"buckle": "clip"}, "d-ring", 0),
    ("yoga_strap", {"buckle": "ring"}, "d-ring", 2),
    ("yoga_strap", {"buckle": "ring"}, "clip", 0),
    ("roll_mat", {"form": "folded"}, "dimple", 1),
    ("roll_mat", {"form": "folded"}, "strap", 0),
    ("roll_mat", {"form": "rolled"}, "strap", 2),
    ("roll_mat", {"form": "rolled"}, "dimple", 0),
    ("bicycle", {"style": "kids"}, "stabilizer", 1),
    ("bicycle", {"style": "road"}, "stabilizer", 0),
]


@pytest.mark.parametrize(("shape", "params", "mark", "count"), MARKS, ids=lambda v: str(v))
def test_each_form_draws_its_own_mark(shape, params, mark, count):
    assert len(re.findall(rf'class="{mark}"', _svg(shape, **params))) == count


def test_a_round_dumbbell_head_is_drawn_round_and_a_hex_one_six_sided():
    corners = {style: _svg("dumbbell", style=style).count(" L") for style in ("hex", "round")}
    assert corners["round"] > 4 * corners["hex"], corners


def test_a_longboard_deck_is_longer_than_a_street_or_a_cruiser_deck():
    styles = ("longboard", "street", "cruiser")
    spans = {style: _span(_svg("skateboard", style=style)) for style in styles}
    assert spans["longboard"] > max(spans["street"], spans["cruiser"]) + 60, spans
