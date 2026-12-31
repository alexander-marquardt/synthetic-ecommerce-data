"""Device cases and stands, slice 3's fourth group (gen#1450).

Tablet cases, earbud cases, smartwatch cases, phone stands, smartwatch stands and phone ring
holders were the seventh most asked-for group the catalogue lacked. Six types join the
Electronics department's accessories, each with a spec of its own in ``type_specs`` and drawn by
:mod:`kit_device_cases`. These checks hold the group's Done-when: the ceiling build has every
example type of the group in a category leaf of its own, and each drawn attribute changes the
picture.
"""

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
    type_registry,
)

ACC = ("Electronics", "Accessories")
#: Each product type -> its spec's key, its drawing shape, the drawn attribute and how many values
#: its rows sell. Its leaf is its plural ("Tablet Cases").
KEYS = {
    "Tablet Case": ("tablet_case", "tablet_case", "tablet_case_style", 4),
    "Earbud Case": ("earbud_case", "earbud_case", "earbud_case_style", 3),
    "Smartwatch Case": ("smartwatch_case", "watch_case", "watch_case_style", 3),
    "Phone Stand": ("phone_stand", "phone_stand", "phone_stand_style", 3),
    "Smartwatch Stand": ("smartwatch_stand", "watch_stand", "watch_stand_style", 3),
    "Phone Ring Holder": ("phone_ring_holder", "ring_holder", "ring_style", 3),
}
TYPES = tuple(KEYS)
#: A case is made for one device, so it names the device it fits; a stand or a ring holder takes
#: any phone or watch.
CASES = ("Tablet Case", "Earbud Case", "Smartwatch Case")
#: What the shopper asks for (the issue's example types) -> its product type.
EXAMPLES = {
    "tablet case": "Tablet Case",
    "earbud case": "Earbud Case",
    "smartwatch case": "Smartwatch Case",
    "phone stand": "Phone Stand",
    "smartwatch stand": "Smartwatch Stand",
    "phone ring holder": "Phone Ring Holder",
}
MAIN = {"Red", "Blue", "Green", "Yellow", "Black", "White"}


def _path(ptype: str) -> tuple[str, ...]:
    """A case leaf nests under the cases' parent; a stand or a ring holder leaf does not."""
    return (*ACC, *(("Cases",) if ptype in CASES else ()), f"{ptype}s")


@pytest.fixture(scope="module")
def goods() -> list[dict]:
    return [r for r in ceiling_build().records if r["product_type"] in KEYS]


def _spec(ptype: str):
    return type_registry.specs()[KEYS[ptype][0]]


def _all_rows() -> list:
    """Every type's rows and its decoys' rows."""
    return [
        row
        for ptype in TYPES
        for row in (*_spec(ptype).rows, *(d.row for d in _spec(ptype).decoys))
    ]


@pytest.mark.parametrize("asked", EXAMPLES)
def test_each_example_type_has_a_leaf_of_its_own(goods, asked) -> None:
    ptype = EXAMPLES[asked]
    leaf = f"{ptype}s"
    mine = [r for r in ceiling_build().records if r["category_leaf"] == leaf]
    assert mine, leaf
    assert {r["product_type"] for r in mine} == {ptype}
    assert {tuple(r["category_path"]) for r in mine} == {_path(ptype)}
    assert [r["title"] for r in mine if ptype not in r["title"]] == []


@pytest.mark.parametrize("ptype", TYPES)
def test_a_type_lives_only_in_its_own_leaf(goods, ptype) -> None:
    held = {tuple(r["category_path"]) for r in goods if r["product_type"] == ptype}
    assert held == {_path(ptype)}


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
    _, shape, param, count = KEYS[ptype]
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
    rows = _spec(ptype).rows
    assert [row.code for row in rows if row.colorless] == []
    assert {color[0] for row in rows for color in row.colors} >= MAIN


@pytest.mark.parametrize("ptype", CASES)
def test_each_case_names_the_device_it_fits(ptype) -> None:
    rows = _spec(ptype).rows
    assert rows, f"{ptype} has no styles"
    for row in rows:
        fits = {at[0]: at[2] for at in row.attrs}.get("compatible_with")
        assert fits, row.code
        assert row.title.endswith(f"for {fits}"), (row.title, fits)


@pytest.mark.parametrize("ptype", TYPES)
def test_each_decoy_names_a_word_its_fields_do_not_hold(ptype) -> None:
    """A class 4 and a class 6 decoy per type, titled with its query's first word, which none of
    its attributes or colors holds, so a search for that word finds it by text alone."""
    spec = _spec(ptype)
    assert sorted(d.cls for d in spec.decoys) == [4, 6]
    for d in spec.decoys:
        word = d.query.split()[0]
        assert d.row.title.lower().startswith(word), (d.row.title, d.query)
        fields = " ".join([*(c[0] for c in d.row.colors), *(at[2] for at in d.row.attrs)]).lower()
        assert fields, d.row.code
        assert word not in fields, (d.row.code, fields)


def test_every_style_fills_half_its_picture() -> None:
    """Each style and its decoys, not only the type's most common one, in every color."""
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
