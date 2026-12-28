"""Electronics cameras and camera accessories, slice 2 (gen#1450).

US shoppers ask for cameras more than for any other electronics the catalogue lacked. The slice
adds three types under ``Electronics > Cameras``: ``type_specs/camera.py``, ``camera_lens.py`` and
``camera_accessory.py``, drawn by :mod:`kit_cameras`. These checks hold its Done-when: the ceiling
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
    type_registry,
)

ROOT = ("Electronics", "Cameras")
KEYS = {
    "Camera": "camera",
    "Camera Lens": "camera_lens",
    "Camera Accessory": "camera_accessory",
}
TYPES = tuple(KEYS)
#: What the shopper asks for (the issue's example types) -> its leaf, its type and a title word.
EXAMPLES = {
    "digital camera": ("Digital Cameras", "Camera", "Digital Camera"),
    "action camera": ("Action Cameras", "Camera", "Action Camera"),
    "instant camera": ("Instant Cameras", "Camera", "Instant Camera"),
    "camera lens": ("Camera Lenses", "Camera Lens", "Camera Lens"),
    "studio flash": ("Studio Flashes", "Camera Accessory", "Studio Flash"),
    "smartphone video kit": ("Smartphone Video Kits", "Camera Accessory", "Smartphone Video Kit"),
    "follow focus unit": ("Follow Focus Units", "Camera Accessory", "Follow Focus Unit"),
}
#: Each shape's drawn param (its attribute's key) and how many values its rows sell.
DRAWN = {
    "camera": ("camera_style", 8),
    "camera_lens": ("lens_style", 6),
    "studio_flash": ("flash_head", 4),
    "phone_video_kit": ("video_kit_style", 4),
    "follow_focus": ("follow_focus_style", 4),
}
MAIN = {"Red", "Blue", "Green", "Yellow", "Black", "White"}


@pytest.fixture(scope="module")
def cameras() -> list[dict]:
    return [r for r in ceiling_build().records if tuple(r["category_path"][:2]) == ROOT]


def _spec(ptype: str):
    return type_registry.specs()[KEYS[ptype]]


def _rows() -> list:
    return [row for ptype in TYPES for row in _spec(ptype).rows]


@pytest.mark.parametrize("asked", EXAMPLES)
def test_each_example_type_has_a_leaf_of_its_own(cameras, asked) -> None:
    leaf, ptype, words = EXAMPLES[asked]
    mine = [r for r in cameras if r["category_leaf"] == leaf]
    assert mine, leaf
    assert {r["product_type"] for r in mine} == {ptype}
    assert [r["title"] for r in mine if words not in r["title"]] == []


def test_the_slice_has_no_leaf_but_the_examples(cameras) -> None:
    assert {r["category_leaf"] for r in cameras} == {leaf for leaf, _, _ in EXAMPLES.values()}


def test_ids_titles_and_skus_are_unique(cameras) -> None:
    assert cameras
    values = {
        "product_id": [r["product_id"] for r in cameras],
        "title": [r["title"] for r in cameras],
        "sku": [s["sku"] for r in cameras for s in r["skus"]],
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
        assert dict(row.params) == {param: {at[0]: at[2] for at in row.attrs}[param].lower()}
    fill = kit.Fill("solid", "#c8312e", "#ffffff")
    drawings = {kit.render(shape, fill, params=dict(row.params)) for row in rows}
    assert len(rows) == len(drawings) == count


def test_a_gloss_arc_is_a_white_stroke_through_its_three_points() -> None:
    arc = kit._gloss_arc((70, 130), (92.04, 66), (152, 42.26), 6, 0.55)
    assert 'd="M70.0,130.0 Q92.0,66.0 152.0,42.3"' in arc
    assert 'fill="none" stroke="#ffffff" stroke-width="6"' in arc
    assert 'stroke-opacity="0.55"' in arc


@pytest.mark.parametrize("ptype", TYPES)
def test_each_type_offers_the_six_main_colors(ptype) -> None:
    assert {color[0] for row in _spec(ptype).rows for color in row.colors} >= MAIN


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
