"""Kitchen storage and serving, slice 3's second group (gen#1450).

Pitchers, food trays, dish racks, cutlery drainers, tablecloths and placemats were the fourth most
asked-for group the catalogue lacked. Six types join ``Home > Kitchen & Dining``, each with a spec
of its own in ``type_specs`` and drawn by :mod:`kit_kitchen_serving`. These checks hold the group's
Done-when: the ceiling build has every example type of the group in a category leaf of its own, and
each drawn attribute changes the picture.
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
    type_registry,
)

ROOT = ["Home", "Kitchen & Dining"]
#: What the shopper asks for (the issue's example types): its type, which its titles name -> its
#: leaf, its spec's key and its drawing shape, the drawn attribute, and how many values that has.
EXAMPLES = {
    "Pitcher": ("Pitchers", "pitcher", "pitcher", "style", 4),
    "Food Tray": ("Food Trays", "food_tray", "food_tray", "style", 4),
    "Dish Rack": ("Dish Racks", "dish_rack", "dish_rack", "style", 4),
    "Cutlery Drainer": ("Cutlery Drainers", "cutlery_drainer", "cutlery_drainer", "style", 3),
    "Tablecloth": ("Tablecloths", "tablecloth", "tablecloth", "shape", 4),
    "Placemat": ("Placemats", "placemat", "placemat", "shape", 4),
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
    leaf = EXAMPLES[ptype][0]
    records = ceiling_build().records
    mine = [r for r in records if r["category_leaf"] == leaf]
    assert mine, leaf
    assert {r["product_type"] for r in mine} == {ptype}
    assert [r["category_path"] for r in mine if list(r["category_path"]) != [*ROOT, leaf]] == []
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


@pytest.mark.parametrize("ptype", TYPES)
def test_each_type_offers_the_six_main_colors(ptype) -> None:
    sold = {color[0] for row in _spec(ptype).rows if not row.colorless for color in row.colors}
    assert sold >= MAIN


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
    """A pack of 4 placemats is drawn as four, and everything else as one."""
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
    assert set(sold) == {1, 4}
    assert wrong == {}


def test_every_style_fills_half_its_picture() -> None:
    """Each style, not only the type's most common one, one item in every size: a tablecloth's
    smaller sizes are drawn smaller (:mod:`size_ladder`), and still fill half; a pack of four
    placemats is a layout of :mod:`pack_copies`."""
    rows = _all_rows()
    assert rows
    low = {}
    for row in rows:
        doc = row.doc()
        singles = [sku for sku in doc["skus"] if sku.get("pack_size", "Single") == "Single"]
        assert singles, row.code
        for sku in singles:
            svg = image_release.render(doc, sku, styled=False)
            cover = pf.measure(svg, pf.TURN_AREA).cover
            if cover < 0.5:
                low[sku["sku"]] = round(cover, 3)
    assert low == {}
