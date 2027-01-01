"""Hole punches (gen#1450): Office & School > Desk Accessories > Hole Punches.

Four styles, each the whole drawing (:func:`kit_desk_tools.hole_punch`), so ``derivable`` is
False. A SKU is a color, sold one at a time.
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


def _punch(code: str, title: str, brand: str, style: str, sheets: str, price: float, description: str) -> Row:
    return dt.goods(code, title, brand, dt.HOLE_PUNCHES, "Hole Punch", "hole_punch", dt.drawn("style", style), description,
                    a("material", "Material", "Steel"), a("sheet_capacity", "Sheet capacity", sheets), sizes=dt.single(price))


ROWS = (
    _punch("HPNONE", "Single-Hole Punch", CALDERBY, "Single-Hole", "10 sheets", 7.0,
           "A small punch with one head, for tags, cards and a hole in the corner of a stack."),
    _punch("HPNTWO", "Two-Hole Punch", THISTLE, "Two-Hole", "20 sheets", 12.0,
           "A desk punch with two heads and a paper guide, for lever arch files and folders."),
    _punch("HPNTHR", "Three-Hole Punch", LANTERNBY, "Three-Hole", "20 sheets", 16.0,
           "A desk punch with three heads that matches a three-ring binder, with a sliding paper guide."),
    _punch("HPNHVY", "Heavy-Duty Hole Punch", THISTLE, "Heavy-Duty", "150 sheets", 48.0,
           "A long lever that punches a thick stack in one press, for print rooms and busy offices."),
)

SPEC = TypeSpec(
    key="hole_punch",
    department=DEPARTMENT,
    product_type="Hole Punch",
    rows=ROWS,
    decoys=(
        Decoy(4, "paper hole punch", "vocabulary", dt.decoy(ROWS[0], "HPNDPP", "Paper Tag Single-Hole Punch", LANTERNBY,
              "A one-hole punch sized for gift and paper tags.", dt.SILVER)),
        Decoy(6, "blue hole punch", "generic", dt.decoy(ROWS[1], "HPNDBR", "Blue Ridge Two-Hole Punch", CALDERBY,
              "From the Blue Ridge range: a two-hole desk punch in silver.", dt.SILVER)),
    ),
)  # fmt: skip
