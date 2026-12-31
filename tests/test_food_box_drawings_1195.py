"""What each food carton, roll and wrapper draws, from hand-written records with no build (#1195).

``tests/test_food_boxes_fill_1195.py`` holds the built SKUs to their fill. Here each food is drawn
alone: by ``foodbox_looks``, ``kit_foodbox_packs``, ``kit_foodbox_parts``, ``kit_foodbox_foods``,
``kit_foodbox_fruit`` and ``kit_foodbox_pasta``, through ``textured_looks``, ``orientation``,
``export`` and ``pack_copies``."""

from __future__ import annotations

import hashlib
import re

import pytest

from synthetic_ecommerce_data.domains.retail import (
    export,
    foodbox_looks,
    kit,
    kit_foodbox_packs,
    kit_foodbox_parts,
    kit_foodbox_pasta,
    orientation,
    pack_copies,
    pack_scale,
    sheet_extent,
    textured_looks,
)

SHAPES = {ptype: shape for ptype, shape in foodbox_looks.LOOKS}


def _rec(ptype: str, title: str, skus: list[dict] | None = None, **extra) -> dict:
    drawing = {"shape": SHAPES[ptype], "pattern": "solid", "base": "#c9a34a", "accent": "#ffffff"}
    return {
        "product_id": "T-1",
        "product_type": ptype,
        "title": title,
        "brand": "Pantry Mill",
        "category_path": ["Food & Drink"],
        "drawing": drawing | {"label": None},
        "skus": skus or [{"sku": "1"}],
    } | extra


def _draw(ptype: str, food: str, base: str = "#c9a34a", label: str | None = "Food", **own) -> str:
    """The pack of ``ptype`` as the kit draws it, its range's name on it."""
    fill = kit.Fill("solid", base, "#ffffff")
    draw = foodbox_looks.drawings()[foodbox_looks.LOOKS[ptype, SHAPES[ptype]]]
    params = {"food": food, "line": "Finest Oven Baked"} | own
    return "".join(kit._drawn(draw, base, fill, label, params))


#: Each type's drawings: every food, on a pale and a dark pack, with and without a size, a brand
#: and a count, and as one item of a multipack. The digest changes with any line of any of them.
DRAWN = {
    "Biscuits": "0da38e350b4be079",
    "Cereal Bar": "2ce36650b9f21886",
    "Juice": "65f2d28982bb6781",
    "Cereal": "baf31de6f9cbf33a",
    "Porridge": "e44cdee1b0ada541",
    "Free From Snack": "f8f2eb4e23d8dc47",
    "Pasta": "b29b948ca720eae0",
    "Chips": "17289fee0d0aaeea",
    "Snack Bar": "6608c9ac5f19a3f6",
}


def _variants(ptype: str) -> list[str]:
    """Every food of ``ptype`` with all its record can state, then its first food's other packs."""
    foods = list(dict.fromkeys(food for _, food in foodbox_looks.KINDS[ptype]))
    full = {"name": "Golden Twice Baked", "size": "500g", "brand": "Freshfold"}
    long = {"size": "1kg", "name": "Black Conchigliette Organic Pasta"}
    out = [_draw(ptype, food, **full) for food in foods]
    out += [
        _draw(ptype, foods[0]),
        _draw(ptype, foods[0], base="#3b2416", **full),
        _draw(ptype, foods[-1], **full | long),
        _draw(ptype, foods[-1], **full, one="yes"),
        _draw(ptype, foods[0], base="#3b2416", one="yes"),
        _draw(ptype, foods[0], **full, holds="5"),
    ]
    return out


@pytest.mark.parametrize("ptype", SHAPES)
def test_every_food_of_a_type_is_drawn_and_no_two_alike(ptype):
    foods = {food for _, food in foodbox_looks.KINDS[ptype]}
    assert foods
    drawn = {re.sub(r"\s", "", _draw(ptype, food)) for food in foods}
    assert len(drawn) == len(foods)


@pytest.mark.parametrize("ptype", SHAPES)
def test_the_drawings_are_the_ones_that_were_looked_at(ptype):
    """A change to a drawing is meant, and is looked at: then its digest here is written again."""
    digest = hashlib.sha256("\n".join(_variants(ptype)).encode()).hexdigest()[:16]
    assert digest == DRAWN[ptype]


@pytest.mark.parametrize("ptype", SHAPES)
def test_no_drawing_leaves_the_area_a_product_stands_in(ptype):
    drawn = _variants(ptype)
    assert len(drawn) >= 7
    for parts in drawn:
        box = sheet_extent.reach(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{parts}</svg>'
        )
        assert box is not None
        assert box[0] >= 12 and box[1] >= 20 and box[2] <= 388 and box[3] <= 372, box


@pytest.mark.parametrize(
    ("ptype", "title", "flavor", "food"),
    [
        ("Biscuits", "Fair Biscuits", "Milk Chocolate Digestive", "chocolate digestive"),
        ("Biscuits", "Fair Biscuits", "Chocolate & Orange Cookies", "chocolate orange"),
        ("Biscuits", "Fair Biscuits", "Orange Shortbread", "orange shortbread"),
        ("Biscuits", "Fair Biscuits", "Shortbread", "shortbread"),
        ("Biscuits", "Fair Biscuits", "Chocolate Chip", "chocolate chip"),
        ("Cereal Bar", "Fair Cereal Bars", "Oat & Honey", "oat and honey"),
        ("Cereal Bar", "Hayloft Honey Oat Bars", "Honey", "honey"),
        ("Juice", "Blood Orange Juice, 1L", "", "blood orange"),
        ("Juice", "Fair Juice", "Orange with Bits", "orange with bits"),
        ("Juice", "Fair Juice", "Smooth Orange", "orange"),
        ("Juice", "Pressed Apple Juice, 1 L", "", "cloudy apple"),
        ("Juice", "Fair Juice", "White Grape Juice", "white grape"),
        ("Cereal", "Raspberries and Almond Granola", "", "raspberry almond granola"),
        ("Cereal", "Fair Cereal", "Coconut Granola", "coconut granola"),
        ("Porridge", "Fair Porridge", "Apple & Blueberry", "apple and blueberry"),
        ("Porridge", "Fair Porridge", "Apple & Cinnamon", "apple and cinnamon"),
        ("Porridge", "Red Linnet Porridge Oats", "", "original"),
        ("Free From Snack", "Free From Oat Cookies", "Oat Cookies", "oat cookie"),
        ("Pasta", "Black Bow Tie Pasta", "", "farfalle"),
        ("Pasta", "Penne Pasta", "", "penne"),
        ("Chips", "Thick Cut Chunky Chips", "", "thick"),
        ("Chips", "Straight Cut Oven Chips", "", "straight"),
        ("Snack Bar", "Bananas and Honey Oat Bars", "", "banana"),
    ],
)
def test_the_food_is_read_from_the_flavor_or_the_title(ptype, title, flavor, food):
    sku = {"sku": "1"} | ({"flavor": flavor} if flavor else {})
    assert foodbox_looks.kind(_rec(ptype, title), sku) == food


def test_a_title_that_leaves_its_food_out_is_read_with_its_description():
    rec = _rec("Snack Bar", "Oat Bar Multipack", description="Oat bars with dried strawberries.")
    assert foodbox_looks.kind(rec, rec["skus"][0]) == "strawberry"
    assert foodbox_looks.kind(rec | {"description": None}, rec["skus"][0]) == "oat"
    told = _rec("Biscuits", "Fair Biscuits", description="Includes Ginger Snap.")
    assert foodbox_looks.kind(told, {"flavor": "Chocolate Chip"}) == "chocolate chip"


def test_the_name_leaves_out_the_brand_and_the_size():
    assert foodbox_looks.name(_rec("Juice", "Blood Orange Juice, 1L"), {}) == "Blood Orange Juice"
    assert foodbox_looks.name(_rec("Porridge", "Pantry Mill Porridge Oats"), {}) == "Porridge Oats"
    assert foodbox_looks.name(_rec("Juice", "Juice"), {"flavor": "Apple"}) == "Apple"


@pytest.mark.parametrize(
    ("sku", "title", "description", "size"),
    [
        ({"pack_size": "3 x 150g"}, "Biscuits", "", "150g"),
        ({"pack_size": "1.75L"}, "Juice", "In a 1 litre carton.", "1.75L"),
        ({"size": "500g"}, "Pasta", "", "500g"),
        ({}, "Pressed Apple Juice, 1 L", None, "1L"),
        ({}, "Juice", "In a 1 litre carton.", "1L"),
        ({}, "Smoothie", "In a 750ml carton.", "750ml"),
        ({}, "Penne Pasta", "Cooks in ten minutes.", ""),
    ],
)
def test_the_size_is_the_one_the_record_states(sku, title, description, size):
    assert foodbox_looks.size(_rec("Juice", title, description=description), sku) == size


def test_a_sku_is_told_what_its_record_states_and_nothing_else():
    rec = _rec("Snack Bar", "Bananas Oat Bars", description="Oat bars, in a box of 5.")
    assert foodbox_looks.params(rec, rec["skus"][0]) == {
        "food": "banana", "name": "Bananas Oat Bars", "brand": "Pantry Mill", "holds": "5",
    }  # fmt: skip
    pack = {"sku": "1", "flavor": "Lemon Puff", "pack_size": "3 x 150g", "units_per_pack": 3}
    rec = _rec("Biscuits", "Biscuits", [pack])
    assert foodbox_looks.params(rec, pack) == {
        "food": "lemon puff", "name": "Lemon Puff", "size": "150g", "brand": "Pantry Mill",
        "one": "yes",
    }  # fmt: skip
    assert "one" not in foodbox_looks.params(rec, pack | {"units_per_pack": 1})
    assert foodbox_looks.params(rec, pack | {"units_per_pack": 2})["one"] == "yes"
    spec = export.drawing_spec(rec, pack)
    assert spec["params"]["look"] == "biscuit roll" and spec["params"]["food"] == "lemon puff"
    assert spec["pack_count"] == 3


def test_a_type_with_no_look_keeps_its_flat_pack():
    rec = _rec("Chips", "Lunch Box") | {"product_type": "Lunch Box"}
    assert foodbox_looks.look(rec) is None and textured_looks.look(rec) is None
    assert foodbox_looks.params(rec, rec["skus"][0]) == {}
    assert "params" not in export.drawing_spec(rec, rec["skus"][0])
    assert not foodbox_looks.level(rec)


def test_a_smaller_size_is_drawn_between_its_looks_bottom_and_full_size():
    sizes = [{"sku": str(g), "net_weight_g": g} for g in (375, 500, 750)]
    rec = _rec("Cereal", "Corn Flakes", sizes)
    small, middle, large = (pack_scale.factor(rec, s) for s in sizes)
    assert small and middle and foodbox_looks.PACK_BOTTOMS["cereal box"] < small < middle < 1
    assert large is None


def test_food_lying_before_its_pack_and_bars_in_an_open_box_are_level():
    level = {
        ("Biscuits", "Ginger Snap Biscuits", ""): True,
        ("Pasta", "Spaghetti", ""): True,
        ("Pasta", "Penne Pasta", ""): False,
        ("Snack Bar", "Oat Bars", "In a box of 5."): True,
        ("Snack Bar", "Oat Bars", "For lunchboxes."): False,
        ("Cereal", "Corn Flakes", ""): False,
    }
    got = {key: foodbox_looks.level(_rec(*key[:2], description=key[2])) for key in level}
    assert got == level
    because = {key: orientation.level_because(_rec(*key[:2], description=key[2])) for key in level}
    assert because == {key: "loose" if stands else None for key, stands in level.items()}


def test_the_bars_of_a_pack_lie_in_a_column_each_whole():
    got = pack_copies._stack(3, 100.0, 50.0)
    assert [size for _, _, size in got] == [1.0, 1.0, 1.0]
    assert [y for _, y, _ in got] == [0.0, -51.0, -102.0]
    assert [round(x, 3) for x, _, _ in got] == [1.2, -1.2, 1.2]
    body = kit_foodbox_packs.bar_wrapper("#c9a34a", kit.Fill("solid", "#c9a34a"), None, one="yes")
    laid = pack_copies.layout("".join(body), body, 5, "#c9a34a", "t", "bar")
    rows = [float(y) for y in re.findall(r"pack-copy.*?translate\(\S+ (\S+)\)", laid)]
    assert len(rows) == 5 and rows == sorted(rows)
    steps = [b - a for a, b in zip(rows, rows[1:], strict=False)]
    assert max(steps) - min(steps) < 0.1


def test_the_words_of_a_pack_say_each_word_once():
    rows = kit_foodbox_parts.names("Bran Flakes", "Flakes Cereal", 40, "#000000", 9)
    assert [text for text, _, _ in rows] == ["Bran", "Flakes", "Cereal"]
    assert [size for _, size, _ in rows] == [40, 40, 40 * 0.62]
    bare = kit_foodbox_parts.names("", "Cereal", 40, "#000000")
    assert [(text, size) for text, size, _ in bare] == [("Cereal", 40)]
    assert kit_foodbox_packs._pasta_name("Penne Durum Wheat Pasta") == "Penne"
    assert kit_foodbox_packs._pasta_name("Spaghetti") == "Spaghetti"
    said = kit_foodbox_parts.say(
        [("Wide words here", 40, "#000"), ("Small", 40, "#000")], 0, 0, 96, 90
    )
    sizes = re.findall(r'font-size="([\d.]+)"', "".join(said))
    assert sizes == ["10.0", "10.0"], "rows of one size stay one size"


def test_a_pack_with_no_brand_and_no_size_prints_neither():
    assert kit_foodbox_parts.seal("", 0, 0, 40) == []
    assert kit_foodbox_parts.weight("", 0, 0, 60, "#ffffff") == []
    assert kit_foodbox_parts.house("No Such Brand", "#808080") == "#464646"


def test_black_pasta_is_black_and_a_box_of_five_holds_five_bars():
    black = _draw("Pasta", "farfalle", name="Black Bow Tie Pasta")
    assert kit_foodbox_pasta.INKED in black and kit_foodbox_pasta.DURUM not in black
    assert kit_foodbox_pasta.DURUM in _draw("Pasta", "farfalle", name="Farfalle Pasta")
    held = _draw("Snack Bar", "banana", holds="4")
    assert held.count('foodbox-flavor-0"') == 4 and ">4 BARS<" in held
    assert "BARS" not in _draw("Snack Bar", "banana")
