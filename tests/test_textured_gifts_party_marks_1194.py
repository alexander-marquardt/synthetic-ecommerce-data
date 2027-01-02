"""What each param of the gifts, party goods and stickers draws (gen#1194): its own mark, and no
other value's. ``tests/test_textured_gifts_party_1194.py`` measures the pictures themselves."""

from __future__ import annotations

import re

import pytest

from synthetic_ecommerce_data.domains.retail import (
    film_emblems,
    kit,
    kit_textured_party,
    kit_textured_presents,
)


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

    assert flags[-swag] == "#2f6db5", "the top swag, drawn last, opens in the bunting's own color"
    assert svg.count('transform="translate(4 6)"') == swag * 3, "a shadow on each swag behind"


#: (shape, params) -> param -> value -> a mark only that value's drawing has.
MARKS = [
    ("gift_mug", {}, "design", {
        "slogan": 'rx="8"', "initial": ">A</text>", "pattern": 'ry="12.0"'}),
    ("greeting_card", {}, "occasion", {
        "anniversary": "#e8607a", "thank_you": "#4d7a3a", "wedding": "#dff0f7",
        "new_baby": "M128,176", "christmas": "#3f7d4a", "birthday": "#7fb4d8"}),
    ("money_box", {"form": "house"}, "material", {
        "wood": kit_textured_presents.WOOD, "tin": "#d9dde3", "ceramic": 'stroke-width="11"'}),
    ("money_box", {"form": "rocket"}, "material", {
        "wood": kit_textured_presents.WOOD, "tin": 'rx="3.4"', "ceramic": 'stroke-width="11"'}),
    ("gift_hamper", {}, "contents", {
        "bath_body": "#f2b8c6", "candle_diffuser": "#f6b73c", "sock_slipper": "#c99a6a"}),
    ("balloon", {}, "style", {
        "foil": kit_textured_party.SILVER, "confetti": kit_textured_party.CLEAR}),
    ("balloon", {}, "finish", {"matte": 'stroke-opacity="0.12"', "pearl": 'stroke-width="26"'}),
    ("bunting", {}, "material", {
        "fabric": 'stroke-dasharray="5 3"', "felt": 'stroke-width="4"',
        "paper": 'fill-opacity="0.2"'}),
]  # fmt: skip


@pytest.mark.parametrize(("shape", "params", "param", "marks"), MARKS, ids=lambda v: str(v)[:20])
def test_each_value_draws_its_own_mark_and_no_other(shape, params, param, marks):
    assert len(marks) >= 2, (shape, param)
    for value in marks:
        svg = _draw(shape, **params, **{param: value})
        assert [v for v, mark in marks.items() if mark in svg] == [value]


def test_a_slogan_in_words_replaces_the_bars():
    assert 'rx="8"' not in _draw("gift_mug", design="slogan", slogan="New Dad")


def test_a_glazed_pigs_light_follows_its_round_back():
    assert "M72.52,148 " in _draw("money_box", form="pig", material="ceramic")


def test_a_wooden_houses_roof_cap_and_door_are_bare_wood():
    bare = f'fill="{kit_textured_presents.WOOD}"'
    assert _draw("money_box", form="house", material="wood").count(bare) == 3


def test_a_star_points_up():
    assert kit_textured_presents._star(0, 0, 10).startswith("M0.0,-10.0 L")


def test_confetti_is_a_third_in_the_tint_and_larger_toward_the_foot():
    svg = _draw("balloon", "#2f6db5", style="confetti", finish="clear")
    dots = re.findall(
        r'<ellipse cx="[\d.]+" cy="([\d.]+)" rx="([\d.]+)" ry="[\d.]+" fill="(#\w+)"'
        r' stroke="[^"]+" stroke-width="1"',
        svg,
    )
    assert len(dots) == kit_textured_party.CONFETTI
    assert sum(color == "#2f6db5" for *_, color in dots) == 30
    low = [float(rx) for y, rx, _ in dots if float(y) > 180]
    high = [float(rx) for y, rx, _ in dots if float(y) <= 180]
    assert min(low) == 7.5 and min(high) == 5.5


@pytest.mark.parametrize(("flag", "curve"), [("pennant", ""), ("square", "Q"), ("scalloped", "C")])
def test_a_flag_is_cut_to_its_shape(flag, curve):
    outline = kit_textured_party._flag(100, 160, 22, flag)
    assert re.sub("[^QC]", "", outline) == curve
    weave = max(
        re.findall(r'd="(M[^"]+)"', _draw("bunting", flag=flag, material="fabric")),
        key=lambda d: d.count("M"),
    )
    xs = [float(x) for x in re.findall(r"[ML]([\d.]+),", weave)]
    assert len(xs) > 4
    first, last = xs[1] - xs[0], xs[-1] - xs[-2]
    assert (last < first * 0.5) is (flag == "pennant"), "the weave runs from edge to edge"


def test_an_emblem_sits_on_the_largest_sticker_and_between_a_covers_hinge_and_elastic():
    x, y, r = film_emblems.PLACES["sticker_sheet"]
    assert (x, y) == (146, 116) and r >= 54
    assert kit_textured_party._circle(146, 116, 54) in _draw("sticker_sheet")
    x, _, r = film_emblems.PLACES["notebook"]
    assert x - r > 72 and x + r < 226
