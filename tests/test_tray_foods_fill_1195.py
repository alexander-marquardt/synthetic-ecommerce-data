"""Cheese, meat, fish, ready meals, potatoes, cup holders and festive bakes are each drawn as
themselves and fill half the area (#1195).

Six of these types shared one black tray, the steaks had another, and a panettone was the tiered
cake. Every SKU of every built template is rendered on the plain sheet and measured with #1129's
sweep (``picture_fill_1129.measure``), as ``tests/test_textured_looks_1559.py`` does. The drawings
are in ``kit_tray_parts``, ``kit_meat_trays``, ``kit_steak_trays``, ``kit_fish_trays``,
``kit_meal_trays``, ``kit_cheese_packs``, ``kit_tray_goods`` and ``kit_festive_bakes``;
``tray_looks`` says which product gets which."""

from __future__ import annotations

import collections
import functools
import hashlib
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
    kit,
    kit_cheese_packs,
    kit_festive_bakes,
    kit_fish_trays,
    kit_meal_trays,
    kit_meat_trays,
    kit_steak_trays,
    kit_tray_goods,
    kit_tray_parts,
    scale,
    sheet_extent,
    textured_looks,
    tray_looks,
)

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied type cannot
#: pass unseen.
FEWEST = {
    ("Cheese", "tray"): 260,
    ("Meat", "tray"): 220,
    ("Meat", "steak_tray"): 90,
    ("Fish", "tray"): 130,
    ("Ready Meal", "tray"): 260,
    ("Potatoes", "tray"): 4,
    ("Cup Holder", "tray"): 6,
    ("Festive Bake", "cake"): 50,
}
#: A type that shares a shape with one above and keeps its picture: the digest of its pictures.
KEPT = {
    ("Cake", "cake"): "67854a2a269e89292fd6a3faaf367f19bb734075ef5133c383a013f968dcadb3",
    ("Meat Alternative", "tray"): (
        "178c3edf6a4bbe256c59acde0c2b394de5812a093af7fe49f2d6cebb760cbdb7"
    ),
}
STEAKS = "steak_tray"
WORDS = re.compile(r"<text.*?</text>")
IN_A_TRAY = (
    *kit_meat_trays.DRAWINGS,
    *kit_steak_trays.DRAWINGS,
    *kit_fish_trays.DRAWINGS,
    *kit_meal_trays.DRAWINGS,
    *kit_tray_goods.POTATOES,
)


@functools.cache
def _templates(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


def _records() -> list[dict]:
    found = [rec for category in FEWEST for rec in _templates(category)]
    assert found, "no built template"
    return found


_DRAWN: dict[tuple[str, str, bool], str] = {}


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    key = (rec["product_id"], sku["sku"], styled)
    if key not in _DRAWN:
        _DRAWN[key] = image_release.render(rec, sku, styled=styled).decode()
    return _DRAWN[key]


@functools.cache
def _measured(svg: str) -> pf.Measure:
    """One measure per picture less its words, which the measure does not read."""
    return pf.measure(svg, pf.TURN_AREA)


def _look(rec: dict) -> str | None:
    return textured_looks.params(rec).get("look")


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: f"{c[0]} {c[1]}")
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    short, checked = [], 0
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(WORDS.sub("", _svg(rec, sku)))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    assert checked >= FEWEST[category], (category, checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


@pytest.mark.parametrize("category", KEPT, ids=lambda c: c[0])
def test_a_type_that_shares_the_shape_keeps_its_pictures(category):
    digest = hashlib.sha256()
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest() == KEPT[category]


def test_every_food_has_a_look_of_its_own_and_every_drawing_is_used():
    owners = collections.defaultdict(set)
    for rec in _records():
        named = {a["value"] for a in rec["attributes"] if a["key"] in ("flavor", "variety")}
        owners[_look(rec)].add((rec["product_type"], *(named or {rec["title"]})))
    assert None not in owners, owners[None]
    assert {look: foods for look, foods in owners.items() if len(foods) > 1} == {}
    assert set(owners) == set(tray_looks.drawings())


def test_the_drawings_of_every_module_are_registered():
    modules = (
        kit_cheese_packs,
        kit_festive_bakes,
        kit_fish_trays,
        kit_meal_trays,
        kit_meat_trays,
        kit_steak_trays,
        kit_tray_goods,
    )
    drawn = [look for module in modules for look in module.DRAWINGS]
    assert len(drawn) == len(set(drawn)), "two modules draw one look"
    assert (
        set(drawn)
        == set(tray_looks.drawings())
        == set(tray_looks.PACK_BOTTOMS) | {other for _, other in tray_looks.WITHOUT.values()}
    )


@pytest.mark.parametrize(
    ("ptype", "shape", "title", "look"),
    [
        ("Cheese", "tray", "Own Range Vegan Cheddar Style", "vegan block"),
        ("Cheese", "tray", "A Cheese of No Listed Kind", "cheddar block"),
        ("Meat", "steak_tray", "British Beef T-Bone Steak", "t-bone"),
        ("Fish", "tray", "Baked Cod Fillets", "baked cod"),
        ("Festive Bake", "cake", "Cherry & Orange Christmas Pudding", "christmas pudding"),
        ("Cake", "cake", "Lemon Drizzle Cake", "iced"),
        ("Meat Alternative", "tray", "Plant Based Smoked Bacon", None),
        ("Fish", "box", "Cod Loins", None),
    ],
)
def test_a_look_is_read_from_the_type_and_the_words_of_the_title(ptype, shape, title, look):
    rec = {"product_type": ptype, "title": title, "drawing": {"shape": shape, "label": None}}
    assert textured_looks.params(rec) == ({"look": look} if look else {})


def test_a_dish_shows_vegetables_only_where_its_ingredients_list_them():
    beans = 'stroke="#3f7d2c"'
    seen: collections.Counter = collections.Counter()
    for rec in _templates(("Ready Meal", "tray")):
        if "Thai Green Curry" in rec["title"]:
            listed = "green beans" in rec["ingredients"]
            assert (beans in _svg(rec, rec["skus"][0])) == listed, rec["title"]
            seen[listed] += 1
    assert seen[True] >= 20 and seen[False] >= 1, seen


def test_a_pack_of_two_steaks_shows_two_on_one_tray():
    seen: collections.Counter = collections.Counter()
    for rec in _templates(("Meat", STEAKS)):
        assert rec["skus"], rec["title"]
        for sku in rec["skus"]:
            svg = _svg(rec, sku)
            assert svg.count('class="steak"') == sku["units_per_pack"], (rec["title"], sku)
            assert "<use" not in svg, "the pack is one tray, not copies of it"
            seen[sku["units_per_pack"]] += 1
    assert set(seen) == {1, 2}


def test_the_jacket_potatoes_are_the_four_of_the_record():
    rec = next(r for r in _templates(("Potatoes", "tray")) if r["title"] == "Jacket Potatoes")
    assert rec["description"].startswith("Four large")
    assert len(kit_tray_goods.POTATOES[str(_look(rec))][0]) == 4


def test_every_product_and_every_pack_has_a_picture_of_its_own():
    pictures = collections.defaultdict(set)
    for rec in _records():
        assert rec["skus"], rec["title"]
        for sku in rec["skus"]:
            pictures[_svg(rec, sku)].add(sku["sku"])
    assert len(pictures) >= 1000
    assert [skus for skus in pictures.values() if len(skus) > 1] == []


def test_a_labeled_pack_wears_its_brands_color_and_prints_its_label():
    trims = collections.defaultdict(set)
    for rec in _records():
        label = rec["drawing"]["label"]
        svg = _svg(rec, rec["skus"][0])
        trim = textured_looks.params(rec).get("trim")
        assert bool(trim) == bool(label), rec["title"]
        if label:
            assert f">{label.replace('&', '&amp;')}</text>" in svg, rec["title"]
            assert f'fill="{trim}"' in svg, rec["title"]
            trims[rec["brand"]].add(trim)
        else:
            assert svg.count("<text") == 1, f"{rec['title']}: only the brand's own tag"
    assert len(trims) >= 7
    assert all(len(colors) == 1 for colors in trims.values())
    assert len(set().union(*trims.values())) == len(trims), "two brands share a band"


def test_a_label_is_drawn_only_where_there_is_one():
    assert kit_tray_parts.card(0, 0, 100, 60, None, 30, "#112233") == []
    assert "#112233" in "".join(kit_tray_parts.card(0, 0, 100, 60, "Mince", 30, "#112233"))


def test_a_smaller_pack_is_drawn_smaller():
    checked = 0
    for rec in _records():
        scales = [export.drawing_spec(rec, s).get("pack_scale", 1.0) for s in rec["skus"]]
        weights = [s.get("net_weight_g", 0) for s in rec["skus"]]
        if len(set(weights)) > 1:
            assert max(scales) == 1.0 and 0.8 <= min(scales) < 0.95, (rec["title"], scales)
            assert weights.index(min(weights)) == scales.index(min(scales)), rec["title"]
            checked += 1
    assert checked >= 500


def test_the_cup_holder_is_painted_in_each_of_its_colors():
    (rec,) = _templates(("Cup Holder", "tray"))
    hexes = {c["color"]: c["hex"] for c in rec["color_options"]}
    assert len(rec["skus"]) == len(hexes) == 6
    for sku in rec["skus"]:
        assert _svg(rec, sku).count(f'fill="{hexes[sku["color"]]}"') >= 4, sku["color"]


def test_every_picture_stays_on_the_sheet_and_clear_of_its_brands_logo():
    checked = 0
    packs: dict = {}  # one product of each look and brand: the rest differ in their words
    for rec in _records():
        packs.setdefault((_look(rec), rec["brand"]), rec)
    assert packs
    for rec in packs.values():
        assert rec["skus"], rec["title"]
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        for sku in rec["skus"]:
            for styled in (False, True):
                svg = _svg(rec, sku, styled)
                box = sheet_extent.reach(svg)
                assert box is not None, rec["title"]
                assert min(box[:2]) >= 0 and max(box[2:]) <= kit.SIZE, (rec["title"], styled, box)
            if style.mark != house_styles.NO_MARK:
                top, bottom = house_styles.reach(style, rec["brand"])
                product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
                own = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{product}</svg>')
                assert own is not None
                assert own[1] >= top - 0.06, (rec["title"], own, top)
                assert own[3] <= kit.SIZE - bottom + 0.06, (rec["title"], own, bottom)
                checked += 1
    assert checked >= 120


@pytest.mark.parametrize("look", sorted(IN_A_TRAY))
def test_the_food_lies_inside_its_tray(look):
    """The tray's rim holds everything drawn after it, so no fillet hangs over the side."""
    drawn = tray_looks.drawings()[look]("#b04a3a", kit.Fill("solid", "#b04a3a"), None)
    box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{"".join(drawn[5:])}</svg>')
    assert box is not None
    assert box[0] >= 34 and box[1] >= 50 and box[2] <= 366 and box[3] <= 335, box
