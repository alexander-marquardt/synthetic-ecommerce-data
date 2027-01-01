"""A listed fill-floor row leaves the exceptions file only when all its products fill half (#1566).

``tests/test_fill_floor_1373.py`` reads one product per (type, shape), and which one follows the
draw order, so a renamed brand can change it. When a listed row's measured product reaches 50%,
``picture_fill_1129.common_rows`` counts the smallest fill among all the row's products at that
pack: docs/retail-prototype/fill-floor-1373.md.
"""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import scale  # noqa: E402


def test_a_listed_row_leaves_only_when_every_product_reaches_half(monkeypatch):
    unit = ("Fresh Vegetables", "punnet")
    rec = next(r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == unit)
    sku = rec["skus"][0]
    two = {**rec, "skus": [{**sku, "sku": "OVER"}, {**sku, "sku": "UNDER"}]}
    fills = {"OVER": 0.6, "UNDER": 0.3}
    monkeypatch.setattr(pf.ir, "render", lambda r, s, styled: s["sku"])
    monkeypatch.setattr(pf, "measure", lambda drawn, area: SimpleNamespace(cover=fills[drawn]))
    got = pf.common_rows([two], frozenset({unit}))[unit]
    assert (got["sku"], got["area"]) == ("UNDER", 0.3)
    assert pf.common_rows([two])[unit]["area"] == 0.6, "an unlisted row is read from one product"
    fills["UNDER"] = 0.55
    assert pf.common_rows([two], frozenset({unit}))[unit]["area"] == 0.55
