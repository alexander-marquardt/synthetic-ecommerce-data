"""The parts of a garment laid flat: cloths, sleeves, collars, lapels, hoods, buttons, pockets and
folds (gen#1204).

A garment is drawn in units of its own: 0 is its center line and the top of its neck, and a
shoulder is 100 out. A :class:`Cut` places those units on the sheet, so a short garment is drawn
larger than a long one and both fill it. Every outline is in the kit's ink, which a house style
redraws in its brand's own hand (gen#849). A part takes the cut, and a paint or the cloth's color,
and returns the kit's elements.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from itertools import pairwise
from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mirror,
    _mix,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim

#: The outline of a garment's own pieces, and of the parts sewn on them.
OUTLINE = 2.8
STITCH = ' stroke-dasharray="4 3"'


class Cut(NamedTuple):
    """Where a garment's units lie on the sheet: ``k`` sheet units to one, from ``top`` down to
    the hem at ``hem``."""

    k: float
    top: float
    hem: float

    @property
    def length(self) -> float:
        """The garment's length in its own units."""
        return (self.hem - self.top) / self.k

    def xy(self, u: float, v: float) -> tuple[float, float]:
        return 200 + u * self.k, self.top + v * self.k

    def d(self, path: str) -> str:
        """``path``, absolute commands with ``u,v`` pairs in the garment's units, on the sheet."""
        out = []
        for tok in path.split():
            letter = tok[0] if tok[0].isalpha() else ""
            if "," in tok:
                x, y = self.xy(*(float(n) for n in tok[len(letter) :].split(",")))
                out.append(f"{letter}{x:.1f},{y:.1f}")
            else:
                out.append(tok)
        return " ".join(out)

    def both(self, path: str) -> tuple[str, str]:
        """``path`` on the sheet, and its reflection on the garment's other side."""
        own = self.d(path)
        return own, _mirror(own)


# --------------------------------------------------------------------------
# Cloth
# --------------------------------------------------------------------------


def is_dark(color: str) -> bool:
    return sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) < 240


def seam(color: str, t: float = 0.42) -> str:
    """The color a seam shows in on cloth of ``color``: darker, or lighter on a dark cloth, where
    a darker one cannot be seen."""
    return _tint(color, t * 0.8) if is_dark(color) else _shade(color, t)


#: weave -> the edge of its repeat, and the strokes in it as (path, width, dark or light, opacity).
WEAVES = {
    "felt": (13, (("M2,3 L5,5 M8,10 L11,8 M9,2 L10,5", 1.0, "dark", 0.2), ("M3,9 L5,12 M11,5 L13,4", 1.0, "light", 0.18))),
    "herringbone": (12, (("M0,3 L6,0 M0,6 L6,3 M0,9 L6,6 M0,12 L6,9 M6,0 L12,3 M6,3 L12,6 M6,6 L12,9 M6,9 L12,12", 1.0, "dark", 0.34), ("M6,0 L6,12 M0,0 L0,12", 0.8, "light", 0.3))),
    "boucle": (12, (("M2,4 A2.6,2.6 0 1 1 6,6 M8,11 A2.2,2.2 0 1 1 11,9", 1.4, "dark", 0.3), ("M8,3 A2,2 0 1 1 11,4 M2,10 A2,2 0 1 1 5,11", 1.4, "light", 0.36))),
    "twill": (5, (("M-1,6 L6,-1", 0.9, "dark", 0.16),)),
    "denim": (6, (("M-1,7 L7,-1", 1.3, "light", 0.26), ("M2,0 L2,6", 0.6, "dark", 0.2))),
}  # fmt: skip


def weave(kind: str) -> str:
    """The surface of the cloth ``kind`` of :data:`WEAVES`, laid over its color by :func:`cloth`."""
    edge, strokes = WEAVES[kind]
    ink = {"dark": "#000000", "light": "#ffffff"}
    drawn = "".join(
        f'<path d="{d}" fill="none" stroke="{ink[tone]}" stroke-width="{w}" stroke-opacity="{o}"/>'
        for d, w, tone, o in strokes
    )
    return (
        f'<pattern id="weave-{kind}" width="{edge}" height="{edge}" '
        f'patternUnits="userSpaceOnUse">{drawn}</pattern>'
    )


def light(gid: str, lit: float, dark: float, across: bool = False) -> str:
    """The gradient ``gid``: light at the upper left and shade at the lower right, or ``across``
    a round part such as an arm, with its lit side a third of the way over."""
    x2, y2, peak = (1, 0.12, 0.3) if across else (1, 0.6, 0.0)
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
        f'<stop offset="0" stop-color="{"#000000" if across else "#ffffff"}" stop-opacity="{dark * 0.45 if across else lit:g}"/>'
        + (f'<stop offset="{peak}" stop-color="#ffffff" stop-opacity="{lit:g}"/>' if across else "")
        + '<stop offset=".52" stop-color="#ffffff" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></linearGradient>'
    )


def cloth_light(shine: float = 0.0) -> str:
    """The two lights :func:`cloth` lays on its pieces; ``shine`` lifts them for a coated cloth."""
    return light("cloth-light", 0.3 + shine, 0.26) + light("arm-light", 0.26 + shine, 0.34, True)


def cloth(
    d: str,
    paint: str,
    kind: str | None = None,
    lit: str = "cloth-light",
    cls: str = "",
    width: float = OUTLINE,
) -> list[str]:
    """One piece of a garment: ``d`` in ``paint``, with the weave ``kind`` on it, under the light
    ``lit``. A dark cloth hides its ink outline, so a fine light line runs along it too."""
    extra = f' class="{cls}"' if cls else ""
    out = [_path(d, paint, width, extra)]
    if kind:
        out.append(f'<path d="{d}" fill="url(#weave-{kind})"/>')
    out.append(f'<path d="{d}" fill="url(#{lit})"/>')
    if paint.startswith("#") and is_dark(paint):
        out.append(_line(d, 1.2, "", seam(paint)))
    return out


def outline(path: str, steps: int = 12) -> list[tuple[float, float]]:
    """The points along ``path``, whose commands are ``M``, ``L``, ``Q`` and ``Z``, in its units."""
    points: list[tuple[float, float]] = []
    bend: tuple[float, float] | None = None
    for tok in path.split():
        if "," not in tok:
            continue
        u, v = (float(n) for n in tok.lstrip("MLQ").split(","))
        if tok[0] == "Q":
            bend = (u, v)
        elif bend:
            x0, y0 = points[-1]
            for i in range(1, steps + 1):
                a, b, c = (1 - i / steps) ** 2, 2 * (i / steps) * (1 - i / steps), (i / steps) ** 2
                points.append((a * x0 + b * bend[0] + c * u, a * y0 + b * bend[1] + c * v))
            bend = None
        else:
            points.append((u, v))
    return points


def span(path: str, v: float) -> tuple[float, float]:
    """The left and right edge of the shape ``path`` at height ``v``: where a seam across it
    starts and ends."""
    points = outline(path)
    hits = []
    for (x0, y0), (x1, y1) in pairwise([*points, points[0]]):
        if min(y0, y1) <= v <= max(y0, y1) and y0 != y1:
            hits.append(x0 + (x1 - x0) * (v - y0) / (y1 - y0))
    if not hits:
        raise ValueError(f"nothing of the shape lies at {v}")
    return min(hits), max(hits)


def above(path: str, v: float) -> str:
    """The part of the shape ``path`` that lies above ``v``: a yoke cut on the piece's own edges."""
    points = outline(path)
    under = next(i for i, (_, y) in enumerate(points) if y > v)
    round_ = points[under:] + points[:under]  # from below the cut, round over the top
    kept = [p for p in round_ if p[1] <= v]
    left, right = span(path, v)
    ends = (left, right) if abs(kept[0][0] - left) < abs(kept[0][0] - right) else (right, left)
    ring = [(ends[0], v), *kept, (ends[1], v)]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in ring) + " Z"


def stitches(d: str, color: str, width: float = 1.2) -> str:
    return _line(d, width, STITCH, color)


def group(cls: str, *parts: str) -> str:
    return f'<g class="{cls}">' + "".join(parts) + "</g>"


# --------------------------------------------------------------------------
# Body and sleeves
# --------------------------------------------------------------------------


def body(end: float, hem: float, waist: float = 92, sag: float = 7) -> str:
    """The outline of a coat's body in its units, ``end`` long: shoulders 100 out, ``waist`` at the
    waist and ``hem`` at the hem, whose middle hangs ``sag`` lower."""
    mid = min(end * 0.5, 150)
    return (
        f"M-38,2 L-100,25 Q-93,62 -98,104 Q-{waist - 2},{mid * 0.9:.1f} -{waist},{mid:.1f} "
        f"Q-{waist + 3},{(mid + end) / 2:.1f} -{hem},{end} Q0,{end + sag} {hem},{end} "
        f"Q{waist + 3},{(mid + end) / 2:.1f} {waist},{mid:.1f} Q{waist - 2},{mid * 0.9:.1f} 98,104 "
        "Q93,62 100,25 L38,2 Q0,12 -38,2 Z"
    )


def hem_band(cut: Cut, hem: float, waist: float = 92, sag: float = 7, deep: float = 24) -> str:
    """The turned-up hem of :func:`body`, on the same side seams."""
    end, mid = cut.length, min(cut.length * 0.5, 150)
    t = 1 - deep / (end - mid)  # how far down the side seam's curve the band starts
    x0, x1, x2 = waist, waist + 3, hem
    side = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2
    top = (1 - t) ** 2 * mid + t * (1 - t) * (mid + end) + t * t * end
    return cut.d(
        f"M-{side:.1f},{top:.1f} Q0,{top + sag} {side:.1f},{top:.1f} "
        f"L{hem},{end} Q0,{end + sag} -{hem},{end} Z"
    )


#: The left sleeve, laid a little out from the body: its outline, and the cuff's upper edge.
_CUFF = 282


def sleeve(puff: float = 0) -> str:
    """The left sleeve in the garment's units; ``puff`` widens it (a padded arm)."""
    return (
        f"M-97,24 Q-{124 + puff},34 -{133 + puff},82 Q-{143 + puff},170 -{162 + puff * 0.5},{_CUFF - 8} "
        f"Q-{140},{_CUFF + 7} -116,{_CUFF + 2} Q-{104 - puff * 0.6},200 -84,116 Q-88,60 -97,24 Z"
    )


def cuff(deep: float = 26, puff: float = 0) -> str:
    """The left sleeve's cuff, ``deep`` up from its end."""
    p = puff * 0.5
    return (
        f"M-{162 + p - deep * 0.18:.1f},{_CUFF - 8 - deep} Q-138,{_CUFF + 7 - deep} -{116 - deep * 0.1:.1f},{_CUFF + 2 - deep} "
        f"L-116,{_CUFF + 2} Q-140,{_CUFF + 7} -{162 + p},{_CUFF - 8} Z"
    )


def sleeves(cut: Cut, paint: str, kind: str | None, puff: float = 0) -> list[str]:
    """Both sleeves, with the creases an arm leaves inside the elbow."""
    out = []
    for d in cut.both(sleeve(puff)):
        out += cloth(d, paint, kind, "arm-light")
    creases = "M-96,150 Q-112,158 -126,154 Q-112,166 -99,162 Z", "M-104,178 Q-120,182 -132,174 Q-120,192 -106,190 Z"  # fmt: skip
    out += [_dim(d, 0.09) for c in creases for d in cut.both(c)]
    return out + [_highlight(d, 3 * cut.k, 0.28) for d in cut.both("M-122,60 Q-134,130 -146,232")]


def folds(cut: Cut, hem: float) -> list[str]:
    """The soft drape of the body: hollows from the arms and up from the hem, lit beside."""
    end = cut.length
    up = max(end - 130, 130)
    hollows = (
        "M-97,108 Q-66,124 -56,152 Q-74,134 -92,130 Z",
        f"M-{hem - 26},{end} Q-{hem - 42},{end - 50} -62,{up} Q-{hem - 32},{end - 60} -{hem - 40},{end + 2} Z",
        f"M{hem - 60},{end + 2} Q{hem - 62},{end - 60} 40,{up + 16} Q{hem - 44},{end - 60} {hem - 44},{end + 1} Z",
    )
    lit = f"M-{hem - 20},{end - 6} Q-{hem - 30},{end - 60} -68,{up - 6} M{hem - 70},{end - 4} Q{hem - 68},{end - 60} 36,{up + 14} M-88,58 Q-82,92 -84,120"
    return [
        *[_dim(cut.d(h), 0.07) for h in hollows],
        _dim(cut.d("M97,108 Q66,124 56,152 Q74,134 92,130 Z"), 0.12),
        _highlight(cut.d(lit), 3 * cut.k, 0.26),
    ]


# --------------------------------------------------------------------------
# Neck: the lining, collars, lapels and hoods
# --------------------------------------------------------------------------


def lining(cut: Cut, fill: Fill, low: float = 54, neck: float = 40) -> list[str]:
    """The inside of the back, seen in the open neck ``low`` deep: a satin lining, its label and
    the loop the coat is hung by."""
    inside = _shade(fill.base, 0.4) if not is_dark(fill.base) else _tint(fill.base, 0.2)
    d = cut.d(f"M-{neck},0 Q0,8 {neck},0 Q{neck * 0.6:.1f},{low * 0.6:.1f} 0,{low} Q-{neck * 0.6:.1f},{low * 0.6:.1f} -{neck},0 Z")  # fmt: skip
    return [
        _path(d, inside, LW_DETAIL),
        _highlight(cut.d(f"M-20,14 Q-10,{low * 0.5:.0f} 0,{low - 6}"), 3, 0.2),
        _line(cut.d("M-9,5 Q0,15 9,5"), 2.2, "", seam(fill.base)),
        *([_path(cut.d("M-13,17 L13,17 L13,28 L-13,28 Z"), "#f6f3ea", 1)] if low > 40 else []),
    ]


def notch_lapels(
    cut: Cut, paint: str, kind: str | None, low: float, wide: float = 58, peak: float = 0
) -> list[str]:
    """A tailored collar: the leaf round the neck over two lapels ``wide`` across that meet at
    ``low``; ``peak`` lifts the lapel's corner above its notch."""
    lapel = (
        f"M-36,4 Q-30,{low * 0.5:.1f} 3,{low} L-16,{low - 10} Q-{wide - 8},{low * 0.72:.1f} -{wide + 6},{54 - peak} "
        f"L-{wide - 14},{50 - peak * 0.4:.1f} L-46,38 Z"
    )
    leaf = f"M-32,-5 Q-46,4 -{wide + 2},34 L-{wide - 10},48 L-34,44 Q-26,20 0,13 L0,-6 Q-20,-8 -32,-5 Z"
    out = []
    for d in cut.both(lapel):
        out += [_dim(_shifted(d, 2, 5), 0.18), *cloth(d, paint, kind, "cloth-light", "", 2.2)]
    band = cut.d("M-34,0 Q0,16 34,0 L34,-5 Q0,-9 -34,-5 Z")
    out += cloth(band, paint, kind, "cloth-light", "", 2.2)
    for d in cut.both(leaf.replace(" L0,-6 Q-20,-8 -32,-5 Z", " Q-20,4 -32,-5 Z")):
        out += [_dim(_shifted(d, 1, 4), 0.14), *cloth(d, paint, kind, "cloth-light", "", 2.2)]
    return out


def _shifted(d: str, dx: float, dy: float) -> str:
    """``d`` moved, for the shade a part throws on the cloth under it."""
    out = []
    for tok in d.split():
        letter = tok[0] if tok[0].isalpha() else ""
        if "," in tok:
            x, y = tok[len(letter) :].split(",")
            out.append(f"{letter}{float(x) + dx:.1f},{float(y) + dy:.1f}")
        else:
            out.append(tok)
    return " ".join(out)


def point_collar(cut: Cut, paint: str, kind: str | None, point: float = 52) -> list[str]:
    """A shirt collar: two pointed leaves that meet at the neck."""
    out = []
    for d in cut.both(f"M-37,-4 Q-50,8 -58,{point - 18} L-34,{point} L0,18 Q-24,12 -37,-4 Z"):
        out += [_dim(_shifted(d, 1, 5), 0.18), *cloth(d, paint, kind, "cloth-light", "", 2.2)]
    return out


def stand_collar(
    cut: Cut, paint: str, kind: str | None, fill: Fill, high: float = 16
) -> list[str]:
    """A collar that stands round the neck, open enough to show its lining."""
    ring = cut.d(f"M-38,8 Q-42,-4 -35,-{high} Q0,-{high + 8} 35,-{high} Q42,-4 38,8 Q0,26 -38,8 Z")
    mouth = cut.d(f"M-35,-{high} Q0,-{high + 8} 35,-{high} Q0,2 -35,-{high} Z")
    return [
        *cloth(ring, paint, kind, "cloth-light", "", 2.2),
        _path(mouth, _shade(fill.base, 0.42), LW_DETAIL),
        stitches(cut.d("M-37,3 Q0,21 37,3"), seam(fill.base)),
    ]


def hood(
    cut: Cut, paint: str, kind: str | None, fill: Fill, style: str = "fixed"
) -> list[str]:  # fmt: skip
    """A hood laid up behind the neck: its crown, the dark lining in its mouth and a bound edge.
    ``style`` ``faux_fur`` puts a ruff round it, and ``packaway`` stands it in the zipped collar
    it folds into."""
    crown = "M-44,16 Q-68,-4 -64,-36 Q-52,-76 0,-78 Q52,-76 64,-36 Q68,-4 44,16 Q0,34 -44,16 Z"
    mouth = "M-28,16 Q-42,-6 -38,-28 Q-28,-54 0,-55 Q28,-54 38,-28 Q42,-6 28,16 Q0,36 -28,16 Z"
    inside = _shade(fill.base, 0.42)
    out = [
        *cloth(cut.d(crown), paint, kind),
        _line(cut.d("M0,-78 L0,-56"), 1.6, "", seam(fill.base)),
        _path(cut.d(mouth), inside, 2.2),
        _dim(cut.d("M-28,14 Q-40,-6 -36,-28 Q-26,-52 0,-53 Q-20,-34 -12,22 Q-20,22 -28,14 Z"), 0.24),
        _highlight(cut.d("M-56,-8 Q-58,-52 -20,-68"), 4 * cut.k, 0.34),
    ]  # fmt: skip
    if style == "faux_fur":
        out.append(group("fur", *_ruff(cut, fill)))
    else:
        edge = "M-32,16 Q-47,-6 -43,-29 Q-32,-59 0,-60 Q32,-59 43,-29 Q47,-6 32,16"
        out.append(stitches(cut.d(edge), seam(fill.base)))
    if style == "packaway":
        out.append(group("hood-pack", *_zipped_collar(cut, paint, kind, fill)))
    return [group("hood", *out)]


def _ruff(cut: Cut, fill: Fill) -> list[str]:
    """Faux fur round a hood's mouth: a thick pale ring with a soft, tufted edge, and its hairs in
    a darker and a lighter tone, each leaning a little the same way."""
    pale = _mix(_tint(fill.base, 0.78), "#e8dcc8", 0.5)
    steps = 34

    def at(turn: float, r: float) -> str:
        a = math.radians(-46 + 272 * turn)
        return f"{(37 + r) * math.cos(a):.1f},{-18 - (39 + r) * math.sin(a):.1f}"

    def tufts(r: float, high: float) -> str:
        tips = [
            f"Q{at((i + 0.15) / steps, r + high + 3 * math.sin(i * 2.4))} {at((i + 1) / steps, r)}"
            for i in range(steps)
        ]
        return " ".join(tips)

    inside = " ".join(f"L{at(1 - i / 24, -5)}" for i in range(25))
    ring = f"M{at(0, 20)} {tufts(20, 17)} {inside} Z"
    hairs = {
        tone: " ".join(
            f"M{at((i + row * 0.37) / 60, r)} Q{at((i + row * 0.37 + 0.5) / 60, r + 6)} {at((i + row * 0.37 + 1.6) / 60, r + 9)}"
            for row, r in enumerate(rows)
            for i in range(60)
        )
        for tone, rows in ((_shade(pale, 0.3), (-3, 8, 17)), ("#ffffff", (2, 13)))
    }
    return [
        _path(cut.d(ring), pale, 2.0),
        *[_line(cut.d(d), 1.3, ' stroke-opacity=".75"', tone) for tone, d in hairs.items()],
    ]


def _zipped_collar(cut: Cut, paint: str, kind: str | None, fill: Fill) -> list[str]:
    """The collar a hood folds away into, with the zip that shuts it round the neck."""
    band = cut.d("M-52,-6 Q0,26 52,-6 L55,18 Q0,52 -55,18 Z")
    run = cut.d("M-48,6 Q0,40 48,6")
    return [
        _dim(_shifted(band, 0, 4), 0.2),
        *cloth(band, paint, kind, "cloth-light", "", 2.2),
        _line(run, 5, "", _shade(fill.base, 0.5)),
        _line(run, 2.2, ' stroke-dasharray="1.8 1.6"', "#d5d9dd"),
        _path(cut.d("M40,6 L46,3 L51,18 L45,20 Z"), "#c3c8ce", 1.2),
    ]


# --------------------------------------------------------------------------
# Fastenings and pockets
# --------------------------------------------------------------------------


def button(cut: Cut, u: float, v: float, r: float, color: str) -> str:
    """A sewn button: a dished disk with four holes, in the ``button`` circle a test counts."""
    (x, y), r = cut.xy(u, v), r * cut.k
    holes = " ".join(f"M{x + dx * r * 0.28:.1f},{y + dy * r * 0.28:.1f} h.1" for dx in (-1, 1) for dy in (-1, 1))  # fmt: skip
    return (
        f'<circle cx="{x + 1:.1f}" cy="{y + 2.2:.1f}" r="{r * 1.08:.1f}" fill="#000000" fill-opacity=".25"/>'
        f'<circle class="button" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" stroke="{INK}" stroke-width="1.2"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.66:.1f}" fill="none" stroke="#000000" stroke-opacity=".35" stroke-width="1"/>'
        + _line(holes, 1.6 * cut.k, "", _shade(color, 0.6))
        + _highlight(f"M{x - r * 0.75:.1f},{y - r * 0.1:.1f} Q{x - r * 0.6:.1f},{y - r * 0.7:.1f} {x:.1f},{y - r * 0.78:.1f}", 1.4, 0.75)
    )  # fmt: skip


def horn(color: str) -> str:
    """The color of the horn buttons sewn on cloth of ``color``: they stand out from it."""
    return _tint(color, 0.24) if is_dark(color) else _shade(color, 0.55)


def stud(cut: Cut, u: float, v: float, r: float, metal: str = "#c3c8ce") -> str:
    """A metal press stud."""
    (x, y), r = cut.xy(u, v), r * cut.k
    return (
        f'<circle class="stud" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{metal}" stroke="{INK}" stroke-width="1.1"/>'
        f'<circle cx="{x - r * 0.3:.1f}" cy="{y - r * 0.3:.1f}" r="{r * 0.34:.1f}" fill="#ffffff" fill-opacity=".8"/>'
    )


def zipper(cut: Cut, top: float, end: float, fill: Fill, u: float = 0) -> list[str]:
    """A zip from ``top`` down to ``end``: its tape, its teeth and its pull."""
    run = cut.d(f"M{u},{top} L{u},{end}")
    x, y = cut.xy(u, top)
    k = cut.k
    return [
        _line(run, 7 * k, "", _shade(fill.base, 0.5)),
        _line(run, 3.4 * k, ' stroke-dasharray="1.8 1.6"', "#d5d9dd"),
        _path(f"M{x - 4 * k:.1f},{y:.1f} L{x + 4 * k:.1f},{y:.1f} L{x + 3 * k:.1f},{y + 20 * k:.1f} L{x - 3 * k:.1f},{y + 20 * k:.1f} Z", "#c3c8ce", 1.2),
    ]  # fmt: skip


def flap_pocket(
    cut: Cut, paint: str, kind: str | None, fill: Fill, box: tuple[float, float, float], bag: float = 0
) -> list[str]:  # fmt: skip
    """Both pockets under a flap: ``box`` is the left one's outer edge, top and width; ``bag`` is
    the depth of a patch pocket's own bag, 0 for one set in the body."""
    u, v, w = box
    r = u + w
    out = []
    flap = f"M{u},{v} L{r},{v + 2} L{r + 1},{v + 19} Q{(u + r) / 2},{v + 25} {u - 1},{v + 17} Z"
    patch = f"M{u},{v + 6} L{r},{v + 8} L{r + 1},{v + bag} Q{(u + r) / 2},{v + bag + 6} {u - 2},{v + bag - 2} Z"
    for i in (0, 1):
        own = []
        if bag:
            own += cloth(cut.both(patch)[i], paint, kind, "cloth-light", "", 2)
            own.append(stitches(cut.both(patch)[i], seam(fill.base), 1.0))
        d = cut.both(flap)[i]
        own += [_dim(_shifted(d, 1, 4), 0.2), *cloth(d, paint, kind, "cloth-light", "", 2)]
        out.append(group("pocket", *own))
    return out


def welt_pocket(cut: Cut, paint: str, kind: str | None, at: tuple[float, float, float, float], w: float = 11) -> list[str]:  # fmt: skip
    """Both slanted hand pockets: a welt ``w`` wide from ``at``'s upper to its lower point."""
    x0, y0, x1, y1 = at
    out = []
    for d in cut.both(f"M{x0},{y0} L{x0 + w},{y0 + 2} L{x1 + w},{y1 + 2} L{x1},{y1} Z"):
        out.append(group("pocket", _dim(_shifted(d, 3, 2), 0.22), *cloth(d, paint, kind, "cloth-light", "", 2)))  # fmt: skip
    return out


def sheen(d: str, width: float, opacity: float = 0.2) -> str:
    """A soft streak of light down a coated cloth: a wide one with a brighter one inside it."""
    return _highlight(d, width, opacity) + _highlight(d, width * 0.45, opacity)
