"""Lunch boxes, coffee, laundry detergent, biscuits, cookies, chocolate boxes, sugar, battered fish,
a mug cake, socket sets and car organizers are drawn as they are sold, over half of the product
area (#1195).

Eleven product types shared two plain cartons, ``box`` and ``box_wide``. Every SKU of every built
template is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), as ``tests/test_pouches_fill_1194.py`` does."""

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
    boxed_looks,
    export,
    film_emblems,
    house_styles,
    image_release,
    kit,
    orientation,
    pack_copies,
    pack_scale,
    scale,
    sheet_extent,
    textured_looks,
)

FLOOR = 0.50
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Battered Fish", "box"): (1, 1),
    ("Biscuit", "box"): (6, 6),
    ("Cake", "box"): (1, 1),
    ("Car Boot Organiser", "box_wide"): (2, 8),
    ("Chocolate Box", "box"): (3, 3),
    ("Coffee", "box"): (3, 4),
    ("Coffee", "box_wide"): (1, 1),
    ("Cookies", "box"): (1, 1),
    ("Laundry Detergent", "box"): (3, 3),
    ("Lunch Box", "box"): (24, 53),
    ("Socket Set", "box"): (2, 2),
    ("Sugar", "box"): (2, 2),
}
#: Other types drawn by the same shapes, and the redrawn celebration cake: a digest of their
#: pictures at bcafb9704.
KEPT: dict[tuple[str, str], str] = {
    ("Cake", "cake"): "67854a2a269e8929",
    ("Coffee Pods", "box"): "1176f6d65d1461c4",
    ("Hamper", "box_wide"): "bb7a2021bf5ac29c",
    ("Letterbox Gift", "box_wide"): "46796675c3fa5a44",
    ("Tea", "box"): "f759ea38b72de842",
    ("Toilet Cleaner", "box"): "8b99c1932b3588fb",
}
#: Title -> the (``class`` its items are drawn with, how many its record says there are).
CONTENTS = {
    "Beer Battered Haddock Fillets": {"fillet": 2},
    "Brazilian Coffee Pods, Pack of 30": {"pod": 30},
    "Car Boot Organiser": {"compartment": 3},
    "Choo-Choocolate Express Dark Chocolate Train Gift Box": {
        "engine": 1, "truck": 1, "carriage": 2,
    },
    "Choo-Choocolate Express Milk Chocolate Train Gift Box": {
        "engine": 1, "truck": 0, "carriage": 3,
    },
    "Leakproof Lunch Box": {"compartment": 3},
    "Mini Fridge Lunch Cooler": {"ice": 1},
    "Socket Set, 40 Piece": {"socket": 38, "ratchet": 1, "extension": 1, "adaptor": 0},
    "Socket Set, 94 Piece": {"socket": 88, "ratchet": 2, "extension": 2, "adaptor": 2},
}  # fmt: skip
#: Title -> words of its record that its picture prints.
PRINTED = {
    "All Butter Shortbread": ("All Butter Shortbread",),
    "Beer Battered Haddock Fillets": ("Beer Battered Haddock Fillets", "280 g"),
    "Brazilian Coffee Pods, Pack of 30": ("Brazilian", "Medium Roast", "Coffee", "30"),
    "Brewhollow Roasters Without the Buzz Decaf Coffee Beans": ("Brazilian", "Decaf Beans"),
    "Car Boot Organiser": ("Boot Tidy",),
    "Cherry Blossom Laundry Powder, 50 Washes": ("Cherry Blossom", "Powder", "50 washes"),
    "Chocolate & Orange Cookies": ("Chocolate &amp; Orange Cookies", "200 g"),
    "Chocolate Money Box": ("Chocolate Money Box",),
    "Choo-Choocolate Express Dark Chocolate Train Gift Box": ("Dark Chocolate Train",),
    "Choo-Choocolate Express Milk Chocolate Train Gift Box": ("Milk Chocolate Train",),
    "Cream Biscuits": ("Cream Biscuits",),
    "Ethiopian Coffee Beans, 1kg": ("Ethiopian", "Coffee", "1 kg"),
    "Lemons & Ginger Shortbread": ("Lemons &amp; Ginger Shortbread",),
    "Microwave Mug Cake": ("Microwave Mug Cake", "90 seconds"),
    "Raspberries and Cream Shortbread": ("Raspberries and Cream Shortbread",),
    "Sandalwood Laundry Sheets": ("Laundry Sheets", "Sandalwood"),
    "Scottish Tablet Gift Box": ("Scottish Tablet",),
    "Silver Sedge Caster Sugar": ("Caster Sugar", "1 kg"),
    "Silver Sedge Demerara Sugar": ("Demerara Sugar", "1 kg"),
    "Strawberries and Cream Biscuits": ("Strawberries and Cream Biscuits",),
    "Sumatran Dark Roast Espresso Beans": ("Sumatran", "Dark Roast Espresso Beans", "500 g"),
    "Washing Machine Descaler": ("Washing Machine Descaler",),
}


@functools.cache
def _products() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        pair = (rec["product_type"], rec["drawing"]["shape"])
        if pair in FEWEST or pair in KEPT:
            found[pair].append(rec)
    return found


def _records(*pairs: tuple[str, str]) -> list[dict]:
    """The products of ``pairs``, or of all twelve when none is named."""
    found = [r for pair in pairs or FEWEST for r in _products()[pair]]
    assert found, f"no built template of {pairs or 'any type'}"
    return found


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


def _record(title: str) -> dict:
    return next(r for r in _records() if r["title"] == title)


def _words(svg: str) -> str:
    return " ".join(re.findall(r">([^<>]+)</text>", svg))


@pytest.mark.parametrize("pair", FEWEST, ids=lambda pair: "-".join(pair).replace(" ", "_"))
def test_every_sku_is_textured_and_fills_half_the_product_area(pair):
    recs = _records(pair)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    assert (len(recs), checked) >= FEWEST[pair], (pair, len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {pair} SKUs: {short[:3]}"


@pytest.mark.parametrize("pair", KEPT, ids=lambda pair: "-".join(pair).replace(" ", "_"))
def test_other_types_of_the_shapes_keep_their_pictures(pair):
    digest = hashlib.sha256()
    for rec in _records(pair):
        for sku in rec["skus"]:
            digest.update(_svg(rec, sku).encode())
    assert digest.hexdigest()[:16] == KEPT[pair]


def test_every_type_has_looks_of_its_own():
    owners = collections.defaultdict(set)
    for pair in FEWEST:
        for rec in _records(pair):
            params = export.drawing_spec(rec, rec["skus"][0]).get("params", {})
            owners[params.get("look")].add(pair)
    assert None not in owners, owners[None]
    assert {look: pairs for look, pairs in owners.items() if len(pairs) > 1} == {}
    assert set(owners) == set(boxed_looks.drawings()), "a drawing no product uses"
    assert len(owners) == 24
    assert set(boxed_looks.LOOKS) == set(FEWEST)


@pytest.mark.parametrize("title", CONTENTS)
def test_a_picture_shows_as_many_items_as_its_record_says(title):
    rec = _record(title)
    svg = _svg(rec, rec["skus"][0])
    drawn = {item: svg.count(f'class="{item}"') for item in CONTENTS[title]}
    assert drawn == CONTENTS[title]


@pytest.mark.parametrize("title", PRINTED)
def test_a_pack_prints_what_its_record_states(title):
    rec = _record(title)
    printed = _words(_svg(rec, rec["skus"][0]))
    assert [words for words in PRINTED[title] if words not in printed] == [], printed


def test_every_product_prints_words_shows_a_film_or_is_a_plain_box():
    plain = {
        "Leakproof Lunch Box", "Mini Fridge Lunch Cooler", "Glove Box Organizer",
        "Socket Set, 40 Piece", "Socket Set, 94 Piece",
    }  # fmt: skip
    films = {r["title"] for r in _records() if film_emblems.emblem_of_id(r["product_id"])}
    assert len(films) == 22
    assert {r["title"] for r in _records()} == set(PRINTED) | plain | films


def test_a_films_emblem_is_on_the_middle_of_the_lid():
    recs = [r for r in _records() if film_emblems.emblem_of_id(r["product_id"])]
    assert {textured_looks.look(r) for r in recs} == {"clip lunch box"}
    assert film_emblems.PLACES["box"] == (200, 181, 88)
    pictures = {_svg(r, r["skus"][0]).replace(r["drawing"]["base"], "") for r in recs}
    assert len(pictures) == len(recs)


def test_a_box_of_pods_is_laid_out_by_its_own_drawing():
    rec = _record("Brazilian Coffee Pods, Pack of 30")
    sku = rec["skus"][0]
    assert (boxed_looks.count(rec), pack_copies.shown(rec), pack_copies.copies(rec, sku)) == (
        30, 30, 1,
    )  # fmt: skip
    assert pack_copies.printed(rec, sku) is None, "the box prints its own count"
    lone = rec | {"title": "Brazilian Coffee Pods"}
    assert boxed_looks.count(lone) is None
    assert "count" not in boxed_looks.params(lone, sku)


def test_a_socket_set_still_prints_its_count():
    rec = _record("Socket Set, 94 Piece")
    assert boxed_looks.count(rec) is None
    assert pack_copies.printed(rec, rec["skus"][0]) == 94


def test_the_smaller_bag_of_a_line_is_drawn_a_little_smaller():
    rec = _record("Brewhollow Roasters Without the Buzz Decaf Coffee Beans")
    assert [s["net_weight_g"] for s in rec["skus"]] == [500.0, 1000.0]
    assert [pack_scale.factor(rec, s) for s in rec["skus"]] == [0.948, None]
    assert [boxed_looks.weight(rec, s) for s in rec["skus"]] == ["500 g", "1 kg"]


def _rec(ptype: str, text: str, shape: str = "box", **more: object) -> dict:
    return {"product_type": ptype, "title": "", "description": text,
            "drawing": {"shape": shape}} | more  # fmt: skip


@pytest.mark.parametrize(
    ("rec", "look"),
    [
        (_rec("Lunch Box", "With a clip lid and three compartments."), "clip lunch box"),
        (_rec("Lunch Box", "Three compartments."), "compartment lunch box"),
        (_rec("Lunch Box", "A plain tin."), None),
        (_rec("Coffee", "Whole beans."), "coffee bean bag"),
        (_rec("Coffee", "Compostable pods.", "box_wide"), "coffee pod box"),
        (_rec("Coffee", "Whole beans.", "tin"), None),
        (_rec("Biscuit", "Oat biscuits."), None),
        (_rec("Cake", "A sponge.", "cake"), "iced"),
        (_rec("Tea", "Whole beans."), None),
        (_rec("Sugar", "Light muscovado."), None),
    ],
)
def test_a_look_is_read_from_the_type_and_the_words(rec, look):
    assert textured_looks.look(rec) == look


def test_a_product_with_no_look_keeps_the_plain_carton():
    rec = _rec("Biscuit", "Oat biscuits.")
    assert boxed_looks.params(rec, {}) == {}
    assert orientation.level_because(rec) is None


def test_what_a_record_does_not_state_is_not_drawn():
    beans = _rec("Coffee", "Whole beans.")
    assert boxed_looks.params(beans, {}) == {}
    assert boxed_looks.params(_rec("Coffee", "Beans with a one-way valve, 500g."), {}) == {
        "valve": "yes", "weight": "500 g",
    }  # fmt: skip
    ethiopian, sumatran = (
        _svg(r, r["skus"][0])
        for r in map(_record, ("Ethiopian Coffee Beans, 1kg", "Sumatran Dark Roast Espresso Beans"))
    )
    assert ('class="valve"' in ethiopian, 'class="valve"' in sumatran) == (True, False)
    caster, demerara = (
        _svg(r, r["skus"][0])
        for r in map(_record, ("Silver Sedge Caster Sugar", "Silver Sedge Demerara Sugar"))
    )
    assert ('class="spout"' in caster, 'class="spout"' in demerara) == (True, False)
    assert boxed_looks.params(_rec("Laundry Detergent", "A powder."), {}) == {}


def test_a_derived_scent_and_origin_are_printed():
    powder = _record("Cherry Blossom Laundry Powder, 50 Washes")
    pictures = {
        scent: _svg(powder, powder["skus"][0] | {"scent": scent})
        for scent in ("Cherry Blossom", "Ocean Breeze", "Spring Meadow", "Sandalwood", "Aloe")
    }
    assert [scent in _words(svg) for scent, svg in pictures.items()] == [True] * 5
    bare = {svg.replace(scent, "") for scent, svg in pictures.items()}
    assert len(bare) == 5
    several = [{"key": "origin", "value": v} for v in ("Kenyan", "Peruvian")]
    beans = _rec("Coffee", "Whole beans.", attributes=several)
    assert boxed_looks.params(beans, {}) == {}
    assert boxed_looks.params(beans, {"origin": "Kenyan"}) == {"origin": "Kenyan"}


def test_a_name_keeps_every_word_but_its_brand():
    rec = _rec("Cookies", "With orange.", title="Acre Vegan Orange Cookies", brand="Acre")
    assert boxed_looks.params(rec, {}) == {"name": "Vegan Orange Cookies"}


def test_every_color_is_painted_in_its_own_hex():
    seen, missing = 0, []
    for rec in _records():
        assert rec["skus"], rec["title"]
        for sku in rec["skus"]:
            seen += 1
            base = export.colorway_drawing(rec, sku)["base"]
            if f'fill="{base}"' not in _svg(rec, sku):
                missing.append((rec["title"], base))
    assert seen >= 85
    assert missing == []


def test_every_picture_stays_on_the_sheet():
    checked = 0
    for rec in _records():
        assert rec["skus"], rec["title"]
        for sku in rec["skus"]:
            for styled in (False, True):
                box = sheet_extent.reach(_svg(rec, sku, styled))
                assert box is not None, rec["title"]
                assert min(box) >= 0 and max(box) <= kit.SIZE, (rec["title"], styled, box)
                checked += 1
    assert checked >= 170


def test_every_product_stays_in_the_product_area_on_the_plain_sheet():
    """The figure keeps a margin on the plain sheet, not only on the served one."""
    wide = []
    for rec in _records():
        svg = re.sub(r'<ellipse class="ground"[^>]*/>', "", _svg(rec, rec["skus"][0]))
        figure = re.sub(r'<rect (?:width="400"|x="6")[^>]*/>', "", svg)
        box = sheet_extent.reach(figure)
        assert box is not None
        if min(box[0], box[1]) < 12 or max(box[2], box[3]) > 388:
            wide.append((rec["title"], box))
    assert wide == []


def test_every_picture_is_clear_of_its_brands_logo():
    checked = 0
    for rec in _records():
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        if style.mark == house_styles.NO_MARK:
            continue
        top, bottom = house_styles.reach(style, rec["brand"])
        svg = _svg(rec, rec["skus"][0], styled=True)
        product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{product}</svg>')
        assert box is not None
        assert box[1] >= top - 0.06, (rec["title"], box, top)
        assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
        checked += 1
    assert checked >= 20


def test_every_product_with_a_look_stands_level():
    assert {orientation.of_product(rec) for rec in _records()} == {"level"}
