"""Bottled Water (Food & Drink), registered by its spec (gen#1517).

The rows are the grocery build's (``grocery_cold_drink_families.py``), drawn by
:mod:`kit_cold_drinks`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import (
    kit_cold_drinks,  # noqa: F401 -- registers the shape
)
from synthetic_ecommerce_data.domains.retail.type_registry import Home, TypeSpec

SPEC = TypeSpec(
    key="bottled_water",
    department="Food & Drink",
    product_type="Bottled Water",
    rows=(),
    homes=(Home("grocery", False),),
)
