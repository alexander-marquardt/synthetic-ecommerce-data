"""Coffee, seasoning, baby food, bath salts, candles, diffusers and storage jars (#1196).

Seven product types drew the one ``jar`` of ``kit``, tinted. Every SKU of their built templates is
rendered on the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_pouches_fill_1194.py`` does: it fills half the product area, with a highlight and a
shadow, at every size and pack it is sold in. None needs a floor under half. The other types of the
shape keep the bytes they had until their own slice of #1196 redraws them and takes its line out of
:data:`KEPT`."""

from __future__ import annotations

import collections
import functools
import hashlib
import html
import random
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    house_styles,
    image_release,
    jar_goods_looks,
    kit,
    kit_dry_jar_parts,
    kit_jar_goods,
    kit_jar_scents,
    kit_packs,
    orientation,
    scale,
    sheet_extent,
    textured_looks,
)

FLOOR = 0.50
#: Product type -> the (products, SKUs) its built templates hold at least, so an emptied type
#: cannot pass unseen.
FEWEST = {
    "Air Freshener": (5, 5),
    "Baby Food": (40, 80),
    "Bath Salts": (4, 4),
    "Coffee": (100, 200),
    "Scented Candle": (45, 50),
    "Seasoning": (9, 16),
    "Storage Jar": (1, 3),
}
#: Another type of the shape -> the digest of its pictures, in the build's order.
KEPT = {
    "Butter & Spreads": "6d986d9b8f49b2afafc6afde83d76f79ec87073aeab3ed8038a7b409aca928ba",
    "Chutney": "8b24474d9ab2e832b252f07dff8e95ae4e77e2646657409f159e6bfb1af67f46",
    "Honey": "96f5f253a1bb314c4c00e2b1b979eb1fdfbda404a96c34a8a24f6aa64d95d095",
    "Jam": "9b6b34f5c7a9e0eca79d2be7e93f185966f5ad2420482b8b8c9f7edc28da72a3",
    "Pickle": "804a7669f4fa58dfba362d55f05bb702e80081790a843019975726832420720c",
    "Sauce": "6ac76eee755d59220647e6b127eebb48e4f101431d7189c90224986c1cdbeae5",
    "Spread": "da4ba7ccd9e33c6f30b9384e7500ad58220cf905f653b045421fe57e50be0453",
    "World Food": "408a2a3ad32b03f02e86a2473813b975ab050d9211e611ac1b5fc021e7456ff9",
}


@functools.cache
def _jars() -> dict[str, list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        if rec["drawing"]["shape"] == "jar":
            found[rec["product_type"]].append(rec)
    return found


def _records(ptype: str) -> list[dict]:
    found = _jars()[ptype]
    assert found, f"no built template is a {ptype} drawn as a jar"
    assert all(rec["skus"] for rec in found), f"a {ptype} holds no SKU"
    return found


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype):
    recs = _records(ptype)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    assert len(recs) >= FEWEST[ptype][0] and checked >= FEWEST[ptype][1], (len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


def test_each_product_has_a_look_and_no_two_types_share_one():
    owners = collections.defaultdict(set)
    for ptype in FEWEST:
        for rec in _records(ptype):
            look = export.drawing_spec(rec, rec["skus"][0]).get("params", {}).get("look")
            owners[look].add(ptype)
    assert None not in owners, owners[None]
    assert {look: types for look, types in owners.items() if len(types) > 1} == {}


@pytest.mark.parametrize("ptype", KEPT)
def test_another_type_of_the_shape_keeps_its_pictures(ptype):
    digest = hashlib.sha256()
    for rec in _records(ptype):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest() == KEPT[ptype]


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_picture_stays_on_the_sheet_and_clear_of_its_logo(ptype):
    checked = 0
    for rec in _records(ptype):
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        top, bottom = house_styles.reach(style, rec["brand"])
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            assert sheet_extent.overrun(_svg(rec, sku)) == 0, rec["title"]
            svg = _svg(rec, sku, styled=True)
            defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
            product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
            box = sheet_extent.reach(
                f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>'
            )
            assert box is not None, rec["title"]
            assert min(box) >= 0 and max(box) <= kit.SIZE, (rec["title"], box)
            if style.mark != house_styles.NO_MARK:
                assert box[1] >= top - 0.06, (rec["title"], box, top)
                assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
            checked += 1
    assert checked >= FEWEST[ptype][1]


def _record(ptype: str, title: str) -> dict:
    return next(r for r in _records(ptype) if title in r["title"])


def test_every_look_is_drawn_by_a_product_and_every_scale_is_a_looks():
    used = {textured_looks.look(rec) for ptype in FEWEST for rec in _records(ptype)}
    drawings = set(jar_goods_looks.drawings())
    assert used == drawings
    scaled = set(jar_goods_looks.BOTTOMS) | set(jar_goods_looks.PACK_BOTTOMS)
    assert scaled and scaled <= drawings
    assert jar_goods_looks.LEVEL and drawings >= jar_goods_looks.LEVEL


@pytest.mark.parametrize(
    ("ptype", "title", "look"),
    [
        ("Coffee", "Brisk Medium Roast Instant Coffee", "instant coffee"),
        ("Coffee", "Bubbly Colombian Ground Coffee", "ground coffee"),
        ("Coffee", "Cheery Hazelnut Flavored Ground Coffee", "hazelnut coffee"),
        ("Seasoning", "Smoky Steak Rub", "rub shaker"),
        ("Seasoning", "Black Pepper, Whole Peppercorns", "peppercorns"),
        ("Scented Candle", "Garden Shed Candle", "jar candle"),
        ("Scented Candle", "Tool Shed Candle", "candle trio"),
        ("Jam", "Strawberry Jam", None),
    ],
)
def test_a_look_is_read_from_the_type_and_the_words_of_the_title(ptype, title, look):
    rec = {"product_type": ptype, "title": title, "drawing": {"shape": "jar"}}
    assert textured_looks.look(rec) == look


def test_a_type_sold_in_another_shape_keeps_that_shapes_drawing():
    for shape in ("bottle", "tin", "box", "trigger_spray"):
        rec = {"product_type": "Coffee", "title": "Ground Coffee", "drawing": {"shape": shape}}
        assert textured_looks.look(rec) is None, shape


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_product_shows_its_color_and_its_label(ptype):
    checked = 0
    for rec in _records(ptype):
        label = rec["drawing"].get("label")
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            svg = _svg(rec, sku)
            base = image_release.colorway_drawing(rec, sku)["base"]
            assert f'fill="{base}"' in svg, (rec["title"], base)
            assert not label or f">{label}</text>" in svg, (rec["title"], label)
            checked += 1
    assert checked >= FEWEST[ptype][1]


@pytest.mark.parametrize(
    ("ptype", "title", "scales"),
    [
        ("Storage Jar", "Glass Storage Jar", 3),
        ("Scented Candle", "Lavender Soy", 2),
        ("Coffee", "Medium Roast Instant", 2),
        ("Seasoning", "Smoky Steak Rub", 2),
    ],
)
def test_each_size_of_a_line_is_drawn_larger_than_the_one_before(ptype, title, scales):
    rec = _record(ptype, title)
    fills = [pf.measure(_svg(rec, sku), pf.TURN_AREA).cover for sku in rec["skus"]]
    assert len(fills) == scales
    assert fills == sorted(set(fills)), fills


@pytest.mark.parametrize(
    ("ptype", "title", "part", "count"),
    [
        ("Scented Candle", "Three-Wick Candle", 'fill="#fff0b0"', 3),
        ("Scented Candle", "Fresh Linen Candle Gift Set", 'class="item"', 3),
        ("Scented Candle", "Tool Shed Candle", 'class="item"', 3),
        ("Air Freshener", "Reed Diffuser", 'class="reed"', 8),
    ],
)
def test_a_product_shows_as_many_as_its_record_says(ptype, title, part, count):
    rec = _record(ptype, title)
    assert _svg(rec, rec["skus"][0]).count(part) == count


def test_a_jar_drawn_lit_or_open_stands_level_and_a_closed_one_keeps_its_tilt():
    candles, coffee = _records("Scented Candle"), _records("Coffee")
    assert {orientation.level_because(rec) for rec in candles} == {"open"}
    assert {orientation.drawn_angle(rec) for rec in candles} == {0}
    assert {orientation.level_because(rec) for rec in coffee} == {None}
    assert len({orientation.drawn_angle(rec) for rec in coffee}) > 1


def test_a_coffee_whose_color_is_its_packs_is_still_brown_in_the_jar():
    rec = _record("Coffee", "Without the Buzz")
    svg = _svg(rec, rec["skus"][0])
    decaf = _record("Coffee", "Decaf Instant Coffee with")
    assert decaf["drawing"]["base"] == "#7a5a3a"
    assert 'id="granule-7a5a3a"' in _svg(decaf, decaf["skus"][0])
    assert 'fill="#5a3a26"' in svg and 'id="granule-5a3a26"' in svg
    assert 'id="granule-d9782e"' not in svg


@pytest.mark.parametrize("form", kit_packs.JARS)
def test_bath_salts_fill_half_the_area_in_every_form_and_lid_a_line_can_have(form):
    outlines = set()
    assert kit_packs.LIDS, "a jar has lids"
    for top in kit_packs.LIDS:
        params = {
            "look": "bath salts", "form": form, "top": top,
            "emblem": "dot", "top_color": "#123456", "trim": "#654321",
        }  # fmt: skip
        fill = kit.Fill("solid", "#2a7f80", "#ffffff")
        svg = kit.render("jar", fill, "Bath Salts", params=params)
        got = pf.measure(svg, pf.TURN_AREA)
        assert got.cover >= FLOOR and got.highlight and got.shadow, (top, got)
        assert sheet_extent.overrun(svg) == 0, top
        assert 'fill="#123456"' in svg and 'fill="#654321"' in svg, top
        outlines.add(svg)
    assert len(outlines) == len(kit_packs.LIDS)


def test_a_grain_repeats_without_a_seam():
    """A mark that crosses an edge of the tile comes in again at the opposite one."""
    parts = kit_dry_jar_parts
    tile = parts.grain("seam", 40, 5, (("#112233", parts.dot(3.0)),), 4)
    marks = {(float(x), float(y)) for x, y in re.findall(r"M(-?[\d.]+),(-?[\d.]+) a", tile)}
    over = [(x, y) for x, y in marks if x < 0]
    assert over
    for x, y in over:
        assert any(abs(a - x - 40) < 0.11 and abs(b - y) < 0.11 for a, b in marks), (x, y)


def test_a_mark_is_drawn_round_its_place():
    parts = kit_dry_jar_parts
    d = parts.chunk(5.0)(random.Random(1), 100, 50)
    points = [(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", d)]
    assert len(points) == 5
    assert max(abs(x - 100) for x, _ in points) < 8 and max(abs(y - 50) for _, y in points) < 8
    assert min(x for x, _ in points) < 100 < max(x for x, _ in points)


def test_the_two_kits_draw_every_look_and_share_none():
    goods, scents = set(kit_jar_goods.DRAWINGS), set(kit_jar_scents.DRAWINGS)
    assert goods and scents and not goods & scents
    assert goods | scents == set(jar_goods_looks.drawings())
    assert set(kit_jar_goods.FLAVORS) == {look for look in goods if look.startswith("baby food")}


@pytest.mark.parametrize("emblem", ["banana", "carrot", "porridge", "pear"])
def test_each_flavor_of_baby_food_prints_its_own_picture(emblem):
    titles = {"banana": "Mango", "carrot": "Carrot", "porridge": "Porridge", "pear": "Pear"}
    rec = _record("Baby Food", titles[emblem])
    look = textured_looks.look(rec)
    assert look in kit_jar_goods.FLAVORS
    picture = "".join(kit_jar_goods.FLAVORS[look](200, 218))
    svg = _svg(rec, rec["skus"][0])
    assert picture in svg
    others = {name for name in kit_jar_goods.FLAVORS if name != look}
    assert len(others) == 3
    assert not any("".join(kit_jar_goods.FLAVORS[o](200, 218)) in svg for o in others)


def test_a_candle_prints_a_flame_only_where_it_has_no_word():
    ring = 'r="30" fill="none"'
    assert ring in kit_jar_scents._emblem(200, 253)[1]
    seen = set()
    for rec in _records("Scented Candle"):
        if textured_looks.look(rec) == "jar candle":
            svg = _svg(rec, rec["skus"][0])
            seen.add((bool(rec["drawing"].get("label")), ring in svg))
    assert seen == {(True, False), (False, True)}


def test_lavender_buds_are_only_in_the_lavender_soak():
    seen = {
        rec["title"]: 'id="salt-bud-' in _svg(rec, rec["skus"][0]) for rec in _records("Bath Salts")
    }
    assert [title for title, buds in seen.items() if buds] == ["Relaxing Bath Salts"]


@pytest.mark.parametrize("ptype", ["Scented Candle", "Air Freshener"])
def test_a_scented_jar_prints_its_scent(ptype):
    scents = set()
    for rec in _records(ptype):
        stated = [a["value"] for a in rec["attributes"] if a["key"] == "scent"]
        assert stated, f"{rec['title']} states no scent"
        printed = f">{html.escape(stated[0])}</text>"
        assert rec["skus"], f"{rec['title']} holds no SKU"
        assert printed in _svg(rec, rec["skus"][0]), (rec["title"], printed)
        scents.add(stated[0])
    assert len(scents) >= 5


def test_a_jar_with_no_scent_is_drawn_without_one():
    rec = _record("Scented Candle", "Three-Wick") | {"attributes": []}
    assert jar_goods_looks.params(rec) == {}
    assert _svg(rec, rec["skus"][0]).count("</text>") == 2  # the word and the brand's tag
    coffee = _records("Coffee")[0] | {"attributes": [{"key": "scent", "value": "Rose"}]}
    assert textured_looks.params(coffee) == {"look": "instant coffee"}
    assert jar_goods_looks.params(coffee) == {}


def test_a_grain_draws_each_mark_and_none_past_the_tiles_reach():
    parts = kit_dry_jar_parts
    tile = parts.grain("reach", 40, 5, (("#112233", parts.dot(1.0)),), 4)
    # a dot's path opens at its left edge, up to 1.3 from its center
    marks = [(float(x), float(y)) for x, y in re.findall(r"M(-?[\d.]+),(-?[\d.]+) a", tile)]
    inside = [(x, y) for x, y in marks if 0 <= x < 38 and 0 <= y < 40]
    assert 18 <= len(inside) <= 25
    assert 25 < len(marks) < 60, "each mark once, and again only near an edge"
    assert min(min(m) for m in marks) >= -5.4 and max(max(m) for m in marks) < 44


def test_a_box_is_square_or_rounded():
    assert kit_dry_jar_parts.box(10, 20, 30, 40) == "M10,20 L40,20 L40,60 L10,60 Z"
    rounded = kit_dry_jar_parts.box(10, 20, 30, 40, 5)
    assert rounded.startswith("M15,20 L35,20 Q40,20 40,25") and rounded.count("Q") == 4


def test_the_surface_of_what_a_jar_holds_is_its_own_color_or_a_paler_one():
    own = kit_dry_jar_parts.filled(200, 100, 120, 340, 10, "#804020", top="#abcdef")
    paler = kit_dry_jar_parts.filled(200, 100, 120, 340, 10, "#804020")
    assert 'fill="#804020"' in own[0] and 'fill="#abcdef"' in own[1]
    assert f'fill="{kit._tint("#804020", 0.25)}"' in paler[1]


def test_a_ribbed_lids_ribs_stand_inside_its_edges():
    lid = "".join(kit_dry_jar_parts.screw_lid(200, 100, 40, 90, "#333333", ribs=21))
    # the lid's own side runs down at 100
    ribs = [float(x) for x in re.findall(r"M([\d.]+),[\d.]+ L\1,", lid) if x != "100"]
    assert 15 <= len(ribs) <= 21
    assert 101 < min(ribs) < 115 and 285 < max(ribs) < 299
