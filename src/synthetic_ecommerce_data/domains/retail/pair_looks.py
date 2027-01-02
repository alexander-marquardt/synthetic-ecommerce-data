"""Which look each kind of shoe drawn as a pair seen from above gets (#1190).

:mod:`kit_textured_pairs` draws them; every other ``shoe`` keeps the drawing
:mod:`textured_looks` or :mod:`kit_footwear` gives it. :mod:`textured_looks` merges what this
module names into its own tables, so a new kind of shoe is added here. The rows of
:mod:`surface_looks` (pyjamas, mugs, aprons and the like, #1193) reach those tables through here.
"""

from __future__ import annotations

from typing import Any

from synthetic_ecommerce_data.domains.retail import surface_looks

#: (product type, shape) -> the look it is drawn with, for each kind of shoe.
SHOES = {
    ("Kitten Heels", "shoe"): "court-kitten",
    ("Block Heels", "shoe"): "court-block",
    ("Mules", "shoe"): "mule",
    ("Jelly Shoes", "shoe"): "jelly",
    ("Sandals", "shoe"): "sandal",
    ("Espadrilles", "shoe"): "espadrille",
    ("Clogs", "shoe"): "clog",
    ("Slippers", "shoe"): "slipper",
    ("Loafers", "shoe"): "loafer",
    ("School Shoes", "shoe"): "school",
}
#: The same for every type :mod:`textured_looks` takes from here.
LOOKS = {**SHOES, **surface_looks.LOOKS}
#: The scale the smallest size of each look is drawn at (``size_ladder.BOTTOMS``, by look).
BOTTOMS = {**dict.fromkeys(SHOES.values(), 0.86), **surface_looks.BOTTOMS}


def tables() -> tuple[dict[str, Any], ...]:
    """The look -> drawing tables of the shoes and of :mod:`surface_looks`."""
    # deferred: it draws with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_textured_pairs

    return (kit_textured_pairs.DRAWINGS, *surface_looks.tables())
