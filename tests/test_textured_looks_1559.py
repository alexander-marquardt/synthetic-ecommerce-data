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

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    pack_scale,
    scale,
)

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("T-Shirt", "tshirt"): 100,
    ("Cake", "cake"): 140,
    ("Plant", "potted_tree"): 40,
    ("Socks", "socks"): 240,
    ("Sweatshirt", "sweatshirt"): 340,
    ("Foundation", "bottle"): 110,
}
#: A category that shares a shape with one above and keeps its flat drawing until its own issue
#: redraws it: the digest of its pictures, in the build's order.
KEPT = {
    ("Tee", "tshirt"): "fa994990ab8e1b402a059d97716bb43f38899b441228ea34950fa914e82d0ec5",
    ("Festive Bake", "cake"): "e6a4483a7f529e3509d5deb5d43c7834166313a06f2164e1382a5ee2222d6624",
    ("Jumper", "sweatshirt"): "6771ff635182fc96d65135c0a5e60b4373cf3cc356952d3dbe0703a7ad767430",
    ("Foot Cream", "socks"): "17f05a117d9ed01782fc70291c952cb96ffaf21d40e843bebacf8d3c397cc30f",
    ("Skin Tint", "bottle"): "b040aba947615c3e2c5b979711ff755f6ccc6dfbf6e9f91429c7c4090d2a64c0",
    ("Body Lotion", "bottle"): "de78abe5b431870590d2024f46fa436c9ac729c4de91ff59368f11ddb2cdcce1",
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


@pytest.mark.parametrize("part", ["heel", "toe"])
def test_a_contrast_heel_or_toe_is_drawn_on_the_socks_own_outline(part):
    recs = [
        r
        for r in _templates(("Socks", "socks"))
        if (r["drawing"].get("detail") or {}).get("part") == part
    ]
    assert len(recs) >= 2, part
    for rec in recs:
        svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
        assert f'data-part="{part}"' in svg, rec["title"]
        assert f'class="part-{part}"' in svg, "the look marks the part it draws"


def test_a_contrast_hem_is_drawn_on_the_sweatshirts_own_band():
    recs = [
        r
        for r in _templates(("Sweatshirt", "sweatshirt"))
        if (r["drawing"].get("detail") or {}).get("part") == "hem"
    ]
    assert len(recs) >= 2
    for rec in recs:
        svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
        part = svg[: svg.index('data-part="hem"')].rpartition("<")[2]
        assert part.startswith("path "), part
        assert " Q" in part, "the hem's own curve, not a straight band"


def test_each_size_of_a_foundation_line_has_a_scale_of_its_own():
    rec = next(r for r in _templates(("Foundation", "bottle")) if len(_volumes(r)) > 2)
    scales = {v: pack_scale.factor(rec, s) or 1.0 for v, s in _volumes(rec).items()}
    drawn = [scales[v] for v in sorted(scales)]
    assert drawn == sorted(set(drawn)), scales
    assert min(drawn) >= 0.9 and drawn[-1] == 1.0, scales


def _volumes(rec: dict) -> dict[float, dict]:
    return {float(s["net_volume_ml"]): s for s in rec["skus"] if "net_volume_ml" in s}


def test_a_foundation_shows_its_shade_in_the_bottle_and_on_its_carton():
    checked = 0
    for rec in _templates(("Foundation", "bottle")):
        shade = rec["drawing"]["base"]
        svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
        assert svg.count(f'fill="{shade}"') >= 2, rec["title"]
        checked += 1
    assert checked >= 7
