"""Wooden furniture drawn as timber: grain, rounded edges, light and shade (gen#1546).

A chest of drawers and a drinks cabinet were flat outlines in one color. The pieces here draw a
cabinet as wood in the record's finish: :func:`panel` is a rounded drawer or door front with its
grain (``class="grain"``), lit along its upper edge and shaded along its lower one; :func:`carcass`
is the body with its top, its side and a moulded top board; :func:`handle` and :func:`knob` are
metal with a sheen; and :func:`sheen` lights a whole front from the left, as
:data:`.ground_shadow.LIGHT` does. :data:`DEFS` holds the gradients they paint with, so a drawing
that uses any of them starts with it.

The finish stays the record's own color. Light and shade are washes over it, and the grain is a
line in a shade of it (a tint, on a finish too dark to show a shade).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import random

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import METAL, _quad, _rect


def _stops(*stops: tuple[float, str, float]) -> str:
    return "".join(
        f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{alpha:g}"/>'
        for at, color, alpha in stops
    )


_W, _K = "#ffffff", "#000000"
#: The light across a front, down a panel, into an open bay, along a round bar and on a ball.
DEFS = (
    "<defs>"
    f'<linearGradient id="wood-sheen" x1="0" y1="0" x2="1" y2=".25">{_stops((0, _W, 0.3), (0.38, _W, 0.05), (0.6, _K, 0.02), (1, _K, 0.17))}</linearGradient>'
    f'<linearGradient id="wood-panel" x1="0" y1="0" x2="0" y2="1">{_stops((0, _W, 0.2), (0.3, _W, 0), (0.7, _K, 0), (1, _K, 0.11))}</linearGradient>'
    f'<linearGradient id="wood-bay" x1="0" y1="0" x2="0" y2="1">{_stops((0, _K, 0.34), (0.35, _K, 0.1), (1, _K, 0.02))}</linearGradient>'
    f'<linearGradient id="wood-bar" x1="0" y1="0" x2="0" y2="1">{_stops((0, "#f4f6f8", 1), (0.35, "#aab1b9", 1), (1, METAL, 1))}</linearGradient>'
    f'<radialGradient id="wood-ball" cx=".35" cy=".3" r=".75">{_stops((0, "#f8fafb", 1), (0.45, "#9aa2ab", 1), (1, METAL, 1))}</radialGradient>'
    f'<linearGradient id="wood-glass" x1="0" y1="0" x2="1" y2="0">{_stops((0, _W, 0.55), (0.3, _W, 0.05), (0.65, _K, 0), (1, _K, 0.3))}</linearGradient>'
    "</defs>"
)


def _luma(color: str) -> float:
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


def grain(x: float, y: float, w: float, h: float, base: str, seed: int = 0) -> str:
    """The grain of one board: long lines that run its length and swell round one flame, off
    center by the board's ``seed``, so no two boards of a piece match. They stay in the box."""
    rng = random.Random(f"grain:{seed}")
    dark = _luma(base) < 0.2
    ink = _tint(base, 0.3) if dark else _shade(base, 0.38)
    x0, x1 = x + 5, x + w - 5
    at = x + w * rng.uniform(0.3, 0.7)
    n = max(4, min(9, round(h / 9)))
    rows = []
    for i in range(n):
        t = (i + 0.5) / n
        level = y + 5 + (h - 10) * t
        # the lines part round the flame: those over it bow up, those under it bow down
        bow = (1 if t > 0.5 else -1) * min(h * 0.16, 12) * (1 - abs(2 * t - 1))
        near = min(max(level + bow, y + 3), y + h - 3)
        end = min(max(level + rng.uniform(-1.5, 1.5), y + 3), y + h - 3)
        rows.append(f"M{x0:.1f},{level:.1f} C{(x0 + at) / 2:.1f},{level:.1f} {at - w * 0.12:.1f},{near:.1f} {at:.1f},{near:.1f} S{(x1 + at) / 2:.1f},{end:.1f} {x1:.1f},{end:.1f}")
    flame = [f"M{at - w * k:.1f},{y + h / 2:.1f} Q{at:.1f},{y + h / 2 - h * k * 0.5:.1f} {at + w * k:.1f},{y + h / 2:.1f} Q{at:.1f},{y + h / 2 + h * k * 0.5:.1f} {at - w * k:.1f},{y + h / 2:.1f}" for k in (0.05, 0.1)]
    return _line(" ".join(rows + flame), 1.1, ' class="grain" stroke-opacity=".34"', ink)


def upright_grain(x: float, y: float, w: float, h: float, base: str, seed: int = 0) -> str:
    """The grain of a board that stands on its end: :func:`grain`, turned a quarter."""
    turned = grain(0, 0, h, w, base, seed)
    return f'<g transform="translate({x + w:.1f},{y:.1f}) rotate(90)">{turned}</g>'


def sheen(x: float, y: float, w: float, h: float, rx: float = 0) -> str:
    """The light across a front from the left, and its falling off to the right."""
    return _wash(x, y, w, h, "wood-sheen", rx)


def _wash(x: float, y: float, w: float, h: float, gradient: str, rx: float = 0) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:g}" fill="url(#{gradient})"/>'


def shaded_bay(x: float, y: float, w: float, h: float) -> str:
    """The shade inside an open bay, deepest under its top."""
    return _wash(x, y, w, h, "wood-bay", 3)


def sunk(x: float, y: float, w: float, h: float) -> list[str]:
    """A door's recessed middle: its upper and left edges in shade, its lower and right ones lit."""
    shade = f"M{x:.1f},{y + h:.1f} L{x:.1f},{y:.1f} L{x + w:.1f},{y:.1f}"
    light = f"M{x + 1:.1f},{y + h:.1f} L{x + w:.1f},{y + h:.1f} L{x + w:.1f},{y + 1:.1f}"
    return [_wash(x, y, w, h, "wood-panel"), _line(shade, 2.6, ' stroke-opacity=".3"', _K), _line(light, 2.2, ' stroke-opacity=".45"', _W)]


def _edges(x: float, y: float, w: float, h: float, r: float) -> list[str]:
    """A rounded edge: the light it catches above and at the left, the shade below and right."""
    light = f"M{x + 2:.1f},{y + h - r:.1f} L{x + 2:.1f},{y + r:.1f} Q{x + 2:.1f},{y + 2:.1f} {x + r:.1f},{y + 2:.1f} L{x + w - r:.1f},{y + 2:.1f}"
    shade = f"M{x + r:.1f},{y + h - 2:.1f} L{x + w - r:.1f},{y + h - 2:.1f} Q{x + w - 2:.1f},{y + h - 2:.1f} {x + w - 2:.1f},{y + h - r:.1f} L{x + w - 2:.1f},{y + r:.1f}"
    return [_line(light, 2.2, ' stroke-opacity=".5"', _W), _line(shade, 2.2, ' stroke-opacity=".2"', _K)]


def panel(x: float, y: float, w: float, h: float, paint: str, cls: str, seed: int = 0, upright: bool = False) -> list[str]:
    """One drawer or door front (``class="<cls>"``): a rounded board standing proud of the body,
    with the shadow it throws, its grain along its length (or its height: ``upright``) and its edges."""
    lines = upright_grain if upright else grain
    return [
        f'<rect x="{x + 2:.1f}" y="{y + 3:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" fill="{_K}" fill-opacity=".22"/>',
        _rect(x, y, w, h, paint, LW_DETAIL, rx=5, cls=cls),
        lines(x, y, w, h, paint, seed),
        _wash(x, y, w, h, "wood-panel", 5),
        *_edges(x, y, w, h, 6),
    ]


def handle(cx: float, cy: float, length: float) -> list[str]:
    """A round metal bar handle and its shadow on the front."""
    x, y = cx - length / 2, cy - 4
    return [
        f'<rect x="{x + 1:.1f}" y="{y + 5:.1f}" width="{length:.1f}" height="7" rx="3.5" fill="{_K}" fill-opacity=".25"/>',
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{length:.1f}" height="8" rx="4" fill="url(#wood-bar)" stroke="{INK}" stroke-width="1"/>',
    ]


def knob(cx: float, cy: float, r: float = 6.5) -> list[str]:
    """A round metal knob and its shadow on the front."""
    return [
        f'<circle cx="{cx + 1.5:.1f}" cy="{cy + 3:.1f}" r="{r:g}" fill="{_K}" fill-opacity=".25"/>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:g}" fill="url(#wood-ball)" stroke="{INK}" stroke-width="1"/>',
    ]


def foot(x: float, top: float, bottom: float, paint: str, w: float = 18) -> list[str]:
    """A tapered foot, lit down its left."""
    d = _quad((x - w / 2, top), (x + w / 2, top), (x + w / 2 - 4, bottom), (x - w / 2 + 4, bottom))
    lit = _line(f"M{x - w / 2 + 4:.1f},{top + 2:.1f} L{x - w / 2 + 6.5:.1f},{bottom - 2:.1f}", 2, ' stroke-opacity=".4"', _W)
    return [_path(d, _shade(paint, 0.12), LW_DETAIL), lit]


def carcass(x: float, y: float, w: float, h: float, depth: float, paint: str) -> list[str]:
    """The body seen from in front, a little above and to the right: its side, its front, and a
    moulded top board that stands ``12`` over the front and past it by ``6`` each side."""
    rise = depth * 0.4
    side = _quad((x + w, y), (x + w + depth, y - rise), (x + w + depth, y + h - rise), (x + w, y + h))
    a, b, t = x - 6, x + w + 6, y - 12
    surface = _quad((a, t), (a + depth, t - rise), (b + depth, t - rise), (b, t))
    end = _quad((b, t), (b + depth, t - rise), (b + depth, y - rise), (b, y))
    along = " ".join(f"M{a + depth * k + 6:.1f},{t - rise * k:.1f} L{b + depth * k - 6:.1f},{t - rise * k:.1f}" for k in (0.25, 0.5, 0.75))
    ink = _tint(paint, 0.3) if _luma(paint) < 0.2 else _shade(paint, 0.38)
    return [
        _path(side, _shade(paint, 0.17), LW_DETAIL),
        _rect(x, y, w, h, paint, LW),
        f'<rect x="{x + 1:.1f}" y="{y:.1f}" width="{w - 2:.1f}" height="7" fill="{_K}" fill-opacity=".18"/>',
        _path(surface, paint, LW_DETAIL),
        f'<path d="{surface}" fill="{_W}" fill-opacity=".22"/>',
        _line(along, 1.1, ' class="grain" stroke-opacity=".34"', ink),
        _path(end, _shade(paint, 0.17), LW_DETAIL),
        _rect(a, t, b - a, 12, paint, LW_DETAIL, rx=3),
        _line(f"M{a + 4:.1f},{t + 2.6:.1f} L{b - 4:.1f},{t + 2.6:.1f}", 2.2, ' stroke-opacity=".5"', _W),
    ]
