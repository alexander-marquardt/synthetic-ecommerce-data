"""The Electronics department's computer parts and storage (gen#1450, slice 3): paths and rows.

A hard drive, a solid state drive, a USB flash drive, a disc drive, a graphics card, a
single-board computer and a mouse pad each have a spec of their own in ``type_specs`` and
:mod:`kit_computer_parts` draws them. The drives sit under ``Electronics > Data Storage``, the
cards and boards under ``Electronics > Computers`` beside the laptops, and the mouse pad under
``Electronics > Accessories`` beside the mice. There is one row per style, so no two styles share
a picture, and a decoy that copies a row takes another brand, so its brand mark tells the two
apart (gen#1023). Every brand is an invented Electronics brand of :mod:`electronics_rows`.
"""

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import (
    kit_computer_parts,  # noqa: F401 -- registers the seven shapes
)
from synthetic_ecommerce_data.domains.retail.electronics_rows import (
    BLACK,
    BLUE,
    DEPARTMENT,
    ELECTRONICS_OWNERS,
    GREEN,
    GREY,
    RED,
    SILVER,
    WHITE,
    YELLOW,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Row, a

__all__ = [
    "BLACK", "BLUE", "DEPARTMENT", "GREEN", "GREY", "RED", "SILVER", "WHITE", "YELLOW",
]  # fmt: skip

#: A row's document reads its brand's owner, so ``brand_owners.table()`` reads these too: a row
#: may be read before any spec builds (gen#956, gen#1039).
OWNED = ELECTRONICS_OWNERS

STORAGE = (DEPARTMENT, "Data Storage")
EXTERNAL_HDD = (*STORAGE, "External Hard Drives")
INTERNAL_HDD = (*STORAGE, "Internal Hard Drives")
SSD = (*STORAGE, "Solid State Drives")
FLASH = (*STORAGE, "USB Flash Drives")
DISC = (*STORAGE, "Disc Drives")
CARDS = (DEPARTMENT, "Computers", "Graphics Cards")
EXTERNAL_CARDS = (DEPARTMENT, "Computers", "External Graphics Cards")
BOARDS = (DEPARTMENT, "Computers", "Single-Board Computers")
PADS = (DEPARTMENT, "Accessories", "Mouse Pads")


def capacities(price: float, *gb: int, step: float) -> tuple[tuple[str, float], ...]:
    """A SKU per capacity in GB, ``step`` dearer each: a drive is sold by how much it holds."""
    return tuple((str(g), price + step * k) for k, g in enumerate(gb))


def styled(code: str, title: str, brand: str, path: tuple[str, ...], product_type: str,
           shape: str, style: tuple[str, str, str], price: float, description: str,
           colors: tuple[tuple, ...], *attrs: tuple[str, str, str],
           sizes: tuple[tuple[str, float], ...] = (), colorless: bool = False) -> Row:  # fmt: skip
    """One style, a SKU per color (and per capacity when it has ``sizes``). ``style`` is the
    attribute the drawing shows, ``(key, name, value)``, and its key is the shape's param;
    ``attrs`` are the ones no picture shows. A ``colorless`` style comes in the one finish it is
    made in, ``colors[0]``, which its SKUs do not state."""
    key, _, value = style
    return Row(code, title, brand, DEPARTMENT, path, product_type, price, shape, description,
               colors, (a(*style), *attrs), sizes, colorless=colorless,
               params=((key, value.lower()),), size_key="storage_gb")  # fmt: skip


def decoy(base: Row, code: str, title: str, brand: str, description: str, color: tuple) -> Row:
    """A text-match decoy cut from ``base``: another brand, one color, and a title that names a
    word its structured fields do not hold (the fields tell the truth). A decoy of a style in one
    finish stays without a color."""
    return replace(base, code=code, title=title, brand=brand, description=description,
                   colors=(color,), colorless=base.colorless)  # fmt: skip
