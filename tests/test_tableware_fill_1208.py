"""Tableware and kitchenware fill their picture: each SKU's drawing covers half the product area
(#1208).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow. A pan, a
casserole, a bin or a box sold in several sizes draws each size at its own scale
(``size_ladder``), so every rung of its ladder is measured. Slice 1 is ``kit_household``'s eleven
pairs: the clothes airers, saucepans, casseroles, frying pans, kitchen bins, storage boxes and
baskets, mops and buckets, and laundry baskets. Slice 2 is ``kit_tableware``'s nine pairs and
``kit_baking``'s brownie tin."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, pack_copies, scale  # noqa: E402
from synthetic_ecommerce_data.domains.retail import kit_household as kh
from synthetic_ecommerce_data.domains.retail.kit import Fill, _shade, _tint  # noqa: E402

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
    return params.get("kind") or params.get("piece")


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
