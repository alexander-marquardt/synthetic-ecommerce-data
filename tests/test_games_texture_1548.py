"""Games, puzzles, play sets and gift cards are drawn lit, shaded and in their own materials
(gen#1548, slice 2).

The board game, the jigsaw, the role play toy, the card game and the gift card were flat line
drawings. A boxed game now shows its box's lit top and dark side, a board its thickness, a jigsaw
the raised edge of every piece, and a gift card its satin ribbon. The sweep that called them flat
(``scripts/picture_fill_1129.py``) holds them here to a highlight, a shadow and half of the product
area, for every kind and every SKU they are sold in.
"""

from __future__ import annotations

import collections
import functools
import re
import sys
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import image_release, kit, scale

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import picture_fill_1129 as pf  # noqa: E402

FLOOR = 0.5
_KINDS = {"family", "party", "strategy"}
#: The looks each shape is sold in: a game's or a play set's kind, a jigsaw's picture.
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
    for rec in _records()[shape]:
        params = rec["drawing"].get("params") or {}
        seen.add(params.get("theme" if shape == "jigsaw" else "kind", ""))
        for sku in rec["skus"]:
            svg = _svg(rec, sku)
            if svg not in read:
                read[svg] = pf.measure(svg, pf.TURN_AREA)
            got = read[svg]
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert seen == SOLD[shape]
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
