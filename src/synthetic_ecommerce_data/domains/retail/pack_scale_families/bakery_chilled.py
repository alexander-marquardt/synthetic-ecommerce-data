"""The bakery and chilled packs draw each pack size themselves (gen#1517): a count pack shows its
own number of pieces and a larger pot or bowl is taller, so no factor shrinks them."""

from __future__ import annotations

SELF_SIZED = (
    "egg_carton",
    "cream_pot",
    "pastry_tray",
    "bagel_bag",
    "flatbread_pack",
    "salad_bowl",
    "burger_pack",
)
