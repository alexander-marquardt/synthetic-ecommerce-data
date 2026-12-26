"""Gifts costumes and dress-up, slice 1 (gen#1450).

US shoppers ask for costumes more than for any other product the catalogue lacked. The slice adds
three types under ``Gifts > Costumes & Dress-Up``: ``type_specs/costume.py``, ``costume_mask.py``
and ``costume_accessory.py``, drawn by :mod:`kit_costumes`. These checks hold its Done-when: the
ceiling build has every example type of the group in a category leaf of its own, and each drawn
attribute changes the picture.
"""

from __future__ import annotations

import collections
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from retail_ceiling import ceiling_build  # noqa: E402
from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    size_ladder,
    type_registry,
)

ROOT = ("Gifts", "Costumes & Dress-Up")
KEYS = {
    "Costume": "costume",
    "Costume Mask": "costume_mask",
    "Costume Accessory": "costume_accessory",
}
TYPES = tuple(KEYS)
#: What the shopper asks for (the issue's example types) -> its leaf, its type and a title word.
EXAMPLES = {
    "halloween costume": ("Halloween Costumes", "Costume", "Halloween Costume"),
    "costume": ("Character Costumes", "Costume", "Costume"),
    "cape": ("Costume Capes", "Costume", "Cape"),
    "costume mask": ("Character Masks", "Costume Mask", "Mask"),
    "art mask": ("Art Masks", "Costume Mask", "Art Mask"),
    "novelty headband": ("Novelty Headbands", "Costume Accessory", "Novelty Headband"),
    "fake mustache": ("Fake Mustaches", "Costume Accessory", "Fake Mustache"),
}
#: Each shape's drawn param and how many values its rows sell.
DRAWN = {
    "costume": ("theme", 15),
    "costume_mask": ("style", 6),
    "novelty_headband": ("style", 6),
    "fake_mustache": ("style", 4),
}
MAIN = {"Red", "Blue", "Green", "Yellow", "Black", "White"}


@pytest.fixture(scope="module")
def dress_up() -> list[dict]:
    return [r for r in ceiling_build().records if tuple(r["category_path"][:2]) == ROOT]


def _spec(ptype: str):
    return type_registry.specs()[KEYS[ptype]]


def _rows() -> list:
    return [row for ptype in TYPES for row in _spec(ptype).rows]


@pytest.mark.parametrize("asked", EXAMPLES)
def test_each_example_type_has_a_leaf_of_its_own(dress_up, asked) -> None:
    leaf, ptype, words = EXAMPLES[asked]
    mine = [r for r in dress_up if r["category_leaf"] == leaf]
    assert mine, leaf
    assert {r["product_type"] for r in mine} == {ptype}
    assert [r["title"] for r in mine if words not in r["title"]] == []


def test_the_slice_has_no_leaf_but_the_examples(dress_up) -> None:
    assert {r["category_leaf"] for r in dress_up} == {leaf for leaf, _, _ in EXAMPLES.values()}


def test_ids_titles_and_skus_are_unique(dress_up) -> None:
    assert dress_up
    values = {
        "product_id": [r["product_id"] for r in dress_up],
        "title": [r["title"] for r in dress_up],
        "sku": [s["sku"] for r in dress_up for s in r["skus"]],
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
        assert dict(row.params)[param] == {at[0]: at[2] for at in row.attrs}[param].lower()
    fill = kit.Fill("solid", "#c8312e", "#ffffff")
    drawings = {kit.render(shape, fill, params=dict(row.params)) for row in rows}
    assert len(rows) == len(drawings) == count


@pytest.mark.parametrize("ptype", TYPES)
def test_each_type_offers_the_six_main_colors(ptype) -> None:
    assert {color[0] for row in _spec(ptype).rows for color in row.colors} >= MAIN


def test_a_costume_is_sized_by_letter_for_an_adult_and_by_age_for_a_child() -> None:
    rows = _spec("Costume").rows
    assert {row.audience for row in rows} == {"adult", "kids"}
    for row in rows:
        sizes = [name for name, _ in row.sizes]
        assert sizes, row.code
        assert all(name.endswith(" Yrs") == (row.audience == "kids") for name in sizes), row.code
        assert ("Kids'" in row.title) == (row.audience == "kids"), row.title
        doc = row.doc()
        rungs = [size_ladder.primary(doc, sku) for sku in doc["skus"]]
        assert rungs == [("size", sku["size"]) for sku in doc["skus"]], row.code


@pytest.mark.parametrize("ptype", TYPES)
def test_each_decoy_names_a_color_its_fields_do_not_hold(ptype) -> None:
    """A class 4 and a class 6 decoy per type, titled with its query's color word and sold in one
    other color, so a search for that color finds it by text alone."""
    spec = _spec(ptype)
    assert sorted(d.cls for d in spec.decoys) == [4, 6]
    for d in spec.decoys:
        word = d.query.split()[0].title()
        assert d.row.title.startswith(word), (d.row.title, d.query)
        assert len(d.row.colors) == 1, d.row.code
        assert d.row.colors[0][0] != word, d.row.code


def test_every_style_fills_half_its_picture_at_its_smallest_size() -> None:
    """Each style, not only the type's most common one: a small size is drawn a little smaller."""
    low = {}
    for row in _rows():
        doc = row.doc()
        svg = image_release.render(doc, doc["skus"][0], styled=False)
        cover = pf.measure(svg, pf.TURN_AREA).cover
        if cover < 0.5:
            low[row.code] = round(cover, 3)
    assert low == {}


def test_no_row_names_a_weapon() -> None:
    """The issue adds no weapon: a costume neither comes with one nor speaks of one."""
    weapon = re.compile(r"\b(sword|dagger|knife|cutlass|gun|pistol|axe|blaster|scythe)s?\b", re.I)
    rows = [*_rows(), *(d.row for ptype in TYPES for d in _spec(ptype).decoys)]
    assert rows
    assert [r.code for r in rows if weapon.search(f"{r.title} {r.description}")] == []
