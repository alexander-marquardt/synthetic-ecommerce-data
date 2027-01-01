"""Desk tools, slice 3's desk-tools group (gen#1450).

Scissors, erasers, pencil sharpeners, hole punches, cutting mats, magnetic boards, markers and
highlighters were the seventh most asked-for group the catalog lacked. Eight types join the
``Office & School`` department, each with a spec of its own in ``type_specs`` and drawn by
:mod:`kit_desk_tools`. These checks hold the group's Done-when: the ceiling build has every example
type of the group in a category leaf of its own, and each drawn attribute changes the picture.
"""

from __future__ import annotations

import collections
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from retail_ceiling import ceiling_build  # noqa: E402
from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    main_colors,
    type_registry,
)

ROOT = "Office & School"
#: What the shopper asks for (the issue's example types): its type, which its titles name -> its
#: aisle and leaf, its spec's key and its drawing shape, the drawn attribute, and how many values
#: that has.
EXAMPLES = {
    "Scissors": (("Desk Accessories", "Scissors"), "scissors", "scissors", "style", 4),
    "Hole Punch": (("Desk Accessories", "Hole Punches"), "hole_punch", "hole_punch", "style", 4),
    "Eraser": (("Pens & Pencils", "Erasers"), "eraser", "eraser", "style", 4),
    "Pencil Sharpener": (
        ("Pens & Pencils", "Pencil Sharpeners"),
        "pencil_sharpener",
        "pencil_sharpener",
        "style",
        4,
    ),
    "Marker": (("Pens & Pencils", "Markers"), "marker", "marker", "nib", 4),
    "Highlighter Pen": (
        ("Pens & Pencils", "Highlighters"),
        "highlighter_pen",
        "highlighter_pen",
        "nib",
        4,
    ),
    "Cutting Mat": (("Art Supplies", "Cutting Mats"), "cutting_mat", "cutting_mat", "style", 4),
    "Magnetic Board": (
        ("Boards & Easels", "Magnetic Boards"),
        "magnetic_board",
        "magnetic_board",
        "surface",
        4,
    ),
}
TYPES = tuple(EXAMPLES)
MAIN = {"Red", "Blue", "Green", "Yellow", "Black", "White"}


@pytest.fixture(scope="module")
def goods() -> list[dict]:
    return [r for r in ceiling_build().records if r["product_type"] in EXAMPLES]


def _spec(ptype: str):
    return type_registry.specs()[EXAMPLES[ptype][1]]


def _all_rows() -> list:
    """Every type's rows and its decoys' rows."""
    return [
        row
        for ptype in TYPES
        for row in (*_spec(ptype).rows, *(d.row for d in _spec(ptype).decoys))
    ]


@pytest.mark.parametrize("ptype", TYPES)
def test_each_example_type_has_a_leaf_of_its_own(ptype) -> None:
    (aisle, leaf) = EXAMPLES[ptype][0]
    records = ceiling_build().records
    mine = [r for r in records if r["category_leaf"] == leaf]
    assert mine, leaf
    assert {r["product_type"] for r in mine} == {ptype}
    path = [ROOT, aisle, leaf]
    assert [r["category_path"] for r in mine if list(r["category_path"]) != path] == []
    assert [r["title"] for r in mine if ptype not in r["title"]] == []
    assert {r["category_leaf"] for r in records if r["product_type"] == ptype} == {leaf}


def test_ids_titles_and_skus_are_unique(goods) -> None:
    assert goods
    values = {
        "product_id": [r["product_id"] for r in goods],
        "title": [r["title"] for r in goods],
        "sku": [s["sku"] for r in goods for s in r["skus"]],
    }
    for field, held in values.items():
        assert [v for v, n in collections.Counter(held).items() if n > 1] == [], field


def test_a_sharpeners_power_is_a_value_other_types_hold() -> None:
    """The Power facet is shared, so "plugs in" has one word there, not one for sharpeners alone."""
    held = collections.defaultdict(set)
    for record in ceiling_build().records:
        for attribute in record["attributes"]:
            if attribute["key"] == "power":
                held[record["product_type"]].add(attribute["value"])
    mine = held.pop("Pencil Sharpener")
    assert mine - set().union(*held.values()) == set()
    assert "Plug-In" in mine


@pytest.mark.parametrize("ptype", TYPES)
def test_each_drawn_attribute_changes_the_drawing(ptype) -> None:
    """Every row draws the value its own attribute states, and no two values share a picture."""
    kit.register_all()
    _, _, shape, param, count = EXAMPLES[ptype]
    rows = _spec(ptype).rows
    assert rows, ptype
    for row in rows:
        assert row.shape == shape
        assert dict(row.params) == {param: {at[0]: at[2] for at in row.attrs}[param].lower()}
    fill = kit.Fill("solid", "#c8312e", "#ffffff")
    drawings = {kit.render(shape, fill, params=dict(row.params)) for row in rows}
    assert len(rows) == len(drawings) == count


@pytest.mark.parametrize("ptype", [t for t in TYPES if t not in main_colors.EXCEPTIONS])
def test_each_type_offers_the_six_main_colors(ptype) -> None:
    sold = {color[0] for row in _spec(ptype).rows if not row.colorless for color in row.colors}
    assert sold >= MAIN


def test_only_the_highlighter_is_excused_a_main_color() -> None:
    """A highlighter's color is its fluorescent ink, so it is sold in the ink colors alone."""
    assert [t for t in TYPES if t in main_colors.EXCEPTIONS] == ["Highlighter Pen"]
    sold = {color[0] for row in _spec("Highlighter Pen").rows for color in row.colors}
    assert {"Yellow", "Green", "Blue"} <= sold
    assert sold.isdisjoint({"Black", "White"})


@pytest.mark.parametrize("ptype", TYPES)
def test_each_decoy_names_a_word_its_fields_do_not_hold(ptype) -> None:
    """A class 4 and a class 6 decoy per type, titled with its query's first word, which none of
    its attributes or colors holds, so a search for that word finds it by text alone."""
    spec = _spec(ptype)
    assert sorted(d.cls for d in spec.decoys) == [4, 6]
    for d in spec.decoys:
        word = d.query.split()[0]
        assert d.row.title.lower().startswith(word), (d.row.title, d.query)
        colors = [] if d.row.colorless else [color[0] for color in d.row.colors]
        fields = " ".join([*colors, *(at[2] for at in d.row.attrs)]).lower()
        assert fields, d.row.code
        assert word not in fields, (d.row.code, fields)


def _items_on(svg: bytes) -> int:
    """The items on a rendered sheet, every ``<use>`` replaced by what it copies."""
    root = ET.fromstring(svg)
    pf.inline_uses(root)
    for parent in list(root.iter()):
        for defs in parent.findall(f"{pf.NS}defs"):
            parent.remove(defs)
    return sum(el.get("class") == "pack-copy" for el in root.iter()) or 1


def test_every_picture_shows_the_count_its_sku_sells() -> None:
    """A pack of 20 markers is drawn as twenty on their card, and a single tool as one."""
    sold: collections.Counter[int] = collections.Counter()
    wrong = {}
    rows = _all_rows()
    assert rows
    for row in rows:
        doc = row.doc()
        assert doc["skus"], f"{row.title} has no SKU to draw"
        for sku in doc["skus"]:
            pack = sku.get("pack_size", "Single")
            count = 1 if pack == "Single" else int(pack.split()[0])
            sold[count] += 1
            shown = _items_on(image_release.render(doc, sku))
            if shown != count:
                wrong[sku["sku"]] = (shown, count)
    assert set(sold) == {1, 4, 6, 8, 20}
    assert wrong == {}


def test_every_style_fills_half_its_picture() -> None:
    """Each style, not only the type's most common one, in every pack it is sold in (one color
    each: the color does not change the outline)."""
    rows = _all_rows()
    assert rows
    low = {}
    for row in rows:
        doc = row.doc()
        assert doc["skus"], row.code
        packs = {sku.get("pack_size", "Single"): sku for sku in doc["skus"]}
        for sku in packs.values():
            svg = image_release.render(doc, sku, styled=False)
            cover = pf.measure(svg, pf.TURN_AREA).cover
            if cover < 0.5:
                low[sku["sku"]] = round(cover, 3)
    assert low == {}
