"""Grab Adhesive (Home > DIY & Car > Adhesives, gen#1293): a tube and a cartridge of each.

The rows are the hardware line of :mod:`without_word_rows` (``No Hammer Needed``), a product line
whose name holds a no word, sold by an existing DIY brand. Not derivable: templates only. Every
name here is invented.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import without_word_rows
from synthetic_ecommerce_data.domains.retail.type_registry import TypeSpec

PRODUCT_TYPE = "Grab Adhesive"

SPEC = TypeSpec(
    key="grab_adhesive",
    department="Home",
    product_type=PRODUCT_TYPE,
    rows=without_word_rows.rows_of(PRODUCT_TYPE),
)
