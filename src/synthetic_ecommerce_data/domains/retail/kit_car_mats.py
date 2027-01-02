"""Car floor mats and trunk liners, drawn textured (#1206).

:mod:`mat_gift_looks` says which product gets which look, and what its drawing shows of the record.

===========  =============================================  ======================================
look         draws                                          params
===========  =============================================  ======================================
car mats     the set seen from above: two front mats, and   style, material, floor_mat_type,
             the two rear ones of a 4-piece set             coverage
cargo liner  a molded tray with a raised lip, a woven       style, liner_type
             fabric liner, or a quilted one with its flap
===========  =============================================  ======================================

The record's color is the mat or the liner. The light is :data:`kit_play_parts.LIGHT`, from above.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import Fill, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_play_parts import (
    LIGHT,
    box,
    clip,
    flat,
    gloss,
    ink,
    oval,
    solid,
    wash,
    within,
)

Point = tuple[float, float]
WHITE, BLACK, STEEL, HOLE = "#ffffff", "#000000", "#c3c9d0", "#14161a"


# --------------------------------------------------------------------------
# Outlines
# --------------------------------------------------------------------------


def rounded(points: list[Point], r: float) -> str:
    """The closed outline through ``points``, each corner rounded by ``r``."""
    out: list[str] = []
    for k, (x, y) in enumerate(points):
        ends = []
        for px, py in (points[k - 1], points[(k + 1) % len(points)]):
            far = math.hypot(px - x, py - y)
            t = min(r / far, 0.5)
            ends.append((x + (px - x) * t, y + (py - y) * t))
        (ax, ay), (bx, by) = ends
        out.append(f"{'L' if out else 'M'}{ax:.1f},{ay:.1f} Q{x:.1f},{y:.1f} {bx:.1f},{by:.1f}")
    return " ".join(out) + " Z"


def inset(points: list[Point], d: float) -> list[Point]:
    """``points``, listed clockwise, with every side moved ``d`` inward."""
    sides = []
    for k, (x, y) in enumerate(points):
        nx, ny = points[(k + 1) % len(points)]
        ux, uy = (nx - x) / math.hypot(nx - x, ny - y), (ny - y) / math.hypot(nx - x, ny - y)
        sides.append((x - uy * d, y + ux * d, ux, uy))
    out = []
    for k, (x, y, ux, uy) in enumerate(sides):
        px, py, vx, vy = sides[k - 1]
        t = ((x - px) * uy - (y - py) * ux) / (vx * uy - vy * ux)
        out.append((px + vx * t, py + vy * t))
    return out


def dashed(d: str, width: float, color: str, dash: str = "5 4", opacity: float = 0.9) -> str:
    """A row of stitches along ``d``."""
    return ink(d, width, opacity, color).replace("/>", f' stroke-dasharray="{dash}"/>')


# --------------------------------------------------------------------------
# Floor mats
# --------------------------------------------------------------------------

#: A front mat's size, and its outline with the corner by the door cut off for the wheel arch. The
#: driver's mat is on the left; the passenger's is its mirror image.
_W, _H = 164.0, 252.0
_FRONT: list[Point] = [(50, 0), (152, 4), (160, 60), (164, 252), (2, 252), (0, 84)]
#: A rear mat, notched by the rail of the seat before it.
_REAR_H = 120.0
_REAR: list[Point] = [(4, 0), (112, 0), (122, 24), (160, 26), (164, 120), (0, 120)]


def _mirrored(points: list[Point]) -> list[Point]:
    return [(_W - x, y) for x, y in reversed(points)]


def _hooks(h: float) -> list[str]:
    """The two steel eyelets that drop over the car's floor hooks."""
    rings = " ".join(oval(x, h - 22, 7, 7) for x in (34, 130))
    holes = " ".join(oval(x, h - 22, 3.6, 3.6) for x in (34, 130))
    return [_path(rings, STEEL, 1.4), flat(holes, HOLE)]


def _grooves(d: str, color: str, width: float) -> list[str]:
    """Channels along ``d``: the dark of each, and the light on its far edge."""
    return [
        ink(d, width, 0.9, _shade(color, 0.5)),
        f'<g transform="translate({width * 0.55:g} 0)">{ink(d, width * 0.3, 0.55, _tint(color, 0.6))}</g>',
    ]


def _channels(cid: str, points: list[Point], h: float, color: str) -> list[str]:
    """Deep channels from toe to heel in two fields, inside a raised frame."""
    frame = rounded(inset(points, 17), 9)
    mid = h * 0.42
    runs = " ".join(
        f"M{x},{a:g} L{x},{b:g}"
        for x in range(30, 142, 13)
        for a, b in ((mid * 0.2 + 12, mid - 6), (mid + 8, h - 40))
    )
    return [
        clip(cid, rounded(inset(points, 21), 7)),
        *_grooves(frame, color, 4),
        *(within(cid, part) for part in _grooves(runs, color, 6)),
    ]


def _trim_lines(cid: str, points: list[Point], h: float, color: str) -> list[str]:
    """Rows of raised bars, and round them the guide lines it is cut along to fit a smaller floor."""
    bars = " ".join(
        f"M{x + (13 if j % 2 else 0)},{y} l14,0"
        for j, y in enumerate(range(20, int(h) - 30, 11))
        for x in range(12, 160, 27)
    )
    guides = [rounded(inset(points, d), 10) for d in (11, 20, 29)]
    return [
        clip(cid, rounded(inset(points, 38), 6)),
        *(part for d in guides for part in _grooves(d, color, 2.4)),
        *_grooves(rounded(inset(points, 36), 8), color, 3),
        within(cid, ink(bars, 6, 0.85, _shade(color, 0.5))),
        within(cid, ink(bars.replace("l14,0", "m0,-1.6 l14,0"), 3, 0.7, _tint(color, 0.4))),
    ]


def _deep_dish(cid: str, points: list[Point], h: float, color: str) -> list[str]:
    """A raised lip all round, the wall inside it, and a floor of V channels below."""
    wall, floor = rounded(inset(points, 9), 11), rounded(inset(points, 21), 9)
    vees = " ".join(f"M10,{y} L82,{y + 30} L154,{y}" for y in range(-20, int(h), 17))
    return [
        clip(cid, rounded(inset(points, 25), 8)),
        _path(wall, _shade(color, 0.55), 1.6),
        ink(wall, 2.4, 0.5, WHITE),
        _path(floor, _tint(color, 0.08), 2),
        wash(floor, "slab"),
        *(within(cid, part) for part in _grooves(vees, color, 5)),
    ]


def _tufts(x0: int, y0: int, x1: int, y1: int, step: int) -> tuple[str, str]:
    """The pile between the corners given, as the shaded and the lit side of each tuft."""
    spots = [
        (x + (step / 2 if j % 2 else 0), y, (i * 5 + j * 3) % 4)
        for j, y in enumerate(range(y0, y1, step - 1))
        for i, x in enumerate(range(x0, x1, step))
    ]
    dark = " ".join(f"M{x:g},{y} l{k - 1},-4" for x, y, k in spots)
    lit = " ".join(f"M{x + 2.4:g},{y - 1} l{k - 1},-4" for x, y, k in spots)
    return dark, lit


def _pile(cid: str, points: list[Point], h: float, color: str, plush: bool) -> list[str]:
    """Carpet pile in a bound, sewn edge. A plush one is deeper, and brushed in stripes."""
    inner = rounded(inset(points, 11), 10)
    dark, lit = _tufts(6, 8, 162, int(h), 9 if plush else 7)
    stripes = " ".join(f"M{x},0 l33,0 l0,{h:g} l-33,0 Z" for x in (-4, 62, 128))
    return [
        clip(cid, inner),
        *([within(cid, flat(stripes, WHITE, 0.16))] if plush else []),
        within(cid, ink(dark, 3 if plush else 2.2, 0.55, _shade(color, 0.45))),
        within(cid, ink(lit, 2.2 if plush else 1.5, 0.6, _tint(color, 0.55))),
        ink(inner, 5, 0.3, BLACK),
        dashed(rounded(inset(points, 5.5), 12), 1.8, _tint(color, 0.7), "5 3"),
    ]


def _heel_pad(color: str) -> list[str]:
    """The ribbed vinyl pad sewn in where the driver's heel rests."""
    pad = box(44, 142, 84, 78, 10)
    ribs = " ".join(f"M56,{y} L116,{y}" for y in range(156, 212, 9))
    return [
        *solid(pad, _shade(color, 0.42), "slab", 2),
        dashed(box(48, 146, 76, 70, 7), 1.4, _tint(color, 0.6), "4 3"),
        *_grooves(ribs, _shade(color, 0.42), 3.4),
    ]


def _mat(cid: str, points: list[Point], h: float, paint: str, fill: Fill, material: str,
         kind: str, heel: bool) -> list[str]:  # fmt: skip
    """One mat in its ``material``: the edge that shows its thickness, its face and its hooks."""
    color = fill.base
    outline = rounded(points, 16)
    thick = rounded([(x, y + 5) for x, y in points], 16)
    carpet = kind == "Carpet"
    if carpet:
        face = _pile(cid, points, h, color, material == "Plush Carpet")
    elif material == "Thermoplastic":
        face = _deep_dish(cid, points, h, color)
    elif kind == "Trim-to-Fit":
        face = _trim_lines(cid, points, h, color)
    else:
        face = _channels(cid, points, h, color)
    toe = [x for x, y in points if y < 10]
    shine = [] if carpet else [gloss(f"M{min(toe) + 14:g},8 L{max(toe) - 14:g},8", 4, 0.5)]
    return [
        _path(thick, _shade(color, 0.6), 2),
        *solid(outline, paint, "matte" if carpet else "slab", 2.4),
        *face,
        *(_heel_pad(color) if heel else []),
        *_hooks(h),
        *shine,
    ]


def car_mats(paint: str, fill: Fill, label: str | None, style: str = "rubber", material: str = "",
             floor_mat_type: str = "", coverage: str = "Front Pair") -> list[str]:  # fmt: skip
    """The mats of a set, laid out as they lie in the car: the front pair, and behind it the two
    rear mats of a 4-piece set. The driver's plush mat has the heel pad."""
    kind = "Carpet" if style == "carpet" else floor_mat_type
    four = coverage == "4-Piece Set"
    k = 0.84 if four else 1.0
    left, right = 200 - 4 - _W * k, 204.0
    top = 30.0 if four else 70.0
    rows = [("front", _FRONT, _H, top)]
    if four:
        rows.append(("rear", _REAR, _REAR_H, top + _H * k + 10))
    out = [LIGHT]
    for name, points, h, y in rows:
        for x, side in ((left, points), (right, _mirrored(points))):
            heel = material == "Plush Carpet" and name == "front" and x == left
            cid = f"{name}-{'l' if x == left else 'r'}"
            drawn = _mat(cid, side, h, paint, fill, material, kind, heel)
            out += [f'<g class="mat" transform="translate({x:g} {y:g}) scale({k:g})">', *drawn, "</g>"]  # fmt: skip
    return out


# --------------------------------------------------------------------------
# Trunk liners
# --------------------------------------------------------------------------

#: The cargo floor: narrow at the seats, with the wheel arches let into its sides.
_CARGO: list[Point] = [
    (62, 42), (338, 42), (348, 118), (330, 140), (338, 226), (362, 250), (370, 348), (30, 348),
    (38, 250), (62, 226), (70, 140), (52, 118),
]  # fmt: skip
#: The same floor where a flap hangs from its near edge.
_ABOVE_FLAP: list[Point] = [
    (66, 34), (334, 34), (342, 96), (326, 114), (332, 176), (354, 196), (360, 262), (40, 262),
    (46, 196), (68, 176), (74, 114), (58, 96),
]  # fmt: skip


def _tray(paint: str, color: str) -> list[str]:
    """A molded tray: its lip, the raised walls inside it, and a floor of raised treads."""
    lip = rounded(_CARGO, 20)
    wall = rounded(inset(_CARGO, 9), 16)
    low = [(x, y + 5) for x, y in inset(_CARGO, 30)]
    floor = rounded(low, 10)
    spots = [(x + (11 if j % 2 else 0), y, j % 2) for j, y in enumerate(range(70, 340, 15)) for x in range(60, 345, 22)]  # fmt: skip
    treads = " ".join(f"M{x},{y} l11,{6 if lean else -6}" for x, y, lean in spots)
    high = inset(_CARGO, 11)
    corners = " ".join(f"M{high[k][0]:.0f},{high[k][1]:.0f} L{x:.0f},{y:.0f}" for k, (x, y) in enumerate(low))  # fmt: skip
    return [
        _path(rounded([(x, y + 6) for x, y in _CARGO], 20), _shade(color, 0.6), 2),
        *solid(lip, _tint(color, 0.14), "slab", 2.8),
        _path(wall, _shade(color, 0.4), 1.8),
        wash(wall, "drum"),
        ink(corners, 2.4, 0.4, _tint(color, 0.5)),
        ink(wall, 2, 0.45, WHITE),
        *solid(floor, paint, "matte", 2.2),
        clip("tray", rounded(inset(low, 9), 6)),
        within("tray", ink(treads.replace(" l", " m0,2.4 l"), 6, 0.8, _shade(color, 0.55))),
        within("tray", ink(treads, 4.4, 0.9, _tint(color, 0.28))),
        gloss("M92,48 L246,48", 4, 0.6),
    ]


def _weave(cid: str, color: str) -> list[str]:
    """The basket weave of Oxford cloth, cut to the clip ``cid``."""
    across = " ".join(f"M24,{y} L376,{y}" for y in range(36, 356, 7))
    down = " ".join(f"M{x},34 L{x},356" for x in range(26, 376, 7))
    return [within(cid, ink(across, 2.2, 0.5, _shade(color, 0.42))),
            within(cid, ink(down, 2, 0.34, _tint(color, 0.5)))]  # fmt: skip


def _drops() -> list[str]:
    """Water standing in beads on the coated cloth."""
    at = ((120, 176, 11), (143, 196, 6), (112, 204, 5), (252, 120, 8), (270, 136, 5), (236, 262, 9), (218, 280, 5))  # fmt: skip
    return [
        flat(" ".join(oval(x + 1, y + 2, r, r * 0.8) for x, y, r in at), BLACK, 0.35),
        flat(" ".join(oval(x, y, r, r * 0.8) for x, y, r in at), "#cfe6f5", 0.85),
        flat(" ".join(oval(x - r * 0.3, y - r * 0.3, r * 0.3, r * 0.2) for x, y, r in at), WHITE),
    ]


def _cloth(paint: str, color: str) -> list[str]:
    """A sheet of coated cloth with a bound edge, one corner turned back from its gray lining."""
    points = [*_CARGO[:6], (366, 292), (308, 348), *_CARGO[7:]]
    face, hem = rounded(points, 12), rounded(inset(points, 7), 9)
    turned = rounded([(366, 292), (308, 348), (300, 286)], 9)
    folds = "M62,142 Q200,156 338,142 M52,246 Q200,262 348,246"
    return [
        _path(rounded([(x, y + 4) for x, y in points], 12), _shade(color, 0.6), 2),
        *solid(face, paint, "matte", 2.6),
        clip("cloth", face),
        *_weave("cloth", color),
        within("cloth", ink(folds, 9, 0.16, BLACK)),
        within("cloth", ink(folds.replace("142", "136").replace("246", "240"), 5, 0.35, WHITE)),
        ink(hem, 2, 0.5, _shade(color, 0.6)),
        dashed(rounded(inset(points, 11), 8), 1.8, _tint(color, 0.7)),
        *_drops(),
        *solid(turned, "#a9b0b8", "slab", 2.2),
    ]  # fmt: skip


def _quilt(cid: str, x0: int, y0: int, x1: int, y1: int, color: str) -> list[str]:
    """Diamond quilting between the corners given: each seam sunk, each pad lit, cut to ``cid``."""
    tall, step = y1 - y0, 34
    lines = " ".join(
        f"M{x},{y0} l{lean},{tall}"
        for x in range(x0 - tall, x1 + tall, step)
        for lean in (tall, -tall)
    )
    pads = " ".join(
        f"M{x + (step / 2 if j % 2 else 0) - 6:g},{y} q6,-7 12,0"
        for j, y in enumerate(range(y0 + 13, y1, step // 2))
        for x in range(x0, x1, step)
    )
    return [
        within(cid, ink(pads, 5, 0.42, _tint(color, 0.6))),
        within(cid, ink(lines, 5, 0.28, BLACK)),
        within(cid, dashed(lines, 1.8, _shade(color, 0.55), "4 3")),
    ]


def _flapped(paint: str, color: str) -> list[str]:
    """A quilted liner whose flap hangs from its near edge, over the bumper."""
    face = rounded(_ABOVE_FLAP, 14)
    flap = rounded([(42, 262), (358, 262), (372, 356), (28, 356)], 12)
    return [
        *solid(face, paint, "matte", 2.6),
        clip("quilt", rounded(inset(_ABOVE_FLAP, 9), 10)),
        *_quilt("quilt", 40, 34, 360, 262, color),
        dashed(rounded(inset(_ABOVE_FLAP, 5), 11), 1.8, _tint(color, 0.7)),
        *solid(flap, _shade(color, 0.14), "slab", 2.6),
        clip("flap", rounded([(50, 270), (350, 270), (362, 348), (38, 348)], 8)),
        *_quilt("flap", 28, 268, 372, 352, _shade(color, 0.14)),
        dashed("M50,272 L350,272 L363,349 L37,349 Z", 1.8, _tint(color, 0.7)),
        gloss("M52,262 L348,262", 7, 0.34),
    ]


def cargo_liner(paint: str, fill: Fill, label: str | None, style: str = "tray",
                liner_type: str = "") -> list[str]:  # fmt: skip
    """A trunk liner lying in the trunk, seen from behind the car."""
    if style == "tray":
        return [LIGHT, *_tray(paint, fill.base)]
    if liner_type == "Fabric with Bumper Flap":
        return [LIGHT, *_flapped(paint, fill.base)]
    return [LIGHT, *_cloth(paint, fill.base)]


DRAWINGS = {"car mats": car_mats, "cargo liner": cargo_liner}
