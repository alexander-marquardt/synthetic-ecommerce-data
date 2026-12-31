"""Phone ring holders (gen#1450): Electronics > Accessories > Phone Ring Holders.

Three styles, each the whole drawing (:func:`kit_device_cases.ring_holder`), so ``derivable`` is
False. A SKU per color; a ring holder sticks to the back of any phone, so it names none.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import device_cases_rows as dc
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _ring(code: str, title: str, brand: str, style: str, price: float, description: str,
          colors: tuple[tuple, ...], material: str) -> Row:  # fmt: skip
    return dc.styled(code, title, brand, "Phone Ring Holder", "ring_holder", ("ring_style", "Ring holder style", style),
                     price, description, colors, a("material", "Material", material))  # fmt: skip


ROWS = (
    _ring("PRHRND", "Round Phone Ring Holder", er.FLYINGFOO, "Round", 8.0,
          "A round pad that sticks to the back of the phone, with a ring that turns all the way round for a finger.", (dc.BLACK, dc.SILVER, dc.RED, dc.PINK), "Zinc Alloy"),
    _ring("PRHSQR", "Square Phone Ring Holder with Kickstand", er.QUORRIN, "Square", 9.0,
          "A square pad whose ring also props the phone up on a table to watch a video.", (dc.BLACK, dc.BLUE, dc.GREEN), "Zinc Alloy"),
    _ring("PRHMAG", "Magnetic Phone Ring Holder", er.WEXMOOR, "Magnetic", 15.0,
          "A ring with a magnet behind it that snaps onto a magnetic phone and comes off without a mark.", (dc.WHITE, dc.YELLOW, dc.GREY), "Aluminum"),
)  # fmt: skip

SPEC = TypeSpec(
    key="phone_ring_holder",
    department=dc.DEPARTMENT,
    product_type="Phone Ring Holder",
    rows=ROWS,
    owners=dc.OWNED,
    decoys=(
        Decoy(4, "gold phone ring holder", "vocabulary", dc.decoy(ROWS[0], "PRHDGR", "Gold Rim Round Phone Ring Holder", er.BOLTWICK,
              "A black ring holder with a thin gold rim round its pad.", dc.BLACK)),
        Decoy(6, "blue phone ring holder", "generic", dc.decoy(ROWS[2], "PRHDBJ", "Bluejay Magnetic Phone Ring Holder", er.ARDMOOR,
              "From the Bluejay range: a magnetic ring holder in white.", dc.WHITE)),
    ),
)  # fmt: skip
