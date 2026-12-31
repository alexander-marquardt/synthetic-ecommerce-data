"""Gifts, party goods and stickers are drawn textured and fill half the product area (gen#1194).

Every SKU of every built template of each category, at every pack and length it sells, is rendered
on the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_textured_looks_1559.py`` does. No other category draws with these eight shapes."""

from __future__ import annotations

import functools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Balloon", "balloon"): 78,
    ("Bunting", "bunting"): 78,
    ("Gift Hamper", "gift_hamper"): 24,
    ("Greeting Card", "greeting_card"): 49,
    ("Money Box", "money_box"): 36,
    ("Mug", "gift_mug"): 132,
    ("Notebook", "notebook"): 79,
    ("Stickers", "sticker_sheet"): 26,
}


@functools.cache
def _templates(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


def _svg(rec: dict, sku: dict) -> str:
    return image_release.render(rec, sku, styled=False).decode()


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    short, checked = [], 0
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or got.flat:  # flat: no highlight, no shadow, or one solid color
                short.append((sku["sku"], got))
    assert checked >= FEWEST[category], (category, checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"
