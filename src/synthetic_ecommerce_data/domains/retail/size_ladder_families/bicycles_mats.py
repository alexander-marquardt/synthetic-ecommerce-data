"""The shapes of ``kit_sports`` sold in sizes: bicycles and mats (#1049, #1202).

A bicycle fills the figure area at full size, and its smallest frame draws at 0.74 / 0.90 = 0.82
of that (the shared ladder: 0.61), so every frame size still spans most of the figure area. The
smallest kickboard and picnic blanket draws at 0.86 / 0.90 = 0.96 of its largest. A yoga mat's
sizes are all drawn at the full size (0.9, ``size_rungs.TOP``).
"""

from __future__ import annotations

BOTTOMS = {
    "bicycle": 0.74,
    "kickboard": 0.86,
    "picnic_blanket": 0.86,
    "yoga_mat": 0.9,
}
