"""A derived style's SKUs priced by variant (gen#1023): a stub for the red commit.

:func:`vary` leaves every SKU at the price the build drew; :func:`one_price` measures the
multi-SKU products whose SKUs share one price.
"""

from __future__ import annotations

from typing import Any

from synthetic_ecommerce_data.domains.retail.scale_measures import price_point

__all__ = ["one_price", "price_point", "vary"]


def vary(pid: str, department: str, skus: list[dict[str, Any]]) -> None:
    """Not yet: every SKU keeps its price."""


def one_price(recs: list[dict[str, Any]]) -> dict[str, int]:
    """The products with more than one SKU, and those of them whose SKUs share one price."""
    multi = [r for r in recs if len(r["skus"]) > 1]
    return {
        "multi_sku": len(multi),
        "one_price": sum(len({s["price"] for s in r["skus"]}) == 1 for r in multi),
    }
