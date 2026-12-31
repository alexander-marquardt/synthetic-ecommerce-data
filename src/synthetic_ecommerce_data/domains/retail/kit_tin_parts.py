"""The metal, the paper and the light of the tins of ``kit_tin_foods``, ``kit_tin_goods`` and
``kit_tin_shoe_care`` (gen#1195).

A round tin is an upright cylinder seen from a little above, written by its half width, the depth
of its rim's ellipse and the rows its top and its foot stand on. What is printed on its side wraps
round it (:func:`band`, :func:`frieze`). The light falls from the upper left, as in
:mod:`kit_textured`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)

STEEL = "#cfd5d9"
BRASS = "#d4af37"
PAPER = "#fbf8f0"

#: The light on a round side, on a flat face, on a lid seen from above, and on bare steel.
LIGHTS = (
    '<linearGradient id="tin-round" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".3"/>'
    '<stop offset=".1" stop-color="#ffffff" stop-opacity=".06"/>'
    '<stop offset=".22" stop-color="#ffffff" stop-opacity=".36"/>'
    '<stop offset=".38" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset=".92" stop-color="#000000" stop-opacity=".34"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".22"/></linearGradient>'
    '<linearGradient id="tin-flat" x1="0" y1="0" x2="1" y2=".7">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".34"/>'
    '<stop offset=".45" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".24"/></linearGradient>'
    '<linearGradient id="tin-lid" x1="0" y1="0" x2="1" y2=".5">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".12"/>'
    '<stop offset=".3" stop-color="#ffffff" stop-opacity=".5"/>'
    '<stop offset=".46" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".72" stop-color="#000000" stop-opacity=".16"/>'
    '<stop offset="1" stop-color="#ffffff" stop-opacity=".12"/></linearGradient>'
    '<linearGradient id="tin-steel" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".42"/>'
    '<stop offset=".16" stop-color="#ffffff" stop-opacity=".85"/>'
    '<stop offset=".34" stop-color="#000000" stop-opacity=".12"/>'
    '<stop offset=".56" stop-color="#ffffff" stop-opacity=".4"/>'
    '<stop offset=".84" stop-color="#000000" stop-opacity=".4"/>'
    '<stop offset="1" stop-color="#ffffff" stop-opacity=".2"/></linearGradient>'
)


def lit(d: str, paint: str, light: str = "tin-round", width: float = LW, extra: str = "") -> list[str]:
    """``d`` in ``paint`` under one of :data:`LIGHTS`."""
    return [_path(d, paint, width, extra), f'<path d="{d}" fill="url(#{light})"/>']


def box(x: float, y: float, w: float, h: float, r: float = 0) -> str:
    """A rectangle with corners of radius ``r``, as a path."""
    if not r:
        return f"M{x:g},{y:g} L{x + w:g},{y:g} L{x + w:g},{y + h:g} L{x:g},{y + h:g} Z"
    return (
        f"M{x + r:g},{y:g} L{x + w - r:g},{y:g} Q{x + w:g},{y:g} {x + w:g},{y + r:g} "
        f"L{x + w:g},{y + h - r:g} Q{x + w:g},{y + h:g} {x + w - r:g},{y + h:g} "
        f"L{x + r:g},{y + h:g} Q{x:g},{y + h:g} {x:g},{y + h - r:g} L{x:g},{y + r:g} Q{x:g},{y:g} {x + r:g},{y:g} Z"
    )


def oval(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as path data."""
    return f"M{cx - rx:g},{cy:g} A{rx:g},{ry:g} 0 1 1 {cx + rx:g},{cy:g} A{rx:g},{ry:g} 0 1 1 {cx - rx:g},{cy:g} Z"


def band(cx: float, half: float, ry: float, top: float, foot: float) -> str:
    """The front of a round side from the row ``top`` to ``foot``, both edges the rim's arc."""
    return (
        f"M{cx - half:g},{top:g} A{half:g},{ry:g} 0 0 0 {cx + half:g},{top:g} "
        f"L{cx + half:g},{foot:g} A{half:g},{ry:g} 0 0 1 {cx - half:g},{foot:g} Z"
    )


def side(cx: float, half: float, ry: float, top: float, foot: float) -> str:
    """A round side with the far half of its rim: what a lid or a surface at ``top`` closes."""
    return (
        f"M{cx - half:g},{top:g} A{half:g},{ry:g} 0 0 1 {cx + half:g},{top:g} "
        f"L{cx + half:g},{foot:g} A{half:g},{ry:g} 0 0 1 {cx - half:g},{foot:g} Z"
    )


def hoops(cx: float, half: float, ry: float, rows: tuple[float, ...]) -> str:
    """The front arcs of a round side at ``rows``, as one path."""
    return " ".join(f"M{cx - half:g},{y:g} A{half:g},{ry:g} 0 0 0 {cx + half:g},{y:g}" for y in rows)


def ribs(cx: float, half: float, ry: float, rows: tuple[float, ...], strength: float = 1) -> list[str]:
    """The beads pressed round a can's side: each a dark hollow with a lit edge under it."""
    return [
        _line(hoops(cx, half, ry, rows), 2.2, f' stroke-opacity="{0.42 * strength:g}"', "#000000"),
        _line(hoops(cx, half, ry, tuple(y + 2.4 for y in rows)), 1.6, f' stroke-opacity="{0.7 * strength:g}"', "#ffffff"),
    ]


def ring_pull(cx: float, cy: float, tilt: float, size: float) -> list[str]:
    """A can's ring pull lying on its lid, its rivet toward the near edge."""
    ring = oval(cx, cy, size, size * tilt * 1.05)
    hole = oval(cx, cy - size * tilt * 0.12, size * 0.62, size * tilt * 0.56)
    tab = box(cx - size * 0.32, cy + size * tilt * 0.6, size * 0.64, size * tilt * 0.95, size * tilt * 0.3)
    return [
        f'<path d="{oval(cx + 3, cy + 4 * tilt + 1, size, size * tilt * 1.05)}" fill="#000000" fill-opacity=".22"/>',
        *lit(tab, STEEL, "tin-lid", 1.6),
        *lit(f"{ring} {hole}", _tint(STEEL, 0.35), "tin-lid", 1.6, ' fill-rule="evenodd"'),
        _line(oval(cx, cy + size * tilt * 1.08, size * 0.13, size * tilt * 0.17), 1.4),
    ]  # fmt: skip


def steel_lid(cx: float, cy: float, half: float, ry: float, pull: bool = True) -> list[str]:
    """A can's end: the double seam round it, the panel's stamped rings and its ring pull."""
    tilt = ry / half
    seam = max(5.0, half * 0.06)
    inner, deep = half - seam, ry - seam * tilt
    return [
        *lit(oval(cx, cy, half, ry), STEEL, "tin-lid"),
        *lit(oval(cx, cy + 2, inner, deep), _shade(STEEL, 0.1), "tin-lid", 1.4),
        _line(oval(cx, cy + 3, inner * 0.86, deep * 0.86), 1.2, ' stroke-opacity=".5"'),
        _line(oval(cx, cy + 4, inner * 0.8, deep * 0.8), 1.2, ' stroke-opacity=".8"', "#ffffff"),
        *(ring_pull(cx, cy + 2 - ry * 0.12, tilt, half * 0.3) if pull else []),
        _highlight(f"M{cx - half * 0.93:.1f},{cy - ry * 0.2:.1f} Q{cx - half * 0.72:.1f},{cy - ry * 0.78:.1f} {cx - half * 0.2:.1f},{cy - ry * 0.93:.1f}", 2.4, 0.95),
    ]  # fmt: skip


def lines(text: str, longest: int) -> list[str]:
    """``text`` on as few rows as hold ``longest`` letters each, broken between words."""
    rows: list[str] = []
    for word in text.split():
        if rows and len(rows[-1]) + 1 + len(word) <= longest:
            rows[-1] += f" {word}"
        else:
            rows.append(word)
    return rows


def say(rows: list[tuple[str, float, str]], cx: float, y: float, width: float) -> list[str]:
    """Rows of (text, size, color) set one under the other from ``y``, each no wider than
    ``width``."""
    out = []
    for text, size, color in rows:
        out.append(_word(text, cx, y + size / 2, width, size, color))
        y += size * 1.16
    return out


#: The marks a brand's label is edged with, each at (x, y) with its half width and half height.
TRIMS = {
    "stripes": lambda x, y, w, h: f"M{x - w * 0.45:.1f},{y - h:.1f} L{x + w * 0.45:.1f},{y - h:.1f} L{x + w * 0.45:.1f},{y + h:.1f} L{x - w * 0.45:.1f},{y + h:.1f} Z",
    "leaves": lambda x, y, w, h: f"M{x - w * 0.9:.1f},{y + h * 0.7:.1f} Q{x - w * 0.7:.1f},{y - h:.1f} {x + w * 0.9:.1f},{y - h * 0.7:.1f} Q{x + w * 0.7:.1f},{y + h:.1f} {x - w * 0.9:.1f},{y + h * 0.7:.1f} Z",
    "scallops": lambda x, y, w, h: f"M{x - w:.1f},{y - h:.1f} L{x + w:.1f},{y - h:.1f} Q{x + w * 0.9:.1f},{y + h:.1f} {x:.1f},{y + h:.1f} Q{x - w * 0.9:.1f},{y + h:.1f} {x - w:.1f},{y - h:.1f} Z",
    "diamonds": lambda x, y, w, h: f"M{x:.1f},{y - h:.1f} L{x + w * 0.8:.1f},{y:.1f} L{x:.1f},{y + h:.1f} L{x - w * 0.8:.1f},{y:.1f} Z",
    "checks": lambda x, y, w, h: f"M{x - w:.1f},{y - h:.1f} L{x:.1f},{y - h:.1f} L{x:.1f},{y:.1f} L{x - w:.1f},{y:.1f} Z M{x:.1f},{y:.1f} L{x + w:.1f},{y:.1f} L{x + w:.1f},{y + h:.1f} L{x:.1f},{y + h:.1f} Z",
    "dots": lambda x, y, w, h: oval(round(x, 1), round(y, 1), round(w * 0.55, 1), round(h * 0.7, 1)),
}  # fmt: skip


def frieze(
    cx: float, half: float, ry: float, top: float, foot: float, ground: str, ink: str, trim: str, count: int = 17
) -> list[str]:  # fmt: skip
    """A printed border round a side: ``count`` marks of ``trim`` in ``ink`` on ``ground``, each
    narrower toward the edge, as it turns away."""
    mark, step = TRIMS[trim], math.pi / count
    drawn = []
    for k in range(count):
        turn = (k + 0.5) * step - math.pi / 2
        x, bow = cx + half * math.sin(turn), ry * math.cos(turn)
        drawn.append(mark(x, (top + foot) / 2 + bow, half * step / 2 * math.cos(turn), (foot - top) / 2 - 1.6))
    return [
        _path(band(cx, half, ry, top, foot), ground, 1.2),
        f'<path d="{" ".join(drawn)}" fill="{ink}"/>',
    ]


def gloss(cx: float, half: float, top: float, foot: float, opacity: float = 0.34) -> list[str]:
    """The window's long reflection down the left of a round side, and a thin one on its right."""
    return [
        _highlight(f"M{cx - half * 0.84:.1f},{top:g} L{cx - half * 0.84:.1f},{foot:g}", max(4.0, half * 0.055), opacity),
        _highlight(f"M{cx + half * 0.9:.1f},{top:g} L{cx + half * 0.9:.1f},{foot:g}", 2.2, opacity * 0.7),
    ]


def leaf(x: float, y: float, dx: float, dy: float, color: str) -> list[str]:
    """A leaf from its stalk at (x, y) to its tip (dx, dy) away, with its midrib."""
    px, py = -dy * 0.34, dx * 0.34
    d = (
        f"M{x:g},{y:g} Q{x + dx * 0.4 + px:.1f},{y + dy * 0.4 + py:.1f} {x + dx:g},{y + dy:g} "
        f"Q{x + dx * 0.4 - px:.1f},{y + dy * 0.4 - py:.1f} {x:g},{y:g} Z"
    )
    return [
        _path(d, color, LW_DETAIL),
        _line(f"M{x:g},{y:g} L{x + dx * 0.8:.1f},{y + dy * 0.8:.1f}", 1, ' stroke-opacity=".7"', _tint(color, 0.5)),
    ]


def item(*parts: str, at: str = "") -> str:
    """One thing of a set, under the transform ``at``."""
    move = f' transform="{at}"' if at else ""
    return f'<g class="item"{move}>{"".join(parts)}</g>'
