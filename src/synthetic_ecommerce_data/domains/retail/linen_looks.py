"""Which drawing each window, bed-linen, pillow and beach-towel type of ``LOOKS`` gets (gen#1191).

These types share the shapes of :mod:`kit_home` and :mod:`kit_softfurn` with types that keep the
plain drawing (a Duvet Set, a Pillow Protector), so the look is read from the product type and the
shape together. :func:`params` puts it in the drawing's params, as :mod:`textured_looks` does for
its own categories, and ``kit.render`` asks :func:`drawing` here before it asks there. The rows
stand in a module of their own so that a new look elsewhere and a change here edit different files.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("Curtains", "curtains"): "pleated",
    ("Shower Curtain", "shower_curtain"): "ringed",
    ("Blind", "blind"): "fitted",
    ("Duvet", "duvet"): "lofted",
    ("Duvet Cover", "duvet"): "buttoned",
    ("Pillow", "pillow"): "paired",
    ("Pillowcase", "pillow"): "cased",
    ("Beach Towel", "beach_towel"): "rolled",
}
#: The scale the smallest size of every look here is drawn at (:func:`size_ladder.bottom`).
BOTTOM = 0.86


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    return LOOKS.get((rec.get("product_type", ""), rec.get("drawing", {}).get("shape", "")))


def params(rec: dict) -> dict[str, str]:
    """The look as a drawing param; nothing for any other product."""
    own = look(rec)
    return {"look": own} if own else {}


def bottom(rec: dict) -> float | None:
    """The scale ``rec``'s smallest size is drawn at, or None for any other product."""
    return BOTTOM if look(rec) else None


def drawing(params: dict | None) -> Any:
    """The drawing of the look ``params`` names, or None where it names none of these."""
    own = str((params or {}).get("look"))
    if own not in LOOKS.values():
        return None
    # deferred: it draws with the kit, which imports this module
    from synthetic_ecommerce_data.domains.retail import kit_textured_linens

    return kit_textured_linens.DRAWINGS[own]
