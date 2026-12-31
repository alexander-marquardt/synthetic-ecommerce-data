"""Smartwatch cases (gen#1450): Electronics > Accessories > Smartwatch Cases.

Three styles, each the whole drawing (:func:`kit_device_cases.watch_case`), so ``derivable`` is
False. A SKU per color; each case names the square smartwatch it fits.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import device_cases_rows as dc
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _case(code: str, title: str, brand: str, style: str, price: float, description: str,
          colors: tuple[tuple, ...], fits: str, material: str) -> Row:  # fmt: skip
    return dc.styled(code, title, brand, "Smartwatch Case", "watch_case", ("watch_case_style", "Smartwatch case style", style),
                     price, description, colors, a("material", "Material", material), fits=fits)  # fmt: skip


ROWS = (
    _case("SWCBMP", "Bumper Smartwatch Case", er.FLYINGFOO, "Bumper", 9.0,
          "A thin frame round the edge of the watch that leaves the whole screen open to the touch.", (dc.BLACK, dc.WHITE, dc.PINK, dc.BLUE), "Torvane Square Smartwatch", "TPU"),
    _case("SWCSCR", "Screen Cover Smartwatch Case", er.QUORRIN, "Screen Cover", 13.0,
          "A hard case with a glass front that guards the screen from knocks and still reads every tap.", (dc.BLACK, dc.RED, dc.GREEN), "Wexmoor Smartwatch with Sleep Tracking", "Polycarbonate and Glass"),
    _case("SWCRGD", "Rugged Smartwatch Case with Band", er.BOLTWICK, "Rugged", 22.0,
          "A thick case with raised corners and its own strap, for building sites and mountain trails.", (dc.BLACK, dc.YELLOW, dc.GREY), "Cindrel Cellular Smartwatch", "Silicone"),
)  # fmt: skip

SPEC = TypeSpec(
    key="smartwatch_case",
    department=dc.DEPARTMENT,
    product_type="Smartwatch Case",
    rows=ROWS,
    owners=dc.OWNED,
    decoys=(
        Decoy(4, "white smartwatch case", "vocabulary", dc.decoy(ROWS[0], "SWCDWE", "White Edge Bumper Smartwatch Case for Torvane Square Smartwatch", er.PELLIMAR,
              "A black bumper with a thin white line round its edge.", dc.BLACK)),
        Decoy(6, "pink smartwatch case", "generic", dc.decoy(ROWS[1], "SWCDPK", "Pinkerton Screen Cover Smartwatch Case for Wexmoor Smartwatch with Sleep Tracking", er.MERVANE,
              "From the Pinkerton range: a screen cover case in green.", dc.GREEN)),
    ),
)  # fmt: skip
