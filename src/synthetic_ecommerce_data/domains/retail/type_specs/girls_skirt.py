"""Girls Skirt (gen#1450): Kids > Girls > Girls Skirts.

Everyday skirts for girls, one row per style, a tulle tutu, pleats or tiers, which is the drawing
(:func:`kit_basic_clothing.girls_skirt`), so ``derivable`` is False. A SKU is a color in an age
size. The school skirts stay in ``Kids > School Uniform``.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import basic_clothing_rows as bc
from synthetic_ecommerce_data.domains.retail.type_registry import ApparelPlan, Row, TypeSpec, a

_PATH = ("Kids", "Girls", "Girls Skirts")


def _skirt(code: str, title: str, brand: str, style: str, made_of: str, price: float,
           description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return bc.wear(code, title, brand, _PATH, "Girls Skirt", a("style", "Style", style), price,
                   description, colors, bc.KIDS, bc.material(made_of))  # fmt: skip


SPEC = TypeSpec(
    key="girls_skirt",
    department=bc.CLOTHING,
    product_type="Girls Skirt",
    rows=(
        _skirt("GSKTUT", "Girls Tulle Tutu Skirt", bc.LITTLE_FERNBY, "Tutu", "Tulle", 12.0,
               "A layered tulle tutu skirt on a soft elastic waistband, for dressing up and dance.", (bc.PINK, bc.WHITE, bc.YELLOW)),
        _skirt("GSKPLT", "Girls Pleated Jersey Skirt", bc.WRENFIELD, "Pleated", "Jersey", 13.0,
               "A knee-length skirt with soft pleats all round and an elastic waist.", (bc.NAVY, bc.RED, bc.BLACK)),
        _skirt("GSKTIR", "Girls Tiered Cotton Skirt", bc.FENWOLD, "Tiered", "Cotton", 14.0,
               "A cotton skirt of three gathered tiers, each wider than the one above, with a pull-on waist.", (bc.GREEN, bc.BLUE, bc.GREY)),
    ),
    apparel=ApparelPlan(compounds=(("party", "Girls Party Skirt"), ("tennis", "Girls Tennis Skirt"), ("skater", "Girls Skater Skirt"))),
)  # fmt: skip
