"""Fitness, team-sport and racket-sport products fill half of their picture, drawn textured
(#1202, slice 4).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow, and whether
it is flat (one solid color over most of it, with gradients painting under a tenth). So every
pack and size each type sells is measured, and every form each is sold in is drawn.

Slice 4 is the nine shapes of ``kit_fitness_team``: an exercise bike, a weight plate, a weight
bench, a basketball, a volleyball, a shin guard, a hockey stick, a pickleball paddle and a table
tennis bat.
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
    ("Exercise Bike", "exercise_bike"): 48,
    ("Weight Plate", "weight_plate"): 64,
    ("Weight Bench", "weight_bench"): 44,
    ("Basketball", "basketball"): 43,
    ("Volleyball", "volleyball"): 32,
    ("Shin Guard", "shin_guard"): 64,
    ("Hockey Stick", "hockey_stick"): 32,
    ("Pickleball Paddle", "pickleball_paddle"): 40,
    ("Table Tennis Bat", "table_tennis_bat"): 40,
}
#: The drawing param that names each shape's form, and the forms it is sold in: every one is
#: drawn and measured.
FORMS = {
    "exercise_bike": ("bike_style", {"upright", "recumbent", "folding"}),
    "weight_plate": ("material", {"cast iron", "rubber coated", "urethane"}),
    "weight_bench": ("bench_type", {"flat", "adjustable", "decline"}),
    "basketball": ("cover", {"rubber", "composite", "full-grain leather"}),
    "volleyball": ("play", {"indoor", "beach"}),
    "shin_guard": ("guard_type", {"slip-in", "ankle", "sleeve"}),
    "hockey_stick": ("hockey_type", {"ice", "street"}),
    "pickleball_paddle": ("face", {"graphite", "fiberglass", "carbon fiber", "wood"}),
    "table_tennis_bat": ("blade", {"wood", "carbon"}),
}
FLOOR = 0.50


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
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], form, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert forms == FORMS[shape][1], (pair, forms)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"
