"""Ready-Made Pastry (Food & Drink), registered by its spec (gen#1517).

The rows are the grocery build's (``grocery_cupboard_families.py``), drawn by
:mod:`kit_cupboard_chilled`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import (
    kit_cupboard_chilled,  # noqa: F401 -- registers the shape
)
from synthetic_ecommerce_data.domains.retail.type_registry import Home, TypeSpec

SPEC = TypeSpec(
    key="ready_made_pastry",
    department="Food & Drink",
    product_type="Ready-Made Pastry",
    rows=(),
    homes=(Home("grocery", False),),
)
