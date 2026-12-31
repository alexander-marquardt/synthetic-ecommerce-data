"""Kids Underwear (gen#1450): Kids > Underwear.

Briefs, hipsters and boxer briefs for children, one row per cut, and the cut is the drawing
(:func:`kit_basic_clothing.kids_underwear`), so ``derivable`` is False. A SKU is a color in an age
size. The adult ranges stay where they are (``Mens > Underwear``, ``Womens > Lingerie > Pants``).
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import basic_clothing_rows as bc
from synthetic_ecommerce_data.domains.retail.type_registry import ApparelPlan, Row, TypeSpec, a

_PATH = ("Kids", "Underwear")


def _pants(code: str, title: str, brand: str, style: str, price: float, description: str,
           colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return bc.wear(code, title, brand, _PATH, "Kids Underwear", a("style", "Style", style), price,
                   description, colors, bc.KIDS, a("material", "Material", "Cotton"))  # fmt: skip


SPEC = TypeSpec(
    key="kids_underwear",
    department=bc.CLOTHING,
    product_type="Kids Underwear",
    rows=(
        _pants("KUWBRF", "Kids Underwear Cotton Briefs", bc.LITTLE_FERNBY, "Briefs", 6.0,
               "Soft stretch cotton briefs with a covered waistband that does not dig in, for everyday wear.", (bc.RED, bc.BLUE, bc.BLACK)),
        _pants("KUWHIP", "Kids Underwear Hipster Pants", bc.FENWOLD, "Hipsters", 6.5,
               "Low-rise hipster pants cut straight across the leg, with flat seams for comfort under leggings.", (bc.GREEN, bc.YELLOW, bc.WHITE, bc.PINK)),
        _pants("KUWBXB", "Kids Underwear Boxer Briefs", bc.WRENFIELD, "Boxer Briefs", 7.0,
               "Close-fitting boxer briefs with short legs that stay put and a mock fly.", (bc.NAVY, bc.GREY, bc.BLACK, bc.BLUE)),
    ),
    apparel=ApparelPlan(compounds=(("boxer", "Boxer Briefs"), ("bikini", "Bikini Briefs"), ("training", "Training Pants"))),
)  # fmt: skip
