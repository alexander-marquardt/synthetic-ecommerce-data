"""Mouse pads (gen#1450): Electronics > Accessories > Mouse Pads, beside the mice.

Four styles, each the whole drawing (:func:`kit_computer_parts.mouse_pad`), so ``derivable`` is
False. A SKU per color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import computer_parts_rows as cp
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _pad(code: str, title: str, brand: str, style: str, price: float, description: str,
         colors: tuple[tuple, ...], surface: str) -> Row:  # fmt: skip
    return cp.styled(code, title, brand, cp.PADS, "Mouse Pad", "mouse_pad", ("pad_style", "Pad style", style),
                     price, description, colors, a("surface", "Surface", surface))  # fmt: skip


ROWS = (
    _pad("PADSTD", "Standard Cloth Mouse Pad", er.NIMBREL, "Standard", 9.0,
         "A smooth cloth top on a rubber base that does not slide on the desk.", (cp.BLACK, cp.BLUE, cp.RED), "Cloth"),
    _pad("PADEXT", "Extended Gaming Mouse Pad, Desk Size", er.QUORRIN, "Extended", 19.0,
         "Long enough for the keyboard and the mouse, with stitched edges that do not fray.", (cp.BLACK, cp.GREEN, cp.WHITE), "Cloth"),
    _pad("PADWRS", "Mouse Pad with Gel Wrist Rest", er.HALVERN, "Wrist Rest", 14.0,
         "A soft gel rest along the near edge keeps the wrist level through a long working day.", (cp.BLACK, cp.BLUE, cp.YELLOW), "Smooth Fabric"),
    _pad("PADRND", "Round Mouse Pad", er.MERVANE, "Round", 8.0,
         "A small round pad with a hard surface for a fast, precise mouse.", (cp.RED, cp.YELLOW, cp.GREEN, cp.WHITE), "Hard Plastic"),
)  # fmt: skip

SPEC = TypeSpec(
    key="mouse_pad",
    department=cp.DEPARTMENT,
    product_type="Mouse Pad",
    rows=ROWS,
    owners=cp.OWNED,
    decoys=(
        Decoy(4, "black mouse pad", "vocabulary", cp.decoy(ROWS[0], "PADDBS", "Black Stitched Edge Standard Cloth Mouse Pad", er.TORVANE,
              "A blue cloth pad with a black stitched edge that stops it fraying.", cp.BLUE)),
        Decoy(6, "blue mouse pad", "generic", cp.decoy(ROWS[1], "PADDBF", "Bluefin Extended Gaming Mouse Pad, Desk Size", er.DASKEL,
              "From the Bluefin range: a desk-size pad in green.", cp.GREEN)),
    ),
)  # fmt: skip
