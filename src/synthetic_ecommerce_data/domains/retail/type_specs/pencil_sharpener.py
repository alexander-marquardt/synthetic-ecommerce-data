"""Pencil sharpeners (gen#1450): Office & School > Pens & Pencils > Pencil Sharpeners.

Four styles, each the whole drawing (:func:`kit_desk_tools.pencil_sharpener`), so ``derivable``
is False. A SKU is a color, sold one at a time.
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


def _sharpener(code: str, title: str, brand: str, style: str, power: str, price: float, description: str) -> Row:
    return dt.goods(code, title, brand, dt.SHARPENERS, "Pencil Sharpener", "pencil_sharpener", dt.drawn("style", style),
                    description, a("power", "Power", power), sizes=dt.single(price))


ROWS = (
    _sharpener("PSHHND", "Handheld Pencil Sharpener", THISTLE, "Handheld", "Manual", 2.0,
               "A small block with a steel blade, for a pencil case or a pocket."),
    _sharpener("PSHDBL", "Double-Hole Pencil Sharpener", CALDERBY, "Double-Hole", "Manual", 4.0,
               "One hole for standard pencils and a wider one for jumbo and colored pencils, over a box that catches the shavings."),
    _sharpener("PSHELC", "Electric Pencil Sharpener", LANTERNBY, "Electric", "Plug-In", 28.0,
               "A desk sharpener that stops when the point is sharp, with a bin that pulls out to empty."),
    _sharpener("PSHCRK", "Crank Pencil Sharpener", THISTLE, "Crank", "Manual", 19.0,
               "A classroom sharpener that clamps to a desk; the crank turns two cutters around the pencil."),
)

SPEC = TypeSpec(
    key="pencil_sharpener",
    department=DEPARTMENT,
    product_type="Pencil Sharpener",
    rows=ROWS,
    decoys=(
        Decoy(4, "battery pencil sharpener", "vocabulary", dt.decoy(ROWS[2], "PSHDBT", "Battery Saver Electric Pencil Sharpener", THISTLE,
              "A desk sharpener that plugs into the wall, so it never needs batteries.", dt.GREY)),
        Decoy(6, "red pencil sharpener", "generic", dt.decoy(ROWS[0], "PSHDRB", "Red Barn Handheld Pencil Sharpener", LANTERNBY,
              "From the Red Barn range: a handheld sharpener in grey.", dt.GREY)),
    ),
)  # fmt: skip
