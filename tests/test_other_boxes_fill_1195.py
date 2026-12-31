"""Lunch boxes, coffee, laundry detergent, biscuits, cookies, chocolate boxes, sugar, battered fish,
a mug cake, socket sets and car organizers are drawn as they are sold, over half of the product
area (#1195).

Eleven product types shared two plain cartons, ``box`` and ``box_wide``. Every SKU of every built
template is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), as ``tests/test_pouches_fill_1194.py`` does."""

from __future__ import annotations

import collections
import functools
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Battered Fish", "box"): (1, 1),
    ("Biscuit", "box"): (6, 6),
    ("Cake", "box"): (1, 1),
    ("Car Boot Organiser", "box_wide"): (2, 8),
    ("Chocolate Box", "box"): (3, 3),
    ("Coffee", "box"): (3, 4),
    ("Coffee", "box_wide"): (1, 1),
    ("Cookies", "box"): (1, 1),
    ("Laundry Detergent", "box"): (3, 3),
    ("Lunch Box", "box"): (24, 53),
    ("Socket Set", "box"): (2, 2),
    ("Sugar", "box"): (2, 2),
}
#: Other types drawn by the same shapes, and the redrawn celebration cake: a digest of their
#: pictures at bcafb9704.
KEPT: dict[tuple[str, str], str] = {
    ("Cake", "cake"): "67854a2a269e8929",
    ("Coffee Pods", "box"): "1176f6d65d1461c4",
    ("Hamper", "box_wide"): "bb7a2021bf5ac29c",
    ("Letterbox Gift", "box_wide"): "46796675c3fa5a44",
    ("Tea", "box"): "f759ea38b72de842",
    ("Toilet Cleaner", "box"): "8b99c1932b3588fb",
}


@functools.cache
def _products() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        pair = (rec["product_type"], rec["drawing"]["shape"])
        if pair in FEWEST or pair in KEPT:
            found[pair].append(rec)
    return found


def _records(*pairs: tuple[str, str]) -> list[dict]:
    """The products of ``pairs``, or of all twelve when none is named."""
    found = [r for pair in pairs or FEWEST for r in _products()[pair]]
    assert found, f"no built template of {pairs or 'any type'}"
    return found


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


@pytest.mark.parametrize("pair", FEWEST, ids=lambda pair: "-".join(pair).replace(" ", "_"))
def test_every_sku_is_textured_and_fills_half_the_product_area(pair):
    recs = _records(pair)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    assert (len(recs), checked) >= FEWEST[pair], (pair, len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {pair} SKUs: {short[:3]}"


@pytest.mark.parametrize("pair", KEPT, ids=lambda pair: "-".join(pair).replace(" ", "_"))
def test_other_types_of_the_shapes_keep_their_pictures(pair):
    digest = hashlib.sha256()
    for rec in _records(pair):
        for sku in rec["skus"]:
            digest.update(_svg(rec, sku).encode())
    assert digest.hexdigest()[:16] == KEPT[pair]
