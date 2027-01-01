"""Paints, clays, beads and craft supplies (gen#1450, slice 3): paths, colors and the row helpers.

Acrylic paint, modeling clay, craft beads and craft foam each have a leaf of their own under
``Office & School > Art Supplies``, beside the colored pencils; sewing kits and iron-on patches
under ``Office & School > Sewing & Knitting``, beside the embroidery kits. Each type is a spec of
its own in ``type_specs`` and :mod:`kit_craft_supplies` draws them. There is one row per drawn
value, so no two rows share a picture, and a decoy that copies a row takes another brand, so its
brand mark tells the two apart (gen#1023). The art supplies take the stationery brands of
:mod:`office_rows`, the sewing goods the sewing range's own (:mod:`sewing_rows`).
"""

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import (
    kit_craft_supplies,  # noqa: F401 -- registers the six shapes
)
from synthetic_ecommerce_data.domains.retail.office_rows import (
    BLACK,
    BLUE,
    CALDERBY,
    DEPARTMENT,
    GREEN,
    LANTERNBY,
    RED,
    ROOT,
    SIX,
    THISTLE,
    WHITE,
    YELLOW,
    packs,
    row,
)
from synthetic_ecommerce_data.domains.retail.sewing_rows import BOBBINMERE, OWNERS, PURLWICK
from synthetic_ecommerce_data.domains.retail.type_registry import Row, a, cw

__all__ = [
    "BLACK", "BLUE", "BOBBINMERE", "CALDERBY", "DEPARTMENT", "GREEN", "LANTERNBY", "OWNERS",
    "PURLWICK", "RED", "SIX", "THISTLE", "WHITE", "YELLOW",
]  # fmt: skip

ART = (ROOT, "Art Supplies")
SEWING = (ROOT, "Sewing & Knitting")

GREY = cw("Grey", "#9a9ca0", "solid", "#ffffff")
PINK = cw("Pink", "#e58fb0", "solid", "#ffffff")
TERRACOTTA = cw("Terracotta", "#c0623b", "solid", "#ffffff")
NATURAL = cw("Natural", "#d9b77e", "solid", "#7d5634")


def goods(code: str, title: str, brand: str, path: tuple[str, ...], product_type: str,
          drawn: tuple[str, str, str], price: float, description: str, colors: tuple[tuple, ...],
          *attrs: tuple) -> Row:  # fmt: skip
    """One style, a SKU per color, sold singly. ``drawn`` is the attribute the picture shows, and
    its key is the shape's param; ``attrs`` are the ones no picture shows. The shape is the
    spec's key: the product type, lower-cased, its spaces and hyphens as underscores."""
    shape = product_type.lower().replace(" ", "_").replace("-", "_")
    return row(code, title, brand, path, product_type, shape, description, (drawn, *attrs),
               packs((1, price)), ((drawn[0], drawn[2].lower()),), colors=colors)  # fmt: skip


def decoy(base: Row, code: str, title: str, brand: str, description: str, color: tuple) -> Row:
    """A text-match decoy cut from ``base``: another brand, one color, and a title that names a
    word its structured fields do not hold (the fields tell the truth)."""
    return replace(base, code=code, title=title, brand=brand, description=description,
                   colors=(color,))  # fmt: skip


def material(value: str) -> tuple[str, str, str]:
    """What the goods are made of, which no picture shows."""
    return a("material", "Material", value)
