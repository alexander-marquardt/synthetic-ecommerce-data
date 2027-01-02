"""Which look pyjamas, a knitted jumper, a mug, a baby beaker, an apron, a valance, a tea towel and
a roll of wrapping paper get (gen#1193).

:mod:`kit_textured_surfaces` draws them. They share the shapes of :mod:`kit_surfaces` with types
that keep the plain drawing (a Kitchen Roll keeps ``wrapping_paper``), so the look is read from the
product type and the shape together. :mod:`pair_looks` passes these rows on to
:mod:`textured_looks` with its own, so a change here edits no table the other kits share.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("Pyjamas", "pyjamas"): "flannel",
    ("Jumper", "sweatshirt"): "wool",
    ("Mug", "mug"): "stoneware",
    ("Baby Beakers", "mug"): "beaker",
    ("Apron", "apron"): "canvas",
    ("Valances", "sheet"): "valance",
    ("Tea Towels", "tea_towel"): "woven",
    ("Wrapping Paper", "wrapping_paper"): "unrolled",
}
#: The scale the smallest size of a look is drawn at (``size_ladder.bottom``, by look).
BOTTOMS = {"wool": 0.86, "flannel": 0.86}


def tables() -> tuple[dict[str, Any], ...]:
    """The kit's look -> drawing table."""
    # deferred: it draws with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_textured_surfaces

    return (kit_textured_surfaces.DRAWINGS,)
