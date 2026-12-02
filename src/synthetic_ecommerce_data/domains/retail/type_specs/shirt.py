"""Shirt (Clothing), registered by its spec (gen#537).

The rows stay in the shared row modules named by ``homes``; ``derivable`` there says
whether the scaled build draws more of them. Add rows of this type there, and a new
type as its own spec file with its rows.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import without_word_rows
from synthetic_ecommerce_data.domains.retail.type_registry import Home, TypeSpec

SPEC = TypeSpec(
    key="shirt",
    department="Clothing",
    product_type="Shirt",
    owners=without_word_rows.owners_of("Shirt"),
    rows=without_word_rows.rows_of("Shirt"),  # names that hold a without word (gen#1293)
    homes=(
        Home("decoy_rows", False),
        Home("decoy_product_words", False),
        Home("shirt_rows", False),
        Home("mens_depth_rows", False),
        Home("womens_depth_rows", False),
    ),
)
