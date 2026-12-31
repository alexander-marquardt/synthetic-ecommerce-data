"""Every product sold in the ``tin`` shape is drawn as itself and fills half the area (#1195).

Nine product types shared one flat can: tinned food, olive oil, shoe polish, shoe care kits, tea,
coffee, candles, paint and a softening cream. Every SKU of every built template is rendered on the
plain sheet, at the pack it sells, and measured with #1129's sweep (``picture_fill_1129.measure``),
as ``tests/test_pouches_fill_1194.py`` does."""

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
    kit_tin_parts,
    orientation,
    scale,
    sheet_extent,
    textured_looks,
    tin_looks,
)

FLOOR = 0.50
#: Product type -> the (products, SKUs) its built templates hold at least, so an emptied type
#: cannot pass unseen.
FEWEST = {
    "Coffee": (2, 3),
    "Fabric Softener": (1, 1),
    "Olive Oil": (1, 3),
    "Paint": (7, 7),
    "Scented Candle": (6, 10),
    "Shoe Care Kit": (6, 6),
    "Shoe Polish": (7, 7),
    "Tea": (3, 3),
    "Tinned Food": (150, 300),
}
#: The packs Tinned Food sells; None is a product of one size.
FOOD_PACKS = {None, "400g", "4 x 400g", "145g", "3 x 145g"}
#: The shape's own flat can, which a product type with no look keeps: the digest of its picture.
PLAIN = "c0b459b23b1df822bee78954b059ad17133f564d784fa51b8598974967eaf544"
#: Title -> how many items its record names, each drawn as one ``class="item"`` group.
CONTENTS = {
    "Boot Polish & Brush Kit": 4,  # polish in black, brown and neutral, and a brush
    "Leather Boots Care Kit": 3,  # a brush, a cloth and a tin of polish
    "Running Shoes Cleaning Kit": 3,  # a brush, a cloth and a cleaning gel
    "Trainer Cleaning Kit with Brush": 2,  # a foam cleaner and a soft brush
    "Sole and Midsole Whitening Kit": 2,  # a whitening paste and a scrubbing pad
    "Brogues Shoe Cream": 2,  # a cream polish with a small brush
}


@functools.cache
def _tins() -> dict[str, list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        if rec["drawing"]["shape"] == "tin":
            found[rec["product_type"]].append(rec)
    return found


def _records(*ptypes: str) -> list[dict]:
    """The products of ``ptypes``, or of all nine types when none is named."""
    found = [r for t in ptypes or _tins() for r in _tins()[t]]
    assert found, f"no built template of {ptypes or 'any type'}"
    return found


def _record(title: str) -> dict:
    return next(r for r in _records() if r["title"] == title)


def _skus(rec: dict) -> list[dict]:
    found: list[dict] = rec["skus"]
    assert found, f"{rec['title']} holds no SKU"
    return found


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


def _look(rec: dict) -> str | None:
    look: str | None = export.drawing_spec(rec, rec["skus"][0]).get("params", {}).get("look")
    return look


def _one_of_each() -> list[dict]:
    """One product of each look, all of whose SKUs a check draws."""
    found = list({_look(r): r for r in _records()}.values())
    assert len(found) >= 50, "a look for each kind of tin"
    return found


def _words(svg: str) -> list[str]:
    """Every word printed on a picture."""
    printed = " ".join(re.findall(r">([^<>]+)</text>", svg)).replace("&amp;", "&")
    return printed.lower().split()


def test_the_nine_types_are_the_only_ones_drawn_in_the_shape():
    assert sorted(_tins()) == sorted(FEWEST)


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype):
    recs = _records(ptype)
    short, checked, packs = [], 0, set()
    for rec in recs:
        for sku in _skus(rec):
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            packs.add(sku.get("pack_size"))
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    assert len(recs) >= FEWEST[ptype][0] and checked >= FEWEST[ptype][1], (len(recs), checked)
    assert packs == (FOOD_PACKS if ptype == "Tinned Food" else {None})
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


def test_each_product_has_a_look_and_no_two_types_share_one():
    owners = collections.defaultdict(set)
    for ptype, recs in _tins().items():
        for rec in recs:
            owners[_look(rec)].add(ptype)
    assert None not in owners, owners[None]
    assert {look: types for look, types in owners.items() if len(types) > 1} == {}
    assert set(tin_looks.drawings()) - set(owners) == {"can"}, "the can of any other food"
    others = [r for t, recs in _tins().items() if t != "Tinned Food" for r in recs]
    assert len({_look(r) for r in others}) == len(others) >= 33, "one drawing each"


@pytest.mark.parametrize(
    ("ptype", "title", "look"),
    [
        ("Tinned Food", "Finest Family Baked Beans with Real Tomato", "can, baked beans"),
        ("Tinned Food", "Finest Chopped Tomatoes with Basil", "can, chopped tomatoes"),
        ("Tinned Food", "Sardines in Olive Oil", "sardine tin"),
        ("Tinned Food", "Tinned Food of No Listed Kind", "can"),
        ("Tea", "Rooibos Loose Tea Pouch, 250g", "tea pouch"),
        ("Shoe Polish", "Quick Shine Sponge", "shine sponge"),
    ],
)
def test_a_look_is_read_from_the_words_of_the_title(ptype, title, look):
    rec = {"product_type": ptype, "title": title, "brand": "X", "drawing": {"shape": "tin"}}
    assert textured_looks.look(rec) == look
    assert textured_looks.params(rec)["look"] == look


def test_a_type_with_no_look_keeps_the_flat_can():
    rec = {"product_type": "Biscuits", "title": "A Tin of Biscuits", "drawing": {"shape": "tin"}}
    assert tin_looks.look(rec) is None
    assert textured_looks.params(rec) == {}
    svg = kit.render("tin", kit.Fill("solid", "#7fb3a8", "#1c7c7d"), "Tin")
    assert hashlib.sha256(svg.encode()).hexdigest() == PLAIN


def test_a_listed_type_in_another_shape_gets_no_tin():
    rec = {"product_type": "Coffee", "title": "Ground Coffee", "drawing": {"shape": "box"}}
    assert textured_looks.look(rec) is None


def test_the_label_prints_the_size_the_record_states():
    sized = {
        "Mandarin Oranges, 298g": "298g",
        "Stewed Apples in Syrup": "385g",  # its description's
        "New Potatoes in Water, 540g": "540g",
        "Soft White Matt Emulsion Paint, 2.5L": "2.5L",
        "Warm White Gloss Paint, 750ml": "750ml",
        "Cool White Ceiling Paint, 5L": "5L",
        "Colombian Ground Coffee, 227g": "227g",
        "Rooibos Loose Tea Pouch, 250g": "250g",
        "Assam Loose Leaf Tea Caddy": "125 g",
    }
    for title, size in sized.items():
        rec = _record(title)
        assert f">{size}</text>" in _svg(rec, rec["skus"][0]), title
    packs = {"400g": 0, "145g": 0}
    for rec in _records("Tinned Food"):
        for sku in _skus(rec):
            each = sku.get("pack_size", "").split(" x ")[-1]
            if each:
                assert _svg(rec, sku).count(f">{each}</text>") == 1, (rec["title"], each)
                packs[each] += 1
    assert min(packs.values()) >= 10, packs
    bare = _record("Matt Emulsion, White")
    assert "size" not in textured_looks.params(bare), "no size is made up"


def test_every_food_and_every_range_can_be_told_apart():
    """The can names its food and its range, and the drawings of two products of one size differ."""
    drawn, brands = collections.defaultdict(set), collections.defaultdict(set)
    for rec in _records("Tinned Food"):
        sku = rec["skus"][0]
        svg = _svg(rec, sku)
        line = rec["drawing"].get("params", {}).get("line", "")
        stated = f"{line} {rec['drawing']['label'] or ''}".lower().split()
        assert set(stated) <= set(_words(svg)), (rec["title"], stated)
        drawn[svg].add((line, _look(rec), rec["title"].split(",")[0] if not line else ""))
        brands[rec["brand"]].add(textured_looks.params(rec)["trim"])
    assert len(drawn) >= 60
    assert {k: v for k, v in drawn.items() if len(v) > 1} == {}
    assert {brand: trims for brand, trims in brands.items() if len(trims) != 1} == {}
    drawn_trims = {t for trims in brands.values() for t in trims}
    assert len(drawn_trims) == len(brands) >= 5
    assert drawn_trims <= set(kit_tin_parts.TRIMS) == set(tin_looks.TRIMS)


def test_a_pack_shows_its_count_of_cans():
    seen: collections.Counter[int] = collections.Counter()
    for rec in _records("Tinned Food"):
        for sku in _skus(rec):
            pack = sku.get("pack_size", "")
            if " x " in pack:
                n = int(pack.split(" x ")[0])
                assert _svg(rec, sku).count('class="pack-copy"') == n
                seen[n] += 1
    assert seen[4] >= 100 and seen[3] >= 5


def test_a_smaller_size_is_drawn_smaller():
    for title in (
        "Italian Extra Virgin Olive Oil Tin",
        "Brewhollow Roasters Without the Buzz Decaf Ground Coffee",
    ):
        rec = _record(title)
        got = [pf.measure(_svg(rec, s), pf.TURN_AREA).cover for s in rec["skus"]]
        assert len(got) >= 2 and got == sorted(got) and len(set(got)) == len(got), (title, got)


@pytest.mark.parametrize("title", CONTENTS)
def test_a_kit_shows_each_item_its_record_names(title):
    rec = _record(title)
    assert _svg(rec, rec["skus"][0]).count('class="item"') == CONTENTS[title]


def test_every_label_and_scent_is_printed():
    labeled = [r for r in _one_of_each() if r["drawing"]["label"]]
    assert len(labeled) >= 15
    for rec in labeled:
        words = set(_words(_svg(rec, rec["skus"][0])))
        assert set(rec["drawing"]["label"].lower().split()) <= words, rec["title"]
    scents = [
        (r, a["value"]) for r in _one_of_each() for a in r["attributes"] if a["key"] == "scent"
    ]
    assert len(scents) >= 3
    for rec, scent in scents:
        assert f">{scent}</text>" in _svg(rec, rec["skus"][0]), rec["title"]


def test_each_color_is_painted_in_its_own_hex():
    seen = 0
    for rec in _one_of_each():
        for sku in _skus(rec):
            swatch = export.drawing_spec(rec, sku)["swatch"]
            base = swatch["hex"] if swatch else rec["drawing"]["base"]
            assert re.search(rf'<path[^>]* fill="{base}"', _svg(rec, sku)), (rec["title"], sku)
            seen += 1
    assert seen >= 45


def _product(svg: str) -> str:
    """A styled picture without its brand's frame and logo."""
    defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
    product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
    return f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>'


def test_every_picture_stays_on_the_sheet_and_clear_of_its_brands_logo():
    checked = 0
    for rec in _one_of_each():
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        top, bottom = 0.0, 0.0
        if style.mark != house_styles.NO_MARK:
            top, bottom = house_styles.reach(style, rec["brand"])
        for sku in _skus(rec):
            plain = sheet_extent.reach(_svg(rec, sku))
            styled = sheet_extent.reach(_product(_svg(rec, sku, styled=True)))
            assert plain is not None and styled is not None, rec["title"]
            for box in (plain, styled):
                assert min(box[0], box[1]) >= 0, (rec["title"], box)
                assert max(box[2], box[3]) <= kit.SIZE, (rec["title"], box)
            assert styled[1] >= top - 0.06, (rec["title"], styled, top)
            assert styled[3] <= kit.SIZE - bottom + 0.06, (rec["title"], styled, bottom)
            checked += 1
    assert checked >= 60


def test_an_open_tin_and_a_kit_stand_level_and_a_closed_tin_keeps_its_tilt():
    held = {_look(r) for r in _records() if orientation.level_because(r) == "open"}
    assert held == tin_looks.LEVEL and len(held) == 19
    assert {orientation.drawn_angle(r) for r in _records() if _look(r) in held} == {0}
    for title in ("Italian Extra Virgin Olive Oil Tin", "Sardines in Olive Oil"):
        assert orientation.level_because(_record(title)) is None
        assert orientation.of_product(_record(title)) == "upright"
    jar = _record("Amber and Oak Scented Candle") | {"drawing": {"shape": "jar"}}
    assert orientation.level_because(jar) is None, "a candle in another shape is not held"
