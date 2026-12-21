"""Tableware and kitchenware fill their picture: each SKU's drawing covers half the product area
(#1208).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow. A pan, a
casserole, a bin or a box sold in several sizes draws each size at its own scale
(``size_ladder``), so every rung of its ladder is measured. Slice 1 is ``kit_household``'s eleven
pairs: the clothes airers, saucepans, casseroles, frying pans, kitchen bins, storage boxes and
baskets, mops and buckets, and laundry baskets. Slice 2 is ``kit_tableware``'s nine pairs and
``kit_baking``'s brownie tin. Slice 3 is ``kit_cups``' seven pairs: the tumbler, the espresso cup
set, the tea cup, the travel cup, the sippy cup, the measuring jug and the party cup."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    ground_shadow,
    image_release,
    kit_baking,
    kit_cups,
    pack_copies,
    scale,
    size_ladder,
)
from synthetic_ecommerce_data.domains.retail import kit_household as kh  # noqa: E402
from synthetic_ecommerce_data.domains.retail import kit_tableware as kt  # noqa: E402
from synthetic_ecommerce_data.domains.retail.kit import Fill, _path, _shade, _tint  # noqa: E402

#: Each (product type, shape) of the issue's list this test holds, and the fewest SKUs the
#: built templates hold of it, so an emptied type cannot pass unseen.
TYPES = {
    ("Drying Racks", "clothes_airer"): 5,
    ("Clothes Airer", "clothes_airer"): 12,
    ("Saucepan", "saucepan"): 37,
    ("Casserole Dish", "casserole"): 27,
    ("Frying Pan", "frying_pan"): 32,
    ("Kitchen Bin", "kitchen_bin"): 30,
    ("Storage Basket", "storage_box"): 27,
    ("Storage Box", "storage_box"): 32,
    ("Mop and Bucket", "mop"): 12,
    ("Storage Boxes", "storage_box"): 9,
    ("Laundry Basket", "laundry_basket"): 14,
    # slice 2: kit_tableware and kit_baking
    ("Kitchen Knife", "kitchen_knife"): 30,
    ("Kitchen Utensil", "kitchen_utensil"): 24,
    ("Chopping Board", "chopping_board"): 23,
    ("Cutlery", "cutlery_piece"): 49,
    ("Kitchen Utensil", "grill_press"): 1,
    ("Bowl", "bowl"): 34,
    ("Plate", "plate"): 43,
    ("Glassware", "drinking_glass"): 51,
    ("Colander", "colander"): 10,
    ("Brownie Tin", "brownie_tin"): 26,
    # slice 3: kit_cups
    ("Tumbler", "tumbler"): 22,
    ("Cup Set", "espresso_cup"): 21,
    ("Cup", "tea_cup"): 6,
    ("Travel Cup", "travel_cup"): 54,
    ("Sippy Cup", "sippy_cup"): 11,
    ("Measuring Cup", "measuring_cup"): 11,
    ("Party Cup", "party_cup"): 33,
}
FLOOR = 0.50
#: The named exceptions, by (type, shape, the drawing's ``kind`` or ``piece``), each at its measured
#: floor.
#: An airer is open bars with air between them, drawn across the whole picture; a flat mop and a
#: sponge mop are a pole and a head with no bucket, laid across it; a knife, a utensil and a lone
#: piece of cutlery are long and thin, laid corner to corner; a stemmed glass is a bowl on a stem
#: (``docs/retail-prototype/tableware-fill-1208.md``).
FLOORS = {
    ("Drying Racks", "clothes_airer", None): 0.18,
    ("Clothes Airer", "clothes_airer", "folding"): 0.18,
    ("Clothes Airer", "clothes_airer", "heated"): 0.20,
    ("Clothes Airer", "clothes_airer", "tower"): 0.34,
    ("Clothes Airer", "clothes_airer", "wall-mounted"): 0.23,
    ("Mop and Bucket", "mop", "flat"): 0.27,
    ("Mop and Bucket", "mop", "sponge"): 0.34,
    # slice 2
    ("Cutlery", "cutlery_piece", "serving spoon"): 0.13,
    ("Cutlery", "cutlery_piece", "steak knife"): 0.11,
    ("Glassware", "drinking_glass", "champagne flute"): 0.23,
    ("Glassware", "drinking_glass", "gin"): 0.40,
    ("Glassware", "drinking_glass", "wine"): 0.32,
    ("Glassware", "drinking_glass", None): 0.26,
    ("Kitchen Knife", "kitchen_knife", "chef's"): 0.25,
    ("Kitchen Knife", "kitchen_knife", "bread"): 0.20,
    ("Kitchen Knife", "kitchen_knife", "carving"): 0.17,
    ("Kitchen Knife", "kitchen_knife", "paring"): 0.19,
    ("Kitchen Knife", "kitchen_knife", "santoku"): 0.24,
    ("Kitchen Knife", "kitchen_knife", "utility"): 0.21,
    ("Kitchen Utensil", "kitchen_utensil", "ladle"): 0.18,
    ("Kitchen Utensil", "kitchen_utensil", "masher"): 0.08,
    ("Kitchen Utensil", "kitchen_utensil", "peeler"): 0.12,
    ("Kitchen Utensil", "kitchen_utensil", "slotted spoon"): 0.16,
    ("Kitchen Utensil", "kitchen_utensil", "spatula"): 0.17,
    ("Kitchen Utensil", "kitchen_utensil", "tongs"): 0.11,
    ("Kitchen Utensil", "kitchen_utensil", "turner"): 0.17,
    ("Kitchen Utensil", "kitchen_utensil", "whisk"): 0.04,
    ("Kitchen Utensil", "kitchen_utensil", None): 0.17,
}


def _kind(rec: dict) -> str | None:
    params = rec["drawing"].get("params", {})
    kind: str | None = params.get("kind") or params.get("piece")
    return kind


def _floor(rec: dict, sku: dict) -> float:
    """The SKU's floor. A pack of cutlery is drawn on its card, so only a lone piece is thin."""
    shape = rec["drawing"]["shape"]
    if shape == "cutlery_piece" and pack_copies.copies(rec, sku) > 1:
        return FLOOR
    return FLOORS.get((rec["product_type"], shape, _kind(rec)), FLOOR)


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    short, checked = [], 0
    for rec in scale.templates():
        if rec["product_type"] != kind or rec["drawing"]["shape"] != shape:
            continue
        for sku in rec["skus"]:
            floor = _floor(rec, sku)
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], floor, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_an_exception_names_a_kind_the_catalogue_sells():
    sold = {(r["product_type"], r["drawing"]["shape"], _kind(r)) for r in scale.templates()}
    assert set(FLOORS) <= sold


def _first_bar_fill(parts):
    """The fill of the first tube drawn: the path laid just before its hh-tube light."""
    i = next(i for i, p in enumerate(parts) if "hh-tube" in p and 'class="lit"' in p)
    return parts[i - 1]


def test_a_bar_is_laid_out_on_the_same_side_whichever_way_it_runs():
    up = kh._bar(100, 0, 0, 100, 10, "#111111")[0]
    down = kh._bar(0, 100, 100, 0, 10, "#111111")[0]
    assert 'd="M96.5,-3.5 L-3.5,96.5 L3.5,103.5 L103.5,3.5 Z"' in up
    assert 'd="M-3.5,103.5 L96.5,3.5 L103.5,-3.5 L3.5,96.5 Z"' not in up
    assert 'd="M3.5,96.5' in down or 'd="M-3.5,96.5' in down


def test_a_saucepan_lid_none_draws_no_lid_and_glass_draws_one():
    fill = Fill()
    bare = "".join(kh.saucepan("#aa5555", fill, None, "1", "none"))
    glass = "".join(kh.saucepan("#aa5555", fill, None, "1", "glass"))
    assert kh.GLASS not in bare
    assert kh.GLASS in glass


@pytest.mark.parametrize("count", ["1", "2", "5"])
def test_every_saucepan_of_a_set_has_its_handle(count):
    parts = kh.saucepan("#aa5555", Fill(), None, count, "glass")
    assert sum("hh-tube" in p and 'class="lit"' in p for p in parts) == int(count)


@pytest.mark.parametrize(
    ("kind", "color"),
    [("wok", kh.WOOD), ("frying", kh.BLACK), ("griddle", kh.BLACK), ("skillet", "#aa5555")],
)
def test_a_frying_pan_handle_is_wood_black_or_the_body(kind, color):
    parts = kh.frying_pan("#aa5555", Fill(), None, kind)
    assert f'fill="{color}"' in _first_bar_fill(parts)


@pytest.mark.parametrize(
    ("kind", "share"), [("crepe", 0.95), ("skillet", 0.88), ("frying", 0.88), ("griddle", 0.88)]
)
def test_a_crepe_pan_cooks_on_095_of_its_rim_and_every_other_pan_on_088(kind, share):
    parts = kh.frying_pan("#aa5555", Fill(), None, kind)
    rim = next(p for p in parts if p.startswith('<ellipse cx="180.0"'))
    rx, ry = (float(rim.split(f'{a}="')[1].split('"')[0]) for a in ("rx", "ry"))
    cooks = [p for p in parts if 'class="lit"' in p and f"A{rx * share:.1f},{ry * share:.1f} " in p]
    assert len(cooks) == 1, (kind, rx, ry)


def _joined(parts):
    return "".join(parts)


def test_only_a_wok_has_its_well_and_a_preseasoned_wok_well_is_lighter_than_its_surface():
    well = 'rx="75.0" ry="48.7"'
    assert well not in _joined(kh.frying_pan("#aa5555", Fill(), None, "frying"))
    seasoned = kh.frying_pan("#aa5555", Fill(), None, "wok", "pre-seasoned")
    nonstick = kh.frying_pan("#aa5555", Fill(), None, "wok", "non-stick")
    assert any(well in p and 'fill="#3d3d42"' in p for p in seasoned)
    shaded = _shade(kh.COATINGS["non-stick"], 0.15)
    assert any(well in p and f'fill="{shaded}"' in p for p in nonstick)
    assert "#3d3d42" not in _joined(nonstick)


def test_a_glass_casserole_has_glass_lugs_dome_and_knob_and_a_cast_iron_one_none():
    base = "#aa5555"
    iron = _joined(kh.casserole(base, Fill(base=base), None, "round", "cast iron"))
    glass = kh.casserole(base, Fill(base=base), None, "round", "glass")
    assert kh.GLASS not in iron
    assert sum(f'fill="{kh.GLASS}"' in p for p in glass) == 5  # two lugs, dome, knob and its cap
    assert _shade(base, 0.15) not in _joined(glass)
    assert _tint(base, 0.12) not in _joined(glass)


@pytest.mark.parametrize(
    ("kind", "count", "front"),
    [
        ("recycling", "2", "M46.0,132.0 L320.0,132.0 "),
        ("recycling", "3", "M36.0,132.0 L328.0,132.0 "),
        ("pedal", "1", "M64.0,112.0 L272.0,112.0 "),
    ],
)
def test_a_recycling_bin_of_three_or_more_compartments_is_wider(kind, count, front):
    assert front in _joined(kh.kitchen_bin("#aa5555", Fill(), None, kind, count))


@pytest.mark.parametrize(("material", "woven"), [("wicker", True), ("plastic", False)])
def test_only_a_woven_round_basket_draws_a_weave(material, woven):
    parts = kh.storage_box("#aa5555", Fill(), None, "round", "no", "no", material)
    assert any('stroke-opacity=".55"' in p for p in parts) is woven


@pytest.mark.parametrize(
    ("form", "front"),
    [
        ("underbed", "M32.0,248.0 L328.0,248.0 L328.0,334.0 L32.0,334.0 Z"),
        ("box", "M45.0,152.0 L299.0,152.0 L299.0,348.0 L45.0,348.0 Z"),
    ],
)
def test_an_underbed_box_stands_higher_on_its_wheels(form, front):
    assert f'd="{front}"' in _joined(kh.storage_box("#aa5555", Fill(), None, form))


def test_a_clear_box_shows_a_tan_parcel_on_its_pale_default_and_a_tint_on_any_other():
    pale = kh.storage_box("#e3eef0", Fill(base="#e3eef0"), None, "box", "yes", "yes")
    red = kh.storage_box("#aa5555", Fill(base="#aa5555"), None, "box", "yes", "yes")
    assert 'fill="#c9a46a"' in _joined(pale)
    assert 'fill="#c9a46a"' not in _joined(red)
    assert f'fill="{_tint("#aa5555", 0.1)}"' in _joined(red)


@pytest.mark.parametrize(("pattern", "color"), [("solid", "#aa5555"), ("stripe", kh.STEEL)])
def test_a_mop_pole_is_in_the_body_color_only_when_it_is_solid(pattern, color):
    pole = kh.mop("#aa5555", Fill(pattern=pattern), None, "spin")[2]
    assert f'fill="{color}"' in pole


@pytest.mark.parametrize(
    ("shape", "kind"),
    [(kh.mop, "flat"), (kh.mop, "sponge"), (kh.mop, "spin"), (kh.clothes_airer, "wall-mounted")],
)
def test_every_mop_and_wall_airer_draws_lit_faces(shape, kind):
    parts = shape("#aa5555", Fill(), None, kind)
    assert any('class="lit"' in p for p in parts), kind


# Slice 2: kit_tableware and the brownie tin.

RED = "#aa5555"


def _draw(shape, **params):
    return "".join(shape(RED, Fill(base=RED), None, **params))


def test_light_is_laid_over_each_filled_path_and_ellipse_and_over_no_outline():
    path, wire = _path("M0,0 L9,0 Z", RED), _path("M0,0 L9,9", "none")
    oval, ring = kt._ellipse(5, 6, 7, 8, RED), kt._ellipse(5, 6, 7, 8, "none")
    assert kt._lit_over([path, wire, oval, ring]) == [
        path,
        kh._lit("M0,0 L9,0 Z"),
        wire,
        oval,
        kh._lit(kh._rim_ell(5.0, 6.0, 7.0, 8.0)),
        ring,
    ]


@pytest.mark.parametrize(
    ("length", "across", "scale_to"),
    [(150, 0.0, "1.500 1.500"), (600, 0.0, "4.720 4.720"), (600, 100.0, "2.360 2.360")],
)
def test_a_laid_thing_stops_at_the_diagonal_its_head_included(length, across, scale_to):
    assert f"scale({scale_to})" in kt._laid([], 0.0, 100.0, length, across=across)


@pytest.mark.parametrize(
    ("cm", "half"), [(10, 160.0), (20, 160.0), (28, 165.0), (36, 170.0), (50, 170.0)]
)
def test_a_plate_is_drawn_between_160_and_170_wide_by_its_diameter(cm, half):
    assert kt._plate_rx(cm) == half


def test_a_pasta_plate_well_lies_lower_than_a_dinner_plate_well():
    def drop(kind):
        parts = kt.plate(RED, Fill(base=RED), None, kind)
        rim = next(p for p in parts if f'fill="{RED}"' in p and "<ellipse" in p)
        well = next(p for p in parts if 'class="well"' in p)
        return round(float(well.split('cy="')[1].split('"')[0]) - _cy(rim), 1)

    assert (drop("dinner"), drop("pasta")) == (2.0, 6.0)


def _cy(part):
    return float(part.split('cy="')[1].split('"')[0])


def test_only_a_mixing_bowl_has_a_pouring_lip():
    def in_the_paint(kind):
        return _draw(kt.bowl, kind=kind).count(f'fill="{RED}"')

    assert in_the_paint("mixing") == in_the_paint("cereal") + 1


@pytest.mark.parametrize(
    ("count", "drawn"), [("0", 1), ("1", 1), ("2", 2), ("8", 8), ("12", 12), ("24", 12)]
)
def test_a_cutlery_set_lies_in_its_case_at_its_count_up_to_twelve(count, drawn):
    svg = _draw(kt.cutlery_piece, count=count)
    assert svg.count('class="piece"') == drawn
    assert ('class="case"' in svg) == (drawn > 1)
    assert ('class="laid"' in svg) == (drawn == 1)


def test_a_carded_cutlery_piece_stands_upright_and_a_lone_one_is_laid():
    up, lone = _draw(kt.cutlery_piece, upright="1"), _draw(kt.cutlery_piece)
    assert 'class="laid"' not in up
    assert '<g transform="translate(200 0)"><g class="piece">' in up
    assert 'class="laid"' in lone


@pytest.mark.parametrize(
    ("piece", "steaks", "forks"), [("steak knife and fork", 2, 2), ("steak knife", 4, 0)]
)
def test_a_knife_and_fork_set_alternates_and_a_knife_set_holds_knives(piece, steaks, forks):
    svg = _draw(kt.cutlery_piece, piece=piece, count="4")
    fill = Fill(base=RED)
    steak = "".join(kt._cutlery_parts("steak", 280, 1.0, "plain", RED, fill, "serrated"))
    fork = "".join(kt._cutlery_parts("fork", 285, 1.0, "plain", RED, fill, "serrated"))
    assert (svg.count(steak), svg.count(fork)) == (steaks, forks)


@pytest.mark.parametrize(
    ("piece", "neck"),
    [("dinner knife", 190.0), ("steak knife", 200.0), ("dinner fork", 173.0),
     ("serving spoon", 129.4)],
)  # fmt: skip
def test_a_cutlery_handle_starts_where_its_head_ends(piece, neck):
    assert f'd="M-6,{neck:.1f} L-13,' in _draw(kt.cutlery_piece, piece=piece)


@pytest.mark.parametrize(
    ("params", "scale_to", "chip"),
    [
        ({"kind": "paring", "blade": "8"}, 1.9, "8 cm"),
        ({"kind": "chef's", "blade": "20"}, 532 / (116 + 192 + 60 + 36), "20 cm blade"),
        ({"kind": "chef's", "blade": "15", "blade_max": "25"}, 532 / (116 + 144 + 60 + 36),
         "15-25 cm blade"),
    ],
)  # fmt: skip
def test_a_knife_fills_the_diagonal_and_a_short_one_grows_to_190_percent(params, scale_to, chip):
    svg = _draw(kt.kitchen_knife, **params)
    assert f"rotate(-44) scale({scale_to:.3f})" in svg
    assert f">{chip}<" in svg


@pytest.mark.parametrize(
    ("kind", "rim_y", "half_foot"),
    [("wine", 50.0, 92), ("gin", 58.0, 92), ("champagne flute", 50.0, 66)],
)
def test_a_stemmed_glass_has_its_rim_height_and_its_foot_width(kind, rim_y, half_foot):
    svg = _draw(kt.drinking_glass, kind=kind)
    assert f'd="M{200 - kt.STEMMED[kind][0]:.1f},{rim_y:.1f} C' in svg
    assert f'd="M{200 - half_foot:.1f},348.0 Q' in svg


def test_a_tumbler_has_a_heavier_base_than_a_highball():
    def thick(kind):
        half = kt.TUMBLERS[kind][1]
        svg = _draw(kt.drinking_glass, kind=kind)
        found = re.search(rf'd="M{199 - half:.1f},([\d.]+) Q.*? L{200 + half:.1f},([\d.]+) ', svg)
        assert found is not None, kind
        return float(found[2]) - float(found[1])

    assert (thick("tumbler"), thick("highball")) == (34.0, 18.0)


@pytest.mark.parametrize(("material", "clear"), [("glass", True), ("wood", False)])
def test_only_a_glass_board_is_seen_through(material, clear):
    parts = kt.chopping_board(RED, Fill(base=RED), None, material)
    board = next(p for p in parts if 'class="board"' in p)
    assert ('fill-opacity=".6"' in board) == clear


@pytest.mark.parametrize(
    ("params", "ground"),
    [
        ({}, 338.0),
        ({"depth": "deep"}, 352.0),
        ({"base": "loose"}, 355.0),
        ({"lid": "yes"}, 361.0),
        ({"lid": "yes", "base": "loose"}, 361.0),
        ({"outline": "rectangular"}, 323.0),
    ],
)
def test_a_brownie_tin_is_centred_with_its_wall_lid_and_loose_base(params, ground):
    half = 168 if params.get("outline") == "rectangular" else 158
    shadow = ground_shadow.ellipse(200, ground, half * 0.92, 11)
    assert shadow in kit_baking.brownie_tin(RED, Fill(base=RED), None, **params)


@pytest.mark.parametrize(("cups", "drawn"), [("1", 1), ("2", 2)])
def test_a_cup_set_copy_is_one_espresso_cup_so_a_set_of_4_draws_four(cups, drawn):
    parts = kit_cups.espresso_cup(RED, Fill(base=RED), None, cups=cups)
    assert sum('class="cup"' in p for p in parts) == drawn
    assert pack_copies.one_item("espresso_cup", {}) == {"cups": "1"}


@pytest.mark.parametrize("shape", ["tumbler", "travel_cup"])
def test_a_cups_smallest_capacity_draws_at_096_of_its_largest(shape):
    rec = {"drawing": {"shape": shape}}
    assert size_ladder.bottom(rec) / size_ladder.TOP == pytest.approx(0.86 / 0.90)


def test_a_measuring_jugs_marks_alternate_long_and_short_and_a_plain_one_has_none():
    metric = "".join(kit_cups.measuring_cup(RED, Fill(base=RED), None, marks="metric"))
    assert 'd="M130,178 L170,178"' in metric  # a long mark at the top
    assert 'd="M127,226 L151,226"' in metric  # then a short one
    plain = "".join(kit_cups.measuring_cup(RED, Fill(base=RED), None, marks="plain"))
    assert "M130,178" not in plain
