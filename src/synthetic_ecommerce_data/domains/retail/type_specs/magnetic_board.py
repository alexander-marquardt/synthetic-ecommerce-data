"""Magnetic boards (gen#1450): Office & School > Boards & Easels > Magnetic Boards.

Four surfaces, each the whole drawing (:func:`kit_desk_tools.magnetic_board`), so ``derivable``
is False. A SKU is the frame's color, or the glass's, one size each.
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


def _board(code: str, title: str, brand: str, surface: str, size: str, price: float, description: str) -> Row:
    return dt.goods(code, title, brand, dt.BOARDS, "Magnetic Board", "magnetic_board", dt.drawn("surface", surface),
                    description, a("dimensions", "Dimensions", size), sizes=dt.single(price))


ROWS = (
    _board("MGBDRY", "Dry Erase Magnetic Board", LANTERNBY, "Dry Erase", "24 x 36 in", 39.0,
           "A white steel board in a frame, with a pen tray, a marker and three magnets."),
    _board("MGBCHK", "Chalkboard Magnetic Board", CALDERBY, "Chalkboard", "18 x 24 in", 32.0,
           "A dark slate surface for chalk that holds magnets, for a kitchen menu or a classroom."),
    _board("MGBGLS", "Glass Magnetic Board", THISTLE, "Glass", "24 x 36 in", 89.0,
           "Frameless tinted glass over a steel sheet that never ghosts, held off the wall by four stand-offs."),
    _board("MGBFAB", "Fabric Magnetic Board", LANTERNBY, "Fabric", "18 x 24 in", 34.0,
           "A linen-covered board that holds notes and photos with magnets, for a home office wall."),
)

SPEC = TypeSpec(
    key="magnetic_board",
    department=DEPARTMENT,
    product_type="Magnetic Board",
    rows=ROWS,
    decoys=(
        Decoy(4, "cork magnetic board", "vocabulary", dt.decoy(ROWS[3], "MGBDCK", "Corkboard Look Fabric Magnetic Board", THISTLE,
              "A linen board with the warm look of a corkboard, that holds notes with magnets instead of pins.", dt.YELLOW)),
        Decoy(6, "white magnetic board", "generic", dt.decoy(ROWS[1], "MGBDWO", "White Oak Chalkboard Magnetic Board", LANTERNBY,
              "From the White Oak range: a chalkboard with a black frame.", dt.BLACK)),
    ),
)  # fmt: skip
