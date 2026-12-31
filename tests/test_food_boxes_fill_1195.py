"""Every food of #1195 sold in a carton, a roll or a wrapper is drawn as itself, over half the area.

Cereal, porridge, free from snacks, pasta, chips and snack bars shared one flat ``box``; biscuits,
cereal bars and juice each had a flat pack. Every SKU of every built template is rendered on the
plain sheet, at the pack it sells, and measured with #1129's sweep (``picture_fill_1129.measure``),
as ``tests/test_pouches_fill_1194.py`` does."""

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
    ("Biscuits", "sleeve"): (55, 400),
    ("Cereal Bar", "bar"): (45, 250),
    ("Juice", "carton"): (120, 240),
    ("Cereal", "box"): (85, 260),
    ("Porridge", "box"): (60, 180),
    ("Free From Snack", "box"): (40, 85),
    ("Pasta", "box"): (11, 14),
    ("Chips", "box"): (15, 15),
    ("Snack Bar", "box"): (3, 3),
}
#: The packs each type sells; None is a product of one size.
PACKS = {
    "Biscuits": {"150g", "200g", "250g", "300g", "3 x 150g"},
    "Cereal Bar": {"3 x 40g", "5 x 30g"},
    "Juice": {None, "330ml", "1L", "1.75L", "2L"},
    "Cereal": {None, "375g", "500g", "750g"},
    "Porridge": {None, "500g", "1kg", "8 x 36g"},
    "Free From Snack": {"150g", "4 x 30g"},
    "Pasta": {None, "500g", "1kg"},
    "Chips": {None},
    "Snack Bar": {None},
}


@functools.cache
def _foods() -> dict[str, list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        if (rec["product_type"], rec["drawing"]["shape"]) in FEWEST:
            found[rec["product_type"]].append(rec)
    return found


def _records(*ptypes: str) -> list[dict]:
    """The products of ``ptypes``, or of all nine types when none is named."""
    found = [r for t in ptypes or _foods() for r in _foods()[t]]
    assert found, f"no built template of {ptypes or 'any type'}"
    return found


_DRAWN: dict[tuple[str, bool], str] = {}


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    """The SKU's picture, drawn once for the module."""
    key = (sku["sku"], styled)
    if key not in _DRAWN:
        _DRAWN[key] = image_release.render(rec, sku, styled=styled).decode()
    return _DRAWN[key]


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
@pytest.mark.timeout(600)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype, shape):
    recs = _records(ptype)
    short, checked, packs = [], 0, set()
    for rec in recs:
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            packs.add(sku.get("pack_size") or sku.get("size"))
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    least = FEWEST[ptype, shape]
    assert len(recs) >= least[0] and checked >= least[1], (len(recs), checked)
    assert packs == PACKS[ptype]
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"
