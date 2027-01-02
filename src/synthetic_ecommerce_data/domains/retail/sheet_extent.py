"""How far a drawing reaches on its sheet: the bounding box of the SVG a shape draws (gen#242).

:func:`reach` reads the ``<path>``, ``<rect>``, ``<circle>`` and ``<ellipse>`` of one SVG, through
every ``translate``, ``rotate`` and ``scale`` of the groups around them, and every ``<use>`` of
a definition (a pack's copies, gen#728), and returns the box they cover.
A curve is measured at its true extremes, not at its control points, so a curve that bows
inside the sheet is not flagged for a control point outside it. Stroke width is not counted:
the guard is about the geometry a drawing places, as the issue words it. ``<text>`` is not
measured either: a label is skipped, not read.

Anything else outside this vocabulary (another element that paints, a path command, a transform,
a nested ``<svg>``, a ``style`` transform, a ``<clipPath>`` transform or ``clipPathUnits``, a
``<use>`` that names nothing or carries its own ``x``, ``y``, ``width`` or ``height``)
raises ``ValueError`` instead of being skipped, so a drawing that starts to use one is not
measured as a smaller box than it has.
"""

from __future__ import annotations

import dataclasses
import functools
import math
import re
import xml.etree.ElementTree as ET
from collections.abc import Iterable, Iterator, Sequence

NS = "{http://www.w3.org/2000/svg}"

#: ``(a, b, c, d, e, f)``: the SVG matrix, x' = a x + c y + e and y' = b x + d y + f.
Matrix = tuple[float, float, float, float, float, float]
Point = tuple[float, float]
Box = tuple[float, float, float, float]  # x0, y0, x1, y1

IDENTITY: Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)

#: Elements that paint nothing a viewer sees as the drawing, or are read elsewhere in this module.
_NOT_DRAWN = {"title", "desc", "text", "svg", "g"}
#: Elements whose children are a definition (a tile, a clip, a mask, a gradient), not a drawing.
_DEFINITIONS = ("defs", "clipPath", "pattern", "mask", "linearGradient", "radialGradient")
#: Twice the area, in square units, of the triangle a point makes with the line it is inside: far
#: above the rounding of the sums (about 1e-11) and far below anything drawn.
_INSIDE = 1e-6
_ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
_NUMBER = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_TRANSFORM = re.compile(r"([A-Za-z]+)\(([^)]*)\)")


def _mul(m: Matrix, n: Matrix) -> Matrix:
    """``m`` applied after ``n`` (the transform of a child inside its parent's)."""
    a, b, c, d, e, f = m
    p, q, r, s, t, u = n
    return (a * p + c * q, b * p + d * q, a * r + c * s, b * r + d * s,
            a * t + c * u + e, b * t + d * u + f)  # fmt: skip


def _transform(text: str | None) -> Matrix:
    """The matrix of a ``transform`` attribute: ``translate(x y)``, ``rotate(deg [cx cy])``,
    ``scale(s [sy])`` and ``matrix(...)``."""
    out = IDENTITY
    for name, args in _TRANSFORM.findall(text or ""):
        v = [float(x) for x in _NUMBER.findall(args)]
        if name == "translate" and len(v) in (1, 2):
            step: Matrix = (1.0, 0.0, 0.0, 1.0, v[0], v[1] if len(v) == 2 else 0.0)
        elif name == "rotate" and len(v) in (1, 3):
            cos, sin = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
            cx, cy = (v[1], v[2]) if len(v) == 3 else (0.0, 0.0)
            step = (cos, sin, -sin, cos, cx - cos * cx + sin * cy, cy - sin * cx - cos * cy)
        elif name == "scale" and len(v) in (1, 2):
            step = (v[0], 0.0, 0.0, v[-1], 0.0, 0.0)
        elif name == "matrix" and len(v) == 6:
            step = (v[0], v[1], v[2], v[3], v[4], v[5])
        else:
            raise ValueError(f"transform {name}({args}) is not read by sheet_extent")
        out = _mul(out, step)
    return out


def _apply(m: Matrix, p: Point) -> Point:
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


def _bezier_extremes(pts: list[Point]) -> Iterator[Point]:
    """The points of a quadratic or cubic Bezier where x or y is at its extreme (and its ends)."""
    yield pts[0]
    yield pts[-1]
    for axis in (0, 1):
        v = [p[axis] for p in pts]
        if len(v) == 3:  # quadratic: derivative is linear
            den = v[0] - 2 * v[1] + v[2]
            ts = [(v[0] - v[1]) / den] if den else []
        else:  # cubic: derivative is a quadratic in t
            a = -v[0] + 3 * v[1] - 3 * v[2] + v[3]
            b = 2 * (v[0] - 2 * v[1] + v[2])
            c = v[1] - v[0]
            ts = _quadratic_roots(a, b, c)
        for t in ts:
            if 0.0 < t < 1.0:
                yield _bezier_at(pts, t)


def _quadratic_roots(a: float, b: float, c: float) -> list[float]:
    if abs(a) < 1e-12:
        return [-c / b] if abs(b) > 1e-12 else []
    disc = b * b - 4 * a * c
    if disc < 0:
        return []
    root = math.sqrt(disc)
    return [(-b + root) / (2 * a), (-b - root) / (2 * a)]


def _bezier_at(pts: list[Point], t: float) -> Point:
    while len(pts) > 1:
        pts = [((1 - t) * p[0] + t * q[0], (1 - t) * p[1] + t * q[1])
               for p, q in zip(pts, pts[1:], strict=False)]  # fmt: skip
    return pts[0]


def _arc_points(
    p0: Point, rx: float, ry: float, rot: float, large: int, sweep: int, p1: Point
) -> list[Point]:
    """Points along an SVG elliptical arc, dense enough that the box between them is the arc's
    to within a hundredth of a unit (the endpoint-to-center conversion of the SVG spec, F.6.5)."""
    if rx == 0 or ry == 0 or p0 == p1:
        return [p0, p1]
    rx, ry = abs(rx), abs(ry)
    phi = math.radians(rot)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x1, y1 = cp * dx + sp * dy, -sp * dx + cp * dy
    lam = x1 * x1 / (rx * rx) + y1 * y1 / (ry * ry)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
    den = rx * rx * y1 * y1 + ry * ry * x1 * x1
    coef = math.sqrt(max(0.0, num / den)) * (-1 if large == sweep else 1)
    cx1, cy1 = coef * rx * y1 / ry, -coef * ry * x1 / rx
    cx = cp * cx1 - sp * cy1 + (p0[0] + p1[0]) / 2
    cy = sp * cx1 + cp * cy1 + (p0[1] + p1[1]) / 2
    t0 = math.atan2((y1 - cy1) / ry, (x1 - cx1) / rx)
    t1 = math.atan2((-y1 - cy1) / ry, (-x1 - cx1) / rx)
    sweep_angle = t1 - t0
    if sweep and sweep_angle < 0:
        sweep_angle += 2 * math.pi
    elif not sweep and sweep_angle > 0:
        sweep_angle -= 2 * math.pi
    steps = 96
    pts = []
    for i in range(steps + 1):
        t = t0 + sweep_angle * i / steps
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cp * ex - sp * ey + cx, sp * ex + cp * ey + cy))
    return pts


@functools.lru_cache(maxsize=8192)
def _local_points(d: str) -> tuple[Point, ...]:
    """The :func:`_outer` points of ``d``, read once: every size and colorway of one shape reach
    the same paths, only placed by another matrix."""
    return _outer(_path_points(d))


def _outer(points: Iterable[Point]) -> tuple[Point, ...]:
    """``points`` without those that lie clearly inside the outline of the rest, which can set no
    side of the box at any angle (gen#1508). A point on the outline, or within rounding of it, is
    kept, so the box is the one all the points give."""
    pts = sorted(set(points))
    if len(pts) < 4:
        return tuple(pts)
    return (*_chain(pts), *_chain(pts[::-1]))


@functools.lru_cache(maxsize=2048)
def _group_outer(points: tuple[Point, ...]) -> tuple[Point, ...]:
    """The :func:`_outer` points of a group, read once: the sizes, colorways and leans of a product
    gather the same groups, six in seven of them over again (#790)."""
    return _outer(points)


def _chain(pts: list[Point]) -> list[Point]:
    """One side of the outline of the sorted ``pts``: a point is dropped when it is inside the line
    between two others by more than :data:`_INSIDE`."""
    out: list[Point] = []
    for x, y in pts:
        while len(out) > 1:
            (x0, y0), (x1, y1) = out[-2], out[-1]
            if (x1 - x0) * (y - y0) - (y1 - y0) * (x - x0) >= -_INSIDE:
                break
            out.pop()
        out.append((x, y))
    return out


def _path_points(d: str) -> Iterator[Point]:
    """Every point a path's ``d`` reaches: its vertices and the extremes of its curves."""
    cur = start = (0.0, 0.0)
    last: Point | None = None  # the previous curve's last control point, which S and T mirror
    kind = ""
    for cmd, body in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        up = cmd.upper()
        if up not in _ARGS:
            raise ValueError(f"path command {cmd!r} is not read by sheet_extent")
        nums = [float(x) for x in _NUMBER.findall(body)]
        width = _ARGS[up]
        if width == 0:
            cur = start
            continue
        if len(nums) % width or not nums:
            raise ValueError(f"path {cmd}{body!r}: {len(nums)} numbers do not fit {width} each")
        rel = cmd.islower()
        for i in range(0, len(nums), width):
            n = nums[i : i + width]
            ox, oy = cur if rel else (0.0, 0.0)
            if up == "H":
                end = (n[0] + ox, cur[1])
            elif up == "V":
                end = (cur[0], n[0] + oy)
            elif up == "A":
                end = (n[5] + ox, n[6] + oy)
            else:
                end = (n[-2] + ox, n[-1] + oy)
            if up == "M":
                start = end
                yield end
            elif up in "LHV":
                yield end
            elif up == "A":
                yield from _arc_points(cur, n[0], n[1], n[2], int(n[3]), int(n[4]), end)
            else:
                ctrl = [(n[j] + ox, n[j + 1] + oy) for j in range(0, len(n) - 2, 2)]
                if up in "ST":  # the first control point is the previous one, mirrored
                    same = kind == ("C" if up == "S" else "Q") and last is not None
                    mirror = (2 * cur[0] - last[0], 2 * cur[1] - last[1]) if same else cur
                    ctrl = [mirror, *ctrl]
                yield from _bezier_extremes([cur, *ctrl, end])
                last = ctrl[-1]
            kind = "C" if up in "CS" else "Q" if up in "QT" else ""
            cur = end
            if up == "M":
                up = "L"  # further pairs after a move are implicit lines
                width = 2


def _ellipse_box(cx: float, cy: float, rx: float, ry: float, m: Matrix) -> Box:
    """An ellipse under ``m``: its center moves and its half-extents are the norms of the matrix
    rows applied to the radii."""
    x, y = _apply(m, (cx, cy))
    hx = math.hypot(m[0] * rx, m[2] * ry)
    hy = math.hypot(m[1] * rx, m[3] * ry)
    return (x - hx, y - hy, x + hx, y + hy)


def _num(el: ET.Element, name: str, default: float = 0.0) -> float:
    return float(el.get(name, default))


def _use_target(el: ET.Element, named: dict[str, ET.Element]) -> ET.Element:
    """The element a ``<use>`` draws."""
    if any(el.get(k) is not None for k in ("x", "y", "width", "height")):
        raise ValueError("a <use> with its own x, y, width or height is not read by sheet_extent")
    ref = (el.get("href") or "").removeprefix("#")
    if ref not in named:
        raise ValueError(f"a <use> of {ref!r}, which names nothing, is not read by sheet_extent")
    return named[ref]


@dataclasses.dataclass(frozen=True)
class _Part:
    """One element of a drawing as :func:`reaches` reads it, once for every angle: its own
    ``transform`` (``step``, ``None`` when it has none), then what it draws: the local points of
    a path or a rect, an ``oval`` (cx, cy, rx, ry), or the ``parts`` of a group or a ``<use>``."""

    step: Matrix | None
    points: Sequence[Point] = ()
    oval: tuple[float, float, float, float] | None = None
    parts: tuple[_Part, ...] = ()
    clip: tuple[_Part, ...] | None = None


def _read(el: ET.Element, named: dict[str, ET.Element]) -> _Part | None:
    """The :class:`_Part` of ``el``, or ``None`` when it draws nothing: a definition, or a path
    with no point. What the measure cannot read raises ``ValueError`` here, before any angle."""
    tag = el.tag.removeprefix(NS)
    if "transform" in el.get("style", ""):
        raise ValueError(f"<{tag}> style transform is not read by sheet_extent")
    move = el.get("transform")
    step = _transform(move) if move else None
    if tag in _DEFINITIONS:
        return None  # a definition paints nothing until something uses it
    if tag == "path":
        pts = _local_points(el.get("d", ""))
        return _Part(step, points=pts, clip=_clip(el, named)) if pts else None
    if tag == "rect":
        x, y, w, h = (_num(el, k) for k in ("x", "y", "width", "height"))
        pts = ((x, y), (x + w, y), (x, y + h), (x + w, y + h))
        return _Part(step, points=pts, clip=_clip(el, named))
    if tag == "circle":
        r = _num(el, "r")
        return _Part(step, oval=(_num(el, "cx"), _num(el, "cy"), r, r), clip=_clip(el, named))
    if tag == "ellipse":
        oval = (_num(el, "cx"), _num(el, "cy"), _num(el, "rx"), _num(el, "ry"))
        return _Part(step, oval=oval, clip=_clip(el, named))
    if tag == "use":
        drawn = _read(_use_target(el, named), named)
        return _Part(step, parts=_gathered([drawn] if drawn else []))
    if tag not in _NOT_DRAWN:
        raise ValueError(f"<{tag}> is not read by sheet_extent")
    if tag in ("g", "svg"):
        return _Part(step, parts=_gathered([p for child in el if (p := _read(child, named))]))
    return None


def _gathered(parts: list[_Part]) -> tuple[_Part, ...]:
    """``parts`` with the points one matrix places (no ``transform`` and no clip of their own) as
    one part, so a group of many paths is placed at each angle by its few outer points."""
    points: list[Point] = []
    rest: list[_Part] = []
    for part in parts:
        for p in part.parts if part.parts and part.step is None else (part,):
            if p.points and p.step is None and p.clip is None:
                points.extend(p.points)
            else:
                rest.append(p)
    return (_Part(None, points=_group_outer(tuple(points))), *rest) if points else tuple(rest)


def _clip(el: ET.Element, named: dict[str, ET.Element]) -> tuple[_Part, ...] | None:
    """The parts of the ``clip-path`` the element names, or ``None`` when it names none: a net
    that is drawn far wider than the bag it is clipped to is only as wide as the bag."""
    ref = el.get("clip-path")
    if ref is None:
        return None
    found = re.fullmatch(r"url\(#([^)]+)\)", ref)
    if not found or not named.get(found.group(1), ET.Element("")).tag.endswith("clipPath"):
        raise ValueError(f"clip-path {ref!r} names no clipPath in the SVG")
    return tuple(p for child in named[found.group(1)] if (p := _read(child, named)))


def _box(parts: Sequence[_Part], m: Matrix) -> Box | None:
    """The box around what ``parts`` draw, placed by ``m``, or ``None`` when they draw nothing."""
    boxes: list[Box] = []
    _place(parts, m, boxes)
    if not boxes:
        return None
    x0, y0, x1, y1 = zip(*boxes, strict=True)
    return (min(x0), min(y0), max(x1), max(y1))


def _place(parts: Sequence[_Part], m: Matrix, boxes: list[Box]) -> None:
    """Add to ``boxes`` the box of each run of points and each oval in ``parts``, placed by
    ``m``."""
    for part in parts:
        here = _mul(m, part.step) if part.step else m
        if part.parts:
            _place(part.parts, here, boxes)
        elif part.oval:
            boxes.append(_clipped(_ellipse_box(*part.oval, here), part.clip, here))
        elif part.points:
            a, b, c, d, e, f = here  # _apply's sums, written out: this is the hot loop
            xs = [a * x + c * y + e for x, y in part.points]
            ys = [b * x + d * y + f for x, y in part.points]
            boxes.append(_clipped((min(xs), min(ys), max(xs), max(ys)), part.clip, here))


def _clipped(box: Box, clip: tuple[_Part, ...] | None, m: Matrix) -> Box:
    """``box`` cut to the box of its clip's parts placed by ``m``, the clipped element's matrix."""
    if clip is None:
        return box
    cut = _box(clip, m)
    if cut is None:
        return (0.0, 0.0, 0.0, 0.0)
    return (max(box[0], cut[0]), max(box[1], cut[1]), min(box[2], cut[2]), min(box[3], cut[3]))


def reach(svg: str | bytes) -> Box | None:
    """``(x0, y0, x1, y1)``: the box the SVG's drawn elements cover, or ``None`` when none is."""
    return reaches(svg, (0.0,))[0]


def reaches(svg: str | bytes, angles: Sequence[float]) -> list[Box | None]:
    """:func:`reach` of the SVG turned by each of ``angles`` (degrees, about the origin): the
    drawing is read once and then only placed at each angle, since :mod:`.ground_shadow` measures
    one drawing leaned twenty ways for each shadow (gen#1508)."""
    root = ET.fromstring(svg)
    if any(el is not root for el in root.iter(f"{NS}svg")):
        raise ValueError("a nested <svg> (its x, y and viewBox) is not read by sheet_extent")
    named = {el.get("id", ""): el for el in root.iter()}  # what a clip-path or a <use> names
    for clip in root.iter(f"{NS}clipPath"):
        if clip.get("transform") or clip.get("clipPathUnits"):
            raise ValueError("a <clipPath> transform or clipPathUnits is not read by sheet_extent")
    drawing = _read(root, named)
    parts = (drawing,) if drawing else ()
    turns = [_transform(f"rotate({angle})") if angle else IDENTITY for angle in angles]
    return [_box(parts, turn) for turn in turns]


def overrun(svg: str | bytes, sheet: float = 400.0, slack: float = 0.5) -> float:
    """How far past the ``sheet`` x ``sheet`` square the drawing reaches, in units (0 when it
    stays inside, within ``slack`` for rounding in the drawing's own numbers)."""
    box = reach(svg)
    if box is None:
        return 0.0
    past = max(-box[0], -box[1], box[2] - sheet, box[3] - sheet)
    return past if past > slack else 0.0
