"""The snack gap packs draw each pack size themselves (gen#1517): a larger box, bag, pouch or tub is
larger and a count pack shows its own number of bars, so no factor shrinks them."""

from __future__ import annotations

SELF_SIZED = (
    "cracker_box",
    "fruit_pouch",
    "jerky_pouch",
    "protein_bar",
    "protein_tub",
    "tortilla_bag",
)
