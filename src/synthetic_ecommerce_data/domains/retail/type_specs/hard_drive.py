"""Hard drives (gen#1450): Electronics > Storage Drives > External and Internal Hard Drives.

Five styles, each the whole drawing (:func:`kit_computer_parts.hard_drive`), so ``derivable`` is
False. A SKU per color and capacity; a bare internal drive comes in its metal finish only.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import computer_parts_rows as cp
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _hdd(code: str, title: str, brand: str, path: tuple[str, ...], style: str, price: float,
         description: str, colors: tuple[tuple, ...], connection: str, *gb: int, step: float,
         colorless: bool = False) -> Row:  # fmt: skip
    return cp.styled(code, title, brand, path, "Hard Drive", "hard_drive", ("drive_style", "Drive style", style),
                     price, description, colors, a("connection", "Connection", connection),
                     sizes=cp.capacities(price, *gb, step=step), colorless=colorless)  # fmt: skip


ROWS = (
    _hdd("HDDPRT", "Portable External Hard Drive", er.WEXMOOR, cp.EXTERNAL_HDD, "Portable", 59.0,
         "A slim drive that fits a jacket pocket and takes its power from the computer's USB port.",
         (cp.BLACK, cp.RED, cp.BLUE, cp.WHITE), "USB 3.2", 1000, 2000, 4000, 5000, step=20.0),
    _hdd("HDDDSK", "Desktop External Hard Drive with Stand", er.BOLTWICK, cp.EXTERNAL_HDD, "Desktop", 139.0,
         "A large drive that stands beside the monitor and backs up every computer in the house each night.",
         (cp.BLACK, cp.WHITE), "USB 3.2", 8000, 12000, 16000, step=60.0),
    _hdd("HDDRGD", "Rugged External Hard Drive with Rubber Bumper", er.ARDMOOR, cp.EXTERNAL_HDD, "Rugged", 89.0,
         "A drive in a thick rubber bumper that survives a drop and a splash, with its cable wrapped round it.",
         (cp.YELLOW, cp.GREEN, cp.BLACK), "USB-C", 2000, 4000, 5000, step=25.0),
    _hdd("HDD35I", "3.5-Inch Internal Hard Drive, 7200 RPM", er.DASKEL, cp.INTERNAL_HDD, "3.5-Inch", 64.0,
         "A desktop drive that screws into a free bay of a tower computer or a home server.",
         (cp.SILVER,), "SATA III", 2000, 4000, 8000, 12000, step=40.0, colorless=True),
    _hdd("HDD25I", "2.5-Inch Internal Hard Drive for Laptops", er.CINDREL, cp.INTERNAL_HDD, "2.5-Inch", 49.0,
         "A thin drive that replaces the one in a laptop or a games console.",
         (cp.SILVER,), "SATA III", 500, 1000, 2000, step=18.0, colorless=True),
)  # fmt: skip

SPEC = TypeSpec(
    key="hard_drive",
    department=cp.DEPARTMENT,
    product_type="Hard Drive",
    rows=ROWS,
    owners=cp.OWNED,
    decoys=(
        Decoy(4, "red hard drive", "vocabulary", cp.decoy(ROWS[0], "HDDDRC", "Red Cable Portable External Hard Drive", er.MARRICK,
              "A portable drive in black with a bright red USB cable that is easy to find in a bag.", cp.BLACK)),
        Decoy(6, "blue hard drive", "generic", cp.decoy(ROWS[1], "HDDDBB", "Bluebell Desktop External Hard Drive", er.DUNVALE,
              "From the Bluebell range: a desktop drive in white that backs up a whole family's photos.", cp.WHITE)),
    ),
)  # fmt: skip
