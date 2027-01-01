"""Drink pictures fill the product area as far as the container's real shape lets them (#1372).

The third round of gen#1372: the wine bottles of ``kit_drinks`` (Champagne, Fortified Wine,
Wine), the beers of ``kit_beer`` (Cider, Perry, Beer) and the soft drinks of ``kit_soft_drinks``
(Ginger Beer, Root Beer, and Soft Drink, which draws the same shape). Every SKU of every built
template is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), as ``tests/test_bath_decor_fill_1372.py`` does for the second
round: it fills half the product area, or the floor named for its container, with a highlight
and a shadow, and no one solid color paints most of it.

THE FLOORS. A single bottle or tall can is drawn as tall as the product area and at its real
proportions, so its width, not its size, sets what it covers: a wine bottle stands about four
times as tall as it is wide and covers under a quarter of the area, as Dish Soap's 1:3 bottle
holds 0.33 under #1213. Each is held at its measured floor, keyed by the shape, the container
and its content in ml; a smaller size of a line keeps the step down of #1127's size rule. A
330ml can and every multipack are held at half the area.

THE BOTTLES OF #1196. The spirits, the mead, the olive oils, the vinegars and the bottled sauces
share the ``bottle`` shape and each has a look of its own (``textured_looks``, drawn by
``kit_spirits_oils``). None needs a floor under half. The other types of the shape keep the bytes
they had until their own slice of #1196 redraws them and takes its line out of :data:`KEPT`."""

from __future__ import annotations

import functools
import hashlib
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit_beer,
    kit_bottle_parts,
    kit_drinks,
    kit_soft_drinks,
    kit_spirits_oils,
    pack_scale,
    scale,
    sheet_extent,
)

#: The types of the slice, by the shape each draws.
TYPES = {
    "wine_bottle": ("Champagne", "Fortified Wine", "Wine"),
    "beer": ("Cider", "Perry", "Beer"),
    "soft_drink": ("Ginger Beer", "Root Beer", "Soft Drink"),
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = 300
FLOOR = 0.50
#: (shape, container, ml) -> its floor, each its measured least share less a margin under 0.01.
#: The reason for each: the container's real width over its height, drawn as tall as the area.
FLOORS = {
    # a wine bottle is about 1:4 and its neck a third of its height; a smaller size steps down
    ("wine_bottle", "bordeaux", 375.0): 0.14,
    ("wine_bottle", "bordeaux", 500.0): 0.15,
    ("wine_bottle", "bordeaux", 750.0): 0.17,
    ("wine_bottle", "bordeaux", 1000.0): 0.20,
    ("wine_bottle", "bordeaux", 1500.0): 0.22,
    ("wine_bottle", "burgundy", 375.0): 0.16,
    ("wine_bottle", "burgundy", 750.0): 0.18,
    ("wine_bottle", "burgundy", 1500.0): 0.23,
    ("wine_bottle", "sparkling", 200.0): 0.19,
    ("wine_bottle", "sparkling", 375.0): 0.15,
    ("wine_bottle", "sparkling", 750.0): 0.17,
    ("wine_bottle", "sparkling", 1500.0): 0.20,
    # a long-necked beer bottle is about 1:3.2
    ("beer", "bottle", 330.0): 0.18,
    ("beer", "bottle", 500.0): 0.18,
    ("beer", "bottle", 750.0): 0.22,
    # a cider's 2L PET bottle is about 1:3.2
    ("beer", "pet", 2000.0): 0.24,
    # a 440ml can is 148 by 66 mm, 1:2.2
    ("beer", "can", 440.0): 0.39,
    # a small glass bottle of ginger beer is about 1:3.6
    ("soft_drink", "glass", 200.0): 0.15,
    ("soft_drink", "glass", 330.0): 0.16,
    # a PET bottle is about 1:3.4; a 500ml beside a 1.5L steps down, and both step down once
    # more beside the 2L of a cola brand (#1462)
    ("soft_drink", "pet", 500.0): 0.17,
    ("soft_drink", "pet", 1000.0): 0.21,
    ("soft_drink", "pet", 1500.0): 0.21,
    ("soft_drink", "pet", 2000.0): 0.24,
}


def _container(shape: str, params: dict[str, str]) -> tuple[str, int, float]:
    """``(container, count, ml)`` of one SKU's drawing params, as the shape's code reads them."""
    if shape == "wine_bottle":
        style = kit_drinks.STYLES[params.get("wine", "red")]
        return style.form, 1, kit_drinks.millilitres(params.get("pack_size", "750ml"))
    pack = kit_drinks.pack_of(params.get("pack_size", ""), params.get("net_volume_ml", ""))
    if shape == "beer":
        return kit_beer.container(pack or "330ml", params.get("sold_in", "can"))
    return kit_soft_drinks.container(pack or "500ml", params.get("small", "can"))


def _floor(shape: str, params: dict[str, str]) -> float:
    form, n, ml = _container(shape, params)
    return FLOOR if n > 1 else FLOORS.get((shape, form, ml), FLOOR)


@functools.cache
def _templates() -> list[dict]:
    return list(scale.templates())


def _skus(shape: str):
    for rec in _templates():
        if rec["drawing"]["shape"] == shape and rec["product_type"] in TYPES[shape]:
            for sku in rec["skus"]:
                yield rec, sku


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    for rec, sku in _skus(shape):
        params = image_release.colorway_drawing(rec, sku)["params"]
        got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
        checked += 1
        if got.cover < _floor(shape, params) or not got.highlight or not got.shadow or got.flat:
            short.append((sku["sku"], _container(shape, params), got))
    assert checked >= FEWEST, (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def test_every_named_floor_is_under_half_and_a_container_the_templates_draw():
    drawn = {
        (shape, *_container(shape, image_release.colorway_drawing(rec, sku)["params"])[::2])
        for shape in TYPES
        for rec, sku in _skus(shape)
    }
    for key, floor in FLOORS.items():
        assert floor < FLOOR, (key, floor)
        assert key in drawn, key


#: #1196: a type sold in a bottle -> the SKUs its built templates hold at least.
BOTTLED = {
    "Gin": 40, "Rum": 30, "Vodka": 30, "Whisky": 45, "Tequila": 25, "Mead": 25,
    "Olive Oil": 18, "Vinegar": 35, "Sauce": 300,
}  # fmt: skip
#: Another type of the shape, or one of these types in another shape -> the digest of its
#: pictures, in the build's order. Skin Tint and Body Lotion are held by
#: ``tests/test_textured_looks_1559.py``.
KEPT = {
    ("Air Freshener", "bottle"): "9733bb63d540e39b006ea2f0169244e38c88a5b1edf5a4dd4f10229a2e2448b8",
    (
        "Bathroom Cleaner",
        "bottle",
    ): "2172b1faf749861f94db1897e5758a8ee21dc92ea42af1a2e2e53772e4e9973d",
    ("Car Polish", "bottle"): "07f35db2679b90e142059ec0da3d54ad20ca9e17bf39620c5c9cd5c960c14808",
    ("Car Shampoo", "bottle"): "e0b8fff2588275aeb2ae03f256db1b510d3b1b51ed624fe6286b30987f09e1a3",
    ("Car Wax", "bottle"): "66726061236b483515cf72f65d7f5d5022762aedc921f5911de9b76d68cc2922",
    ("Dish Soap", "bottle"): "1894d77d7210df0037b3772375e7ec5645cab819f47b26d04d8bf7e761ff99fb",
    ("Face Oil", "bottle"): "b8a5d23b6e9116c2a0a7350952c1d4b49f95cb022350938aa81d932a7cf9af0e",
    ("Floor Cleaner", "bottle"): "2bc3937e7cf0e66ddaa7bb94d25feea07bca6e69c889c1f639f93d529c6c90fc",
    ("Glass Cleaner", "bottle"): "7486629a98fca340dd9159891e2f7229b7211e2c047dc7e46f8e29a22df3129d",
    ("Hand Wash", "bottle"): "a4fc3fb8679e344b9037ebc710f88922864dc775c67bcd8567ff8e10ce5555ef",
    (
        "Kitchen Cleaner",
        "bottle",
    ): "791762a79efb459bdd73b758ac2813d1b1cc5f4dff05205f49be2bc9fb28bbf5",
    ("Olive Oil", "tin"): "bacd9f92119c2131f18604e730ebb4fbd0bf988a12e013b5f9b7c864b2910455",
    ("Sauce", "jar"): "6ac76eee755d59220647e6b127eebb48e4f101431d7189c90224986c1cdbeae5",
    ("Shower Gel", "bottle"): "77c48023a574bf6fe8251c5ea2140e71ef417435db93e20b1cf83c316bcb948c",
    ("Surface Spray", "bottle"): "f999401d5e7f4cce70a0a4f2db41b3fab7a9ee0d754a3285621fc40d046cf46a",
}


def _bottled(kind: str, shape: str = "bottle") -> list[dict]:
    found = [r for r in _templates() if (r["product_type"], r["drawing"]["shape"]) == (kind, shape)]
    assert found, f"no built template is a {kind} drawn as {shape}"
    return found


@pytest.mark.parametrize("kind", BOTTLED)
def test_every_bottled_sku_is_textured_fills_half_the_area_and_stays_on_the_sheet(kind):
    short: list[tuple] = []
    checked = 0
    for rec in _bottled(kind):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False)
            got = pf.measure(svg, pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
            for styled in (False, True):
                sheet = image_release.render(rec, sku, styled=styled).decode()
                past = sheet_extent.overrun(sheet)
                if past:
                    short.append((sku["sku"], styled, past))
    assert checked >= BOTTLED[kind], (kind, checked)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


@pytest.mark.parametrize("category", KEPT, ids=lambda c: f"{c[0]}-{c[1]}")
def test_another_type_of_the_shape_keeps_its_pictures(category):
    digest = hashlib.sha256()
    for rec in _bottled(*category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest() == KEPT[category]


def test_no_two_bottled_types_share_a_drawing():
    shapes: dict[bytes, list[str]] = {}
    for kind in BOTTLED:
        rec = _bottled(kind)[0]
        drawing = rec["drawing"] | {"base": "#808080", "accent": "#ffffff", "label": "X"}
        plain = rec | {"drawing": drawing | {"params": {}}}
        svg = image_release.render(plain, plain["skus"][-1], styled=False)
        shapes.setdefault(svg.split(b"</text>", 1)[-1], []).append(kind)
    assert [kinds for kinds in shapes.values() if len(kinds) > 1] == []


@pytest.mark.parametrize("kind", BOTTLED)
def test_a_bottled_product_shows_its_color_its_label_and_each_size_at_its_own_scale(kind):
    ladders = 0
    for rec in _bottled(kind):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        label, base = rec["drawing"].get("label"), rec["drawing"]["base"]
        scales = {}
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False).decode()
            assert f'fill="{base}"' in svg, (rec["title"], base)
            assert not label or f">{label}</text>" in svg, (rec["title"], label)
            if "net_volume_ml" in sku:
                scales[float(sku["net_volume_ml"])] = pack_scale.factor(rec, sku) or 1.0
        drawn = [scales[v] for v in sorted(scales)]
        assert drawn == sorted(set(drawn)), (rec["title"], scales)
        ladders += len(drawn) > 1
    assert ladders >= 5, kind


def _first(kind: str, label: str) -> str:
    rec = next(r for r in _bottled(kind) if r["drawing"].get("label") == label)
    return image_release.render(rec, rec["skus"][-1], styled=False).decode()


def test_a_gin_carton_prints_round_juniper_berries_and_an_oil_carton_oval_olives():
    berry = re.compile(r'<ellipse [^>]*rx="([\d.]+)" ry="([\d.]+)" fill="(#3b4a7c|#3f4a2a)"')
    gin = berry.findall(_first("Gin", "Pink Gin"))
    oil = berry.findall(_first("Olive Oil", "Olive Oil"))
    assert gin == [("7", "7", "#3b4a7c")] * 4
    assert oil == [("7", "9.5", "#3f4a2a")] * 4


def test_the_agave_is_lit_from_the_left():
    svg = _first("Tequila", "Tequila")
    tone = {
        turn: re.search(rf'rotate\({turn}\)"[^>]*fill="(#\w+)"', svg) for turn in (-78, 0, 19, 78)
    }
    assert all(tone.values()), tone
    left, middle, near, right = (m[1] for m in tone.values() if m)
    assert left == middle == "#5f9a72"
    assert near == right != left


@pytest.mark.parametrize(
    ("label", "cap", "stands_on_it"),
    [
        ("Tomato Ketchup", "#f4f4f0", True),
        ("Mayonnaise", "#2f62a8", True),
        ("Dressing", "#3f6b3a", False),
    ],
)
def test_a_thick_sauce_stands_on_its_cap_and_a_pourable_one_wears_it(label, cap, stands_on_it):
    svg = _first("Sauce", label)
    drawn = re.search(rf'<path d="M[\d.]+,([\d.]+) [^"]*" fill="{cap}"', svg)
    word = re.search(rf'<text x="[\d.]+" y="([\d.]+)"[^>]*>{label}</text>', svg)
    assert drawn and word, label
    assert (float(drawn[1]) > float(word[1])) is stands_on_it


@pytest.mark.parametrize(("kind", "mark"), [("Vinegar", 'r="9"'), ("Sauce", "M200,186 Q234,226")])
def test_the_grapes_and_the_drop_are_printed_where_there_is_no_word(kind, mark):
    seen = {
        (bool(r["drawing"].get("label")), mark in image_release.render(r, r["skus"][0]).decode())
        for r in _bottled(kind)
    }
    assert seen == {(True, False), (False, True)}


def test_the_glass_stands_round_its_liquid_with_a_thick_foot():
    parts = kit_bottle_parts
    side = (((20.0, 60.0),), ((50.0, 80.0),), ((50.0, 300.0),))
    assert parts.outline(200, (20, 20), side) == (
        "M220,20 L220,60 L250,80 L250,300 L150,300 L150,80 L180,60 L180,20 Z"
    )
    body, held, *_ = parts.glass(200, (20, 20), side, "#aa5500", 40)
    assert 'fill="#dfe9ea"' in body and "L250,300 L150,300" in body
    assert 'fill="#aa5500"' in held and held.startswith('<path d="M215,40 L215,60 L245,80 L245,288')


def test_every_look_of_the_kit_is_one_types():
    assert set(kit_spirits_oils.DRAWINGS) == {k.lower().replace(" ", "_") for k in BOTTLED}
