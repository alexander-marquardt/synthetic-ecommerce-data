"""Highlighters (gen#1450): Office & School > Pens & Pencils > Highlighters.

The type is ``Highlighter Pen``, because the beauty department's ``Highlighter`` is a make-up.
Four tips, each the whole drawing (:func:`kit_desk_tools.highlighter_pen`), so ``derivable`` is
False. A SKU is a fluorescent ink in a pack of 4 or 6, drawn upright on their card
(``pack_copies.CARDED``). The color is the ink's, so the type is sold in the ink colors alone
(``main_colors.EXCEPTIONS``).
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
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec


def _highlighter(code: str, title: str, brand: str, tip: str, four: float, six: float, description: str) -> Row:
    return dt.goods(code, title, brand, dt.HIGHLIGHTERS, "Highlighter Pen", "highlighter_pen", dt.drawn("tip", tip),
                    description, sizes=packs((4, four), (6, six)), colors=dt.INKS)


ROWS = (
    _highlighter("HLTCHS", "Chisel Tip Highlighter Pens", THISTLE, "Chisel", 4.0, 5.5,
                 "Fluorescent ink that does not smear printed text, from a chisel tip for a broad or a thin line."),
    _highlighter("HLTDUA", "Dual Tip Highlighter Pens", CALDERBY, "Dual", 6.0, 8.5,
                 "A broad slanted nib at one end and a fine nib at the other, each under its own cap."),
    _highlighter("HLTGEL", "Gel Highlighter Pens", LANTERNBY, "Gel", 5.0, 7.0,
                 "A twist-up stick of solid gel that glides over thin Bible and textbook pages without bleeding."),
    _highlighter("HLTRET", "Retractable Highlighter Pens", THISTLE, "Retractable", 5.5, 8.0,
                 "A click button and a clip, so there is no cap to lose and the nib does not dry out."),
)

SPEC = TypeSpec(
    key="highlighter_pen",
    department=DEPARTMENT,
    product_type="Highlighter Pen",
    rows=ROWS,
    decoys=(
        Decoy(4, "pastel highlighter", "vocabulary", dt.decoy(ROWS[0], "HLTDPS", "Pastel Paper Chisel Tip Highlighter Pens", CALDERBY,
              "Bright fluorescent ink that shows on pastel paper.", dt.HI_YELLOW)),
        Decoy(6, "orange highlighter", "generic", dt.decoy(ROWS[3], "HLTDOG", "Orange Grove Retractable Highlighter Pens", LANTERNBY,
              "From the Orange Grove range: retractable highlighters in green.", dt.HI_GREEN)),
    ),
)  # fmt: skip
