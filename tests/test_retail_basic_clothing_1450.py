"""Basic clothing the catalog did not carry, slice 3's group of rank 10 (gen#1450).

Kids' underwear, snow trousers, rompers, leotards, overalls, baby trousers and girls' skirts were
among the groups shoppers asked for that the catalog lacked. Each is a spec of its own in
``type_specs`` with a leaf of its own, drawn by :mod:`kit_basic_clothing`. These checks hold the
group's Done-when: the ceiling build has every example type of the group in a category leaf of
its own, and each drawn attribute changes the picture.
"""

from __future__ import annotations

import collections
import re
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from retail_ceiling import ceiling_build  # noqa: E402
from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    kit_basic_clothing,
    type_registry,
)

#: What the shopper asks for (the issue's example types): its type, which its titles name -> its
#: path, its spec's key and its drawing shape, the drawn attribute, and how many values that has.
EXAMPLES = {
    "Kids Underwear": (("Kids", "Underwear"), "kids_underwear", "style", 3),
    "Snow Trousers": (
        ("Sports & Outdoors", "Winter Sports", "Snow Trousers"),
        "snow_trousers",
        "style",
        3,
    ),
    "Romper": (("Womens", "Rompers"), "romper", "sleeve", 3),
    "Leotard": (("Kids", "Girls", "Leotards"), "leotard", "sleeve", 3),
    "Overalls": (("Kids", "Overalls"), "overalls", "length", 3),
    "Baby Trousers": (("Kids", "Baby", "Baby Trousers"), "baby_trousers", "style", 3),
    "Girls Skirt": (("Kids", "Girls", "Girls Skirts"), "girls_skirt", "style", 3),
}
TYPES = tuple(EXAMPLES)
#: The types sold as clothing, whose text-match decoys come from their apparel plan (gen#311);
#: snow trousers are winter sports gear and carry decoys of their own.
APPAREL = tuple(t for t in TYPES if t != "Snow Trousers")
MAIN = {"Red", "Blue", "Green", "Yellow", "Black", "White"}


@pytest.fixture(scope="module")
def goods() -> list[dict]:
    return [r for r in ceiling_build().records if r["product_type"] in EXAMPLES]


def _spec(ptype: str):
    return type_registry.specs()[EXAMPLES[ptype][1]]


@pytest.mark.parametrize("ptype", TYPES)
def test_each_example_type_has_a_leaf_of_its_own(ptype) -> None:
    path = list(EXAMPLES[ptype][0])
    records = ceiling_build().records
    mine = [r for r in records if r["category_leaf"] == path[-1]]
    assert mine, path
    assert {r["product_type"] for r in mine} == {ptype}
    assert [r["category_path"] for r in mine if list(r["category_path"]) != path] == []
    assert {r["category_leaf"] for r in records if r["product_type"] == ptype} == {path[-1]}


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
    _, key, param, count = EXAMPLES[ptype]
    rows = _spec(ptype).rows
    assert rows, ptype
    for row in rows:
        assert row.shape == key
        assert dict(row.params) == {param: {at[0]: at[2] for at in row.attrs}[param].lower()}
    fill = kit.Fill("solid", "#c8312e", "#ffffff")
    drawings = {kit.render(key, fill, params=dict(row.params)) for row in rows}
    assert len(rows) == len(drawings) == count


@pytest.mark.parametrize("ptype", TYPES)
def test_each_type_offers_the_six_main_colors(ptype) -> None:
    sold = {color[0] for row in _spec(ptype).rows for color in row.colors}
    assert sold >= MAIN


@pytest.mark.parametrize("ptype", APPAREL)
def test_each_clothing_type_plans_three_real_compounds(ptype) -> None:
    """A class 2 apparel decoy per compound: a real name of the type that holds another word."""
    plan = _spec(ptype).apparel
    assert plan is not None and len(plan.compounds) == 3, ptype
    for word, phrase in plan.compounds:
        assert word in phrase.lower().split(), (word, phrase)


@pytest.mark.parametrize("ptype", APPAREL)
def test_no_compound_names_a_drawn_value_of_its_own_type(ptype) -> None:
    """A class 2 decoy is a clone of any row, so a word that is one of the type's own styles,
    sleeves or lengths would title a product with a value its picture and field deny ("Tutu Skirt"
    on a tiered skirt). A tank or a camisole is sleeveless, so neither names a garment sold by its
    sleeve."""
    spec = _spec(ptype)
    param = EXAMPLES[ptype][2]
    drawn = {w for row in spec.rows for w in dict(row.params)[param].split()}
    assert drawn, ptype
    if param == "sleeve":
        drawn |= {"tank", "camisole"}
    assert [phrase for word, phrase in spec.apparel.compounds if word in drawn] == []


@pytest.mark.parametrize("sleeve", kit_basic_clothing.SLEEVES)
def test_a_named_belt_colors_the_belt_and_nothing_else(sleeve) -> None:
    """A "Romper with Red Belt" is red on the strip, the tails and the knot the kit draws, on
    their own outlines, and nowhere else: not on the hips beside them."""
    kit.register_all()
    red = "#ff0000"
    fill = kit.Fill("solid", "#00ff00", "#ffffff")
    plain = kit.render("romper", fill, params={"sleeve": sleeve})
    belted = kit.render("romper", replace(fill, detail=("belt", red)), params={"sleeve": sleeve})
    strip, tails, knot = re.findall(
        rf'<path d="([^"]*)" fill="{red}"[^>]* data-part="belt"/>', belted
    )
    assert belted.count(red) == belted.count('data-part="belt"') == 3
    drawn = re.findall(r' d="([^"]*)"', plain)
    assert strip in drawn and tails in drawn
    assert '<circle cx="200" cy="218" r="7"' in plain
    assert knot == "M193,218 a7,7 0 1,0 14,0 a7,7 0 1,0 -14,0 Z"


def test_the_snow_trousers_decoys_name_a_word_their_fields_do_not_hold() -> None:
    """A class 4 and a class 6 decoy, titled with its query's first word, which none of its
    attributes or colors holds, so a search for that word finds it by text alone."""
    spec = _spec("Snow Trousers")
    assert sorted(d.cls for d in spec.decoys) == [4, 6]
    for d in spec.decoys:
        word = d.query.split()[0]
        assert d.row.title.lower().startswith(word), (d.row.title, d.query)
        fields = " ".join([*(c[0] for c in d.row.colors), *(at[2] for at in d.row.attrs)]).lower()
        assert fields, d.row.code
        assert word not in fields, (d.row.code, fields)


def test_every_style_fills_half_its_picture() -> None:
    """Each style, not only the type's most common one, in every color it is sold in."""
    rows = [row for ptype in TYPES for row in _spec(ptype).rows]
    assert rows
    low = {}
    for row in rows:
        doc = row.doc()
        assert doc["skus"], row.code
        for sku in doc["skus"]:
            svg = image_release.render(doc, sku, styled=False)
            cover = pf.measure(svg, pf.TURN_AREA).cover
            if cover < 0.5:
                low[sku["sku"]] = round(cover, 3)
    assert low == {}
