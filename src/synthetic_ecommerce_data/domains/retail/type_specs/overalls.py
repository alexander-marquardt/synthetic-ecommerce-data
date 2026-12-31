"""Overalls (gen#1450): Kids > Overalls.

Bib overalls (dungarees) for children, one row per leg length, which is the drawing
(:func:`kit_basic_clothing.overalls`), so ``derivable`` is False. A SKU is a color in an age size.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import basic_clothing_rows as bc
from synthetic_ecommerce_data.domains.retail.type_registry import ApparelPlan, Row, TypeSpec, a

_PATH = ("Kids", "Overalls")


def _overalls(code: str, title: str, brand: str, length: str, made_of: str, price: float,
              description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return bc.wear(code, title, brand, _PATH, "Overalls", a("length", "Length", length), price,
                   description, colors, bc.KIDS, bc.material(made_of))  # fmt: skip


SPEC = TypeSpec(
    key="overalls",
    department=bc.CLOTHING,
    product_type="Overalls",
    rows=(
        _overalls("OVRFUL", "Kids' Denim Overalls", bc.WRENFIELD, "Full Length", "Denim", 24.0,
                  "Full-length bib overalls (dungarees) in soft washed denim, with a bib pocket and adjustable straps.", (bc.BLUE, bc.BLACK, bc.GREY)),
        _overalls("OVRCRP", "Kids' Cropped Cord Overalls", bc.LITTLE_FERNBY, "Cropped", "Corduroy", 22.0,
                  "Cropped corduroy dungarees with rolled cuffs at the calf and a button at each hip.", (bc.GREEN, bc.YELLOW, bc.RED)),
        _overalls("OVRSHT", "Kids' Short Overalls", bc.FENWOLD, "Short", "Cotton Twill", 19.0,
                  "Short bib overalls in cotton twill, for summer, with rolled hems and adjustable straps.", (bc.WHITE, bc.PINK, bc.NAVY)),
    ),
    apparel=ApparelPlan(compounds=(("bib", "Bib Overalls"), ("jogger", "Jogger Overalls"), ("cargo", "Cargo Overalls"))),
)  # fmt: skip
