"""Large appliances are drawn as lit, shaded products, not flat outlines (gen#1549).

Every SKU of every built template that draws a fridge, a freezer, a dishwasher (slice 1), a range
cooker, a built-in oven or a hob (slice 2) is rendered on the plain sheet and measured with
#1129's sweep (``picture_fill_1129.measure``): it is textured, with a highlight and a shadow, and
fills half the product area. The sweep reads a drawing as a whole, so the parts that make it look
real are held by their own class in the drawing.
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
    kit_cooking,
    kit_large_appliances,
    scale,
)

#: The shape each type of the slice draws, and the type.
TYPES = {
    "fridge": "Fridge & Freezer",
    "dishwasher": "Dishwasher",
    "range_cooker": "Range Cooker",
    "built_in_oven": "Built-in Oven",
    "hob": "Hob",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {"fridge": 200, "dishwasher": 200, "range_cooker": 100, "built_in_oven": 100, "hob": 80}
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
    ("range_cooker", "dual_fuel"): 3,
    ("range_cooker", "induction"): 3,
    ("built_in_oven", "single"): 1,
    ("built_in_oven", "double"): 2,
}
#: A hob lies in a worktop and has no front.
HOBS = ("induction", "ceramic", "gas")
FORMS = [*FRONTS, *(("hob", kind) for kind in HOBS)]
DRAW = {
    "fridge": kit_large_appliances.fridge,
    "dishwasher": kit_large_appliances.dishwasher,
    "range_cooker": kit_cooking.range_cooker,
    "built_in_oven": kit_cooking.built_in_oven,
    "hob": kit_cooking.hob,
}
STEEL, WHITE, BLACK, RED = "#c3c8cc", "#f4f1ea", "#2d2d33", "#c0392b"


@functools.cache
def _templates() -> list[dict]:
    return list(scale.templates())


def _drawn(shape: str, kind: str, color: str = WHITE, **params: str) -> str:
    fill = kit.Fill("solid", color, color)
    return "".join(kit._drawn(DRAW[shape], color, fill, None, {"kind": kind, **params}))


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_is_textured_and_fills_half_the_product_area(shape: str) -> None:
    short, kinds, checked = [], set(), 0
    # NON-EMPTY-BY: checked >= FEWEST[shape] below fails when no template or SKU was read
    for rec in _templates():
        if rec["drawing"]["shape"] != shape or rec["product_type"] != TYPES[shape]:
            continue
        # NON-EMPTY-BY: checked >= FEWEST[shape] below fails when no template or SKU was read
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            kinds.add(image_release.colorway_drawing(rec, sku)["params"]["kind"])
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST[shape], (shape, checked)
    assert kinds == {k for s, k in FORMS if s == shape}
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


@pytest.mark.parametrize(("shape", "kind"), FORMS)
def test_every_gradient_a_drawing_paints_with_is_defined_in_it(shape: str, kind: str) -> None:
    svg = _drawn(shape, kind)
    used = set(re.findall(r"url\(#([^)]+)\)", svg))
    assert used
    assert used <= set(re.findall(r'<(?:linear|radial)Gradient id="([^"]+)"', svg))


def test_a_gas_hob_is_brushed_in_steel_and_a_glass_one_is_black_in_every_finish() -> None:
    drawn = {kind: {c: _drawn("hob", kind, c) for c in (STEEL, WHITE, BLACK)} for kind in HOBS}
    assert {c for c, svg in drawn["gas"].items() if 'class="brushed"' in svg} == {STEEL}
    assert len(set(drawn["gas"].values())) == 3
    assert [len(set(drawn[kind].values())) for kind in ("induction", "ceramic")] == [1, 1]


@pytest.mark.parametrize("zones", ["3", "4", "5"])
@pytest.mark.parametrize("kind", HOBS)
def test_a_hob_shows_as_many_zones_as_it_has_and_a_gas_one_a_knob_for_each(
    kind: str, zones: str
) -> None:
    svg = _drawn("hob", kind, zones=zones)
    gas = kind == "gas"
    assert svg.count('class="burner"') == (int(zones) if gas else 0)
    assert svg.count('class="zone"') == (0 if gas else int(zones))
    assert svg.count('class="knob"') == (int(zones) if gas else 0)


@pytest.mark.parametrize("ovens", ["1", "2", "3"])
def test_a_range_cooker_has_a_door_for_each_oven_and_a_drawer(ovens: str) -> None:
    svg = _drawn("range_cooker", "dual_fuel", ovens=ovens)
    assert svg.count('class="window"') == int(ovens)
    assert svg.count('class="front"') == int(ovens) + 1


def test_a_dual_fuel_range_has_burners_and_knobs_and_an_induction_one_neither() -> None:
    gas, flat = _drawn("range_cooker", "dual_fuel"), _drawn("range_cooker", "induction")
    assert (gas.count('class="burner"'), gas.count('class="knob"')) == (4, 6)
    assert (flat.count('class="burner"'), flat.count('class="knob"')) == (0, 0)
    assert flat.count('class="zone"') == 4


@pytest.mark.parametrize(
    ("shape", "kind", "widths"),
    [
        ("range_cooker", "dual_fuel", ("90", "100", "110")),
        ("hob", "gas", ("60", "75", "90")),
        ("hob", "induction", ("60", "75", "90")),
    ],
)
def test_a_wider_cooking_appliance_is_drawn_wider(
    shape: str, kind: str, widths: tuple[str, ...]
) -> None:
    bodies = [
        re.findall(r'class="body"[^>]* width="([\d.]+)"', _drawn(shape, kind, width=w))
        for w in widths
    ]
    assert [len(found) for found in bodies] == [1, 1, 1]
    drawn = [float(found[0]) for found in bodies]
    assert drawn == sorted(set(drawn))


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
    cold = [(s, k) for s, k in FRONTS if s in ("fridge", "dishwasher")]
    wood = {k for k in cold if kit_large_appliances.WOOD_TOP in _drawn(*k)}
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


def _zone_outlines(svg: str) -> list[tuple[float, float]]:
    """The centre of each cooking zone, in the order drawn."""
    found = re.findall(r'class="zone" cx="([\d.]+)" cy="([\d.]+)"', svg)
    return [(float(cx), float(cy)) for cx, cy in found]


def test_only_a_ceramic_zone_glows() -> None:
    glowing = {
        (shape, kind)
        for shape, kind in [*(("hob", k) for k in HOBS), ("range_cooker", "induction")]
        if "url(#cook-heat)" in _drawn(shape, kind)
    }
    assert glowing == {("hob", "ceramic")}


def test_an_induction_ranges_outer_zones_lie_nearer_its_front_than_its_inner_ones() -> None:
    zones = sorted(_zone_outlines(_drawn("range_cooker", "induction")))
    left, inner_left, inner_right, right = [cy for _, cy in zones]
    assert left == right > inner_left == inner_right


def test_only_a_single_ovens_housing_has_a_cupboard_handle_and_a_drawer_handle() -> None:
    handles = {k: _drawn("built_in_oven", k).count("url(#wood-bar)") for k in ("single", "double")}
    assert handles == {"single": 2, "double": 0}


@pytest.mark.parametrize("zones", ["3", "4", "5"])
def test_a_pan_supports_fingers_stay_inside_its_frame_and_reach_every_burner(zones: str) -> None:
    svg = _drawn("hob", "gas", zones=zones)
    supports = re.findall(rf'd="([^"]+)"[^>]*stroke="{kit_cooking.IRON}"', svg)
    assert supports
    reached = set()
    for d in supports:
        xs = [float(x) for x in re.findall(r"[ML]([\d.]+),", d)]
        assert len(xs) > 4, "a pan support is drawn as its frame and then its fingers"
        left, right = xs[0], xs[1]  # the frame's top edge is drawn first
        assert all(left <= x <= right for x in xs)
        reached |= set(xs[4:])
    burners = re.findall(r'class="burner" cx="([\d.]+)"', svg)
    assert {float(cx) for cx in burners} <= reached


def test_a_glass_hobs_touch_dots_leave_room_for_the_marks_between_them() -> None:
    svg = _drawn("hob", "induction")
    dots = [float(cx) for cx in re.findall(r'<circle cx="([\d.]+)"[^>]* r="3\.4"', svg)]
    assert len(dots) == 4
    assert all(cx < 194 or cx > 206 for cx in dots)
