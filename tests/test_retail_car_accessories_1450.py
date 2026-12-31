"""Car accessories and care, slice 3's eleventh group (gen#1450).

Car seat organizers, cup holder coasters, car stickers, tail light repair tape, windshield water
repellents, dent repair kits and motorcycle covers were the eleventh most asked-for group the
catalog lacked. Seven types join ``Automotive``, each with a spec of its own in ``type_specs`` and
drawn by :mod:`kit_car_accessories`. These checks hold the group's Done-when: the ceiling build has
every example type of the group in a category leaf of its own, and each drawn attribute changes the
picture.
"""

# ruff: noqa: E501 -- the example table reads better a type per line than wrapped.

from __future__ import annotations

import collections
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from retail_ceiling import ceiling_build  # noqa: E402
from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    main_colors,
    scale,
    type_registry,
)

#: What the shopper asks for (the issue's example types): its type, which its titles name -> its
#: category path, its spec's key and its drawing shape, the drawn attribute, and how many values
#: that has.
EXAMPLES = {
    "Car Seat Organizer": (("Automotive", "Interior", "Car Seat Organizers"), "car_seat_organizer", "seat_organizer", "style", 4),
    "Cup Holder Coaster": (("Automotive", "Interior", "Cup Holder Coasters"), "cup_holder_coaster", "cup_holder_coaster", "style", 3),
    "Car Sticker": (("Automotive", "Exterior", "Car Stickers"), "car_sticker", "car_sticker", "design", 3),
    "Tail Light Repair Tape": (("Automotive", "Exterior", "Tail Light Repair Tape"), "tail_light_repair_tape", "tail_light_tape", "form", 3),
    "Dent Repair Kit": (("Automotive", "Exterior", "Dent Repair Kits"), "dent_repair_kit", "dent_repair_kit", "kit_type", 3),
    "Windshield Water Repellent": (("Automotive", "Car Care", "Windshield Water Repellents"), "windshield_water_repellent", "water_repellent", "form", 3),
    "Motorcycle Cover": (("Automotive", "Motorcycle", "Motorcycle Covers"), "motorcycle_cover", "motorcycle_cover", "style", 3),
}  # fmt: skip
TYPES = tuple(EXAMPLES)
MAIN = {"Red", "Blue", "Green", "Yellow", "Black", "White"}
#: The types sold by color whose colors are set by what they match, not chosen: a tail light lens is
#: red, amber, clear or smoked grey (``main_colors.EXCEPTIONS``).
LENS_COLORED = {"Tail Light Repair Tape": {"Red", "Amber", "Clear", "Grey"}}
COLORLESS = {"Dent Repair Kit", "Windshield Water Repellent"}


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
    path = list(EXAMPLES[ptype][0])
    records = ceiling_build().records
    mine = [r for r in records if r["category_leaf"] == path[-1]]
    assert mine, path
    assert {r["product_type"] for r in mine} == {ptype}
    assert [r["category_path"] for r in mine if list(r["category_path"]) != path] == []
    assert [r["title"] for r in mine if ptype not in r["title"]] == []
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
def test_each_type_sold_by_color_offers_its_colors(ptype) -> None:
    """The six main colors, or the lens colors a tail light tape matches; a kit and a bottle carry
    no color a shopper picks."""
    rows = _spec(ptype).rows
    assert rows, ptype
    sold = {color[0] for row in rows if not row.colorless for color in row.colors}
    if ptype in COLORLESS:
        assert all(row.colorless for row in rows)
    else:
        assert sold >= LENS_COLORED.get(ptype, MAIN)


@pytest.mark.parametrize("ptype", sorted(LENS_COLORED))
def test_a_lens_colored_type_is_built_in_its_lens_colors_only(ptype) -> None:
    """The build gives a type that lacks a main color that color, unless ``main_colors.EXCEPTIONS``
    lists it: a tail light lens is never blue."""
    styles = [r for r in scale.templates() if r["product_type"] == ptype and r.get("color_options")]
    assert styles, ptype
    assert main_colors.offered(styles) == LENS_COLORED[ptype]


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


def test_every_style_fills_half_its_picture() -> None:
    """Each style and decoy, in every color it is sold in."""
    rows = _all_rows()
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
