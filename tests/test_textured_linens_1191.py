"""Curtains, shower curtains, blinds, duvets, duvet covers, pillows, pillowcases and beach towels
are drawn textured and fill half the product area (#1191, slice 2).

Each was a flat line drawing and filled 21% to 46% of the product area at its smallest size.
Every SKU of every built template is rendered on the plain sheet and measured with #1129's sweep,
as ``tests/test_textured_bedding_1191.py`` does, and no picture paints outside the product area.
"""

from __future__ import annotations

import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, kit, scale  # noqa: E402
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
    ("shower_curtain", "hung"): ("hem", ("plain", "weighted")),
    ("blind", "fitted"): ("kind", ("roller", "roman", "venetian", "vertical")),
}
#: (shape, look, params) -> (class, count): the parts a drawing still counts out.
PARTS = {
    ("curtains", "pleated", ("heading", "eyelet")): ("ring", 8),
    ("curtains", "pleated", ("heading", "pencil")): ("pleat", 14),
    ("curtains", "pleated", ("heading", "tab")): ("tab", 8),
    ("shower_curtain", "hung", ("hem", "weighted")): ("weight", 8),
    ("shower_curtain", "hung", ("hem", "plain")): ("clip", 9),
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
