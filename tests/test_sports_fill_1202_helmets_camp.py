"""Helmets, balls, camping and studio sports products fill half of their picture, drawn
textured (#1202, slice 6).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow, and whether
it is flat (one solid color over most of it, with gradients painting under a tenth). So every
pack and size each type sells is measured, and every form each is sold in is drawn.

Slice 6 is the last ten shapes of ``kit_sports``: a sleeping bag, a badminton set, a yoga
block, a foam roller, a batting helmet, a football, a tent, a bike helmet, a baseball glove
and swimming goggles.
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
    ("Sleeping Bag", "sleeping_bag"): 24,
    ("Badminton Set", "badminton_set"): 8,
    ("Yoga Block", "yoga_block"): 16,
    ("Foam Roller", "foam_roller"): 20,
    ("Batting Helmet", "batting_helmet"): 24,
    ("Football", "football"): 20,
    ("Tent", "tent"): 44,
    ("Bike Helmet", "bike_helmet"): 48,
    ("Baseball Glove", "baseball_glove"): 16,
    ("Swim Goggles", "swim_goggles"): 8,
}
#: The drawing param that names each shape's form, and the forms it is sold in: every one is
#: drawn and measured.
FORMS = {
    "sleeping_bag": ("style", {"mummy", "rectangular"}),
    "badminton_set": ("players", {"2", "4"}),
    "yoga_block": ("material", {"foam", "cork"}),
    "foam_roller": ("texture", {"smooth", "grid"}),
    "batting_helmet": ("flaps", {"single", "double"}),
    "football": ("panels", {"classic", "modern"}),
    "tent": ("style", {"dome", "tunnel"}),
    "bike_helmet": ("style", {"road", "mountain", "kids"}),
    "baseball_glove": ("position", {"infield", "outfield"}),
    "swim_goggles": ("lens", {"clear", "mirrored"}),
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
