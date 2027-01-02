"""What is sold in the ``pouch`` shape (gen#1194): :mod:`pouch_looks` reads which drawing each
gets from its title.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import pouch_looks
from synthetic_ecommerce_data.domains.retail.pouch_looks import tables

__all__ = ["look", "tables"]


def look(rec: dict) -> str | None:
    """The look of a pouch. A type sold as a pouch is sold in other shapes too: not those."""
    return pouch_looks.look(rec) if rec.get("drawing", {}).get("shape") == "pouch" else None
