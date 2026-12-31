"""The pasta shapes seen through a pasta box's window, and the long pasta beside it (gen#1195).

A shape is drawn about the origin, about 50 units from its middle to its edge.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from collections.abc import Callable
from itertools import pairwise

from synthetic_ecommerce_data.domains.retail.kit import _line, _mix, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_chocolate import _disc
from synthetic_ecommerce_data.domains.retail.kit_foodbox_parts import crowd, lit, poly, seeded

DURUM, INKED = "#ecc25a", "#3c3a42"


def _lines(d: str, color: str, width: float = 1.8) -> str:
    return _line(d, width, ' stroke-opacity=".6"', _shade(color, 0.35))


def penne(color: str) -> list[str]:
    """A ridged tube cut on the slant at both ends."""
    tube = "M-36,-18 L52,-18 Q48,2 32,18 L-52,18 Q-52,-4 -36,-18 Z"
    mouth = "M52,-18 Q48,2 32,18 Q26,-2 52,-18 Z"
    ridges = "M-42,-10 L40,-10 M-46,-2 L32,-2 M-49,6 L29,6 M-51,12 L30,12"
    return [*lit(tube, color, _lines(ridges, color)), _path(mouth, _shade(color, 0.45), 1.2, stroke=_shade(color, 0.55))]


def rigatoni(color: str) -> list[str]:
    """A wide ridged tube cut square."""
    tube = "M-40,-26 L40,-26 A11,26 0 0 1 40,26 L-40,26 A11,26 0 0 1 -40,-26 Z"
    ridges = " ".join(f"M-46,{y} L34,{y}" for y in (-18, -10, -2, 6, 14, 21))
    return [
        *lit(tube, color, _lines(ridges, color)),
        _path(_disc(40, 0, 11, 26), _tint(color, 0.3), 1.4, stroke=_shade(color, 0.5)),
        _path(_disc(41, 0, 7, 19), _shade(color, 0.5), 1, stroke=_shade(color, 0.6)),
    ]


def fusilli(color: str) -> list[str]:
    """A corkscrew, a groove winding between each two of its blades."""
    pitch, h = 22.0, 20.0
    tops = [-50 + pitch * (i + 0.5) for i in range(5)]
    feet = [-50 + pitch * i for i in range(5)]
    over = " ".join(f"Q{(a + b) / 2:.1f},{-h * 1.8:.1f} {b:.1f},{-h * 0.6:.1f}" for a, b in pairwise(tops))
    under = " ".join(f"Q{(a + b) / 2:.1f},{h * 1.8:.1f} {b:.1f},{h * 0.6:.1f}" for a, b in pairwise(feet[::-1]))
    twist = f"M{feet[0]:.1f},{h * 0.6:.1f} L{tops[0]:.1f},{-h * 0.6:.1f} {over} L{feet[-1] + 4:.1f},{h * 0.6:.1f} {under} Z"
    groove = " ".join(
        f"M{f:.1f},{h * 0.65:.1f} C{f + pitch * 0.6:.1f},{h * 0.5:.1f} {t - pitch * 0.6:.1f},{-h * 0.5:.1f} {t:.1f},{-h * 0.65:.1f}"
        for f, t in ((foot, foot + pitch / 2) for foot in feet[1:])
    )
    return lit(twist, color, _line(groove, 5, "", _shade(color, 0.38)), _line(groove, 2.4, ' stroke-opacity=".7" transform="translate(5 0)"', "#ffffff"))


def farfalle(color: str) -> list[str]:
    """A bow tie: two pinked wings pinched to a pleat."""
    teeth = " ".join(f"L{52 if i % 2 else 45},{-32 + i * 7.1:.1f}" for i in range(1, 9))
    back = " ".join(f"L{-52 if i % 2 else -45},{32 - i * 7.1:.1f}" for i in range(1, 9))
    d = f"M0,-13 Q22,-20 45,-32 {teeth} L45,32 Q22,20 0,13 Q-22,20 -45,32 {back} L-45,-32 Q-22,-20 0,-13 Z"
    pleat = "M-14,-9 Q0,-1 14,-9 M-14,9 Q0,1 14,9 M-22,-14 Q-6,-2 -24,0 M22,-14 Q6,-2 24,0"
    return lit(d, color, _path("M-13,-14 Q0,-5 13,-14 L13,14 Q0,5 -13,14 Z", _shade(color, 0.14), 0, "", "none"), _lines(pleat, color, 2.6))


def conchiglie(color: str) -> list[str]:
    """A ridged shell with its long mouth open."""
    d = "M-48,8 C-50,-26 -20,-36 0,-36 C20,-36 50,-26 48,8 C36,30 -36,30 -48,8 Z"
    ribs = "M-34,14 C-38,-12 -26,-28 -18,-32 M-18,16 C-22,-12 -14,-30 -8,-35 M0,18 L0,-36 M18,16 C22,-12 14,-30 8,-35 M34,14 C38,-12 26,-28 18,-32"
    mouth = "M-44,9 C-24,-1 24,-1 44,9 C26,20 -26,20 -44,9 Z"
    return [*lit(d, color, _lines(ribs, color, 2.4)), _path(mouth, _shade(color, 0.48), 1.4, stroke=_shade(color, 0.55)), _line("M-44,9 C-24,-1 24,-1 44,9", 3, "", _tint(color, 0.35))]


#: Each short shape: its drawing and its size in the window.
SHORT: dict[str, tuple[Callable[[str], list[str]], float]] = {
    "penne": (penne, 0.5),
    "fusilli": (fusilli, 0.52),
    "rigatoni": (rigatoni, 0.5),
    "farfalle": (farfalle, 0.5),
    "conchiglie": (conchiglie, 0.5),
}
#: Each long shape: the width of one strand.
LONG = {"spaghetti": 3.4, "linguine": 6.4, "shoe string": 5.0}


def heap(kind: str, color: str, x: float, y: float, w: float, h: float) -> list[str]:
    """A window ``w`` by ``h`` at (x, y) full of a short shape."""
    piece, size = SHORT[kind]
    rng = seeded("window", kind, color)
    dx, dy = 84 * size, 46 * size
    places = []
    row, at = 0, y
    while at < y + h + dy * 0.6:
        along = x + (dx / 2 if row % 2 else 0)
        while along < x + w + dx * 0.4:
            places.append((along + rng.uniform(-5, 5), at + rng.uniform(-3, 3), size, rng.uniform(-60, 60)))
            along += dx
        at += dy
        row += 1
    tones = [_mix(color, "#8a4a10", t) for t in (0, 0.05, 0.1)]
    return crowd("pasta", [piece(tone) for tone in tones], places)


def strands(kind: str, color: str, x0: float, x1: float, y0: float, y1: float, seed: str = "") -> list[str]:
    """Long pasta lying from ``x0`` to ``x1``, heaped between the rows ``y0`` and ``y1``: the
    strands do not quite line up, so their cut ends show."""
    thick = LONG[kind]
    rng = seeded("strands", kind, seed)
    n = round((y1 - y0) / (thick * 0.86))
    rows: list[list[str]] = [[], [], []]
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        a, b, lean = x0 + rng.uniform(0, 12), x1 - rng.uniform(0, 12), rng.uniform(-3, 3)
        rows[i % 3].append(f"M{a:.1f},{y:.1f} Q{(a + b) / 2:.1f},{y + rng.uniform(-2, 2):.1f} {b:.1f},{y + lean:.1f}")
    ground = poly((x0 + 12, y0), (x1 - 12, y0), (x1 - 12, y1), (x0 + 12, y1))
    out = [_path(ground, _shade(color, 0.42), 1, stroke=_shade(color, 0.48))]
    for t, strand in enumerate(rows):
        d, tone = " ".join(strand), _mix(color, "#8a4a10", 0.06 * t)
        out += [
            _line(d, thick + 1.4, "", _shade(color, 0.48)),
            _line(d, thick, "", tone),
            _line(d, thick * 0.28, f' stroke-opacity=".6" transform="translate(0 {-thick * 0.2:.1f})"', "#ffffff"),
        ]
    return out
