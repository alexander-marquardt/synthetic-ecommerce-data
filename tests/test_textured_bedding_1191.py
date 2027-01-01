"""Eyeliner, mattress protectors, mattress toppers, bath mats, towels, bed pillows, sheet sets and
throws are drawn textured and fill half the product area (#1191, slice 1).

Each was a flat line drawing (or, for the two mattress types, a lit one far under the floor), and
filled 7% to 50% of the product area. Every SKU of every built template is rendered on the plain
sheet and measured with #1129's sweep, as ``tests/test_textured_surfaces_1193.py`` does, and no
picture paints outside the product area."""

from __future__ import annotations

import functools
import re
import sys
from collections import Counter
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    kit_bedding_storage,
    kit_textured,
    kit_textured_bedding,
    kit_textured_gifts,
    kit_textured_outfits,
    kit_textured_shoes,
    pouch_looks,
    scale,
)
from synthetic_ecommerce_data.domains.retail.kit import Fill  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Eyeliner", "eyeliner"): 3,
    ("Mattress Protector", "mattress_protector"): 115,
    ("Mattress Topper", "mattress_topper"): 50,
    ("Bath Mat", "bath_mat"): 75,
    ("Towel", "bath_towel"): 70,
    ("Pillow", "bed_pillow"): 30,
    ("Sheet Set", "sheet_set"): 350,
    ("Throws", "draped_throw"): 70,
}
#: look -> the param whose values each draw a picture of their own.
APART = {
    "foam": ("depth", ("3cm", "5cm", "7.5cm", "10cm")),
    "pile": ("texture", ("ribbed", "tufted", "slatted")),
    "terry": ("folded", ("1", "2", "3")),
    "folded_sheets": (
        "kind",
        ("cotton percale", "cotton sateen", "flannel", "linen", "microfiber", "bamboo"),
    ),
    "draped": ("edge", ("fringe", "bound", "pompom")),
}
#: The brand's tag on the plain sheet (``kit._brand_tag``).
TAG = re.compile(rb'<rect x="16" y="364"[^>]*/>')
#: look -> the shape it draws.
SHAPES = {"foam": "mattress_topper", "pile": "bath_mat", "terry": "bath_towel",
          "folded_sheets": "sheet_set", "draped": "draped_throw"}  # fmt: skip


@functools.cache
def _templates(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


@functools.cache
def _measured(svg: bytes, box: pf.Box) -> pf.Measure:
    """One measure per picture: several SKUs of a template draw the same one."""
    return pf.measure(svg, box)


def _pictures(category: tuple[str, str]) -> list[tuple[str, bytes]]:
    out = []
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        out += [(sku["sku"], image_release.render(rec, sku, styled=False)) for sku in rec["skus"]]
    return out


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    pictures = _pictures(category)
    assert len(pictures) >= FEWEST[category], (category, len(pictures))
    short = []
    for sku, svg in pictures:
        got = _measured(svg, pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((sku, got))
    assert short == [], f"{len(short)} of {len(pictures)} {category} SKUs: {short[:3]}"


def _painted(svg: bytes, box: pf.Box) -> float:
    return _measured(svg, box).cover * (box[2] - box[0]) * (box[3] - box[1])


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_no_picture_paints_past_the_product_area(category):
    """What the whole sheet's grid finds painted, the product area's finds too: nothing of the
    figure (its ground shadow aside) lies past the product area's edge. The brand's tag sits
    under the product area on purpose, so it is taken out first."""
    pictures = dict(_pictures(category))
    assert len(pictures) >= FEWEST[category], (category, len(pictures))
    past = []
    for sku, svg in pictures.items():
        figure = TAG.sub(b"", svg)
        over = _painted(figure, pf.IMAGE) - _painted(figure, pf.TURN_AREA)
        if over > 2 * pf.STEP**2:
            past.append((sku, round(over)))
    assert past == [], f"{category}: px painted past the product area: {past[:3]}"


@pytest.mark.parametrize("look", APART)
def test_each_make_of_a_look_draws_apart(look):
    key, values = APART[look]
    fill = Fill("solid", "#3a6ea5")
    shape = SHAPES[look]
    drawn = {kit.render(shape, fill, params={"look": look, key: v}) for v in values}
    assert len(drawn) == len(values), look


def test_each_pillow_fill_and_support_draws_apart():
    fill = Fill("solid", "#ffffff")
    kinds = ("down alternative", "memory foam", "cooling gel", "shredded memory foam", "feather")
    supports = ("plush", "soft", "medium", "firm", "extra firm")
    drawn = {
        kit.render("bed_pillow", fill, params={"look": "plump", "kind": k, "support": s})
        for k in kinds
        for s in supports
    }
    assert len(drawn) == len(kinds) * len(supports)


def test_a_deeper_topper_is_drawn_thicker():
    def thickness(depth: str) -> float:
        svg = kit.render(
            "mattress_topper", Fill("solid", "#ffffff"), params={"look": "foam", "depth": depth}
        )
        part = svg[svg.index('data-part="topper"') :]
        return float(part.split('data-depth-px="', 1)[1].split('"', 1)[0])

    assert thickness("10cm") == pytest.approx(2 * thickness("5cm"))


def test_a_tufted_bath_mat_has_its_tufts():
    svg = kit.render(
        "bath_mat", Fill("solid", "#3a6ea5"), params={"look": "pile", "texture": "tufted"}
    )
    assert svg.count('class="tuft"') == 28


def test_a_quilt_is_stitched_both_ways_from_edge_to_edge():
    face = ((0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0))
    seams = re.findall(
        r"M([-\d.]+),([-\d.]+) L([-\d.]+),([-\d.]+)", kit_textured_bedding._diamonds(face, 4)
    )
    ends = [tuple(map(float, s)) for s in seams]
    assert len(ends) == 10
    assert all(0 <= v <= 100 for seam in ends for v in seam), ends
    assert sorted((x1 - x0) / (y1 - y0) for x0, y0, x1, y1 in ends) == [-0.5] * 5 + [0.5] * 5


def test_a_solid_towel_has_a_band_in_a_tint_of_its_color():
    svg = kit.render("bath_towel", Fill("solid", "#3a6ea5"), params={"look": "terry"})
    assert f'fill="{kit._tint("#3a6ea5", 0.35)}"' in svg


@pytest.mark.parametrize(
    "kind", ("down alternative", "memory foam", "cooling gel", "shredded memory foam", "feather")
)
def test_a_pillow_is_shaped_for_its_fill(kind):
    svg = kit.render("bed_pillow", Fill("solid", "#ffffff"), params={"look": "plump", "kind": kind})
    block_corner = "Q346,84 346,106"
    assert (block_corner in svg) == (kind in ("memory foam", "cooling gel"))
    zip_stroke = f'stroke="{kit_bedding_storage.ZIP}"'
    assert (zip_stroke in svg) == (kind == "shredded memory foam")


@pytest.mark.parametrize(
    "kind", ("cotton percale", "cotton sateen", "flannel", "linen", "microfiber", "bamboo")
)
def test_a_sheet_set_is_folded_and_lit_for_its_material(kind):
    svg = kit.render(
        "sheet_set", Fill("solid", "#3a6ea5"), params={"look": "folded_sheets", "kind": kind}
    )
    y, _, inset = kit_textured_bedding._LAYERS[0]
    corner = 30 if kind in ("microfiber", "bamboo", "flannel") else 18
    assert f'd="M{44 + inset + corner},{y} L' in svg
    wave = re.search(r'd="M[^"]* T[^"]*"', svg)
    assert bool(wave) == (kind == "bamboo")


@pytest.mark.parametrize("edge", ("fringe", "bound", "pompom"))
def test_a_throw_is_finished_with_its_edge(edge):
    svg = kit.render(
        "draped_throw", Fill("solid", "#3a6ea5"), params={"look": "draped", "edge": edge}
    )
    assert svg.count('class="pompom"') == (8 if edge == "pompom" else 0)
    assert svg.count('class="fringe"') == (8 if edge == "fringe" else 0)


def test_no_two_kits_name_a_look_alike():
    """``textured_looks.drawing`` merges the kits' drawings by look name, so a name two kits share
    draws one of them for both."""
    kits = (kit_textured, kit_textured_bedding, kit_textured_gifts, kit_textured_outfits,
            kit_textured_shoes)  # fmt: skip
    names = [look for one in kits for look in one.DRAWINGS] + list(pouch_looks.drawings())
    assert len(names) > len(kits)
    assert sorted(n for n, count in Counter(names).items() if count > 1) == []
