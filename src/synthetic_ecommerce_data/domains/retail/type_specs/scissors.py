"""Scissors (gen#1450): Office & School > Desk Accessories > Scissors.

Four styles, each the whole drawing (:func:`kit_desk_tools.scissors`, on its hang card), so
``derivable`` is False. A SKU is a handle color, sold one pair at a time.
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
from synthetic_ecommerce_data.domains.retail.tableware_rows import _cm
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _pair(code: str, title: str, brand: str, style: str, cm: float, price: float, description: str) -> Row:
    return dt.goods(code, title, brand, dt.SCISSORS, "Scissors", "scissors", dt.drawn("style", style), description,
                    a("material", "Material", "Stainless Steel"), _cm("blade_length", "Blade length", cm), sizes=dt.single(price))


ROWS = (
    _pair("SCIOFF", "Office Scissors", THISTLE, "Office", 20, 6.0,
          "Straight stainless steel blades with sharp points and soft grip handles, for paper, card and tape."),
    _pair("SCIKID", "Kids' Safety Scissors", CALDERBY, "Kids", 13, 3.0,
          "Short blades with round blunt tips and big handles for small hands, for school and crafts."),
    _pair("SCIFAB", "Fabric Scissors", LANTERNBY, "Fabric", 24, 18.0,
          "Long bent shears that rest the fabric flat on the table as they cut, with a three-finger handle."),
    _pair("SCIPNK", "Pinking Scissors", THISTLE, "Pinking", 23, 16.0,
          "Shears with a zigzag edge that cuts cloth so it does not fray, and paper with a decorative edge."),
)

SPEC = TypeSpec(
    key="scissors",
    department=DEPARTMENT,
    product_type="Scissors",
    rows=ROWS,
    decoys=(
        Decoy(4, "paper scissors", "vocabulary", dt.decoy(ROWS[2], "SCIDPP", "Paper Pattern Fabric Scissors", CALDERBY,
              "Long shears for cutting fabric along a paper pattern, never paper itself.", dt.BLACK)),
        Decoy(6, "green scissors", "generic", dt.decoy(ROWS[0], "SCIDGV", "Green Valley Office Scissors", LANTERNBY,
              "From the Green Valley range: office scissors with grey handles.", dt.GREY)),
    ),
)  # fmt: skip
