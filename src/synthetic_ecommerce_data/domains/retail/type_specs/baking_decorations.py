"""Baking Decorations (Food & Drink), registered by its spec (gen#1517).

The rows are the grocery build's (``grocery_cupboard_families.py``), drawn by
:mod:`kit_cupboard`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import (
    kit_cupboard,  # noqa: F401 -- registers the shape
)
from synthetic_ecommerce_data.domains.retail.type_registry import Home, TypeSpec

SPEC = TypeSpec(
    key="baking_decorations",
    department="Food & Drink",
    product_type="Baking Decorations",
    rows=(),
    homes=(Home("grocery", False),),
)
