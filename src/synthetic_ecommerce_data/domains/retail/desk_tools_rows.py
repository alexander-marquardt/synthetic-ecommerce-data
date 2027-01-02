"""Desk tools (gen#1450, slice 3): paths, colors and the row helpers.

Scissors, a hole punch, an eraser, a pencil sharpener, a marker, a highlighter, a cutting mat and
a magnetic board each have a spec of their own in ``type_specs`` and a leaf of their own in the
``Office & School`` department (:mod:`office_rows`), and :mod:`kit_desk_tools` draws them. There is
one row per drawn value, so no two styles share a picture, and a decoy that copies a row takes
another brand, so its brand mark tells the two apart (gen#1023). The brands are the department's
own invented ones.
"""

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import (
    kit_desk_tools,  # noqa: F401 -- registers the eight shapes
)
from synthetic_ecommerce_data.domains.retail.office_rows import ROOT, SIX, packs, row
from synthetic_ecommerce_data.domains.retail.type_registry import Row, a, cw

SCISSORS = (ROOT, "Desk Accessories", "Scissors")
HOLE_PUNCHES = (ROOT, "Desk Accessories", "Hole Punches")
ERASERS = (ROOT, "Pens & Pencils", "Erasers")
SHARPENERS = (ROOT, "Pens & Pencils", "Pencil Sharpeners")
MARKERS = (ROOT, "Pens & Pencils", "Markers")
HIGHLIGHTERS = (ROOT, "Pens & Pencils", "Highlighters")
CUTTING_MATS = (ROOT, "Art Supplies", "Cutting Mats")
BOARDS = (ROOT, "Boards & Easels", "Magnetic Boards")

#: The six main colors (gen#275) and two more a decoy is sold in.
RED, BLUE, GREEN, YELLOW, BLACK, WHITE = SIX
GREY = cw("Grey", "#9a9ca0")
SILVER = cw("Silver", "#c3c7cd", "solid", "#5a5e66")
#: A highlighter's fluorescent inks (``main_colors.EXCEPTIONS``).
HI_YELLOW = cw("Yellow", "#f4ec3a")
HI_GREEN = cw("Green", "#7be35a")
HI_BLUE = cw("Blue", "#5fc8f0")
HI_PINK = cw("Pink", "#f77fbe")
HI_ORANGE = cw("Orange", "#ffa53a")
HI_PURPLE = cw("Purple", "#b98af0")
INKS = (HI_YELLOW, HI_GREEN, HI_BLUE, HI_PINK, HI_ORANGE, HI_PURPLE)


def drawn(key: str, value: str) -> tuple[str, str, str]:
    """The attribute the picture shows: its key is the shape's param."""
    return a(key, key.capitalize(), value)


def goods(code: str, title: str, brand: str, path: tuple[str, ...], product_type: str, shape: str,
          shown: tuple[str, str, str], description: str, *attrs: tuple,
          sizes: tuple[tuple[str, float], ...], colors: tuple = SIX) -> Row:  # fmt: skip
    """One style. ``shown`` is the attribute the picture shows; ``attrs`` are the ones it does
    not."""
    return row(code, title, brand, path, product_type, shape, description, (shown, *attrs), sizes,
               ((shown[0], shown[2].lower()),), colors)  # fmt: skip


def single(price: float) -> tuple[tuple[str, float], ...]:
    """A tool sold one at a time."""
    return packs((1, price))


def decoy(base: Row, code: str, title: str, brand: str, description: str, color: tuple) -> Row:
    """A text-match decoy cut from ``base``: another brand, one color, and a title that names a word
    its structured fields do not hold (the fields tell the truth)."""
    return replace(base, code=code, title=title, brand=brand, description=description,
                   colors=(color,))  # fmt: skip
