"""The parts of a picture on a wall: a painted canvas, its frame and its shadow (gen#1546).

``kit_decor_pieces.wall_art`` drew flat shapes with an ink outline. The pieces here draw what the
buyer sees hanging: :func:`wall_shadow` is the soft shadow the picture throws on the wall, down
and to the right of the light (:data:`.ground_shadow.LIGHT`); :func:`canvas_sides` the painted
canvas wrapped round its stretcher; :func:`frame` four mitred lengths, the two that face the light
lit; :func:`ground` the record's color laid on with a broad brush; :func:`subject` the picture, in
strokes of paint; and :func:`surface` the canvas weave and the light over all of it.
:data:`DEFS` holds the gradient :func:`surface` paints with, so a drawing that uses it starts
with it.

The ground stays the record's own color: the brush marks, the weave and the light are thin washes
over it. Brush marks are laid out by the panel's place, so a picture always draws the same way.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
import random

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import (
    BOOKS,
    METAL,
    _dim,
    _lit,
    _quad,
    _rect,
)

#: The light across a picture: from the upper left, falling off to the lower right.
DEFS = (
    '<defs><linearGradient id="art-light" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".26"/>'
    '<stop offset=".4" stop-color="#ffffff" stop-opacity=".04"/>'
    '<stop offset=".65" stop-color="#000000" stop-opacity=".02"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".18"/></linearGradient></defs>'
)
#: How deep a canvas's painted side shows.
DEPTH = 9.0
#: Sheet units between two threads of the canvas.
THREAD = 5.0


def wall_shadow(x: float, y: float, w: float, h: float) -> list[str]:
    """The soft shadow on the wall: three thin layers, each a little smaller than the last."""
    return [
        f'<rect class="wall-shadow" x="{x + 9 + s:.1f}" y="{y + 11 + s:.1f}" width="{w + 7 - 2 * s:.1f}" height="{h + 9 - 2 * s:.1f}" rx="{8 - s:g}" fill="#000000" fill-opacity=".08"/>'
        for s in (0, 2.5, 5)
    ]


def hanger(mid: float, top: float, half: float) -> list[str]:
    """The wire the picture hangs by, over a nail that catches the light."""
    peak = top - 26
    return [
        _line(f"M{mid - half:.1f},{top + 10:.1f} L{mid:.1f},{peak:.1f} L{mid + half:.1f},{top + 10:.1f}", 1.4),
        f'<circle cx="{mid:.1f}" cy="{peak:.1f}" r="4" fill="{METAL}"/>',
        f'<circle cx="{mid - 1.2:.1f}" cy="{peak - 1.2:.1f}" r="1.3" fill="#ffffff" fill-opacity=".8"/>',
    ]  # fmt: skip


def canvas_sides(x: float, y: float, w: float, h: float, base: str) -> list[str]:
    """The canvas's right side and underside, turned from the light."""
    d = DEPTH
    return [
        _path(_quad((x + w, y), (x + w + d, y + d), (x + w + d, y + h + d), (x + w, y + h)), _shade(base, 0.24), LW_DETAIL),
        _path(_quad((x, y + h), (x + w, y + h), (x + w + d, y + h + d), (x + d, y + h + d)), _shade(base, 0.36), LW_DETAIL),
    ]  # fmt: skip


def frame(x: float, y: float, w: float, h: float, band: float) -> list[str]:
    """A dark moulding ``band`` wide (``class="frame"``): its top and left lit, the others shaded."""
    x1, y1, b = x + w, y + h, band
    return [
        _rect(x, y, w, h, METAL, LW_DETAIL, rx=1.5, cls="frame"),
        _lit(_quad((x, y), (x1, y), (x1 - b, y + b), (x + b, y + b)), 0.34),
        _lit(_quad((x, y), (x + b, y + b), (x + b, y1 - b), (x, y1)), 0.2),
        _dim(_quad((x1, y), (x1, y1), (x1 - b, y1 - b), (x1 - b, y + b)), 0.22),
        _dim(_quad((x, y1), (x + b, y1 - b), (x1 - b, y1 - b), (x1, y1)), 0.36),
        _highlight(f"M{x + 2:.1f},{y1 - 3:.1f} L{x + 2:.1f},{y + 2:.1f} L{x1 - 3:.1f},{y + 2:.1f}", 1.2, 0.65),
    ]  # fmt: skip


def inset_shadow(x: float, y: float, w: float, h: float, depth: float) -> str:
    """The shade a raised edge throws on what lies inside it, along its top and left."""
    d = depth
    return _dim(_quad((x, y), (x + w, y), (x + w, y + d), (x + d, y + d), (x + d, y + h), (x, y + h)), 0.2)  # fmt: skip


def _stroke(d: str, width: float, color: str, opacity: float) -> str:
    """One mark of a loaded brush."""
    return _line(d, round(width, 1), f' stroke-opacity="{opacity:g}"', color)


def ground(x: float, y: float, w: float, h: float, base: str, i: int) -> list[str]:
    """Broad brush marks (``class="brush"``) over the ground, in shades and tints of its color."""
    rng = random.Random(f"ground:{i}")
    out = []
    for color, opacity in ((_tint(base, 0.4), 0.3), (_shade(base, 0.35), 0.16)):
        marks = []
        for k in range(7):
            my = y + h * (k + rng.uniform(0.3, 0.7)) / 7
            x0 = x + w * rng.uniform(0.05, 0.4)
            x1 = x0 + (x + w * 0.95 - x0) * rng.uniform(0.5, 1)
            marks.append(f"M{x0:.1f},{my:.1f} Q{(x0 + x1) / 2:.1f},{my + rng.uniform(-6, 6):.1f} {x1:.1f},{my + rng.uniform(-3, 3):.1f}")  # fmt: skip
        out.append(_line(" ".join(marks), 7, f' class="brush" stroke-opacity="{opacity:g}"', color))
    return out


def surface(x: float, y: float, w: float, h: float) -> list[str]:
    """The canvas's threads (``class="weave"``) and the light over the whole picture."""
    across = " ".join(
        f"M{x + 1:.1f},{y + THREAD * k:.1f} L{x + w - 1:.1f},{y + THREAD * k:.1f}"
        for k in range(1, math.ceil(h / THREAD))
    )
    down = " ".join(
        f"M{x + THREAD * k:.1f},{y + 1:.1f} L{x + THREAD * k:.1f},{y + h - 1:.1f}"
        for k in range(1, math.ceil(w / THREAD))
    )
    return [
        _line(across, 0.8, ' class="weave" stroke-opacity=".13"', "#000000"),
        _line(down, 0.8, ' class="weave" stroke-opacity=".2"', "#ffffff"),
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="url(#art-light)"/>',
        _highlight(f"M{x + 2:.1f},{y + h - 3:.1f} L{x + 2:.1f},{y + 2:.1f} L{x + w - 3:.1f},{y + 2:.1f}", 1.6, 0.5),
    ]  # fmt: skip


def _daub(cx: float, cy: float, rx: float, ry: float, color: str) -> list[str]:
    """A round of thick paint: its shadow on the canvas, the paint, the marks of the brush that
    laid it, shaded below and lit above."""
    out = [
        _dim(
            f"M{cx + 2 - rx:.1f},{cy + 3:.1f} A{rx:.1f},{ry:.1f} 0 1 1 {cx + 2 + rx:.1f},{cy + 3:.1f} A{rx:.1f},{ry:.1f} 0 1 1 {cx + 2 - rx:.1f},{cy + 3:.1f} Z",
            0.2,
        ),
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{color}"/>',
    ]
    thick = min(rx, ry) * 0.17
    for t in (-0.7, -0.42, -0.14, 0.14, 0.42, 0.7):
        half = max(0.5, rx * math.sqrt(1 - t * t) * 0.94 - thick / 2)
        y = cy + ry * t
        tone = _shade(color, 0.1 + 0.2 * t) if t > 0 else _tint(color, 0.12 - 0.35 * t)
        out.append(_stroke(f"M{cx - half:.1f},{y:.1f} Q{cx:.1f},{y - ry * 0.12:.1f} {cx + half:.1f},{y:.1f}", thick, tone, 0.6))  # fmt: skip
    out.append(_highlight(f"M{cx - rx * 0.72:.1f},{cy - ry * 0.45:.1f} Q{cx - rx * 0.45:.1f},{cy - ry * 0.88:.1f} {cx:.1f},{cy - ry * 0.87:.1f}", min(3.0, ry * 0.12), 0.55))  # fmt: skip
    return out


def _sweep(d: str, width: float, color: str) -> list[str]:
    """One long stroke of the brush, a lighter bristle mark along it."""
    return [_stroke(d, width, color, 1), _stroke(d, width * 0.3, _tint(color, 0.45), 0.7)]


def _block(pts: list[tuple[float, float]], lit: list[tuple[float, float]], color: str) -> list[str]:
    """A straight-edged block of paint: its shadow on the canvas, the paint, its ``lit`` half and
    a gloss along its first edge."""
    (ax, ay), (bx, by) = pts[:2]
    return [
        _dim(_quad(*((px + 2, py + 3) for px, py in pts)), 0.2),
        f'<path d="{_quad(*pts)}" fill="{color}"/>',
        _lit(_quad(*lit), 0.16),
        _highlight(f"M{ax:.1f},{ay:.1f} L{bx:.1f},{by:.1f}", 1.6, 0.5),
    ]


def _leaf(x: float, y: float, length: float, angle: float, color: str) -> list[str]:
    """A pointed leaf growing from ``(x, y)`` at ``angle`` degrees, one half lit, with its rib."""
    ux, uy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    half = length * 0.24

    def at(along: float, off: float) -> str:
        return f"{x + ux * along - uy * off:.1f},{y + uy * along + ux * off:.1f}"

    tip, mid = at(length, 0), length * 0.45
    return [
        f'<path d="M{at(0, 0)} Q{at(mid, half * 2)} {tip} Q{at(mid, -half * 2)} {at(0, 0)} Z" fill="{color}"/>',
        _lit(f"M{at(0, 0)} Q{at(mid, -half * 2)} {tip} Z", 0.22),
        _dim(f"M{at(0, 0)} Q{at(mid, half * 2)} {tip} Z", 0.1),
        _stroke(f"M{at(0, 0)} L{at(length * 0.92, 0)}", 1.2, _tint(color, 0.5), 0.8),
    ]


def _abstract(x: float, y: float, w: float, h: float, i: int) -> list[str]:
    cx = x + w / 2
    book = [BOOKS[(i + k) % len(BOOKS)] for k in range(5)]
    return [
        *_sweep(f"M{x + w * 0.1:.1f},{y + h * 0.2:.1f} Q{cx:.1f},{y + h * 0.05:.1f} {x + w * 0.9:.1f},{y + h * 0.3:.1f}", 7, book[1]),
        *_daub(x + w * 0.35, y + h * 0.4, w * 0.25, h * 0.18, book[0]),
        *_daub(x + w * 0.62, y + h * 0.58, w * 0.2, h * 0.22, book[2]),
        *_daub(x + w * 0.3, y + h * 0.75, min(w, h) * 0.08, min(w, h) * 0.08, book[4]),
        *_sweep(f"M{x + w * 0.15:.1f},{y + h * 0.9:.1f} Q{cx:.1f},{y + h * 0.7:.1f} {x + w * 0.85:.1f},{y + h * 0.88:.1f}", 5, book[3]),
    ]  # fmt: skip


def _landscape(x: float, y: float, w: float, h: float, i: int) -> list[str]:
    x1, y1, hz = x + w, y + h, y + h * 0.62
    sx, sy, sr = x + w * (0.7 - 0.2 * i), y + h * 0.28, min(w, h) * 0.1
    far, near, water = _tint(BOOKS[3], 0.4), BOOKS[3], BOOKS[1]
    lake = y + h * 0.8
    ripples = " ".join(
        f"M{x + w * a:.1f},{lake + h * b:.1f} L{x + w * c:.1f},{lake + h * b:.1f}"
        for a, b, c in (
            (0.12, 0.05, 0.34),
            (0.5, 0.07, 0.82),
            (0.25, 0.12, 0.6),
            (0.68, 0.15, 0.92),
        )
    )
    return [
        *(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr * k:.1f}" fill="{BOOKS[2]}" fill-opacity="{o:g}"/>' for k, o in ((1.9, 0.16), (1.4, 0.26))),
        *_daub(sx, sy, sr, sr, BOOKS[2]),
        f'<path d="M{x:.1f},{hz:.1f} L{x:.1f},{y + h * 0.52:.1f} Q{x + w * 0.2:.1f},{y + h * 0.4:.1f} {x + w * 0.45:.1f},{y + h * 0.55:.1f} Q{x + w * 0.75:.1f},{y + h * 0.36:.1f} {x1:.1f},{y + h * 0.5:.1f} L{x1:.1f},{y1:.1f} L{x:.1f},{y1:.1f} Z" fill="{far}"/>',
        f'<path d="M{x:.1f},{hz:.1f} Q{x + w * 0.3:.1f},{hz - h * 0.2:.1f} {x + w * 0.6:.1f},{hz:.1f} Q{x + w * 0.8:.1f},{hz - h * 0.1:.1f} {x1:.1f},{hz:.1f} L{x1:.1f},{y1:.1f} L{x:.1f},{y1:.1f} Z" fill="{near}"/>',
        _stroke(f"M{x + w * 0.04:.1f},{hz - h * 0.01:.1f} Q{x + w * 0.3:.1f},{hz - h * 0.17:.1f} {x + w * 0.55:.1f},{hz - h * 0.01:.1f}", h * 0.025, _tint(near, 0.4), 0.7),
        _stroke(f"M{x + w * 0.05:.1f},{hz + h * 0.09:.1f} Q{x + w * 0.4:.1f},{hz + h * 0.01:.1f} {x + w * 0.95:.1f},{hz + h * 0.09:.1f}", h * 0.03, _shade(near, 0.3), 0.5),
        f'<path d="M{x:.1f},{lake:.1f} Q{x + w / 2:.1f},{lake - h * 0.08:.1f} {x1:.1f},{lake:.1f} L{x1:.1f},{y1:.1f} L{x:.1f},{y1:.1f} Z" fill="{water}"/>',
        _stroke(ripples, 2.2, _tint(water, 0.6), 0.7),
        _line(f"M{x + w * 0.15:.1f},{y + h * 0.18:.1f} Q{x + w * 0.18:.1f},{y + h * 0.14:.1f} {x + w * 0.2:.1f},{y + h * 0.18:.1f} Q{x + w * 0.22:.1f},{y + h * 0.14:.1f} {x + w * 0.25:.1f},{y + h * 0.18:.1f}", 1.5),
    ]  # fmt: skip


def _botanical(x: float, y: float, w: float, h: float, i: int) -> list[str]:
    cx, green = x + w / 2, BOOKS[3]
    foot, tip, bend = (cx, y + h * 0.94), (cx + w * 0.05, y + h * 0.2), (cx - w * 0.1, y + h / 2)
    out = _sweep(f"M{foot[0]:.1f},{foot[1]:.1f} Q{bend[0]:.1f},{bend[1]:.1f} {tip[0]:.1f},{tip[1]:.1f}", 3.5, _shade(green, 0.2))  # fmt: skip
    size = min(w * 0.42, h * 0.32)
    for k in range(6):
        t = 0.16 + 0.15 * k  # up the stem, a point on its curve
        sx, sy = (
            (1 - t) ** 2 * f + 2 * t * (1 - t) * b + t * t * e
            for f, b, e in zip(foot, bend, tip, strict=True)
        )
        side = 1 if (k + i) % 2 else -1
        out += _leaf(
            sx,
            sy,
            size * (1 - 0.09 * k),
            -90 + side * (62 - 4 * k),
            green if k % 2 else _tint(green, 0.18),
        )
    return out + _leaf(*tip, size * 0.5, -84, _tint(green, 0.25))


def _geometric(x: float, y: float, w: float, h: float, i: int) -> list[str]:
    def slab(a: float, b: float, c: float, d: float, color: str) -> list[str]:
        x0, y0, x1, y1 = x + w * a, y + h * b, x + w * c, y + h * d
        return _block(
            [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x0, y0), (x1, y0), (x0, y1)], color
        )

    left, peak, right = (
        (x + w * 0.15, y + h * 0.9),
        (x + w / 2, y + h * 0.53),
        (x + w * 0.85, y + h * 0.9),
    )
    rule = f"M{x + w * 0.1:.1f},{y + h * 0.49:.1f} L{x + w * 0.9:.1f},{y + h * 0.49:.1f}"
    return [
        *slab(0.1, 0.1, 0.45, 0.45, BOOKS[(i + 1) % len(BOOKS)]),
        *slab(0.52, 0.2, 0.9, 0.42, BOOKS[(i + 2) % len(BOOKS)]),
        *_block([left, peak, right], [left, peak, (peak[0], left[1])], BOOKS[(i + 4) % len(BOOKS)]),
        *_sweep(rule, 3, METAL),
    ]


_SUBJECTS = {
    "abstract": _abstract,
    "landscape": _landscape,
    "botanical": _botanical,
    "geometric": _geometric,
}


def subject(name: str, x: float, y: float, w: float, h: float, i: int) -> list[str]:
    """The picture ``name`` painted inside its (x, y, w, h) area, in the kit's book colors; the
    ``i``-th panel of a set carries on where the one before it left off."""
    return _SUBJECTS[name](x, y, w, h, i)
