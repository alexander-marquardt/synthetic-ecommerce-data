"""The pie (gen#1460): a round pie in its foil dish, a slice cut away to show the filling.

=====  ===========================================================  ======
shape  draws                                                        params
=====  ===========================================================  ======
pie    a golden crust crimped at the rim, steam vents, a cut slice   --
       showing the filling in the record's fill, a foil dish
=====  ===========================================================  ======

The crust is pastry for every pie; the filling (an apple's green, a steak's brown) is the record's
fill, in the slice and in the vents, so two pies differ by what they hold.
"""

# ruff: noqa: E501 -- one SVG path reads better on one line than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)

CRUST = "#e0ae62"
FOIL = "#c9ced3"
#: The pie's top: its center, its half width and its half depth (seen from a little above).
CX, CY, RX, RY = 200.0, 196.0, 168.0, 66.0
#: The dish's depth below the top.
DEPTH = 82.0
#: The cut slice spans these angles of the top (degrees, 90 at the front).
CUT = (58.0, 112.0)


def _at(deg: float, k: float = 1.0) -> tuple[float, float]:
    """The point on the pie's top at angle ``deg``, ``k`` of the way out from the center."""
    t = math.radians(deg)
    return CX + RX * k * math.cos(t), CY + RY * k * math.sin(t)


def _ellipse(
    cx: float, cy: float, rx: float, ry: float, fill: str, width: float = LW, extra: str = ""
) -> str:
    return f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx:g}" ry="{ry:g}" fill="{fill}" stroke="{INK}" stroke-width="{width}"{extra}/>'


def _face(edge: tuple[float, float], paint: str, dark: float) -> list[str]:
    """One cut face, from the center down the edge at ``edge``: a crust band over the filling."""
    x, y = edge
    h, band = DEPTH * 0.8, 9.0
    return [
        _path(
            f"M{CX:g},{CY:g} L{x:.1f},{y:.1f} L{x:.1f},{y + h:.1f} L{CX:g},{CY + h:g} Z",
            _shade(paint, dark),
            LW_DETAIL,
            ' class="filling"',
        ),
        _path(
            f"M{CX:g},{CY:g} L{x:.1f},{y:.1f} L{x:.1f},{y + band:.1f} L{CX:g},{CY + band:g} Z",
            _shade(CRUST, dark),
            LW_DETAIL,
        ),
    ]


def pie(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A pie in a fluted foil dish, a slice cut from the front showing its filling."""
    a, b = CUT
    (ax, ay), (bx, by) = _at(a), _at(b)
    left, right = CX - RX, CX + RX
    foot = f"L{left + 14:g},{CY + DEPTH:g} A{RX - 14:g},{RY * 0.8:.1f} 0 0 0 {right - 14:g},{CY + DEPTH:g}"
    dish = f"M{left - 8:g},{CY:g} {foot} L{right + 8:g},{CY:g} Z"
    # the dish's front wall, drawn again over the cut faces so they end at its rim
    front = f"M{left - 8:g},{CY:g} A{RX + 8:g},{RY + 3:g} 0 0 0 {right + 8:g},{CY:g} L{right - 14:g},{CY + DEPTH:g} A{RX - 14:g},{RY * 0.8:.1f} 0 0 1 {left + 14:g},{CY + DEPTH:g} Z"
    flutes = " ".join(
        f"M{x:.1f},{CY + (RY + 3) * math.sqrt(max(0.0, 1 - ((x - CX) / (RX + 8)) ** 2)):.1f} "
        f"L{CX + (x - CX) * 0.9:.1f},{CY + DEPTH + RY * 0.8 * math.sqrt(max(0.0, 1 - ((x - CX) / RX) ** 2)):.1f}"
        for x in range(int(left) + 6, int(right), 16)
    )
    crimps = [
        _ellipse(*_at(d), 9, 5, _tint(CRUST, 0.15), LW_DETAIL)
        for d in range(0, 360, 15)
        if not a - 4 < d < b + 4
    ]
    top = f"M{CX:g},{CY:g} L{bx:.1f},{by:.1f} A{RX:g},{RY:g} 0 1 1 {ax:.1f},{ay:.1f} Z"
    vents = " ".join(
        f"M{x - 12:g},{y:g} Q{x:g},{y - 6:g} {x + 12:g},{y:g}"
        for x, y in ((CX - 60, CY - 24), (CX, CY - 36), (CX + 60, CY - 24))
    )
    return [
        f'<ellipse class="ground" cx="{CX:g}" cy="{CY + DEPTH + 30:g}" rx="{RX + 18:g}" ry="14" fill="#000000" fill-opacity=".14"/>',
        _path(dish, FOIL, extra=' class="dish"'),
        *_face((ax, ay), paint, 0.25),
        *_face((bx, by), paint, 0.0),
        _path(front, FOIL),
        f'<path d="{flutes}" fill="none" stroke="{_shade(FOIL, 0.3)}" stroke-width="1.2"/>',
        _path(top, CRUST, extra=' class="crust"'),
        *crimps,
        f'<path d="{vents}" fill="none" stroke="{paint}" stroke-width="7" stroke-linecap="round"/>',
        f'<path d="{vents}" fill="none" stroke="{INK}" stroke-width="1.2" stroke-linecap="round"/>',
        f'<path class="gloss" d="M{CX - 96:g},{CY - 24:g} Q{CX - 40:g},{CY - 46:g} {CX + 30:g},{CY - 42:g}" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" stroke-opacity=".45"/>',
        *_panel(CX - 84, CY + DEPTH + 40, 168, 48, label or "Pie", 30),
    ]


register({"pie": pie})
