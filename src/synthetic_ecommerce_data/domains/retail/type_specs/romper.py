"""Romper (gen#1450): Womens > Rompers.

A top and shorts in one piece, tied at the waist. One row per sleeve, which is the drawing
(:func:`kit_basic_clothing.romper`), so ``derivable`` is False. A SKU is a color in a letter size.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import basic_clothing_rows as bc
from synthetic_ecommerce_data.domains.retail.type_registry import ApparelPlan, Row, TypeSpec, a

_PATH = ("Womens", "Rompers")


def _romper(code: str, title: str, brand: str, sleeve: str, made_of: str, price: float,
            description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return bc.wear(code, title, brand, _PATH, "Romper", a("sleeve", "Sleeve", sleeve), price,
                   description, colors, bc.ADULT, bc.material(made_of), audience="adult")  # fmt: skip


SPEC = TypeSpec(
    key="romper",
    department=bc.CLOTHING,
    product_type="Romper",
    rows=(
        _romper("RMPSLV", "Womens Sleeveless Linen Romper", bc.HARBOUR, "Sleeveless", "Linen", 34.0,
                "A sleeveless linen romper with a tie waist and side pockets, for warm days.", (bc.WHITE, bc.GREEN, bc.YELLOW)),
        _romper("RMPSHS", "Womens Short Sleeve Jersey Romper", bc.WRENFIELD, "Short Sleeve", "Jersey", 29.0,
                "A soft jersey romper with short sleeves, a tie waist and relaxed shorts.", (bc.BLACK, bc.RED, bc.BLUE)),
        _romper("RMPLSV", "Womens Long Sleeve Crepe Romper", bc.HARBOUR, "Long Sleeve", "Crepe", 39.0,
                "A crepe romper with long sleeves, a V neck and a tie waist, dressy enough for an evening out.", (bc.NAVY, bc.PINK, bc.BLACK)),
    ),
    apparel=ApparelPlan(compounds=(("shirt", "Shirt Romper"), ("shorts", "Shorts Romper"), ("beach", "Beach Romper"))),
)  # fmt: skip
