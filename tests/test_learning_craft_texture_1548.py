"""Learning toys and craft kits are drawn lit, shaded and large (gen#1548, slice 3).

The learning toy (an activity cube, a shape sorter, a learning tablet and a counting abacus), the
craft tub (beads, mosaic tiles, gems and pom-poms) and the craft kit (painting, beads, slime,
knitting and coloring) were flat line drawings, and four of their kinds filled under half of the
product area. Every SKU of the built templates is drawn here and read with the sweep that called
them flat (``picture_fill_1129.measure``): a highlight, a shadow and at least half of the product
area, and nothing painted past it. A kit sells at one pack, and its piece counts share one picture,
so each SKU is each pack sold.
"""

from __future__ import annotations

import collections
import functools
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
    kit_craft_kits,
    kit_learning_toys,
    kit_toys_craft,
    kit_toys_learning,
    scale,
    sheet_extent,
)

FLOOR = 0.50
#: The kinds each shape is sold in. A floor: a kind the catalog adds later is measured all the same.
SOLD = {
    "learning_toy": {"activity cube", "shape sorter", "learning tablet", "counting abacus"},
    "craft_tub": {"bead kit", "mosaic kit", "gem art kit", "pom-pom kit"},
    "craft_kit": {"painting", "bead", "slime", "knitting", "coloring"},
}
KINDS = [(shape, kind) for shape in SOLD for kind in sorted(SOLD[shape])]


@functools.cache
def _pictures() -> dict[tuple[str, str], dict[str, str]]:
    """Each picture of each (shape, kind) on the plain sheet, and one SKU that is sold with it."""
    out: dict[tuple[str, str], dict[str, str]] = collections.defaultdict(dict)
    for rec in scale.templates():
        if rec["drawing"]["shape"] not in SOLD:
            continue
        for sku in rec["skus"]:
            drawing = export.drawing_spec(rec, sku)["drawing"]
            svg = image_release.render(rec, sku, styled=False).decode()
            kind = (drawing.get("params") or {}).get("kind", "")
            out[drawing["shape"], kind][svg] = sku["sku"]
    return out


def test_every_kind_sold_is_held() -> None:
    assert set(KINDS) <= set(_pictures())


@pytest.mark.parametrize("shape, kind", KINDS)
def test_every_sku_is_lit_shaded_and_fills_half_the_product_area(shape: str, kind: str) -> None:
    pictures = _pictures()[shape, kind]
    assert pictures, f"the catalog sells no {kind} drawn by {shape}"
    short = []
    for svg, sku in pictures.items():
        got = pf.measure(svg, pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((sku, got))
    assert short == []


def _drawn(shape: str, base: str = "#2f6b45", **params: str) -> str:
    return kit.render(shape, kit.Fill("solid", base), params=params)


def _count(svg: str, cls: str) -> int:
    return svg.count(f'class="{cls}"')


@pytest.mark.parametrize("shape, kind", KINDS)
def test_the_product_stays_inside_the_product_area(shape: str, kind: str) -> None:
    """All but the soft ground shadow, which may run past it."""
    left, top, right, bottom = pf.TURN_AREA
    svg = _drawn(shape, kind=kind)
    sheet = r'<rect (?:width="400"|x="6" y="6" width="388")[^>]*/>'
    shadows = r'<ellipse class="(?:ground"|light"[^>]*toy-spot)[^>]*/>'
    box = sheet_extent.reach(re.sub(f"{sheet}|{shadows}", "", svg))
    assert box
    assert box[0] >= left and box[1] >= top and box[2] <= right and box[3] <= bottom, box


@pytest.mark.parametrize("shape, kind", KINDS)
@pytest.mark.parametrize("base", ["#2f6b45", "#f4f1ea", "#26262a"])
def test_a_drawing_paints_the_products_own_color_and_holds_each_gradient_once(
    shape: str, kind: str, base: str
) -> None:
    svg = _drawn(shape, base, kind=kind)
    assert f'fill="{base}"' in svg
    ids = re.findall(r'<(?:linear|radial)Gradient id="([^"]+)"', svg)
    assert "toy-sheen" in ids
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("shape, kind", [k for k in KINDS if k[0] != "craft_kit"])
def test_the_theme_is_printed_once_on_a_plate(shape: str, kind: str) -> None:
    words = re.findall(r"<text[^>]*>([^<]*)</text>", _drawn(shape, kind=kind, theme="sea buddies"))
    assert words == ["Sea Buddies"]
    assert "<text" not in _drawn(shape, kind=kind)


def test_each_kind_has_a_drawing_of_its_own() -> None:
    drawn = {_drawn(shape, kind=kind) for shape, kind in KINDS}
    assert len(drawn) == len(KINDS)
    assert _drawn("craft_tub", kind="bead kit") == _drawn("craft_tub", kind="bead")


def test_an_abacus_has_ten_beads_a_rod_counted_off_to_the_left() -> None:
    svg = _drawn("learning_toy", kind="counting abacus")
    found = re.findall(r'<g class="bead"><ellipse cx="([\d.]+)" cy="([\d.]+)"', svg)
    rods = collections.defaultdict(list)
    for x, y in found:
        rods[y].append(float(x))
    counted = []
    assert rods, "an abacus draws its beads on rods"
    for xs in rods.values():
        gaps = [b - a for a, b in zip(xs, xs[1:], strict=False)]
        assert len(xs) == 10 and min(gaps) > 20
        counted.append(gaps.index(max(gaps)) + 1)
    assert tuple(counted) == kit_learning_toys.COUNTED


def test_a_shape_sorter_has_a_hole_for_each_loose_block() -> None:
    svg = _drawn("learning_toy", kind="shape sorter")
    assert (_count(svg, "hole"), _count(svg, "block")) == (7, 4)
    outline = kit_learning_toys._outline
    curved = ["C" in outline(form, 0, 0, 9) for form in ("circle", "square", "hexagon")]
    assert curved == [True, False, False]
    corners = [outline(form, 0, 0, 9).count(",") for form in ("triangle", "square", "hexagon")]
    assert corners == [3, 4, 6]


def test_a_tablets_keys_are_four_letters_and_a_star() -> None:
    svg = _drawn("learning_toy", kind="learning tablet")
    assert _count(svg, "letter") == 1 + len(kit_learning_toys.LETTERS) == 5


@pytest.mark.parametrize("base", kit_learning_toys.MIX)
def test_no_bright_part_takes_the_toys_own_color(base: str) -> None:
    """A red gear on a red cube could not be told from it."""
    colors = kit_learning_toys._colors(kit.Fill("solid", base.upper()))
    assert colors == [c for c in kit_learning_toys.MIX if c != base]


def test_a_gear_has_nine_teeth() -> None:
    d = re.search(r'd="M([^"]+) Z"', kit_learning_toys._gear(0, 0, 100, "#123456")[0])
    assert d
    reach = [abs(complex(*map(float, p.split(",")))) > 90 for p in d[1].split(" L")]
    assert len(reach) == 36 and sum(reach) == 18
    assert reach[:5] == [True, True, False, False, True]


@pytest.mark.parametrize("kind", sorted(SOLD["craft_tub"]))
def test_each_tray_of_a_craft_tub_is_heaped_with_its_pieces(kind: str) -> None:
    svg = _drawn("craft_tub", kind=kind)
    assert _count(svg, "heaped") == 4 * 14


def test_a_pom_pom_has_a_ragged_edge() -> None:
    d = re.search(r'd="M([^"]+) Z"', kit_craft_kits._pom(0, 0, 100, "#123456")[0])
    assert d
    reach = [abs(complex(*map(float, p.split(",")))) for p in d[1].split(" L")]
    assert [r > 100 for r in reach[:4]] == [False, True, False, True]


#: A kind, the counts its record states, and the pieces they come to; the second of each kind is
#: the kit drawn when the record states none.
COUNTS = [
    ("painting", "6,2,1", 9), ("painting", "", 15), ("painting", "7,0,0", 7),
    ("bead", "4,2,1", 7), ("bead", "", 13),
    ("slime", "3,1,0", 4), ("slime", "", 10),
    ("knitting", "2,1", 3), ("knitting", "", 6),
    ("coloring", "12", 12), ("coloring", "", 26),
    ("glass", "", 26),
]  # fmt: skip
USUAL = [
    ("painting", "12,2,1"),
    ("bead", "8,4,1"),
    ("slime", "6,3,1"),
    ("knitting", "2,3,1"),
    ("coloring", "24,1,1"),
]


@pytest.mark.parametrize("kind, counts, pieces", COUNTS)
def test_a_craft_kit_draws_each_piece_it_counts_and_lights_it(
    kind: str, counts: str, pieces: int
) -> None:
    svg = _drawn("craft_kit", kind=kind, counts=counts)
    parts = svg.split('<g class="piece">')[1:]
    assert len(parts) == pieces
    assert all('class="light"' in part or "stroke-opacity" in part for part in parts)


@pytest.mark.parametrize("kind, counts", USUAL)
def test_a_kit_that_states_no_counts_is_drawn_with_its_usual_ones(kind: str, counts: str) -> None:
    assert _drawn("craft_kit", kind=kind) == _drawn("craft_kit", kind=kind, counts=counts)


@pytest.mark.parametrize("pans, rows", [(6, 1), (7, 2), (12, 2)])
def test_a_paint_tin_holds_up_to_six_pans_in_one_row(pans: int, rows: int) -> None:
    fill = kit.Fill("solid", "#2f6b45")
    tin = kit_craft_kits.painting("#2f6b45", fill, pans, 0, 0)
    pieces = [part for part in tin if part.startswith('<g class="piece">')]
    tops = {re.findall(r' y="([\d.]+)"', part)[0] for part in pieces}
    assert (len(pieces), len(tops)) == (pans, rows)


def test_yarn_and_needles_differ_from_ball_to_ball() -> None:
    fill = kit.Fill("solid", "#b9a3d0")
    parts = kit_craft_kits.knitting("#b9a3d0", fill, 2, 3, 0)
    assert len(set(parts)) == 5
    assert kit._tint("#b9a3d0", 0.1) in parts[0]
    striped = kit_craft_kits.knitting("url(#p)", kit.Fill("stripe", "#b9a3d0", "#ffffff"), 0, 1, 0)
    assert kit_craft_kits.RAINBOW[0] in striped[0]
    left, right = (re.findall(r'd="M(\d+)', part)[0] for part in parts[3:])
    assert int(left) < int(right)


def test_a_craft_kit_stands_on_its_ground_shadow_with_its_range_badge_inside_the_area() -> None:
    fill = kit.Fill("solid", "#2f6b45")
    parts = kit_toys_craft.craft_kit("#2f6b45", fill, None, "painting", "", "bird")
    assert parts[1] == kit_toys_craft._shadow(200, 354, 170)
    assert 'cx="338.0" cy="62.0"' in parts[-1]
    assert _count("".join(parts), "character") == 1


@pytest.mark.parametrize("draw, foot", [(kit_toys_learning.learning_toy, 352),
                                        (kit_toys_learning.craft_tub, 354)])  # fmt: skip
def test_a_learning_toy_and_a_craft_tub_stand_on_their_ground_shadow(draw, foot: int) -> None:
    parts = draw("#2f6b45", kit.Fill("solid", "#2f6b45"), None)
    assert parts and parts[0] == kit_toys_learning._shadow(200, foot, 170)
