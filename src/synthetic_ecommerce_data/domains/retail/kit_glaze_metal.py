"""The surfaces of a wall tile and of a cabinet pull: glaze, relief and metal (gen#1546).

``kit_bath_kitchen.tile`` and ``cabinet_pull`` drew flat shapes with an ink outline. The pieces
here draw what a buyer sees. A tile (:func:`tile_face`) stands proud of its grout: its beveled edges
face the light or turn from it, its glaze is lit from the upper left, and it throws a shadow on
the grout. A pull (:func:`pull`) is polished metal, with a bright band and a dark one, on a door
(:func:`door`) that takes its shadow. :data:`TILE_DEFS` and :data:`PULL_DEFS` hold the gradients
the two paint with, so a drawing that uses them starts with them.

The record's own color stays under all of it: the light, the shade and the speckle are washes over
it. What differs from tile to tile is laid out by the tile's place, so a panel always draws the
same way.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
import random
import re

from synthetic_ecommerce_data.domains.retail.ground_shadow import LIGHT
from synthetic_ecommerce_data.domains.retail.kit import LW, LW_DETAIL, _line, _path, _shade
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit, _quad, _rect

Point = tuple[float, float]

DOOR = "#ebe6dc"
WHITE = "#ffffff"
#: How wide a tile's beveled edge is, and how far its shadow falls on the grout, in sheet units.
BEVEL = 3.6
DROP = (1.8, 2.4)
#: How thick a bar pull is, in sheet units.
BAR = 22.0


def _gradient(gid: str, *stops: tuple[float, str, float], to: Point = (0, 1)) -> str:
    """A gradient of translucent washes, from the upper left corner to ``to``."""
    body = "".join(
        f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{alpha:g}"/>' for at, color, alpha in stops
    )
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="{to[0]}" y2="{to[1]}">{body}</linearGradient>'


_W, _K = "#ffffff", "#000000"
#: A matte tile's satin light and a gloss tile's glaze.
TILE_DEFS = (
    "<defs>"
    + _gradient("tile-matte", (0, _W, 0.2), (0.45, _W, 0.03), (0.6, _K, 0.02), (1, _K, 0.15), to=(1, 1))
    + _gradient("tile-gloss", (0, _W, 0.42), (0.4, _W, 0.05), (0.6, _K, 0.03), (1, _K, 0.24), to=(1, 1))
    + "</defs>"
)
#: Metal lit from above: a round bar, a flat plate, a dome and the door behind them.
PULL_DEFS = (
    "<defs>"
    + _gradient("pull-tube", (0, _K, 0.12), (0.1, _W, 0.25), (0.26, _W, 0.8), (0.42, _W, 0.08), (0.6, _K, 0.08), (0.86, _K, 0.46), (1, _K, 0.2))
    + _gradient("pull-post", (0, _W, 0.1), (0.3, _W, 0.55), (0.55, _K, 0.08), (1, _K, 0.45), to=(1, 0))
    + _gradient("pull-plate", (0, _W, 0.5), (0.35, _W, 0.08), (0.5, _W, 0.3), (0.65, _K, 0.05), (1, _K, 0.28), to=(1, 1))
    + _gradient("pull-door", (0, _W, 0.4), (0.5, _W, 0), (1, _K, 0.1), to=(1, 1))
    + '<radialGradient id="pull-dome" cx=".5" cy=".5" r=".54" fx=".34" fy=".28"><stop offset="0" stop-color="#ffffff" stop-opacity=".9"/><stop offset=".3" stop-color="#ffffff" stop-opacity=".22"/><stop offset=".6" stop-color="#000000" stop-opacity=".06"/><stop offset=".92" stop-color="#000000" stop-opacity=".46"/><stop offset="1" stop-color="#000000" stop-opacity=".25"/></radialGradient>'
    + "</defs>"
)


def _wash(d: str, gid: str) -> str:
    """The gradient ``gid`` laid over ``d``."""
    return f'<path d="{d}" fill="url(#{gid})" stroke="none"/>'


# --- tiles -----------------------------------------------------------------------------------


def _corners(d: str) -> list[Point]:
    """The corners of a straight-sided path."""
    return [(float(x), float(y)) for x, y in re.findall(r"([\d.]+),([\d.]+)", d)]


def _inset(pts: list[Point], by: float) -> list[Point]:
    """The corners of a convex shape, clockwise on the sheet, each side moved ``by`` inward."""
    out = []
    for i, (x, y) in enumerate(pts):
        (px, py), (nx, ny) = pts[i - 1], pts[(i + 1) % len(pts)]
        a, b = math.atan2(y - py, x - px), math.atan2(ny - y, nx - x)
        half = (b - a) / 2
        mid = a + half + math.pi / 2  # between the two sides' inward normals
        reach = by / math.cos(half)
        out.append((x + reach * math.cos(mid), y + reach * math.sin(mid)))
    return out


def bevels(d: str, by: float = BEVEL, strength: float = 0.5) -> list[str]:
    """The sloped sides of a raised shape: a side that faces the light is lit, one turned from it
    is in shade, each by how squarely it does (``class="lit-edge"`` and ``class="dark-edge"``)."""
    pts = _corners(d)
    inner = _inset(pts, by)
    reach = math.hypot(*LIGHT)
    out = []
    for i, a in enumerate(pts):
        j = (i + 1) % len(pts)
        b = pts[j]
        run = math.hypot(b[0] - a[0], b[1] - a[1])
        facing = ((b[1] - a[1]) * LIGHT[0] - (b[0] - a[0]) * LIGHT[1]) / (run * reach)
        ink, cls = (WHITE, "lit-edge") if facing > 0 else (_K, "dark-edge")
        alpha = strength * (0.3 + 0.7 * abs(facing)) * (1.0 if facing > 0 else 0.55)
        out.append(f'<path class="{cls}" d="{_quad(a, b, inner[j], inner[i])}" fill="{ink}" fill-opacity="{alpha:.2f}" stroke="none"/>')
    return out


def tile_shadow(tiles: list[str]) -> str:
    """The shadow the tiles of a panel throw on the grout, down and to the right of the light."""
    dx, dy = DROP
    moved = " ".join(_quad(*((x + dx, y + dy) for x, y in _corners(d))) for d in tiles)
    return f'<path class="tile-shadow" d="{moved}" fill="#000000" fill-opacity=".3" stroke="none"/>'


def _speckle(x: float, y: float, w: float, h: float, base: str, rng: random.Random) -> str:
    """The specks a fired glaze carries."""
    dots = []
    for _ in range(max(5, round(w * h / 240))):
        r = rng.uniform(0.5, 1.1)
        px, py = x + rng.uniform(0.2, 0.8) * w, y + rng.uniform(0.2, 0.8) * h
        dots.append(f"M{px - r:.1f},{py:.1f} L{px:.1f},{py - r:.1f} L{px + r:.1f},{py:.1f} L{px:.1f},{py + r:.1f} Z")
    return f'<path class="speckle" d="{" ".join(dots)}" fill="{_shade(base, 0.45)}" fill-opacity=".2" stroke="none"/>'


def _veins(x: float, y: float, w: float, h: float, base: str, rng: random.Random) -> list[str]:
    """A marble vein across the tile: a soft wide band, a fine dark line in it and a branch."""
    a, b, c = (rng.uniform(0.2, 0.8) for _ in range(3))
    mid = (x + w * 0.5, y + h * b)
    run = f"M{x + w * 0.08:.1f},{y + h * a:.1f} Q{x + w * 0.3:.1f},{y + h * (a + b) / 2 + h * 0.12:.1f} {mid[0]:.1f},{mid[1]:.1f} T{x + w * 0.92:.1f},{y + h * c:.1f}"
    ink = _shade(base, 0.45)
    return [
        _line(run, 5, ' stroke-opacity=".22"', ink),
        _line(run, 1.3, ' class="vein" stroke-opacity=".8"', ink),
        _line(f"M{mid[0]:.1f},{mid[1]:.1f} L{x + w * 0.72:.1f},{y + h * (0.12 if c > 0.5 else 0.88):.1f}", 0.9, ' stroke-opacity=".6"', ink),
    ]


def tile_face(d: str, box: tuple[float, float, float, float], i: int, base: str, pattern: str, surface: str) -> list[str]:
    """What the ``i``-th tile of a panel carries over its color: its own small change of tone, its
    ``pattern``, the light on its ``surface`` and its beveled edges."""
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2
    rng = random.Random(f"tile:{i}")
    tone = rng.uniform(-0.05, 0.07)
    out = [_lit(d, round(tone, 3)) if tone > 0 else _dim(d, round(-tone, 3))]
    if pattern == "veined":
        out += _veins(x, y, w, h, base, rng)
    else:
        out.append(_speckle(x, y, w, h, base, rng))
    if pattern == "motif":
        diamond = _quad((cx, cy - h * 0.3), (cx + w * 0.3, cy), (cx, cy + h * 0.3), (cx - w * 0.3, cy))
        out += [_path(diamond, _shade(base, 0.18), 1.0), *bevels(diamond, 2.6, 0.6)]
    out += [_wash(d, f"tile-{surface}"), *bevels(d, strength=0.8 if surface == "gloss" else 0.5)]
    if surface == "gloss":  # a window's reflection, leaning with the light
        glint = _quad((x + w * 0.14, y + h * 0.15), (x + w * 0.36, y + h * 0.15), (x + w * 0.26, y + h * 0.38), (x + w * 0.14, y + h * 0.38))
        out.append(_lit(glint, 0.62).replace("<path", '<path class="gloss"', 1))
    return out


# --- pulls -----------------------------------------------------------------------------------


def _oval(cx: float, cy: float, r: float, back: bool = False) -> str:
    """A circle in curves (the drawn-box measure reads an arc as a box of its radii); ``back`` runs
    it the other way round, so inside another it is a hole."""
    k = r * 0.5523
    s = -1 if back else 1
    return (
        f"M{cx - s * r:.1f},{cy:.1f} C{cx - s * r:.1f},{cy - k:.1f} {cx - s * k:.1f},{cy - r:.1f} {cx:.1f},{cy - r:.1f} C{cx + s * k:.1f},{cy - r:.1f} {cx + s * r:.1f},{cy - k:.1f} {cx + s * r:.1f},{cy:.1f} "
        f"C{cx + s * r:.1f},{cy + k:.1f} {cx + s * k:.1f},{cy + r:.1f} {cx:.1f},{cy + r:.1f} C{cx - s * k:.1f},{cy + r:.1f} {cx - s * r:.1f},{cy + k:.1f} {cx - s * r:.1f},{cy:.1f} Z"
    )


def _bar_path(x: float, y: float, w: float, h: float, r: float) -> str:
    """A rectangle with its corners rounded by ``r``."""
    return (
        f"M{x + r:.1f},{y:.1f} L{x + w - r:.1f},{y:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} L{x + w:.1f},{y + h - r:.1f} Q{x + w:.1f},{y + h:.1f} {x + w - r:.1f},{y + h:.1f} "
        f"L{x + r:.1f},{y + h:.1f} Q{x:.1f},{y + h:.1f} {x:.1f},{y + h - r:.1f} L{x:.1f},{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} Z"
    )


def cast(d: str, far: float) -> list[str]:
    """The soft shadow ``d`` throws on the door, ``far`` units down and half as far right: three
    thin layers, each wider than the last."""
    return [
        f'<path class="cast-shadow" transform="translate({far / 2:.1f} {far:.1f})" d="{d}" fill="#000000" fill-opacity=".09" stroke="#000000" stroke-opacity=".05" stroke-width="{edge}" stroke-linejoin="round"/>'
        for edge in (1, 5, 9)
    ]


def _metal(d: str, paint: str, gid: str, width: float = LW_DETAIL) -> list[str]:
    """A metal part: the record's color, and the light on it."""
    return [_path(d, paint, width), _wash(d, gid)]


def _screw(x: float, y: float, base: str) -> list[str]:
    """A countersunk screw head and its slot."""
    head = _oval(x, y, 4.6)
    return [_path(head, _shade(base, 0.22), 1.0), _wash(head, "pull-dome"), _line(f"M{x - 2.8:.1f},{y + 1.6:.1f} L{x + 2.8:.1f},{y - 1.6:.1f}", 1.4)]


def _glint(d: str, width: float = 2.5, opacity: float = 0.85) -> str:
    return _line(d, width, f' class="sheen" stroke-opacity="{opacity:g}"', WHITE)


def door() -> list[str]:
    """The cabinet door a pull is fixed to: a frame round a panel set back from it."""
    x, y, w, h = 58, 114, 284, 184
    x1, y1 = x + w, y + h
    return [
        _rect(40, 96, 320, 220, DOOR, LW, rx=4),
        _wash(_bar_path(40, 96, 320, 220, 4), "pull-door"),
        _rect(x, y, w, h, _shade(DOOR, 0.04), LW_DETAIL, rx=2),
        _dim(_quad((x, y), (x1, y), (x1 - 7, y + 7), (x + 7, y + 7), (x + 7, y1 - 7), (x, y1)), 0.13),
        _lit(_quad((x1, y), (x1, y1), (x, y1), (x + 7, y1 - 7), (x1 - 7, y1 - 7), (x1 - 7, y + 7)), 0.7),
    ]


def plate(x: float, y: float, w: float, h: float, r: float, base: str) -> list[str]:
    """The backplate behind a pull (``class="backplate"``), a flat sheet of the same metal."""
    d = _bar_path(x, y, w, h, r)
    face = _path(d, _shade(base, 0.12), LW_DETAIL).replace("<path", '<path class="backplate"', 1)
    rim = _bar_path(x + 4, y + 4, w - 8, h - 8, max(1.0, r - 3))
    return [*cast(d, 4), face, _wash(d, "pull-plate"), _line(rim, 1.2, ' stroke-opacity=".5"', WHITE)]


def _bar_pull(span: float, k: float, cy: float, paint: str, base: str) -> list[str]:
    a, b, y = 200 - span / 2, 200 + span / 2, cy - BAR / 2
    bar = _bar_path(a, y, span, BAR, BAR / 2)
    out = cast(bar, 15)
    for x in (a + 24, b - 24):  # the two posts it stands off the door on
        foot = _bar_path(x - 11, cy + 20, 22, 7, 3)
        out += [*_metal(_bar_path(x - 7, cy, 14, 22, 2), paint, "pull-post"), *_metal(foot, paint, "pull-post")]
    out += _metal(bar, paint, "pull-tube")
    for x in (a + 12, b - 12):  # the turned collar at each end
        out.append(_line(f"M{x:.1f},{y + 1:.1f} L{x:.1f},{y + BAR - 1:.1f}", 1.4, ' stroke-opacity=".55"'))
    return [*out, _glint(f"M{a + 18:.1f},{y + 6:.1f} L{b - 18:.1f},{y + 6:.1f}")]


def _cup_pull(span: float, k: float, cy: float, paint: str, base: str) -> list[str]:
    a, b, top, low = 200 - span / 2, 200 + span / 2, cy - 14, cy + 22 + 22 * k
    side = f"{b - 6:.1f},{top:.1f} C{b - 6:.1f},{low - 14 * k:.1f} {b - span * 0.2:.1f},{low:.1f} 200.0,{low:.1f} C{a + span * 0.2:.1f},{low:.1f} {a + 6:.1f},{low - 14 * k:.1f} {a + 6:.1f},{top:.1f}"
    hood = f"M{a + 6:.1f},{top:.1f} L{side} Z"
    mouth = f"M{a + span * 0.13:.1f},{low - 13 * k:.1f} C{a + span * 0.28:.1f},{low + 1:.1f} {b - span * 0.28:.1f},{low + 1:.1f} {b - span * 0.13:.1f},{low - 13 * k:.1f} C{b - span * 0.3:.1f},{low - 8 * k:.1f} {a + span * 0.3:.1f},{low - 8 * k:.1f} {a + span * 0.13:.1f},{low - 13 * k:.1f} Z"
    flange = _bar_path(a, top - 14, span, 17, 4)
    return [
        *cast(hood, 12),
        *_metal(hood, paint, "pull-tube"),
        _path(mouth, _shade(base, 0.55), 1.0),
        *_metal(flange, paint, "pull-plate"),
        *_screw(a + 15, top - 5.5, base),
        *_screw(b - 15, top - 5.5, base),
        _glint(f"M{a + 20:.1f},{top + 9:.1f} Q{a + 26:.1f},{top + 14 * k:.1f} {a + span * 0.3:.1f},{top + 13 * k:.1f} L{b - span * 0.34:.1f},{top + 13 * k:.1f}", 3),
    ]


def _knob_pull(span: float, k: float, cy: float, paint: str, base: str) -> list[str]:
    r = 30 * k
    rose, ball = _oval(200, cy, r + 7), _oval(200, cy - 2, r)
    return [
        *cast(rose, 12),
        *_metal(rose, _shade(base, 0.1), "pull-plate"),
        *cast(ball, 4),
        *_metal(ball, paint, "pull-dome", LW),
        _line(_oval(200, cy - 2, r * 0.68), 1.2, ' stroke-opacity=".3"'),
        _glint(f"M{200 - r * 0.62:.1f},{cy - r * 0.42:.1f} Q{200 - r * 0.3:.1f},{cy - r * 0.86:.1f} {200 + r * 0.14:.1f},{cy - r * 0.84:.1f}", 3.5),
    ]


def _ring_pull(span: float, k: float, cy: float, paint: str, base: str) -> list[str]:
    r, t = 32 * k, 7.0
    ring = f"{_oval(200, cy, r + t)} {_oval(200, cy, r - t, back=True)}"
    core = f"{_oval(199, cy - 1.5, r + t - 4)} {_oval(199, cy - 1.5, r - t + 5, back=True)}"
    rose = _oval(200, cy - r - 4, 16 * k)
    return [
        *cast(ring, 10),
        *_metal(ring, paint, "pull-plate"),
        _lit(core, 0.3),
        _line(f"M{200 + r * 0.9:.1f},{cy + r * 0.45:.1f} Q{200 + r * 0.55:.1f},{cy + r * 0.98:.1f} {200 - r * 0.1:.1f},{cy + r * 1.02:.1f}", 4, ' stroke-opacity=".3"', _K),
        _glint(f"M{200 - r * 0.98:.1f},{cy - r * 0.05:.1f} Q{200 - r * 0.94:.1f},{cy - r * 0.62:.1f} {200 - r * 0.5:.1f},{cy - r * 0.86:.1f}", 3),
        *cast(rose, 3),
        *_metal(rose, paint, "pull-dome"),
    ]


def _edge_pull(span: float, k: float, cy: float, paint: str, base: str) -> list[str]:
    a, b, top = 200 - span / 2, 200 + span / 2, 96
    lip, face = _bar_path(a, top - 10, span, 18, 4), _bar_path(a + 6, top + 6, span - 12, 30, 2)
    return [
        *cast(face, 8),
        *_metal(face, paint, "pull-plate"),
        _dim(_quad((a + 7, top + 8), (b - 7, top + 8), (b - 7, top + 13), (a + 7, top + 13)), 0.25),
        *_screw(a + 20, top + 23, base),
        *_screw(b - 20, top + 23, base),
        *_metal(lip, paint, "pull-tube"),
        _glint(f"M{a + 10:.1f},{top - 5:.1f} L{b - 10:.1f},{top - 5:.1f}"),
    ]


_PULLS = {"bar": _bar_pull, "cup": _cup_pull, "knob": _knob_pull, "ring": _ring_pull, "edge": _edge_pull}


def pull(style: str, span: float, k: float, cy: float, paint: str, base: str) -> list[str]:
    """The pull itself, centered on (200, ``cy``), over the shadow it throws on the door: ``span``
    long, or ``k`` times the medium size when it is round."""
    return _PULLS[style](span, k, cy, paint, base)
