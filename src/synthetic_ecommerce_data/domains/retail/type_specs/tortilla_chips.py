"""Tortilla Chips (Food & Drink), registered by its spec (gen#1517).

The rows are the grocery build's (``grocery_snack_gap_families.py``), drawn by
:mod:`kit_snack_gaps`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import (
    kit_snack_gaps,  # noqa: F401 -- registers the shape
)
from synthetic_ecommerce_data.domains.retail.type_registry import Home, TypeSpec

SPEC = TypeSpec(
    key="tortilla_chips",
    department="Food & Drink",
    product_type="Tortilla Chips",
    rows=(),
    homes=(Home("grocery", False),),
)
