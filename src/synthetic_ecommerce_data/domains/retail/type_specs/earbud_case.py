"""Earbud cases (gen#1450): Electronics > Accessories > Earbud Cases, beside the earbuds.

Three styles, each the whole drawing (:func:`kit_device_cases.earbud_case`), so ``derivable`` is
False. A SKU per color; each case names the earbuds whose charging case it holds.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import device_cases_rows as dc
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _case(code: str, title: str, brand: str, style: str, price: float, description: str,
          colors: tuple[tuple, ...], fits: str, material: str) -> Row:  # fmt: skip
    return dc.styled(code, title, brand, "Earbud Case", "earbud_case", ("earbud_case_style", "Earbud case style", style),
                     price, description, colors, a("material", "Material", material), fits=fits)  # fmt: skip


ROWS = (
    _case("EBCSIL", "Silicone Earbud Case with Clip", er.FLYINGFOO, "Silicone", 12.0,
          "A soft skin over the charging case, with a clip for a bag strap and a hole for the light.", (dc.BLACK, dc.PINK, dc.WHITE, dc.BLUE), "Carrot Computer cBuds", "Silicone"),
    _case("EBCHRD", "Hard Shell Earbud Case", er.CINDREL, "Hard Shell", 15.0,
          "Two clear-coated halves that snap round the charging case and open on its hinge.", (dc.BLACK, dc.RED, dc.GREEN), "Wexmoor Pulse Wireless Earbuds", "Polycarbonate"),
    _case("EBCPCH", "Zip Pouch Earbud Case", er.HALVERN, "Pouch", 10.0,
          "A padded zip pouch for the charging case, a spare set of ear tips and a short cable.", (dc.YELLOW, dc.GREY, dc.BLACK), "Cindrel Sport Earbuds", "Nylon"),
)  # fmt: skip

SPEC = TypeSpec(
    key="earbud_case",
    department=dc.DEPARTMENT,
    product_type="Earbud Case",
    rows=ROWS,
    owners=dc.OWNED,
    decoys=(
        Decoy(4, "black earbud case", "vocabulary", dc.decoy(ROWS[0], "EBCDBC", "Black Clip Silicone Earbud Case for Carrot Computer cBuds", er.DUNVALE,
              "A white silicone skin with a black metal clip.", dc.WHITE)),
        Decoy(6, "green earbud case", "generic", dc.decoy(ROWS[1], "EBCDGW", "Greenway Hard Shell Earbud Case for Wexmoor Pulse Wireless Earbuds", er.TORVANE,
              "From the Greenway range: a hard shell case in red.", dc.RED)),
    ),
)  # fmt: skip
