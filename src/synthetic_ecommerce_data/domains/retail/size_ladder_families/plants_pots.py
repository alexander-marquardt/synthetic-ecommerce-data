"""The plants, bouquets and plant pots sold in sizes (#1212, #1372, #1559).

A plant pot's smallest diameter draws at 0.84 / 0.90 = 0.93 of its largest, and a house plant's
smallest pot, a bouquet's fewest stems and a potted tree's smallest height at 0.86 / 0.90 = 0.96,
so each too holds half of the product area.
"""

from __future__ import annotations

BOTTOMS = {
    "plant_pot": 0.84,
    "house_plant": 0.86,
    "cut_flowers": 0.86,
    "potted_tree": 0.86,
}
