"""Kitchen storage and serving (gen#1450, slice 3): paths, colors and the row helpers.

A pitcher, a food tray, a dish rack, a cutlery drainer, a tablecloth and a placemat each have a
spec of their own in ``type_specs`` and a leaf of their own under ``Home > Kitchen & Dining``, and
:mod:`kit_kitchen_serving` draws them. There is one row per style or shape, so no two styles share a
picture, and a decoy that copies a row takes another brand, so its brand mark tells the two apart
(gen#1023). The brands are the tableware department's own invented ones.
"""

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import (
    kit_kitchen_serving,  # noqa: F401 -- registers the six shapes
)
from synthetic_ecommerce_data.domains.retail.tableware_rows import _tw
from synthetic_ecommerce_data.domains.retail.type_registry import Row, a
from synthetic_ecommerce_data.domains.retail.variants import cw

CALDERBY, HEARTH, LANTERNBY = "Calderby & Lune", "Hearth & Table", "Lanternby"

RED = cw("Red", "#c8312e")
BLUE = cw("Blue", "#3f6fb5")
GREEN = cw("Green", "#4f8a3a")
YELLOW = cw("Yellow", "#f2c230")
BLACK = cw("Black", "#2d2d33")
WHITE = cw("White", "#f4f1ea", "solid", "#9a9ca0")
GREY = cw("Grey", "#9a9ca0")
CREAM = cw("Cream", "#efe8d8", "solid", "#8a7a52")
NATURAL = cw("Natural", "#d9b77e", "solid", "#7d5634")


def style_of(kind: str) -> tuple[str, str, str]:
    """The ``style`` a drawing shows."""
    return a("style", "Style", kind)


def shape_of(kind: str) -> tuple[str, str, str]:
    """The ``shape`` a drawing shows."""
    return a("shape", "Shape", kind)


def goods(code: str, title: str, brand: str, leaf: str, product_type: str, shape: str,
          drawn: tuple[str, str, str], price: float, description: str, colors: tuple[tuple, ...],
          *attrs: tuple, sizes: tuple[tuple[str, float], ...] = (), size_key: str = "pack_size",
          axis_name: str = "Pack size") -> Row:  # fmt: skip
    """One style. ``drawn`` is the attribute the picture shows, and its key is the shape's param;
    ``attrs`` are the ones no picture shows."""
    return _tw(code, title, brand, leaf, product_type, shape, description, colors, (drawn, *attrs),
               sizes, ((drawn[0], drawn[2].lower()),), size_key=size_key, price=price,
               axis_name=axis_name)  # fmt: skip


def decoy(base: Row, code: str, title: str, brand: str, description: str, color: tuple) -> Row:
    """A text-match decoy cut from ``base``: another brand, one color, and a title that names a word
    its structured fields do not hold (the fields tell the truth)."""
    return replace(base, code=code, title=title, brand=brand, description=description,
                   colors=(color,), colorless=False)  # fmt: skip
