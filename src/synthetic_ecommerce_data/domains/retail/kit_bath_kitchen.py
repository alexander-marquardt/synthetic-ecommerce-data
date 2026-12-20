"""Own-kind shapes for the bath and kitchen types the kit could not draw (gen#1022, slice 4).

Floor and wall tile, bathroom vanities, cabinet and drawer pulls, bathroom sink faucets, bathroom
storage and kitchen canisters, each in the kit's house style with the record's fill on the product
itself. Tile and pulls are flat front drawings; the other four are seen from in front and a little
above, lit from the left, and fill half the product area (gen#1372). Each is drawn from the
attributes a record states, as slices 1 and 2's shapes (:mod:`kit_home_furniture`,
:mod:`kit_storage_furniture`) are: the variant axis that changes how the piece looks is a param,
and the drawn count of sinks, doors, drawers, handles, shelves and canisters is the stated count.

============  ==============================================  ==================================
shape         draws                                           params
============  ==============================================  ==================================
tile          a panel of tiles in their grout: square,        form, pattern, surface, grout
              subway (brick bond) or hexagon, plain, veined
              or with a motif, matte or with a gloss sheen
vanity        a bathroom vanity: vessel basins on a           sinks, doors, drawers, mount
              worktop, drawers over doors (neither: an open
              shelf of towels), on legs or hung on the wall
cabinet_pull  one pull on a cabinet door: a bar, a cup, a     style, size, backplate
              knob, a ring or an edge lip, with or without
              a backplate
sink_faucet   a basin tap on a worktop or on the wall: an     handles, spout, mount
              arc, straight or waterfall spout, a single
              lever or two handles
bath_storage  a bathroom unit: a tower, an over-the-toilet    form, shelves, cabinet
              unit or a wall unit, its open shelves of
              towels and bottles, a door or a mirror door
canister      a row of kitchen canisters, tallest first:      count, body, lid
              glazed, glass (its contents show) or metal,
              with a flat, domed or wooden lid
============  ==============================================  ==================================

:data:`PARAMS` is each shape's table of params and the values it draws; any other value is refused
with a ``ValueError`` naming the param. A White piece reads white (gen#226): what stands on a
shelf (towels, bottles, a canister's contents) is drawn in the kit's book colors and the metal
parts in its metal, and what the product is drawn against (a worktop, a door, a toilet, grout)
stays light.

``drawings.render`` (:mod:`synthetic_ecommerce_data.drawings`) is the public call that draws
these shapes in a finish, and the built templates draw each of them (gen#1093).
"""

# ruff: noqa: E501 -- param tables and SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import (
    BOOKS,
    GLASS,
    METAL,
    _cabinet,
    _dim,
    _drawer_fronts,
    _front,
    _grain,
    _knob,
    _legs,
    _lit,
    _quad,
    _rect,
    _side,
)
from synthetic_ecommerce_data.domains.retail.kit_home_furniture import FLOOR, _group, _slab
from synthetic_ecommerce_data.domains.retail.kit_storage_furniture import _bottle, _doors

#: Each shape's params and the values it draws, in the order a picker would list them.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "tile": {"form": ("square", "subway", "hexagon"), "pattern": ("plain", "veined", "motif"), "surface": ("matte", "gloss"), "grout": ("light", "dark")},
    "vanity": {"sinks": ("1", "2"), "doors": ("0", "1", "2", "3", "4"), "drawers": ("0", "1", "2", "3"), "mount": ("floor", "wall")},
    "cabinet_pull": {"style": ("bar", "cup", "knob", "ring", "edge"), "size": ("small", "medium", "large"), "backplate": ("no", "yes")},
    "sink_faucet": {"handles": ("1", "2"), "spout": ("arc", "straight", "waterfall"), "mount": ("deck", "wall")},
    "bath_storage": {"form": ("tower", "over_toilet", "wall"), "shelves": ("2", "3", "4"), "cabinet": ("none", "door", "mirror")},
    "canister": {"count": ("1", "2", "3", "4"), "body": ("ceramic", "glass", "metal"), "lid": ("flat", "dome", "wood")},
}  # fmt: skip

#: What a product is drawn against, kept light so a White piece still reads white.
COUNTER = "#ece9e4"
PORCELAIN = "#f6f5f1"
DOOR = "#ebe6dc"
GROUT = {"light": "#e3dfd6", "dark": "#5b5750"}
WOOD_LID = "#c8a06a"
WHITE = "#ffffff"


def _valid(kind: str, /, **given: str) -> None:
    """Refuse a value the shape does not draw, naming the param."""
    for key, value in given.items():
        if value not in PARAMS[kind][key]:
            raise ValueError(f"unknown {kind} {key} {value!r}; one of {PARAMS[kind][key]}")


def _cls(element: str, cls: str) -> str:
    """``element`` (one ``<path>`` or ``<rect>``) with ``class="cls"``."""
    tag = element.split(" ", 1)[0]
    return element.replace(tag, f'{tag} class="{cls}"', 1)


def _box(x: float, y: float, w: float, h: float) -> str:
    return f"M{x:.1f},{y:.1f} L{x + w:.1f},{y:.1f} L{x + w:.1f},{y + h:.1f} L{x:.1f},{y + h:.1f} Z"


def _sheen(x: float, y: float, length: float, width: float = 2.5, cls: str = "sheen") -> str:
    """A short white highlight stroke: a glazed or polished surface."""
    return _line(f"M{x:.1f},{y:.1f} L{x + length:.1f},{y:.1f}", width, f' class="{cls}" stroke-opacity=".8"', WHITE)


def _tiles(form: str, x0: float, y0: float, s: float) -> list[tuple[str, float, float, float, float]]:
    """``(path, x, y, w, h)`` of each tile laid in the ``s``-square panel at (x0, y0)."""
    gap = 4
    out = []
    if form == "square":
        t = s / 4
        for r in range(4):
            for c in range(4):
                x, y = x0 + c * t + gap / 2, y0 + r * t + gap / 2
                out.append((_box(x, y, t - gap, t - gap), x, y, t - gap, t - gap))
    elif form == "subway":  # brick bond: every other row starts half a tile across
        tw, th = s / 4, s / 8
        for r in range(8):
            x = -tw / 2 if r % 2 else 0.0
            while x < s:
                a, b = max(0.0, x), min(s, x + tw)
                if b - a > gap:
                    bx, by = x0 + a + gap / 2, y0 + r * th + gap / 2
                    out.append((_box(bx, by, b - a - gap, th - gap), bx, by, b - a - gap, th - gap))
                x += tw
    else:  # hexagon, pointy side up, in a honeycomb
        r = 26.0
        dx, dy = math.sqrt(3) * r, 1.5 * r
        row, cy = 0, y0 + r
        while cy + r <= y0 + s:
            cx = x0 + dx / 2 + (dx / 2 if row % 2 else 0)
            while cx + dx / 2 <= x0 + s:
                pts = [(cx + (r - 2) * math.cos(math.radians(30 + 60 * k)), cy + (r - 2) * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
                d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts) + " Z"
                out.append((d, cx - dx / 2 + 2, cy - r + 2, dx - 4, 2 * r - 4))
                cx += dx
            row, cy = row + 1, cy + dy
    return out


def tile(paint: str, fill: Fill, label: str | None, form: str = "square", pattern: str = "plain", surface: str = "matte", grout: str = "light") -> list[str]:
    """A panel of tiles (each ``class="tile"``) set in ``grout``, its ``form`` ``square``, ``subway`` in a
    brick bond, or ``hexagon``; ``veined`` tiles carry a marble vein and ``motif`` ones a printed
    diamond; a ``gloss`` tile catches a highlight (``class="gloss"``, one a tile)."""
    _valid("tile", form=form, pattern=pattern, surface=surface, grout=grout)
    x0, y0, s = 64, 64, 272
    out = [_rect(x0, y0, s, s, GROUT[grout], LW)]
    for d, x, y, w, h in _tiles(form, x0, y0, s):
        out.append(_cls(_path(d, paint, LW_DETAIL), "tile"))
        cx, cy = x + w / 2, y + h / 2
        if pattern == "veined":
            out.append(_line(f"M{x + w * 0.1:.1f},{y + h * 0.3:.1f} Q{cx:.1f},{cy + h * 0.3:.1f} {x + w * 0.9:.1f},{y + h * 0.55:.1f}", 1.2, ' class="vein"', _shade(fill.base, 0.35)))
        elif pattern == "motif":
            out.append(_path(f"M{cx:.1f},{cy - h * 0.3:.1f} L{cx + w * 0.3:.1f},{cy:.1f} L{cx:.1f},{cy + h * 0.3:.1f} L{cx - w * 0.3:.1f},{cy:.1f} Z", _shade(fill.base, 0.18), 1.0))
        if surface == "gloss":
            out.append(_sheen(x + w * 0.18, y + h * 0.25, w * 0.3, cls="gloss"))
    return out


def _door_fronts(x: float, y: float, w: float, h: float, n: int, paint: str) -> list[str]:
    """``n`` doors (:func:`.kit_storage_furniture._doors`), a recessed panel in each."""
    dw = w / n
    out = _doors(x, y, w, h, n, paint)
    for i in range(n):
        dx = x + i * dw
        inset = min(20.0, dw * 0.24)
        out.insert(2 * i + 1 + i, _rect(dx + inset, y + 18, dw - 2 * inset, h - 36, _shade(paint, 0.06), 1.0, rx=1))
    return out


def _towel(cx: float, base: float, r: float, color: str) -> list[str]:
    """One rolled towel seen end on, its roll lit at the upper left."""
    cy = base - r
    return [
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{color}" stroke="{INK}" stroke-width="1"/>',
        _line(f"M{cx:.1f},{cy:.1f} Q{cx + r * 0.5:.1f},{cy - r * 0.4:.1f} {cx + r * 0.1:.1f},{cy - r * 0.6:.1f} Q{cx - r * 0.8:.1f},{cy - r * 0.5:.1f} {cx - r * 0.55:.1f},{cy + r * 0.3:.1f} Q{cx:.1f},{cy + r * 0.9:.1f} {cx + r * 0.7:.1f},{cy + r * 0.2:.1f}", 1.2, ' stroke-opacity=".6"'),
    ]


#: A vanity's cabinet (its width, height and depth), and where its top edge stands, by mount.
VANITY_UNIT = (286.0, 168.0, 40.0)

VANITY_Y = {"floor": 166.0, "wall": 146.0}


def vanity(paint: str, fill: Fill, label: str | None, sinks: str = "1", doors: str = "2", drawers: str = "0", mount: str = "floor") -> list[str]:
    """A bathroom vanity seen from in front, a little above and to the right, as the sideboard is:
    exactly ``sinks`` vessel basins (``class="basin"``), a tap behind each, on a worktop whose top
    shows; exactly ``drawers`` drawer fronts over exactly ``doors`` door fronts; with no door the
    lower part is an open shelf of rolled towels (``class="open_shelf"``). On legs (``floor``), on
    a ground shadow, or hung on the wall with none (gen#1372)."""
    _valid("vanity", sinks=sinks, doors=doors, drawers=drawers, mount=mount)
    ns, nd, nr = int(sinks), int(doors), int(drawers)
    w, h, d = VANITY_UNIT
    x0, y0 = 200 - (w + d) / 2, VANITY_Y[mount]
    y1, deck, rise = y0 + h, y0 - 14, d * 0.6
    out: list[str] = []
    if mount == "floor":
        out.append(ground_shadow.ellipse(200, FLOOR, (w + d) / 2, 8))
        out += _legs([x0 + w + d - 14], y1 - d * 0.5, FLOOR - 10, _shade(paint, 0.2), 14)
    out += [_side(x0 + w, y0, h, d, paint), _rect(x0, y0, w, h, paint), _grain(x0, y0, w, h, fill.base)]
    top = _quad((x0 - 8, deck), (x0 + d - 8, deck - rise), (x0 + w + d + 8, deck - rise), (x0 + w + 8, deck))
    out += [_path(top, COUNTER, LW_DETAIL), _lit(_quad((x0, deck - 2), (x0 + d - 6, deck - rise + 2), (x0 + w * 0.5, deck - rise + 2), (x0 + w * 0.36, deck - 2)), 0.5)]
    out.append(_path(_quad((x0 + w + 8, deck), (x0 + w + d + 8, deck - rise), (x0 + w + d + 8, deck - rise + 14), (x0 + w + 8, y0)), _shade(COUNTER, 0.15), LW_DETAIL))
    out.append(_slab(x0 - 8, deck, w + 2 * 8, 14, COUNTER))
    half = 92.0 if ns == 1 else 70.0
    sit = deck - 8  # where a basin stands: on the worktop, behind its front edge
    for i in range(ns):
        cx = x0 + d * 0.3 + w * (i + 0.5) / ns
        rim = sit - 58
        out += [_path(f"M{cx - 9:.1f},{sit - 20:.1f} L{cx - 9:.1f},{rim - 34:.1f} Q{cx - 8:.1f},{rim - 48:.1f} {cx + 8:.1f},{rim - 48:.1f} L{cx + 34:.1f},{rim - 46:.1f} Q{cx + 44:.1f},{rim - 44:.1f} {cx + 44:.1f},{rim - 22:.1f} L{cx + 30:.1f},{rim - 22:.1f} Q{cx + 30:.1f},{rim - 32:.1f} {cx + 24:.1f},{rim - 32:.1f} L{cx + 9:.1f},{rim - 32:.1f} L{cx + 9:.1f},{sit - 20:.1f} Z", METAL, LW_DETAIL), _highlight(f"M{cx - 3:.1f},{rim - 8:.1f} L{cx - 3:.1f},{rim - 36:.1f} Q{cx - 2:.1f},{rim - 42:.1f} {cx + 10:.1f},{rim - 42:.1f}", 3, 0.6)]
        out.append(_cls(_path(f"M{cx - half:.1f},{rim:.1f} Q{cx - half * 0.94:.1f},{sit:.1f} {cx - half * 0.42:.1f},{sit:.1f} L{cx + half * 0.42:.1f},{sit:.1f} Q{cx + half * 0.94:.1f},{sit:.1f} {cx + half:.1f},{rim:.1f} Z", PORCELAIN), "basin"))
        out += [_dim(f"M{cx + half * 0.3:.1f},{rim + 2:.1f} L{cx + half - 3:.1f},{rim + 2:.1f} Q{cx + half * 0.9:.1f},{sit - 2:.1f} {cx + half * 0.4:.1f},{sit - 2:.1f} L{cx + half * 0.1:.1f},{sit - 2:.1f} Q{cx + half * 0.4:.1f},{sit - 20:.1f} {cx + half * 0.3:.1f},{rim + 2:.1f} Z", 0.08), f'<ellipse cx="{cx:.1f}" cy="{rim:.1f}" rx="{half:.1f}" ry="11" fill="{_shade(PORCELAIN, 0.1)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>']
    out.append(_dim(_quad((x0 + 2, y0 + 2), (x0 + w - 2, y0 + 2), (x0 + w - 2, y0 + 8), (x0 + 2, y0 + 8)), 0.14))
    band = 46 if nr else 0
    if nr:
        out += _drawer_fronts(x0 + 4, y0 + 6, w - 8, band, nr, paint, cols=nr)
    lo = y0 + 6 + band
    if nd:
        out += [*_door_fronts(x0 + 4, lo, w - 8, y1 - lo - 4, nd, paint), *_front(x0, y0, w, h)]
    else:
        out.append(_rect(x0 + 8, lo + 4, w - 16, y1 - lo - 14, _shade(fill.base, 0.12), LW_DETAIL, cls="open_shelf"))
        out.append(_dim(_quad((x0 + 8, lo + 4), (x0 + w - 8, lo + 4), (x0 + w - 8, lo + 18), (x0 + 8, lo + 26)), 0.18))
        out += _front(x0, y0, w, h)
        r = min(30.0, (y1 - lo - 24) / 2.4)
        for k in range(4):
            out += _towel(x0 + w * (k + 0.5) / 4, y1 - 11, r, BOOKS[k % len(BOOKS)])
    if mount == "floor":
        out += _legs([x0 + 16, x0 + w - 16], y1, FLOOR, paint, 18)
    return out


def _pull(style: str, span: float, k: float, cy: float, paint: str, base: str) -> list[str]:
    """The pull itself, centered on (200, ``cy``)."""
    a, b = 200 - span / 2, 200 + span / 2
    screws = [f'<circle cx="{x:.1f}" cy="{cy:.1f}" r="3" fill="{_shade(base, 0.45)}" stroke="none"/>' for x in (a + 12, b - 12)]
    if style == "bar":
        return [_rect(a + 4, cy + 6, span, 12, _shade(DOOR, 0.15), 0, rx=6), _rect(a, cy - 7, span, 14, paint, LW_DETAIL, rx=7), *(f'<circle cx="{x:.1f}" cy="{cy:.1f}" r="9" fill="{paint}" stroke="#2b3440" stroke-width="1.6"/>' for x in (a + 12, b - 12)), *screws, _sheen(a + 20, cy - 3, span - 40)]
    if style == "cup":
        return [_rect(a + 4, cy, span, 14, _shade(DOOR, 0.15), 0, rx=4), _path(f"M{a:.1f},{cy - 12:.1f} L{b:.1f},{cy - 12:.1f} L{b:.1f},{cy + 2:.1f} Q200,{cy + 30 + 26 * k:.1f} {a:.1f},{cy + 2:.1f} Z", paint, LW_DETAIL), _path(f"M{a + 14:.1f},{cy + 2:.1f} L{b - 14:.1f},{cy + 2:.1f} Q200,{cy + 22 + 20 * k:.1f} {a + 14:.1f},{cy + 2:.1f} Z", _shade(base, 0.25), 1.0), *screws, _sheen(a + 16, cy - 7, span - 32)]
    if style == "knob":
        r = 30 * k
        return [f'<circle cx="{204:.1f}" cy="{cy + 5:.1f}" r="{r + 4:.1f}" fill="{_shade(DOOR, 0.15)}" stroke="none"/>', f'<circle cx="200" cy="{cy:.1f}" r="{r + 6:.1f}" fill="{_shade(base, 0.08)}" stroke="#2b3440" stroke-width="1.6"/>', f'<circle cx="200" cy="{cy:.1f}" r="{r:.1f}" fill="{paint}" stroke="#2b3440" stroke-width="{LW}"/>', f'<circle cx="200" cy="{cy:.1f}" r="{r * 0.6:.1f}" fill="none" stroke="{_shade(base, 0.2)}" stroke-width="1.2"/>', f'<circle cx="200" cy="{cy:.1f}" r="3" fill="{_shade(base, 0.3)}" stroke="none"/>', _line(f"M{200 - r * 0.6:.1f},{cy - r * 0.45:.1f} Q{200 - r * 0.2:.1f},{cy - r * 0.8:.1f} {200 + r * 0.2:.1f},{cy - r * 0.75:.1f}", 3, ' stroke-opacity=".8"', WHITE)]
    if style == "ring":
        r = 32 * k
        rosette = cy - r - 4
        return [f'<circle cx="203" cy="{cy + 4:.1f}" r="{r:.1f}" fill="none" stroke="{_shade(DOOR, 0.15)}" stroke-width="10"/>', f'<circle cx="200" cy="{rosette:.1f}" r="{14 * k:.1f}" fill="{paint}" stroke="#2b3440" stroke-width="1.6"/>', f'<circle cx="200" cy="{cy:.1f}" r="{r + 6:.1f}" fill="none" stroke="#2b3440" stroke-width="1.6"/>', f'<circle cx="200" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{paint}" stroke-width="10"/>', f'<circle cx="200" cy="{cy:.1f}" r="{r - 6:.1f}" fill="none" stroke="#2b3440" stroke-width="1.6"/>', f'<circle cx="200" cy="{rosette:.1f}" r="3" fill="{_shade(base, 0.4)}" stroke="none"/>', _line(f"M{200 - r * 0.7:.1f},{cy - r * 0.5:.1f} Q{200 - r * 0.3:.1f},{cy - r * 0.95:.1f} {200 + r * 0.2:.1f},{cy - r * 0.95:.1f}", 2.5, ' stroke-opacity=".8"', WHITE)]
    # edge: a lip over the door's top edge and a plate down its face
    top = 96
    return [_rect(a + 4, top + 34, span, 8, _shade(DOOR, 0.15), 0), _rect(a, top - 10, span, 16, paint, LW_DETAIL, rx=3), _rect(a + 6, top + 6, span - 12, 28, paint, LW_DETAIL, rx=2), *(f'<circle cx="{x:.1f}" cy="{top + 20:.1f}" r="3" fill="{_shade(base, 0.45)}" stroke="none"/>' for x in (a + 18, b - 18)), _sheen(a + 10, top - 5, span - 20)]


def cabinet_pull(paint: str, fill: Fill, label: str | None, style: str = "bar", size: str = "medium", backplate: str = "no") -> list[str]:
    """One pull on a cabinet door: a ``bar`` on two posts, a ``cup`` (bin) pull, a ``knob``, a
    drop ``ring`` or an ``edge`` lip over the door's top; ``size`` sets its length or diameter;
    a ``backplate`` (``class="backplate"``) behind it when it has one."""
    _valid("cabinet_pull", style=style, size=size, backplate=backplate)
    span = {"small": 112, "medium": 176, "large": 248}[size]
    k = {"small": 0.75, "medium": 1.0, "large": 1.3}[size]
    cy = 200
    out = [_rect(40, 96, 320, 220, DOOR, LW, rx=4), _rect(58, 114, 284, 184, _shade(DOOR, 0.04), LW_DETAIL, rx=2)]
    if backplate == "yes":
        if style in ("knob", "ring"):
            h = (92 if style == "knob" else 150) * k
            plate = _rect(200 - 46 * k, (cy - 46 * k) if style == "knob" else (cy - 32 * k - 30 * k), 92 * k, h, _shade(fill.base, 0.12), LW_DETAIL, rx=12, cls="backplate")
        elif style == "edge":
            plate = _rect(200 - span / 2 - 14, 104, span + 28, 44, _shade(fill.base, 0.12), LW_DETAIL, rx=4, cls="backplate")
        else:
            plate = _rect(200 - span / 2 - 22, cy - 28, span + 44, 56, _shade(fill.base, 0.12), LW_DETAIL, rx=10, cls="backplate")
        out.append(plate)
    return out + _pull(style, span, k, cy, paint, fill.base)


def _arch(cx: float, cy: float, outer: float, inner: float) -> str:
    """The upper half of a ring round (``cx``, ``cy``), in curves (the drawn-box measure reads an
    arc as a box of its radii)."""
    a, b = outer * 0.5523, inner * 0.5523
    return (
        f"M{cx - outer:.1f},{cy:.1f} C{cx - outer:.1f},{cy - a:.1f} {cx - a:.1f},{cy - outer:.1f} {cx:.1f},{cy - outer:.1f} C{cx + a:.1f},{cy - outer:.1f} {cx + outer:.1f},{cy - a:.1f} {cx + outer:.1f},{cy:.1f} "
        f"L{cx + inner:.1f},{cy:.1f} C{cx + inner:.1f},{cy - b:.1f} {cx + b:.1f},{cy - inner:.1f} {cx:.1f},{cy - inner:.1f} C{cx - b:.1f},{cy - inner:.1f} {cx - inner:.1f},{cy - b:.1f} {cx - inner:.1f},{cy:.1f} Z"
    )


def _tube(x: float, y: float, w: float, h: float, paint: str, rx: float = 3) -> list[str]:
    """An upright round bar: lit down its left, shaded down its right."""
    return [
        _rect(x, y, w, h, paint, LW_DETAIL, rx=rx),
        _lit(_quad((x + w * 0.14, y + 2), (x + w * 0.36, y + 2), (x + w * 0.36, y + h - 2), (x + w * 0.14, y + h - 2)), 0.45),
        _dim(_quad((x + w * 0.7, y + 1), (x + w - 1, y + 1), (x + w - 1, y + h - 1), (x + w * 0.7, y + h - 1)), 0.18),
    ]


#: How wide a tap's column is, and how far its spout reaches to the right of the column's middle.
TAP_W = 52.0

TAP_REACH = 150.0


def _spout(spout: str, sx: float, sy: float, pool: float, paint: str) -> list[str]:
    """The spout from the top of the column at (``sx``, ``sy``) to the right, and the water a
    waterfall pours down to ``pool``."""
    t, reach = TAP_W, TAP_REACH
    if spout == "arc":
        cx, mid = sx + reach / 2, reach / 2
        outer, inner = mid + t / 2, mid - t / 2
        return [
            _path(_arch(cx, sy, outer, inner), paint, LW_DETAIL),
            _lit(_arch(cx, sy, outer - 7, outer - 18), 0.45),
            _dim(_arch(cx, sy, inner + 12, inner + 1), 0.16),
            *_tube(sx + reach - t / 2, sy, t, 22, paint),
            *_tube(sx + reach - t / 2 - 3, sy + 22, t + 6, 14, paint),
        ]
    x0, x1 = sx - t / 2, sx + reach + t / 2
    if spout == "straight":
        return [
            _rect(x0, sy - 46, x1 - x0, 46, paint, LW_DETAIL, rx=8),
            _lit(_quad((x0 + 8, sy - 40), (x1 - 8, sy - 40), (x1 - 8, sy - 28), (x0 + 8, sy - 28)), 0.45),
            _dim(_quad((x0 + 4, sy - 13), (x1 - 4, sy - 13), (x1 - 4, sy - 1), (x0 + 4, sy - 1)), 0.16),
            *_tube(x1 - 46, sy, 34, 18, paint),
        ]
    water = _rect(x1 - 64, sy - 6, 58, pool - sy + 6, GLASS, 1.0, cls="water").replace("<rect", '<rect fill-opacity=".75"', 1)
    lip = _quad((x0, sy - 50), (x1 - 10, sy - 34), (x1, sy - 6), (x0, sy))
    return [
        water,
        _line(f"M{x1 - 50:.1f},{sy:.1f} L{x1 - 50:.1f},{pool - 4:.1f} M{x1 - 30:.1f},{sy:.1f} L{x1 - 30:.1f},{pool - 4:.1f}", 2.5, ' stroke-opacity=".8"', WHITE),
        _path(lip, paint, LW_DETAIL),
        _lit(_quad((x0 + 4, sy - 46), (x1 - 13, sy - 31), (x1 - 9, sy - 21), (x0 + 4, sy - 34)), 0.45),
        _dim(_quad((x0 + 4, sy - 13), (x1 - 4, sy - 14), (x1 - 2, sy - 7), (x0 + 4, sy - 2)), 0.16),
    ]


def _handle(cx: float, base: float, paint: str, lever: bool) -> list[str]:
    """One handle standing on ``base``: a lever reaching left, or a cross on its own stem."""
    if lever:
        bar = _quad((cx - 92, base - 64), (cx - 86, base - 78), (cx + 8, base - 50), (cx + 8, base - 26))
        return _group("handle", [*_tube(cx - 18, base - 52, 36, 52, paint, 6), _path(bar, paint, LW_DETAIL), _lit(_quad((cx - 88, base - 66), (cx - 85, base - 74), (cx + 4, base - 47), (cx + 4, base - 39)), 0.45)])
    return _group("handle", [*_tube(cx - 26, base - 16, 52, 16, paint, 4), *_tube(cx - 13, base - 58, 26, 44, paint), _rect(cx - 40, base - 76, 80, 22, paint, LW_DETAIL, rx=9), _lit(_quad((cx - 32, base - 72), (cx + 30, base - 72), (cx + 30, base - 65), (cx - 32, base - 65)), 0.45)])


def _set_in_basin(y0: float, y1: float) -> list[str]:
    """A worktop seen from above its front edge, from ``y0`` to ``y1``, its basin sunk in it."""
    lip = y1 - 18
    cy, ry = (y0 + lip) / 2 + 6, (lip - y0) / 2 - 12
    bowl = f"M110,{cy:.1f} C110,{cy - ry * 1.33:.1f} 346,{cy - ry * 1.33:.1f} 346,{cy:.1f} C346,{cy + ry * 1.33:.1f} 110,{cy + ry * 1.33:.1f} 110,{cy:.1f} Z"
    return [
        _path(_quad((54, y0), (346, y0), (372, lip), (28, lip)), COUNTER, LW_DETAIL),
        _lit(_quad((58, y0 + 3), (190, y0 + 3), (120, lip - 3), (34, lip - 3)), 0.5),
        _rect(28, lip, 344, 18, _shade(COUNTER, 0.1), LW_DETAIL),
        _path(bowl, PORCELAIN, LW_DETAIL),
        _dim(f"M122,{cy:.1f} C124,{cy - ry * 1.1:.1f} 332,{cy - ry * 1.1:.1f} 334,{cy:.1f} C300,{cy - ry * 0.5:.1f} 156,{cy - ry * 0.5:.1f} 122,{cy:.1f} Z", 0.16),
        f'<ellipse cx="228" cy="{cy + ry * 0.35:.1f}" rx="13" ry="5" fill="{METAL}" stroke="{INK}" stroke-width="1"/>',
    ]


def sink_faucet(paint: str, fill: Fill, label: str | None, handles: str = "1", spout: str = "arc", mount: str = "deck") -> list[str]:
    """A basin tap seen close up, lit from the left (gen#1372): on a worktop (``deck``: a column on
    its base, over the basin sunk in front of it) or on the ``wall`` over a wall-hung basin; an
    ``arc``, ``straight`` or ``waterfall`` spout; exactly ``handles`` handles (``class="handle"``):
    one lever, or two cross handles either side."""
    _valid("sink_faucet", handles=handles, spout=spout, mount=mount)
    if mount == "deck":
        cx, foot = 148.0, 264.0
        sy = {"arc": 140.0, "straight": 112.0, "waterfall": 116.0}[spout]
        out = _set_in_basin(234, 358)
        out += _spout(spout, cx, sy, 296, paint)
        out += [*_tube(cx - TAP_W / 2, sy, TAP_W, foot - 12 - sy, paint), *_tube(cx - 46, foot - 14, 92, 16, paint, 6)]
        if handles == "1":
            return out + _handle(cx - 12, foot - 24, paint, lever=True)
        return out + [*_handle(cx - 78, foot + 16, paint, lever=False), *_handle(cx + 100, foot + 16, paint, lever=False)]
    cx, sy = 170.0, {"arc": 128.0, "straight": 168.0, "waterfall": 172.0}[spout]
    bowl = "M34,250 L366,250 Q362,352 258,356 L142,356 Q38,352 34,250 Z"
    out = [
        _path(bowl, PORCELAIN),
        _dim("M260,252 L362,252 Q358,348 256,353 L190,353 Q270,330 260,252 Z", 0.09),
        _rect(28, 236, 344, 18, PORCELAIN, LW_DETAIL, rx=8),
        _lit("M44,262 L120,262 Q118,320 150,346 Q52,340 44,262 Z", 0.6),
    ]
    out += [_rect(44, 92, 252, 96, paint, LW_DETAIL, rx=14), _lit(_quad((54, 98), (284, 98), (284, 112), (54, 112)), 0.4), _dim(_quad((54, 170), (284, 170), (284, 186), (54, 186)), 0.16)]
    out += _spout(spout, cx, sy, 246, paint)
    if spout == "arc":
        out += _tube(cx - TAP_W / 2, sy, TAP_W, 40, paint)
    if handles == "1":
        return out + _handle(cx - 46, 176, paint, lever=True)
    return out + [*_handle(cx - 82, 170, paint, lever=False), *_handle(cx + 82, 170, paint, lever=False)]


def _toilet() -> list[str]:
    """A toilet under an over-the-toilet unit, so the form reads."""
    return [
        _path(f"M160,312 L240,312 L250,{FLOOR} L150,{FLOOR} Z", PORCELAIN, LW_DETAIL),
        _rect(132, 212, 136, 66, PORCELAIN, LW_DETAIL, rx=8),
        _rect(126, 204, 148, 12, PORCELAIN, LW_DETAIL, rx=4),
        _path("M120,282 L280,282 Q276,320 226,328 L174,328 Q124,320 120,282 Z", PORCELAIN, LW_DETAIL),
        _rect(116, 272, 168, 12, PORCELAIN, LW_DETAIL, rx=6),
        _lit(_quad((140, 220), (182, 220), (170, 268), (140, 268)), 0.6),
        _dim(_quad((236, 220), (264, 220), (264, 268), (228, 268)), 0.08),
        _dim("M220,286 L276,286 Q272,316 224,324 L196,324 Q226,312 220,286 Z", 0.08),
    ]


#: A bathroom unit's front (its left, width, top and bottom) and its depth, by form.
BATH_UNITS = {
    "tower": (80.0, 204.0, 48.0, FLOOR - 16.0, 38.0),
    "over_toilet": (46.0, 284.0, 48.0, 196.0, 26.0),
    "wall": (48.0, 270.0, 56.0, 340.0, 34.0),
}


def bath_storage(paint: str, fill: Fill, label: str | None, form: str = "tower", shelves: str = "3", cabinet: str = "none") -> list[str]:
    """A bathroom unit seen from in front, a little above and to the right (gen#1372): a ``tower``
    on feet, an ``over_toilet`` unit on two tall legs, each on a ground shadow, or a ``wall`` unit
    with none; exactly ``shelves`` open shelves (``class="shelf"``) of towels and bottles, under a
    cabinet with a ``door`` (``class="door"``) or a ``mirror`` door (``class="mirror"``)."""
    _valid("bath_storage", form=form, shelves=shelves, cabinet=cabinet)
    n = int(shelves)
    x0, w, top, bottom, d = BATH_UNITS[form]
    out: list[str] = []
    if form != "wall":
        out.append(ground_shadow.ellipse(x0 + (w + d) / 2, FLOOR, (w + d) / 2 + 4, 8))
    if form == "over_toilet":
        out += _toilet()
        out += _legs([x0 + w + d - 10], bottom - d * 0.5, FLOOR - 8, _shade(paint, 0.2), 14)
        out += [_rect(x, bottom, 18, FLOOR - bottom, paint, LW_DETAIL) for x in (x0 + 2, x0 + w - 20)]
        out.append(_lit(_quad((x0 + 5, bottom + 2), (x0 + 10, bottom + 2), (x0 + 10, FLOOR - 2), (x0 + 5, FLOOR - 2)), 0.4))
    elif form == "tower":
        out += _legs([x0 + w + d - 14], bottom - d * 0.5, FLOOR - 8, _shade(paint, 0.2), 14)
    out += _cabinet(x0, top, w, bottom - top, d, paint)
    cab = 0.0 if cabinet == "none" else round((bottom - top) * 0.38)
    if cabinet == "door":
        out += [_rect(x0 + 8, top + 8, w - 16, cab - 8, paint, LW_DETAIL, rx=2, cls="door"), _rect(x0 + 22, top + 20, w - 44, cab - 32, _shade(paint, 0.06), 1.0, rx=1), _knob(x0 + w - 15, top + cab / 2 + 4)]
    elif cabinet == "mirror":
        out += [_rect(x0 + 8, top + 8, w - 16, cab - 8, paint, LW_DETAIL, rx=2), _rect(x0 + 15, top + 15, w - 30, cab - 22, GLASS, 1.0, cls="mirror"), _lit(_quad((x0 + 50, top + 16), (x0 + 92, top + 16), (x0 + 60, top + cab - 8), (x0 + 18, top + cab - 8)), 0.6)]
    a, b = top + cab + 8, bottom - 8
    out += [_rect(x0 + 8, a, w - 16, b - a, _shade(fill.base, 0.1), LW_DETAIL), _dim(_quad((x0 + 8, a), (x0 + w - 8, a), (x0 + w - 8, a + 10), (x0 + 8, a + 16)), 0.18)]
    out += _front(x0, top, w, bottom - top)
    pitch = (b - a) / n
    r = min(26.0, (pitch - 14) * 0.46)
    step = max(2 * r + 4, 34.0)
    count = int((w - 28) // step)
    folded = pitch < 34  # too low a shelf for a roll: towels lie folded on it
    for i in range(n):
        y = a + pitch * (i + 1) - 7
        for j in range(count):
            ix = x0 + w / 2 + (j - (count - 1) / 2) * step
            if folded:
                out.append(_rect(ix - step / 2 + 2, y - pitch + 13, step - 4, pitch - 13, BOOKS[(i + j) % len(BOOKS)], 1.0, rx=2))
            elif j % 2 == 0 or pitch < 48:
                out += _towel(ix, y, r, BOOKS[(i + j) % len(BOOKS)])
            else:
                out += _bottle(ix, y, min(62.0, pitch - 14), BOOKS[(i + j + 2) % len(BOOKS)])
        out.append(_rect(x0 + 8, y, w - 16, 7, paint, LW_DETAIL, cls="shelf"))
    if form == "tower":
        out += _legs([x0 + 14, x0 + w - 14], bottom, FLOOR, paint, 16)
    return out


#: A set of canisters: each one's width by how many there are, and their heights, tallest first.
CANISTER_W = {1: 216.0, 2: 160.0, 3: 108.0, 4: 80.0}

CANISTER_H = (264.0, 226.0, 190.0, 158.0)


def canister(paint: str, fill: Fill, label: str | None, count: str = "3", body: str = "ceramic", lid: str = "flat") -> list[str]:
    """Exactly ``count`` kitchen canisters (``class="canister"``) in a row, tallest first, seen
    close up, each round body lit from the left, on a ground shadow (gen#1372): a glazed
    ``ceramic`` body, ``glass`` showing what it holds (``class="contents"``) or ribbed ``metal``;
    a ``flat`` lid, a ``dome`` with a knob or a ``wood`` lid."""
    _valid("canister", count=count, body=body, lid=lid)
    n = int(count)
    cw, gap = CANISTER_W[n], 4.0
    x = 200 - (n * cw + (n - 1) * gap) / 2
    sag = cw * 0.07  # the round foot's curve, seen from a little above
    out: list[str] = [ground_shadow.ellipse(200, FLOOR - 4, (n * cw + (n - 1) * gap) / 2 + 6, 10)]
    for h in CANISTER_H[:n]:
        i = CANISTER_H.index(h)
        top, foot, x1 = FLOOR - h, FLOOR - sag, x + cw

        def band(y: float, to: float, left: float, right: float) -> str:
            """The body between two heights, from ``left`` to ``right``, both edges sagging."""
            mid = (left + right) / 2
            return f"M{left:.1f},{y:.1f} L{right:.1f},{y:.1f} L{right:.1f},{to:.1f} Q{mid:.1f},{to + 2 * sag:.1f} {left:.1f},{to:.1f} Z"

        if body == "glass":
            out.append(_cls(_path(band(top + h * 0.3, foot - 6, x + 6, x1 - 6), BOOKS[i % len(BOOKS)], 1.0), "contents"))
            out.append(_cls(_path(band(top, foot, x, x1), paint, LW), "canister").replace("<path", '<path fill-opacity=".3"', 1))
        else:
            out.append(_cls(_path(band(top, foot, x, x1), paint, LW), "canister"))
            if body == "metal":
                out += [_line(f"M{x + 2:.1f},{top + h * t:.1f} Q{x + cw / 2:.1f},{top + h * t + 2 * sag:.1f} {x1 - 2:.1f},{top + h * t:.1f}", 2.2, stroke=_shade(fill.base, 0.3)) for t in (0.16, 0.22, 0.76, 0.82)]
        out.append(_dim(_quad((x + cw * 0.68, top + 2), (x1 - 2, top + 2), (x1 - 2, foot), (x + cw * 0.68, foot + sag * 0.8)), 0.16))
        out.append(_lit(_quad((x + cw * 0.08, top + 10), (x + cw * 0.36, top + 10), (x + cw * 0.36, foot - 4), (x + cw * 0.08, foot - 10)), 0.4))
        if lid == "dome":
            crown = top - cw * 0.26
            out += [f'<circle cx="{x + cw / 2:.1f}" cy="{crown - 3:.1f}" r="{cw * 0.085:.1f}" fill="{paint}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>', _path(f"M{x - 2:.1f},{top + 4:.1f} Q{x + cw * 0.04:.1f},{crown:.1f} {x + cw / 2:.1f},{crown:.1f} Q{x + cw * 0.96:.1f},{crown:.1f} {x1 + 2:.1f},{top + 4:.1f} Z", paint, LW_DETAIL), _lit(f"M{x + cw * 0.1:.1f},{top - 1:.1f} Q{x + cw * 0.12:.1f},{crown + 5:.1f} {x + cw * 0.42:.1f},{crown + 4:.1f} Q{x + cw * 0.26:.1f},{top - cw * 0.12:.1f} {x + cw * 0.26:.1f},{top - 1:.1f} Z", 0.45), _dim(f"M{x + cw * 0.68:.1f},{top + 3:.1f} Q{x + cw * 0.72:.1f},{top - cw * 0.14:.1f} {x + cw * 0.6:.1f},{crown + 2:.1f} Q{x + cw * 0.95:.1f},{crown + 4:.1f} {x1:.1f},{top + 3:.1f} Z", 0.16)]
        else:
            color, t = (paint, 18.0) if lid == "flat" else (WOOD_LID, 26.0)
            rim = top - t
            out += [
                _rect(x - 2, rim, cw + 4, t + 4, color, LW_DETAIL, rx=4),
                f'<ellipse cx="{x + cw / 2:.1f}" cy="{rim:.1f}" rx="{cw / 2 + 2:.1f}" ry="{sag * 1.2:.1f}" fill="{_tint(color, 0.12)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
                _dim(_quad((x + cw * 0.68, rim + sag), (x1 + 1, rim + 3), (x1 + 1, top + 3), (x + cw * 0.68, top + 3)), 0.16),
            ]
            if lid == "wood":
                out.append(_grain(x - 2, rim + 4, cw + 4, t, WOOD_LID))
        x += cw + gap
    return out


register(
    {"tile": tile, "vanity": vanity, "cabinet_pull": cabinet_pull, "sink_faucet": sink_faucet,
     "bath_storage": bath_storage, "canister": canister},
)  # fmt: skip
