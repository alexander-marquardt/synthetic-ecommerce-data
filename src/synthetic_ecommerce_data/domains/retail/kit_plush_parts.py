"""The parts a sewn soft toy and a molded bath toy are drawn from (gen#1197).

An outline here is a list of points round a closed shape: :func:`oval`, :func:`blob` (a smooth curve
through a few points) and :func:`tube` (a limb or a tail along a line). :func:`sewn` paints one in a
cloth (plush, faux fur, knit, corduroy or cotton: :data:`CLOTHS`) and :func:`molded` in a glossy,
satin or foam skin (:data:`SKINS`). Both are lit from the upper left. A drawing puts :data:`LIGHTS`
before its first part.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import INK, _path, _shade, _tint

Point = tuple[float, float]
Outline = list[Point]

#: The cloths a soft toy is sewn from, by the record's ``fabric`` (or ``material``) value.
CLOTHS = {
    "Plush": "plush", "Faux Fur": "fur", "Knitted": "knit", "Corduroy": "cord",
    "Organic Cotton": "cotton",
}  # fmt: skip
#: The skin of a molded bath toy, by the record's ``material`` value.
SKINS = {
    "Natural Rubber": "gloss", "Recycled Plastic": "gloss", "Silicone": "satin", "Foam": "foam",
}  # fmt: skip


def _round_light(gid: str, lit: float, dark: float) -> str:
    """The light on a round part: bright at the upper left, dark at the lower right rim."""
    return (
        f'<radialGradient id="{gid}" cx=".34" cy=".26" r=".86">'
        f'<stop offset="0" stop-color="#ffffff" stop-opacity="{lit:g}"/>'
        '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset=".55" stop-color="#000000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></radialGradient>'
    )


#: The gradients :func:`sewn` and :func:`molded` name: once in each drawing, before its parts.
LIGHTS = _round_light("cloth-light", 0.34, 0.34) + _round_light("skin-light", 0.5, 0.4)


# --------------------------------------------------------------------------
# Outlines
# --------------------------------------------------------------------------


def _spline(points: list[Point], closed: bool, steps: int = 7) -> Outline:
    """The points of a smooth curve through ``points`` (Catmull-Rom)."""
    n = len(points)
    out: Outline = []
    for i in range(n if closed else n - 1):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = (
            points[(i + k) % n] if closed else points[min(max(i + k, 0), n - 1)]
            for k in (-1, 0, 1, 2)
        )
        for s in range(steps):
            t = s / steps
            a = -0.5 * t + t * t - 0.5 * t**3
            b = 1 - 2.5 * t * t + 1.5 * t**3
            c = 0.5 * t + 2 * t * t - 1.5 * t**3
            d = -0.5 * t * t + 0.5 * t**3
            out.append((a * ax + b * bx + c * cx + d * dx, a * ay + b * by + c * cy + d * dy))
    return out if closed else [*out, points[-1]]


def blob(*points: Point) -> Outline:
    """A smooth closed curve through ``points``."""
    return _spline(list(points), closed=True)


def oval(cx: float, cy: float, rx: float, ry: float, lean: float = 0.0) -> Outline:
    """An ellipse, turned clockwise by ``lean`` degrees."""
    a = math.radians(lean)
    turn = [2 * math.pi * k / 36 for k in range(36)]
    return [
        (
            cx + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a),
            cy + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a),
        )
        for t in turn
    ]


def tube(spine: list[Point], *halves: float) -> Outline:
    """A limb along ``spine``, its half width going evenly through ``halves``, both ends round."""
    line = _spline(spine, closed=False)
    last = len(line) - 1
    left: Outline = []
    right: Outline = []
    for i, (x, y) in enumerate(line):
        (x0, y0), (x1, y1) = line[max(i - 1, 0)], line[min(i + 1, last)]
        long = math.hypot(x1 - x0, y1 - y0) or 1.0
        at = i / last * (len(halves) - 1)
        k = min(int(at), len(halves) - 2)
        half = halves[k] + (halves[k + 1] - halves[k]) * (at - k)
        nx, ny = (y1 - y0) / long * half, (x0 - x1) / long * half
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    far = _round_end(line[-1], line[-2], halves[-1])
    near = _round_end(line[0], line[1], halves[0])
    return [*left, *far, *reversed(right), *near]


def _round_end(at: Point, before: Point, half: float) -> Outline:
    """The half circle that closes a tube at ``at``, away from the point ``before`` it."""
    ahead = math.atan2(at[1] - before[1], at[0] - before[0])
    turns = (-1.2, -0.8, -0.4, 0.0, 0.4, 0.8, 1.2)
    return [(at[0] + half * math.cos(ahead + a), at[1] + half * math.sin(ahead + a)) for a in turns]


def mirrored(outline: Outline, axis: float = 200.0) -> Outline:
    """``outline`` reflected about the vertical line x = ``axis``."""
    return [(2 * axis - x, y) for x, y in outline]


def path(outline: Outline) -> str:
    """``outline`` as closed path data."""
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in outline) + " Z"


# --------------------------------------------------------------------------
# Cloth
# --------------------------------------------------------------------------


def _noise(i: int, j: int) -> float:
    """A fixed number from 0 to 1 for the grid cell (i, j), the same on every machine."""
    return ((i * 73856093) ^ (j * 19349663)) % 1009 / 1009


def _sides(outline: Outline) -> list[tuple[Point, Point]]:
    """Each side of the closed ``outline``, from one point to the next."""
    return [(outline[k - 1], at) for k, at in enumerate(outline)]


def _spans(outline: Outline, x: float) -> list[tuple[float, float]]:
    """The stretches of the vertical line at ``x`` that lie inside ``outline``."""
    cuts = sorted(
        y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        for (x0, y0), (x1, y1) in _sides(outline)
        if (x0 > x) != (x1 > x)
    )
    return [(cuts[k - 1], cuts[k]) for k in range(1, len(cuts), 2)]


def _grid(outline: Outline, dx: float, dy: float, margin: float) -> list[tuple[int, int, Point]]:
    """Cell (i, j) and its point, for each cell of a ``dx`` by ``dy`` grid that lies inside
    ``outline``, ``margin`` clear of its edge above, below and to each side."""
    xs, ys = [x for x, _ in outline], [y for _, y in outline]
    found = []
    for i in range(math.ceil(min(xs) / dx), math.floor(max(xs) / dx) + 1):
        x = i * dx
        column = _spans(outline, x)
        beside = [_spans(outline, x - margin), _spans(outline, x + margin)]
        for j in range(math.ceil(min(ys) / dy), math.floor(max(ys) / dy) + 1):
            y = j * dy
            here = any(a + margin <= y <= b - margin for a, b in column)
            if here and all(any(a < y < b for a, b in spans) for spans in beside):
                found.append((i, j, (x, y)))
    return found


def _tufts(outline: Outline, step: float, reach: float) -> Outline:
    """``outline`` with a tuft of pile about every ``step`` along it, up to ``reach`` proud."""
    out: Outline = []
    area = sum(
        x0 * y1 - x1 * y0
        for (x0, y0), (x1, y1) in _sides(outline)
    )
    side = 1 if area > 0 else -1
    walked, count = 0.0, 0
    for (x0, y0), (x1, y1) in _sides(outline):
        long = math.hypot(x1 - x0, y1 - y0)
        if not long:
            continue
        tx, ty = (x1 - x0) / long, (y1 - y0) / long
        while walked < long:
            x, y = x0 + tx * walked, y0 + ty * walked
            up = reach * (0.55 + 0.45 * _noise(count, 7)) if count % 2 else 0.0
            # a tuft leans along the edge, so the pile looks brushed
            out.append((x + side * ty * up + tx * up * 0.5, y - side * tx * up + ty * up * 0.5))
            walked += step / 2
            count += 1
        walked -= long
    return out


def _mark_color(base: str) -> str:
    """The pile's shade on ``base``: darker, or lighter where the cloth is nearly black."""
    return _tint(base, 0.26) if _dark(base) else _shade(base, 0.24)


def _dark(base: str) -> bool:
    return sum(int(base[i : i + 2], 16) for i in (1, 3, 5)) < 200


def edge(base: str) -> str:
    """The color of a sewn part's own outline: its cloth in shade."""
    return "#0f1014" if _dark(base) else _shade(base, 0.52)


def _strokes(d: list[str], color: str, width: float, opacity: float) -> str:
    return (
        f'<path d="{" ".join(d)}" fill="none" stroke="{color}" stroke-width="{width:g}" '
        f'stroke-opacity="{opacity:g}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def _pile(outline: Outline, base: str, step: float, long: float) -> list[str]:
    """Short hairs brushed downward over ``outline``: one set in shade, one catching the light."""
    dark: list[str] = []
    light: list[str] = []
    for i, j, (x, y) in _grid(outline, step, step, long):
        a, b = _noise(i, j), _noise(j + 31, i)
        x, y = x + (a - 0.5) * step, y + (b - 0.5) * step * 0.6
        lean = (a - 0.4) * long * 0.8
        d = f"M{x:.1f},{y:.1f} q{lean * 0.2:.1f},{long * 0.6:.1f} {lean:.1f},{long:.1f}"
        (light if (i + j) % 3 == 0 else dark).append(d)
    found = [_strokes(dark, _mark_color(base), 1.3, 0.6)] if dark else []
    return [*found, _strokes(light, _tint(base, 0.6), 1.3, 0.6)] if light else found


def _stitches(outline: Outline, base: str) -> list[str]:
    """Rows of knitted stitches, each a V."""
    cells = [at for _, _, at in _grid(outline, 13, 9, 6)]
    if not cells:
        return []
    rows = [f"M{x - 5.7:.1f},{y - 4:.1f} l5.7,8 l5.7,-8" for x, y in cells]
    lit = [f"M{x - 4.4:.1f},{y - 6:.1f} l4.4,6" for x, y in cells]
    return [_strokes(rows, _mark_color(base), 2, 0.75), _strokes(lit, _tint(base, 0.6), 1.4, 0.45)]


def _ribs(outline: Outline, base: str) -> list[str]:
    """The upright ribs of corduroy: a groove in shade beside each lit rib."""
    dark: list[str] = []
    light: list[str] = []
    xs = [x for x, _ in outline]
    for i in range(math.ceil(min(xs) / 7.5), math.floor(max(xs) / 7.5) + 1):
        for top, foot in _spans(outline, i * 7.5):
            if foot - top > 8:
                dark.append(f"M{i * 7.5:.1f},{top + 2:.1f} L{i * 7.5:.1f},{foot - 2:.1f}")
        for top, foot in _spans(outline, i * 7.5 + 3.4):
            if foot - top > 12:
                light.append(
                    f"M{i * 7.5 + 3.4:.1f},{top + 4:.1f} L{i * 7.5 + 3.4:.1f},{foot - 4:.1f}"
                )
    found = [_strokes(dark, _mark_color(base), 2, 0.7)] if dark else []
    return [*found, _strokes(light, _tint(base, 0.6), 1.5, 0.4)] if light else found


def _weave(outline: Outline, base: str) -> list[str]:
    """The fine cross weave of cotton cloth."""
    warp: list[str] = []
    weft: list[str] = []
    for i, j, (x, y) in _grid(outline, 8, 8, 4):
        (warp if (i + j) % 2 else weft).append(
            f"M{x:.0f},{y - 2:.0f} v4" if (i + j) % 2 else f"M{x - 2:.0f},{y:.0f} h4"
        )
    found = [_strokes(warp, _mark_color(base), 1, 0.55)] if warp else []
    return [*found, _strokes(weft, _tint(base, 0.6), 1, 0.6)] if weft else found


def cast(outline: Outline, dx: float = 4, dy: float = 7) -> str:
    """The shade a part throws on the part behind it."""
    return f'<path d="{path([(x + dx, y + dy) for x, y in outline])}" fill="#000000" fill-opacity=".16"/>'


def sewn(outline: Outline, paint: str, base: str, cloth: str) -> list[str]:
    """A stuffed part in ``paint``, whose own color is ``base``, with the ``cloth``'s pile, knit,
    ribs or weave on it and light over it."""
    if cloth == "plush":
        d, marks = path(_tufts(outline, 8, 3.4)), _pile(outline, base, 12, 6)
    elif cloth == "fur":
        d, marks = path(_tufts(outline, 9, 7.5)), _pile(outline, base, 11, 12)
    elif cloth == "knit":
        d, marks = path(outline), _stitches(outline, base)
    elif cloth == "cord":
        d, marks = path(outline), _ribs(outline, base)
    else:
        d, marks = path(outline), _weave(outline, base)
    return [
        _path(d, paint, 2, stroke=edge(base)),
        *marks,
        f'<path d="{path(outline)}" fill="url(#cloth-light)"/>',
    ]


def felt(outline: Outline, color: str, stitched: bool = True) -> list[str]:
    """A flat piece of felt, sewn on with a line of stitches just inside its edge."""
    cx = sum(x for x, _ in outline) / len(outline)
    cy = sum(y for _, y in outline) / len(outline)
    inner = [(cx + (x - cx) * 0.88, cy + (y - cy) * 0.88) for x, y in outline]
    return [
        _path(path(outline), color, 1.8, stroke=edge(color)),
        f'<path d="{path(outline)}" fill="url(#cloth-light)"/>',
        *([thread(path(inner), _tint(color, 0.6), 1.8)] if stitched else []),
    ]


def thread(d: str, color: str, width: float = 2.2) -> str:
    """A line of running stitches along ``d``."""
    return (
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" '
        'stroke-linecap="round" stroke-dasharray="7 5"/>'
    )


def seam(d: str, base: str) -> str:
    """The sunk line where two panels of cloth ``base`` are sewn together."""
    return (
        f'<path d="{d}" fill="none" stroke="{edge(base)}" stroke-width="2.4" stroke-opacity=".6" '
        'stroke-linecap="round"/>'
        f'<path d="{d}" transform="translate(1.6 1.6)" fill="none" stroke="{_tint(base, 0.6)}" '
        'stroke-width="1.4" stroke-opacity=".6" stroke-linecap="round"/>'
    )


def stitched_eye(cx: float, cy: float, rx: float, ry: float, color: str = "#22252b") -> str:
    """An eye worked in satin stitch, a glint in light thread, on a pale ground so that it shows
    on dark cloth."""
    rows = " ".join(
        f"M{cx - rx * w:.1f},{cy + ry * k:.1f} h{2 * rx * w:.1f}"
        for k, w in ((-0.6, 0.75), (-0.2, 0.95), (0.2, 0.95), (0.6, 0.75))
    )
    return (
        f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx + 3:g}" ry="{ry + 3:g}" fill="#f4efe4"/>'
        f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx:g}" ry="{ry:g}" fill="{color}"/>'
        f'<path d="{rows}" stroke="#ffffff" stroke-opacity=".22" stroke-width="1.2" fill="none"/>'
        f'<ellipse cx="{cx - rx * 0.3:.1f}" cy="{cy - ry * 0.4:.1f}" rx="{rx * 0.3:.1f}" ry="{ry * 0.26:.1f}" fill="#ffffff"/>'
    )


# --------------------------------------------------------------------------
# Molded rubber, silicone, plastic and foam
# --------------------------------------------------------------------------


def molded(outline: Outline, paint: str, base: str, skin: str) -> list[str]:
    """A molded part: glossy (``gloss``) or satin rubber lit round its form, or matte ``foam`` with
    its open pores."""
    d = path(outline)
    # under 2.5, so a house style never dashes it: a dashed line on rubber reads as a seam
    drawn = [_path(d, paint, 2.4)]
    if skin == "foam":
        pores = [
            f"M{x + (_noise(i, j) - 0.5) * 9:.1f},{y + (_noise(j, i + 5) - 0.5) * 9:.1f} h.1"
            for i, j, (x, y) in _grid(outline, 13, 13, 5)
        ]
        marks = [_strokes(pores, _mark_color(base), 2.6, 0.55)] if pores else []
        return [*drawn, *marks, f'<path d="{d}" fill="url(#cloth-light)"/>']
    return [*drawn, f'<path d="{d}" fill="url(#skin-light)"/>']


def shine(cx: float, cy: float, rx: float, ry: float, lean: float, skin: str) -> str:
    """The window of light on a round molded part; foam has none, satin a soft one."""
    if skin == "foam":
        return ""
    return (
        f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx:g}" ry="{ry:g}" fill="#ffffff" '
        f'fill-opacity="{0.72 if skin == "gloss" else 0.3:g}" transform="rotate({lean:g} {cx:g} {cy:g})"/>'
    )


def painted_eye(cx: float, cy: float, r: float) -> str:
    """The eye printed on a molded toy."""
    return (
        f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{r:g}" ry="{r * 1.2:g}" fill="#ffffff" stroke="{INK}" stroke-width="1.6"/>'
        f'<ellipse cx="{cx + r * 0.16:.1f}" cy="{cy + r * 0.2:.1f}" rx="{r * 0.66:.1f}" ry="{r * 0.84:.1f}" fill="#1d2026"/>'
        f'<circle cx="{cx - r * 0.1:.1f}" cy="{cy - r * 0.2:.1f}" r="{r * 0.26:.1f}" fill="#ffffff"/>'
    )
