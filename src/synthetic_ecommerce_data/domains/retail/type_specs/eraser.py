"""Erasers (gen#1450): Office & School > Pens & Pencils > Erasers.

Four styles, each the whole drawing (:func:`kit_desk_tools.eraser`), so ``derivable`` is False. A
SKU is a color, sold one at a time.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import desk_tools_rows as dt
from synthetic_ecommerce_data.domains.retail.office_rows import (
    CALDERBY,
    DEPARTMENT,
    LANTERNBY,
    THISTLE,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _eraser(code: str, title: str, brand: str, style: str, material: str, price: float, description: str) -> Row:
    return dt.goods(code, title, brand, dt.ERASERS, "Eraser", "eraser", dt.drawn("style", style), description,
                    a("material", "Material", material), sizes=dt.single(price))


ROWS = (
    _eraser("ERSBLK", "Block Eraser", THISTLE, "Block", "Vinyl", 1.5,
            "A soft vinyl block in a paper sleeve that rubs out pencil cleanly without tearing the page."),
    _eraser("ERSGUM", "Art Gum Eraser", LANTERNBY, "Art Gum", "Natural Rubber", 2.0,
            "A beveled block of crumbly gum that lifts graphite and charcoal from drawing paper."),
    _eraser("ERSCAP", "Pencil Cap Eraser", CALDERBY, "Pencil Cap", "Synthetic Rubber", 1.0,
            "A wedge that pushes onto the end of a pencil, for when its own eraser is worn down."),
    _eraser("ERSKND", "Kneaded Eraser", LANTERNBY, "Kneaded", "Putty", 2.5,
            "A soft putty that shapes to a point to lift highlights from a sketch, kept in its own case."),
)

SPEC = TypeSpec(
    key="eraser",
    department=DEPARTMENT,
    product_type="Eraser",
    rows=ROWS,
    decoys=(
        Decoy(4, "ink eraser", "vocabulary", dt.decoy(ROWS[1], "ERSDIK", "Ink-Safe Art Gum Eraser", CALDERBY,
              "Lifts pencil from an inked drawing and leaves the ink as it was.", dt.WHITE)),
        Decoy(6, "pink eraser", "generic", dt.decoy(ROWS[0], "ERSDPK", "Pink Lake Block Eraser", CALDERBY,
              "From the Pink Lake range: a block eraser in white.", dt.WHITE)),
    ),
)  # fmt: skip
