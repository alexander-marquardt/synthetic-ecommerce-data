"""Curtains, shower curtains, blinds, duvets, duvet covers, pillows, pillowcases and beach towels
are drawn textured and fill half the product area (#1191, slice 2).

Each was a flat line drawing and filled 21% to 46% of the product area at its smallest size.
Every SKU of every built template is rendered on the plain sheet and measured with #1129's sweep,
as ``tests/test_textured_bedding_1191.py`` does, and no picture paints outside the product area.
"""

from __future__ import annotations

import functools
import math
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    kit_textured_linens,
    linen_looks,
    scale,
    size_ladder,
    textured_looks,
)
from synthetic_ecommerce_data.domains.retail.kit import Fill  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Curtains", "curtains"): 90,
    ("Shower Curtain", "shower_curtain"): 45,
    ("Blind", "blind"): 90,
    ("Duvet", "duvet"): 8,
    ("Duvet Cover", "duvet"): 50,
    ("Pillow", "pillow"): 2,
    ("Pillowcase", "pillow"): 30,
    ("Beach Towel", "beach_towel"): 25,
}
#: (shape, look) -> the param whose values each draw a picture of their own.
APART = {
    ("curtains", "pleated"): ("heading", ("eyelet", "pencil", "tab")),
    ("shower_curtain", "ringed"): ("hem", ("plain", "weighted")),
    ("blind", "fitted"): ("kind", ("roller", "roman", "venetian", "vertical")),
}
#: (shape, look, params) -> (class, count): the parts a drawing still counts out.
PARTS = {
    ("curtains", "pleated", ("heading", "eyelet")): ("ring", 8),
    ("curtains", "pleated", ("heading", "pencil")): ("pleat", 14),
    ("curtains", "pleated", ("heading", "tab")): ("tab", 8),
    ("shower_curtain", "ringed", ("hem", "weighted")): ("weight", 8),
    ("shower_curtain", "ringed", ("hem", "plain")): ("clip", 9),
    ("blind", "fitted", ("kind", "venetian")): ("slat", 12),
    ("blind", "fitted", ("kind", "vertical")): ("louvre", 9),
    ("duvet", "buttoned", ("", "")): ("button", 6),
}
#: The brand's tag on the plain sheet (``kit._brand_tag``).
TAG = re.compile(rb'<rect x="16" y="364"[^>]*/>')


@functools.cache
def _templates(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


@functools.cache
def _measured(svg: bytes, box: pf.Box) -> pf.Measure:
    """One measure per picture: several SKUs of a template draw the same one."""
    return pf.measure(svg, box)


def _pictures(category: tuple[str, str]) -> list[tuple[str, bytes]]:
    out = []
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        out += [(sku["sku"], image_release.render(rec, sku, styled=False)) for sku in rec["skus"]]
    return out


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    pictures = _pictures(category)
    assert pictures, category
    short = []
    for sku, svg in pictures:
        got = _measured(svg, pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((sku, got))
    assert len(pictures) >= FEWEST[category], (category, len(pictures))
    assert short == [], f"{len(short)} of {len(pictures)} {category} SKUs: {short[:3]}"


def _painted(svg: bytes, box: pf.Box) -> float:
    return _measured(svg, box).cover * (box[2] - box[0]) * (box[3] - box[1])


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_no_picture_paints_past_the_product_area(category):
    """What the whole sheet's grid finds painted, the product area's finds too: nothing of the
    figure (its ground shadow aside) lies past the product area's edge. The brand's tag sits
    under the product area on purpose, so it is taken out first."""
    past = []
    pictures = dict(_pictures(category))
    assert pictures, category
    for sku, svg in pictures.items():
        figure = TAG.sub(b"", svg)
        over = _painted(figure, pf.IMAGE) - _painted(figure, pf.TURN_AREA)
        if over > 2 * pf.STEP**2:
            past.append((sku, round(over)))
    assert past == [], f"{category}: px painted past the product area: {past[:3]}"


@pytest.mark.parametrize("shape_look", APART, ids=lambda c: c[1])
def test_each_make_of_a_look_draws_apart(shape_look):
    shape, look = shape_look
    key, values = APART[shape_look]
    fill = Fill("solid", "#3a6ea5")
    drawn = {kit.render(shape, fill, params={"look": look, key: v}) for v in values}
    assert len(drawn) == len(values), look


@pytest.mark.parametrize("part", PARTS, ids=lambda p: f"{p[1]}-{p[2][1] or 'default'}")
def test_a_look_keeps_its_counted_parts(part):
    shape, look, (key, value) = part
    cls, count = PARTS[part]
    params = {"look": look} | ({key: value} if key else {})
    svg = kit.render(shape, Fill("solid", "#3a6ea5"), params=params)
    assert svg.count(f'class="{cls}"') == count


def test_a_lined_curtain_shows_its_lining():
    fill = Fill("solid", "#3a6ea5")
    plain = kit.render("curtains", fill, params={"look": "pleated", "lined": "no"})
    lined = kit.render("curtains", fill, params={"look": "pleated", "lined": "yes"})
    assert lined.count('class="lining"') == 2
    assert 'class="lining"' not in plain


def test_a_duvet_shows_its_tog():
    svg = kit.render("duvet", Fill("solid", "#f7f6f1"), "13.5 Tog", params={"look": "lofted"})
    assert ">13.5<" in svg and ">Tog<" in svg


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_the_smallest_size_is_drawn_at_086_of_the_largest(category):
    assert {size_ladder.bottom(rec) for rec in _templates(category)} == {0.86}


@pytest.mark.parametrize("shape_look", APART, ids=lambda c: c[1])
def test_a_make_is_read_in_any_case(shape_look):
    shape, look = shape_look
    key, values = APART[shape_look]
    fill = Fill("solid", "#3a6ea5")
    assert values, look
    for value in values:
        lower, title = (
            kit.render(shape, fill, params={"look": look, key: v}) for v in (value, value.title())
        )
        assert title == lower, value


def test_a_lining_is_read_in_any_case():
    svg = kit.render(
        "curtains", Fill("solid", "#3a6ea5"), params={"look": "pleated", "lined": "Yes"}
    )
    assert svg.count('class="lining"') == 2


def test_hung_cloth_has_a_dip_and_a_band_of_light_for_each_fold():
    hem = kit_textured_linens._hung(0, 100, 10, 200, 5)
    assert re.findall(r"Q[\d.]+,([\d.]+) ([\d.]+),200", hem) == [
        ("208", x) for x in ("80.0", "60.0", "40.0", "20.0", "0.0")
    ]
    folds = kit_textured_linens._folds("f", 5)
    assert folds.count('stop-color="#ffffff"') == 5
    assert folds.count('stop-color="#000000"') == 11
    seams, gloss = kit_textured_linens._fold_lines(0, 100, 10, 200, 5, "#123456")
    assert re.findall(r"M([\d.]+),20 ", seams) == ["20.0", "40.0", "60.0", "80.0"]
    assert len(re.findall(r"M[\d.]+,44 ", gloss)) == 5


def test_a_duvet_is_lofted_in_twelve_boxes_and_has_a_badge_only_for_a_tog():
    fill = Fill("solid", "#f7f6f1")
    plain = kit_textured_linens.lofted(fill.base, fill, None)
    lit = [part for part in plain if part.endswith('fill-opacity="0.3" stroke="none"/>')]
    shade = [part for part in plain if part.endswith('fill-opacity="0.1" stroke="none"/>')]
    assert (len(set(lit)), len(set(shade))) == (12, 12)
    badge = '<circle cx="94" cy="102"'
    assert badge not in "".join(plain)
    assert badge in "".join(kit_textured_linens.lofted(fill.base, fill, "13.5 Tog"))


def test_a_duvets_corner_is_folded_over_not_cut_off():
    """The turned-back tip is the corner's mirror image: as far from each end of the fold as the
    corner is, on its other side, and drawn in the paler underside."""
    tip, corner = kit_textured_linens._flap(), kit_textured_linens._CORNER
    fold = kit_textured_linens._FOLD
    assert fold, "the fold has two ends"
    for end in fold:
        assert math.dist(tip, end) == pytest.approx(math.dist(corner, end))
    assert math.dist(tip, corner) > 100
    fill = Fill("solid", "#3a6ea5")
    drawn = "".join(kit_textured_linens.lofted(fill.base, fill, None))
    assert f'L{tip[0]:.1f},{tip[1]:.1f} Z" fill="{kit._tint(fill.base, 0.5)}"' in drawn


@pytest.mark.parametrize(
    ("look", "tint", "plain"), (("buttoned", 0.55, "#f7f5ef"), ("rolled", 0.4, "#ffffff"))
)
def test_a_solid_has_a_tint_of_its_color_where_a_pattern_has_white(look, tint, plain):
    """A duvet cover's reverse and a beach towel's woven band."""
    draw = kit_textured_linens.DRAWINGS[look]
    solid = Fill("solid", "#3a6ea5")
    stripe = Fill("stripe", "#3a6ea5", "#ffcc00")
    own, white = f'fill="{kit._tint("#3a6ea5", tint)}"', f'fill="{plain}"'
    assert own in "".join(draw("#3a6ea5", solid, None))
    assert own not in "".join(draw("url(#p)", stripe, None))
    assert white in "".join(draw("url(#p)", stripe, None))


@pytest.mark.parametrize("look", ("cased", "paired"))
def test_what_is_sold_in_pairs_is_drawn_whole_at_the_scale_of_a_pair(look):
    fill = Fill("solid", "#3a6ea5")
    out = kit_textured_linens.DRAWINGS[look](fill.base, fill, None)
    assert out[0] == '<g transform="translate(200 340) scale(0.86) translate(-200 -340)">'
    assert out[-1] == "</g>"


def test_a_pillowcase_shows_the_white_pillow_in_its_open_end():
    fill = Fill("solid", "#3a6ea5")
    assert 'fill="#fbfaf6"' in "".join(kit_textured_linens.cased(fill.base, fill, None))


def test_a_roman_blind_hangs_in_three_folds_and_a_roller_has_a_bead_chain():
    fill = Fill("solid", "#3a6ea5")
    roman, roller = (
        "".join(kit_textured_linens.fitted(fill.base, fill, None, kind))
        for kind in ("roman", "roller")
    )
    fold = 'fill="url(#blind-round)"'
    chain = "M326,70 L326,300"
    assert (roman.count(fold), chain in roman) == (3, False)
    assert (roller.count(fold), chain in roller) == (1, True)


def test_a_pencil_heading_hangs_each_panel_on_seven_hooks():
    fill = Fill("solid", "#3a6ea5")
    svg = "".join(kit_textured_linens.pleated(fill.base, fill, None, "pencil"))
    assert len(re.findall(r"M\d+,50 L\d+,64", svg)) == 14


def test_no_linen_look_or_category_is_also_one_of_textured_looks():
    """``kit.render`` finds a drawing by its look's name alone and asks ``linen_looks`` first, so a
    name both modules hold draws one product as the other (a mattress protector as a quilted
    make-up bag)."""
    others = {name for table in textured_looks.tables() for name in table}
    assert {"protector", "gin", "taxi"} <= others  # bedding, spirits, toy vehicles
    assert others & set(kit_textured_linens.DRAWINGS) == set()
    assert set(linen_looks.LOOKS) & set(textured_looks.LOOKS) == set()


def test_each_linen_drawing_is_some_types_look():
    assert set(FEWEST) == set(linen_looks.LOOKS)
    assert set(kit_textured_linens.DRAWINGS) == set(linen_looks.LOOKS.values())


@pytest.mark.parametrize(
    ("product_type", "shape"), [("Duvet Set", "duvet"), ("Pillow Protector", "pillow")]
)
def test_a_type_that_shares_a_shape_keeps_its_plain_drawing(product_type, shape):
    rec = {"product_type": product_type, "drawing": {"shape": shape}}
    assert linen_looks.params(rec) == {}
    assert linen_looks.bottom(rec) is None
    assert linen_looks.drawing(None) is None
