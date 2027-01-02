"""The bed frames and mattresses of :mod:`kit_more`, drawn as the real piece (gen#1192).

Both are seen from the foot and from a little above, through one camera (:func:`_at`): a point is
``x`` from the middle, ``t`` of the way from the foot end (0) to the head end (1), and ``z`` over
the floor. What the record states is drawn: a bed's headboard and its material, a mattress's make
and its depth, and the size of both. A wider size is a wider bed with more pillows on it; the widths
are drawn closer together than they are sold (:data:`WIDTHS`), so a single still fills half of the
product area (``tests/test_bed_watch_fill_1192.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail import wood_finish
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit, _quad
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded
from synthetic_ecommerce_data.domains.retail.kit_textured_gifts import _round

Point = tuple[float, float]

#: bed size -> the share of the widest bed's width it is drawn at. In truth they run from 0.5 to 1.
WIDTHS = {"single": 0.82, "small double": 0.87, "double": 0.91, "king": 0.955, "super king": 1.0}
#: The same for a mattress, whose whole face is solid, so its sizes lie further apart.
MATTRESS_WIDTHS = {"single": 0.76, "small double": 0.82, "double": 0.88, "king": 0.94, "super king": 1.0}  # fmt: skip
#: bed size -> the pillows side by side in the front row, and whether a second row stands behind.
PILLOWS = {
    "single": (1, False),
    "small double": (2, False),
    "double": (2, False),
    "king": (2, True),
    "super king": (3, True),
}
HEADS = ("shaker", "panel", "spindle", "upholstered", "ottoman", "sleigh")
LINEN = "#f7f5ef"
SHEET = "#e9eef3"
_LIGHT = "bed-light"
#: Half of the widest frame, at the foot end.
_HALF = 167.0
#: The height of the eye over the floor, where the horizon lies, and how fast the bed narrows.
_EYE, _HORIZON, _DEEP = 601.0, -250.0, 0.39


def _at(x: float, t: float, z: float) -> Point:
    """Where the point ``x`` from the middle, ``t`` up the bed and ``z`` over the floor is drawn."""
    near = 1 / (1 + _DEEP * t)
    return 200 + x * near, _HORIZON + (_EYE - z) * near


def _face(x0: float, x1: float, z0: float, z1: float, t: float = 0.0) -> str:
    """An upright rectangle across the bed, ``t`` of the way up it."""
    return _quad(_at(x0, t, z1), _at(x1, t, z1), _at(x1, t, z0), _at(x0, t, z0))


def _top(half: float, z: float, t0: float, t1: float) -> str:
    """A level surface ``z`` high, between ``t0`` and ``t1`` of the way up the bed."""
    return _quad(_at(-half, t1, z), _at(half, t1, z), _at(half, t0, z), _at(-half, t0, z))


def _size(size: str) -> str:
    """A size the record states, as a key of :data:`WIDTHS`; a bed that states none is a double."""
    return size if size in WIDTHS else "double"


def _quilt(d: str, t: float) -> str:
    return _line(d, t, ' stroke-dasharray="4 3" stroke-opacity=".55"')


# --------------------------------------------------------------------------
# What a frame is made of
# --------------------------------------------------------------------------


def _timber(paint: str, fill: Fill, painted: bool) -> Callable[..., list[str]]:
    """Draws one board of a wooden frame: its grain under a clear finish, none under paint."""

    def board(x0: float, x1: float, z0: float, z1: float, t: float = 0.0, seed: int = 0, upright: bool = False) -> list[str]:
        (ax, ay), (bx, by) = _at(x0, t, z1), _at(x1, t, z0)
        out = [_path(_face(x0, x1, z0, z1, t), paint, 2.2)]
        if not painted:
            lines = wood_finish.upright_grain if upright else wood_finish.grain
            out.append(lines(ax, ay, bx - ax, by - ay, fill.base, seed))
        edge = 2.5
        out += [
            _lit(f"M{ax:.1f},{ay:.1f} L{bx:.1f},{ay:.1f} L{bx - edge:.1f},{ay + edge:.1f} L{ax + edge:.1f},{ay + edge:.1f} L{ax + edge:.1f},{by:.1f} L{ax:.1f},{by:.1f} Z", 0.4),
            _dim(f"M{bx:.1f},{ay:.1f} L{bx:.1f},{by:.1f} L{ax:.1f},{by:.1f} L{ax + edge:.1f},{by - edge:.1f} L{bx - edge:.1f},{by - edge:.1f} L{bx - edge:.1f},{ay + edge:.1f} Z", 0.26),
        ]
        return out

    return board


def _tube(x0: float, y0: float, x1: float, y1: float, w: float, paint: str) -> str:
    """A round metal bar: its ink outline, its color, its shaded side and the light along it."""
    d = f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}"
    dx, dy = (w * 0.22, 0.0) if abs(y1 - y0) > abs(x1 - x0) else (0.0, w * 0.22)
    off = lambda k: f"M{x0 + dx * k:.1f},{y0 + dy * k:.1f} L{x1 + dx * k:.1f},{y1 + dy * k:.1f}"  # noqa: E731
    return (
        _line(d, w + 3)
        + _line(d, w, "", paint)
        + _line(off(1.1), w * 0.45, ' stroke-opacity=".26"', "#000000")
        + _highlight(off(-1), max(1.4, w * 0.26), 0.6)
    )


def _ball(x: float, y: float, r: float, paint: str) -> str:
    """A round finial on a post."""
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:g}" fill="{paint}" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - 1:g}" fill="url(#{_LIGHT})"/>'
        f'<circle cx="{x - r * 0.35:.1f}" cy="{y - r * 0.35:.1f}" r="{r * 0.26:.1f}" fill="#ffffff" fill-opacity=".8"/>'
    )


#: cloth -> (tile width, tile height, the lines of one tile, their width, their opacity)
_NAPS = {
    "velvet": (13, 17, "M2,0 L2,11 M8,5 L8,17", 1.6, 0.1),
    "boucle": (11, 9, "M1,4 Q3,0 5,4 Q3,7 1,4 M6,8 Q8,4 10,8", 1.3, 0.34),
    "weave": (6, 6, "M0,1.5 L3,1.5 M3,4.5 L6,4.5 M1.5,3 L1.5,6 M4.5,0 L4.5,3", 0.9, 0.3),
}  # fmt: skip


def _cloth(finish: str, paint: str, fill: Fill) -> tuple[str, Callable[..., list[str]]]:
    """(the cloth's weave to define, what draws one padded piece in it)."""
    w, h, d, width, opacity = _NAPS.get(finish, _NAPS["weave"])
    thread = _shade(fill.base, 0.5) if finish != "velvet" else "#ffffff"
    pid = f"bed-{finish if finish in _NAPS else 'weave'}"
    nap = (
        f'<pattern id="{pid}" width="{w}" height="{h}" patternUnits="userSpaceOnUse"><path d="{d}" fill="none" '
        f'stroke="{thread}" stroke-width="{width}" stroke-opacity="{opacity}"/></pattern>'
    )

    def padded(d: str) -> list[str]:
        return [_path(d, paint, 2.6), f'<path d="{d}" fill="url(#{pid})"/>', f'<path d="{d}" fill="url(#{_LIGHT})"/>']

    return nap, padded


# --------------------------------------------------------------------------
# Headboards and foot ends
# --------------------------------------------------------------------------

#: Where a headboard ends, over the floor.
_HEAD_TOP = 206.0


def _wood_head(head: str, half: float, board: Callable[..., list[str]], fill: Fill) -> list[str]:
    """A shaker headboard of wide upright boards between posts, or one of framed, sunk panels."""
    out: list[str] = []
    inner = half - 16
    if head == "shaker":
        out.append(_path(_face(-inner, inner, 70, 190, 1), _shade(fill.base, 0.5), 1.6))
        n = 7
        wide = 2 * inner / n
        for i in range(n):
            x = -inner + i * wide
            out += board(x + 1.5, x + wide - 1.5, 70, 184, 1, i, True)
    else:
        out += board(-half, half, 60, 196, 1, 3)
        wide = (2 * inner - 20) / 3
        for i in range(3):
            x = -inner + i * (wide + 10)
            (ax, ay), (bx, by) = _at(x, 1, 184), _at(x + wide, 1, 90)
            out += [
                _path(_face(x, x + wide, 90, 184, 1), _shade(fill.base, 0.07), 1.8),
                *wood_finish.sunk(ax, ay, bx - ax, by - ay),
                _lit(_face(x + 9, x + wide - 9, 99, 175, 1), 0.16),
                _line(_face(x + 9, x + wide - 9, 99, 175, 1), 1.4, ' stroke-opacity=".6"'),
            ]
    for side in (-1, 1):
        a, b = sorted((side * half, side * (half - 17)))
        out += board(a, b, 40, 200, 1, 5 + side, True)
    top = 7 if head == "panel" else 3
    return [*out, *board(-half - top, half + top, 188, _HEAD_TOP, 1, 9)]


def _wood_foot(head: str, half: float, board: Callable[..., list[str]], base: str) -> list[str]:
    """The foot end: a plain deep rail on tapered legs, or a low board of three sunk panels."""
    out: list[str] = []
    for side in (-1, 1):
        x = side * (half - 13)
        leg = _quad(_at(x - 12, 0, 20), _at(x + 12, 0, 20), _at(x + 8, 0, 0), _at(x - 8, 0, 0))
        out += board(x - 11, x + 11, 0, 20, 0, 6 + side, True) if head == "panel" else [_path(leg, _shade(base, 0.12), 2), _dim(leg, 0.12)]
    if head == "shaker":
        return [*out, *board(-half, half, 15, 52, 0, 4)]
    out += board(-half, half, 12, 74, 0, 4)
    wide = (2 * half - 56) / 3
    for i in range(3):
        x = -half + 18 + i * (wide + 10)
        (ax, ay), (bx, by) = _at(x, 0, 63), _at(x + wide, 0, 23)
        out += [_line(_face(x, x + wide, 23, 63), 1.6), *wood_finish.sunk(ax, ay, bx - ax, by - ay)]
    return [*out, *board(-half - 3, half + 3, 70, 80, 0, 8)]


def _bars(half: float, t: float, z0: float, z1: float, n: int, paint: str) -> list[str]:
    """One end of a metal bed: spindles between two rails, and two posts under round finials."""
    near = 1 / (1 + _DEEP * t)
    out = []
    for i in range(n):
        x = -half + 2 * half * (i + 1) / (n + 1)
        out.append(_tube(*_at(x, t, z1 - 6), *_at(x, t, z0), 7 * near, paint))
        out.append(_ball(*_at(x, t, (z0 + z1) / 2 + 8), 6 * near, paint))
    out += [_tube(*_at(-half, t, z), *_at(half, t, z), 10 * near, paint) for z in (z0, z1 - 6)]
    for side in (-1, 1):
        out.append(_tube(*_at(side * half, t, z1 + 2), *_at(side * half, t, 0 if t == 0 else 30), 14 * near, paint))
        out.append(_ball(*_at(side * half, t, z1 + 12), 10 * near, paint))
    return out


def _tufts(points: list[Point], fill: Fill) -> list[str]:
    """Buttons pulled into the padding, each with the creases that run from it."""
    out = []
    for x, y in points:
        out += [
            _line(f"M{x:.1f},{y:.1f} L{x - 14:.1f},{y - 13:.1f} M{x:.1f},{y:.1f} L{x + 14:.1f},{y - 13:.1f} M{x:.1f},{y:.1f} L{x - 14:.1f},{y + 13:.1f} M{x:.1f},{y:.1f} L{x + 14:.1f},{y + 13:.1f}", 1.8, ' stroke-opacity=".34"', _shade(fill.base, 0.6)),
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.8" fill="{_shade(fill.base, 0.22)}" stroke="{INK}" stroke-width="1.1"/>',
            f'<circle cx="{x - 1.2:.1f}" cy="{y - 1.3:.1f}" r="1.2" fill="#ffffff" fill-opacity=".7"/>',
        ]
    return out


def _soft_head(head: str, half: float, fill: Fill, padded: Callable[..., list[str]]) -> list[str]:
    """A padded headboard: buttoned with a piped edge, in upright channels, or scrolled back."""
    (ax, ay), (bx, by) = _at(-half, 1, _HEAD_TOP), _at(half, 1, 50)
    wide = bx - ax
    if head == "sleigh":
        body = f"M{ax + 9:.1f},{by:.1f} L{ax + 9:.1f},{ay + 20:.1f} L{bx - 9:.1f},{ay + 20:.1f} L{bx - 9:.1f},{by:.1f} Z"
        return [*padded(body), _dim(f"M{ax + 9:.1f},{ay + 20:.1f} L{bx - 9:.1f},{ay + 20:.1f} L{bx - 9:.1f},{ay + 34:.1f} L{ax + 9:.1f},{ay + 34:.1f} Z", 0.24), *_scroll(ax - 6, bx + 6, ay - 2, 25, padded)]
    body = f"M{ax:.1f},{by:.1f} L{ax:.1f},{ay + 18:.1f} Q{ax:.1f},{ay:.1f} {ax + 18:.1f},{ay:.1f} L{bx - 18:.1f},{ay:.1f} Q{bx:.1f},{ay:.1f} {bx:.1f},{ay + 18:.1f} L{bx:.1f},{by:.1f} Z"
    out = padded(body)
    if head == "ottoman":
        xs = [ax + wide * i / 6 for i in range(1, 6)]
        out += [_line(" ".join(f"M{x:.1f},{ay + 4:.1f} L{x:.1f},{by:.1f}" for x in xs), 2.2, ' stroke-opacity=".55"')]
        out += [_highlight(" ".join(f"M{x + 7:.1f},{ay + 9:.1f} L{x + 7:.1f},{by:.1f}" for x in [ax, *xs]), 4, 0.2)]
        return out
    rows = [[(ax + wide * (i + 0.5) / 7, ay + 24) for i in range(7)], [(ax + wide * i / 7, ay + 46) for i in range(1, 7)], [(ax + wide * (i + 0.5) / 7, ay + 68) for i in range(7)]]
    edge = f"M{ax + 8:.1f},{by:.1f} L{ax + 8:.1f},{ay + 20:.1f} Q{ax + 8:.1f},{ay + 8:.1f} {ax + 20:.1f},{ay + 8:.1f} L{bx - 20:.1f},{ay + 8:.1f} Q{bx - 8:.1f},{ay + 8:.1f} {bx - 8:.1f},{ay + 20:.1f} L{bx - 8:.1f},{by:.1f}"
    return [*out, *_tufts([p for row in rows for p in row], fill), _line(edge, 2, ' stroke-opacity=".55"'), _highlight(f"M{ax + 20:.1f},{ay + 4:.1f} L{bx - 24:.1f},{ay + 4:.1f}", 2.4, 0.45)]


def _scroll(x0: float, x1: float, y: float, h: float, padded: Callable[..., list[str]]) -> list[str]:
    """The roll along the top of a sleigh bed's end, its spiral seen at each side."""
    roll = f"M{x0 + h / 2:.1f},{y:.1f} L{x1 - h / 2:.1f},{y:.1f} A{h / 2:.1f},{h / 2:.1f} 0 0 1 {x1 - h / 2:.1f},{y + h:.1f} L{x0 + h / 2:.1f},{y + h:.1f} A{h / 2:.1f},{h / 2:.1f} 0 0 1 {x0 + h / 2:.1f},{y:.1f} Z"
    out = [*padded(roll), _dim(f"M{x0 + 6:.1f},{y + h * 0.66:.1f} L{x1 - 6:.1f},{y + h * 0.66:.1f} L{x1 - h / 2:.1f},{y + h:.1f} L{x0 + h / 2:.1f},{y + h:.1f} Z", 0.2)]
    for x, way in ((x0 + h / 2, 1), (x1 - h / 2, -1)):
        r = h / 2
        out.append(_line(f"M{x:.1f},{y:.1f} Q{x + way * r * 1.1:.1f},{y + r:.1f} {x:.1f},{y + h - 3:.1f} Q{x - way * r * 0.7:.1f},{y + r:.1f} {x:.1f},{y + r * 0.6:.1f} Q{x + way * r * 0.4:.1f},{y + r:.1f} {x:.1f},{y + r * 1.2:.1f}", 1.8))
    return [*out, _highlight(f"M{x0 + h:.1f},{y + h * 0.24:.1f} L{x1 - h:.1f},{y + h * 0.24:.1f}", 3.4, 0.5)]


def _soft_foot(head: str, half: float, fill: Fill, padded: Callable[..., list[str]]) -> list[str]:
    """The foot end of a padded bed: a rail on turned feet, an ottoman's deep box with the seam it
    lifts at and its pull, or a sleigh's scrolled board."""
    (ax, _), (bx, floor) = _at(-half, 0, 0), _at(half, 0, 0)
    if head == "sleigh":
        y = _at(0, 0, 84)[1]
        body = _face(-half + 6, half - 6, 6, 74)
        return [*padded(body), *_scroll(ax - 1, bx + 1, y, 27, padded), _line(f"M{ax + 14:.1f},{floor - 18:.1f} L{bx - 14:.1f},{floor - 18:.1f}", 1.6, ' stroke-dasharray="5 3" stroke-opacity=".6"')]
    if head == "ottoman":
        seam = _at(0, 0, 50)[1]
        return [
            *padded(_face(-half, half, 2, 66)),
            _line(f"M{ax:.1f},{seam:.1f} L{bx:.1f},{seam:.1f}", 3),
            _highlight(f"M{ax + 4:.1f},{seam + 4:.1f} L{bx - 4:.1f},{seam + 4:.1f}", 2, 0.4),
            _path(f"M184,{seam - 7:.1f} L216,{seam - 7:.1f} L216,{seam + 20:.1f} Q200,{seam + 30:.1f} 184,{seam + 20:.1f} Z", _shade(fill.base, 0.3), 1.8),
            _line(f"M189,{seam + 16:.1f} Q200,{seam + 23:.1f} 211,{seam + 16:.1f}", 1.2, ' stroke-dasharray="3 2"', _tint(fill.base, 0.5)),
        ]
    feet = [
        part
        for side in (-1, 1)
        for foot in (_quad(_at(side * (half - 22) - 10, 0, 18), _at(side * (half - 22) + 10, 0, 18), _at(side * (half - 22) + 6, 0, 0), _at(side * (half - 22) - 6, 0, 0)),)
        for part in (_path(foot, "#6b4a2e", 2), _dim(foot, 0.16))
    ]
    (_, top), (_, low) = _at(0, 0, 54), _at(0, 0, 14)
    return [*feet, *padded(_face(-half, half, 14, 54)), _line(f"M{ax + 5:.1f},{top + 7:.1f} L{bx - 5:.1f},{top + 7:.1f} M{ax + 5:.1f},{low - 6:.1f} L{bx - 5:.1f},{low - 6:.1f}", 1.5, ' stroke-dasharray="5 3" stroke-opacity=".6"')]


# --------------------------------------------------------------------------
# Bedding
# --------------------------------------------------------------------------


def _pillow(x0: float, x1: float, t: float, z0: float, z1: float, color: str) -> str:
    """A plump pillow leaning on the headboard, between ``x0`` and ``x1``."""
    (ax, ay), (bx, by) = _at(x0, t, z1), _at(x1, t, z0)
    mx, my = (ax + bx) / 2, (ay + by) / 2
    d = f"M{ax:.1f},{ay + 2:.1f} Q{mx:.1f},{ay - 9:.1f} {bx:.1f},{ay + 2:.1f} Q{bx + 5:.1f},{my:.1f} {bx - 1:.1f},{by:.1f} Q{mx:.1f},{by + 6:.1f} {ax + 1:.1f},{by:.1f} Q{ax - 5:.1f},{my:.1f} {ax:.1f},{ay + 2:.1f} Z"
    return '<g class="pillow">' + "".join([
        *_shaded(d, color, _LIGHT, 2),
        _dim(f"M{ax + 1:.1f},{by:.1f} Q{mx:.1f},{by + 6:.1f} {bx - 1:.1f},{by:.1f} Q{mx:.1f},{by - 9:.1f} {ax + 1:.1f},{by:.1f} Z", 0.14),
        _line(f"M{ax + 3:.1f},{ay + 5:.1f} Q{ax + 10:.1f},{ay + 9:.1f} {ax + 15:.1f},{ay + 16:.1f} M{bx - 3:.1f},{ay + 5:.1f} Q{bx - 10:.1f},{ay + 9:.1f} {bx - 15:.1f},{ay + 16:.1f}", 1.1, ' stroke-opacity=".4"'),
    ]) + "</g>"  # fmt: skip


def _bedding(half: float, size: str, hem: float) -> list[str]:
    """A white duvet over the mattress, its edge turned back from the sheet, hanging to ``hem``
    over the foot end, and the ``size``'s pillows against the headboard."""
    z = 100.0
    row, second = PILLOWS[size]
    span = half - 12
    wide = 2 * span / row
    pillows = []
    if second:
        pillows += [_pillow(-span + i * span + 3, -span + (i + 1) * span - 3, 0.97, z, z + 62, "#eef0f2") for i in range(2)]
    pillows += [_pillow(-span + i * wide + 2, -span + (i + 1) * wide - 2, 0.9, z - 6, z + 40, "#ffffff") for i in range(row)]
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = _at(-half, 0.74, z), _at(half, 0.74, z), _at(half + 1, 0, z), _at(-half - 1, 0, z)
    low = _at(0, 0, hem)[1]
    spread = f"M{ax:.1f},{ay:.1f} Q200,{ay - 4:.1f} {bx:.1f},{by:.1f} Q{(bx + cx) / 2 + 4:.1f},{(by + cy) / 2:.1f} {cx:.1f},{cy:.1f} Q200,{cy + 7:.1f} {dx:.1f},{dy:.1f} Q{(ax + dx) / 2 - 4:.1f},{(ay + dy) / 2:.1f} {ax:.1f},{ay:.1f} Z"
    steps = 6
    run = (cx - dx) / steps
    wave = " ".join(f"Q{cx - (i + 0.5) * run:.1f},{low + (7 if i % 2 else -3):.1f} {cx - (i + 1) * run:.1f},{low:.1f}" for i in range(steps))
    drop = f"M{dx:.1f},{dy:.1f} Q200,{cy + 7:.1f} {cx:.1f},{cy:.1f} L{cx:.1f},{low:.1f} {wave} Z"
    folds = "".join(
        _dim(f"M{dx + (cx - dx) * k:.1f},{cy + 5:.1f} Q{dx + (cx - dx) * k + 8:.1f},{(cy + low) / 2:.1f} {dx + (cx - dx) * k + 2:.1f},{low - 1:.1f} L{dx + (cx - dx) * k + 15:.1f},{low - 1:.1f} Q{dx + (cx - dx) * k + 17:.1f},{(cy + low) / 2:.1f} {dx + (cx - dx) * k:.1f},{cy + 5:.1f} Z", 0.1)
        for k in (0.14, 0.36, 0.6, 0.83)
    )
    creases = [
        _dim(f"M{200 + a * half:.1f},{y0} Q{200 + (a + b) / 2 * half:.1f},{y0 + 12} {200 + b * half:.1f},{y1} Q{200 + (a + b) / 2 * half + 6:.1f},{y0 + 28} {200 + a * half:.1f},{y0} Z", 0.09)
        for a, b, y0, y1 in ((-0.72, -0.3, 176, 222), (0.02, 0.44, 166, 196), (-0.28, 0.1, 208, 240), (0.34, 0.8, 204, 244))
    ]
    fold = _quad(_at(-half - 1, 0.8, z + 3), _at(half + 1, 0.8, z + 3), _at(half + 1, 0.62, z + 3), _at(-half - 1, 0.62, z + 3))
    (fx, fy), (gx, _) = _at(-half - 1, 0.62, z + 3), _at(half + 1, 0.62, z + 3)
    return [
        *_shaded(_top(half - 2, z - 4, 0.6, 1), SHEET, _LIGHT, 2),
        *pillows,
        *_shaded(drop, LINEN, _LIGHT, 2.4),
        _dim(drop, 0.07),
        folds,
        *_shaded(spread, LINEN, _LIGHT, 2.4),
        *creases,
        _highlight(f"M{200 - half * 0.7:.1f},{ay + 62:.1f} Q{200 - half * 0.2:.1f},{ay + 50:.1f} {200 + half * 0.3:.1f},{ay + 60:.1f}", 6, 0.9),
        *_shaded(fold, "#dfe5ec", _LIGHT, 2),
        _line(f"M{fx + 4:.1f},{fy - 5:.1f} L{gx - 4:.1f},{fy - 5:.1f}", 1.3, ' stroke-dasharray="4 3" stroke-opacity=".5"'),
        _dim(f"M{fx:.1f},{fy:.1f} L{gx:.1f},{fy:.1f} L{gx + 2:.1f},{fy + 7:.1f} L{fx - 2:.1f},{fy + 7:.1f} Z", 0.1),
    ]  # fmt: skip


def bed(paint: str, fill: Fill, head: str, size: str, finish: str) -> list[str]:
    """A made bed: its ``head`` headboard, its foot end in the same ``finish``, and white bedding."""
    if head not in HEADS:
        raise ValueError(f"unknown head {head!r}; one of {HEADS}")
    size = _size(size)
    half = _HALF * WIDTHS[size]
    defs = [_light(_LIGHT, 0.3, 0.24)]
    hem = 44.0
    if head in ("shaker", "panel"):
        board = _timber(paint, fill, finish == "painted")
        ends = _wood_head(head, half, board, fill), _wood_foot(head, half, board, fill.base)
    elif head == "spindle":
        ends = _bars(half, 1, 64, _HEAD_TOP - 10, 9, paint), _bars(half, 0, 22, 84, 9, paint)
    else:
        nap, padded = _cloth(finish, paint, fill)
        defs.append(nap)
        ends = _soft_head(head, half, fill, padded), _soft_foot(head, half, fill, padded)
    under = _face(-half + 6, half - 6, 10, 60)
    return [
        *defs,
        _shadow(200, 352, half + 2),
        f'<g class="headboard">{"".join(ends[0])}</g>',
        _path(under, _shade(fill.base, 0.55), 1.4),
        *_bedding(half - 5, size, hem),
        f'<g class="foot-end">{"".join(ends[1])}</g>',
    ]


# --------------------------------------------------------------------------
# Mattress
# --------------------------------------------------------------------------

#: The px a centimeter of a mattress's depth is drawn at.
PX_PER_CM = 4.0
MAKES = ("pocket", "coil", "foam", "orthopedic", "hybrid", "rolled", "gel")
#: A mattress alone is seen from higher up than a bed, so that its whole face shows.
_OVER, _BACK, _FAR = 899.0, -551.0, 0.34


def _lay(x: float, t: float, z: float) -> Point:
    """:func:`_at`, from the higher camera."""
    near = 1 / (1 + _FAR * t)
    return 200 + x * near, _BACK + (_OVER - z) * near


def _seams(half: float, z: float, rows: int, cols: int, diamond: bool, t1: float = 1.0) -> str:
    """Stitching over the top: diamonds, or a plain grid."""
    lines = []
    if not diamond:
        lines += [(_lay(-half, t1 * i / rows, z), _lay(half, t1 * i / rows, z)) for i in range(1, rows)]
        lines += [(_lay(half * (2 * j / cols - 1), 0, z), _lay(half * (2 * j / cols - 1), t1, z)) for j in range(1, cols)]
    else:
        for i in range(rows):
            for j in range(cols):
                x0, x1 = half * (2 * j / cols - 1), half * (2 * (j + 1) / cols - 1)
                a, b = t1 * i / rows, t1 * (i + 1) / rows
                lines += [(_lay(x0, a, z), _lay(x1, b, z)), (_lay(x1, a, z), _lay(x0, b, z))]
    return " ".join(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" for (x0, y0), (x1, y1) in lines)


def _tape(points: list[Point], color: str) -> str:
    """The piped tape sewn along an edge."""
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return _line(d, 7.5) + _line(d, 5, "", color) + _highlight(d, 1.6, 0.55)


def _label(x: float, y: float, words: list[str]) -> list[str]:
    """The woven label on the border: the size and the depth."""
    wide = 76
    return [
        _path(f"M{x - wide / 2:g},{y:g} L{x + wide / 2:g},{y:g} L{x + wide / 2:g},{y + 34:g} L{x - wide / 2:g},{y + 34:g} Z", "#fbfaf6", 1.4),
        *(
            f'<text x="{x:g}" y="{y + 14 + 14 * i:g}" font-family="Helvetica, Arial, sans-serif" font-size="{11 if len(w) < 10 else 9.5:g}" font-weight="700" text-anchor="middle" fill="{INK}">{w}</text>'
            for i, w in enumerate(words)
        ),
    ]


def slab(paint: str, fill: Fill, depth: str, size: str, make: str) -> list[str]:
    """A mattress alone, its ``depth`` drawn to scale: a quilted top with its comfort layer sewn on,
    taped edges, and a border with handles, vents and a label. ``make`` says how it is quilted."""
    if make not in MAKES:
        raise ValueError(f"unknown make {make!r}; one of {MAKES}")
    size = _size(size)
    half = _HALF * MATTRESS_WIDTHS[size]
    deep = float(depth.removesuffix("cm")) * PX_PER_CM
    layer = 26.0  # the comfort layer on top
    z = deep
    base, line = fill.base, _shade(fill.base, 0.45)
    end = 0.74 if make == "rolled" else 1.0
    corners = [_lay(-half, 0, z), _lay(half, 0, z), _lay(half, 0, z - layer), _lay(-half, 0, z - layer)]
    top = _quad(_lay(-half, end, z), _lay(half, end, z), corners[1], corners[0])
    comfort = _quad(*corners)
    front = _quad(corners[3], corners[2], _lay(half, 0, 0), _lay(-half, 0, 0))
    quilt: list[str]
    if make in ("foam", "gel"):
        waves = []
        for i in range(1, 11):
            (x0, y0), (x1, _) = _lay(-half, i * end / 11, z), _lay(half, i * end / 11, z)
            step = (x1 - x0) / 6
            waves.append(f"M{x0:.1f},{y0:.1f} " + " ".join(f"Q{x0 + (k + 0.5) * step:.1f},{y0 + (6 if k % 2 else -6):.1f} {x0 + (k + 1) * step:.1f},{y0:.1f}" for k in range(6)))
        tint = "#4f9fc4" if make == "gel" else line
        quilt = [_line(" ".join(waves), 1.8, ' stroke-opacity=".6"', tint), _highlight(" ".join(waves[::2]), 1, 0.4)]
    elif make in ("pocket", "coil"):
        rows, cols = (6, 6) if make == "pocket" else (5, 5)
        quilt = [_line(_seams(half, z, rows, cols, make == "pocket", end), 1.5, ' stroke-opacity=".5"', line)]
        for i in range(rows):
            for j in range(cols):
                x, y = _lay(half * (2 * (j + 0.5) / cols - 1), end * (i + 0.5) / rows, z)
                quilt.append(f'<ellipse class="tuft" cx="{x:.1f}" cy="{y:.1f}" rx="4.6" ry="3.2" fill="{_shade(base, 0.3)}" stroke="{INK}" stroke-width="1"/>')
                quilt.append(_highlight(f"M{x - 9:.1f},{y - 6:.1f} Q{x:.1f},{y - 9:.1f} {x + 9:.1f},{y - 6:.1f}", 1.8, 0.6))
    else:
        rows, cols = {"orthopedic": (9, 9), "hybrid": (5, 7)}.get(make, (6, 7))
        quilt = [_line(_seams(half, z, rows, cols, True, end), 1.6, ' stroke-opacity=".5"', line)]
    (lx, ly), (rx, ry), (_, by) = _lay(-half, 0, z), _lay(half, 0, z), _lay(0, 0, 0)
    border = ly + layer
    mid = (border + by) / 2
    edge = "#8fa3b5" if make == "hybrid" else "#7cc0dc" if make == "gel" else _shade(base, 0.24)
    handles = [
        part
        for x in (200 - half * 0.66, 200 + half * 0.66)
        for part in (
            _path(f"M{x - 24:.1f},{mid - 8:.1f} L{x + 24:.1f},{mid - 8:.1f} L{x + 24:.1f},{mid + 6:.1f} L{x - 24:.1f},{mid + 6:.1f} Z", edge, 1.8),
            _highlight(f"M{x - 18:.1f},{mid - 4:.1f} L{x + 18:.1f},{mid - 4:.1f}", 2, 0.5),
            _line(f"M{x - 18:.1f},{mid - 8:.1f} L{x - 18:.1f},{mid + 6:.1f} M{x + 18:.1f},{mid - 8:.1f} L{x + 18:.1f},{mid + 6:.1f}", 1.2),
        )
    ]  # fmt: skip
    gap = (half * 0.66 - 24 + 38) / 2  # the middle of the room between the label and a handle
    vents = [
        f'<circle class="vent" cx="{200 + s * gap + d:.1f}" cy="{mid:.1f}" r="3.2" fill="#c9ced4" stroke="{INK}" stroke-width="1.1"/><circle cx="{200 + s * gap + d:.1f}" cy="{mid:.1f}" r="1.2" fill="{INK}"/>'
        for s in (-1, 1)
        for d in (-5, 5)
    ]
    out = [
        _light(_LIGHT, 0.36, 0.26),
        _shadow(200, by + 2, half + 4),
        '<g data-part="border">',
        *_shaded(front, _tint(base, 0.12), _LIGHT),
        _dim(front, 0.07),
        _line(f"M{lx + 6:.1f},{by - 10:.1f} L{rx - 6:.1f},{by - 10:.1f} M{lx + 6:.1f},{border + 9:.1f} L{rx - 6:.1f},{border + 9:.1f}", 1.3, ' stroke-dasharray="5 3" stroke-opacity=".6"', line),
        *handles,
        *([] if make in ("foam", "gel") else vents),
        *_label(200, mid - 17, [size.upper(), depth.replace("cm", " cm")]),
        _tape([(lx, by), (rx, by)], edge),
        "</g>",
        '<g data-part="comfort-layer">',
        *_shaded(comfort, paint, _LIGHT),
        _quilt(f"M{lx + 4:.1f},{ly + layer / 2:.1f} L{rx - 4:.1f},{ly + layer / 2:.1f}", 1.4),
        _tape([(lx, border), (rx, border)], edge),
        *_shaded(top, paint, _LIGHT),
        *quilt,
        "</g>",
        _tape([_lay(-half, end, z), (lx, ly), (rx, ry), _lay(half, end, z)], edge),
    ]  # fmt: skip
    if make == "rolled":
        return [*out, *_curl(half, z, end, paint, fill, edge)]
    return [*out, _tape([_lay(-half, 1, z), _lay(half, 1, z)], edge)]


def _curl(half: float, z: float, t: float, paint: str, fill: Fill, edge: str) -> list[str]:
    """The head end of a mattress sold rolled, still curled up as it opens."""
    (x0, y), (x1, _) = _lay(-half, t, z), _lay(half, t, z)
    r = 31.0
    cy = y - r + 8
    roll = f"M{x0:.1f},{cy - r:.1f} L{x1:.1f},{cy - r:.1f} A12,{r:g} 0 0 1 {x1:.1f},{cy + r:.1f} L{x0:.1f},{cy + r:.1f} A12,{r:g} 0 0 1 {x0:.1f},{cy - r:.1f} Z"
    cap = f"M{x1:.1f},{cy - r:.1f} A12,{r:g} 0 0 1 {x1:.1f},{cy + r:.1f} A12,{r:g} 0 0 1 {x1:.1f},{cy - r:.1f} Z"
    return [
        '<g class="roll">',
        _round("bed-roll", 0.4, 0.36).replace('x2="1" y2="0"', 'x2="0" y2="1"'),
        _path(roll, paint, 2.6),
        f'<path d="{roll}" fill="url(#bed-roll)"/>',
        _line(" ".join(f"M{x0 + (x1 - x0) * k / 8:.1f},{cy - r + 2:.1f} Q{x0 + (x1 - x0) * k / 8 - 8:.1f},{cy:.1f} {x0 + (x1 - x0) * k / 8:.1f},{cy + r - 2:.1f}" for k in range(1, 8)), 1.5, ' stroke-opacity=".45"', _shade(fill.base, 0.45)),
        _path(cap, _tint(fill.base, 0.4), 2.2),
        _line(f"M{x1 - 1:.1f},{cy - r + 9:.1f} Q{x1 + 9:.1f},{cy:.1f} {x1:.1f},{cy + r - 9:.1f} Q{x1 - 7:.1f},{cy:.1f} {x1:.1f},{cy - 8:.1f} Q{x1 + 4:.1f},{cy:.1f} {x1:.1f},{cy + 6:.1f}", LW_DETAIL, "", edge),
        "</g>",
    ]
