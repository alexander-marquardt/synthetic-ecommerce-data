"""Paints, clays, beads and craft supplies, slice 3's group of rank 9 (gen#1450).

Acrylic paint, modeling clay, craft beads, craft foam, sewing kits and iron-on patches were among
the groups shoppers asked for that the catalog lacked. Six types join ``Office & School``: four
under ``Art Supplies`` beside the colored pencils, and two under ``Sewing & Knitting`` beside the
embroidery kits, each with a spec of its own in ``type_specs`` and drawn by
:mod:`kit_craft_supplies`. Cross stitch patterns are the charts the cross stitch embroidery kits
already carry, so no type is added for them. These checks hold the group's Done-when: the ceiling
build has every example type of the group in a category leaf of its own, and each drawn attribute
changes the picture.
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
    kit_craft_supplies,
    type_registry,
)

ART = ("Office & School", "Art Supplies")
SEWING = ("Office & School", "Sewing & Knitting")
#: What the shopper asks for (the issue's example types): its type, which its titles name -> its
#: path, its spec's key and its drawing shape, the drawn attribute, and how many values that has.
EXAMPLES = {
    "Acrylic Paint": ((*ART, "Acrylic Paints"), "acrylic_paint", "container", 3),
    "Modeling Clay": ((*ART, "Modeling Clay"), "modeling_clay", "clay_type", 3),
    "Craft Beads": ((*ART, "Craft Beads"), "craft_beads", "bead_type", 4),
    "Craft Foam": ((*ART, "Craft Foam"), "craft_foam", "form", 4),
    "Sewing Kit": ((*SEWING, "Sewing Kits"), "sewing_kit", "style", 3),
    "Iron-On Patch": ((*SEWING, "Iron-On Patches"), "iron_on_patch", "design", 4),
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


def test_every_style_fills_half_its_picture() -> None:
    """Each style, not only the type's most common one, and each decoy, in every color it is
    sold in."""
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


def test_the_beads_fill_their_tray_from_edge_to_edge() -> None:
    """Rows of beads run from the tray's top to its bottom and each from its left to its right
    side, every other row offset by half a step, as beads settle in a tray."""
    step, lo, hi = 40, 50, 350
    places = kit_craft_supplies._grid(step, lo, lo, hi, hi)
    rows = sorted({y for _, y in places})
    assert rows[0] == lo and rows[-1] > hi - step
    firsts = [min(x for x, y in places if y == row) for row in rows]
    assert firsts == [lo + step / 2 * (i % 2) for i in range(len(rows))]
    assert [row for row in rows if max(x for x, y in places if y == row) <= hi - step] == []


def test_a_letter_mark_is_drawn_about_its_bead() -> None:
    """Each move of a letter's path is shifted to the bead, and the lines after it are kept."""
    assert kit_craft_supplies._at("M-10,-12 v24 M10,-12 v24 M-10,0 h20", 100, 50) == (
        "M90,38 v24 M110,38 v24 M90,50 h20"
    )
    assert kit_craft_supplies._at("M0,-12 v24 M-8,-12 h16", 7.5, 0) == "M7.5,-12 v24 M-0.5,-12 h16"
