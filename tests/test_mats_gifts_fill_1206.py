"""Car floor mats, trunk liners and the leather gift sets are drawn textured and fill half the
product area (#1206, #1192).

Every SKU of their built templates is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), in every set and vehicle size it is sold in. None needs a floor
under half."""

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
    ground_shadow,
    house_styles,
    image_release,
    kit,
    kit_car_mats,
    kit_leather_gifts,
    mat_gift_looks,
    orientation,
    scale,
    sheet_extent,
    textured_looks,
)
from test_flat_shadow_1182 import _check  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Floor Mat", "floor_mat"): (22, 190),
    ("Trunk Liner", "trunk_liner"): (14, 180),
    ("Gift Set", "wallet"): (2, 2),
}


@functools.cache
def _products() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        found[rec["product_type"], rec["drawing"]["shape"]].append(rec)
    return found


def _records(ptype: str, shape: str) -> list[dict]:
    found = _products()[ptype, shape]
    assert found, f"no built template is a {ptype} drawn as a {shape}"
    assert all(rec["skus"] for rec in found), f"a {ptype} holds no SKU"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: several SKUs of a product draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype, shape):
    recs = _records(ptype, shape)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    fewest = FEWEST[ptype, shape]
    assert len(recs) >= fewest[0] and checked >= fewest[1], (len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


BASE = "#3a6ea5"


def _draw(look: str, base: str = BASE, **own: str) -> str:
    return kit.render("mats", kit.Fill("solid", base), params={"look": look, **own})


_SETS = ("Front Pair", "4-Piece Set")
#: look -> the params its drawings are told apart by: every make the built templates sell.
MAKES = {
    "car mats": [
        {"style": style, "material": material, "floor_mat_type": kind, "coverage": coverage}
        for style, material, kind in (
            ("rubber", "Rubber", "All-Weather"),
            ("rubber", "Rubber", "Trim-to-Fit"),
            ("rubber", "Thermoplastic", "All-Weather"),
            ("carpet", "Nylon Carpet", "Carpet"),
            ("carpet", "Plush Carpet", "Carpet"),
        )
        for coverage in _SETS
    ],
    "cargo liner": [
        {"style": "tray", "liner_type": "Tray"},
        {"style": "fabric", "liner_type": "Fabric"},
        {"style": "fabric", "liner_type": "Fabric with Bumper Flap"},
    ],
    "boxed leather": [{"pieces": "wallet+card_holder"}, {"pieces": "card_holder+coin_purse"}],
}


@pytest.mark.parametrize("look", MAKES)
def test_each_make_is_a_drawing_of_its_own_that_fills_half(look):
    drawn = [_draw(look, **own) for own in MAKES[look]]
    assert len(set(drawn)) == len(MAKES[look]) > 1
    for own, svg in zip(MAKES[look], drawn, strict=True):
        got = pf.measure(svg, pf.TURN_AREA)
        assert got.cover >= FLOOR and not got.flat, (own, got)
        assert sheet_extent.overrun(svg) == 0, own


def test_every_template_sells_a_make_listed_here():
    """A make a template adds, whose drawing nothing here looks at, is named."""
    sold: dict[str, list[dict]] = collections.defaultdict(list)
    for category in FEWEST:
        for rec in _records(*category):
            assert rec["skus"], f"{rec['title']} holds no SKU"
            for sku in rec["skus"]:
                own = dict(image_release.colorway_drawing(rec, sku)["params"])
                look = own.pop("look")
                if own not in sold[look]:
                    sold[look].append(own)
    assert set(sold) == set(mat_gift_looks.LOOKS.values()) == set(MAKES)
    for look, makes in MAKES.items():
        assert sorted(map(str, map(sorted, (own.items() for own in sold[look])))) == sorted(
            map(str, map(sorted, (own.items() for own in makes)))
        ), look


@pytest.mark.parametrize(
    ("title", "key", "value"),
    [
        ("Carpet Saver All-Weather Rubber Floor Mats", "material", "Rubber"),
        ("Rubber Road Waterproof Fabric Cargo Liner", "liner_type", "Fabric"),
        ("Rubber Cargo Tray Liner, No Bumper Flap Needed", "liner_type", "Tray"),
    ],
)
def test_a_drawing_follows_the_record_where_its_title_misleads(title, key, value):
    found = [rec for category in FEWEST for rec in _records(*category) if rec["title"] == title]
    assert len(found) == 1, title
    assert image_release.colorway_drawing(found[0], found[0]["skus"][0])["params"][key] == value


def test_a_set_shows_the_number_of_mats_its_sku_states():
    shown: collections.Counter[tuple[str, int]] = collections.Counter()
    for rec in _records("Floor Mat", "floor_mat"):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False).decode()
            shown[sku["coverage"], svg.count('class="mat"')] += 1
    assert shown == {("Front Pair", 2): 95, ("4-Piece Set", 4): 95}


def test_only_these_types_get_these_looks_and_a_field_not_stated_is_left_out():
    rug = {"product_type": "Rug", "drawing": {"shape": "floor_mat"}}
    assert mat_gift_looks.params(rug, {"coverage": "Front Pair"}) == {}
    assert textured_looks.look(rug) is None
    bag = {"product_type": "Gift Set", "title": "Gift Set", "drawing": {"shape": "gift_bag"}}
    assert mat_gift_looks.params(bag, {}) == {} and textured_looks.look(bag) == "filled"
    mat = {"product_type": "Floor Mat", "drawing": {"shape": "floor_mat"}}
    assert mat_gift_looks.params(mat, {"coverage": "Front Pair", "color": "Red"}) == {
        "coverage": "Front Pair"
    }


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_picture_shows_its_color_on_the_sheet_and_clear_of_its_logo(ptype, shape):
    checked = 0
    for rec in _records(ptype, shape):
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        top, bottom = house_styles.reach(style, rec["brand"])
        assert rec["skus"], f"{rec['title']} holds no SKU"
        seen = set()
        for sku in rec["skus"]:
            plain = image_release.render(rec, sku, styled=False).decode()
            base = image_release.colorway_drawing(rec, sku)["base"]
            assert f'="{base}"' in plain, (rec["title"], base)
            checked += 1
            if sku.get("coverage") in seen:  # a color or a vehicle size moves no outline
                continue
            seen.add(sku.get("coverage"))
            assert sheet_extent.overrun(plain) == 0, rec["title"]
            svg = image_release.render(rec, sku, styled=True).decode()
            product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
            box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{product}</svg>')
            assert box is not None, rec["title"]
            assert min(box) >= 0 and max(box) <= kit.SIZE, (rec["title"], box)
            if style.mark != house_styles.NO_MARK:
                assert box[1] >= top - 0.06, (rec["title"], box, top)
                assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
    assert checked >= FEWEST[ptype, shape][1]


def test_a_gift_box_stands_on_the_one_flat_shadow_level_or_turned():
    recs = _records("Gift Set", "wallet")
    assert any(orientation.drawn_angle(rec) for rec in recs)
    for rec in recs:
        assert image_release.render(rec, rec["skus"][0]).count(b'class="ground"') == 1
        if orientation.drawn_angle(rec):
            _check(rec, rec["skus"][0])
    assert len(ground_shadow.GROUND.findall(_raw_box())) == 1


def _raw_box() -> str:
    return "".join(kit_leather_gifts.boxed_leather(BASE, kit.Fill("solid", BASE), None))


def test_each_rubber_or_carpet_has_its_own_face():
    marks = {
        "channels": "M30,",
        "raised bars": "l14,0",
        "V channels": "L154,",
        "tufts": "l-1,-4",
        "brushed stripes": "l33,0",
        "heel pad": "M56,156 L116,156",
    }
    shown: dict[tuple[str, str], list[set[str]]] = {}
    for own in MAKES["car mats"]:
        svg = _draw("car mats", **own)
        found = {name for name, mark in marks.items() if mark in svg}
        shown.setdefault((own["material"], own["floor_mat_type"]), []).append(found)
    assert shown == {
        ("Rubber", "All-Weather"): [{"channels"}] * 2,
        ("Rubber", "Trim-to-Fit"): [{"raised bars"}] * 2,
        ("Thermoplastic", "All-Weather"): [{"V channels"}] * 2,
        ("Nylon Carpet", "Carpet"): [{"tufts"}] * 2,
        ("Plush Carpet", "Carpet"): [{"tufts", "brushed stripes", "heel pad"}] * 2,
    }


def test_only_the_drivers_mat_has_the_heel_pad():
    for coverage in _SETS:
        svg = _draw("car mats", style="carpet", material="Plush Carpet", coverage=coverage)
        mats = svg.split('class="mat"')[1:]
        assert ["M56,156 L116,156" in mat for mat in mats] == [True] + [False] * (len(mats) - 1)


def test_rubber_shines_and_carpet_is_matte_and_sewn():
    def lights(**own: str) -> tuple[bool, bool, bool]:
        mat = _draw("car mats", **own).split('class="mat"')[1]
        first = re.search(r'class="light"[^>]*url\(#play-(\w+)\)', mat)
        assert first
        return first[1] == "slab", "stroke-dasharray" in mat, "M64,8 L138,8" in mat

    assert lights(style="rubber", material="Rubber") == (True, False, True)
    assert lights(style="carpet", material="Nylon Carpet") == (False, True, False)


def test_the_pair_mirror_each_other_and_lie_apart():
    mats = re.findall(r'class="mat"(.*?</g>)(?=<g class="mat"|</svg>)', _draw("car mats"))
    box = [
        sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg"><g {part}</svg>')
        for part in mats
    ]
    assert len(box) == 2
    left, right = box
    assert left is not None and right is not None
    assert left[2] < right[0] and left[0] + right[2] == pytest.approx(400, abs=0.5)
    turned = kit_car_mats._mirrored([(0, 0), (10, 0), (10, 5)])
    assert turned == [(154, 5), (154, 0), (164, 0)]


def test_an_outline_is_moved_inward_and_its_corners_rounded():
    square = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)]
    assert kit_car_mats.inset(square, 2) == [(2, 2), (8, 2), (8, 8), (2, 8)]
    d = kit_car_mats.rounded(square, 3)
    assert d.startswith("M0.0,3.0 Q0.0,0.0 3.0,0.0 L7.0,0.0 Q10.0,0.0 10.0,3.0 L")
    assert d.count("Q") == 4 and d.endswith("L3.0,10.0 Q0.0,10.0 0.0,7.0 Z")
    # a corner takes no more than half of a side
    assert kit_car_mats.rounded(square, 30).startswith("M0.0,5.0 Q0.0,0.0 5.0,0.0 ")


def test_a_stitch_is_dashed_and_tufts_stand_in_staggered_rows():
    assert 'stroke-dasharray="5 4"' in kit_car_mats.dashed("M0,0 L9,9", 2, "#ffffff")
    dark, lit = kit_car_mats._tufts(0, 0, 20, 18, 10)
    assert dark == "M0,0 l-1,-4 M10,0 l0,-4 M5,9 l2,-4 M15,9 l-1,-4"
    assert lit.startswith("M2.4,-1 l-1,-4 ")


def test_each_trunk_liner_has_its_own_parts():
    marks = {
        "raised treads": "l11,6",
        "weave": "M24,36 L376,36",
        "water": 'fill="#cfe6f5"',
        "turned corner": 'fill="#a9b0b8"',
        "quilting": 'stroke-dasharray="4 3"',
        "flap": 'id="play-flap"',
    }
    shown = []
    for own in MAKES["cargo liner"]:
        svg = _draw("cargo liner", **own)
        shown.append({name for name, mark in marks.items() if mark in svg})
    assert shown == [
        {"raised treads"},
        {"weave", "water", "turned corner"},
        {"quilting", "flap"},
    ]
    tray = _draw("cargo liner", style="tray")
    assert "M71,85 l11,6" in tray and "M60,70 l11,-6" in tray


def test_a_gift_box_holds_the_two_pieces_its_record_names():
    marks = {
        "wallet": 'id="play-bifold"',
        "card_holder": 'id="play-holder"',
        "coin_purse": 'id="play-purse"',
    }
    recs = _records("Gift Set", "wallet")
    told = {}
    for rec in recs:
        svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
        assert svg.count('class="piece"') == 2
        told[rec["title"]] = {name for name, mark in marks.items() if mark in svg}
    assert told == {
        "Leather Wallet & Card Holder Gift Set": {"wallet", "card_holder"},
        "Slim Card Holder Gift Set": {"card_holder", "coin_purse"},
    }


@pytest.mark.parametrize("own", MAKES["boxed leather"], ids=lambda own: own["pieces"])
def test_the_pieces_lie_apart_inside_the_box(own):
    svg = _draw("boxed leather", **own)
    places = [float(x) for x in re.findall(r'class="piece" transform="translate\(([\d.]+) ', svg)]
    wide = [kit_leather_gifts.PIECES[name][1] for name in own["pieces"].split("+")]
    assert len(places) == len(wide) == 2
    assert places[0] > 54 and places[0] + wide[0] + 8 < places[1]
    assert places[1] + wide[1] < 346


def test_a_wallets_lowest_pocket_is_the_deepest():
    drawn = "".join(kit_leather_gifts._wallet(BASE, BASE))
    pockets = re.findall(r'd="M96,(\d+) L168,\d+ L168,(\d+) L96,\d+ Z" fill="#', drawn)
    assert [int(low) - int(top) for top, low in pockets] == [24, 24, 30]
