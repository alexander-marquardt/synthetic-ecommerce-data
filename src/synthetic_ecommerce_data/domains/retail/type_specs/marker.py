"""Markers (gen#1450): Office & School > Pens & Pencils > Markers.

Four tips, each the whole drawing (:func:`kit_desk_tools.marker`), so ``derivable`` is False. A
SKU is an ink color in a pack of 4, 8 or 20, drawn upright on their card (``pack_copies.CARDED``).
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import desk_tools_rows as dt
from synthetic_ecommerce_data.domains.retail.office_rows import (
    CALDERBY,
    DEPARTMENT,
    LANTERNBY,
    THISTLE,
    packs,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _marker(code: str, title: str, brand: str, tip: str, ink: str, four: float, eight: float, twenty: float, description: str) -> Row:
    return dt.goods(code, title, brand, dt.MARKERS, "Marker", "marker", dt.drawn("tip", tip), description,
                    a("ink", "Ink", ink), sizes=packs((4, four), (8, eight), (20, twenty)))


ROWS = (
    _marker("MRKPRM", "Permanent Markers", THISTLE, "Bullet", "Permanent", 5.0, 9.0, 20.0,
            "Quick-drying ink that stays on paper, plastic, metal and glass, from a rounded bullet tip."),
    _marker("MRKDRY", "Dry Erase Markers", LANTERNBY, "Chisel", "Dry Erase", 6.0, 11.0, 24.0,
            "Low-odor ink that wipes off a whiteboard, from a chisel tip that draws a broad or a thin line."),
    _marker("MRKFIN", "Fine Tip Markers", CALDERBY, "Fine", "Water-Based", 5.0, 9.0, 19.0,
            "A firm fine nib for notes, planners and coloring in, with ink that does not bleed through paper."),
    _marker("MRKBRS", "Brush Markers", THISTLE, "Brush", "Water-Based", 9.0, 16.0, 36.0,
            "A flexible brush tip that draws thin and thick strokes, for lettering and illustration."),
)

SPEC = TypeSpec(
    key="marker",
    department=DEPARTMENT,
    product_type="Marker",
    rows=ROWS,
    decoys=(
        Decoy(4, "chalk marker", "vocabulary", dt.decoy(ROWS[1], "MRKDCH", "Chalkboard Wall Dry Erase Markers", CALDERBY,
              "Dry erase ink for a whiteboard; not for a chalkboard wall.", dt.BLACK)),
        Decoy(6, "gold marker", "generic", dt.decoy(ROWS[0], "MRKDGC", "Gold Coast Permanent Markers", LANTERNBY,
              "From the Gold Coast range: permanent markers in black.", dt.BLACK)),
    ),
)  # fmt: skip
