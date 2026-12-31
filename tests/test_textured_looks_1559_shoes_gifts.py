"""Brogues, running shoes, lipsticks and gift bags are drawn textured and fill half the product
area (#1559, slice 3).

Every SKU of every built template of each category is measured as
``tests/test_textured_looks_1559.py`` measures the first slices' categories. The other types of the
shapes they share keep the pictures they had."""

from __future__ import annotations

import functools
import hashlib
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import export, image_release, scale  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Brogues", "shoe"): 800,
    ("Running Shoes", "shoe"): 1500,
    ("Lipstick", "lipstick"): 60,
    ("Gift Bag", "gift_bag"): 45,
}
#: A type that shares a shape with one above and keeps its drawing: the digest of its pictures, in
#: the build's order.
KEPT = {
    ("Trainers", "shoe"): "06901d3f1c1dd44837c419da12a080fe9ef651101d10aa5fab44c34ffec5ae62",
    ("Loafers", "shoe"): "66c25bd87ecdba44a643ebc1b02154a3e21647c243e27d53e27680dee71bb881",
    ("Lip Balm", "lipstick"): "6805b2346f243020250d50af78e62c372d4d60628b7f7ae693c56c876c4bdc0c",
    ("Gift Set", "gift_bag"): "b4cba6232cf0b3a46c39ea2212056f1cb75573c2c48db6a1f80e21c2d4811073",
}


@functools.cache
def _templates(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: many of a shoe's SKUs draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


def _svg(rec: dict, sku: dict) -> str:
    return image_release.render(rec, sku, styled=False).decode()


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    short, checked = [], 0
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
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


@pytest.mark.parametrize("category", [("Brogues", "shoe"), ("Running Shoes", "shoe")])
def test_a_named_sole_is_colored_on_both_shoes_of_the_pair(category):
    recs = [r for r in _templates(category) if r["drawing"].get("detail")]
    assert len(recs) == 3, category
    for rec in recs:
        color = rec["drawing"]["detail"]["color"]
        soles = re.findall(r'<path[^>]*data-part="sole"[^>]*>', _svg(rec, rec["skus"][0]))
        assert len(soles) == 2, (rec["title"], len(soles))
        assert all(f'fill="{color}"' in sole for sole in soles), rec["title"]


def test_red_laces_are_drawn_in_the_named_color():
    laced = {
        r["title"]: r["drawing"]["params"].get("lace") for r in _templates(("Brogues", "shoe"))
    }
    red = [title for title, lace in laced.items() if lace]
    assert red == ["Dress for Success, Red Laces"]
    rec = next(r for r in _templates(("Brogues", "shoe")) if r["title"] == red[0])
    assert f'stroke="{laced[red[0]]}"' in _svg(rec, rec["skus"][0])


def test_a_lipsticks_shade_shows_on_its_bullet_and_its_carton():
    seen = 0
    for rec in _templates(("Lipstick", "lipstick")):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            shade = export.drawing_spec(rec, sku)["swatch"]["hex"]
            assert _svg(rec, sku).count(f'fill="{shade}"') >= 2, (rec["title"], shade)
            seen += 1
    assert seen >= 60


def test_a_gift_bag_has_a_tag_only_where_it_has_a_label():
    tagged = {True: 0, False: 0}
    for rec in _templates(("Gift Bag", "gift_bag")):
        label = rec["drawing"].get("label")
        svg = _svg(rec, rec["skus"][0])
        assert ('width="112" height="56"' in svg) is bool(label), rec["title"]
        assert not label or f">{label}</text>" in svg, rec["title"]
        tagged[bool(label)] += 1
    assert tagged[True] >= 2 and tagged[False] >= 20, tagged
