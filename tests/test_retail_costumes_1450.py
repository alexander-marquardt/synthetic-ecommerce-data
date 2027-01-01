"""Gifts costumes and dress-up, slice 1 (gen#1450).

US shoppers ask for costumes more than for any other product the catalogue lacked. The slice adds
three types under ``Gifts > Costumes & Dress-Up``: ``type_specs/costume.py``, ``costume_mask.py``
and ``costume_accessory.py``, drawn by :mod:`kit_costumes`. These checks hold its Done-when: the
ceiling build has every example type of the group in a category leaf of its own, and each drawn
attribute changes the picture. The second half holds the lit redraw of gen#1550.
"""

from __future__ import annotations

import collections
import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from retail_ceiling import ceiling_build  # noqa: E402
from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    kit,
    kit_costumes,
    scale,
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


# The lit redraw (gen#1550, slice 2): every product of the three types in the built templates is
# held at every pack it sells, so a product added later is too.
FLOOR = 0.5
SHAPES = {
    ("Costume", "costume"),
    ("Costume Mask", "costume_mask"),
    ("Costume Accessory", "novelty_headband"),
    ("Costume Accessory", "fake_mustache"),
}
BLUE = kit.Fill("solid", "#2d6bb5", "#ffffff")
#: Each shape's drawn param and the values it takes.
STYLES = {
    "costume": ("theme", tuple(kit_costumes.THEMES)),
    "costume_mask": ("style", tuple(kit_costumes.MASKS)),
    "novelty_headband": ("style", tuple(kit_costumes.HEADBANDS)),
    "fake_mustache": ("style", kit_costumes.MUSTACHES),
}
STYLE_DRAWINGS = [
    (shape, param, value) for shape, (param, values) in STYLES.items() for value in values
]


@functools.cache
def _records() -> tuple[dict, ...]:
    return tuple(r for r in scale.templates() if r["product_type"] in TYPES)


def _draw(shape: str, param: str, value: str) -> str:
    return kit.render(shape, BLUE, params={param: value})


def test_the_sweep_reads_the_four_shapes_as_textured() -> None:
    rows, _, _, _ = pf.sweep(list(_records()))
    assert {(r["type"], r["shape"]) for r in rows} == SHAPES
    assert [r for r in rows if r["flat"] or r["area"] < FLOOR] == []


@pytest.mark.parametrize("ptype", TYPES)
def test_every_pack_fills_half_the_area_lit_shaded_and_in_its_color(ptype: str) -> None:
    recs = [r for r in _records() if r["product_type"] == ptype]
    assert len(recs) >= 6
    bad, colors = [], set()
    for rec in recs:
        assert rec["skus"], "a product is sold in at least one pack"
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False).decode()
            got = pf.measure(svg, pf.TURN_AREA)
            base = export.drawing_spec(rec, sku)["swatch"]["hex"]
            colors.add(base)
            lit = got.highlight and got.shadow and not got.flat
            if got.cover < FLOOR or not lit or f'"{base}"' not in svg:
                bad.append((sku["sku"], got))
    assert len(colors) >= 6
    assert bad == []


def test_each_style_is_drawn_in_the_material_its_row_states() -> None:
    """A mustache is hair by hair, so its material is no tile (its own test holds it)."""
    stated = {}
    for spec in type_registry.specs().values():
        if spec.product_type in TYPES:
            for row in spec.rows:
                at = {a[0]: a[2].lower() for a in row.attrs}
                if at["material"] != "synthetic hair":
                    stated[at.get("theme") or at["style"]] = at["material"]
    assert len(stated) == 27
    assert stated == kit_costumes.STUFF


@pytest.mark.parametrize(("shape", "param", "value"), STYLE_DRAWINGS)
def test_each_drawing_shows_its_material_and_defines_what_it_uses(
    shape: str, param: str, value: str
) -> None:
    svg = _draw(shape, param, value)
    used = set(re.findall(r"url\(#(cos-[^)]+)\)", svg))
    defined = re.findall(r'id="(cos-[^"]+)"', svg)
    assert used == set(defined)
    assert len(defined) == len(set(defined)), "each light is defined once"
    stuff = kit_costumes.STUFF.get(value, "plastic").replace(" ", "-")
    # the smooth plastics carry a gleam in place of a tile
    assert f"cos-{stuff}" in used or stuff == "plastic"
    assert 'class="cast"' in svg
    assert 'class="lit"' in svg


@pytest.mark.parametrize("style", kit_costumes.MUSTACHES)
def test_a_mustache_is_drawn_hair_by_hair_in_shades_of_its_color(style: str) -> None:
    svg = _draw("fake_mustache", "style", style)
    strands = re.findall(r'<path class="thread" d="([^"]+)" fill="none" stroke="([^"]+)"', svg)
    hairs = {c: sum(d.count("M") for d, color in strands if color == c) for _, c in strands}
    tones = [kit._shade(BLUE.base, 0.2), kit._shade(BLUE.base, 0.45),
             kit._tint(BLUE.base, 0.3), kit._tint(BLUE.base, 0.5)]  # fmt: skip
    assert all(hairs.get(tone, 0) >= 6 for tone in tones), hairs


@pytest.mark.parametrize("style", ["bunny ears", "reindeer antlers"])
def test_a_fur_ear_has_hairs_standing_off_its_edge(style: str) -> None:
    def fringe(value: str) -> int:
        svg = _draw("novelty_headband", "style", value)
        threads = re.findall(r'<path class="thread" d="([^"]+)"', svg)
        return max((d.count("M") for d in threads), default=0)

    assert fringe(style) >= 40
    assert fringe("devil horns") < 10


def test_a_knight_wears_mail_and_steel_and_a_princess_a_gold_crown() -> None:
    knight = _draw("costume", "theme", "knight")
    assert 'fill="url(#cos-mail)"' in knight
    assert 'fill="url(#cos-steel)"' in knight
    assert 'fill="url(#cos-gold)"' in _draw("costume", "theme", "princess")


#: A detail whose color turns on the SKU's: its shape and value, a piece of its outline, then the
#: SKU's color and the detail's, twice.
DETAILS = [
    ("costume", "theme", "witch", "M186,112 L214,132",
     (("#2d2d33", "#ece6d8"), ("#f7f3e8", kit_costumes.DARK))),
    ("costume", "theme", "skeleton", "M200,98 L200,214",
     (("#2d2d33", kit_costumes.BONE), ("#f7f3e8", "#4a4a52"))),
    ("costume", "theme", "vampire", "M150,96 L250,96 L300,346",
     (("#2d2d33", kit_costumes.RED), (kit_costumes.RED, kit_costumes.DARK))),
    ("costume", "theme", "satin cape", "M200.0,166.0 L214.3,204.3",
     (("#2d2d33", kit_costumes.GOLD_PAINT), ("#f7f3e8", kit_costumes.RED))),
    ("costume_mask", "style", "cat", "M150,260 L82,244",
     (("#2d2d33", "#f4f1ea"), ("#f7f3e8", kit_costumes.DARK))),
    ("costume_mask", "style", "venetian", kit_costumes.disc(200, 180, 9, 11),
     (("#2d2d33", kit_costumes.RED), (kit_costumes.RED, "#3f6fb5"))),
]  # fmt: skip


@pytest.mark.parametrize(("shape", "param", "value", "outline", "colors"), DETAILS)
def test_a_detail_takes_a_color_that_shows_on_the_skus(
    shape: str,
    param: str,
    value: str,
    outline: str,
    colors: tuple[tuple[str, str], tuple[str, str]],
) -> None:
    ours = {detail for _, detail in colors}
    assert colors, "each row of DETAILS names the SKU colors to draw in"
    for base, detail in colors:
        svg = kit.render(shape, kit.Fill("solid", base, "#ffffff"), params={param: value})
        elements = re.findall(r"<path [^>]*>", svg)
        drawn = [e for e in elements if f'd="{outline}' in e]
        shown = {c for e in drawn for c in ours if f'"{c}"' in e}
        assert shown == {detail}, (value, base)
