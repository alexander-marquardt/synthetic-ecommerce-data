"""Outdoor and winter-sports products fill half of their picture, drawn textured (#1202, slice 2).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow, and whether
it is flat (one solid color over most of it, with gradients painting under a tenth). So every
pack and size each type sells is measured, and every form each is sold in is drawn.

Slice 2 is ``kit_outdoor_winter``: a hiking backpack, a cooler, an insulated water bottle, a
bike light and lock, a sled, a snowboard and ski goggles.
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
    ("Hiking Backpack", "hiking_backpack"): 44,
    ("Cooler", "cooler"): 44,
    ("Insulated Water Bottle", "bottle_insul"): 44,
    ("Bike Light", "bike_light"): 40,
    ("Bike Lock", "bike_lock"): 40,
    ("Sled", "sled"): 32,
    ("Snowboard", "snowboard"): 52,
    ("Ski Goggles", "ski_goggles"): 48,
}
#: The drawing param that names each shape's form, and the forms it is sold in: every one is
#: drawn and measured.
FORMS = {
    "hiking_backpack": ("pack_frame", {"internal frame", "external frame", "frameless"}),
    "cooler": ("cooler_type", {"hard", "soft", "wheeled"}),
    "bottle_insul": ("bottle_lid", {"straw lid", "chug lid", "screw cap"}),
    "bike_light": ("light_position", {"front", "rear", "twin-pack"}),
    "bike_lock": ("lock_type", {"shackle", "chain", "folding", "cable"}),
    "sled": ("sled_type", {"toboggan", "saucer", "steerable"}),
    "snowboard": ("board_profile", {"camber", "rocker", "flat"}),
    "ski_goggles": ("lens_shape", {"spherical", "cylindrical", "toric"}),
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
    kind, _ = pair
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
    assert forms == FORMS[pair[1]][1], (pair, forms)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"
