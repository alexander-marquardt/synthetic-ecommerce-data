"""Dip (Food & Drink), registered by its spec (gen#1517).

The rows are the grocery build's (``grocery_lunch_families.py``), drawn by :mod:`kit_lunch`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_lunch  # noqa: F401 -- registers the shape
from synthetic_ecommerce_data.domains.retail.type_registry import Home, TypeSpec

SPEC = TypeSpec(
    key="dip",
    department="Food & Drink",
    product_type="Dip",
    rows=(),
    homes=(Home("grocery", False),),
)
