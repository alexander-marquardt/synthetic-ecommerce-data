"""Solid state drives (gen#1450): Electronics > Storage Drives > Solid State Drives.

Three styles, each the whole drawing (:func:`kit_computer_parts.solid_state_drive`), so
``derivable`` is False. A SKU per color and capacity; a drive that goes inside a computer comes in
its one finish only.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import computer_parts_rows as cp
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _ssd(code: str, title: str, brand: str, style: str, price: float, description: str,
         colors: tuple[tuple, ...], connection: str, *gb: int, step: float,
         colorless: bool = False) -> Row:  # fmt: skip
    return cp.styled(code, title, brand, cp.SSD, "Solid State Drive", "solid_state_drive", ("ssd_style", "SSD style", style),
                     price, description, colors, a("connection", "Connection", connection),
                     sizes=cp.capacities(price, *gb, step=step), colorless=colorless)  # fmt: skip


ROWS = (
    _ssd("SSDM2N", "M.2 NVMe Solid State Drive with Heatsink", er.HALVERN, "M.2", 79.0,
         "A stick that slots straight into the motherboard or a games console, with a finned heatsink to clip on.",
         (cp.BLACK,), "PCIe 4.0 NVMe", 500, 1000, 2000, 4000, step=45.0, colorless=True),
    _ssd("SSDSAT", "2.5-Inch SATA Solid State Drive", er.TORVANE, "2.5-Inch SATA", 49.0,
         "Swaps in for an old laptop hard drive and makes the laptop start in seconds.",
         (cp.GREY,), "SATA III", 500, 1000, 2000, step=35.0, colorless=True),
    _ssd("SSDPRT", "Portable Solid State Drive with USB-C Cable", er.NIMBREL, "Portable", 89.0,
         "A drive the size of a credit card that copies a whole film in seconds, with no moving parts to break.",
         (cp.BLACK, cp.RED, cp.BLUE, cp.GREEN, cp.YELLOW, cp.WHITE), "USB-C", 500, 1000, 2000, 4000, step=40.0),
)  # fmt: skip

SPEC = TypeSpec(
    key="solid_state_drive",
    department=cp.DEPARTMENT,
    product_type="Solid State Drive",
    rows=ROWS,
    owners=cp.OWNED,
    decoys=(
        Decoy(4, "black solid state drive", "vocabulary", cp.decoy(ROWS[2], "SSDDBP", "Black Pouch Portable Solid State Drive", er.QUORRIN,
              "A portable drive in red that comes in a black zip pouch with its cable.", cp.RED)),
        Decoy(6, "green solid state drive", "generic", cp.decoy(ROWS[2], "SSDDGL", "Greenleaf Portable Solid State Drive", er.MERVANE,
              "From the Greenleaf range: a pocket drive in blue with a USB-C cable.", cp.BLUE)),
    ),
)  # fmt: skip
