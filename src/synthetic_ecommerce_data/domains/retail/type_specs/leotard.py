"""Leotard (gen#1450): Kids > Girls > Leotards.

Leotards for dance and gymnastics, one row per sleeve, which is the drawing
(:func:`kit_basic_clothing.leotard`), so ``derivable`` is False. A SKU is a color in an age size.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import basic_clothing_rows as bc
from synthetic_ecommerce_data.domains.retail.type_registry import ApparelPlan, Row, TypeSpec, a

_PATH = ("Kids", "Girls", "Leotards")


def _leotard(code: str, title: str, brand: str, sleeve: str, price: float, description: str,
             colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return bc.wear(code, title, brand, _PATH, "Leotard", a("sleeve", "Sleeve", sleeve), price,
                   description, colors, bc.KIDS, bc.material("Stretch Cotton"))  # fmt: skip


SPEC = TypeSpec(
    key="leotard",
    department=bc.CLOTHING,
    product_type="Leotard",
    rows=(
        _leotard("LEOSLV", "Girls Sleeveless Ballet Leotard", bc.LITTLE_FERNBY, "Sleeveless", 14.0,
                 "A sleeveless scoop-neck leotard for ballet class, in a soft stretch fabric with a lined front.", (bc.PINK, bc.BLACK, bc.WHITE)),
        _leotard("LEOSHS", "Girls Short Sleeve Dance Leotard", bc.FENWOLD, "Short Sleeve", 15.0,
                 "A short sleeve leotard for dance and tap, with a scoop neck and a high-cut leg.", (bc.RED, bc.BLUE, bc.NAVY)),
        _leotard("LEOLSV", "Girls Long Sleeve Gymnastics Leotard", bc.WRENFIELD, "Long Sleeve", 18.0,
                 "A long sleeve gymnastics leotard that stays in place through rolls and cartwheels.", (bc.GREEN, bc.YELLOW, bc.BLACK)),
    ),
    apparel=ApparelPlan(compounds=(("tank", "Tank Leotard"), ("camisole", "Camisole Leotard"), ("ballet", "Ballet Leotard"))),
)  # fmt: skip
