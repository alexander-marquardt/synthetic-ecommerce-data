"""Large appliances are drawn as lit, shaded products, not flat outlines (gen#1549, slice 1).

Every SKU of every built template that draws a fridge, a freezer or a dishwasher is rendered on
the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): it is textured,
with a highlight and a shadow, and fills half the product area. The sweep reads a drawing as a
whole, so the parts that make it look real are held by their own class in the drawing.
"""

from __future__ import annotations

import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    appliance_finish,
    image_release,
    kit,
    kit_large_appliances,
    scale,
)

#: The shape each type of the slice draws, and the type.
TYPES = {"fridge": "Fridge & Freezer", "dishwasher": "Dishwasher"}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = 200
FLOOR = 0.50
#: (shape, kind) -> the doors, lids and drawer fronts it opens by. Each has one handle, but the
#: integrated dishwasher, whose cabinet door opens it.
FRONTS = {
    ("fridge", "fridge_freezer_7030"): 2,
    ("fridge", "fridge_freezer_5050"): 2,
    ("fridge", "side_by_side"): 2,
    ("fridge", "under_counter"): 1,
    ("fridge", "larder"): 1,
    ("fridge", "chest"): 1,
    ("fridge", "upright_freezer"): 5,
    ("fridge", "integrated"): 1,
    ("dishwasher", "full"): 1,
    ("dishwasher", "slim"): 1,
    ("dishwasher", "integrated"): 1,
    ("dishwasher", "tabletop"): 1,
}
DRAW = {"fridge": kit_large_appliances.fridge, "dishwasher": kit_large_appliances.dishwasher}
STEEL, WHITE, BLACK, RED = "#c3c8cc", "#f4f1ea", "#2d2d33", "#c0392b"


@functools.cache
def _templates() -> list[dict]:
    return list(scale.templates())


def _drawn(shape: str, kind: str, color: str = WHITE) -> str:
    fill = kit.Fill("solid", color, color)
    return "".join(kit._drawn(DRAW[shape], color, fill, None, {"kind": kind}))


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_is_textured_and_fills_half_the_product_area(shape: str) -> None:
    short, kinds, checked = [], set(), 0
    # NON-EMPTY-BY: checked >= FEWEST below fails when no template or SKU was read
    for rec in _templates():
        if rec["drawing"]["shape"] != shape or rec["product_type"] != TYPES[shape]:
            continue
        # NON-EMPTY-BY: checked >= FEWEST below fails when no template or SKU was read
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            kinds.add(image_release.colorway_drawing(rec, sku)["params"]["kind"])
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST, (shape, checked)
    assert kinds == {k for s, k in FRONTS if s == shape}
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


@pytest.mark.parametrize(("shape", "kind"), FRONTS)
def test_each_form_shows_its_own_doors_or_drawers(shape: str, kind: str) -> None:
    assert _drawn(shape, kind).count('class="front"') == FRONTS[shape, kind]


@pytest.mark.parametrize(("shape", "kind"), FRONTS)
def test_every_front_has_a_handle_but_the_integrated_dishwashers(shape: str, kind: str) -> None:
    hidden = (shape, kind) == ("dishwasher", "integrated")
    handles = 0 if hidden else FRONTS[shape, kind]
    assert _drawn(shape, kind).count('class="handle"') == handles


@pytest.mark.parametrize(("shape", "kind"), FRONTS)
def test_only_a_steel_finish_is_brushed(shape: str, kind: str) -> None:
    brushed = {c for c in (STEEL, WHITE, BLACK, RED) if 'class="brushed"' in _drawn(shape, kind, c)}
    assert brushed == {STEEL}


@pytest.mark.parametrize(("shape", "kind"), FRONTS)
def test_every_gradient_a_drawing_paints_with_is_defined_in_it(shape: str, kind: str) -> None:
    svg = _drawn(shape, kind)
    used = set(re.findall(r"url\(#([^)]+)\)", svg))
    assert used
    assert used <= set(re.findall(r'<linearGradient id="([^"]+)"', svg))


@pytest.mark.parametrize(
    ("color", "steel"),
    [(STEEL, True), (WHITE, False), (BLACK, False), (RED, False), ("#808080", True)],
)
def test_a_middling_grey_is_steel(color: str, steel: bool) -> None:
    assert appliance_finish.is_steel(kit.Fill("solid", color, color)) is steel


def _fronts(shape: str, kind: str) -> list[tuple[float, float]]:
    """The width and height of each front, in the order drawn."""
    size = r'class="front"[^>]* width="([\d.]+)" height="([\d.]+)"'
    return [(float(w), float(h)) for w, h in re.findall(size, _drawn(shape, kind))]


def test_a_slimline_dishwasher_is_narrower_than_a_full_size_one() -> None:
    (full,), (slim,) = _fronts("dishwasher", "full"), _fronts("dishwasher", "slim")
    assert slim[0] < 0.85 * full[0]
    assert slim[1] == full[1]


def test_a_table_top_dishwasher_is_shorter_than_a_full_size_one() -> None:
    (full,), (small,) = _fronts("dishwasher", "full"), _fronts("dishwasher", "tabletop")
    assert small[1] < 0.85 * full[1]


@pytest.mark.parametrize(
    ("kind", "share"), [("fridge_freezer_7030", 0.7), ("fridge_freezer_5050", 0.5)]
)
def test_a_fridge_freezer_is_split_as_its_name_says(kind: str, share: float) -> None:
    (_, fridge), (_, freezer) = _fronts("fridge", kind)
    assert fridge / (fridge + freezer) == pytest.approx(share, abs=0.01)


def test_only_an_under_counter_fridge_and_a_table_top_dishwasher_have_a_worktop() -> None:
    wood = {k for k in FRONTS if kit_large_appliances.WOOD_TOP in _drawn(*k)}
    assert wood == {("fridge", "under_counter"), ("dishwasher", "tabletop")}


def test_an_under_counter_fridge_is_shorter_than_a_larder_fridge() -> None:
    (under,), (larder,) = _fronts("fridge", "under_counter"), _fronts("fridge", "larder")
    assert under[1] < 0.95 * larder[1]


def test_a_dishwasher_shows_its_own_top_unless_a_cabinet_hides_it() -> None:
    topped = {k for s, k in FRONTS if s == "dishwasher" and 'class="top"' in _drawn(s, k)}
    assert topped == {"full", "slim", "tabletop"}


def test_a_bar_is_lit_across_its_thickness_and_a_pane_from_its_top() -> None:
    across = {
        name: (x2, y2) == ("1", "0")
        for name, x2, y2 in re.findall(
            r'id="la-(\w+)" x1="0" y1="0" x2="(\d)" y2="(\d)"', appliance_finish.LIGHT
        )
    }
    assert across == {"sheen": True, "post": True, "fall": False, "rail": False, "glass": False}
