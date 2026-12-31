"""Cheese in clear film, each its own (gen#1195): blocks of cheddar, Red Leicester, applewood and a
vegan block, and wedges of blue Stilton and of Wensleydale with cranberries."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import random

from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit, _quad
from synthetic_ecommerce_data.domains.retail.kit_tray_parts import (
    BLACK,
    Point,
    card,
    over,
    pebble,
    scatter,
    stage,
)

Face = tuple[Point, Point, Point, Point]


def _face(pts: Face, color: str, gid: str) -> list[str]:
    d = _quad(*pts)
    return [_path(d, color, 2.4), over(d, gid)]


def _on(face: Face, u: float, v: float) -> Point:
    """The point at (u, v), each 0 to 1, of a face given clockwise from its upper left corner."""
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = face
    x = (ax * (1 - u) + bx * u) * (1 - v) + (dx * (1 - u) + cx * u) * v
    y = (ay * (1 - u) + by * u) * (1 - v) + (dy * (1 - u) + cy * u) * v
    return x, y


def _crumble(rng: random.Random, face: Face, n: int, color: str, reach: float = 0.05) -> list[str]:
    """The short cracks of a cut, crumbly cheese."""
    d = []
    for _ in range(n):
        u, v = rng.uniform(0.05, 0.95 - reach), rng.uniform(0.07, 0.92)
        (ax, ay), (bx, by), (cx, cy) = _on(face, u, v), _on(face, u + reach * 0.5, v + rng.uniform(-0.05, 0.05)), _on(face, u + reach, v + rng.uniform(-0.03, 0.03))
        d.append(f"M{ax:.1f},{ay:.1f} Q{bx:.1f},{by:.1f} {cx:.1f},{cy:.1f}")
    cracks = " ".join(d)
    return [
        _line(cracks, 2, ' stroke-opacity=".55"', _shade(color, 0.3)),
        f'<g transform="translate(0 2)">{_highlight(cracks, 1.4, 0.6)}</g>',
    ]


def _wrap(face: Face, top: Face) -> list[str]:
    """The film drawn tight over a pack: streaks of light, folds at the corners, a seam."""
    def slant(u0: float, u1: float, lean: float) -> str:
        return _quad(_on(face, u0 + lean, 0.02), _on(face, u1 + lean, 0.02), _on(face, u1, 0.98), _on(face, u0, 0.98))

    a, b = _on(top, 0.1, 0.5), _on(top, 0.9, 0.42)
    c, d = _on(face, 0.04, 0.12), _on(face, 0.16, 0.03)
    e, f = _on(face, 0.96, 0.14), _on(face, 0.84, 0.03)
    return [
        _lit(slant(0.05, 0.16, 0.12), 0.3),
        _lit(slant(0.2, 0.24, 0.12), 0.24),
        _lit(slant(0.8, 0.86, 0.1), 0.2),
        _highlight(f"M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f}", 4, 0.55),
        _highlight(f"M{c[0]:.1f},{c[1]:.1f} Q{c[0] + 6:.1f},{d[1] + 4:.1f} {d[0]:.1f},{d[1]:.1f} M{e[0]:.1f},{e[1]:.1f} Q{e[0] - 6:.1f},{f[1] + 4:.1f} {f[0]:.1f},{f[1]:.1f}", 2, 0.7),
    ]


def _block(x: float, y: float, w: float, h: float, dx: float, dy: float) -> tuple[Face, Face, Face]:
    """The front, the top and the end of a block whose front's upper left corner is (x, y); a
    negative ``dx`` shows its left end."""
    front = ((x, y), (x + w, y), (x + w, y + h), (x, y + h))
    top = ((x + dx, y - dy), (x + w + dx, y - dy), (x + w, y), (x, y))
    edge = x + w if dx > 0 else x
    end = ((edge, y), (edge + dx, y - dy), (edge + dx, y + h - dy), (edge, y + h))
    return front, top, end


def _packed(front: Face, top: Face, label: str | None, trim: str) -> list[str]:
    """The film and the label over a pack, the label across the foot of its front."""
    (x0, y0), (x1, _), (_, y1), _ = front
    wide = min(x1 - x0 - 24, 236)
    return [*_wrap(front, top), *card((x0 + x1 - wide) / 2, y1 - 92, wide, 78, label, 44, trim)]


def cheddar(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """Mature cheddar: a broad block, its cut face crumbly."""
    front, top, end = _block(36, 128, 266, 206, 62, 66)
    rng = random.Random(1)
    return [*stage(336, 150), *_face(end, _shade(fill.base, 0.16), "fall"), *_face(top, _tint(fill.base, 0.3), "side"), *_face(front, paint, "side"),
            *_crumble(rng, front, 54, fill.base, 0.04), *_crumble(rng, top, 10, fill.base), *_crumble(rng, end, 7, fill.base, 0.2), *_packed(front, top, label, trim)]  # fmt: skip


def leicester(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """Red Leicester: a russet block that shows its left end, close and flaky."""
    front, top, end = _block(100, 116, 264, 218, -64, 54)
    rng = random.Random(2)
    flakes = []
    for v in (0.1, 0.2, 0.31, 0.43, 0.53):
        (ax, ay), (bx, by), (cx, cy) = _on(front, rng.uniform(0.04, 0.3), v), _on(front, 0.5, v + 0.035), _on(front, rng.uniform(0.6, 0.95), v - 0.01)
        flakes.append(f"M{ax:.1f},{ay:.1f} Q{bx:.1f},{by:.1f} {cx:.1f},{cy:.1f}")
    return [*stage(336, 150), *_face(end, _shade(fill.base, 0.2), "fall"), *_face(top, _tint(fill.base, 0.28), "side"), *_face(front, paint, "side"),
            _line(" ".join(flakes), 1.8, ' stroke-opacity=".5"', _shade(fill.base, 0.35)), *_crumble(rng, front, 18, fill.base, 0.03), *_crumble(rng, end, 9, fill.base, 0.2),
            *_packed(front, top, label, trim)]  # fmt: skip


def applewood(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """Smoked applewood: a pale block under a coat of smoked paprika."""
    front, top, end = _block(36, 134, 250, 200, 78, 74)
    rng = random.Random(3)
    coat, inside = _mix(fill.base, "#8a3a14", 0.55), _mix(fill.base, "#fbe9b8", 0.62)
    (x0, y0), (x1, _), (_, y1), _ = front
    rind = f"M{x0},{y0} L{x1},{y0} L{x1},{y1} L{x0},{y1} Z M{x0 + 13},{y0 + 13} L{x0 + 13},{y1 - 13} L{x1 - 13},{y1 - 13} L{x1 - 13},{y0 + 13} Z"
    dust = []
    for face, n in ((top, 110), (end, 70)):
        for _ in range(n):
            x, y = _on(face, rng.uniform(0.03, 0.97), rng.uniform(0.04, 0.96))
            dust.append(f"M{x:.1f},{y:.1f} l2.4,0.6")
    return [*stage(336, 150), *_face(end, _shade(coat, 0.18), "fall"), *_face(top, coat, "side"), *_face(front, inside, "side"),
            f'<path d="{rind}" fill="{paint}"/>', _line(" ".join(dust), 2.4, ' stroke-opacity=".6"', _shade(coat, 0.45)),
            *_crumble(rng, front, 20, inside, 0.04), *_packed(front, top, label, trim)]  # fmt: skip


def vegan(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """The vegan block: smooth and even, with no crumble, stood on its end."""
    front, top, end = _block(60, 94, 218, 240, 66, 58)
    (x0, y0), (x1, _), (_, y1), _ = front
    pale = _tint(fill.base, 0.24)
    return [*stage(336, 130), *_face(end, _shade(fill.base, 0.12), "fall"), *_face(top, _tint(fill.base, 0.5), "side"), *_face(front, pale, "side"),
            _path(_quad((x0 + 10, y0 + 10), (x1 - 10, y0 + 10), (x1 - 10, y1 - 10), (x0 + 10, y1 - 10)), paint, 0, ' fill-opacity=".45"'),
            _dim(_quad((x0, y1 - 14), (x1, y1 - 14), (x1, y1), (x0, y1)), 0.08), *_packed(front, top, label, trim)]  # fmt: skip


#: The cut face of a wedge whose point is at the left, its top's far corner and its rind's end.
CUT: Face = ((32.0, 164.0), (316.0, 132.0), (316.0, 338.0), (32.0, 338.0))
FAR, HEEL = (258.0, 58.0), (368.0, 96.0)


def _wedge(color: str, rind: str) -> list[str]:
    """A wedge cut from a round: its top, its long cut face, and the rind that curves round its end."""
    top = f"M32,164 L{FAR[0]},{FAR[1]} Q338,58 {HEEL[0]},{HEEL[1]} Q350,120 316,132 Z"
    end = f"M316,132 Q350,120 {HEEL[0]},{HEEL[1]} L{HEEL[0]},300 Q350,326 316,338 Z"
    skin = f"M{FAR[0]},{FAR[1]} Q338,58 {HEEL[0]},{HEEL[1]} L{HEEL[0] - 10},{HEEL[1] + 6} Q330,70 {FAR[0] - 6},{FAR[1] + 8} Z"
    return [
        _path(end, rind, 2.4), over(end, "fall"),
        _path(top, _tint(color, 0.3), 2.4), over(top, "side"),
        _path(skin, rind, 0),
        *_face(CUT, color, "side"),
    ]  # fmt: skip


#: The top of a wedge as a face, for the light on its film.
LID: Face = ((120.0, 124.0), (258.0, 58.0), (330.0, 118.0), (100.0, 152.0))


def stilton(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """Blue Stilton: a cream wedge run through with blue-green veins, in a brown crust."""
    rng = random.Random(5)
    veins, pits = [], []
    for u, v in scatter(rng, 34, (0.05, 0.06, 0.94, 0.95), 0.1):
        x, y = _on(CUT, u, v)
        a = rng.uniform(-0.9, 0.9)
        dx, dy = 15 * (1 + rng.random()), 15 * a
        veins.append(f"M{max(38.0, x - dx):.1f},{max(168.0, y - dy):.1f} Q{x + rng.uniform(-8, 8):.1f},{y + rng.uniform(-9, 9):.1f} {min(310.0, x + dx):.1f},{min(332.0, y + dy):.1f}")
        pits.append(pebble(rng, min(300.0, max(44.0, x)), min(326.0, max(174.0, y)), rng.uniform(3, 8), rng.uniform(2, 4.5), rng.uniform(-40, 40), 0.3))
    lid = "M96,140 Q140,122 170,128 M150,110 Q196,96 232,108 M214,128 Q262,104 306,116 M238,80 Q270,72 300,84"
    return [
        *stage(340, 154), *_wedge(paint, "#a8804e"),
        _line(" ".join(veins), 3.4, ' stroke-opacity=".6"', "#5d7f92"),
        _line(lid, 3.4, ' stroke-opacity=".6"', "#5d7f92"),
        *(_path(d, "#34566e", 0, ' fill-opacity=".85"') for d in pits),
        *_crumble(rng, CUT, 16, fill.base),
        *_packed(CUT, LID, label, trim),
    ]  # fmt: skip


def wensleydale(paint: str, fill: Fill, label: str | None, trim: str = BLACK) -> list[str]:
    """Wensleydale with cranberries: a white wedge, its point at the right, studded with fruit."""
    rng = random.Random(6)
    fruit = []
    spots = [(_on(CUT, u, v), 1.0) for u, v in scatter(rng, 26, (0.08, 0.1, 0.93, 0.93), 0.13)]
    spots += [((x, y), 0.8) for x, y in ((112, 134), (160, 122), (196, 100), (240, 112), (262, 80), (300, 104), (214, 128))]
    for (x, y), k in spots:
        d = pebble(rng, x, y, rng.uniform(8, 12) * k, rng.uniform(5.5, 8) * k, rng.uniform(-50, 50), 0.2)
        fruit += [_path(d, rng.choice(("#b3203a", "#8f1a30", "#c8344a")), 1.4, stroke="#5e1020"), over(d, "lump")]
    drawn = [*_wedge(paint, _shade(fill.base, 0.08)), *_crumble(rng, CUT, 26, fill.base), *fruit, *_wrap(CUT, LID)]
    mirrored: Face = ((84.0, 132.0), (368.0, 164.0), (368.0, 338.0), (84.0, 338.0))
    return [*stage(340, 154), f'<g transform="translate(400 0) scale(-1 1)">{"".join(drawn)}</g>', *_packed(mirrored, mirrored, label, trim)[5:]]


DRAWINGS = {
    "cheddar block": cheddar,
    "leicester block": leicester,
    "applewood block": applewood,
    "vegan block": vegan,
    "stilton wedge": stilton,
    "cranberry wedge": wensleydale,
}
