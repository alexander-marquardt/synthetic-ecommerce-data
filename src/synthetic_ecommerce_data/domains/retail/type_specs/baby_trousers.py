"""Baby Trousers (gen#1450): Kids > Baby > Baby Trousers.

Pull-on trousers for babies, one row per hem, ribbed cuffs, a straight hem or feet, which is the
drawing (:func:`kit_basic_clothing.baby_trousers`), so ``derivable`` is False. A SKU is a color in
an age size, newborn to 24 months.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import basic_clothing_rows as bc
from synthetic_ecommerce_data.domains.retail.type_registry import ApparelPlan, Row, TypeSpec, a

_PATH = ("Kids", "Baby", "Baby Trousers")


def _trousers(code: str, title: str, brand: str, style: str, price: float, description: str,
              colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return bc.wear(code, title, brand, _PATH, "Baby Trousers", a("style", "Style", style), price,
                   description, colors, bc.BABY, bc.material("Cotton Jersey"), audience="baby")  # fmt: skip


SPEC = TypeSpec(
    key="baby_trousers",
    department=bc.CLOTHING,
    product_type="Baby Trousers",
    rows=(
        _trousers("BBTCUF", "Cuffed Baby Trousers", bc.LITTLE_FERNBY, "Cuffed", 8.0,
                  "Pull-on baby trousers with a soft ribbed waist and ribbed cuffs that keep the legs from riding up.", (bc.RED, bc.BLUE, bc.GREY)),
        _trousers("BBTSTR", "Straight-Leg Baby Trousers", bc.FENWOLD, "Straight", 8.5,
                  "Straight-leg baby trousers with a ribbed waist and a plain hem, roomy over a nappy.", (bc.GREEN, bc.YELLOW, bc.NAVY)),
        _trousers("BBTFOT", "Footed Baby Trousers", bc.WRENFIELD, "Footed", 9.0,
                  "Baby trousers with feet sewn on, so little toes stay warm without socks.", (bc.WHITE, bc.BLACK, bc.PINK)),
    ),
    apparel=ApparelPlan(compounds=(("jogger", "Baby Jogger Trousers"), ("harem", "Baby Harem Trousers"), ("cargo", "Baby Cargo Trousers"))),
)  # fmt: skip
