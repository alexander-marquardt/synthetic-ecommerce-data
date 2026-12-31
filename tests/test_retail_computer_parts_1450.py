"""Computer parts and storage, slice 3's third group (gen#1450).

External and internal hard drives, solid state drives, USB flash drives, disc drives, graphics
cards (an external one among them), single-board computers and mouse pads were the sixth most
asked-for group the catalogue lacked. Seven types join the Electronics department, each with a
spec of its own in ``type_specs`` and drawn by :mod:`kit_computer_parts`. These checks hold the
group's Done-when: the ceiling build has every example type of the group in a category leaf of its
own, and each drawn attribute changes the picture.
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

STORAGE = ("Electronics", "Storage Drives")
COMPUTERS = ("Electronics", "Computers")
#: Each product type -> its spec's key, its drawing shape, the drawn attribute and how many values
#: its rows sell.
KEYS = {
    "Hard Drive": ("hard_drive", "hard_drive", "drive_style", 5),
    "Solid State Drive": ("solid_state_drive", "solid_state_drive", "ssd_style", 3),
    "USB Flash Drive": ("usb_flash_drive", "flash_drive", "flash_style", 4),
    "Disc Drive": ("disc_drive", "disc_drive", "disc_drive_style", 3),
    "Graphics Card": ("graphics_card", "graphics_card", "card_style", 5),
    "Single-Board Computer": ("single_board_computer", "single_board", "board_style", 4),
    "Mouse Pad": ("mouse_pad", "mouse_pad", "pad_style", 4),
}
TYPES = tuple(KEYS)
#: The types a shopper picks by color. A drive inside a computer, a graphics card and a bare board
#: come in the one finish they are made in, so their SKUs carry no color.
BY_COLOR = ("Hard Drive", "Solid State Drive", "USB Flash Drive", "Disc Drive", "Mouse Pad")
HDD, SSD = "Hard Drive", "Solid State Drive"
#: What the shopper asks for (the issue's example types and words) -> its category path, its type
#: and the words every title of that leaf holds.
EXAMPLES = {
    "external hard drive": ((*STORAGE, "External Hard Drives"), HDD, "External Hard Drive"),
    "internal hard drive": ((*STORAGE, "Internal Hard Drives"), HDD, "Internal Hard Drive"),
    "solid state drive": ((*STORAGE, "Solid State Drives"), SSD, SSD),
    "flash drive": ((*STORAGE, "USB Flash Drives"), "USB Flash Drive", "USB Flash Drive"),
    "disc drive": ((*STORAGE, "Disc Drives"), "Disc Drive", "Disc Drive"),
    "graphics card": ((*COMPUTERS, "Graphics Cards"), "Graphics Card", "Graphics Card"),
    "external graphics card": (
        (*COMPUTERS, "Graphics Cards", "External Graphics Cards"),
        "Graphics Card",
        "External Graphics Card",
    ),
    "single-board computer": (
        (*COMPUTERS, "Single-Board Computers"), "Single-Board Computer", "Single-Board Computer"
    ),
    "mouse pad": (("Electronics", "Accessories", "Mouse Pads"), "Mouse Pad", "Mouse Pad"),
}  # fmt: skip
MAIN = {"Red", "Blue", "Green", "Yellow", "Black", "White"}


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
    path, ptype, words = EXAMPLES[asked]
    mine = [r for r in ceiling_build().records if r["category_leaf"] == path[-1]]
    assert mine, path
    assert {r["product_type"] for r in mine} == {ptype}
    assert {tuple(r["category_path"]) for r in mine} == {path}
    assert [r["title"] for r in mine if words not in r["title"]] == []


@pytest.mark.parametrize("ptype", TYPES)
def test_a_type_lives_only_in_its_own_leaves(goods, ptype) -> None:
    held = {tuple(r["category_path"]) for r in goods if r["product_type"] == ptype}
    assert held
    assert held == {path for path, t, _ in EXAMPLES.values() if t == ptype}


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


@pytest.mark.parametrize("ptype", BY_COLOR)
def test_each_type_sold_by_color_offers_the_six_main_colors(ptype) -> None:
    sold = {color[0] for row in _spec(ptype).rows if not row.colorless for color in row.colors}
    assert sold >= MAIN


@pytest.mark.parametrize("ptype", sorted(set(TYPES) - set(BY_COLOR)))
def test_a_type_in_one_finish_carries_no_color(ptype) -> None:
    rows = _spec(ptype).rows
    assert rows
    assert [row.code for row in rows if not row.colorless] == []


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
    """Each style and its decoys, not only the type's most common one, in every capacity."""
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
