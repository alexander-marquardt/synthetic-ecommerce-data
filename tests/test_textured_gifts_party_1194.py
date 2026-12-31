"""Gifts, party goods and stickers are drawn textured and fill half the product area (gen#1194).

Every SKU of every built template of each category, at every pack and length it sells, is rendered
on the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_textured_looks_1559.py`` does. No other category draws with these eight shapes."""

from __future__ import annotations

import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    film_emblems,
    house_styles,
    image_release,
    kit,
    kit_textured_party,
    kit_textured_presents,
    scale,
    sheet_extent,
)

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Balloon", "balloon"): 78,
    ("Bunting", "bunting"): 78,
    ("Gift Hamper", "gift_hamper"): 24,
    ("Greeting Card", "greeting_card"): 49,
    ("Money Box", "money_box"): 36,
    ("Mug", "gift_mug"): 132,
    ("Notebook", "notebook"): 79,
    ("Stickers", "sticker_sheet"): 26,
}


@functools.cache
def _templates(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


def _svg(rec: dict, sku: dict) -> str:
    return image_release.render(rec, sku, styled=False).decode()


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    short, checked = [], 0
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or got.flat:  # flat: no highlight, no shadow, or one solid color
                short.append((sku["sku"], got))
    assert checked >= FEWEST[category], (category, checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_no_picture_leaves_its_sheet_or_crosses_its_logo(category):
    """The plain drawing stays on the sheet, and the styled one in the rows its brand's logo and
    a licensed product's licence line leave free (as ``test_product_clear_of_logo_932.py``)."""
    wrong, checked = [], 0
    for rec in _templates(category):
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        head, foot = house_styles.reach(style, rec["brand"])
        if film_emblems.emblem_of_id(rec["product_id"]):
            _, more = film_emblems.licence_band(head, foot)
            head, foot = head + more[0], foot + more[1]
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            past = sheet_extent.overrun(_svg(rec, sku))
            styled = image_release.render(rec, sku).decode()
            defs = "".join(re.findall(r"<defs>.*?</defs>", styled.split('<g class="product"')[0]))
            product = styled[styled.index('<g class="product"') : styled.index('<g class="brand">')]
            box = sheet_extent.reach(
                f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>'
            )
            checked += 1
            assert box is not None, sku["sku"]
            clear = box[1] >= head - 0.06 and box[3] <= house_styles.SIZE - foot + 0.06
            if past or (style.mark != house_styles.NO_MARK and not clear):
                wrong.append((sku["sku"], past, box, head, foot))
    assert checked >= FEWEST[category], (category, checked)
    assert wrong == [], f"{len(wrong)} of {checked}: {wrong[:3]}"


def _draw(shape: str, base: str = "#c8312e", **params: str) -> str:
    return kit.render(shape, kit.Fill("solid", base, "#333333"), params=params)


@pytest.mark.parametrize(
    ("base", "ink"),
    [("#c8312e", kit_textured_presents.PAPER2), ("#f2c230", kit.INK), ("#f4f1ea", kit.INK)],
)
def test_a_slogan_is_printed_in_the_ink_that_reads_on_the_mugs_color(base, ink):
    svg = _draw("gift_mug", base, design="slogan", slogan="Best Mum Ever")
    printed = re.findall(r'<text[^>]*fill="([^"]+)">([^<]+)</text>', svg)
    assert [words for _, words in printed] == ["Best Mum", "Ever"]
    assert {fill for fill, _ in printed} == {ink}


def test_a_mug_shows_its_own_material_and_no_other():
    marks = {"stoneware": kit_textured_presents.CLAY, "enamel": kit_textured_presents.STEEL}
    for material in ("ceramic", "stoneware", "enamel"):
        svg = _draw("gift_mug", material=material)
        assert {m for m, color in marks.items() if color in svg} == {material} - {"ceramic"}


def test_a_spotted_mugs_spots_narrow_toward_its_sides():
    plain, spotted = _draw("gift_mug"), _draw("gift_mug", design="pattern")
    spots = [
        (float(x), float(rx))
        for x, rx in re.findall(
            r'<ellipse cx="([\d.]+)" cy="[\d.]+" rx="([\d.]+)" ry="12.0"', spotted
        )
    ]
    assert len(spots) >= 25 and 'ry="12.0"' not in plain
    middle = max(rx for x, rx in spots if abs(x - 170) < 20)
    sides = [rx for x, rx in spots if abs(x - 170) > 90]
    assert sides and max(sides) < middle * 0.7


@pytest.mark.parametrize("occasion", kit_textured_presents.GREETINGS)
def test_a_card_prints_its_occasions_greeting(occasion):
    words = re.findall(r"<text[^>]*>([^<]+)</text>", _draw("greeting_card", occasion=occasion))
    assert words == [kit_textured_presents.GREETINGS[occasion]]


def test_a_notebook_shows_its_cover_and_its_ruling():
    marks = {"hardback": f'fill="{kit_textured_presents.RIBBON}"', "softback": 'class="thread"',
             "leather": 'class="stitch"'}  # fmt: skip
    for cover in marks:
        svg = _draw("notebook", "#2f6db5", cover=cover)
        assert [c for c, mark in marks.items() if mark in svg] == [cover]
    dots = {r: _draw("notebook", ruling=r).count("<circle") for r in ("lined", "dotted", "plain")}
    assert dots["dotted"] > 50 and dots["lined"] == dots["plain"] == 0
    assert "#d06a6a" in _draw("notebook", ruling="lined")
    assert "#d06a6a" not in _draw("notebook", ruling="plain")


def test_a_matte_balloon_has_no_gloss_and_a_shinier_finish_a_brighter_light():
    light = {f: _draw("balloon", finish=f) for f in kit_textured_party.SHEEN}
    gloss = 'fill="#ffffff" fill-opacity="0.62"'
    assert [f for f, svg in light.items() if gloss not in svg] == ["matte"]
    clear = _draw("balloon", style="confetti", finish="clear")
    assert clear.count("<ellipse") >= kit_textured_party.CONFETTI
    assert kit_textured_party.CLEAR in clear and kit_textured_party.CLEAR not in light["pearl"]


@pytest.mark.parametrize("flag", ["pennant", "square", "scalloped"])
def test_bunting_alternates_the_color_and_its_tint_on_every_swag(flag):
    svg = _draw("bunting", "#2f6db5", flag=flag)
    flags = re.findall(
        r'<path d="M[^"]+" fill="(#2f6db5|#97b6da)" stroke="[^"]+" stroke-width="2.6"', svg
    )
    swag = kit_textured_party._FLAGS
    assert len(flags) == swag * len(kit_textured_party._SWAGS)
    swags = [flags[i : i + swag] for i in range(0, len(flags), swag)]
    assert len(swags) == 4
    assert all(set(row[::2]).isdisjoint(row[1::2]) for row in swags), flags


def test_the_shortest_bunting_is_drawn_a_little_smaller_than_the_longest():
    rec = _templates(("Bunting", "bunting"))[0]
    scales = {s["length_m"]: export.drawing_spec(rec, s)["size_scale"] for s in rec["skus"]}
    assert scales == {"3": 0.86, "5": 0.88, "10": 0.9}


@pytest.mark.parametrize("category", [("Notebook", "notebook"), ("Stickers", "sticker_sheet")])
def test_a_licensed_products_emblem_covers_its_cover_or_its_largest_sticker(category):
    x, y, r = film_emblems.PLACES[category[1]]
    drawn = [rec for rec in _templates(category) if film_emblems.emblem_of_id(rec["product_id"])]
    assert len(drawn) >= 10, category
    for rec in drawn:
        assert f"translate({x:g} {y:g}) scale({r:g})" in _svg(rec, rec["skus"][0]), rec["title"]
    if category[1] == "sticker_sheet":
        assert kit_textured_party._circle(146, 116, 54) in _draw("sticker_sheet")
        assert (x, y) == (146, 116) and r >= 54
    else:  # between the cover's hinge and its elastic
        assert x - r > 72 and x + r < 226
