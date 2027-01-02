"""Car floor mats, trunk liners and the leather gift sets are drawn textured and fill half the
product area (#1206, #1192).

Every SKU of their built templates is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), in every set and vehicle size it is sold in. None needs a floor
under half."""

from __future__ import annotations

import collections
import functools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    scale,
)

FLOOR = 0.50
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Floor Mat", "floor_mat"): (22, 190),
    ("Trunk Liner", "trunk_liner"): (14, 180),
    ("Gift Set", "wallet"): (2, 2),
}


@functools.cache
def _products() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        found[rec["product_type"], rec["drawing"]["shape"]].append(rec)
    return found


def _records(ptype: str, shape: str) -> list[dict]:
    found = _products()[ptype, shape]
    assert found, f"no built template is a {ptype} drawn as a {shape}"
    assert all(rec["skus"] for rec in found), f"a {ptype} holds no SKU"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: several SKUs of a product draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype, shape):
    recs = _records(ptype, shape)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    fewest = FEWEST[ptype, shape]
    assert len(recs) >= fewest[0] and checked >= fewest[1], (len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"
