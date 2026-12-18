"""Home and storage furniture fills its picture: each SKU covers half the product area (#1372).

Slice 1 of gen#1372: the bar stool, office chair and TV unit of ``kit_home_furniture`` and the
shoe storage, wall shelf and storage cabinet of ``kit_storage_furniture``. Every SKU of every
built template that draws one of these shapes is rendered as the plain sheet and measured with
#1129's sweep (``picture_fill_1129.measure``): the share of the product area
(``house_styles.TURN_AREA``) it paints, its highlight and its shadow, as
``tests/test_furniture_fill_1214.py`` does for the furniture #1214 redrew."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

#: The shape each type of slice 1 draws, and the type.
TYPES = {
    "bar_stool": "Bar Stool",
    "office_chair": "Office Chair",
    "tv_stand": "TV Unit",
    "shoe_storage": "Shoe Storage",
    "wall_shelf": "Wall Shelf",
    "storage_cabinet": "Storage Cabinet",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = 200
FLOOR = 0.50
#: A piece that stands on the floor stands on a ground shadow; a wall shelf hangs on the wall.
STANDING = [shape for shape in TYPES if shape != "wall_shelf"]


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    for rec in scale.templates():
        if rec["drawing"]["shape"] != shape or rec["product_type"] != TYPES[shape]:
            continue
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False)
            got = pf.measure(svg, pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST, (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _forms(shape: str) -> list[dict]:
    """One built template of ``shape`` per params it draws."""
    seen: dict[str, dict] = {}
    for rec in scale.templates():
        if rec["drawing"]["shape"] == shape and rec["product_type"] == TYPES[shape]:
            seen.setdefault(repr(sorted((rec["drawing"].get("params") or {}).items())), rec)
    return list(seen.values())


def _id(rec: dict) -> str:
    params = rec["drawing"].get("params") or {}
    return str(rec["drawing"]["shape"]) + "-" + "-".join(params[k] for k in sorted(params))


@pytest.mark.parametrize("rec", [r for shape in STANDING for r in _forms(shape)], ids=_id)
def test_a_standing_piece_stands_on_a_ground_shadow_the_fill_does_not_count(rec):
    svg = image_release.render(rec, rec["skus"][0], styled=False)
    assert b'class="ground"' in svg
    counted = pf.measure(svg, pf.TURN_AREA, skip=()).cover
    assert pf.measure(svg, pf.TURN_AREA).cover < counted, "the shadow shows past the piece"


@pytest.mark.parametrize("rec", _forms("wall_shelf"), ids=_id)
def test_a_wall_shelf_hangs_with_no_ground_shadow(rec):
    """A wall shelf is fixed to a wall: nothing of it stands on the floor."""
    assert b'class="ground"' not in image_release.render(rec, rec["skus"][0], styled=False)


def _drawn(shape: str, **params: str) -> str:
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template."""
    rec = next(r for r in _forms(shape))
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


def _stool(**over: str) -> str:
    base = {"seat_height": "bar", "back": "low", "seat": "round", "base": "four_leg"}
    return _drawn("bar_stool", **(base | over))


def _attrs(svg: str, cls: str) -> list[dict[str, float]]:
    """The numeric attributes of every ``<rect class=cls>``, in drawing order."""
    out = []
    for tag in re.findall(rf'<rect class="{cls}"[^>]*>', svg):
        out.append({k: float(v) for k, v in re.findall(r'(?<![-\w])(\w+)="(-?[\d.]+)"', tag)})
    return out


def test_a_round_seat_and_a_square_seat_have_different_geometry():
    round_, square = _stool(seat="round"), _stool(seat="square")
    (r,), (s,) = _attrs(round_, "seat"), _attrs(square, "seat")
    assert r["rx"] == r["width"] / 2 and r["height"] == 111.0  # a pill: 30 + 2 * 0.75 * ry
    assert s["rx"] == 6.0 and s["height"] == 30.0
    # the legs hang from the seat's underside: 0.75 ry below a round seat, 0.7 ry below a square one
    first_leg = re.compile(r'<path d="M[\d.]+,([\d.]+) ')
    round_leg, square_leg = first_leg.search(round_), first_leg.search(square)
    assert round_leg is not None and square_leg is not None
    assert float(round_leg.group(1)) == 211.8
    assert float(square_leg.group(1)) == 209.2


def test_a_low_back_has_no_headrest_seam_and_a_full_back_has_one():
    assert "stroke-dasharray" not in _stool(back="low")
    assert _stool(back="full").count("stroke-dasharray") == 1


def test_the_gas_lift_is_drawn_after_the_two_far_legs_and_before_the_near_ones():
    svg = _drawn("office_chair", back="mid", cover="mesh", arms="yes", base="castor")
    lift = svg.index('<path d="M185.0,266.0 L215.0,266.0')
    assert svg[:lift].count('class="castor"') == 2
    assert svg[lift:].count('class="castor"') == 3


def test_a_tv_unit_with_shelves_and_no_doors_has_a_bay_as_wide_as_its_front():
    (shelf,) = _attrs(_drawn("tv_stand", doors="0", shelves="1", legs="short"), "shelf")
    assert (shelf["x"], shelf["width"]) == (42.0, 276.0)  # w - 12 - 4 either side


def test_a_tv_unit_with_every_door_on_its_left_has_its_bay_at_the_right_end():
    (shelf,) = _attrs(_drawn("tv_stand", doors="1", shelves="1", legs="short"), "shelf")
    assert (shelf["x"], shelf["width"]) == (218.0, 100.0)


def test_the_first_door_of_a_run_has_its_knob_at_its_right_edge_and_the_second_at_its_left():
    svg = _drawn("tv_stand", doors="3", shelves="1", legs="short")
    knobs = [float(x) for x in re.findall(r'<circle cx="([\d.]+)" cy="235.0" r="4.5"', svg)]
    assert knobs == [72.0, 96.0, 308.0]
