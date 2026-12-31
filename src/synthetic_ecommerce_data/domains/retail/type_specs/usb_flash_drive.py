"""USB flash drives (gen#1450): Electronics > Storage Drives > USB Flash Drives.

Four styles, each the whole drawing (:func:`kit_computer_parts.flash_drive`), so ``derivable`` is
False. A SKU per color and capacity.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import computer_parts_rows as cp
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _flash(code: str, title: str, brand: str, style: str, price: float, description: str,
           colors: tuple[tuple, ...], *gb: int, step: float) -> Row:  # fmt: skip
    return cp.styled(code, title, brand, cp.FLASH, "USB Flash Drive", "flash_drive", ("flash_style", "Flash drive style", style),
                     price, description, colors, a("connector", "Connector", "USB-A"),
                     sizes=cp.capacities(price, *gb, step=step))  # fmt: skip


ROWS = (
    _flash("FLSCAP", "Capped USB Flash Drive", er.BOLTWICK, "Capped", 9.0,
           "A plain drive with a snug cap that keeps the plug clean in a pencil case.",
           (cp.BLACK, cp.RED, cp.BLUE), 32, 64, 128, 256, step=6.0),
    _flash("FLSSWV", "Swivel USB Flash Drive with Key Loop", er.WEXMOOR, "Swivel", 8.0,
           "A metal cover swings round to guard the plug, so there is no cap to lose.",
           (cp.BLACK, cp.GREEN, cp.YELLOW), 16, 32, 64, 128, step=5.0),
    _flash("FLSRET", "Retractable USB Flash Drive", er.CINDREL, "Retractable", 11.0,
           "Push the slider and the plug comes out; pull it back and the plug hides inside.",
           (cp.WHITE, cp.BLUE, cp.RED), 64, 128, 256, step=7.0),
    _flash("FLSMIN", "Mini USB Flash Drive on a Key Ring", er.DUNVALE, "Mini", 10.0,
           "A stub of a drive that stays in a laptop's port or rides on a key ring.",
           (cp.BLACK, cp.WHITE, cp.YELLOW), 32, 64, 128, step=6.0),
)  # fmt: skip

SPEC = TypeSpec(
    key="usb_flash_drive",
    department=cp.DEPARTMENT,
    product_type="USB Flash Drive",
    rows=ROWS,
    owners=cp.OWNED,
    decoys=(
        Decoy(4, "red usb flash drive", "vocabulary", cp.decoy(ROWS[1], "FLSDRL", "Red Lanyard Swivel USB Flash Drive", er.ARDMOOR,
              "A swivel drive in black that hangs from a red neck lanyard.", cp.BLACK)),
        Decoy(6, "yellow usb flash drive", "generic", cp.decoy(ROWS[3], "FLSDYH", "Yellowhammer Mini USB Flash Drive", er.MARRICK,
              "From the Yellowhammer range: a mini drive in white on a key ring.", cp.WHITE)),
    ),
)  # fmt: skip
