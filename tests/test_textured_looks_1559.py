"""The categories the demo shows most are drawn textured and fill half the product area (#1559).

Every SKU of every built template of each category is rendered on the plain sheet and measured
with #1129's sweep (``picture_fill_1129.measure``), as ``tests/test_plants_fill_1372.py`` does. A
category that shares its shape with others gets a drawing of its own, so the others' pictures are
held to the bytes they had before."""

from __future__ import annotations

import functools
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import export, image_release, scale  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {("T-Shirt", "tshirt"): 100, ("Cake", "cake"): 140, ("Plant", "potted_tree"): 40}
#: A category that shares a shape with one above and keeps its flat drawing until its own issue
#: redraws it: the digest of its pictures, in the build's order.
KEPT = {
    ("Tee", "tshirt"): "fa994990ab8e1b402a059d97716bb43f38899b441228ea34950fa914e82d0ec5",
    ("Festive Bake", "cake"): "e6a4483a7f529e3509d5deb5d43c7834166313a06f2164e1382a5ee2222d6624",
}


@functools.cache
def _templates(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[1])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    short, checked = [], 0
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST[category], (category, checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


@pytest.mark.parametrize("category", KEPT, ids=lambda c: c[0])
def test_a_category_that_shares_the_shape_keeps_its_pictures(category):
    digest = hashlib.sha256()
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            assert "look" not in export.drawing_spec(rec, sku).get("params", {})
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest() == KEPT[category]


def test_a_red_collar_is_drawn_on_the_collar_itself():
    rec = next(r for r in _templates(("T-Shirt", "tshirt")) if r["title"].endswith("Red Collar"))
    svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
    part = svg[: svg.index('data-part="collar"')].rpartition("<")[2]
    assert part.startswith("path "), part
    assert " Q" in part, "the collar's own curve, not a band across the neck"


def test_a_tree_sold_in_hessian_or_bare_root_is_wrapped_and_a_potted_one_is_not():
    svgs = {
        r["title"]: image_release.render(r, r["skus"][0], styled=False).decode()
        for r in _templates(("Plant", "potted_tree"))
    }
    soil = 'fill="#4a3a2c"'
    bare = {title for title in svgs if "Bare Root" in title}
    assert bare == {"Bramley Apple Tree, Bare Root", "Fiesta Apple Tree, Bare Root"}
    wrapped = {title for title, svg in svgs.items() if soil not in svg}
    assert wrapped == bare | {"Olive Tree in Hessian Gift Bag"}
    assert soil in svgs["Olive Tree in Terracotta Pot"]
