"""Soft toys are drawn sewn and bath toys molded, and each fills half the product area (#1197).

The two types share the motifs of ``kit_motifs``, and one motif is many products (a ``bird`` is an
owl, a duckling or a set of nesting cups). Every SKU of every built template is rendered and
measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_textured_looks_1559.py`` does. The one pack sold is the set of three bath cats."""

from __future__ import annotations

import functools
import hashlib
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    house_styles,
    image_release,
    kit,
    kit_bath_toys,
    kit_plush_parts,
    kit_soft_toys,
    scale,
    sheet_extent,
    toy_looks,
)

FLOOR = 0.50
TYPES = ("Soft Toy", "Bath Toy")
#: (product type, shape) -> the SKUs its built templates hold at least, so no emptied category
#: passes.
FEWEST = {
    ("Soft Toy", "bird"): 11,
    ("Soft Toy", "cat"): 6,
    ("Soft Toy", "dinosaur"): 9,
    ("Soft Toy", "star"): 2,
    ("Soft Toy", "whale"): 4,
    ("Bath Toy", "bird"): 6,
    ("Bath Toy", "cat"): 3,
    ("Bath Toy", "dinosaur"): 4,
    ("Bath Toy", "whale"): 4,
}
#: The flat motif, which a type with no look keeps and a print repeats: the digest of its picture.
MOTIFS = {
    "bird": "a622b0941571b258e49828fe024600fc28207563f59118d682d1dca8dbcc7a6e",
    "cat": "b5c9e34f93a716fc9235607480303d473a3188f4a2ae002188f92e3ac6c507be",
    "dinosaur": "9ad7147f2433e72cd1d9c00ba3dab6a16d7d61e9cbae3c0b7e6c0cc6d268e894",
    "star": "a2e55a9f6c677d1a999cc54a46e38a8f79274805b0103a23d4255975441a2bc8",
    "whale": "809c54e89a611ae35fc9baf5103ea626596c220b53b2a56e6fcc541a0c1484b1",
}


@functools.cache
def _toys() -> tuple[dict, ...]:
    shapes = {shape for _, shape in FEWEST}
    return tuple(r for r in scale.templates() if r["drawing"]["shape"] in shapes)


def _records(category: tuple[str, str]) -> list[dict]:
    recs = [r for r in _toys() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert recs, f"no built template is {category}"
    return recs


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


def _titled(title: str) -> dict:
    return next(r for r in _toys() if r["title"] == title)


def _picture(title: str) -> str:
    rec = _titled(title)
    return _svg(rec, rec["skus"][0])


@pytest.mark.parametrize("category", FEWEST, ids=" ".join)
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    short, checked = [], 0
    for rec in _records(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST[category], (category, checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


@pytest.mark.parametrize("category", FEWEST, ids=" ".join)
def test_every_toy_stays_on_its_sheet_clear_of_its_logo_and_shows_its_color(category):
    looks = 0
    for rec in _records(category):
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            look = export.drawing_spec(rec, sku).get("params", {}).get("look")
            assert look == category[0].lower(), rec["title"]
            plain, svg = _svg(rec, sku), _svg(rec, sku, styled=True)
            assert f'fill="{image_release.colorway_drawing(rec, sku)["base"]}"' in plain, sku["sku"]
            assert sheet_extent.overrun(plain) == 0, sku["sku"]
            assert sheet_extent.overrun(svg) == 0, sku["sku"]
            looks += 1
            if style.mark == house_styles.NO_MARK:
                continue
            top, bottom = house_styles.reach(style, rec["brand"])
            product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
            defs = "".join(re.findall(r"<defs>.*?</defs>", svg.split('<g class="product"')[0]))
            box = sheet_extent.reach(
                f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>'
            )
            assert box is not None
            assert box[1] >= top - 0.06, (sku["sku"], box, top)
            assert box[3] <= kit.SIZE - bottom + 0.06, (sku["sku"], box, bottom)
    assert looks >= FEWEST[category]


@pytest.mark.parametrize("shape", ["bird", "cat", "dinosaur", "whale"])
def test_a_soft_toy_is_sewn_and_a_bath_toy_of_the_same_motif_is_molded(shape):
    sewn = [_svg(r, r["skus"][0]) for r in _records(("Soft Toy", shape))]
    molded = [_svg(r, r["skus"][0]) for r in _records(("Bath Toy", shape))]
    assert all("url(#cloth-light)" in s and "url(#skin-light)" not in s for s in sewn)
    assert not any(_piled(s) for s in molded)
    foam = shape == "cat"  # matte, so it takes the soft light
    assert all(("url(#skin-light)" in s) != foam for s in molded)


def _piled(svg: str) -> bool:
    """Whether the picture draws a pile, a knit, ribs, a weave or a line of stitches."""
    return "stroke-dasharray" in svg or bool(
        re.search(r"M[\d.]+,[\d.]+ q[-\d.]+,[\d.]+ [-\d.]+", svg)
    )


def test_each_kind_of_toy_has_a_drawing_of_its_own():
    drawn: dict[tuple, set[str]] = {}
    for rec in _toys():
        if rec["product_type"] in TYPES:
            params = export.drawing_spec(rec, rec["skus"][0]).get("params", {})
            drawn.setdefault((params.get("look"), params.get("toy")), set()).add(rec["title"])
    assert len(drawn) == 20, sorted(drawn, key=str)


def test_a_type_of_these_shapes_with_no_look_keeps_the_flat_motif():
    others = [r for r in _toys() if r["product_type"] not in TYPES]
    assert len(others) >= 20, "night lights, toy figures and decorations share the shapes"
    for rec in others:
        assert toy_looks.params(rec) == {} and toy_looks.look(rec) is None, rec["title"]
    fill = kit.Fill("solid", "#6f8f4a")
    drawn = {s: hashlib.sha256(kit.render(s, fill).encode()).hexdigest() for s in MOTIFS}
    assert drawn == MOTIFS


def test_a_set_of_three_cats_draws_three_and_a_cup_set_draws_its_cups():
    assert 'data-count="3"' in _picture("Foam Cat Bath Floaters, Set of 3")
    assert _picture("Recycled Plastic Bird Pouring Cups").count('class="cup"') == 4
    assert _picture("Recycled Plastic Whale Bath Set").count('class="cup"') == 3
    assert 'class="cup"' not in _picture("Silicone Whale Bath Squirter")


def _drawn(draw, toy: str, material: str, base: str = "#8fb8de") -> str:
    """One toy in one material on a bare sheet, its ground shadow aside."""
    parts = "".join(draw(base, kit.Fill("solid", base), None, toy, material))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400">{parts}</svg>'


#: Every toy with every material the scaled build may derive it in.
SEWN = [(t, c) for t in kit_soft_toys.TOYS for c in kit_plush_parts.CLOTHS.values()]
MOLDED = [(t, s) for t in kit_bath_toys.TOYS for s in ("gloss", "satin", "foam")]


@pytest.mark.parametrize(
    ("draw", "toy", "material"),
    [(kit_soft_toys.soft, *own) for own in SEWN] + [(kit_bath_toys.bath, *own) for own in MOLDED],
    ids=lambda v: v if isinstance(v, str) else "",
)
def test_a_toy_fills_half_the_area_in_every_material_it_may_be_made_in(draw, toy, material):
    svg = _drawn(draw, toy, material)
    got = pf.measure(svg, pf.TURN_AREA)
    assert got.cover >= FLOOR and not got.flat, got
    assert sheet_extent.overrun(svg) == 0


def test_each_material_and_each_toy_draws_a_picture_of_its_own():
    assert len({_drawn(kit_soft_toys.soft, *own) for own in SEWN}) == len(SEWN) == 70
    assert len({_drawn(kit_bath_toys.bath, *own) for own in MOLDED}) == len(MOLDED) == 18


def test_the_toy_and_its_material_are_read_from_the_record():
    def read(ptype: str, shape: str, title: str, *made: str) -> dict[str, str]:
        facts = [{"key": "line", "value": "Foam"}, *({"key": "fabric", "value": m} for m in made)]
        return toy_looks.params(
            {
                "product_type": ptype,
                "title": title,
                "drawing": {"shape": shape},
                "attributes": facts,
            }
        )

    assert read("Soft Toy", "bird", "Knitted Owl", "Knitted") == {"toy": "owl", "cloth": "knit"}
    assert read("Soft Toy", "bird", "Bird") == {"toy": "small bird", "cloth": "plush"}
    assert read("Bath Toy", "bird", "Bath Duck", "Tin", "Silicone", "Foam") == {
        "toy": "duck",
        "skin": "satin",
    }
    assert read("Bath Toy", "whale", "Whale Bath Set") == {"toy": "whale and cups", "skin": "gloss"}
    assert read("Toy Figure", "bird", "Rubber Bird Figure") == {}
    assert read("Soft Toy", "car", "Plush Car") == {}


def test_the_parts_a_record_names_are_drawn():
    titles = {
        "The Home Run Team Mascot Soft Toy": "#b3282d",  # the baseball cap
        "Lovely and the Beast Plush Beast Soft Toy": "#7a2136",  # the velvet cape
        "The Haunted Dollhouse Ghost Cat Soft Toy": "#8fdc3c",  # the eyes that glow
        "Duck Run Duckling Soft Toy": kit_soft_toys.FELT_BEAK,
        "Frozen Story Seagull Soft Toy": kit_soft_toys.FELT_BEAK,  # its felt feet
        "Silicone Whale Bath Squirter": kit_bath_toys.WATER,
        "Dinosaur Bath Squirter": kit_bath_toys.WATER,
    }
    for title, color in titles.items():
        assert color in _picture(title), title
    assert kit_bath_toys.WATER not in _picture("Natural Rubber Bath Duck"), "it is sealed"
    assert "#8fdc3c" not in _picture("Plush Cat Soft Toy")


def test_a_sieve_a_pourer_and_a_sprinkler_are_three_cups_of_their_own():
    cups = _picture("Recycled Plastic Whale Bath Set").split('class="cup"')[1:]
    assert [cup.split("</g>")[0].count("<circle") for cup in cups] == [0, 9, 5]


def test_an_outline_mirrors_and_its_pile_stands_out_of_it_on_either_side():
    ring = kit_plush_parts.oval(150, 200, 60, 40)
    for outline in (ring, kit_plush_parts.mirrored(ring)):
        cx = sum(x for x, _ in outline) / len(outline)
        tufts = kit_plush_parts._tufts(outline, 8, 6)
        out = [((x - cx) / 60) ** 2 + ((y - 200) / 40) ** 2 for x, y in tufts]
        assert min(out) > 0.97 and max(out) > 1.15, (min(out), max(out))


def test_a_limb_is_as_wide_as_its_halves_and_round_at_both_ends():
    limb = kit_plush_parts.tube([(100, 100), (150, 100), (200, 100)], 10, 20)
    xs, ys = [x for x, _ in limb], [y for _, y in limb]
    assert (round(min(xs)), round(max(xs))) == (90, 220)
    assert 19 <= (max(ys) - min(ys)) / 2 <= 20.5


def test_marks_on_nearly_black_cloth_are_lighter_than_it_and_on_any_other_darker():
    assert kit_plush_parts._mark_color("#2a2a2e") == kit._tint("#2a2a2e", 0.26)
    assert kit_plush_parts._mark_color("#8fb8de") == kit._shade("#8fb8de", 0.24)
    assert kit_plush_parts.edge("#2a2a2e") != kit._shade("#2a2a2e", 0.52)
    assert kit_plush_parts.edge("#8fb8de") == kit._shade("#8fb8de", 0.52)
    assert (kit_soft_toys._on("#2c477e"), kit_soft_toys._on("#8fb8de")) == ("#f1ece2", "#22252b")


@pytest.mark.parametrize("cloth", kit_plush_parts.CLOTHS.values())
def test_the_marks_of_a_cloth_stay_inside_its_part(cloth):
    part = kit_plush_parts.oval(200, 200, 90, 90)
    marks = kit_plush_parts.sewn(part, "#8fb8de", "#8fb8de", cloth)[1:-1]
    assert len(marks) == 2, "one set in shade, one that catches the light"
    for mark in marks:
        starts = re.findall(r"M([\d.]+),([\d.]+)", mark)
        assert len(starts) > 20
        far = max(((float(x) - 200) ** 2 + (float(y) - 200) ** 2) ** 0.5 for x, y in starts)
        assert far < 92, far


@pytest.mark.parametrize("cloth", kit_plush_parts.CLOTHS.values())
def test_a_part_too_small_for_a_mark_draws_none_of_that_kind(cloth):
    bead = kit_plush_parts.oval(203, 203, 2, 2)
    drawn = kit_plush_parts.sewn(bead, "#8fb8de", "#8fb8de", cloth)
    assert len(drawn) == 2, drawn


def test_foam_has_pores_and_no_window_of_light_and_satin_a_softer_one_than_gloss():
    part = kit_plush_parts.oval(200, 200, 60, 60)
    count = {
        s: len(kit_plush_parts.molded(part, "#fff", "#8fb8de", s))
        for s in ("gloss", "satin", "foam")
    }
    assert count == {"gloss": 2, "satin": 2, "foam": 3}
    shine = {s: kit_plush_parts.shine(1, 1, 1, 1, 0, s) for s in count}
    assert shine["foam"] == ""
    assert 'opacity="0.72"' in shine["gloss"] and 'opacity="0.3"' in shine["satin"]
