"""Own-kind shapes for the storage furniture the kit could not draw (gen#1022, slice 2).

Sideboards, bar cabinets, office storage cabinets, shoe storage and wall shelves, each a front
drawing in the kit's house style with the record's fill on the main surface (a sideboard, a
storage cabinet and shoe storage also show their top and right side, lit and shaded, on a ground
shadow, gen#1214 and gen#1372; a bar cabinet is drawn as timber by :mod:`.wood_finish`, gen#1546;
a wall shelf shows each board's top), drawn from
the attributes a record states, as slice 1's shapes (:mod:`kit_home_furniture`) are: the variant
axis that changes how the piece looks is a param, and the drawn count of doors, drawers,
shelves, tiers and stools is the stated count.

===============  ==============================================  ===============================
shape            draws                                           params
===============  ==============================================  ===============================
sideboard        a long low cabinet: a row of drawers over a     doors, drawers, legs
                 row of doors (no door: an open bay), on legs
bar_cabinet      a drinks cabinet: a bottle rack over its        doors, glass_rack, stools
                 doors, glasses hung from a rack, and the
                 stools of a bar set standing in front
storage_cabinet  a tall office cabinet: files on its shelves,    front, shelves, drawers, lock
                 open or behind glass doors, filing drawers
                 under them, a lock
shoe_storage     tiers of shoes on an open rack, or under the    tiers, form, frame
                 cushioned seat of a bench
wall_shelf       boards on a wall, floating, on brackets or on   shelves, mount, layout
                 rails, stacked or staggered
===============  ==============================================  ===============================

:data:`PARAMS` is each shape's table of params and the values it draws; any other value is refused
with a ``ValueError`` naming the param. A White piece reads white (gen#226): what stands on a
shelf (books, files, bottles, shoes) is drawn in the kit's book colors and the metal parts in
its metal, and no body is shaded far toward black.

``drawings.render`` (:mod:`synthetic_ecommerce_data.drawings`) is the public call that draws
these shapes in a finish; no generator product uses them yet.
"""

# ruff: noqa: E501 -- param tables and SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail import wood_finish as wood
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
    _bar,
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
from synthetic_ecommerce_data.domains.retail.kit_home_furniture import FLOOR, _group

#: Each shape's params and the values it draws, in the order a picker would list them.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "sideboard": {"doors": ("0", "1", "2", "3", "4"), "drawers": ("0", "1", "2", "3", "4"), "legs": ("tapered", "plinth", "hairpin")},
    "bar_cabinet": {"doors": ("0", "1", "2"), "glass_rack": ("yes", "no"), "stools": ("0", "1", "2", "3")},
    "storage_cabinet": {"front": ("open", "glass"), "shelves": ("1", "2", "3", "4", "5"), "drawers": ("0", "1", "2", "3"), "lock": ("no", "yes")},
    "shoe_storage": {"tiers": ("2", "3", "4", "5"), "form": ("rack", "bench"), "frame": ("wood", "metal")},
    "wall_shelf": {"shelves": ("1", "2", "3", "4"), "mount": ("floating", "bracket", "rail"), "layout": ("stacked", "staggered")},
}  # fmt: skip


def _valid(shape: str, **given: str) -> None:
    """Refuse a value the shape does not draw, naming the param."""
    for key, value in given.items():
        if value not in PARAMS[shape][key]:
            raise ValueError(f"unknown {shape} {key} {value!r}; one of {PARAMS[shape][key]}")


def _doors(x: float, y: float, w: float, h: float, n: int, paint: str, cls: str = "door") -> list[str]:
    """``n`` door fronts side by side filling the box, a knob each by its meeting edge."""
    out: list[str] = []
    dw = w / n
    for i in range(n):
        dx = x + i * dw
        knob_x = dx + dw - 12 if i % 2 == 0 else dx + 12
        out += [_rect(dx + 3, y + 3, dw - 6, h - 6, paint, LW_DETAIL, rx=2, cls=cls), _knob(knob_x, y + h / 2)]
    return out


def _bottle(cx: float, base: float, height: float, color: str) -> list[str]:
    """One bottle standing on ``base``: a body and a neck."""
    bw = 12
    neck = height * 0.35
    return [_path(f"M{cx - bw / 2:.1f},{base:.1f} L{cx - bw / 2:.1f},{base - height + neck:.1f} Q{cx:.1f},{base - height + neck - 8:.1f} {cx + bw / 2:.1f},{base - height + neck:.1f} L{cx + bw / 2:.1f},{base:.1f} Z", color, 1.0), _rect(cx - 2.5, base - height, 5, neck - 4, color, 1.0)]


def _file(x: float, base: float, w: float, h: float, color: str) -> str:
    """A box file or binder standing on a shelf, its spine facing out."""
    return _rect(x, base - h, w, h, color, 1.0, rx=1)


#: The sideboard's front (width, height), the depth its top and right side recede, and its legs' height.
SIDEBOARD = (296.0, 180.0, 36.0)
SIDEBOARD_LEGS = {"tapered": 40.0, "plinth": 14.0, "hairpin": 40.0}


def sideboard(paint: str, fill: Fill, label: str | None, doors: str = "2", drawers: str = "2", legs: str = "tapered") -> list[str]:
    """A long low cabinet seen from in front, a little above and to the right, as the kit's other
    cabinets are (:func:`.kit_furniture._cabinet`): its top and right side show, lit from the left,
    and it stands on a ground shadow (:func:`.ground_shadow.ellipse`), so it fills half the product
    area (gen#1214). A band of exactly ``drawers`` drawer fronts (``class="drawer"``) over exactly
    ``doors`` door fronts (``class="door"``), each door with a recessed panel; with no door the lower
    part is an open bay with a board across it. On ``tapered`` legs, a ``plinth`` or ``hairpin`` legs."""
    _valid("sideboard", doors=doors, drawers=drawers, legs=legs)
    nd, nr = int(doors), int(drawers)
    w, h, d = SIDEBOARD
    lip = 6.0
    x0 = 200 - (w + 2 * lip + d) / 2 + lip
    x1 = x0 + w
    y1 = FLOOR - SIDEBOARD_LEGS[legs]
    y0 = y1 - h
    rise = d * 0.4
    side = _shade(paint, 0.17)
    out = [ground_shadow.ellipse(x0 + (w + d) / 2, FLOOR, (w + d) / 2 + 4, 8.0)]
    # The back right leg shows under the side; the others stand at the front corners.
    if legs == "tapered":
        out += _legs([x1 + d - 12], y1 - d * 0.5, FLOOR - d * 0.5, side, 12)
    elif legs == "hairpin":
        out.append(_line(f"M{x1 + d - 22:.1f},{y1 - d * 0.5:.1f} L{x1 + d - 10:.1f},{FLOOR - d * 0.5:.1f} L{x1 + d + 2:.1f},{y1 - d * 0.5:.1f}", 4, stroke=METAL))
    out.append(_side(x1, y0, h, d, paint))
    out.append(_dim(_quad((x1, y0), (x1 + d, y0 - rise), (x1 + d, y1 - d * 0.5), (x1, y1)), 0.12))
    out.append(_rect(x0, y0, w, h, paint))
    # The top: a lip proud of the body, its surface receding to the back, lit from the left.
    t0 = y0 - 12
    top = _quad((x0 - lip, t0), (x0 - lip + d, t0 - rise), (x1 + lip + d, t0 - rise), (x1 + lip, t0))
    out += [_path(top, _tint(paint, 0.08), LW_DETAIL), _lit(_quad((x0, t0 - 2), (x0 + d * 0.6, t0 - rise + 2), (x0 + w * 0.45, t0 - rise + 2), (x0 + w * 0.35, t0 - 2)), 0.35)]
    out.append(_path(_quad((x1 + lip, t0), (x1 + lip + d, t0 - rise), (x1 + lip + d, y0 - rise), (x1 + lip, y0)), side, LW_DETAIL))
    out += [_rect(x0 - lip, t0, w + 2 * lip, 12, paint, LW_DETAIL), _grain(x0 - lip, t0, w + 2 * lip, 12, paint), _highlight(f"M{x0:.1f},{t0 + 2:.1f} L{x0 + w * 0.4:.1f},{t0 + 2:.1f}", 2.5, 0.8)]
    out.append(_dim(_quad((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y0 + 8), (x0 + 2, y0 + 8)), 0.12))  # the shade under the lip
    band = 48 if nr else 0
    if nr:
        out += _drawer_fronts(x0 + 6, y0 + 8, w - 12, band, nr, paint, cols=nr)
        out += _front(x0 + 6, y0 + 8, w - 12, band)
    lo = y0 + 8 + band
    if nd:
        out += _doors(x0 + 6, lo, w - 12, y1 - lo - 6, nd, paint)
        bay = (w - 12) / nd
        for i in range(nd):
            out.append(_rect(x0 + 6 + i * bay + 16, lo + 18, bay - 32, y1 - lo - 42, _shade(paint, 0.06), 1.0, rx=1))
        out += _front(x0 + 6, lo, w - 12, y1 - lo - 6)
    else:
        out.append(_rect(x0 + 10, lo + 4, w - 20, y1 - lo - 14, _shade(paint, 0.12), LW_DETAIL))
        out.append(_dim(_quad((x0 + 10, lo + 4), (x1 - 10, lo + 4), (x1 - 10, lo + 20), (x0 + 10, lo + 28)), 0.18))
        out.append(_line(f"M{x0 + 12:.1f},{(lo + y1) / 2:.1f} L{x1 - 12:.1f},{(lo + y1) / 2:.1f}", 5, stroke=_shade(paint, 0.25)))
    if legs == "tapered":
        out += _legs([x0 + 18, x1 - 18], y1, FLOOR, paint, 14)
    elif legs == "plinth":
        out += [_path(_quad((x1 - 10, y1), (x1 - 10 + d * 0.8, y1 - d * 0.4), (x1 - 10 + d * 0.8, y1 - d * 0.4 + 14), (x1 - 10, FLOOR)), side, LW_DETAIL), _rect(x0 + 10, y1, w - 20, 14, _shade(paint, 0.1), LW_DETAIL)]
    else:  # hairpin: two rods per end, meeting at the floor
        pins = " ".join(f"M{x - 12:.1f},{y1:.1f} L{x:.1f},{FLOOR} L{x + 12:.1f},{y1:.1f}" for x in (x0 + 28, x1 - 28))
        out.append(_line(pins, 4, stroke=METAL))
    return out


def _stool(cx: float, paint: str) -> list[str]:
    """A backless bar stool standing in front of the cabinet: a lighter seat on splayed metal
    legs with a footrest, so it reads against the doors behind it."""
    seat_y = FLOOR - 104
    legs = f"M{cx - 22},{seat_y + 12} L{cx - 32},{FLOOR} M{cx + 22},{seat_y + 12} L{cx + 32},{FLOOR}"
    return _group("stool", [_line(legs, 6, stroke=METAL), _line(f"M{cx - 28},{FLOOR - 36} L{cx + 28},{FLOOR - 36}", 4, stroke=METAL), _rect(cx - 34, seat_y, 68, 16, _tint(paint, 0.35), LW, rx=8)])


#: A drinks cabinet's front (width, height), and the depth its top and right side recede (gen#1546).
BAR = (216.0, 266.0, 38.0)


def _bar_bottle(cx: float, base: float, height: float, color: str) -> list[str]:
    """One full bottle: its glass lit down the left and shaded at the right, a cap and a label."""
    r, neck = 8.0, height * 0.36
    shoulder = base - height + neck
    d = (f"M{cx - r:.1f},{base:.1f} L{cx - r:.1f},{shoulder + 7:.1f} Q{cx - r:.1f},{shoulder:.1f} {cx - 3:.1f},{shoulder - 5:.1f} L{cx - 3:.1f},{base - height:.1f} "
         f"L{cx + 3:.1f},{base - height:.1f} L{cx + 3:.1f},{shoulder - 5:.1f} Q{cx + r:.1f},{shoulder:.1f} {cx + r:.1f},{shoulder + 7:.1f} L{cx + r:.1f},{base:.1f} Z")  # fmt: skip
    label = _rect(cx - r + 1, base - height * 0.36, 2 * r - 2, height * 0.2, "#f3ead6", 0.6)
    return [_path(d, color, 1.0), label, f'<path d="{d}" fill="url(#wood-glass)"/>', _rect(cx - 3.8, base - height - 3, 7.6, 7, _shade(color, 0.4), 0.8, rx=1.5)]


def _hung_glass(gx: float, y: float) -> list[str]:
    """A wine glass hung by its foot, its bowl open downward, with a glint on the bowl."""
    d = f"M{gx - 8},{y} L{gx + 8},{y} M{gx},{y} L{gx},{y + 15} M{gx - 9},{y + 36} C{gx - 13},{y + 22} {gx - 6},{y + 15} {gx},{y + 15} C{gx + 6},{y + 15} {gx + 13},{y + 22} {gx + 9},{y + 36} Z"
    glass = _path(d, GLASS, 1.2, ' fill-opacity=".72"').replace("<path", '<path class="wine_glass"', 1)
    return [glass, _highlight(f"M{gx - 6.5},{y + 32} Q{gx - 8.5},{y + 23} {gx - 3},{y + 19}", 1.8, 0.85)]


def bar_cabinet(paint: str, fill: Fill, label: str | None, doors: str = "2", glass_rack: str = "yes", stools: str = "0") -> list[str]:
    """A drinks cabinet: an open upper bay with a rack of bottles, wine glasses
    (``class="wine_glass"``) hung under its top when ``glass_rack`` is yes, exactly ``doors``
    door fronts (``class="door"``) below (no door: a shelf of laid bottles), and the bar set's
    exactly ``stools`` stools (``class="stool"``) standing in front. It is timber in the record's
    finish (:mod:`.wood_finish`), on a plinth and a ground shadow."""
    _valid("bar_cabinet", doors=doors, glass_rack=glass_rack, stools=stools)
    nd, ns = int(doors), int(stools)
    w, h, d = BAR
    x0 = 200 - (w + d) / 2
    y1 = FLOOR - 14
    y0 = y1 - h
    mid = y0 + 128
    out = [wood.DEFS, ground_shadow.ellipse(200, FLOOR, (w + d) / 2 + 4, 8.0)]
    out += [_side(x0 + w - 8, y1 - 2, 16, d, paint), _rect(x0 + 8, y1 - 2, w - 16, 16, _shade(paint, 0.12), LW_DETAIL), *wood.carcass(x0, y0, w, h, d, paint)]
    bay = (x0 + 10, y0 + 10, w - 20, mid - y0 - 14)
    out += [_rect(*bay, _shade(paint, 0.1), LW_DETAIL, rx=3), wood.grain(*bay, paint, 40), wood.shaded_bay(*bay)]
    rack = mid - 12
    for i in range(8):
        out += _bar_bottle(x0 + 27 + i * (w - 54) / 7, rack, 56 + 6 * (i % 3), BOOKS[i % len(BOOKS)])
    out += [_rect(x0 + 11, rack - 1, w - 22, 8, paint, 1.0, rx=2), _highlight(f"M{x0 + 14:.1f},{rack + 1:.1f} L{x0 + w - 14:.1f},{rack + 1:.1f}", 1.8, 0.5)]
    if glass_rack == "yes":
        out += wood.handle(x0 + w / 2, y0 + 15, w - 28)
        for i in range(5):
            out += _hung_glass(round(x0 + 32 + i * (w - 64) / 4), round(y0 + 16))
    if nd:
        dw = (w - 16) / nd
        for i in range(nd):
            dx, dy, dh = x0 + 8 + i * dw + 2, mid + 6, y1 - mid - 14
            out += wood.panel(dx, dy, dw - 4, dh, paint, "door", seed=50 + i, upright=True)
            out += wood.sunk(dx + 16, dy + 16, dw - 36, dh - 32)
            out += wood.knob(dx + dw - 12 if i % 2 == 0 else dx + 8, dy + dh / 2)
    else:
        low = (x0 + 10, mid + 6, w - 20, y1 - mid - 16)
        out += [_rect(*low, _shade(paint, 0.1), LW_DETAIL, rx=3), wood.shaded_bay(*low)]
        for k in range(6):
            cx, cy = x0 + 32 + k * (w - 64) / 5, y1 - 25
            out += [f'<circle cx="{cx:.1f}" cy="{cy}" r="14" fill="{BOOKS[(k + 2) % len(BOOKS)]}" stroke="{INK}" stroke-width="1"/>', *wood.knob(cx, cy, 5)]
    out.append(wood.sheen(x0, y0, w, h))
    if ns:
        span = 260
        for i in range(ns):
            out += _stool(200 - span / 2 + span * (i + 0.5) / ns if ns > 1 else 200, paint)
    return out


#: A storage cabinet's front (width, height) and the depth its top and right side recede (gen#1372).
CABINET = (204.0, 276.0, 44.0)


def storage_cabinet(paint: str, fill: Fill, label: str | None, front: str = "open", shelves: str = "3", drawers: str = "0", lock: str = "no") -> list[str]:
    """A tall office cabinet seen from in front, a little above and to the right, as a sideboard
    is: its top and right side show, lit from the left, on a plinth and a ground shadow
    (gen#1372). Exactly ``shelves`` shelves (``class="shelf"``) of files, open or behind two
    ``glass`` doors (``class="glass"``), over exactly ``drawers`` filing drawers
    (``class="drawer"``), with a lock (``class="lock"``) when ``lock`` is yes."""
    _valid("storage_cabinet", front=front, shelves=shelves, drawers=drawers, lock=lock)
    ns, nr = int(shelves), int(drawers)
    w, h, d = CABINET
    x0 = 200 - (w + d) / 2
    y1 = FLOOR - 12
    y0 = y1 - h
    out = [ground_shadow.ellipse(x0 + (w + d) / 2, FLOOR, (w + d) / 2 + 6, 9.0)]
    out += _cabinet(x0, y0, w, h, d, paint)
    out.append(_path(_quad((x0 + w, y1), (x0 + w + d * 0.6, y1 - d * 0.24), (x0 + w + d * 0.6, FLOOR - d * 0.24), (x0 + w, FLOOR)), _shade(paint, 0.17), LW_DETAIL))
    out.append(_rect(x0 + 8, y1, w - 16, FLOOR - y1, _shade(paint, 0.1), LW_DETAIL))
    band = 44 * nr
    bay_bottom = y1 - 8 - band
    bx, bw, by = x0 + 10, w - 20, y0 + 10
    out.append(_rect(bx, by, bw, bay_bottom - by, _shade(paint, 0.12), LW_DETAIL))
    out.append(_dim(_quad((bx, by), (bx + bw, by), (bx + bw, by + 14), (bx, by + 22)), 0.18))  # the shade under the top
    pitch = (bay_bottom - by) / ns
    for k in range(ns):
        sy = by + pitch * (k + 1)
        tall = min(pitch - 12, 72)
        for j, fx in enumerate(range(int(bx) + 6, int(bx + bw) - 18, 17)):
            out.append(_file(fx, sy - 6, 15, tall - 5 * ((j + k) % 3), BOOKS[(j + 2 * k) % len(BOOKS)]))
        out.append(_rect(bx, sy - 7, bw, 7, paint, 1.0, cls="shelf"))
    if front == "glass":
        for gx in (bx, bx + bw / 2):
            out.append(f'<rect class="glass" x="{gx + 1:.1f}" y="{by + 1:.1f}" width="{bw / 2 - 2:.1f}" height="{bay_bottom - by - 2:.1f}" rx="2" fill="{GLASS}" fill-opacity=".35" stroke="{INK}" stroke-width="{LW_DETAIL}"/>')
            out.append(_highlight(f"M{gx + 12:.1f},{by + 40:.1f} L{gx + 40:.1f},{by + 12:.1f}", 3, 0.7))
        out += [_knob(bx + bw / 2 - 8, (by + bay_bottom) / 2), _knob(bx + bw / 2 + 8, (by + bay_bottom) / 2)]
    if nr:
        out += _drawer_fronts(x0 + 6, bay_bottom + 2, w - 12, band, nr, paint)
    out += _front(x0, y0, w, h)
    if lock == "yes":
        out.append(f'<circle class="lock" cx="{x0 + w / 2:.1f}" cy="{y0 + 5:.1f}" r="4" fill="{METAL}" stroke="{INK}" stroke-width="1"/>')
    return out


def _shoe(x: float, base: float, length: float, color: str, height: float) -> list[str]:
    """One shoe on a tier, seen from its side, toe to the right: an upper ``height`` tall over a
    pale sole, lit at its heel and shaded at its toe."""
    ln, ht = length, height
    upper = f"M{x:.1f},{base - 6:.1f} L{x + 2:.1f},{base - ht:.1f} Q{x + ln * 0.2:.1f},{base - ht - 4:.1f} {x + ln * 0.36:.1f},{base - ht + 2:.1f} Q{x + ln * 0.55:.1f},{base - ht * 0.5:.1f} {x + ln * 0.84:.1f},{base - ht * 0.42:.1f} Q{x + ln:.1f},{base - ht * 0.36:.1f} {x + ln:.1f},{base - 6:.1f} Z"
    sole = _quad((x - 1, base - 7), (x + ln + 1, base - 7), (x + ln + 1, base), (x - 1, base))
    lit = f"M{x + 5:.1f},{base - ht + 6:.1f} Q{x + ln * 0.2:.1f},{base - ht + 2:.1f} {x + ln * 0.3:.1f},{base - ht + 6:.1f} L{x + ln * 0.22:.1f},{base - 12:.1f} L{x + 6:.1f},{base - 12:.1f} Z"
    toe = _quad((x + ln * 0.62, base - ht * 0.44), (x + ln - 2, base - ht * 0.34), (x + ln - 2, base - 8), (x + ln * 0.62, base - 8))
    return [_path(upper, color, 1.0), _lit(lit, 0.3), _dim(toe, 0.14), _path(sole, "#e8e4dc", 1.0)]


def _shoe_pair(x: float, base: float, length: float, color: str, height: float) -> list[str]:
    """A pair: the far shoe a little behind and darker, the near one in front of it."""
    return [*_shoe(x + length * 0.18, base - 5, length, _shade(color, 0.18), height), *_shoe(x, base, length, color, height)]


def _board(x: float, y: float, w: float, d: float, t: float, paint: str, cls: str = "") -> list[str]:
    """A board seen from a little above: its top receding ``d`` up and to the right, lit from the
    left, over its front edge ``t`` thick (``cls`` marks the edge)."""
    rise = d * 0.4
    top = _quad((x, y), (x + d, y - rise), (x + w + d, y - rise), (x + w, y))
    return [_path(top, _tint(paint, 0.06), LW_DETAIL), _lit(_quad((x + 4, y - 1), (x + d * 0.7, y - rise + 2), (x + w * 0.4, y - rise + 2), (x + w * 0.3, y - 1)), 0.3), _rect(x, y, w, t, paint, LW_DETAIL, cls=cls), _dim(_quad((x + w * 0.7, y + 1), (x + w - 1, y + 1), (x + w - 1, y + t - 1), (x + w * 0.62, y + t - 1)), 0.12)]


#: A shoe rack's and a shoe bench's front width, the depth its tiers recede, and how high it stands.
SHOE_STORAGE = {"rack": (276.0, 56.0, 236.0), "bench": (288.0, 52.0, 250.0)}


def shoe_storage(paint: str, fill: Fill, label: str | None, tiers: str = "3", form: str = "rack", frame: str = "wood") -> list[str]:
    """Exactly ``tiers`` tiers (``class="tier"``) of shoes between two side frames of ``wood``
    or ``metal``: an open ``rack``, or a ``bench`` with a cushioned seat (``class="seat"``) on
    top. Seen from in front, a little above and to the right, each tier's top shows, lit from the
    left, with a pair of shoes on it, and the piece stands on a ground shadow (gen#1372)."""
    _valid("shoe_storage", tiers=tiers, form=form, frame=frame)
    n = int(tiers)
    w, d, tall = SHOE_STORAGE[form]
    rise = d * 0.4
    x0 = 200 - (w + d) / 2
    x1 = x0 + w
    top = FLOOR - tall
    seat = 40 if form == "bench" else 0
    pitch = (FLOOR - 10 - (top + seat)) / n
    post = 8 if frame == "metal" else 16
    out = [ground_shadow.ellipse(x0 + (w + d) / 2, FLOOR, (w + d) / 2 + 4, 9.0)]
    # The back of the right side frame, then the back panel a wood piece has, behind the shoes.
    if frame == "wood":
        out.append(_path(_quad((x1, top), (x1 + d, top - rise), (x1 + d, FLOOR - rise), (x1, FLOOR)), _shade(paint, 0.17), LW_DETAIL))
        out.append(_rect(x0 + d, top - rise, w - post, FLOOR - top - 10, _shade(paint, 0.14), LW_DETAIL))
        out.append(_dim(_quad((x0 + d, top - rise), (x1 + d - post, top - rise), (x1 + d - post, top - rise + 30), (x0 + d, top - rise + 40)), 0.16))
    else:
        out += [_bar(x1 + d - 4, top - rise, x1 + d - 4, FLOOR - rise, post, post, _shade(METAL, 0.1)), _bar(x0 + d, top - rise, x0 + d, FLOOR - rise, post, post, _shade(METAL, 0.1))]
    for k in range(n):
        base = FLOOR - 10 - k * pitch
        if frame == "wood":
            out += _group("tier", _board(x0, base, w, d, 9, paint))
        else:
            mesh = _quad((x0, base), (x0 + d, base - rise), (x1 + d, base - rise), (x1, base))
            wires = " ".join(f"M{x0 + t * w:.1f},{base:.1f} L{x0 + d + t * w:.1f},{base - rise:.1f}" for t in (i / 12 for i in range(1, 12)))
            out += _group("tier", [_path(mesh, _tint(METAL, 0.55), 1.0), _line(wires, 1.0, ' stroke-opacity=".5"'), _bar(x0, base + 3, x1, base + 3, 6, 6, METAL), _bar(x1, base + 3, x1 + d, base - rise + 2, 5, 5, METAL), _highlight(f"M{x0 + 6:.1f},{base + 1:.1f} L{x0 + w * 0.4:.1f},{base + 1:.1f}", 2, 0.7)])
        ln = min(118.0, pitch * 1.05)
        pairs = max(3, int((w - 20) // (ln * 0.9)))
        step = (w - 20 - ln) / max(pairs - 1, 1)
        for j in range(pairs):
            # Every other pair is a pair of ankle boots, as tall as the tier leaves room for.
            high = min(ln * (0.8 if (j + k) % 2 else 0.52), pitch - rise - 10)
            out += _shoe_pair(x0 + 10 + j * step + d * 0.3, base - rise * 0.6, ln, BOOKS[(j + 2 * k) % len(BOOKS)], high)
    if form == "bench":
        out += _board(x0 - 4, top + seat, w + 8, d, 10, paint)
        cushion = _quad((x0 + 2, top + seat - 4), (x0 + d + 2, top + seat - 4 - rise), (x1 + d - 6, top + seat - 4 - rise), (x1 - 6, top + seat - 4))
        out.append(_path(cushion, _tint(paint, 0.3), LW))
        out.append(_rect(x0 + 2, top + seat - 18, w - 8, 18, _tint(paint, 0.2), LW, rx=7, cls="seat"))
        out.append(_lit(_quad((x0 + 10, top + seat - 6), (x0 + d, top + seat - rise), (x0 + w * 0.45, top + seat - rise), (x0 + w * 0.35, top + seat - 6)), 0.35))
        out.append(_line(" ".join(f"M{x:.0f},{top + seat - 14} L{x:.0f},{top + seat - 4}" for x in range(int(x0) + 40, int(x1) - 20, 48)), 1.2, ' stroke-opacity=".6"'))
    if frame == "wood":
        out += [_rect(x0, top, post, FLOOR - top, paint), _lit(_quad((x0 + 2, top + 2), (x0 + post * 0.5, top + 2), (x0 + post * 0.5, FLOOR - 2), (x0 + 2, FLOOR - 2)), 0.3)]
        out += [_rect(x1 - post, top, post, FLOOR - top, paint), _dim(_quad((x1 - post * 0.5, top + 2), (x1 - 2, top + 2), (x1 - 2, FLOOR - 2), (x1 - post * 0.5, FLOOR - 2)), 0.12)]
        out.append(_path(_quad((x0, top), (x0 + d, top - rise), (x1 + d, top - rise), (x1, top)), _tint(paint, 0.06), LW_DETAIL))
    else:
        if form == "rack":  # a metal rack's top is a mesh shelf too
            out += [_path(_quad((x0, top), (x0 + d, top - rise), (x1 + d, top - rise), (x1, top)), _tint(METAL, 0.55), 1.0), _line(" ".join(f"M{x0 + t * w:.1f},{top:.1f} L{x0 + d + t * w:.1f},{top - rise:.1f}" for t in (i / 12 for i in range(1, 12))), 1.0, ' stroke-opacity=".5"')]
        out += [_bar(x0 + post / 2, top, x0 + post / 2, FLOOR, post, post, METAL), _bar(x1 - post / 2, top, x1 - post / 2, FLOOR, post, post, METAL)]
        out += [_bar(x0 + post / 2, top, x1 - post / 2, top, 6, 6, METAL), _highlight(f"M{x0 + 2:.1f},{top + 6:.1f} L{x0 + 2:.1f},{FLOOR - 8:.1f}", 2, 0.7)]
    return out


#: The things that stand on a wall shelf, in turn from its left end: (kind, width, height share).
SHELF_THINGS = (("books", 92, 0.92), ("plant", 74, 0.9), ("frame", 84, 1.0), ("box", 70, 0.62), ("vase", 50, 0.76))


def _thing(kind: str, x: float, base: float, w: float, h: float, k: int) -> list[str]:
    """One thing on a wall shelf, ``w`` wide and ``h`` tall, standing on ``base``."""
    if kind == "books":
        out: list[str] = []
        bw = w / 6
        for j in range(6):
            bh = h * (1 - 0.08 * ((j + k) % 3))
            out.append(_file(x + j * bw, base, bw - 1, bh, BOOKS[(j + k) % len(BOOKS)]))
        out.append(_lit(_quad((x + 1, base - h * 0.9), (x + bw * 0.5, base - h * 0.9), (x + bw * 0.5, base - 2), (x + 1, base - 2)), 0.3))
        return out
    if kind == "plant":
        pot = BOOKS[0]
        ph = h * 0.36
        leaves = " ".join(f"M{x + w / 2:.1f},{base - ph:.1f} Q{x + w / 2 + dx * 0.4:.1f},{base - h * 0.95:.1f} {x + w / 2 + dx:.1f},{base - ph - h * hy:.1f} Q{x + w / 2 + dx * 0.05:.1f},{base - ph - h * hy * 0.2:.1f} {x + w / 2:.1f},{base - ph:.1f} Z" for dx, hy in ((-w * 0.75, 0.36), (-w * 0.55, 0.5), (-w * 0.3, 0.62), (0, 0.66), (w * 0.32, 0.62), (w * 0.55, 0.5), (w * 0.78, 0.36)))
        return [_path(leaves, BOOKS[3], 1.0), _highlight(f"M{x + w * 0.3:.1f},{base - h * 0.8:.1f} L{x + w * 0.42:.1f},{base - ph - 8:.1f}", 2, 0.6), _path(_quad((x + 6, base - ph), (x + w - 6, base - ph), (x + w - 14, base), (x + 14, base)), pot, 1.0), _dim(_quad((x + w * 0.6, base - ph + 1), (x + w - 7, base - ph + 1), (x + w - 14, base - 1), (x + w * 0.62, base - 1)), 0.16)]
    if kind == "frame":
        lean = 6
        return [_path(_quad((x + lean, base - h), (x + w + lean, base - h), (x + w, base), (x, base)), METAL, 1.0), _path(_quad((x + lean + 9, base - h + 9), (x + w + lean - 9, base - h + 9), (x + w - 9, base - 9), (x + 9, base - 9)), "#e9e2d0", 1.0), _path(_quad((x + 16, base - 16), (x + w * 0.45, base - h * 0.5), (x + w - 14, base - 16)), BOOKS[1], 0.8), _lit(_quad((x + lean + 12, base - h + 12), (x + w * 0.5, base - h + 12), (x + 14, base - h * 0.4)), 0.4)]
    if kind == "vase":
        c = BOOKS[(k + 1) % len(BOOKS)]
        body = f"M{x + w * 0.35:.1f},{base - h:.1f} L{x + w * 0.65:.1f},{base - h:.1f} Q{x + w * 0.6:.1f},{base - h * 0.7:.1f} {x + w:.1f},{base - h * 0.35:.1f} Q{x + w:.1f},{base:.1f} {x + w * 0.5:.1f},{base:.1f} Q{x:.1f},{base:.1f} {x:.1f},{base - h * 0.35:.1f} Q{x + w * 0.4:.1f},{base - h * 0.7:.1f} {x + w * 0.35:.1f},{base - h:.1f} Z"
        return [_path(body, c, 1.0), _highlight(f"M{x + w * 0.22:.1f},{base - h * 0.4:.1f} Q{x + w * 0.2:.1f},{base - h * 0.15:.1f} {x + w * 0.35:.1f},{base - 5:.1f}", 3, 0.7)]
    c = BOOKS[(k + 4) % len(BOOKS)]
    return [_rect(x, base - h, w, h, c, 1.0, rx=3), _dim(_quad((x + w * 0.65, base - h + 1), (x + w - 1, base - h + 1), (x + w - 1, base - 1), (x + w * 0.65, base - 1)), 0.16), _rect(x + w * 0.3, base - h * 0.6, w * 0.4, 8, "#e9e2d0", 0.8, rx=2)]


def _things(x: float, base: float, w: float, h: float, k: int) -> list[str]:
    """What stands along one shelf ``w`` wide, ``h`` high at most: the kit's things in turn from
    the left end, widened together so they run the shelf's length."""
    picked: list[tuple[str, int, float]] = []
    for j in range(len(SHELF_THINGS)):
        picked.append(SHELF_THINGS[(j + 2 * k) % len(SHELF_THINGS)])
        if sum(t[1] for t in picked) >= w * 0.8:
            break
    gap = 6.0
    grow = (w - 8 - gap * (len(picked) - 1)) / sum(t[1] for t in picked)
    out: list[str] = []
    at = x + 4
    for j, (kind, tw, share) in enumerate(picked):
        out += _thing(kind, at, base, tw * grow, h * share, k + j)
        at += tw * grow + gap
    return out


def _trail(x: float, y: float, h: float) -> list[str]:
    """A trailing plant hanging over the front edge of the lowest shelf, ``h`` long."""
    vine = " ".join(f"M{x + dx:.1f},{y:.1f} Q{x + dx + 18:.1f},{y + h * r * 0.5:.1f} {x + dx + 6:.1f},{y + h * r:.1f} L{x + dx - 12:.1f},{y + h * r - 8:.1f} Q{x + dx + 2:.1f},{y + h * r * 0.5:.1f} {x + dx - 14:.1f},{y:.1f} Z" for dx, r in ((0, 1.0), (24, 0.82), (-24, 0.74), (48, 0.62), (-48, 0.56), (72, 0.42), (-72, 0.36)))
    return [_path(vine, BOOKS[3], 1.0), _highlight(f"M{x - 6:.1f},{y + 8:.1f} L{x - 2:.1f},{y + h * 0.6:.1f}", 2, 0.6), _dim(_quad((x + 30, y + 2), (x + 56, y + 2), (x + 50, y + h * 0.5), (x + 30, y + h * 0.7)), 0.14)]


def wall_shelf(paint: str, fill: Fill, label: str | None, shelves: str = "2", mount: str = "floating", layout: str = "stacked") -> list[str]:
    """Exactly ``shelves`` boards (``class="shelf"``) on a wall with books, a plant, a frame and a
    vase on them, seen from a little above so each board's top shows, lit from the left
    (gen#1372): ``floating`` (no fixing shows), on two brackets each (``class="bracket"``), or hung
    from two ``rail`` uprights (``class="rail"``); ``stacked`` one above the other or
    ``staggered``. A shelf hangs on the wall, so it throws no ground shadow; a plant trails over
    the lowest board's edge."""
    _valid("wall_shelf", shelves=shelves, mount=mount, layout=layout)
    n = int(shelves)
    d, th = 70.0, 18.0
    rise = d * 0.4
    bw = 334 - d if layout == "stacked" or n == 1 else 270 - d
    hang = 46.0
    bottom = 362 - 8 - hang - th
    pitch = (bottom - 34) / n
    out: list[str] = []
    boards = []
    for k in range(n):
        shift = (-32 if k % 2 == 0 else 32) if layout == "staggered" and n > 1 else 0
        boards.append((200 - (bw + d) / 2 + shift, bottom - k * pitch))
    if mount == "rail":
        xs = (200 - (bw + d) / 2 + 50, 200 + (bw + d) / 2 - d - 40)
        rail_top, rail_bottom = boards[-1][1] - rise - 30, bottom + th + 24
        out += [_rect(x - 6, rail_top, 12, rail_bottom - rail_top, METAL, 1.0, cls="rail") for x in xs]
        out += [_highlight(f"M{x - 3},{rail_top + 4:.1f} L{x - 3},{rail_bottom - 4:.1f}", 1.6, 0.6) for x in xs]
    for k, (x, y) in enumerate(boards):
        out += _board(x, y, bw, d, th, paint, cls="shelf")
        out += _things(x + d * 0.2, y - rise * 0.4, bw + d * 0.6, pitch - rise * 0.6 - 4, k)
        out.append(_grain(x, y, bw, th, paint))
        if mount == "bracket":
            for bx in (x + 36, x + bw - 36):
                out.append(_path(f"M{bx - 5:.1f},{y + th:.1f} L{bx + 5:.1f},{y + th:.1f} L{bx + 5:.1f},{y + th + 40:.1f} L{bx - 5:.1f},{y + th + 40:.1f} Z M{bx - 5:.1f},{y + th:.1f} L{bx + 30:.1f},{y + th:.1f} L{bx + 30:.1f},{y + th + 5:.1f} L{bx - 5:.1f},{y + th + 5:.1f} Z", METAL, 1.0).replace("<path", '<path class="bracket"', 1))
    x, y = boards[0]
    out += _trail(x + bw * 0.72, y + th - 2, hang + 4)
    return out


register(
    {"sideboard": sideboard, "bar_cabinet": bar_cabinet, "storage_cabinet": storage_cabinet,
     "shoe_storage": shoe_storage, "wall_shelf": wall_shelf},
)  # fmt: skip
