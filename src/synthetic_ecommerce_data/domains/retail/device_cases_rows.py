"""The Electronics department's device cases and stands (gen#1450, slice 3): paths and rows.

A tablet case, an earbud case, a smartwatch case, a phone stand, a smartwatch stand and a phone
ring holder each have a spec of their own in ``type_specs`` and :mod:`kit_device_cases` draws
them. Each has a leaf of its own under ``Electronics > Accessories``, beside the phone cases and
the screen protectors. There is one row per style, so no two styles share a picture, and a decoy
that copies a row takes another brand, so its brand mark tells the two apart (gen#1023). Every
brand is an invented Electronics brand of :mod:`electronics_rows`.
"""

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import (
    kit_device_cases,  # noqa: F401 -- registers the six shapes
)
from synthetic_ecommerce_data.domains.retail.electronics_rows import (
    BLACK,
    BLUE,
    DEPARTMENT,
    ELECTRONICS_OWNERS,
    GREEN,
    GREY,
    NAVY,
    PINK,
    RED,
    SILVER,
    WHITE,
    YELLOW,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Row, a

__all__ = [
    "BLACK", "BLUE", "DEPARTMENT", "GREEN", "GREY", "NAVY", "PINK", "RED", "SILVER", "WHITE",
    "YELLOW",
]  # fmt: skip

#: A row's document reads its brand's owner, so ``brand_owners.table()`` reads these too: a row
#: may be read before any spec builds (gen#956, gen#1039).
OWNED = ELECTRONICS_OWNERS


def leaf(product_type: str) -> tuple[str, ...]:
    """A type's own leaf, its plural. A case nests beside the phone cases, under their parent
    (``Accessories > Cases > Tablet Cases``, ``tree_guard``); a stand or a ring holder does not."""
    parent = ("Cases",) if product_type.endswith(" Case") else ()
    return (DEPARTMENT, "Accessories", *parent, f"{product_type}s")


def styled(code: str, title: str, brand: str, product_type: str, shape: str,
           style: tuple[str, str, str], price: float, description: str, colors: tuple[tuple, ...],
           *attrs: tuple[str, str, str], fits: str = "") -> Row:  # fmt: skip
    """One style, a SKU per color. ``style`` is the attribute the drawing shows,
    ``(key, name, value)``, and its key is the shape's param; ``attrs`` are the ones no picture
    shows. A case states the device it ``fits``, and its title ends with it."""
    key, _, value = style
    title = f"{title} for {fits}" if fits else title
    made_for = (a("compatible_with", "Compatible with", fits),) if fits else ()
    return Row(code, title, brand, DEPARTMENT, leaf(product_type), product_type, price, shape,
               description, colors, (a(*style), *made_for, *attrs),
               params=((key, value.lower()),))  # fmt: skip


def decoy(base: Row, code: str, title: str, brand: str, description: str, color: tuple) -> Row:
    """A text-match decoy cut from ``base``: another brand, one color, and a title that names a
    word its structured fields do not hold (the fields tell the truth)."""
    return replace(base, code=code, title=title, brand=brand, description=description,
                   colors=(color,))  # fmt: skip
