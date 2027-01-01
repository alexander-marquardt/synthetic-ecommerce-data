"""Prepared Salad (Food & Drink), registered by its spec (gen#1517).

The rows are the grocery build's (``grocery_bakery_chilled_families.py``), drawn by
:mod:`kit_bakery_chilled`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import (
    kit_bakery_chilled,  # noqa: F401 -- registers the shape
)
from synthetic_ecommerce_data.domains.retail.type_registry import Home, TypeSpec

SPEC = TypeSpec(
    key="prepared_salad",
    department="Food & Drink",
    product_type="Prepared Salad",
    rows=(),
    homes=(Home("grocery", False),),
)
