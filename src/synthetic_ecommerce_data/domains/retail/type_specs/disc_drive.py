"""Disc drives (gen#1450): Electronics > Storage Drives > Disc Drives.

Three styles, each the whole drawing (:func:`kit_computer_parts.disc_drive`), so ``derivable`` is
False. A SKU per color; a drive that goes inside a computer comes in its one finish only.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import computer_parts_rows as cp
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _disc(code: str, title: str, brand: str, style: str, price: float, description: str,
          colors: tuple[tuple, ...], formats: str, connection: str, colorless: bool = False) -> Row:  # fmt: skip
    return cp.styled(code, title, brand, cp.DISC, "Disc Drive", "disc_drive", ("disc_drive_style", "Disc drive style", style),
                     price, description, colors, a("disc_format", "Disc format", formats),
                     a("connection", "Connection", connection), colorless=colorless)  # fmt: skip


ROWS = (
    _disc("DSCSLM", "Slim External DVD Disc Drive", er.PELLIMAR, "Slim", 25.0,
          "Reads and burns CDs and DVDs on a laptop that has no drive, powered by its USB cable.",
          (cp.BLACK, cp.WHITE, cp.RED, cp.BLUE, cp.GREEN, cp.YELLOW), "CD and DVD", "USB 3.0"),
    _disc("DSCBLU", "External Blu-ray Disc Drive and Writer", er.TORVANE, "Blu-ray", 89.0,
          "Plays Blu-ray films and burns 100 GB discs, and reads every DVD and CD too.",
          (cp.BLACK, cp.SILVER), "Blu-ray, DVD and CD", "USB-C"),
    _disc("DSCINT", "Internal DVD Disc Drive for Desktop Computers", er.DASKEL, "Internal", 22.0,
          "A tray-loading drive that fits the 5.25-inch bay at the front of a tower computer.",
          (cp.BLACK,), "CD and DVD", "SATA III", colorless=True),
)  # fmt: skip

SPEC = TypeSpec(
    key="disc_drive",
    department=cp.DEPARTMENT,
    product_type="Disc Drive",
    rows=ROWS,
    owners=cp.OWNED,
    decoys=(
        Decoy(4, "white disc drive", "vocabulary", cp.decoy(ROWS[0], "DSCDWC", "White Cable Slim External DVD Disc Drive", er.QUORRIN,
              "A slim drive in black whose white USB cable tucks into its base.", cp.BLACK)),
        Decoy(6, "silver disc drive", "generic", cp.decoy(ROWS[1], "DSCDSL", "Silverline External Blu-ray Disc Drive", er.NIMBREL,
              "From the Silverline range: a Blu-ray drive and writer in black.", cp.BLACK)),
    ),
)  # fmt: skip
