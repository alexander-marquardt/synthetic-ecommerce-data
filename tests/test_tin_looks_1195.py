"""Which drawing a tin gets, and what each drawing prints and holds (#1195).

No catalog is built here: the records are written by hand, so a defect in :mod:`tin_looks`,
:mod:`textured_looks`, :mod:`orientation`, :mod:`kit_tin_parts`, :mod:`kit_tin_foods`,
:mod:`kit_tin_food_pictures`, :mod:`kit_tin_goods` or :mod:`kit_tin_shoe_care` fails in seconds.
``tests/test_tins_fill_1195.py`` holds the built catalog's SKUs."""

from __future__ import annotations

import hashlib
import re

import pytest

from synthetic_ecommerce_data.domains.retail import (
    kit,
    kit_tin_food_pictures,
    kit_tin_foods,
    kit_tin_goods,
    kit_tin_parts,
    kit_tin_shoe_care,
    orientation,
    pack_scale,
    sheet_extent,
    textured_looks,
    tin_looks,
)

#: The shape's own flat can, which a product type with no look keeps: the digest of its picture.
PLAIN = "c0b459b23b1df822bee78954b059ad17133f564d784fa51b8598974967eaf544"
BRANDS = ("Copper Hill Preserves", "Hearth & Table", "Pantry Mill", "Olivar Grove", "Green Harrow")
#: Look -> words its picture prints where the record gives no label.
PRINTED = {
    "can": "Tinned Food",
    "can, leek soup": "Leek & Potato soup",
    "can, stewed apples": "Stewed Apples in syrup",
    "fish can, steaks in brine": "Tuna Steaks in brine",
    "sardine tin": "Sardines in olive oil",
    "oil tin": "Olive Oil Extra Virgin ITALIAN Italian",
    "paint, ceiling": "Ceiling Paint Cool White",
    "tea caddy": "Tea Assam loose leaf",
    "tea gift tin": "Tea Jasmine Green 20 silk pyramid bags",
    "tea pouch": "Tea Rooibos loose tea",
    "coffee tin": "Coffee Colombian ground, medium roast",
    "decaf coffee tin": "Coffee Without the Buzz ground, medium roast",
    "candle refill": "Candle Refill",
    "tin candle, mint": "Sea Salt and Mint soy wax candle",
    "softening cream": "Softening Cream for knitwear",
    "polish tin, boot": "Boot Polish black",
    "cream tin, brogue": "Shoe Cream neutral",
    "shine sponge": "Quick Shine",
    "boot polish kit": "Polish black Polish neutral Polish brown",
    "running shoes kit": "Cleaning Gel",
    "trainer foam kit": "Foam Cleaner canvas and mesh",
    "sole whitening kit": "Sole Whitening Paste",
    "trainer kit tin": "Trainer Cleaning Kit",
}
#: Look -> how many things of a kit it draws; every other look is one thing.
ITEMS = {
    "boot polish kit": 4,
    "cream tin, brogue": 2,
    "leather boots kit": 3,
    "running shoes kit": 3,
    "sole whitening kit": 2,
    "trainer foam kit": 2,
}


def _rec(ptype: str, title: str, **more: object) -> dict:
    return {"product_type": ptype, "title": title, "brand": "X", "drawing": {"shape": "tin"}} | more


def _svg(look: str, base: str = "#7fb3a8", label: str | None = None, **params: str) -> str:
    """The look on the plain sheet; a drawing that cannot be made fails here, by its error."""
    try:
        svg = kit.render(
            "tin", kit.Fill("solid", base, "#d4af37"), label, params={"look": look} | params
        )
    except Exception as error:  # noqa: BLE001 -- whatever it is, the picture is not drawn
        svg = repr(error)
    assert svg.startswith("<svg"), (look, svg)
    return svg


def _words(svg: str) -> str:
    return " ".join(re.findall(r">([^<>]+)</text>", svg)).replace("&amp;", "&")


@pytest.mark.parametrize(
    ("ptype", "title", "look"),
    [
        ("Tinned Food", "Finest Family Baked Beans with Real Tomato", "can, baked beans"),
        ("Tinned Food", "Finest Chopped Tomatoes with Basil", "can, chopped tomatoes"),
        ("Tinned Food", "Tomatoes in Tomato Juice", "can, tomatoes in juice"),
        ("Tinned Food", "Roasted Tomatoes Soup, 400g", "can, tomato soup"),
        ("Tinned Food", "Sardines in Olive Oil", "sardine tin"),
        ("Tinned Food", "Tuna in Olive Oil", "fish can, tuna in oil"),
        ("Tinned Food", "Generous Tuna in Spring Water", "fish can, tuna in water"),
        ("Tinned Food", "Tinned Food of No Listed Kind", "can"),
        ("Tea", "Rooibos Loose Tea Pouch, 250g", "tea pouch"),
        ("Shoe Polish", "Quick Shine Sponge", "shine sponge"),
        ("Paint", "Matt Emulsion, White", "paint, matt emulsion"),
        ("Paint", "Soft White Matt Emulsion Paint, 2.5L", "paint, wall emulsion"),
    ],
)
def test_a_look_is_read_from_the_words_of_the_title(ptype, title, look):
    rec = _rec(ptype, title)
    assert textured_looks.look(rec) == look
    assert (textured_looks.params(rec) or {}).get("look") == look
    assert textured_looks.drawing({"look": look}) is not None


def test_every_look_has_a_drawing_and_every_drawing_a_look():
    named = {look for rows in tin_looks.LOOKS.values() for _, look in rows}
    assert set(tin_looks.drawings() or ()) == named and len(named) == 53
    assert {rows[-1][0] for rows in tin_looks.LOOKS.values()} == {""}, "any other product"
    assert set(kit_tin_shoe_care.DRAWINGS) | set(kit_tin_goods.DRAWINGS) < named


def test_a_type_with_no_look_keeps_the_flat_can():
    rec = _rec("Biscuits", "A Tin of Biscuits, 400g")
    assert tin_looks.look(rec) is None
    assert tin_looks.params(rec) == {}
    assert textured_looks.params(rec) == {}
    svg = kit.render("tin", kit.Fill("solid", "#7fb3a8", "#1c7c7d"), "Tin")
    assert hashlib.sha256(svg.encode()).hexdigest() == PLAIN


def test_a_listed_type_in_another_shape_gets_no_tin():
    assert textured_looks.look(_rec("Coffee", "Ground Coffee", drawing={"shape": "box"})) is None
    tee = _rec("T-Shirt", "Tee, 200g", drawing={"shape": "tshirt"})
    assert textured_looks.params(tee) == {"look": "jersey"}


@pytest.mark.parametrize(
    ("title", "description", "size"),
    [
        ("Beans, 298g", "A 400g tin.", "298g"),
        ("Beans", "A tin. Available as 400g and 4 x 400g.", "400g"),
        ("Caddy", "A 125 g caddy.", "125 g"),
        ("Paint, 2.5L", None, "2.5L"),
        ("Candle", "About 15 hours of burn time.", ""),
        ("Beans", None, ""),
    ],
)
def test_the_size_is_the_one_the_record_states_first(title, description, size):
    rec = _rec("Tinned Food", title, description=description)
    assert tin_looks.size(rec) == size
    printed = tin_looks.params(rec)
    assert printed == ({"size": size} if size else {}) | {"trim": tin_looks.trim("X")}


def test_only_a_food_has_a_brands_border_and_only_a_scent_is_printed():
    scented = [{"key": "material", "value": "Soy wax"}, {"key": "scent", "value": "Sage"}]
    candle = _rec("Scented Candle", "Sage Travel Tin Candle", attributes=scented)
    assert textured_looks.params(candle) == {"look": "travel candle, herbs", "scent": "Sage"}
    assert ">Sage</text>" in _svg("travel candle, herbs", scent="Sage")


def test_the_five_food_brands_have_five_borders():
    trims = [tin_looks.trim(brand) for brand in BRANDS]
    assert len(set(trims)) == len(BRANDS) and set(trims) <= set(tin_looks.TRIMS)
    assert set(tin_looks.TRIMS) == set(kit_tin_parts.TRIMS)
    pictures = {_svg("can, chickpeas", trim=trim) for trim in tin_looks.TRIMS}
    assert len(pictures) == len(tin_looks.TRIMS) == 6


def test_an_open_tin_and_a_kit_are_not_turned():
    candle = _rec("Scented Candle", "Amber and Oak Scented Candle", category_path=["Home"])
    assert orientation.level_because(candle) == "open"
    assert orientation.level_because(candle | {"drawing": {"shape": "jar"}}) is None
    oil = _rec("Olive Oil", "Olive Oil Tin", category_path=["Food & Drink"])
    assert orientation.level_because(oil) is None
    assert set(tin_looks.drawings()) >= tin_looks.LEVEL and len(tin_looks.LEVEL) == 19


def test_the_smaller_sizes_of_a_line_are_drawn_a_little_smaller():
    skus = [{"net_weight_g": g} for g in (50.0, 227.0, 454.0)]
    rec = _rec("Coffee", "Ground Coffee", skus=skus, category_path=["Food & Drink"])
    assert [pack_scale.factor(rec, sku) for sku in skus] == [0.95, 0.974, None]
    assert set(tin_looks.PACK_BOTTOMS) == set(tin_looks.drawings())


@pytest.mark.parametrize("look", sorted(tin_looks.drawings()))
def test_a_drawing_is_on_the_sheet_in_the_records_color_with_its_things(look):
    svg = _svg(look)
    box = sheet_extent.reach(svg)
    assert box is not None and min(box) >= 0 and max(box) <= kit.SIZE
    assert ' fill="#7fb3a8"' in svg
    assert svg.count('class="item"') == ITEMS.get(look, 0)
    assert "None" not in svg
    for word in PRINTED.get(look, "").split():
        assert word in _words(svg).split(), (look, word)


@pytest.mark.parametrize(
    "look", ["can, carrots", "oil tin", "tea caddy", "coffee tin", "tea pouch"]
)
def test_a_label_and_a_size_are_printed_only_where_the_record_has_them(look):
    svg = _svg(look, label="Zest", size="12g")
    assert {"Zest", "12g"} <= set(_words(svg).split())
    assert "12g" not in _words(_svg(look, label="Zest"))


def test_the_range_of_a_food_is_printed_under_its_name():
    svg = _svg("can, chickpeas", label="Chickpeas", line="Copper Hill Preserves Generous")
    assert "Chickpeas Copper Hill Preserves Generous" in _words(svg)
    fish = _svg("fish can, tuna in water", label="Tuna", line="Finest", size="400g")
    assert _words(fish).startswith("Tuna in spring water Finest 400g")


def test_a_food_is_pictured_and_a_can_of_no_listed_food_has_no_picture():
    foods = {name: food.picture for name, food in kit_tin_foods.CANS.items() if name != "can"}
    drawn = {"".join(picture()) for picture in foods.values() if picture is not None}
    assert len(foods) == 14 and len(drawn) == 14, "a picture of its own for each food"
    window = kit_tin_parts.oval(200, 144, 86, 49)
    assert window in _svg("can, carrots") and window not in _svg("can")
    assert len("".join(kit_tin_food_pictures.sardines())) > 1000


def test_pale_words_stand_on_a_dark_tin_and_dark_ones_on_a_pale_tin():
    size = re.compile(r'fill="(#[0-9a-f]{6})">400g</text>')
    assert size.findall(_svg("can, carrots", base="#7a1210", size="400g")) == ["#fbf8f0"]
    assert size.findall(_svg("can, carrots", base="#f2c14b", size="400g")) == [kit.INK]
    name = re.compile(r'fill="(#[0-9a-f]{6})">Shoe Polish</text>')
    assert name.findall(_svg("polish tin, shoe", base="#2a2a2e")) == ["#fbf8f0"]
    assert name.findall(_svg("polish tin, shoe", base="#efe8d8")) != ["#fbf8f0"]


def test_a_small_paint_tin_has_no_handle():
    rivet = "A2.6,3.6 "  # each of the two ears the handle hangs from has one
    assert _svg("paint, gloss", size="5L").count(rivet) == 4
    assert _svg("paint, gloss", size="750ml").count(rivet) == 0


def test_text_is_broken_between_words_into_rows():
    assert kit_tin_parts.lines("Copper Hill Preserves Generous", 21) == [
        "Copper Hill Preserves",
        "Generous",
    ]
    assert kit_tin_parts.lines("", 9) == []


def test_the_outlines_of_a_tin():
    assert kit_tin_parts.box(1, 2, 3, 4) == "M1,2 L4,2 L4,6 L1,6 Z"
    assert kit_tin_parts.box(0, 0, 9, 9, 2).count("Q") == 4
    assert kit_tin_parts.oval(5, 5, 3, 2) == "M2,5 A3,2 0 1 1 8,5 A3,2 0 1 1 2,5 Z"
    front, whole = kit_tin_parts.band(5, 3, 2, 0, 9), kit_tin_parts.side(5, 3, 2, 0, 9)
    assert front == "M2,0 A3,2 0 0 0 8,0 L8,9 A3,2 0 0 1 2,9 Z"
    assert whole == "M2,0 A3,2 0 0 1 8,0 L8,9 A3,2 0 0 1 2,9 Z"
    assert kit_tin_parts.hoops(5, 3, 2, (1, 4)) == "M2,1 A3,2 0 0 0 8,1 M2,4 A3,2 0 0 0 8,4"
    bare = kit_tin_parts.steel_lid(5, 5, 50, 9, pull=False)
    assert len(kit_tin_parts.steel_lid(5, 5, 50, 9)) - len(bare) == 6, "its ring pull"
    assert kit_tin_parts.item("a", "b") == '<g class="item">ab</g>'
    assert kit_tin_parts.item("a", at="scale(2)") == '<g class="item" transform="scale(2)">a</g>'


def _size_of(word: str, svg: str) -> float:
    """How large ``word`` is set."""
    found = re.search(rf'font-size="([\d.]+)"[^>]*>{word}</text>', svg)
    assert found, word
    return float(found[1])


def test_a_foods_name_is_set_to_fit_its_can():
    assert _size_of("Chickpeas", _svg("can, chickpeas")) == 30.0
    assert _size_of("Stewed", _svg("can, stewed apples")) == 24.6, "a name on two rows is smaller"
    assert _size_of("Tuna", _svg("fish can, tuna in water")) == 32.0
    assert _size_of("Tuna", _svg("fish can, tuna in oil")) == 25.0, "a lower can"


def test_a_tall_cans_beads_show_through_its_paper():
    faint = 'stroke-opacity="0.126"'
    assert faint in _svg("can, chickpeas") and faint not in _svg("fish can, tuna in water")


def test_a_travel_candle_pictures_its_scent_and_a_dark_polish_has_a_gold_ring():
    shell = kit_tin_goods._shell(0, 0)
    assert shell in _svg("travel candle, sea salt") and shell not in _svg("travel candle, herbs")
    gold = f'stroke="{kit_tin_parts.BRASS}"'
    assert gold in _svg("polish tin, shoe", base="#2a2a2e")
    assert gold not in _svg("polish tin, shoe", base="#efe8d8")
