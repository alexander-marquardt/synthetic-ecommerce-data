"""The cloth a school garment is drawn in: its lay on the sheet, its weaves, lights, seams and
buttons (gen#1204). :mod:`kit_textured_school` and :mod:`kit_school_skirts` draw with it."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)

Point = tuple[float, float]

#: The outline of a garment's pieces, and of a part sewn on one.
OUTLINE, SEWN = 2.8, 2.0
GOLD = "#d6b56a"
STEEL = "#c3c8ce"
LABEL = "#f6f3ea"


class Lay(NamedTuple):
    """Where a garment's units lie on the sheet: its center line at ``x``, its top at ``y``, ``k``
    sheet units to one of its own."""

    k: float
    y: float
    x: float = 200

    def xy(self, u: float, v: float) -> Point:
        return self.x + u * self.k, self.y + v * self.k

    def d(self, path: str, flip: bool = False) -> str:
        """``path``, absolute commands with ``u,v`` pairs, on the sheet; ``flip`` on the
        garment's other side."""
        out = []
        for tok in path.split():
            letter = tok[0] if tok[0].isalpha() else ""
            if "," in tok:
                u, v = (float(n) for n in tok[len(letter) :].split(","))
                x, y = self.xy(-u if flip else u, v)
                out.append(f"{letter}{x:.1f},{y:.1f}")
            else:
                out.append(tok)
        return " ".join(out)

    def both(self, path: str) -> tuple[str, str]:
        return self.d(path), self.d(path, True)


#: A mirrored piece on the garment's right side, then on its left (``Lay.d``'s ``flip``).
SIDES = (True, False)

# --------------------------------------------------------------------------
# Cloth
# --------------------------------------------------------------------------


def _is_dark(color: str) -> bool:
    return sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) < 270


def _seam(color: str, t: float = 0.42) -> str:
    """The color a seam shows in on ``color``: lighter on a dark cloth, else darker."""
    return _tint(color, t * 0.75) if _is_dark(color) else _shade(color, t)


#: cloth -> the edge of its repeat, and the strokes in it as (path, width, color, opacity).
_WEAVES = {
    "twill": (5, (("M-1,6 L6,-1", 0.9, "#000000", 0.16), ("M-1,3.5 L3.5,-1 M1.5,6 L6,1.5", 0.6, "#ffffff", 0.14))),
    "pique": (7, (("M3.5,.8 L6,3.5 L3.5,6.2 L1,3.5 Z", 0.8, "#000000", 0.17), ("M1.6,3 L3.4,1.4", 0.8, "#ffffff", 0.4))),
    "poplin": (4, (("M0,2 L4,2 M2,0 L2,4", 0.5, "#000000", 0.08),)),
    "flannel": (11, (("M2,3 L5,4 M7,8 L10,7 M8,2 L9,4", 0.9, "#000000", 0.16), ("M3,8 L5,10 M9,5 L11,4", 0.9, "#ffffff", 0.16))),
    "jersey": (6, (("M1,1 L3,4 L5,1 M1,5.5 L1,6", 0.7, "#000000", 0.13),)),
    "knit": (6, (("M0,0 Q1.5,3 0,6 M3,0 Q4.5,3 3,6", 0.8, "#000000", 0.15), ("M1.8,0 Q3,3 1.8,6", 0.7, "#ffffff", 0.2))),
}  # fmt: skip


def _light(gid: str, lit: float, dark: float, across: bool = False) -> str:
    """A light at the upper left and a shade at the lower right, or ``across`` a round part."""
    start = ("#000000", dark * 0.45) if across else ("#ffffff", lit)
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="{0.1 if across else 0.65}">'
        f'<stop offset="0" stop-color="{start[0]}" stop-opacity="{start[1]:.3g}"/>'
        f'<stop offset=".28" stop-color="#ffffff" stop-opacity="{lit if across else lit * 0.5:.3g}"/>'
        '<stop offset=".54" stop-color="#ffffff" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:.3g}"/></linearGradient>'
    )


def _defs(*weaves: str) -> str:
    """The lights and the ``weaves`` a garment is painted with."""
    out = [_light("school-light", 0.32, 0.24), _light("school-round", 0.26, 0.3, True)]
    for kind in weaves:
        edge, strokes = _WEAVES[kind]
        drawn = "".join(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-opacity="{o}"/>'
            for d, w, color, o in strokes
        )
        out.append(
            f'<pattern id="school-{kind}" width="{edge}" height="{edge}" '
            f'patternUnits="userSpaceOnUse">{drawn}</pattern>'
        )
    return f"<defs>{''.join(out)}</defs>"


def _cloth(
    d: str, paint: str, weave: str, light: str = "light", cls: str = "", width: float = OUTLINE
) -> str:
    """One piece of a garment, in its paint and weave, under a light."""
    out = [_path(d, paint, width, f' class="{cls}"' if cls else "")]
    out += [f'<path d="{d}" fill="url(#school-{name})"/>' for name in (weave, light)]
    if paint.startswith("#") and _is_dark(paint):
        out.append(_line(d, 1.1, "", _seam(paint)))
    return "".join(out)


def _stitch(d: str, color: str, width: float = 1.2) -> str:
    return _line(d, width, ' stroke-dasharray="4 3"', _seam(color))


def _g(cls: str, *parts: str) -> str:
    return f'<g class="{cls}">{"".join(parts)}</g>'


def _ground(foot: float, x: float = 200, rx: float = 120) -> str:
    return ground_shadow.ellipse(x, foot, rx, 9)


def _button(x: float, y: float, r: float, color: str, cls: str = "button") -> str:
    """A sewn button with its four holes and a glint."""
    holes = " ".join(
        f"M{x + i * r * 0.3:.1f},{y + j * r * 0.3:.1f} h.1" for i in (-1, 1) for j in (-1, 1)
    )
    return _g(
        cls,
        f'<circle cx="{x + 0.8:.1f}" cy="{y + 1.6:.1f}" r="{r * 1.08:.1f}" fill="#000000" fill-opacity=".22"/>',
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" stroke="{INK}" stroke-width="1.2"/>',
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.68:.1f}" fill="none" stroke="#000000" stroke-opacity=".3" stroke-width=".9"/>',
        _line(holes, 1.3, "", _shade(color, 0.6)),
        _highlight(
            f"M{x - r * 0.7:.1f},{y:.1f} Q{x - r * 0.5:.1f},{y - r * 0.6:.1f} {x:.1f},{y - r * 0.7:.1f}",
            1.3,
            0.8,
        ),
    )


def _tag(lay: Lay, v: float, w: float = 13) -> str:
    """The woven size label sewn in the back of the neck or waist, with no size on it."""
    return _path(lay.d(f"M{-w},{v} L{w},{v} L{w},{v + 11} L{-w},{v + 11} Z"), LABEL, 1) + _line(
        lay.d(f"M{-w + 4},{v + 4} L{w - 4},{v + 4} M{-w + 4},{v + 7} L{w - 8},{v + 7}"), 0.9
    )
