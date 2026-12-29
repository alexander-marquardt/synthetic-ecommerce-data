"""Automotive tires, wheels, car parts and trailer parts, slice 3's first group (gen#1450).

Car, trailer and motorcycle parts were the third most asked-for group the catalogue lacked. Four
types join the department: ``type_specs/tire.py``, ``car_wheel.py``, ``car_part.py`` and
``trailer_part.py``, drawn by :mod:`kit_vehicle_parts`. These checks hold the group's Done-when:
the ceiling build has every example type of the group in a category leaf of its own, and each
drawn attribute changes the picture.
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
    pack_copies,
    type_registry,
)

DEPARTMENT = "Automotive"
FAMILIES = {"Tires & Wheels", "Car Parts", "Trailer Parts"}
KEYS = {
    "Tire": "tire",
    "Car Wheel": "car_wheel",
    "Car Part": "car_part",
    "Trailer Part": "trailer_part",
}
TYPES = tuple(KEYS)
#: What the shopper asks for (the issue's example types) -> its leaf, its type and a title word.
EXAMPLES = {
    "tire": ("Tires", "Tire", "Tire"),
    "car wheel": ("Car Wheels", "Car Wheel", "Car Wheel"),
    "alternator": ("Alternators", "Car Part", "Alternator"),
    "radiator": ("Radiators", "Car Part", "Radiator"),
    "brake pads": ("Brake Pads", "Car Part", "Brake Pads"),
    "shock absorber": ("Shock Absorbers", "Car Part", "Shock Absorber"),
    "headlight bulb": ("Headlight Bulbs", "Car Part", "Headlight Bulb"),
    "trailer wiring harness": (
        "Trailer Wiring Harnesses",
        "Trailer Part",
        "Trailer Wiring Harness",
    ),
    "trailer roof vent": ("Trailer Roof Vents", "Trailer Part", "Trailer Roof Vent"),
}
#: The leaves that sell a motorcycle kind beside the car ones.
MOTORCYCLE = {"Tires", "Radiators", "Brake Pads", "Shock Absorbers"}
#: Each shape's drawn param (its attribute's key) and how many values its rows sell.
DRAWN = {
    "vehicle_tire": ("tire_type", 6),
    "car_wheel": ("wheel_style", 5),
    "alternator": ("alternator_style", 3),
    "radiator": ("radiator_style", 3),
    "brake_pads": ("brake_pad_fit", 3),
    "shock_absorber": ("shock_style", 4),
    "headlight_bulb": ("bulb_technology", 3),
    "trailer_harness": ("trailer_connector", 3),
    "trailer_roof_vent": ("vent_style", 3),
}
#: The types sold by color. No other part's color is what a shopper picks.
COLORED = ("Car Wheel", "Car Part")
MAIN = {"Red", "Blue", "Green", "Yellow", "Black", "White"}


@pytest.fixture(scope="module")
def parts() -> list[dict]:
    return [
        r
        for r in ceiling_build().records
        if r["category_path"][0] == DEPARTMENT and r["category_path"][1] in FAMILIES
    ]


def _spec(ptype: str):
    return type_registry.specs()[KEYS[ptype]]


def _rows() -> list:
    return [row for ptype in TYPES for row in _spec(ptype).rows]


@pytest.mark.parametrize("asked", EXAMPLES)
def test_each_example_type_has_a_leaf_of_its_own(parts, asked) -> None:
    leaf, ptype, words = EXAMPLES[asked]
    mine = [r for r in parts if r["category_leaf"] == leaf]
    assert mine, leaf
    assert {r["product_type"] for r in mine} == {ptype}
    assert [r["title"] for r in mine if words not in r["title"]] == []


def test_the_slice_has_no_leaf_but_the_examples(parts) -> None:
    assert {r["category_leaf"] for r in parts} == {leaf for leaf, _, _ in EXAMPLES.values()}


def test_ids_titles_and_skus_are_unique(parts) -> None:
    assert parts
    values = {
        "product_id": [r["product_id"] for r in parts],
        "title": [r["title"] for r in parts],
        "sku": [s["sku"] for r in parts for s in r["skus"]],
    }
    for field, held in values.items():
        assert [v for v, n in collections.Counter(held).items() if n > 1] == [], field


@pytest.mark.parametrize("shape", DRAWN)
def test_each_drawn_attribute_changes_the_drawing(shape) -> None:
    """Every row draws the value its own attribute states, and no two values share a picture."""
    kit.register_all()
    param, count = DRAWN[shape]
    rows = [row for row in _rows() if row.shape == shape]
    assert rows, shape
    for row in rows:
        drawn = {key: value for key, value in row.params if key != "count"}
        assert drawn == {param: {at[0]: at[2] for at in row.attrs}[param].lower()}
    fill = kit.Fill("solid", "#c8312e", "#ffffff")
    drawings = {kit.render(shape, fill, params=dict(row.params)) for row in rows}
    assert len(rows) == len(drawings) == count


@pytest.mark.parametrize("leaf", sorted(MOTORCYCLE))
def test_a_motorcycle_kind_is_sold_beside_the_car_ones(leaf) -> None:
    titles = [row.title for row in _rows() if row.path[-1] == leaf]
    kinds = {"Motorcycle" in title for title in titles}
    assert kinds == {True, False}, titles


@pytest.mark.parametrize("ptype", COLORED)
def test_each_type_sold_by_color_offers_the_six_main_colors(ptype) -> None:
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
    held = collections.Counter(el.get("class") for el in root.iter())
    return held["part-item"] or held["pack-copy"] or 1


def test_every_picture_shows_the_count_its_title_states() -> None:
    """Rows and decoys: "Set of 4" is four pads on the sheet, not four sets of four, and a set
    drawn in full carries no printed count over it."""
    rows = [*_rows(), *(d.row for ptype in TYPES for d in _spec(ptype).decoys)]
    stated: collections.Counter[int] = collections.Counter()
    wrong, tagged = {}, []
    for row in rows:
        doc = row.doc()
        count = pack_copies.stated(doc) or 1
        stated[count] += 1
        assert doc["skus"], f"{row.title} has no SKU to draw"
        for sku in doc["skus"]:
            svg = image_release.render(doc, sku)
            if _items_on(svg) != count:
                wrong[row.title] = (_items_on(svg), count)
            if b"pack-tag" in svg:
                tagged.append(row.title)
    assert stated == {1: 29, 2: 11, 4: 1}
    assert wrong == {}
    assert tagged == []


def test_every_style_fills_half_its_picture() -> None:
    """Each style, not only the type's most common one."""
    rows = _rows()
    assert rows
    low = {}
    for row in rows:
        doc = row.doc()
        svg = image_release.render(doc, doc["skus"][0], styled=False)
        cover = pf.measure(svg, pf.TURN_AREA).cover
        if cover < 0.5:
            low[row.code] = round(cover, 3)
    assert low == {}
