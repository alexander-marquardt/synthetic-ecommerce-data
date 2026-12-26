"""The Gifts department's costumes and dress-up (gen#1450, slice 1): paths, colors and rows.

A costume, a costume mask and a costume accessory each have a spec of their own
(``type_specs/costume.py``, ``costume_mask.py``, ``costume_accessory.py``) under ``Gifts >
Costumes & Dress-Up``, and :mod:`kit_costumes` draws them. There is one row per theme or style,
so no two products of a leaf share a picture. The brands are the department's own invented ones,
and a character is a kind of character (a pirate, a wizard), never one from a film or a book.
"""

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import (
    kit_costumes,  # noqa: F401 -- registers the four costume shapes
)
from synthetic_ecommerce_data.domains.retail.gifts_rows import (
    CALDERBY,
    DEPARTMENT,
    FERNBY,
    LANTERNBY,
    PIPWICK,
    SIX_COLORS,
    THISTLE,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Row, a
from synthetic_ecommerce_data.domains.retail.variants import cw

__all__ = ["CALDERBY", "DEPARTMENT", "FERNBY", "LANTERNBY", "PIPWICK", "THISTLE"]

ROOT = (DEPARTMENT, "Costumes & Dress-Up")
HALLOWEEN = (*ROOT, "Costumes", "Halloween Costumes")
CHARACTER = (*ROOT, "Costumes", "Character Costumes")
CAPES = (*ROOT, "Costumes", "Costume Capes")
CHARACTER_MASKS = (*ROOT, "Costume Masks", "Character Masks")
ART_MASKS = (*ROOT, "Costume Masks", "Art Masks")
HEADBANDS = (*ROOT, "Costume Accessories", "Novelty Headbands")
MUSTACHES = (*ROOT, "Costume Accessories", "Fake Mustaches")

RED, BLUE, GREEN, YELLOW, BLACK, WHITE = SIX_COLORS
BROWN = cw("Brown", "#7a4a2b")
GREY = cw("Grey", "#9a9ca0")
GINGER = cw("Ginger", "#c0632a")
PINK = cw("Pink", "#f2a1b8")
PURPLE = cw("Purple", "#7b4fa0")
ORANGE = cw("Orange", "#e87a24")

ADULT = ("S", "M", "L", "XL")
KIDS = ("4-5 Yrs", "6-7 Yrs", "8-9 Yrs")


def costume(code: str, title: str, brand: str, path: tuple[str, ...], theme: str, price: float,
            description: str, colors: tuple[tuple, ...], occasion: str, material: str,
            kids: bool = False) -> Row:  # fmt: skip
    """One costume style: its colors times its sizes are its SKUs, a bigger size costing more."""
    sizes = tuple((s, round(price + i, 2)) for i, s in enumerate(KIDS if kids else ADULT))
    attrs = (a("theme", "Theme", theme), a("occasion", "Occasion", occasion),
             a("material", "Material", material))  # fmt: skip
    return Row(code, title, brand, DEPARTMENT, path, "Costume", price, "costume", description,
               colors, attrs, sizes, audience="kids" if kids else "adult",
               params=(("theme", theme.lower()),))  # fmt: skip


def piece(code: str, title: str, brand: str, path: tuple[str, ...], product_type: str, shape: str,
          style: str, price: float, description: str, colors: tuple[tuple, ...],
          material: str) -> Row:  # fmt: skip
    """One mask, headband or mustache style, in one size: a SKU per color."""
    attrs = (a("style", "Style", style), a("material", "Material", material))
    return Row(code, title, brand, DEPARTMENT, path, product_type, price, shape, description,
               colors, attrs, params=(("style", style.lower()),))  # fmt: skip


def decoy(base: Row, code: str, title: str, description: str, color: tuple) -> Row:
    """A text-match decoy cut from ``base``: one color, and a title that names a color word its
    structured fields do not hold (the fields tell the truth)."""
    return replace(base, code=code, title=title, description=description, colors=(color,))
