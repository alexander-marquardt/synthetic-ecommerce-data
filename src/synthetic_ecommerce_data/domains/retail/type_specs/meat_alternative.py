"""Meat Alternative (Food & Drink > Meat & Fish > Meat Free, gen#1293): plant-based bacon,
sausages and ham.

The rows are the food brand of :mod:`without_word_rows` (``Without the Pig``), a brand whose name
holds a without word. Not derivable: templates only. Every name here is invented.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import without_word_rows
from synthetic_ecommerce_data.domains.retail.type_registry import TypeSpec

PRODUCT_TYPE = "Meat Alternative"

SPEC = TypeSpec(
    key="meat_alternative",
    department="Food & Drink",
    product_type=PRODUCT_TYPE,
    owners=without_word_rows.owners_of(PRODUCT_TYPE),
    rows=without_word_rows.rows_of(PRODUCT_TYPE),
)
