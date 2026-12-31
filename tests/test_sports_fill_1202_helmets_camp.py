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

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    kit,
    kit_sports,
    scale,
)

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
#: The named exceptions, keyed by (shape, form), each held at its measured floor (#1202). A
#: badminton set for two is two rackets fanned over a shuttlecock: each racket is a strung oval
#: head, open between its strings, on a long thin shaft, so the pair covers 33% (the set for four
#: fills 52%). Swimming goggles are two small lens cups on a nose bridge under a thin strap: 40%.
#: Drawn wider, each would no longer look like what it is.
FLOORS = {
    ("badminton_set", "2"): 0.33,
    ("swim_goggles", "clear"): 0.395,
    ("swim_goggles", "mirrored"): 0.395,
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


#: Each form's mark, the class it draws and how many: a racket per player, a batting helmet's
#: ear flaps, a mountain helmet's visor and a kid's helmet's fit dial, a grid roller's bumps, a
#: classic football's panels or a modern one's swirls, a mummy bag's hood or a rectangular one's
#: lining, a dome tent's poles or a tunnel tent's hoops, a cork block's flecks.
MARKS = [
    ("badminton_set", {"players": "2"}, "racket", 2),
    ("badminton_set", {"players": "4"}, "racket", 4),
    ("batting_helmet", {"flaps": "single"}, "flap", 1),
    ("batting_helmet", {"flaps": "double"}, "flap", 2),
    ("bike_helmet", {"style": "mountain"}, "visor", 1),
    ("bike_helmet", {"style": "road"}, "visor", 0),
    ("bike_helmet", {"style": "kids"}, "dial", 1),
    ("bike_helmet", {"style": "road"}, "dial", 0),
    ("foam_roller", {"texture": "grid"}, "bump", 12),
    ("foam_roller", {"texture": "smooth"}, "bump", 0),
    ("football", {"panels": "classic"}, "panel", 6),
    ("football", {"panels": "classic"}, "swirl", 0),
    ("football", {"panels": "modern"}, "swirl", 3),
    ("football", {"panels": "modern"}, "panel", 0),
    ("sleeping_bag", {"style": "mummy"}, "hood", 1),
    ("sleeping_bag", {"style": "rectangular"}, "hood", 0),
    ("sleeping_bag", {"style": "rectangular"}, "lining", 1),
    ("tent", {"style": "dome"}, "pole", 1),
    ("tent", {"style": "tunnel"}, "pole", 0),
    ("tent", {"style": "tunnel"}, "hoop", 1),
    ("yoga_block", {"material": "cork"}, "fleck", 1),
    ("yoga_block", {"material": "foam"}, "fleck", 0),
]


@pytest.mark.parametrize(("shape", "params", "mark", "count"), MARKS, ids=lambda v: str(v))
def test_each_form_draws_its_own_mark(shape, params, mark, count):
    assert len(re.findall(rf'class="{mark}"', _svg(shape, **params))) == count


def _web_height(position: str) -> float:
    web = re.search(r'<path d="([^"]+)"[^>]*class="web"', _svg("baseball_glove", position=position))
    assert web is not None
    ys = [float(y) for y in re.findall(r"-?[\d.]+,(-?[\d.]+)", web.group(1))]
    return max(ys) - min(ys)


def test_an_outfield_glove_web_is_taller_than_an_infield_one():
    assert _web_height("outfield") > _web_height("infield") + 30


def test_mirrored_goggle_lenses_are_dark_and_clear_ones_pale():
    clear, mirrored = _svg("swim_goggles", lens="clear"), _svg("swim_goggles", lens="mirrored")
    assert "#cfe8f5" in clear and "#4b5d78" not in clear
    assert "#4b5d78" in mirrored and "#cfe8f5" not in mirrored


def _football(base: str, panels: str) -> str:
    return kit.render("football", kit.Fill("solid", base, base), params={"panels": panels})


def test_a_black_classic_ball_draws_pale_pentagons_and_a_white_one_ink_ones():
    def panels(base: str) -> set[str]:
        svg = _football(base, "classic")
        return set(re.findall(r'<path d="[^"]+" fill="([^"]+)"[^>]*class="panel"', svg))

    assert panels("#000000") == {kit_sports.PAPER2}
    assert panels("#ffffff") == {kit_sports.INK}


def test_a_modern_balls_seams_are_a_shade_of_its_own_color():
    seam = re.search(r'stroke="([^"]+)"[^>]*class="seam"', _football("#3366cc", "modern"))
    assert seam is not None
    assert seam.group(1) == kit_sports._shade("#3366cc", 0.6)
