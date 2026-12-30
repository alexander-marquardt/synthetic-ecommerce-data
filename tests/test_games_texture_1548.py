"""Games, puzzles, play sets and gift cards are drawn lit, shaded and in their own materials
(gen#1548, slice 2).

The board game, the jigsaw, the role play toy, the card game and the gift card were flat line
drawings. A boxed game now shows its box's lit top and dark side, a board its thickness, a jigsaw
the raised edge of every piece, and a gift card its satin ribbon. The sweep that called them flat
(``scripts/picture_fill_1129.py``) holds them here to a highlight, a shadow and half of the product
area, for every kind and every SKU they are sold in.

The drawings are ``kit_toys_games``, ``kit_toys_role_play``, ``kit_toys_play`` and
``kit_toy_word_decoys``, lit by ``kit_toy_light``.
"""

from __future__ import annotations

import collections
import functools
import re
import sys
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import image_release, kit, kit_toys_games, scale
from synthetic_ecommerce_data.domains.retail.kit import _shade

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import picture_fill_1129 as pf  # noqa: E402

FLOOR = 0.5
_KINDS = {"family", "party", "strategy"}
#: The looks each shape is sold in: a game's or a play set's kind, a jigsaw's picture.
#: A floor: a look the catalogue adds later needs no edit here, and is measured all the same.
SOLD = {
    "board_game": {*_KINDS, "card", *(f"{k} board game" for k in _KINDS)},
    "card_game": {"party", *(f"{k} card game" for k in _KINDS)},
    "jigsaw": {"seaside", "dinosaurs", "space", "maps", "landscapes",
               "dinosaur", "world map", "landscape"},
    "role_play": {"kitchen", "tool_bench", "doctor", "shop_till", "tea_set"},
    "gift_card": {""},
}  # fmt: skip


@functools.cache
def _records() -> dict[str, list[dict]]:
    out = collections.defaultdict(list)
    for rec in scale.templates():
        out[rec["drawing"]["shape"]].append(rec)
    return out


def _svg(rec: dict, sku: dict) -> str:
    out = image_release.render(rec, sku, styled=False)
    return out.decode() if isinstance(out, bytes) else out


@pytest.mark.parametrize("shape", SOLD)
def test_every_kind_and_sku_is_lit_shaded_and_fills_half_the_product_area(shape: str) -> None:
    seen, read, short = set(), {}, []
    assert _records()[shape], f"_records()[shape]: the catalogue sells {shape}"
    for rec in _records()[shape]:
        params = rec["drawing"].get("params") or {}
        seen.add(params.get("theme" if shape == "jigsaw" else "kind", ""))
        assert rec["skus"], "rec['skus']: a template is sold in at least one SKU"
        for sku in rec["skus"]:
            svg = _svg(rec, sku)
            if svg not in read:
                read[svg] = pf.measure(svg, pf.TURN_AREA)
            got = read[svg]
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert SOLD[shape] <= seen
    assert short == []


def _drawn(shape: str, base: str = "#2f6b45", **params: str) -> str:
    return kit.render(shape, kit.Fill("solid", base), params=params)


def _count(svg: str, cls: str) -> int:
    return len(re.findall(f'class="{cls}"', svg))


BOXED = [("board_game", "party"), ("board_game", "card"), ("card_game", "family")]


@pytest.mark.parametrize("shape, kind", BOXED)
def test_a_boxed_game_shows_its_boxs_lit_top_and_dark_side(shape: str, kind: str) -> None:
    svg = _drawn(shape, kind=kind)
    assert _count(svg, "box-top") == _count(svg, "box-side") == 1


@pytest.mark.parametrize(
    "shape, kind, cards", [("board_game", "card", 5), ("card_game", "party", 3)]
)
def test_each_card_of_a_fan_throws_a_shadow_on_the_one_behind(
    shape: str, kind: str, cards: int
) -> None:
    fan = re.findall(r'<g class="card".*?class="cast"', _drawn(shape, kind=kind))
    assert len(fan) == cards


@pytest.mark.parametrize("pieces, cuts", [("24", 8), ("500", 43)])
def test_every_cut_of_a_jigsaw_has_a_lit_edge(pieces: str, cuts: int) -> None:
    svg = _drawn("jigsaw", pieces=pieces)
    assert _count(svg, "cut-h") + _count(svg, "cut-v") == _count(svg, "cut-light") == cuts


@pytest.mark.parametrize("pieces, knobbed", [("24", True), ("500", False)])
def test_a_jigsaws_cuts_are_knobbed_until_the_pieces_are_too_small(
    pieces: str, knobbed: bool
) -> None:
    cuts = re.findall(r'<path class="cut-[hv]" d="([^"]+)"', _drawn("jigsaw", pieces=pieces))
    assert cuts
    assert all(("C" in d) is knobbed for d in cuts)
    assert all(d.count("M") == 1 for d in cuts)


def test_a_24_piece_jigsaw_is_cut_into_4_rows_of_6() -> None:
    svg = _drawn("jigsaw", pieces="24")
    assert (_count(svg, "cut-h"), _count(svg, "cut-v")) == (3, 5)


def test_each_jigsaw_theme_has_its_own_picture() -> None:
    fill = kit.Fill("solid", "#2f6b45")
    themes = ("space", "maps", "seaside", "dinosaurs", "landscapes")
    drawn = {"".join(kit_toys_games._jig_picture(t, 0, 0, 300, 240, fill)) for t in themes}
    assert len(drawn) == len(themes)


def test_the_dinosaurs_jigsaw_shows_a_volcano_not_the_snowy_peaks() -> None:
    fill = kit.Fill("solid", "#2f6b45")
    picture = "".join(kit_toys_games._jig_picture("dinosaurs", 0, 0, 300, 240, fill))
    assert "#8a6a5a" in picture and "#7d8a99" not in picture


def test_a_shop_till_has_one_column_of_colored_keys() -> None:
    white = _shade("#ffffff", 0.04)
    assert _drawn("role_play", kind="shop_till").count(f'fill="{white}"') == 16


def test_every_gradient_of_a_drawing_has_its_stops() -> None:
    gradients = re.findall(r"<(?:linear|radial)Gradient [^>]*>(.*?)</", _drawn("gift_card"))
    assert gradients
    assert all(g.startswith("<stop ") for g in gradients)


@pytest.mark.parametrize("kind", sorted(_KINDS))
def test_a_themed_board_games_name_stands_clear_of_the_brand_plate(kind: str) -> None:
    """The plate covers the foot of the picture from y = 366; the name was half behind it."""
    svg = _drawn("board_game", kind=kind, theme="pirate island")
    at = re.search(r'<text[^>]* y="([\d.]+)"[^>]*>Pirate Island<', svg)
    assert at and float(at[1]) < 330


@pytest.mark.parametrize("counts, pieces", [("1,4,4,1", 10), ("1,2,2,0", 5)])
def test_every_piece_of_a_tea_set_is_lit(counts: str, pieces: int) -> None:
    svg = _drawn("role_play", kind="tea_set", counts=counts)
    assert _count(svg, "piece") == pieces
    parts = svg.split('<g class="piece">')[1:]
    assert parts, "parts: a tea set is drawn in pieces"
    assert all('class="light"' in part for part in parts)


def test_a_gift_card_is_tied_with_a_lit_ribbon_and_a_bow() -> None:
    svg = _drawn("gift_card")
    assert _count(svg, "ribbon") == 2
    assert _count(svg, "bow") == 1


@pytest.mark.parametrize("shape", SOLD)
@pytest.mark.parametrize("base", ["#2f6b45", "#f4f1ea", "#26262a"])
def test_a_drawing_paints_the_products_own_color_and_holds_each_gradient_once(
    shape: str, base: str
) -> None:
    svg = _drawn(shape, base)
    assert f'fill="{base}"' in svg
    ids = re.findall(r'<(?:linear|radial)Gradient id="([^"]+)"', svg)
    assert "toy-sheen" in ids
    assert len(ids) == len(set(ids))


def test_a_party_games_mouth_takes_the_products_solid_color() -> None:
    mouth = re.search(r"<path[^>]*M112,[^>]*>", _drawn("board_game", kind="party"))
    assert mouth and 'fill="#2f6b45"' in mouth[0]


@pytest.mark.parametrize("theme, pips", [("", 1), ("pirate island", 0)])
def test_only_an_unnamed_card_game_box_carries_the_kinds_pip(theme: str, pips: int) -> None:
    svg = _drawn("card_game", kind="party", theme=theme)
    assert svg.count('transform="translate(135 125) scale(.72)"') == pips
