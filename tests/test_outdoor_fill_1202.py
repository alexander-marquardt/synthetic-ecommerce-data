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

from synthetic_ecommerce_data.domains.retail import export, image_release, kit, scale  # noqa: E402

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
#: The named exceptions, each held at its measured floor (#1202). A snowboard is about six times
#: as long as it is wide: laid across the diagonal, drawn twice its true width so its bindings
#: show, it covers 31% to 34% at every profile.
FLOORS = {"snowboard": 0.30}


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
            floor = FLOORS.get(shape, FLOOR)
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], form, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert forms == FORMS[shape][1], (pair, forms)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_every_named_exception_is_a_shape_the_test_holds_and_under_the_floor():
    assert FLOORS
    for shape, floor in FLOORS.items():
        assert shape in FORMS, shape
        assert floor < FLOOR, (shape, floor)


# The forms' own parts, pinned so a swapped branch is caught (#1202): each mark is drawn by
# exactly the forms named beside it.

PAINT = kit.Fill("solid", "#123456", "#654321")
MARKS = [
    ("hiking_backpack", "M48,276 L104,266", {"internal frame"}),
    ("hiking_backpack", "M82,40 L88,40", {"external frame"}),
    ("hiking_backpack", "M130,30 L270,30", {"frameless"}),
    ("cooler", "M92,140 Q200,20 308,140", {"soft"}),
    ("cooler", 'cx="96.0" cy="334.0" rx="30.0"', {"wheeled"}),
    ("bottle_insul", "M188,40 L196,30", {"straw lid"}),
    ("bottle_insul", "M172,52 L228,52", {"chug lid"}),
    ("bottle_insul", "M168,42 Q200,0 232,42", {"screw cap"}),
    ("bike_light", 'fill="#d84a3a"', {"rear", "twin-pack"}),
    ("bike_light", 'fill="#dfe7ee"', {"front", "twin-pack"}),
    ("bike_lock", "M44,262 L44,186", {"shackle"}),
    ("bike_lock", "M296,264 Q325,214 354,264", {"chain"}),
    ("bike_lock", "M56,96 L300,96", {"folding"}),
    ("bike_lock", 'x="290.0" y="270.0"', {"cable"}),
    ("sled", "M150,42 Q200,0 250,42", {"toboggan"}),
    ("sled", "M33.0,195.0 a167.0", {"saucer"}),
    ("sled", "M66,124 L334,124", {"steerable"}),
    ("snowboard", "M292,90 Q274,96", {"camber"}),
    ("snowboard", "M276,90 Q300,200", {"rocker"}),
    ("snowboard", "M286,90 Q280,94", {"flat"}),
    ("ski_goggles", "M82,142 Q200,76", {"spherical"}),
    ("ski_goggles", "M82,128 L318,128", {"cylindrical"}),
    ("ski_goggles", "M82,132 Q200,100", {"toric"}),
]


@pytest.mark.parametrize(
    ("shape", "mark", "drawn_by"), MARKS, ids=lambda v: v if isinstance(v, str) else ""
)
def test_each_form_draws_its_own_parts(shape, mark, drawn_by):
    param, forms = FORMS[shape]
    got = {form for form in forms if mark in kit.render(shape, PAINT, params={param: form})}
    assert got == drawn_by, (shape, mark, got)
