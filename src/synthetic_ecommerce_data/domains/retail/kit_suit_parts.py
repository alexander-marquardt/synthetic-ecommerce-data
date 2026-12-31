"""What the pieces of a suit share: where a piece lies, suiting cloths, buttons and smooth cuts
(gen#1204).

A piece is drawn in centimeters: 0 is its center line and the top of its neck or waist, so its
length, its shoulders and its legs keep the proportions of the garment as made. A :class:`Lay`
puts those centimeters on the sheet. Every outline is in the kit's ink, which a house style redraws
in its brand's own hand (gen#849).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from collections.abc import Iterable
from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail.kit import INK, _highlight, _line, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim

Point = tuple[float, float]
#: The outline of a piece, and of the parts sewn on it.
EDGE, SEWN = 2.6, 1.8


class Lay(NamedTuple):
    """Where a piece lies: its center line at ``x``, its top at ``y``, ``k`` sheet units to a
    centimeter."""

    x: float
    y: float
    k: float

    def at(self, u: float, v: float) -> Point:
        return self.x + u * self.k, self.y + v * self.k

    def d(self, path: str, flip: bool = False) -> str:
        """``path``, absolute commands with ``u,v`` pairs in centimeters, on the sheet; ``flip``
        puts it on the piece's other side."""
        out = []
        for tok in path.split():
            letter = tok[0] if tok[0].isalpha() else ""
            if "," in tok:
                u, v = (float(n) for n in tok[len(letter) :].split(","))
                x, y = self.at(-u if flip else u, v)
                out.append(f"{letter}{x:.1f},{y:.1f}")
            else:
                out.append(tok)
        return " ".join(out)

    def both(self, path: str) -> tuple[str, str]:
        return self.d(path), self.d(path, flip=True)

    def poly(self, points: Iterable[Point], close: bool = True) -> str:
        """The outline through ``points``."""
        on = [self.at(*p) for p in points]
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in on) + (" Z" if close else "")


def fit_in(box: tuple[float, float, float, float], pieces: Iterable[Iterable[Point]]) -> Lay:
    """The lay that draws ``pieces`` as large as ``box`` holds them, in its middle."""
    points = [p for piece in pieces for p in piece]
    us, vs = [p[0] for p in points], [p[1] for p in points]
    k = min((box[2] - box[0]) / (max(us) - min(us)), (box[3] - box[1]) / (max(vs) - min(vs)))
    return Lay(
        (box[0] + box[2]) / 2 - k * (min(us) + max(us)) / 2,
        (box[1] + box[3]) / 2 - k * (min(vs) + max(vs)) / 2,
        k,
    )


def curve(knots: tuple[Point, ...], v: float) -> float:
    """The edge through ``knots``, each ``(height, distance from the center line)``, at ``v``: a
    smooth cut with no corner at a knot."""
    i = max(0, min(len(knots) - 2, sum(v > h for h, _ in knots) - 1))
    slope = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(knots, knots[1:], strict=False)]
    lean = [slope[0], *[(a + b) / 2 for a, b in zip(slope, slope[1:], strict=False)], slope[-1]]
    (v0, u0), (v1, u1) = knots[i], knots[i + 1]
    h = v1 - v0
    t = (v - v0) / h
    return (
        u0 * (2 * t**3 - 3 * t**2 + 1)
        + h * lean[i] * (t**3 - 2 * t**2 + t)
        + u1 * (3 * t**2 - 2 * t**3)
        + h * lean[i + 1] * (t**3 - t**2)
    )


def steps(top: float, end: float, n: int = 14) -> list[float]:
    return [top + (end - top) * i / n for i in range(n + 1)]


# --------------------------------------------------------------------------
# Cloth
# --------------------------------------------------------------------------


def is_dark(color: str) -> bool:
    return sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) < 300


def seam(color: str, t: float = 0.42) -> str:
    """The color a seam shows in on cloth of ``color``: darker, or lighter on a dark cloth."""
    return _tint(color, t * 0.85) if is_dark(color) else _shade(color, t)


class Cloth(NamedTuple):
    """How a cloth looks: the edge of its weave's repeat, the strokes in it as (path, width, tone,
    opacity), and how far it shines."""

    edge: int
    strokes: tuple[tuple[str, float, str, float], ...]
    shine: float = 0.0


#: The cloths a suit or its accessories are sold in. ``worsted`` is any smooth suiting.
CLOTHS = {
    "worsted": Cloth(4, (("M-1,5 L5,-1", 0.7, "dark", 0.14),)),
    "twill": Cloth(6, (("M-1,7 L7,-1", 1.3, "dark", 0.2), ("M1,8 L8,1", 0.8, "light", 0.2))),
    "herringbone": Cloth(12, (("M0,3 L6,0 M0,6 L6,3 M0,9 L6,6 M0,12 L6,9 M6,0 L12,3 M6,3 L12,6 M6,6 L12,9 M6,9 L12,12", 1.0, "dark", 0.32), ("M0,4.5 L6,1.5 M0,10.5 L6,7.5 M6,1.5 L12,4.5 M6,7.5 L12,10.5", 0.8, "light", 0.28))),
    "birdseye": Cloth(6, (("M1.5,1.5 h.1 M4.5,4.5 h.1", 1.9, "light", 0.4), ("M4.5,1.5 h.1 M1.5,4.5 h.1", 1.5, "dark", 0.26))),
    "tonic": Cloth(4, (("M1,0 L1,4", 0.8, "light", 0.24), ("M3,0 L3,4", 0.8, "dark", 0.2)), 0.16),
    "flannel": Cloth(14, (("M2,3 L5,5 M8,11 L12,9 M9,2 L10,5", 1.1, "dark", 0.18), ("M3,9 L5,12 M11,5 L13,3 M6,7 L8,6", 1.1, "light", 0.22))),
    "tweed": Cloth(16, (("M2,3 L4,5 M9,12 L12,10 M12,3 L13,6 M5,14 L7,13", 1.7, "dark", 0.4), ("M6,8 L8,6 M1,11 L3,12 M13,14 L15,13 M8,2 L10,3", 1.7, "light", 0.46), ("M-1,9 L9,-1 M7,17 L17,7", 0.8, "dark", 0.2))),
    "linen": Cloth(29, (("M1,4 L9,4 M12,9 L22,9 M4,17 L11,17 M17,22 L27,22 M7,6 L7,13 M14,12 L14,20 M24,2 L24,11 M20,24 L20,28", 0.8, "dark", 0.17), ("M15,3 L22,3 M2,11 L10,11 M17,15 L27,15 M3,25 L13,25 M3,14 L3,22 M11,20 L11,28 M18,5 L18,12 M26,17 L26,27", 0.8, "light", 0.2))),
    "crepe": Cloth(7, (("M1,2 L2,3 M5,5 L4,6 M5,1 L6,1.6", 1.0, "dark", 0.22), ("M3,4 L3.8,3 M1,6 L1.6,5.4", 1.0, "light", 0.26))),
    "basket": Cloth(8, (("M0,1 h4 M0,3 h4 M5,4 v4 M7,4 v4", 0.9, "dark", 0.26), ("M5,0 v4 M7,0 v4 M0,5 h4 M0,7 h4", 0.9, "light", 0.26))),
    "barathea": Cloth(5, (("M0,1 h2.5 M2.5,3.5 h2.5", 0.9, "light", 0.22), ("M0,2.4 h2.5 M2.5,4.8 h2.5", 0.7, "dark", 0.24))),
    "mohair": Cloth(4, (("M-1,5 L5,-1", 0.6, "light", 0.2),), 0.14),
    "cotton": Cloth(4, (("M0,2 h4 M2,0 v4", 0.5, "dark", 0.16),)),
    "velvet": Cloth(5, (("M1,1 v1.4 M3.5,3.4 v1.4", 0.9, "dark", 0.2),), 0.3),
    "satin": Cloth(5, (("M0,2.5 h5", 0.4, "light", 0.16),), 0.36),
    "silk": Cloth(5, (("M-1,6 L6,-1", 0.9, "light", 0.2),), 0.26),
    "knit": Cloth(10, (("M1,1 L5,6 L9,1", 1.9, "dark", 0.3), ("M1,4.5 L5,9.5 L9,4.5", 1.3, "light", 0.4))),
}  # fmt: skip


def defs(*cloths: str) -> str:
    """The weaves of ``cloths`` and the lights :func:`piece` lays on them."""
    ink = {"dark": "#000000", "light": "#ffffff"}
    out = []
    for name in dict.fromkeys(cloths):
        edge, strokes, shine = CLOTHS[name]
        drawn = "".join(
            f'<path d="{d}" fill="none" stroke="{ink[tone]}" stroke-width="{w}" stroke-opacity="{o}"/>'
            for d, w, tone, o in strokes
        )
        out.append(
            f'<pattern id="suit-{name}" width="{edge}" height="{edge}" patternUnits="userSpaceOnUse">{drawn}</pattern>'
            f'<linearGradient id="lit-{name}" x1="0" y1="0" x2="1" y2="0.6">'
            f'<stop offset="0" stop-color="#ffffff" stop-opacity="{0.24 + shine:g}"/>'
            '<stop offset=".5" stop-color="#ffffff" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#000000" stop-opacity="{0.24 + shine * 0.5:g}"/></linearGradient>'
            f'<linearGradient id="arm-{name}" x1="0" y1="0" x2="1" y2="0.14">'
            '<stop offset="0" stop-color="#000000" stop-opacity=".14"/>'
            f'<stop offset=".32" stop-color="#ffffff" stop-opacity="{0.22 + shine:g}"/>'
            '<stop offset=".58" stop-color="#ffffff" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#000000" stop-opacity=".3"/></linearGradient>'
        )
    return "<defs>" + "".join(out) + "</defs>"


def piece(
    d: str, paint: str, base: str, cloth: str, round_: bool = False, width: float = EDGE
) -> list[str]:
    """One piece of cloth: ``d`` in ``paint``, its weave, and the light on it, as on a flat piece
    or a ``round_`` one. Dark cloth hides its ink outline, so a fine light line runs along it."""
    lit = "arm" if round_ else "lit"
    out = [
        _path(d, paint, width),
        f'<path d="{d}" fill="url(#suit-{cloth})"/>',
        f'<path d="{d}" fill="url(#{lit}-{cloth})"/>',
    ]
    if is_dark(base):
        out.append(_line(d, 0.9, "", seam(base, 0.5)))
    return out


def shade_under(lay: Lay, path: str, flip: bool = False, drop: float = 0.9, t: float = 0.2) -> str:
    """The shade a part throws on the cloth under it, ``drop`` centimeters lower."""
    return _dim(lay._replace(x=lay.x + 0.3 * lay.k, y=lay.y + drop * lay.k).d(path, flip), t)


def sheen(d: str, width: float, opacity: float) -> str:
    """A soft streak of light: a wide one with a brighter one inside it."""
    return _highlight(d, width, opacity) + _highlight(d, width * 0.4, opacity)


def group(cls: str, *parts: str) -> str:
    return f'<g class="{cls}">' + "".join(parts) + "</g>"


def trim(part: str, d: str, paint: str) -> str:
    """The outline a named ``part`` is colored on (``details.overlay``)."""
    return _path(d, paint, 1.4, f' class="part-{part}"')


# --------------------------------------------------------------------------
# Sewn parts
# --------------------------------------------------------------------------


def horn(color: str) -> str:
    """The color of the horn buttons sewn on cloth of ``color``: they stand out from it."""
    return _tint(color, 0.34) if is_dark(color) else _shade(color, 0.55)


def button(lay: Lay, u: float, v: float, r: float, color: str, cls: str = "button") -> str:
    """A sewn button: its shade, a dished disk, four holes with the thread in them, and a glint."""
    (x, y), r = lay.at(u, v), r * lay.k
    holes = " ".join(
        f"M{x + dx * r * 0.3:.1f},{y + dy * r * 0.3:.1f} h.1" for dx in (-1, 1) for dy in (-1, 1)
    )
    a = math.radians(-60)
    return (
        f'<circle cx="{x + r * 0.15:.1f}" cy="{y + r * 0.35:.1f}" r="{r * 1.08:.1f}" fill="#000000" fill-opacity=".28"/>'
        f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" stroke="{INK}" stroke-width="1.1"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.68:.1f}" fill="none" stroke="#000000" stroke-opacity=".34" stroke-width="{r * 0.14:.1f}"/>'
        + _line(holes, max(r * 0.24, 0.8), "", _shade(color, 0.62))
        + _highlight(f"M{x - r * 0.8:.1f},{y:.1f} Q{x - r * 0.7:.1f},{y - r * 0.7:.1f} {x + r * 0.7 * math.cos(a):.1f},{y + r * 0.85 * math.sin(a):.1f}", max(r * 0.2, 0.7), 0.75)
    )  # fmt: skip


def label(lay: Lay, u: float, v: float, w: float = 6.0) -> str:
    """The maker's woven label, sewn in the lining, with no name on it."""
    h = w * 0.42
    d = lay.d(f"M{u - w / 2},{v} L{u + w / 2},{v} L{u + w / 2},{v + h} L{u - w / 2},{v + h} Z")
    inner = lay.d(f"M{u - w * 0.3},{v + h / 2} L{u + w * 0.3},{v + h / 2}")
    return _path(d, "#f1ede2", 1.0) + _line(inner, 1.0, "", "#b9a77c")
