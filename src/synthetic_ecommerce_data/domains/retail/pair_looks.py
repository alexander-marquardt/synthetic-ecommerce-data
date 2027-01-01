"""Which look each kind of shoe drawn as a pair seen from above gets (#1190).

:mod:`kit_textured_pairs` draws them; every other ``shoe`` keeps the drawing
:mod:`textured_looks` or :mod:`kit_footwear` gives it. :mod:`textured_looks` merges what this
module names into its own tables, so a new kind of shoe is added here.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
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
#: The scale the smallest size of each look is drawn at (``size_ladder.BOTTOMS``, by look).
BOTTOMS = dict.fromkeys(LOOKS.values(), 0.86)


def tables() -> tuple[dict[str, Any], ...]:
    """The kit's look -> drawing table."""
    # deferred: it draws with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_textured_pairs

    return (kit_textured_pairs.DRAWINGS,)
