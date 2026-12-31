"""The textured drawings of swimsuits, bikini tops and bottoms, swim bottoms, tankinis, swim shorts,
kids' swimsuits, cover-ups and changing robes (gen#1200).

Each garment is drawn alone, laid flat, as a shop photographs it: the cloth in the record's fill
under one light from the upper left, with its own weave, the lining seen in its neck, waist or legs,
and its seams, bindings, ties and cords. What a record states is drawn and marked as
:mod:`kit_swimwear` lists it.

Outlines are in the kit's ink, so a house style draws them in its brand's color and hand; a dark
cloth gets a fine light line along its edges too. A named part is marked ``part-<part>`` and what
lies on it ``part-<part>-over``, so :mod:`details` colors the part under them. Ties and cords are
filled ribbons, not strokes.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import re
from collections.abc import Sequence

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    Fill,
    _highlight,
    _line,
    _mirror,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _light
from synthetic_ecommerce_data.domains.retail.kit_underwear import _g, _hi

_LIGHT = "swim-light"
_STITCH = ' stroke-dasharray="4 3"'
_METAL = "#c9ced4"
#: The whites and creams these garments are sold in, on which a white cord or lining is lost.
_WHITES = ("#ffffff", "#f4f1ea", "#efe8d8")

Point = tuple[float, float]

# --------------------------------------------------------------------------
# Cloth, lining, ties and trims
# --------------------------------------------------------------------------


def _dark_cloth(fill: Fill) -> bool:
    """Whether the ink outline would be lost on the cloth."""
    return _hi(fill) != INK


def _seam(fill: Fill) -> str:
    """The thread of a seam: darker than a light cloth, lighter than a dark one."""
    return _tint(fill.base, 0.42) if _dark_cloth(fill) else _shade(fill.base, 0.42)


def _lining(fill: Fill) -> str:
    """The lining, seen inside a neck, a waist or a leg."""
    return _tint(fill.base, 0.24) if _dark_cloth(fill) else _shade(fill.base, 0.22)


#: cloth -> (tile width, tile height, the lines of one tile, their width, their opacity)
_WEAVES = {
    "tricot": (4, 7, "M0.5,0 L2,3.5 L0.5,7 M2.5,0 L4,3.5 L2.5,7", 0.6, 0.2),
    "quick_dry": (7, 7, "M0,7 L7,0 M0,3.5 L3.5,0 M3.5,7 L7,3.5", 0.6, 0.2),
    "mesh": (8, 8, "M0,0 L8,8 M8,0 L0,8", 1.0, 0.5),
    "cotton": (9, 9, "M0,2 L9,2 M0,6 L5,6 M2,0 L2,9 M7,3 L7,9", 0.7, 0.14),
    "voile": (5, 12, "M1,0 L1,12 M3.5,0 L3.5,12", 0.5, 0.2),
    "shell": (10, 10, "M0,0 L10,0 M0,0 L0,10", 0.6, 0.1),
    "towelling": (12, 10, "M1,4 Q3,-1 5,4 M7,9 Q9,4 11,9", 1.2, 0.42),
    "fleece": (24, 20, "M3,6 Q6,1 9,6 Q12,10 15,6 M15,16 Q18,11 21,16 M2,15 Q5,19 8,14", 1.5, 0.42),
}  # fmt: skip


def _weave(cloth: str, fill: Fill) -> tuple[str, str]:
    """(the pattern to define, the paint that lays it) for ``cloth``."""
    w, h, d, width, opacity = _WEAVES[cloth]
    thread = "#ffffff" if _dark_cloth(fill) else _shade(fill.base, 0.45)
    pid = f"swim-{cloth}-{thread[1:]}"
    lines = f'<path d="{d}" fill="none" stroke="{thread}" stroke-width="{width}" stroke-opacity="{opacity}"/>'
    return (
        f'<pattern id="{pid}" width="{w}" height="{h}" patternUnits="userSpaceOnUse">{lines}</pattern>',
        f"url(#{pid})",
    )


def _over(d: str, paint: str, part: str = "") -> str:
    """``d`` laid over the cloth in ``paint`` (a weave, a light), over the named ``part``."""
    mark = f' class="part-{part}-over"' if part else ""
    return f'<path d="{d}" fill="{paint}" stroke="none"{mark}/>'


def _cloth(d: str, paint: str, web: str = "", part: str = "", width: float = 3.0) -> list[str]:
    """A piece of cloth: its fill and ink outline, its weave ``web`` and the light on it."""
    mark = f' class="part-{part}"' if part else ""
    return [
        _path(d, paint, width, mark),
        *([_over(d, web, part)] if web else []),
        _over(d, f"url(#{_LIGHT})", part),
    ]


def _edge(d: str, fill: Fill, width: float = 1.3) -> list[str]:
    """A fine light line on the edges of a dark garment, which its ink outline does not show."""
    return [_highlight(d, width, 0.5)] if _dark_cloth(fill) else []


def _stitched(d: str, fill: Fill, width: float = 1.3, part: str = "") -> str:
    """A row of stitches."""
    mark = f' class="part-{part}-over"' if part else ""
    return _line(d, width, _STITCH + mark, _seam(fill))


def _ribbon(points: Sequence[Point], width: float) -> str:
    """A flat ribbon ``width`` wide along the smooth curve through ``points``."""
    ends = [points[0], *points, points[-1]]
    way: list[Point] = []
    for p0, p1, p2, p3 in zip(ends, ends[1:], ends[2:], ends[3:], strict=False):
        for i in range(8):
            t = i / 8
            way.append((
                0.5 * (2 * p1[0] + (p2[0] - p0[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t**2 + (3 * p1[0] - p0[0] - 3 * p2[0] + p3[0]) * t**3),
                0.5 * (2 * p1[1] + (p2[1] - p0[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t**2 + (3 * p1[1] - p0[1] - 3 * p2[1] + p3[1]) * t**3),
            ))  # fmt: skip
    way.append(points[-1])
    left, right = [], []
    for i, (x, y) in enumerate(way):
        (ax, ay), (bx, by) = way[max(0, i - 1)], way[min(len(way) - 1, i + 1)]
        run = max(0.1, ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5)
        nx, ny = -(by - ay) / run * width / 2, (bx - ax) / run * width / 2
        left.append(f"{x + nx:.1f},{y + ny:.1f}")
        right.append(f"{x - nx:.1f},{y - ny:.1f}")
    return "M" + " L".join(left + right[::-1]) + " Z"


def _tie(points: Sequence[Point], width: float, paint: str, fill: Fill, part: str = "") -> list[str]:
    """A tie of the garment's own cloth along ``points``, with a stitched middle."""
    mid = _ribbon(points, 0.4)
    return [*_cloth(_ribbon(points, width), paint, part=part, width=1.8), _line(mid, 0.8, f' stroke-opacity=".6"{f" class={chr(34)}part-{part}-over{chr(34)}" if part else ""}', _seam(fill))]


def _point(curve: tuple[Point, ...], t: float) -> Point:
    """The point ``t`` of the way along a curve, given by its ends and the pulls between them."""
    while len(curve) > 1:
        curve = tuple(((1 - t) * a + t * c, (1 - t) * b + t * d) for (a, b), (c, d) in zip(curve, curve[1:], strict=False))
    return curve[0]


def _half_at(curve: tuple[Point, ...], y: float) -> float:
    """How far from the middle a garment's side ``curve``, which runs down the sheet, is at ``y``."""
    lo, hi = 0.0, 1.0
    for _ in range(20):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _point(curve, mid)[1] < y else (lo, mid)
    return abs(200 - _point(curve, lo)[0])


def _fold(x0: float, y0: float, x1: float, y1: float, bow: float, wide: float, opacity: float = 0.09) -> str:
    """A soft crease from one point to another, pointed at both ends."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return _dim(f"M{x0:g},{y0:g} Q{mx + bow:g},{my:g} {x1:g},{y1:g} Q{mx + bow + wide:g},{my + wide * 0.4:g} {x0:g},{y0:g} Z", opacity)


def _across(points: Sequence[Point]) -> list[Point]:
    """``points`` on the other side of the garment."""
    return [(400 - x, y) for x, y in points]


def _at_width(parts: list[str], share: float) -> list[str]:
    """``parts``, plotted on the whole sheet, at ``share`` of that width: a long garment keeps its
    true proportions. Outlines and stitches keep their thickness, and a cloth's weave its scale."""

    def nearer(x: str) -> str:
        return f"{round(200 + share * (float(x) - 200), 1):g}"

    def drawn(part: str) -> str:
        if part.startswith(("<pattern", "<linearGradient")):
            return part
        part = re.sub(r' d="([^"]+)"', lambda d: f' d="{re.sub(r"(-?[0-9.]+),", lambda x: nearer(x[1]) + ",", d[1])}"', part)
        part = re.sub(r' cx="([^"]+)"', lambda x: f' cx="{nearer(x[1])}"', part)
        part = re.sub(r' rx="([0-9.]+)" ry=', lambda x: f' rx="{float(x[1]) * share:.1f}" ry=', part)
        return re.sub(r'<rect x="([^"]+)" y="([^"]+)" width="([^"]+)"', lambda x: f'<rect x="{nearer(x[1])}" y="{x[2]}" width="{float(x[3]) * share:.1f}"', part)

    return [drawn(part) for part in parts]


def _care_label(x: float, y: float) -> list[str]:
    """The woven label sewn inside a neck or a waist, with no words on it."""
    return [
        f'<rect x="{x - 14:g}" y="{y:g}" width="28" height="14" rx="1.5" fill="#fbfaf6" stroke="{INK}" stroke-width="1"/>',
        _line(f"M{x - 9:g},{y + 5:g} L{x + 9:g},{y + 5:g} M{x - 9:g},{y + 9:g} L{x + 4:g},{y + 9:g}", 1.0, "", "#9aa0a6"),
    ]


def _ring(x: float, y: float, r: float = 7) -> str:
    """A metal ring or eyelet."""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="none" stroke="{INK}" stroke-width="5"/><circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="none" stroke="{_METAL}" stroke-width="2.6"/>'


def _slider(x: float, y: float, w: float) -> str:
    """The slider that adjusts a strap."""
    return f'<rect x="{x - w / 2:g}" y="{y:g}" width="{w:g}" height="9" rx="2" fill="{_METAL}" stroke="{INK}" stroke-width="1.4" class="part-straps-over"/>'


def _gathers(x0: float, x1: float, ys: range, sag: float, fill: Fill) -> list[str]:
    """Cloth gathered between two seams: a shaded crease and a lit ridge for each fold."""
    out = []
    for i, y in enumerate(ys):
        dip = sag if i % 2 else sag * 0.4
        mid = (x0 + x1) / 2
        out.append(_dim(f"M{x0:g},{y} Q{mid:g},{y + dip:g} {x1:g},{y} Q{mid:g},{y + dip + 9:g} {x0:g},{y} Z", 0.17))
        out.append(_highlight(f"M{x0 + 6:g},{y + 6} Q{mid:g},{y + dip + 11:g} {x1 - 6:g},{y + 6}", 1.6, 0.3))
    side = f"M{x0:g},{ys[0] - 4} L{x0:g},{ys[-1] + 8} M{x1:g},{ys[0] - 4} L{x1:g},{ys[-1] + 8}"
    return [*out, _line(side, 1.6, "", _seam(fill))]


# --------------------------------------------------------------------------
# Swimsuit
# --------------------------------------------------------------------------

#: cut -> the front's left edge from the middle of its neck to its underarm
_NECKS = {
    "scoop": "M200,140 Q140,138 134,92 L92,92 Q88,134 50,152",
    "plunge": "M200,204 Q156,158 134,92 L92,92 Q88,134 50,152",
    "halter": "M200,112 Q176,108 166,82 L128,82 Q112,130 50,152",
}
#: leg cut -> (hip y, hip x, the front leg curve's pull x and y, the back's)
_LEGS = {"regular": (276, 42, 104, 284, 72, 322), "high": (238, 38, 116, 240, 68, 292)}
#: A one piece is about two thirds as wide as it is long.
_SUIT_WIDTH = 0.68
#: cut -> a padded cup, its upper edge along the neck and the arm
_CUPS = {
    "scoop": "M94,122 Q74,144 72,166 Q82,208 134,208 Q182,204 192,152 Q150,146 132,122 Z",
    "plunge": "M94,116 Q74,142 72,166 Q80,212 132,212 Q168,212 184,194 Q154,156 134,116 Z",
    "halter": "M116,128 Q82,146 74,166 Q82,210 134,210 Q184,206 192,152 Q176,132 158,124 Z",
}


def _cup(d: str, fill: Fill, flip: bool) -> str:
    """The seam that holds a removable pad between the cloth and its lining, seen flat."""
    turn = _mirror if flip else (lambda p: p)
    return _g("cup", [_lit(d, 0.08), _line(d, 1.7, "", _seam(fill)), _stitched(turn("M80,186 Q132,176 182,186"), fill, 1.1)])


def swimsuit(
    paint: str, fill: Fill, label: str | None, cut: str = "scoop", tummy: str = "no", padded: str = "no", leg: str = "regular"
) -> list[str]:
    """A one piece laid flat: the lined back seen in the neck and past the legs, the front with its
    bound legs, and its padded cups and gathered panel where the record states them."""
    cut = cut.replace("-", "_")
    tricot, web = _weave("tricot", fill)
    hy, hx, qx, qy, bx, by = _LEGS["high" if leg == "high" else "regular"]
    out = [_light(_LIGHT), tricot, _shadow(200, 354, 96)]
    side = f"C66,190 62,{hy - 36} {hx},{hy}"
    down = f"{side} Q{qx},{qy} 162,352 L200,354"
    back_down = f"{side} Q{bx},{by} 160,352 L200,354"
    lining = _lining(fill)
    straps: list[str] = []
    if cut == "one_shoulder":
        # one wide strap, and the neck runs down to the other arm
        neck = "M164,92 Q206,128 350,142"
        up = _backwards("M200,120 L50,142", down).rsplit(" L", 1)[0]
        front = f"M164,92 L80,92 Q80,134 50,152 {down} {up} Q206,128 164,92 Z"
        back_up = _backwards("M200,120 L50,142", back_down).rsplit(" L", 1)[0]
        back = f"M80,96 L50,152 {back_down} {back_up} L348,142 Q212,104 150,90 Z"
        strap = "M80,93 Q82,58 102,32 L172,32 Q160,60 164,93 Z"
        straps = [*_cloth(strap, paint, web, "straps"), _stitched("M88,90 Q90,60 108,38 M156,90 Q153,60 164,38", fill, part="straps")]
        out.append(_path(back, lining, 2.2))
    else:
        half = _NECKS.get(cut, _NECKS["scoop"])
        neck = half.split(" L")[0]
        front = f"{half} {down} {_backwards(half, down)} Z"
        top = "M200,176 Q120,176 52,150" if cut == "halter" else "M200,112 Q144,112 130,92 L94,92 L52,150"
        out.append(_path(f"{top} {back_down} {_backwards(top, back_down)} Z", lining, 2.2))
        if cut == "halter":
            # two ties knotted at the back of the neck
            for pts in ([(147, 84), (150, 66), (172, 50), (197, 46)], [(199, 46), (178, 32), (154, 38), (158, 52), (199, 47)], [(199, 46), (188, 60), (190, 76), (182, 88)]):
                for tie in (pts, _across(pts)):
                    straps += _tie(tie, 24 if pts[0][1] == 84 else 10, paint, fill, "straps")
            straps.append(_path("M190,39 Q200,35 210,39 L211,53 Q200,57 189,53 Z", paint, 1.8, ' class="part-straps"'))
        else:
            out += _care_label(200, 117)
            strap = "M92,93 Q92,58 104,32 L140,32 Q132,60 134,93 Z"
            stitch = "M99,90 Q99,60 110,38 M127,90 Q126,60 134,38"
            for one, st in ((strap, stitch), (_mirror(strap), _mirror(stitch))):
                straps += [*_cloth(one, paint, web, "straps"), _stitched(st, fill, part="straps")]
    outer = f"M50,152 {side}"
    leg_edge = f"M{hx},{hy} Q{qx},{qy} 162,352"
    out += [
        *_cloth(front, paint, web),
        # shade down the far side, two soft creases at the waist, the sheen of the knit
        _dim(f"{_mirror(outer)} Q{400 - hx - 34},{hy - 30} 326,160 Z", 0.1),
        _fold(74, 216, 172, 232, 0, 12), _fold(330, 226, 246, 246, 0, 10),
        _highlight(f"M72,166 Q82,{(166 + hy) / 2:g} {hx + 27},{hy - 18}", 7, 0.32),
        *_edge(neck, fill), *([] if cut == "one_shoulder" else _edge(_mirror(neck), fill)),
    ]  # fmt: skip
    for d in (outer, leg_edge):
        out += [*_edge(d, fill), *_edge(_mirror(d), fill)]
    if tummy == "yes":
        out.append(_g("ruching", _gathers(112, 288, range(216, 280, 13), 14, fill)))
    if padded == "yes":
        one = _CUPS.get(cut, "M94,122 Q74,144 72,166 Q82,210 134,210 Q184,206 192,156 Q176,136 158,122 Z")
        out += [_cup(one, fill, False), _cup(_mirror("M100,140 Q80,146 72,166 Q82,210 134,210 Q184,206 192,152 Q160,142 100,140 Z") if cut == "one_shoulder" else _mirror(one), fill, True)]
    # the lined gusset, between the two leg bindings
    leg_curve = ((hx, hy), (qx, qy), (162, 352))
    gx, gy = _point(leg_curve, 0.8)
    px, py = qx + 0.8 * (162 - qx), qy + 0.8 * (352 - qy)
    gusset = f"M{gx:.1f},{gy:.1f} Q200,{gy + 14:.1f} {400 - gx:.1f},{gy:.1f} Q{400 - px:.1f},{py:.1f} 238,352 Q200,356 162,352 Q{px:.1f},{py:.1f} {gx:.1f},{gy:.1f} Z"
    out += [*_cloth(gusset, paint, web, "hem", 1.8), _stitched(f"M{gx + 4:.1f},{gy + 6:.1f} Q200,{gy + 20:.1f} {396 - gx:.1f},{gy + 6:.1f}", fill, part="hem")]
    bind = f"M{hx + 10},{hy - 6} Q{qx + 10},{qy - 8} 171,346"
    for d in (bind, _mirror(bind)):
        out.append(_g("leg-opening", [_stitched(d, fill, 1.5)]))
    return _at_width([*out, *straps], _SUIT_WIDTH)


def _backwards(half: str, down: str) -> str:
    """The right-hand edge of a front whose left-hand one is ``half`` then ``down``, walked back up
    from the foot to the middle of the neck."""
    cmds: list[tuple[str, list[str]]] = []
    for token in f"{half} {down}".split():
        if token[0].isalpha():
            cmds.append((token[0], [token[1:]]))
        else:
            cmds[-1][1].append(token)
    ends = [c[1][-1] for c in cmds]
    out = []
    for i in range(len(cmds) - 1, 0, -1):
        cmd, pts = cmds[i]
        out.append(cmd + " ".join([*reversed(pts[:-1]), ends[i - 1]]))
    return _mirror(" ".join(out))


# --------------------------------------------------------------------------
# Bikini tops
# --------------------------------------------------------------------------


def _triangle_top(paint: str, fill: Fill, web: str, padded: bool) -> list[str]:
    """Two sliding triangles on one cord, with a pair of ties for the neck and one for the back."""
    cup = "M120,84 Q190,170 192,318 Q112,330 32,312 Q38,176 120,84 Z"
    out: list[str] = []
    for pts in (
        [(52, 262), (38, 226), (50, 188), (36, 152), (48, 120), (74, 116)],
    ):
        for tie in (pts, _across(pts)):
            out += _tie(tie, 10, paint, fill)
    for d, neck in ((cup, [(120, 96), (112, 66), (134, 40), (166, 46), (178, 72), (160, 94), (164, 118)]), (_mirror(cup), _across([(120, 96), (112, 66), (134, 40), (166, 46), (178, 72), (160, 94), (164, 118)]))):
        out.append(_g("strap", _tie(neck, 13, paint, fill, "straps")))
        parts = _cloth(d, paint, web)
        flip = (lambda p: p) if d == cup else _mirror
        parts += [
            _dim(flip("M192,318 Q190,170 120,84 Q160,200 158,322 Z"), 0.07),
            _stitched(flip("M120,98 Q180,176 183,308 M120,98 Q50,182 42,306"), fill),
            _highlight("M112,122 Q66,180 58,262" if d == cup else "M272,132 Q236,184 226,262", 7, 0.32),
            *_edge(flip("M120,84 Q190,170 192,318 M120,84 Q38,176 32,312"), fill),
        ]
        if padded:
            seam = flip("M52,292 Q58,190 118,124 Q168,194 172,292 Q112,304 52,292 Z")
            parts += [_dim(flip("M52,292 Q112,304 172,292 Q168,264 164,250 Q112,282 58,248 Z"), 0.08), _line(seam, 1.7, "", _seam(fill))]
        else:
            # gathered where the triangle slides on its cord
            parts.append(_line(flip("M62,312 Q66,290 74,272 M88,317 Q90,292 96,268 M114,319 L116,264 M140,318 Q138,292 134,270 M166,316 Q160,292 152,276"), 1.3, ' stroke-opacity=".7"', _seam(fill)))
        out.append(_g("cup", parts))
    # the casing the cord runs in
    band = "M32,312 Q112,330 192,318 L208,318 Q288,330 368,312 L366,332 Q288,348 208,338 L192,338 Q112,348 34,332 Z"
    return [*out, *_cloth(band, paint, width=2.4), _dim(band, 0.06), _stitched("M40,328 Q112,342 194,333 L206,333 Q288,342 360,328", fill)]


def _bandeau_top(paint: str, fill: Fill, web: str) -> list[str]:
    """A strapless band gathered at the middle, with its removable tie laid above it."""
    band = "M32,160 Q120,146 200,173 Q280,146 368,160 Q374,250 366,340 Q284,349 200,328 Q116,349 34,340 Q26,250 32,160 Z"
    back = "M40,164 Q200,125 360,164 L352,190 L48,190 Z"
    out = [_path(back, _lining(fill), 2.2), *_care_label(200, 148)]
    for pts in ([(193, 176), (150, 122), (92, 112), (78, 74), (118, 52), (152, 74), (140, 98)],):
        for tie in (pts, _across(pts)):
            out.append(_g("tie", _tie(tie, 13, paint, fill)))
    folds = (
        "M194,192 Q120,173 46,180 Q122,183 194,199 Z", "M192,215 Q118,203 42,219 Q118,213 192,223 Z",
        "M192,250 Q118,252 40,257 Q118,261 192,257 Z", "M192,284 Q118,301 44,301 Q120,310 193,292 Z",
    )  # fmt: skip
    body = [
        *_cloth(band, paint, web),
        *[_dim(d, 0.1) for f in folds for d in (f, _mirror(f))],
        _highlight("M52,196 Q120,189 184,208 M50,236 Q120,231 184,236 M56,280 Q120,282 184,271 M216,208 Q260,190 300,189", 3.5, 0.3),
        _dim("M368,160 Q374,250 366,340 Q340,345 318,344 Q346,252 330,155 Z", 0.08),
        *_edge("M32,160 Q120,146 200,173 Q280,146 368,160 M34,340 Q116,349 200,328 Q284,349 366,340", fill),
        _stitched("M36,171 Q120,157 196,182 M204,182 Q280,157 364,171 M38,330 Q116,338 196,320 M204,320 Q284,338 362,330", fill),
        _line("M66,160 Q60,252 66,340 M334,160 Q340,252 334,340", 1.6, "", _seam(fill)),
        *_cloth("M184,169 Q200,176 216,169 Q212,250 216,332 Q200,328 184,332 Q188,250 184,169 Z", paint, web, width=2.2),
        _line("M192,178 Q195,250 191,326 M201,180 L201,324 M209,178 Q206,250 210,326", 1.2, ' stroke-opacity=".7"', _seam(fill)),
    ]
    return [*out, _g("band", body)]


def _cupped_top(paint: str, fill: Fill, web: str, wired: bool, padded: bool) -> list[str]:
    """A top on two shoulder straps: cut straight across as a balcony, or underwired with the
    casing of its wires round deeper cups."""
    cup = (
        "M200,214 Q176,124 108,112 Q54,132 38,196 Q36,286 112,296 Q186,294 200,214 Z" if wired
        else "M194,170 Q124,150 48,132 Q30,206 50,262 Q82,300 126,298 Q182,290 194,232 Z"
    )  # fmt: skip
    band = "M30,232 Q34,196 46,180 L200,214 L354,180 Q366,196 370,232 L368,334 Q284,350 200,338 Q116,350 32,334 Z"
    back = "M44,190 Q120,150 200,156 Q280,150 356,190 L356,240 L44,240 Z"
    out = [_path(back, _lining(fill), 2.2), *(_care_label(200, 166) if wired else [])]
    top, x = (114, 108) if wired else (142, 76)
    strap = f"M{x - 15},{top + 8} Q{x - 8},{top - 40} {x + 26},34 L{x + 52},34 Q{x + 22},{top - 40} {x + 15},{top + 10} Z"
    for flip in (lambda p: p, _mirror):
        right = flip is _mirror
        sx = 400 - x - 13 if right else x + 13
        out.append(_g("strap", [
            *_cloth(flip(strap), paint, part="straps", width=2.4),
            _slider(sx, top - 46, 34),
        ]))  # fmt: skip
    out += [
        *_cloth(band, paint, web),
        _stitched("M36,322 Q116,338 200,326 Q284,338 364,322", fill),
        _line("M32,304 Q116,320 200,308 Q284,320 368,304", 1.6, "", _seam(fill)),
        *_edge("M32,334 Q116,350 200,338 Q284,350 368,334 M30,232 L32,334 M370,232 L368,334", fill),
    ]
    for flip in (lambda p: p, _mirror):
        left = flip is not _mirror
        parts = [
            *_cloth(flip(cup), paint, web, width=2.6),
            _dim(flip("M44,236 Q56,296 114,296 Q184,292 196,222 Q160,274 110,272 Q66,270 44,236 Z"), 0.09),
            *_edge(flip(cup), fill),
        ]
        if wired:
            parts.append(_highlight("M96,140 Q66,162 58,200" if left else "M288,136 Q258,152 242,180", 6, 0.36))
            parts.append(_stitched(flip("M190,206 Q166,136 110,123 Q66,140 50,192"), fill))
        else:
            parts.append(_highlight("M64,156 Q54,192 62,228" if left else "M222,196 Q226,216 236,236", 6, 0.36))
            parts.append(_stitched(flip("M188,180 Q124,161 56,144"), fill))
        if padded:
            parts.append(_line(flip("M44,206 Q110,176 196,218" if wired else "M42,216 Q110,204 193,226"), 1.7, "", _seam(fill)))
        out.append(_g("cup", parts))
    if wired:
        wire = "M36,200 Q30,308 112,308 Q196,306 204,216"
        for d in (wire, _mirror(wire)):
            out.append(_g("underwire", [_line(d, 8, "", INK), _line(d, 5, "", _tint(fill.base, 0.2) if _dark_cloth(fill) else _shade(fill.base, 0.14)), _stitched(d, fill, 1.1)]))
    bar = "M188,206 Q200,212 212,206 L212,246 Q200,252 188,246 Z"
    return [*out, *_cloth(bar, paint, web, width=2), _ring(200, 228, 8)]


def bikini_top(paint: str, fill: Fill, label: str | None, top_shape: str = "triangle", padded: str = "no") -> list[str]:
    """A bikini top laid flat: sliding triangles, a bandeau, a balcony or an underwired top."""
    tricot, web = _weave("tricot", fill)
    out = [_light(_LIGHT), tricot, _shadow(200, 352, 150)]
    if top_shape == "triangle":
        return out + _triangle_top(paint, fill, web, padded == "yes")
    if top_shape == "bandeau":
        return out + _bandeau_top(paint, fill, web)
    return out + _cupped_top(paint, fill, web, top_shape == "underwired", padded == "yes")


# --------------------------------------------------------------------------
# Bikini bottoms and swim bottoms
# --------------------------------------------------------------------------

#: rise or cut -> (waist y, waist half-width, hip y, hip half-width, foot y, gusset half-width, the
#: front leg curve's pull x and y from the middle, the back's, how far the front dips)
_BRIEFS = {
    "high": (58, 126, 222, 168, 338, 34, 70, 236, 108, 262, 8),
    "mid": (84, 150, 188, 171, 330, 34, 68, 206, 108, 234, 11),
    "low": (104, 162, 166, 171, 322, 34, 66, 186, 108, 218, 14),
    "bikini": (84, 154, 182, 171, 330, 36, 70, 200, 110, 230, 12),
    "high_waisted": (54, 124, 226, 168, 340, 36, 74, 240, 110, 266, 7),
}


def _swim_brief(
    cut: str, fill: Fill, paint: str, web: str, narrow: float = 0
) -> tuple[list[str], tuple[float, float, float, float, float, str]]:
    """A brief laid flat: the lined back seen in its waist and past its legs, the front with its
    bound legs and gusset. ``narrow`` takes its sides in, to leave room for ties."""
    wy, full_ww, hy, full_hw, gy, gw, qx, qy, bx, by, dip = _BRIEFS[cut]
    ww, hw = full_ww - narrow, full_hw - narrow
    side = f"Q{200 + (ww + hw) / 2 + 3:g},{(wy + hy) / 2:g} {200 + hw:g},{hy}"
    up = f"Q{200 - (ww + hw) / 2 - 3:g},{(wy + hy) / 2:g} {200 - ww:g},{wy}"
    front = f"M{200 - ww:g},{wy} Q200,{wy + 2 * dip} {200 + ww:g},{wy} {side} Q{200 + qx},{qy} {200 + gw},{gy} Q200,{gy + 6} {200 - gw},{gy} Q{200 - qx},{qy} {200 - hw:g},{hy} {up} Z"
    back = f"M{200 - ww:g},{wy} Q200,{wy - 14} {200 + ww:g},{wy} {side} Q{200 + bx},{by} {200 + gw},{gy} L{200 - gw},{gy} Q{200 - bx},{by} {200 - hw:g},{hy} {up} Z"
    leg = f"M{200 + hw:g},{hy} Q{200 + qx},{qy} {200 + gw},{gy}"
    bind = f"M{200 + hw - 9:g},{hy - 8} Q{200 + qx - 10},{qy - 10} {200 + gw - 9},{gy - 3}"
    back_leg = f"M{200 + hw:g},{hy} Q{200 + bx},{by} {200 + gw},{gy}"
    gusset = f"M{200 - gw - 5},{gy - 56} Q200,{gy - 42} {200 + gw + 5},{gy - 56}"
    out = [
        _path(back, _lining(fill), 2.4),
        *_edge(back_leg, fill), *_edge(_mirror(back_leg), fill),
        _line(f"M{208 - ww:g},{wy - 1} Q200,{wy - 8} {192 + ww:g},{wy - 1}", 1.2, _STITCH, _seam(fill)),
        *_cloth(front, paint, web),
        _dim(f"M{200 + ww:g},{wy} {side} Q{200 + qx},{qy} {200 + gw},{gy} Q{200 + qx - 36},{qy - 16} {200 + hw - 40:g},{hy - 12} Z", 0.09),
        _fold(200 - ww * 0.62, wy + 48, 182, gy - 64, -12, -16), _fold(200 + ww * 0.3, wy + 40, 214, gy - 80, 10, 12, 0.07),
        _highlight(f"M{200 - ww * 0.8:g},{wy + 42} Q{200 - ww * 0.85:g},{(wy + hy) / 2 + 14:g} {200 - hw * 0.82:g},{hy - 4}", 7, 0.34),
        _line(gusset, 1.8, "", _seam(fill)), _stitched(gusset.replace(f",{gy - 56}", f",{gy - 51}").replace(f",{gy - 42}", f",{gy - 37}"), fill, 1.1),
    ]  # fmt: skip
    for d in (leg, _mirror(leg)):
        out += _edge(d, fill)
    return out, (wy, ww, hy, hw, dip, bind)


def _top_band(wy: float, ww: float, deep: float, dip: float, lean: float, paint: str, fill: Fill, web: str = "") -> list[str]:
    """The band along the waist, marked as the ``waistband`` a title names."""
    d = f"M{200 - ww:g},{wy:g} Q200,{wy + 2 * dip:g} {200 + ww:g},{wy:g} L{200 + ww + lean:g},{wy + deep:g} Q200,{wy + deep + 2 * dip:g} {200 - ww - lean:g},{wy + deep:g} Z"
    return [
        *_cloth(d, paint, web, "waistband", 2.4),
        _over(d, "#000000", "waistband").replace("/>", ' fill-opacity=".06"/>'),
        _stitched(f"M{204 - ww - lean:g},{wy + deep - 4:g} Q200,{wy + deep - 4 + 2 * dip:g} {196 + ww + lean:g},{wy + deep - 4:g}", fill, part="waistband"),
        *_edge(f"M{200 - ww:g},{wy:g} Q200,{wy + 2 * dip:g} {200 + ww:g},{wy:g}", fill),
    ]


def bikini_bottoms(paint: str, fill: Fill, label: str | None, rise: str = "mid", tie_side: str = "no") -> list[str]:
    """Bikini bottoms laid flat: a narrow turned waist at the rise; a tie-side pair is knotted in a
    bow at each hip, the others are gathered at the side seams."""
    tricot, web = _weave("tricot", fill)
    tied = tie_side == "yes"
    cut = rise if rise in _BRIEFS else "mid"
    body, at = _swim_brief(cut, fill, paint, web, 24 if tied else 0)
    wy, ww, hy, hw, dip, bind = at
    out = [_light(_LIGHT), tricot, _shadow(200, 354, 112), *body]
    out += _top_band(wy, ww, 15, dip, 15 * (hw - ww) / (hy - wy), paint, fill)
    for d in (bind, _mirror(bind)):
        out.append(_g("leg-opening", [_stitched(d, fill, 1.5)]))
    if tied:
        x, y = 200 - (ww + hw) / 2 + 2, (wy + hy) / 2 + (10 if cut == "high" else 0)
        for flip in (list, _across):
            parts: list[str] = []
            for pts in (
                [(x, y), (x - 2, y + 40), (x - 16, y + 74), (x - 8, y + 104)],
                [(x, y), (x + 14, y + 38), (x + 10, y + 74), (x + 22, y + 100)],
                [(x, y), (x - 18, y - 24), (x - 22, y + 6), (x, y)],
                [(x, y), (x + 34, y - 30), (x + 46, y + 2), (x, y)],
            ):
                parts += _tie(flip(pts), 11, paint, fill)
            kx, ky = flip([(x, y)])[0]
            parts += _cloth(f"M{kx - 8:g},{ky - 8:g} Q{kx:g},{ky - 11:g} {kx + 8:g},{ky - 8:g} L{kx + 8:g},{ky + 8:g} Q{kx:g},{ky + 11:g} {kx - 8:g},{ky + 8:g} Z", paint, width=1.8)
            out.append(_g("tie", parts))
    else:
        # gathers where the side seams are drawn in
        s = 200 - ww + 6
        e = " ".join(f"M{s - (hw - ww) * f:.0f},{wy + (hy - wy) * f:.0f} Q{s + 22:.0f},{wy + (hy - wy) * f + 3:.0f} {s + 36:.0f},{wy + (hy - wy) * f + 12:.0f}" for f in (0.32, 0.5, 0.68))
        out += [_line(e, 1.3, ' stroke-opacity=".65"', _seam(fill)), _line(_mirror(e), 1.3, ' stroke-opacity=".65"', _seam(fill))]
    return out


def swim_bottoms(paint: str, fill: Fill, label: str | None, cut: str = "bikini") -> list[str]:
    """Plain swim bottoms laid flat: a deep waistband of doubled cloth, flat seams down the front
    and a small metal tab at the hip; a high-waisted pair has a deeper band and body."""
    tricot, web = _weave("tricot", fill)
    high = cut == "high_waisted"
    body, at = _swim_brief("high_waisted" if high else "bikini", fill, paint, web)
    wy, ww, hy, hw, dip, bind = at
    deep = 46 if high else 26
    out = [_light(_LIGHT), tricot, _shadow(200, 354, 112), *body, *_care_label(200, wy - 7)]
    out.append(_g("waistband", _top_band(wy, ww, deep, dip, deep * (hw - ww) / (hy - wy), paint, fill, web)))
    foot = 286 if high else 276  # where the panels meet the gusset
    panel = f"M{200 - ww * 0.5:g},{wy + deep + dip * 1.5:g} Q{200 - ww * 0.42:g},{(wy + foot) / 2 + 10:g} 164,{foot}"
    for d in (panel, _mirror(panel)):
        out.append(_line(d, 1.8, "", _seam(fill)))
    for d in (bind, _mirror(bind)):
        out += [_stitched(d, fill, 1.5)]
    tab = (200 + ww * 0.72, wy + deep / 2 + dip * 0.5)
    out.append(f'<rect x="{tab[0] - 13:g}" y="{tab[1] - 5:g}" width="26" height="10" rx="2" fill="{_METAL}" stroke="{INK}" stroke-width="1.3" class="part-waistband-over"/>')
    return out


# --------------------------------------------------------------------------
# Tankini
# --------------------------------------------------------------------------

#: length -> (strap top, neck y, underarm y, bust half-width, hem y, hem half-width)
_TANKINIS = {
    "crop": (44, 104, 164, 156, 322, 128),
    "hip": (28, 86, 140, 126, 354, 128),
    "long": (26, 74, 122, 108, 360, 120),
}


def tankini(paint: str, fill: Fill, label: str | None, length: str = "hip", support: str = "light") -> list[str]:
    """A swim top laid flat on two adjustable straps, its back seen in the neck: the hem falls at
    the record's length, and a shelf band or two wires hold the bust."""
    tricot, web = _weave("tricot", fill)
    st, ny, uy, bw, hem, hw = _TANKINIS.get(length, _TANKINIS["hip"])
    waist = (uy + hem) / 2 + 6
    wx = min(bw, hw)
    curve = ((200 - bw, uy), (208 - bw, uy + 52), (210 - wx, hem - 74), (200 - hw, hem))
    x = bw * 0.62  # where a strap meets the body
    left = f"M200,{ny + 46:g} Q{200 - x * 0.5:g},{ny + 44:g} {200 - x + 17:g},{ny:g} L{200 - x - 17:g},{ny:g} Q{200 - bw + 14:g},{uy - 22:g} {200 - bw:g},{uy:g}"
    down = f"C{208 - bw:g},{uy + 52:g} {210 - wx:g},{hem - 74:g} {200 - hw:g},{hem:g} Q{200 - hw / 2:g},{hem + 7:g} 200,{hem + 7:g}"
    front = f"{left} {down} {_backwards(left, down)} Z"
    back = f"M{200 - x:g},{ny + 4:g} Q200,{ny + 24:g} {200 + x:g},{ny + 4:g} L{200 + bw - 4:g},{uy:g} L{200 - bw + 4:g},{uy:g} Z"
    strap = f"M{200 - x - 15:g},{ny + 3:g} Q{200 - x - 14:g},{(st + ny) / 2:g} {200 - x - 2:g},{st:g} L{200 - x + 24:g},{st:g} Q{200 - x + 13:g},{(st + ny) / 2:g} {200 - x + 15:g},{ny + 3:g} Z"
    out = [_light(_LIGHT), tricot, _shadow(200, hem + 8, 124), _path(back, _lining(fill), 2.2), *_care_label(200, ny + 20)]
    out += [
        *_cloth(front, paint, web),
        _dim(f"M{200 + bw:g},{uy:g} C{192 + bw:g},{uy + 52:g} {190 + wx:g},{hem - 74:g} {200 + hw:g},{hem:g} L{200 + hw - 30:g},{hem + 4:g} Q{200 + wx - 44:g},{waist:g} {200 + bw - 40:g},{uy + 4:g} Z", 0.09),
        _fold(214 - wx, waist + 4, 184, waist + 24, 0, 12), _fold(164, waist + 34, 150, hem - 14, 4, 12, 0.08), _fold(262, waist + 10, 268, hem - 16, 8, 12, 0.08),
        _highlight(f"M{218 - bw:g},{uy + 14:g} Q{220 - wx:g},{waist - 30:g} {222 - wx:g},{waist + 16:g}", 7, 0.34),
        _stitched(f"M200,{ny + 53:g} Q{200 - x * 0.46:g},{ny + 51:g} {200 - x + 19:g},{ny + 10:g} M200,{ny + 53:g} Q{200 + x * 0.46:g},{ny + 51:g} {200 + x - 19:g},{ny + 10:g}", fill),
    ]
    rim = f"M200,{ny + 46:g} Q{200 - x * 0.5:g},{ny + 44:g} {200 - x + 17:g},{ny:g}"
    side = f"M{200 - bw:g},{uy:g} C{208 - bw:g},{uy + 52:g} {210 - wx:g},{hem - 74:g} {200 - hw:g},{hem:g}"
    for d in (rim, side):
        out += [*_edge(d, fill), *_edge(_mirror(d), fill)]
    seam_y = uy + (hem - uy) * 0.3
    if support == "medium":
        x0, x1 = _half_at(curve, seam_y - 12), _half_at(curve, seam_y + 14)
        band = f"M{200 - x0:.1f},{seam_y - 12:g} Q200,{seam_y + 6:g} {200 + x0:.1f},{seam_y - 12:g} L{200 + x1:.1f},{seam_y + 14:g} Q200,{seam_y + 32:g} {200 - x1:.1f},{seam_y + 14:g} Z"
        stitch = f"M{205 - x1:.1f},{seam_y + 8:g} Q200,{seam_y + 26:g} {195 + x1:.1f},{seam_y + 8:g}"
        out.append(_g("shelf-band", [*_cloth(band, paint, web, width=2), _dim(band, 0.08), _stitched(stitch, fill)]))
    elif support == "underwired":
        wire = f"M{212 - bw:g},{uy + 6:g} Q{206 - bw:g},{seam_y + 34:g} {200 - bw * 0.52:g},{seam_y + 34:g} Q{200 - 14:g},{seam_y + 32:g} 194,{ny + 62:g}"
        for d in (wire, _mirror(wire)):
            out.append(_g("underwire", [_line(d, 8, "", INK), _line(d, 5, "", _tint(fill.base, 0.2) if _dark_cloth(fill) else _shade(fill.base, 0.14)), _stitched(d, fill, 1.1)]))
    else:
        dart = f"M{202 - _half_at(curve, uy + 34):.1f},{uy + 34:g} L{200 - bw * 0.52:g},{uy + 14:g}"
        out += [_line(dart, 1.6, "", _seam(fill)), _line(_mirror(dart), 1.6, "", _seam(fill))]
    fx = _half_at(curve, hem - 15)
    foot = f"M{200 - fx:.1f},{hem - 15:g} Q200,{hem + 1:g} {200 + fx:.1f},{hem - 15:g} L{200 + hw:g},{hem:g} Q200,{hem + 14:g} {200 - hw:g},{hem:g} Z"
    out += [*_cloth(foot, paint, web, "hem", 2), _stitched(f"M{205 - hw:g},{hem - 11:g} Q200,{hem + 4:g} {195 + hw:g},{hem - 11:g}", fill, part="hem")]
    for flip in (lambda p: p, _mirror):
        sx = 200 - x + 3 if flip is not _mirror else 200 + x - 3
        out.append(_g("strap", [*_cloth(flip(strap), paint, web, "straps", 2.6), _slider(sx, (st + ny) / 2 - 8, 38)]))
    return out


# --------------------------------------------------------------------------
# Swim shorts
# --------------------------------------------------------------------------

#: length -> (waist y, waist half-width, hem y, hem half-width, crotch y)
_SHORTS = {
    "short": (62, 146, 324, 171, 246),
    "mid": (44, 134, 342, 165, 214),
    "long": (36, 116, 354, 148, 170),
}


def swim_shorts(paint: str, fill: Fill, label: str | None, length: str = "mid", waist: str = "drawstring") -> list[str]:
    """Swim shorts laid flat: quick-drying cloth gathered into an elastic waist, the mesh liner seen
    inside it, slant pockets and stitched hems; a drawstring pair has a cord through two eyelets."""
    woven, web = _weave("quick_dry", fill)
    mesh, net = _weave("mesh", fill)
    y, ww, hem, hw, crotch = _SHORTS.get(length, _SHORTS["mid"])
    deep = 32
    body = (
        f"M{200 - ww},{y} Q200,{y + 14} {200 + ww},{y} Q{200 + hw - 6},{y + 90} {200 + hw},{hem - 6} Q{200 + hw * 0.55:g},{hem + 9} 213,{hem} "
        f"Q211,{crotch + 34} 200,{crotch} Q189,{crotch + 34} 187,{hem} Q{200 - hw * 0.55:g},{hem + 9} {200 - hw},{hem - 6} Q{206 - hw},{y + 90} {200 - ww},{y} Z"
    )
    back = f"M{202 - ww},{y + 2} Q200,{y - 22} {198 + ww},{y + 2} L{198 + ww},{y + 22} L{202 - ww},{y + 22} Z"
    out = [
        _light(_LIGHT), woven, mesh, _shadow(200, hem + 4, 160),
        *_cloth(back, _lining(fill), net, width=2.4), *_care_label(200, y - 7),
        *_cloth(body, paint, web),
        # the legs' folds, the shade between them and the far side's
        _dim(f"M213,{hem} Q211,{crotch + 34} 200,{crotch} Q222,{crotch + 40} 234,{hem + 4} Z", 0.12),
        _dim(f"M{200 + hw},{hem - 6} Q{194 + hw},{y + 90} {200 + ww},{y + deep} L{172 + ww},{y + deep + 6} Q{160 + hw},{y + 130} {166 + hw},{hem} Z", 0.08),
        _fold(208 - ww * 0.55, y + 54, 206 - hw * 0.6, hem - 30, -4, 16), _fold(200 + ww * 0.2, y + 60, 200 + hw * 0.3, hem - 34, 2, 14, 0.07),
        _fold(196, crotch + 2, 136, crotch + 26, 0, -10),
        _highlight(f"M{216 - (ww + hw) / 2:g},{y + 110} Q{214 - hw:g},{(y + hem) / 2 + 44:g} {213 - hw:g},{hem - 34}", 7, 0.34),
        _highlight(f"M{200 + ww * 0.42:g},{y + 62} Q{204 + ww * 0.5:g},{(y + hem) / 2:g} {200 + hw * 0.52:g},{hem - 40}", 5, 0.24),
    ]  # fmt: skip
    gathers = " ".join(f"M{cx:.0f},{y + deep + 6} Q{cx + (cx - 200) * 0.03:.0f},{y + deep + 16} {cx + (cx - 200) * 0.05:.0f},{y + deep + 26 + 8 * (i % 2)}" for i, cx in enumerate(range(int(212 - ww), int(196 + ww), 17)))
    out.append(_line(gathers, 1.3, ' stroke-opacity=".6"', _seam(fill)))
    out.append(_line(f"M200,{y + deep + 12} L200,{crotch}", 1.8, "", _seam(fill)))
    pocket = f"M{216 - ww},{y + deep + 6} Q{206 - ww},{y + deep + 44} {200 - (ww + hw) / 2 - 1:g},{y + deep + 66}"
    for d in (pocket, _mirror(pocket)):
        out += [_line(d, 2.2, "", _seam(fill)), _stitched(d.replace(f"M{216 - ww}", f"M{222 - ww}", 1) if d == pocket else d.replace(f"M{184 + ww}", f"M{178 + ww}", 1), fill, 1.0)]
    inner = f"M187,{hem} Q189,{crotch + 34} 200,{crotch} Q211,{crotch + 34} 213,{hem}"
    out += _edge(inner, fill)
    foot = f"M{202 - hw},{hem - 23} Q{200 - hw * 0.55:g},{hem - 8} 187,{hem - 17} M{202 - hw},{hem - 18} Q{200 - hw * 0.55:g},{hem - 3} 187,{hem - 12}"
    out += [_g("leg", [_stitched(foot, fill)]), _g("leg", [_stitched(_mirror(foot), fill)])]
    ribs = " ".join(f"M{cx},{y + 5 + 7 * (1 - ((cx - 200) / ww) ** 2):.0f} L{cx},{y + deep - 3 + 7 * (1 - ((cx - 200) / ww) ** 2):.0f}" for cx in range(int(208 - ww), int(196 + ww), 7) if waist != "drawstring" or abs(cx - 200) > 34)
    out.append(_g("waistband", [*_top_band(y, ww, deep, 7, 0.327 * hw - 0.328 * ww - 1.8, paint, fill, web), _line(ribs, 1.1, ' stroke-opacity=".5" class="part-waistband-over"', _seam(fill))]))
    if waist == "drawstring":
        cord = "#f3f1ea" if _dark_cloth(fill) or fill.base.lower() not in _WHITES else "#6f7a86"
        parts = [_ring(182, y + 24, 5), _ring(218, y + 24, 5)]
        for pts in ([(182, y + 24), (192, y + 34), (200, y + 32)], [(200, y + 32), (170, y + 22), (150, y + 48), (172, y + 58), (200, y + 34)], [(200, y + 34), (190, y + 66), (178, y + 92), (184, y + 118)]):
            for tie in (pts, _across(pts)):
                parts.append(_path(_ribbon(tie, 6.5), cord, 1.3))
        parts += [_path(f"M193,{y + 27} Q200,{y + 23} 207,{y + 27} L207,{y + 40} Q200,{y + 44} 193,{y + 40} Z", cord, 1.4)]
        for tie in ([(184, y + 112), (186, y + 128)], [(216, y + 112), (214, y + 128)]):
            parts.append(_path(_ribbon(tie, 8), _METAL, 1.3))
        out.append(_g("drawstring", parts))
    else:
        rows = " ".join(f"M{206 - ww},{y + deep * f:.0f} Q200,{y + deep * f + 14:.0f} {194 + ww},{y + deep * f:.0f}" for f in (0.3, 0.6))
        out.append(_g("elastic", [_stitched(rows, fill, 1.5, "waistband")]))
    return out


# --------------------------------------------------------------------------
# Kids' swimsuit
# --------------------------------------------------------------------------


def kids_swimsuit(paint: str, fill: Fill, label: str | None, sleeve: str = "none", upf: str = "no", nappy: str = "no") -> list[str]:
    """A child's swim-school suit laid flat, straight-sided with short legs: a sleeveless tank, or
    set-in short or long sleeves; a zip, a sun badge on a UPF suit and doubled leg bands on a nappy
    friendly one."""
    tricot, web = _weave("tricot", fill)
    long_, short = sleeve == "long", sleeve == "short"
    trim = _tint(fill.base, 0.4) if _dark_cloth(fill) else _shade(fill.base, 0.2)
    out = [_light(_LIGHT), tricot, _shadow(200, 354, 124)]
    if long_ or short:
        w = 104 if long_ else 118  # the body's half-width under the arms
        body = f"M164,46 Q200,58 236,46 L{200 + w - 18},62 Q{200 + w - 8},100 {200 + w},140 L{200 + w},300 L{206 + w},346 Q{212 + w / 2:g},358 212,350 Q210,318 200,302 Q190,318 188,350 Q{188 - w / 2:g},358 {194 - w},346 L{200 - w},300 L{200 - w},140 Q{208 - w},100 {218 - w},62 Z"
        arm = (
            f"M{218 - w},62 Q78,76 66,120 L30,262 Q48,276 74,274 L{200 - w},160 Q{206 - w},104 {218 - w},62 Z" if long_
            else f"M{218 - w},62 Q66,74 48,96 L30,130 Q52,146 {200 - w},148 Q{206 - w},104 {218 - w},62 Z"
        )  # fmt: skip
        cuff = "M64,268 Q46,268 34,256" if long_ else "M36,124 Q56,138 80,140"
        for d, c in ((arm, cuff), (_mirror(arm), _mirror(cuff))):
            out.append(_g("sleeve", [*_cloth(d, paint, web), _stitched(c, fill), *_edge(d, fill)]))
        out += _cloth(body, paint, web)
        out += [
            _path("M164,46 Q200,30 236,46 Q200,60 164,46 Z", _lining(fill), 2),
            *_cloth("M160,47 Q200,62 240,47 L236,36 Q230,52 200,54 Q170,52 164,36 Z", trim, width=2),
            _line("M200,60 L200,168", 4.5, "", INK), _line("M200,62 L200,166", 2.4, ' stroke-dasharray="2 2"', _METAL),
            _path("M196,62 L204,62 L205,78 Q200,82 195,78 Z", _METAL, 1.2),
        ]  # fmt: skip
        raglan = f"M{218 - w},62 Q{208 - w},100 {200 - w},140"
        out += [_stitched(raglan.replace("M", "M", 1), fill), _stitched(_mirror(raglan), fill)]
        lx = 200 - w
    else:
        w = 136
        body = "M158,34 Q160,98 200,100 Q240,98 242,34 L286,34 Q290,112 336,136 L332,290 L328,346 Q270,358 212,350 Q210,318 200,302 Q190,318 188,350 Q130,358 72,346 L68,290 L64,136 Q110,112 114,34 Z"
        out += [
            _path("M156,36 Q164,74 200,76 Q236,74 244,36 L250,104 L150,104 Z", _lining(fill), 2.2), *_care_label(200, 81),
            *_cloth(body, paint, web),
            _line("M151,34 Q152,107 200,109 Q248,107 249,34 M121,34 Q118,116 71,140 M279,34 Q282,116 329,140", 5, "", trim),
            *_edge("M158,34 Q160,98 200,100 Q240,98 242,34 M114,34 Q110,112 64,136 M286,34 Q290,112 336,136", fill),
        ]  # fmt: skip
        lx = 78
    rx = 400 - lx
    foot, fold = 346, 300
    if not (long_ or short):
        # a side panel in a second tone, from the arm to the hem
        panel = "M65,142 Q100,220 98,351 Q84,350 73,346 L68,290 Z"
        for d in (panel, _mirror(panel)):
            out += [*_cloth(d, trim, web, width=1.8)]
    out += [
        _dim(f"M{rx},150 L{rx},{fold} L{rx + 2},{foot} L{rx - 32},{foot + 5} Q{rx - 18},230 {rx - 26},156 Z", 0.09),
        _dim(f"M212,350 Q210,318 200,302 Q236,314 {(200 + rx) / 2 + 6:g},{foot + 7} Z", 0.12),
        _dim(f"M{lx + 14},236 Q160,262 196,250 Q150,278 {lx + 14},246 Z", 0.08),
        _highlight(f"M{lx + 22},158 Q{lx + 26},214 {lx + 22},278", 7, 0.34),
        _stitched("M200,302 L200,250" if (long_ or short) else "M200,302 L200,120", fill),
    ]
    legs = f"M{lx - 5},{foot - 17} Q{(lx + 188) / 2:g},{foot - 5} 189,{foot - 13} L188,350 Q{(lx + 188) / 2 - 2:g},358 {lx - 6},{foot} Z"
    # one part of two hems, so a title's hem is colored on both legs
    both = f"{legs} {_mirror(legs)}"
    out += [*_cloth(both, paint, web, "hem", 1.8), _stitched(f"M{lx - 2},{foot - 11} Q{(lx + 188) / 2:g},{foot + 1} 189,{foot - 8} M{rx + 2},{foot - 11} Q{(rx + 212) / 2:g},{foot + 1} 211,{foot - 8}", fill, part="hem")]
    if nappy == "yes":
        band = f"M{lx - 2},{foot - 34} Q{(lx + 190) / 2:g},{foot - 22} 191,{foot - 30} L190,{foot - 15} Q{(lx + 188) / 2:g},{foot - 7} {lx - 4},{foot - 19} Z"
        for d in (band, _mirror(band)):
            ribs = " ".join(f"M{x},{foot - 29} L{x},{foot - 16}" for x in range(lx + 6, 188, 8))
            out.append(_g("leg-band", [*_cloth(d, trim, width=1.8), _line(ribs if d == band else _mirror(ribs), 1.1, ' stroke-opacity=".6"', _seam(fill))]))
    if upf == "yes":
        x, y = (150, 128) if not (long_ or short) else (152, 112)
        rays = " ".join(f"M{x + 15 * c:.1f},{y + 15 * s:.1f} L{x + 21 * c:.1f},{y + 21 * s:.1f}" for c, s in ((1, 0), (0.707, 0.707), (0, 1), (-0.707, 0.707), (-1, 0), (-0.707, -0.707), (0, -1), (0.707, -0.707)))
        out.append(_g("upf-badge", [
            f'<circle cx="{x}" cy="{y}" r="26" fill="#ffffff" stroke="{INK}" stroke-width="1.8"/>',
            f'<circle cx="{x}" cy="{y}" r="10" fill="#f6b23c" stroke="{INK}" stroke-width="1.4"/>',
            _line(rays, 2.4, "", "#d98a1c"),
        ]))  # fmt: skip
    return out if long_ or short else _at_width(out, 0.83)


# --------------------------------------------------------------------------
# Cover-up
# --------------------------------------------------------------------------

#: length -> (shoulder y, chest half-width, hem y, hem half-width, cuff: outer x, top y, bottom y)
_COVERS = {
    "mini": (54, 104, 326, 128, 30, 160, 246),
    "midi": (36, 88, 354, 116, 34, 124, 200),
    "maxi": (28, 84, 360, 122, 40, 112, 184),
}


def cover_up(paint: str, fill: Fill, label: str | None, length: str = "midi", fabric: str = "cotton") -> list[str]:
    """A kaftan laid flat: a V neck in an embroidered trim with two tassels, wide sleeves and a
    flared body to the record's length, in slubbed cotton or in finely pleated voile."""
    voile = fabric == "voile"
    weave, web = _weave("voile" if voile else "cotton", fill)
    y, cw, hem, hw, cx, cy, cb = _COVERS.get(length, _COVERS["midi"])
    trim = _tint(fill.base, 0.55) if _dark_cloth(fill) else _shade(fill.base, 0.3)
    arm = y + 96
    out = [_light(_LIGHT), weave, _shadow(200, hem + 8, 124)]
    sleeve = f"M138,{y + 5} Q{(138 + cx) / 2 + 6:g},{(y + cy) / 2 - 12:g} {cx},{cy} Q{cx + 4},{(cy + cb) / 2:g} {cx + 26},{cb} Q{(cx + 26 + 200 - cw) / 2 + 6:g},{cb - 14} {200 - cw + 2},{arm} Z"
    cuff = f"M{cx},{cy} Q{cx + 4},{(cy + cb) / 2:g} {cx + 26},{cb} L{cx + 38},{cb - 12} Q{cx + 20},{(cy + cb) / 2 - 4:g} {cx + 13},{cy - 9} Z"
    fold = f"M{(138 + cx) / 2 + 14:g},{(y + cy) / 2 + 4:g} Q{(150 + cx) / 2:g},{cy + 12} {cx + 34},{cb - 16} Q{(cx + 170) / 2:g},{cy + 26} {(150 + cx) / 2 + 22:g},{(y + cy) / 2 + 6:g} Z"
    for flip in (lambda p: p, _mirror):
        out.append(_g("sleeve", [
            *_cloth(flip(sleeve), paint, web), _dim(flip(fold), 0.1), *_cloth(flip(cuff), trim, width=1.8), *_edge(flip(sleeve), fill),
        ]))  # fmt: skip
    neck = y + 92
    body = f"M200,{neck} L166,{y - 6} L136,{y + 5} Q{196 - cw},{y + 54} {200 - cw},{arm} Q{196 - cw},{(arm + hem) / 2:g} {200 - hw},{hem} Q200,{hem + 16} {200 + hw},{hem} Q{204 + cw},{(arm + hem) / 2:g} {200 + cw},{arm} Q{204 + cw},{y + 54} 264,{y + 5} L234,{y - 6} Z"
    back = f"M164,{y - 6} Q200,{y + 10} 236,{y - 6} L222,{y + 60} L200,{neck} L178,{y + 60} Z"
    out += [_path(back, _lining(fill), 2.2), *_care_label(200, y + 8), *_cloth(body, paint, web)]
    # the cloth falls in soft folds from the bust, closer and finer in voile
    for i, f in enumerate((-0.78, -0.52, -0.26, 0.02, 0.3, 0.56, 0.8) if voile else (-0.62, -0.2, 0.26, 0.66)):
        top, foot = neck + (18 if abs(f) < 0.4 else 34), hem + 6 - 10 * f * f
        x0, x1, wide = 200 + f * cw, 200 + f * hw, 13 if voile else 19
        out.append(_dim(f"M{x0:.0f},{top} Q{(x0 + x1) / 2 + 2:.0f},{(top + foot) / 2:.0f} {x1:.0f},{foot:.0f} L{x1 + wide:.0f},{foot:.0f} Q{(x0 + x1) / 2 + 9:.0f},{(top + foot) / 2:.0f} {x0:.0f},{top} Z", 0.12 if voile else 0.1))
        out.append(_highlight(f"M{x0 - 4:.0f},{top + 14 + 6 * (i % 2)} Q{(x0 + x1) / 2 - 5:.0f},{(top + foot) / 2:.0f} {x1 - 7:.0f},{foot - 26:.0f}", 3 if voile else 4, 0.3))
    side = f"M136,{y + 5} Q{196 - cw},{y + 54} {200 - cw},{arm} Q{196 - cw},{(arm + hem) / 2:g} {200 - hw},{hem}"
    out += [*_edge(side, fill), *_edge(_mirror(side), fill)]
    vee = f"M166,{y - 6} L200,{neck} L234,{y - 6} L250,{y - 1} L200,{neck + 28} L150,{y - 1} Z"
    out += [*_cloth(vee, trim, width=2)]
    for i in range(6):
        t = (i + 0.6) / 6.4
        for s in (1, -1):
            px, py = 200 + s * (42 * (1 - t)), y - 4 + (neck + 14 - y + 4) * t
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="{fill.base}" stroke="{INK}" stroke-width="0.9"/>')
    for pts in ([(199, neck + 20), (190, neck + 40), (184, neck + 62)], [(201, neck + 20), (208, neck + 44), (212, neck + 70)]):
        tx, ty = pts[-1]
        out += [_path(_ribbon(pts, 4), trim, 1.2), _path(f"M{tx - 5},{ty - 2} L{tx + 5},{ty - 2} L{tx + 8},{ty + 24} L{tx - 8},{ty + 24} Z", trim, 1.4), _line(f"M{tx - 2},{ty + 4} L{tx - 3},{ty + 23} M{tx + 2},{ty + 4} L{tx + 3},{ty + 23}", 0.9, "", _seam(fill))]
    fx = _half_at(((200 - cw, arm), (196 - cw, (arm + hem) / 2), (200 - hw, hem)), hem - 20)
    band = f"M{200 - fx:.1f},{hem - 20} Q200,{hem - 3} {200 + fx:.1f},{hem - 20} L{200 + hw},{hem} Q200,{hem + 16} {200 - hw},{hem} Z"
    out += [*_cloth(band, paint, web, "hem", 2), _stitched(f"M{206 - hw},{hem - 14} Q200,{hem + 3} {194 + hw},{hem - 14} M{206 - hw},{hem - 5} Q200,{hem + 11} {194 + hw},{hem - 5}", fill, part="hem")]
    return _at_width(out, 0.76) if length == "maxi" else out


# --------------------------------------------------------------------------
# Changing robe
# --------------------------------------------------------------------------

#: length -> (hood top, shoulder y, chest half-width, hem y, hem half-width, cuff: outer x, top y,
#: bottom y, shoulder half-width, hood half-width)
_ROBES = {
    "hip": (26, 124, 102, 350, 112, 30, 258, 296, 64, 56),
    "knee": (24, 104, 80, 360, 93, 50, 232, 264, 54, 47),
    "full": (23, 90, 64, 362, 78, 82, 204, 232, 44, 39),
}


def changing_robe(
    paint: str, fill: Fill, label: str | None, length: str = "knee", lining: str = "towelling", waterproof: str = "no"
) -> list[str]:
    """A hooded changing robe laid flat, its lining seen in the hood and the open neck: a zip and
    two pockets; a waterproof shell has a storm flap with press studs and taped pockets."""
    shell, web = _weave("shell" if waterproof == "yes" else "cotton", fill)
    # the lining is a pale pile, a tint of the shell's color; a white shell's is a shade of it
    pale = fill.base.lower() in _WHITES
    soft = Fill("solid", _shade(fill.base, 0.12) if pale else _tint(fill.base, 0.62), fill.accent, fill.third)
    pile, pile_web = _weave("fleece" if lining == "fleece" else "towelling", soft)
    top, y, cw, hem, hw, cx, cy, cb, sh, u = _ROBES.get(length, _ROBES["knee"])
    arm = y + 74
    out = [_light(_LIGHT), shell, pile, _shadow(200, hem + 8, 124)]
    sleeve = f"M{206 - sh},{y + 2} Q{(206 - sh + cx) / 2:g},{y + 12} {cx + 18},{(y + cy) / 2 + 4:g} L{cx},{cy + 14} Q{cx + 20},{cb} {cx + 54},{cb - 2} L{202 - cw},{arm + 6} Z"
    cuff = f"M{cx},{cy + 14} Q{cx + 20},{cb} {cx + 54},{cb - 2} L{cx + 57},{cb - 16} Q{cx + 26},{cb - 16} {cx + 5},{cy} Z"
    crease = f"M{200 - cw - 4},{arm - 8} Q{(200 - cw + cx) / 2 + 12:g},{(arm + cb) / 2 - 12:g} {cx + 46},{cb - 24} Q{(200 - cw + cx) / 2 + 4:g},{(arm + cb) / 2 - 24:g} {200 - cw - 4},{arm - 22} Z"
    for flip in (lambda p: p, _mirror):
        out.append(_g("sleeve", [
            *_cloth(flip(sleeve), paint, web), _dim(flip(crease), 0.11), *_cloth(flip(cuff), soft.base, pile_web, width=2), *_edge(flip(sleeve), fill),
        ]))  # fmt: skip
    body = f"M{216 - sh},{y - 8} L{200 - sh},{y + 4} Q{198 - cw},{y + 40} {200 - cw},{arm} Q{198 - cw},{(arm + hem) / 2:g} {200 - hw},{hem} Q200,{hem + 14} {200 + hw},{hem} Q{202 + cw},{(arm + hem) / 2:g} {200 + cw},{arm} Q{202 + cw},{y + 40} {200 + sh},{y + 4} L{184 + sh},{y - 8} Q200,{y + 34} {216 - sh},{y - 8} Z"
    out += _cloth(body, paint, web)
    out += [
        _dim(f"M{200 + cw},{arm} Q{202 + cw},{(arm + hem) / 2:g} {200 + hw},{hem} L{168 + hw},{hem + 4} Q{176 + cw},{(arm + hem) / 2:g} {180 + cw},{arm - 4} Z", 0.09),
        _dim(f"M{222 - cw},{arm + 24} Q{206 - cw * 0.5:g},{(arm + hem) / 2:g} {214 - hw * 0.7:g},{hem} Q{232 - cw * 0.5:g},{(arm + hem) / 2 + 10:g} {236 - cw},{arm + 24} Z", 0.09),
        _dim(f"M{206 + cw * 0.42:g},{hem + 6} Q{200 + cw * 0.34:g},{(arm + hem) / 2 + 20:g} {200 + cw * 0.52:g},{arm + 40} Q{218 + cw * 0.36:g},{(arm + hem) / 2 + 30:g} {226 + cw * 0.42:g},{hem + 5} Z", 0.09),
        _highlight(f"M{214 - cw},{arm + 6} Q{211 - cw},{(arm + hem) / 2:g} {215 - hw},{hem - 30}", 7, 0.36),
    ]
    side = f"M{200 - sh},{y + 4} Q{198 - cw},{y + 40} {200 - cw},{arm} Q{198 - cw},{(arm + hem) / 2:g} {200 - hw},{hem}"
    out += [*_edge(side, fill), *_edge(_mirror(side), fill)]
    # the hood: its shell, and the pile inside it down to the open neck
    h = y - top
    crown = f"C{200 - 1.22 * u:.1f},{y - 0.36 * h:.1f} {200 - 1.12 * u:.1f},{top} 200,{top} C{200 + 1.12 * u:.1f},{top} {200 + 1.22 * u:.1f},{y - 0.36 * h:.1f}"
    hood = f"M{200 - 0.8 * u:.1f},{y + 4} {crown} {200 + 0.8 * u:.1f},{y + 4} Q200,{y + 38} {200 - 0.8 * u:.1f},{y + 4} Z"
    rim = f"M{200 - 0.36 * u:.1f},{y + 8} C{200 - 0.98 * u:.1f},{y - 0.3 * h:.1f} {200 - 0.8 * u:.1f},{top + 0.2 * h:.1f} 200,{top + 0.2 * h:.1f} C{200 + 0.8 * u:.1f},{top + 0.2 * h:.1f} {200 + 0.98 * u:.1f},{y - 0.3 * h:.1f} {200 + 0.36 * u:.1f},{y + 8}"
    out.append(_g("hood", [
        *_cloth(hood, paint, web), *_edge(hood, fill),
        _highlight(f"M{200 - 0.86 * u:.1f},{y - 0.42 * h:.1f} Q{200 - 0.8 * u:.1f},{top + 0.16 * h:.1f} {200 - 0.3 * u:.1f},{top + 0.09 * h:.1f}", 5, 0.34),
        _dim(f"M200,{top} C{200 + 1.12 * u:.1f},{top} {200 + 1.22 * u:.1f},{y - 0.36 * h:.1f} {200 + 0.8 * u:.1f},{y + 4} L{200 + 0.4 * u:.1f},{y + 12} C{200 + 1.02 * u:.1f},{y - 0.3 * h:.1f} {200 + 0.84 * u:.1f},{top + 0.2 * h:.1f} 200,{top + 0.16 * h:.1f} Z", 0.1),
    ]))  # fmt: skip
    # the way in: the pile at the back of the hood, in the shade of its rim, with its middle seam
    out.append(_g("lining", [
        *_cloth(f"{rim} Q200,{y + 32} {200 - 0.36 * u:.1f},{y + 8} Z", soft.base, pile_web, width=2.8),
        _dim(f"{rim} C{200 + 0.62 * u:.1f},{y - 0.3 * h:.1f} {200 + 0.52 * u:.1f},{top + 0.36 * h:.1f} 200,{top + 0.36 * h:.1f} C{200 - 0.52 * u:.1f},{top + 0.36 * h:.1f} {200 - 0.62 * u:.1f},{y - 0.3 * h:.1f} {200 - 0.36 * u:.1f},{y + 8} Z", 0.24),
        _line(f"M200,{top + 0.36 * h:.1f} L200,{y - 16}", 1.4, "", _shade(soft.base, 0.3)),
    ]))  # fmt: skip
    outer = rim.replace(f"{y + 8}", f"{y + 14}")
    out.append(_stitched(re.sub(r"(-?[0-9.]+),", lambda x: f"{200 + 1.16 * (float(x[1]) - 200):.1f},", outer).replace(f",{top + 0.2 * h:.1f}", f",{top + 0.14 * h:.1f}"), fill))
    out += _care_label(200, y - 14)
    for pts in ([(200 - 0.5 * u, y + 16), (195 - 0.6 * u, y + 40), (200 - 0.55 * u, y + 62)], [(200 + 0.5 * u, y + 16), (205 + 0.6 * u, y + 40), (200 + 0.55 * u, y + 58)]):
        ex, ey = pts[-1]
        out += [_path(_ribbon(pts, 5), "#f3f1ea", 1.2), _path(_ribbon([(ex, ey - 2), (ex, ey + 12)], 7), _METAL, 1.2)]
    neck = y + 24
    out += [_line(f"M200,{neck} L200,{hem + 6}", 6, "", INK), _line(f"M200,{neck + 1} L200,{hem + 5}", 3.4, ' stroke-dasharray="2.4 2"', _METAL)]
    if waterproof == "yes":
        flap = f"M200,{neck + 6} L224,{neck + 2} L224,{hem + 5} L200,{hem + 6} Z"
        studs = [f'<circle cx="212" cy="{sy:g}" r="4.4" fill="{_METAL}" stroke="{INK}" stroke-width="1.2"/>' for sy in (neck + 22, (neck + hem) / 2, hem - 24)]
        out.append(_g("storm-flap", [*_cloth(flap, paint, web, width=2.2), _stitched(f"M219,{neck + 8} L219,{hem + 2}", fill), *studs]))
    else:
        out.append(_path(f"M196,{neck + 4} L204,{neck + 4} L205,{neck + 22} Q200,{neck + 26} 195,{neck + 22} Z", _METAL, 1.2))
    py = (arm + hem) / 2 + 2
    slit = f"M{212 - cw},{py + 38:g} L{230 - cw + 14},{py - 6:g} L{244 - cw + 14},{py:g} L{226 - cw},{py + 46:g} Z"
    for d in (slit, _mirror(slit)):
        out += [*_cloth(d, paint, web, width=2), _dim(d, 0.12), *_edge(d, fill)]
    fx = _half_at(((200 - cw, arm), (198 - cw, (arm + hem) / 2), (200 - hw, hem)), hem - 19)
    foot = f"M{200 - fx:.1f},{hem - 19} Q200,{hem - 4} {200 + fx:.1f},{hem - 19} L{200 + hw},{hem} Q200,{hem + 14} {200 - hw},{hem} Z"
    return [*out, *_cloth(foot, paint, web, "hem", 2), _stitched(f"M{206 - hw},{hem - 14} Q200,{hem + 1} {194 + hw},{hem - 14}", fill, part="hem")]
