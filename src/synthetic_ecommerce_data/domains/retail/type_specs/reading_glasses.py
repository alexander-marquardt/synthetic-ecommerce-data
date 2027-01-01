"""Reading Glasses (gen#1520, slice 3): Eyewear > Glasses > Reading Glasses.

Ready-made readers, sold by strength: every pair comes in five, +1.00 to +3.00, the SKU axis
(``lens_strength``). A pair is a frame shape (``frame_shape``) in a style: ``Full-Frame`` rings
each lens, ``Half-Eye`` is a shallow lens to look over (the drawing's ``rim``). Drawn by
``spectacles`` (:mod:`prescription_glasses`), in its open hard case. A breadth type:
``derivable`` True, so the scaled build draws more pairs by the style the title shows; the shape
is not in the title, so a derived pair keeps its template's (about 150 SKUs at the ceiling
build). Every name here is invented.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.type_registry import Option, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.type_specs.prescription_glasses import (
    BLACK,
    GREEN,
    GREY,
    NAVY,
    RED,
)

PATH = ("Eyewear", "Glasses", "Reading Glasses")
STRENGTHS = ("+1.00", "+1.50", "+2.00", "+2.50", "+3.00")
_P, _C = "Pagefield", "Clearholm"


def _r(code: str, frame: str, style: str, brand: str, price: float, desc: str, colors: tuple) -> Row:
    attrs = (
        a("frame_shape", "Frame shape", frame), a("frame_style", "Frame style", style),
        a("lens_type", "Lens type", "Reading"), a("audience", "Audience", "Unisex"),
    )  # fmt: skip
    rim = "half" if style == "Half-Eye" else "full"
    return Row(code, f"{style} Reading Glasses", brand, "Health", PATH, "Reading Glasses", price,
               "spectacles", desc, colors, attrs, tuple((s, price) for s in STRENGTHS), size_key="strength",
               params=(("frame", frame.lower()), ("rim", rim)))  # fmt: skip


SPEC = TypeSpec(
    key="reading_glasses",
    department="Health",
    product_type="Reading Glasses",
    derivable=True,
    owners=((_P, "own"),),
    options=(Option("strength", "lens_strength", "Lens strength"),),
    rows=(
        _r("RDGRFF", "Round", "Full-Frame", _P, 14.0,
           "Round reading glasses with spring hinges, in five strengths from +1.00 to +3.00, with a hard case.",
           (BLACK,)),
        _r("RDGRHE", "Rectangle", "Half-Eye", _C, 12.0,
           "Half-eye reading glasses to look over when you look up, in five strengths, with a hard case.",
           (GREY,)),
        _r("RDGSFF", "Square", "Full-Frame", _C, 16.0,
           "Square reading glasses with a sturdy frame and spring hinges, in five strengths, with a hard case.",
           (NAVY,)),
        _r("RDGOHE", "Oval", "Half-Eye", _P, 11.0,
           "Light oval half-eye readers that sit low on the nose, in five strengths, with a hard case.",
           (RED,)),
        _r("RDGCFF", "Cat-Eye", "Full-Frame", _P, 15.0,
           "Cat-eye reading glasses with upswept corners and spring hinges, in five strengths, with a hard case.",
           (GREEN,)),
    ),
)  # fmt: skip
