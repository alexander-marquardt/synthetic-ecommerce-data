"""The Electronics department's cameras and camera accessories (gen#1450, slice 2): paths and rows.

A camera, a camera lens and a camera accessory each have a spec of their own
(``type_specs/camera.py``, ``camera_lens.py``, ``camera_accessory.py``) under ``Electronics >
Cameras``, and :mod:`kit_cameras` draws them. There is one row per style, so no two products of a
leaf share a picture. Every brand is an invented Electronics brand of :mod:`electronics_rows`.
"""

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import (
    kit_cameras,  # noqa: F401 -- registers the five camera shapes
)
from synthetic_ecommerce_data.domains.retail.electronics_rows import DEPARTMENT, ELECTRONICS_OWNERS
from synthetic_ecommerce_data.domains.retail.gadgets_rows import (
    BLACK,
    BLUE,
    GREEN,
    RED,
    WHITE,
    YELLOW,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Row, a

__all__ = ["BLACK", "BLUE", "DEPARTMENT", "GREEN", "RED", "WHITE", "YELLOW"]

#: A row's document reads its brand's owner, so ``brand_owners.table()`` reads these too: a row
#: may be read before any spec builds (gen#956, gen#1039).
OWNED = ELECTRONICS_OWNERS

ROOT = (DEPARTMENT, "Cameras")
DIGITAL = (*ROOT, "Digital Cameras")
ACTION = (*ROOT, "Action Cameras")
INSTANT = (*ROOT, "Instant Cameras")
LENSES = (*ROOT, "Camera Lenses")
FLASHES = (*ROOT, "Camera Accessories", "Studio Flashes")
VIDEO_KITS = (*ROOT, "Camera Accessories", "Smartphone Video Kits")
FOLLOW_FOCUS = (*ROOT, "Camera Accessories", "Follow Focus Units")


def styled(code: str, title: str, brand: str, path: tuple[str, ...], product_type: str,
           shape: str, style: tuple[str, str, str], price: float, description: str,
           colors: tuple[tuple, ...], *attrs: tuple[str, str, str]) -> Row:  # fmt: skip
    """One style, a SKU per color. ``style`` is the attribute the drawing shows, ``(key, name,
    value)``, and its key is the shape's param; ``attrs`` are the ones no picture shows."""
    key, _, value = style
    return Row(code, title, brand, DEPARTMENT, path, product_type, price, shape, description,
               colors, (a(*style), *attrs), params=((key, value.lower()),))  # fmt: skip


def decoy(base: Row, code: str, title: str, description: str, color: tuple) -> Row:
    """A text-match decoy cut from ``base``: one color, and a title that names a color word its
    structured fields do not hold (the fields tell the truth)."""
    return replace(base, code=code, title=title, description=description, colors=(color,))
