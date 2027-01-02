"""Pie (Food & drink), registered by its spec (gen#1460).

The rows are the grocery build's (``grocery_pie_families.py``), drawn by :mod:`kit_pie`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_pie  # noqa: F401 -- registers the shape
from synthetic_ecommerce_data.domains.retail.type_registry import Home, TypeSpec

SPEC = TypeSpec(
    key="pie",
    department="Food & Drink",
    product_type="Pie",
    rows=(),
    homes=(Home("grocery", False),),
)
