"""Single-board computers (gen#1450): Electronics > Computers > Single-Board Computers.

Four styles, each the whole drawing (:func:`kit_computer_parts.single_board`), so ``derivable`` is
False. A board comes in the one finish it is made in, so its SKU carries no color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import computer_parts_rows as cp
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _board(code: str, title: str, brand: str, style: str, price: float, description: str,
           connection: str) -> Row:  # fmt: skip
    return cp.styled(code, title, brand, cp.BOARDS, "Single-Board Computer", "single_board", ("board_style", "Board style", style),
                     price, description, (cp.GREEN,), a("connection", "Connection", connection), colorless=True)  # fmt: skip


ROWS = (
    _board("SBCFUL", "Full-Size Single-Board Computer, 8 GB RAM", er.ARDMOOR, "Full-Size", 80.0,
           "A whole computer on one board for a home server, a retro games console or a first coding project.", "Wi-Fi and Bluetooth"),
    _board("SBCCMP", "Compact Single-Board Computer, 4 GB RAM", er.MARRICK, "Compact", 55.0,
           "A smaller board with one USB port, for a robot, a weather station or a media player.", "Wi-Fi"),
    _board("SBCMIN", "Mini Single-Board Computer with Camera Connector", er.CINDREL, "Mini", 15.0,
           "A square board for a wildlife camera or a sensor that runs all year on little power.", "Bluetooth"),
    _board("SBCCSD", "Cased Single-Board Computer Kit with Fan", er.DUNVALE, "Cased", 120.0,
           "The board in a clear-lidded case with a quiet fan, ready to plug into a screen.", "Wi-Fi and Bluetooth"),
)  # fmt: skip

SPEC = TypeSpec(
    key="single_board_computer",
    department=cp.DEPARTMENT,
    product_type="Single-Board Computer",
    rows=ROWS,
    owners=cp.OWNED,
    decoys=(
        Decoy(4, "mini single-board computer", "vocabulary", cp.decoy(ROWS[0], "SBCDMH", "Mini HDMI Full-Size Single-Board Computer, 8 GB RAM", er.HALVERN,
              "A full-size board with two mini HDMI ports for two screens.", cp.GREEN)),
        Decoy(6, "red single-board computer", "generic", cp.decoy(ROWS[1], "SBCDRS", "Redstart Compact Single-Board Computer, 4 GB RAM", er.NIMBREL,
              "From the Redstart range: a compact board with Wi-Fi.", cp.GREEN)),
    ),
)  # fmt: skip
