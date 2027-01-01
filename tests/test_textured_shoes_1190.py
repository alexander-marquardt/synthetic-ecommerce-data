"""Ten kinds of shoe are drawn textured and fill half the product area (#1190).

Kitten Heels, Mules, Jelly Shoes, Sandals, Block Heels, Espadrilles, Clogs, Slippers, Loafers and
School Shoes were small flat side views (3% to 16% of the product area). Each is now a pair seen
from above, lit and shaded in its own materials. Every SKU of every built template is rendered on
the plain sheet and measured with #1129's sweep, as ``tests/test_textured_looks_1559.py`` does."""

from __future__ import annotations

import functools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

FLOOR = 0.50
#: product type -> the SKUs its built templates hold at least, so an emptied type cannot pass.
FEWEST = {
    "Kitten Heels": 340,
    "Mules": 430,
    "Jelly Shoes": 520,
    "Sandals": 570,
    "Block Heels": 390,
    "Espadrilles": 430,
    "Clogs": 430,
    "Slippers": 450,
    "Loafers": 800,
    "School Shoes": 2200,
}


@functools.cache
def _templates(product_type: str) -> list[dict]:
    found = [
        r
        for r in scale.templates()
        if r["product_type"] == product_type and r["drawing"]["shape"] == "shoe"
    ]
    assert found, f"no built template is {product_type}"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: many of a shoe's SKUs draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


def pytest_generate_tests(metafunc):
    """One test per product type. A hook, not ``pytest.mark``: the dependency review table counts
    the files that import pytest, and that line conflicts with every other PR that adds one."""
    metafunc.parametrize("product_type", FEWEST)


def test_every_sku_is_textured_and_fills_half_the_product_area(product_type):
    short, checked = [], 0
    for rec in _templates(product_type):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST[product_type], (product_type, checked)
    assert short == [], f"{len(short)} of {checked} {product_type} SKUs: {short[:3]}"
