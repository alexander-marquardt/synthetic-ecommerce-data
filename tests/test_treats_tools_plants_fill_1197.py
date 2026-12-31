"""Cupcakes, foil cases, doughnuts, strawberries, strawberry plants, mushroom kits, screwdriver
sets and bit sets are drawn as they are sold, over half of the product area (#1197).

Eight product types shared five flat print motifs. Every SKU of every built template is rendered on
the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_pouches_fill_1194.py`` does."""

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
    orientation,
    pack_copies,
    scale,
    sheet_extent,
    textured_looks,
    treat_tool_looks,
)

FLOOR = 0.50
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Bit Set", "screwdriver"): (3, 3),
    ("Cake", "cupcake"): (2, 2),
    ("Cupcake Cases", "cupcake"): (1, 7),
    ("Doughnut", "doughnut"): (1, 1),
    ("Fresh Fruit", "strawberry"): (1, 2),
    ("Growing Kit", "mushroom"): (6, 6),
    ("Plant", "strawberry"): (7, 7),
    ("Screwdriver Set", "screwdriver"): (2, 7),
}
#: Title -> the ``class`` its items are drawn with, and how many its record says there are.
CONTENTS = {
    "Blue Heddon Strawberry Plants": ("plant", None),  # its record states no count
    "Black Larch Screwdriver Set": ("driver", None),
    "Cambridge Favourite Strawberry Plants, Pack of 9": ("plant", 9),
    "Chestnut Mushroom Dowels for Logs": ("dowel", 50),
    "Driftwhistle Bay Cupcakes": ("cupcake", 6),
    "Elsanta Strawberry Plants, Pack of 6": ("plant", 6),
    "Florence Strawberry Hanging Basket": ("plant", 5),
    "Foil Cupcake Cases": ("case", 50),
    "Halloween Cupcakes": ("cupcake", 6),
    "Honeoye Strawberry Plants, Pack of 12": ("plant", 12),
    "Malling Centenary Strawberry Tower Planter": ("plant", 9),
    "Red Linnet Bit Set": ("bit", 32),
    "Screwdriver Bit Set, 100 Piece": ("bit", 96),
    "Screwdriver Bit Set, 32 Piece": ("bit", 32),
    "Slotted and Phillips Screwdriver Set, 6 Piece": ("driver", 6),
    "Sugar Ring Doughnuts, Pack of 4": ("doughnut", 4),
    "Symphony Strawberry Plants, Pack of 8": ("plant", 8),
}
#: Each motif as it is drawn for a print, or for a type with no look: the digest of its picture.
MOTIFS = {
    "cupcake": "80eaa63af66c871b558a71f4d565108c7ecce0f59fa863524bd318f2b38bb130",
    "doughnut": "15e13c49607c7983d1313230b3ca5282c925986a2486d94736b4ee193e9fb0da",
    "mushroom": "7571c1f610f225a3c1a0a95fc250164d0aa6c99ed1ba4a7aedc72dc86f9518e2",
    "screwdriver": "cc65c10ac4a0810a66bd02a6a278795a3ca7789d400fd334e098ddde813294b3",
    "strawberry": "f4996eed70a102ad0fe6ba8dc5a30ae0d9eee13189c71420be5d869d903f4510",
}


@functools.cache
def _products() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        pair = (rec["product_type"], rec["drawing"]["shape"])
        if pair in FEWEST:
            found[pair].append(rec)
    return found


def _records(*pairs: tuple[str, str]) -> list[dict]:
    """The products of ``pairs``, or of all eight types when none is named."""
    found = [r for pair in pairs or FEWEST for r in _products()[pair]]
    assert found, f"no built template of {pairs or 'any type'}"
    return found


def _record(title: str) -> dict:
    return next(r for r in _records() if r["title"] == title)


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


def _params(rec: dict, sku: dict) -> dict[str, str]:
    params: dict[str, str] = export.drawing_spec(rec, sku).get("params", {})
    return params


@pytest.mark.parametrize("pair", FEWEST, ids=lambda pair: pair[0])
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


def test_every_type_has_looks_of_its_own():
    owners = collections.defaultdict(set)
    for pair in FEWEST:
        for rec in _records(pair):
            owners[_params(rec, rec["skus"][0]).get("look")].add(pair)
    assert None not in owners, owners[None]
    assert {look: pairs for look, pairs in owners.items() if len(pairs) > 1} == {}
    assert set(owners) == set(treat_tool_looks.drawings()), "a drawing no product uses"


@pytest.mark.parametrize("title", [t for t, (_, n) in CONTENTS.items() if n])
def test_a_picture_shows_as_many_items_as_its_record_says(title):
    rec = _record(title)
    item, stated = CONTENTS[title]
    drawn = _svg(rec, rec["skus"][0]).count(f'class="{item}"')
    assert drawn == stated, (title, drawn)


def test_every_product_is_checked_for_its_count_or_holds_one_thing():
    single = {
        r["title"] for r in _records(("Growing Kit", "mushroom"), ("Fresh Fruit", "strawberry"))
    }
    assert {r["title"] for r in _records()} - single == set(CONTENTS) - {
        "Chestnut Mushroom Dowels for Logs"
    }


def test_a_set_with_no_count_shows_several():
    for title, item in (
        ("Blue Heddon Strawberry Plants", "plant"),
        ("Black Larch Screwdriver Set", "driver"),
    ):
        rec = _record(title)
        assert treat_tool_looks.count(rec) is None
        assert _svg(rec, rec["skus"][0]).count(f'class="{item}"') == 4


def test_the_100_piece_case_holds_its_holders_and_extender():
    big, small = (_record(f"Screwdriver Bit Set, {n} Piece") for n in (100, 32))
    counts = [
        [_svg(rec, rec["skus"][0]).count(f'class="{part}"') for part in ("holder", "extender")]
        for rec in (big, small)
    ]
    assert counts == [[2, 1], [1, 0]]


def test_a_pack_is_laid_out_by_its_own_drawing():
    rec = _record("Slotted and Phillips Screwdriver Set, 6 Piece")
    assert treat_tool_looks.count(rec) == 6
    assert pack_copies.shown(rec) == 6
    assert pack_copies.copies(rec, rec["skus"][0]) == 1
    assert pack_copies.printed(rec, rec["skus"][0]) is None
    bits = _record("Screwdriver Bit Set, 100 Piece")
    assert pack_copies.printed(bits, bits["skus"][0]) == 100


@pytest.mark.parametrize(
    ("ptype", "shape", "title", "text", "look"),
    [
        ("Cake", "cupcake", "Cupcakes", "Blue icing and a cherry on top.", "cherry cupcakes"),
        ("Cake", "cupcake", "Cupcakes", "Orange buttercream.", "swirl cupcakes"),
        ("Plant", "strawberry", "Plants, Pack of 6", "For beds or hanging baskets.", "berry pots"),
        ("Plant", "strawberry", "Hanging Basket", "With a chain.", "berry basket"),
        ("Plant", "strawberry", "Plants", "Bare-root runners.", "berry runners"),
        ("Plant", "strawberry", "Plants", "Plug plants for a grow bag.", "berry plugs"),
        ("Growing Kit", "mushroom", "Kit", "A ready-seeded box.", "mushroom box"),
        ("Growing Kit", "mushroom", "Kit", "Pre-seeded substrate.", "mushroom block"),
        ("Plant", "potted_tree", "Apple Tree", "", None),
        ("Cake", "cake", "Birthday Cake", "", "iced"),
        ("Sticker", "cupcake", "Cupcake Stickers", "", None),
    ],
)
def test_a_look_is_read_from_the_type_and_the_words(ptype, shape, title, text, look):
    rec = {"product_type": ptype, "title": title, "description": text, "drawing": {"shape": shape}}
    assert textured_looks.look(rec) == look


def test_a_growing_kit_shows_its_own_variety():
    rec = _record("Chestnut Mushroom Dowels for Logs")
    kinds = ("Chestnut", "King Oyster", "Lion's Mane", "Pearl Oyster", "Shiitake")
    pictures = {kind: _svg(rec, rec["skus"][0] | {"variety": kind}) for kind in kinds}
    assert len(set(pictures.values())) == len(kinds)
    assert pictures["Chestnut"] == _svg(rec, rec["skus"][0]), "the product's one variety"
    assert treat_tool_looks.params(rec, rec["skus"][0]) == {"variety": "Chestnut"}


def test_strawberry_plants_state_their_variety():
    recs = _records(("Plant", "strawberry"))
    names = [next(a["value"] for a in r["attributes"] if a["key"] == "variety") for r in recs]
    assert len(set(names)) >= 6
    assert [
        n for r, n in zip(recs, names, strict=True) if f">{n}</text>" not in _svg(r, r["skus"][0])
    ] == []
    other = _svg(recs[0], recs[0]["skus"][0] | {"variety": "Honeoye"})
    assert ">Honeoye</text>" in other


def test_a_plant_of_no_stated_variety_has_no_name_on_it():
    rec = _record("Blue Heddon Strawberry Plants") | {"attributes": []}
    assert treat_tool_looks.params(rec, rec["skus"][0]) == {"variety": ""}
    assert 'class="card"' not in _svg(rec, rec["skus"][0])


def test_a_punnet_states_its_weight_and_the_larger_one_holds_more():
    rec = _record("Fresh British Strawberries")
    held = {}
    assert rec["skus"], "the punnet is sold in no weight"
    for sku in rec["skus"]:
        svg = _svg(rec, sku)
        assert f">{sku['size']}</text>" in svg
        held[sku["size"]] = svg.count('class="berry"')
    assert set(held) == {"400 g", "800 g"}
    assert held["800 g"] > held["400 g"]


def test_a_cake_label_is_still_printed():
    recs = _records(("Cake", "cupcake"))
    assert [f">{r['drawing']['label']}</text>" in _svg(r, r["skus"][0]) for r in recs] == [True] * 2


def test_every_color_is_painted_in_its_own_hex():
    seen, missing = 0, []
    for rec in _records():
        assert rec["skus"], rec["title"]
        for sku in rec["skus"]:
            drawing = export.colorway_drawing(rec, sku)
            if rec["product_type"] == "Growing Kit":  # its base is the mushrooms' pale flesh
                continue
            seen += 1
            if f'fill="{drawing["base"]}"' not in _svg(rec, sku):
                missing.append((rec["title"], drawing["base"]))
    assert seen >= 29
    assert missing == []


def test_every_picture_stays_on_the_sheet():
    checked = 0
    for rec in _records():
        assert rec["skus"], rec["title"]
        for sku in rec["skus"]:
            for styled in (False, True):
                box = sheet_extent.reach(_svg(rec, sku, styled))
                assert box is not None, rec["title"]
                x0, y0, x1, y1 = box
                assert min(x0, y0) >= 0 and max(x1, y1) <= kit.SIZE, (rec["title"], styled, box)
                checked += 1
    assert checked >= 70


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
        defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
        product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>')
        assert box is not None
        assert box[1] >= top - 0.06, (rec["title"], box, top)
        assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
        checked += 1
    assert checked >= 10


def test_every_product_with_a_look_stands_level():
    assert {orientation.of_product(rec) for rec in _records()} == {"level"}
    lone = {"product_type": "Sticker", "title": "Cupcake", "drawing": {"shape": "cupcake"}}
    assert orientation.level_because(lone) is None


@pytest.mark.parametrize("shape", MOTIFS)
def test_a_type_with_no_look_keeps_the_motif(shape):
    rec = {"product_type": "Sticker", "title": "Motif", "drawing": {"shape": shape}}
    assert treat_tool_looks.look(rec) is None
    assert treat_tool_looks.params(rec, {}) == {}
    svg = kit.render(shape, kit.Fill("solid", "#7fb3a8", "#1c7c7d"))
    assert hashlib.sha256(svg.encode()).hexdigest() == MOTIFS[shape]


def test_a_part_drawn_many_times_is_named_by_its_content():
    svg = _svg(_record("Foil Cupcake Cases"), {"sku": "x", "color": "Red"})
    names = re.findall(r'<g id="(part-[0-9a-f]{10})"', svg)
    assert len(names) == len(set(names)) == 3
    assert set(re.findall(r'href="#(part-[0-9a-f]+)"', svg)) == set(names)
