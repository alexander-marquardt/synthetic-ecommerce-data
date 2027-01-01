"""A desk drawn as the furniture it is, in its own stated size (gen#1418).

:data:`DRAWINGS` holds the look :mod:`home_piece_looks` gives a Desk. The desk is laid out in
centimeters, its stated width, height and depth, and drawn from in front and a little above and to
the right, as the kit's chests and cabinets are (:func:`.wood_finish.carcass`). So a wide desk is
long and low and a narrow one is compact, and two desks can be told apart by their width.

A rectangular desk is a writing desk: a top on its legs, a rail under its front edge, a back board
that closes the kneehole, and its drawers. One drawer sits over an open bay, and two or three fill a
pedestal; four, or those of a desk :data:`LONG` or longer, stand in two pedestals. An L-shaped desk is a corner desk: its return
(``class="return"``) comes forward at the right, and its drawers stand at the left.

The record's color says what it is made of: a wood tone is grained timber (:mod:`.wood_finish`),
silver and gold are brushed metal, and any other color is a satin paint with no grain.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from dataclasses import dataclass

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail import wood_finish as wood
from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    Fill,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import METAL, _dim, _lit, _quad, _rect
from synthetic_ecommerce_data.domains.retail.kit_home_furniture import _valid

#: The colors that are a wood's own, and those that are a metal's. Any other is painted.
TIMBERS = frozenset({"#c9a06a", "#b07a43", "#5e3b25"})
METALS = frozenset({"#b9bcc0", "#c9a24a"})
#: The product area, less the outline's own width: its width, its height, its middle.
ROOM = (341.0, 325.0)
MIDDLE = (200.0, 194.0)
#: In centimeters: a top's thickness, a leg's width, the rail under a top, a pedestal's width and
#: the gap under a board that stops short of the floor.
TOP, LEG, RAIL, PEDESTAL, GAP = 4.0, 6.0, 8.0, 46.0, 4.0
#: A desk this long in centimeters stands on two pedestals when it has drawers for both.
LONG = 150.0


@dataclass(frozen=True)
class View:
    """Where a point of the desk, in centimeters (across, back from the front edge, up), is drawn."""

    scale: float
    x: float
    y: float
    right: float
    up: float

    def at(self, across: float, back: float, up: float) -> tuple[float, float]:
        return (
            self.x + self.scale * (across + self.right * back),
            self.y - self.scale * (up + self.up * back),
        )


def view(width: float, height: float, depth: float, reach: float = 0.0) -> View:
    """The view that fits a desk in :data:`ROOM`, its return reaching ``reach`` forward. A long desk
    is seen from higher up and from nearer its middle than a short one."""
    deep = depth + reach
    right = 0.14 - 0.11 * min(max((width - 110) / 40, 0), 1)
    across = width + right * deep
    up = min(max((across * ROOM[1] / ROOM[0] - height) / deep, 0.3), 0.55)
    tall = height + up * deep
    scale = min(ROOM[0] / across, ROOM[1] / tall)
    left, floor = MIDDLE[0] - scale * across / 2, MIDDLE[1] + scale * tall / 2
    return View(scale, left + scale * right * reach, floor - scale * up * reach, right, up)


@dataclass(frozen=True)
class Maker:
    """Draws a desk's boards in one color and material, seen as ``view`` sees them."""

    view: View
    paint: str
    #: How high the underside of the desk's top lies.
    top: float

    def finish(self, x: float, y: float, w: float, h: float, seed: int, upright: bool) -> list[str]:
        """What the material shows on a board: a timber's grain, a metal's brushing, or nothing."""
        if self.paint in TIMBERS:
            return [(wood.upright_grain if upright else wood.grain)(x, y, w, h, self.paint, seed)]
        if self.paint in METALS:
            rows = " ".join(f"M{x + 2:.1f},{y + k:.1f} L{x + w - 2:.1f},{y + k:.1f}" for k in range(3, int(h) - 1, 4))
            return [_line(rows, 1.2, ' class="brushed" stroke-opacity=".3"', "#ffffff")]
        return []

    def front(self, x0: float, x1: float, z0: float, z1: float, back: float = 0.0, seed: int = 0, dark: float = 0.0, cls: str = "") -> list[str]:
        """A board that faces the viewer."""
        (a, b), (c, d) = self.view.at(x0, back, z1), self.view.at(x1, back, z0)
        upright = d - b > c - a
        return [
            _rect(a, b, c - a, d - b, _shade(self.paint, dark) if dark else self.paint, LW_DETAIL, rx=1.5, cls=cls),
            *self.finish(a, b, c - a, d - b, seed, upright),
            wood.sheen(a, b, c - a, d - b, 1.5),
        ]

    def side(self, x: float, y0: float, y1: float, z0: float, z1: float) -> list[str]:
        """A board's right side, turned from the light."""
        at = self.view.at
        d = _quad(at(x, y0, z1), at(x, y1, z1), at(x, y1, z0), at(x, y0, z0))
        return [_path(d, _shade(self.paint, 0.22), LW_DETAIL)]

    def post(self, x: float, back: float) -> list[str]:
        """A straight leg, square in section."""
        return [*self.side(x + LEG, back, back + LEG, 0, self.top), *self.front(x, x + LEG, 0, self.top, back, cls="leg")]


def _surface(make: Maker, corners: list[tuple[float, float]], height: float) -> list[str]:
    """The top: its surface, its front edges and its right end. ``corners`` are its plan, from the
    back left round to the front left."""
    at = make.view.at
    d = _quad(*(at(x, y, height) for x, y in corners))
    lit = _tint(make.paint, 0.14)
    left, right = min(x for x, _ in corners), max(x for x, _ in corners)
    front, back = min(y for _, y in corners), max(y for _, y in corners)
    shelf = corners[-1][1]  # where the front edge of the left part lies
    out = [_path(d, lit, LW), f'<path d="{d}" fill="url(#desk-top)"/>']
    rows = []
    for k in range(1, 9):
        y = front + (back - front) * k / 9
        start = left if y > shelf else next(x for x, edge in corners if edge == front and x < right)
        (x0, y0), (x1, y1) = at(start + 2, y, height), at(right - 2, y, height)
        bow = 0 if make.paint in METALS else 2.5 if k % 2 else -2.5
        rows.append(f"M{x0:.1f},{y0:.1f} C{x0 + (x1 - x0) * 0.3:.1f},{y0:.1f} {x0 + (x1 - x0) * 0.4:.1f},{y0 + bow:.1f} {x0 + (x1 - x0) * 0.55:.1f},{y0 + bow:.1f} S{x1 - 20:.1f},{y1:.1f} {x1:.1f},{y1:.1f}")
    if make.paint in TIMBERS:
        ink = _tint(make.paint, 0.3) if make.paint == "#5e3b25" else _shade(make.paint, 0.38)
        out.append(_line(" ".join(rows), 1.1, ' class="grain" stroke-opacity=".4"', ink))
    elif make.paint in METALS:
        out.append(_line(" ".join(rows), 1.4, ' class="brushed" stroke-opacity=".4"', "#ffffff"))
    if make.paint in TIMBERS:
        return out
    (a, b), (c, e) = at(left + (right - left) * 0.08, back - 3, height), at(left + (right - left) * 0.3, back - 3, height)
    (g, h), (i, j) = at(left + (right - left) * 0.2, shelf + 3, height), at(left + (right - left) * 0.04, shelf + 3, height)
    out.append(_lit(_quad((a, b), (c, e), (g, h), (i, j)), 0.16))
    return out


def _edge(make: Maker, x0: float, x1: float, y: float, height: float) -> list[str]:
    """The front edge of the top, rounded: light along it above, and the shade it throws below."""
    (a, b), (c, d) = make.view.at(x0, y, height), make.view.at(x1, y, height - TOP)
    return [
        _dim(_quad((a + 2, d), (c - 1, d), (c - 1, d + 7), (a + 2, d + 7)), 0.26),
        *make.front(x0, x1, height - TOP, height, y, 5, cls="edge"),
        _line(f"M{a + 2:.1f},{b + 2:.1f} L{c - 2:.1f},{b + 2:.1f}", 2, ' stroke-opacity=".55"', "#ffffff"),
    ]


def _drawers(make: Maker, x0: float, x1: float, z0: float, z1: float, count: int, seed: int) -> list[str]:
    """``count`` drawer fronts (``class="drawer"``) one over another, each with its bar handle."""
    (a, b), (c, d) = make.view.at(x0, 0, z1), make.view.at(x1, 0, z0)
    out, each = [], (d - b - 4) / count
    for k in range(count):
        x, y, w, h = a + 4, b + 4 + k * each, c - a - 8, each - 5
        front = wood.panel(x, y, w, h, make.paint, "drawer", seed=seed + k)
        out += [part for part in front if make.paint in TIMBERS or 'class="grain"' not in part]
        if make.paint in METALS:
            out += make.finish(x + 3, y + 2, w - 6, h - 4, k, False)
        out += wood.handle(x + w / 2, y + h / 2, min(46, w * 0.5))
    return out


def _pedestal(make: Maker, x0: float, x1: float, depth: float, count: int, bay: bool, seed: int) -> list[str]:
    """A pedestal of ``count`` drawers under the top, down to short feet. One with a ``bay`` holds
    its drawer over an open space with one shelf."""
    under = make.top
    out = [*make.side(x1, 1, depth - 2, GAP, under), *make.front(x0, x1, GAP, under, 0, seed)]
    split = under - (under - GAP) * 0.34 if bay else GAP
    out += _drawers(make, x0, x1, split, under, count, seed)
    if bay:
        (a, b), (c, d) = make.view.at(x0 + 3, 0, split - 1), make.view.at(x1 - 3, 0, GAP + 3)
        shelf = (b + d) / 2
        out += [_rect(a, b, c - a, d - b, _shade(make.paint, 0.3), LW_DETAIL), wood.shaded_bay(a, b, c - a, d - b)]
        out += [_rect(a, shelf, c - a, 6, make.paint, LW_DETAIL), _dim(_quad((a, shelf + 6), (c, shelf + 6), (c, shelf + 13), (a, shelf + 13)), 0.3)]
    return out


def _leg(make: Maker, legs: str, x: float, back: float, depth: float) -> list[str]:
    """One end's leg: a straight post, a board as deep as the desk, or a hairpin of bent rod."""
    if legs == "straight":
        return make.post(x, back)
    if legs == "panel":
        if back:
            return []
        return [*make.side(x + LEG, 0, depth, 0, make.top), *make.front(x, x + LEG, 0, make.top)]
    (a, b), (c, d), (e, f) = (make.view.at(x + dx, back, z) for dx, z in ((-1, make.top), (LEG / 2, 0), (LEG + 3, make.top)))
    pin = f"M{a:.1f},{b:.1f} L{c - 2:.1f},{d - 2:.1f} L{c + 2:.1f},{d - 2:.1f} L{e:.1f},{f:.1f}"
    return [_line(pin, 5.5, "", METAL), _line(pin, 1.6, ' stroke-opacity=".6"', "#ffffff")]


def built(
    paint: str, fill: Fill, label: str | None, outline: str = "rectangular", drawers: str = "2",
    legs: str = "straight", width: str = "120", height: str = "75", depth: str = "60",
) -> list[str]:  # fmt: skip
    """A desk ``width`` by ``height`` by ``depth`` centimeters, with exactly ``drawers`` drawers."""
    _valid("desk", outline=outline, drawers=drawers, legs=legs)
    w, h, d, n = float(width), float(height), float(depth), int(drawers)
    corner = outline == "l_shaped"
    reach = min(max(w * 0.6, 50), 115) if corner else 0.0
    make = Maker(view(w, h, d, reach), fill.base, h - TOP)
    at, under = make.view.at, h - TOP
    wide = min(PEDESTAL, w * 0.36)
    near = n // 2 if n == 4 or w >= LONG else 0  # the drawers of a second pedestal, at the left
    far = d - LEG
    (fx, fy), (gx, _) = at(0, -reach, 0), at(w, d, 0)
    out = [wood.DEFS, DEFS, ground_shadow.ellipse((fx + gx) / 2, fy, (gx - fx) / 2, 8)]
    out += [*_leg(make, legs, 0, far, d), *_leg(make, legs, w - LEG, far, d)]
    # the back board closes the kneehole, in the shade of the top
    out += make.front(LEG, w - LEG, 1, under, d - 2, 3, 0.14, "back")
    (a, b), (c, e) = at(LEG, d - 2, under), at(w - LEG, d - 2, 1)
    out.append(wood.shaded_bay(a, b, c - a, e - b))
    if not corner:
        out += make.side(w - 1, LEG, far, under - RAIL, under)
    out += _leg(make, legs, 0, 0, d)
    out += make.front(LEG, w - LEG, under - RAIL, under, 1, 7, 0.05)
    left, right = LEG, w - LEG - wide
    for x, count in ((left, n if corner else near), (right, 0 if corner else n - near)):
        if count:
            out += _pedestal(make, x, x + wide, d, count, count == 1, 11 + int(x))
    if corner:
        out += _return(make, w, d, reach, legs)
        arm = w - _arm(w)
        out += _surface(make, [(0, d), (w, d), (w, -reach), (arm, -reach), (arm, 0), (0, 0)], h)
        out += [*make.side(w, -reach, d, under, h), *_edge(make, 0, arm, 0, h), *_edge(make, arm, w, -reach, h)]
    else:
        out += _leg(make, legs, w - LEG, 0, d)
        out += _surface(make, [(0, d), (w, d), (w, 0), (0, 0)], h)
        out += [*make.side(w, 0, d, under, h), *_edge(make, 0, w, 0, h)]
    return out


def _arm(width: float) -> float:
    """How wide a corner desk's return is."""
    return min(50.0, width * 0.42)


def _return(make: Maker, w: float, d: float, reach: float, legs: str) -> list[str]:
    """The return of a corner desk, which comes forward at the right on legs of its own, closed by
    a board at its end and along its outer side."""
    x = w - _arm(w)
    out = ['<g class="return">', *make.side(w - 1, -reach + LEG, d - LEG, GAP, make.top)]
    out += make.front(x + 1, w - 1, GAP, make.top, -reach + 1, 9, 0.06)
    for left in (x, w - LEG):
        out += _leg(make, legs, left, -reach, d + reach)
    return [*out, "</g>"]


#: The light across a top, brightest at its back left.
DEFS = (
    '<linearGradient id="desk-top" x1="0" y1="0" x2="1" y2=".6">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".34"/>'
    '<stop offset=".5" stop-color="#ffffff" stop-opacity=".06"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".14"/></linearGradient>'
)

DRAWINGS = {"built desk": built}
