"""Beef steaks on a tray under film, each cut in its own outline (gen#1195): the strip of fat along
a sirloin, the eye of a ribeye, the bone of a T-bone, the long grain of a flank. A pack of two
shows two steaks on one tray (``count``, from :func:`pack_copies.pile_count`)."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
import random
from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_tray_parts import (
    BLACK,
    Point,
    at,
    curve,
    lump,
    over,
    packed,
)

FAT = "#f3dfc6"
BONE = "#ead9b8"


class Cut(NamedTuple):
    """One cut about (0, 0): its outline in ``fat``, the lean on it, its seams of fat (each a start,
    a bend and an end), where one steak lies (x, y, scale, turn) and where two do."""

    outline: list[Point]
    lean: list[list[Point]]
    seams: list[tuple[Point, Point, Point]]
    one: tuple[float, float, float, float]
    two: tuple[tuple[float, float, float, float], ...]
    bone: list[Point] = []
    grain: tuple[float, float, int] = (0, 0, 0)  # half-width, half-height, lines
    marbling: int = 10


#: Side by side, for a cut about as long as it is wide; one above the other, for a long one.
BESIDE = ((126, 164, 0.76, -78), (274, 164, 0.76, -78))
STACKED = ((200, 122, 0.96, -3), (194, 212, 0.96, 4))

CUTS = {
    "sirloin": Cut(
        [(-118, -22), (-96, -56), (-30, -66), (50, -62), (108, -44), (128, -6), (118, 34), (74, 54), (10, 58), (-60, 48), (-106, 24)],
        [[(-110, -8), (-92, -34), (-30, -44), (50, -42), (100, -26), (116, 0), (108, 30), (70, 48), (10, 52), (-58, 42), (-100, 18)]],
        [((-60, -30), (-20, -10), (10, -34)), ((40, 36), (56, 4), (96, 2))],
        (200, 158, 1.14, -4), BESIDE,
    ),
    "ribeye": Cut(
        [(-96, -30), (-66, -72), (-4, -84), (62, -74), (102, -34), (106, 20), (70, 64), (6, 78), (-60, 68), (-98, 24)],
        [[(-60, -26), (-34, -52), (6, -56), (40, -34), (46, 6), (22, 42), (-20, 46), (-54, 20)],
         [(26, -66), (62, -62), (92, -30), (96, 14), (68, 52), (44, 56), (58, 10), (50, -36)],
         [(-86, -18), (-72, -44), (-66, -10), (-56, 32), (-24, 58), (-56, 58), (-86, 22)]],
        [((-34, -10), (-10, 4), (6, -20)), ((-20, 26), (4, 12), (24, 18))],
        (196, 154, 1.12, 6), ((124, 156, 0.69, -10), (274, 156, 0.69, 12)), marbling=20,
    ),
    "rump": Cut(
        [(-124, 12), (-112, -34), (-60, -66), (10, -74), (80, -58), (118, -22), (112, 24), (66, 44), (20, 70), (-44, 74), (-102, 54)],
        [[(-116, 14), (-104, -24), (-56, -50), (10, -56), (74, -42), (106, -16), (102, 18), (62, 36), (18, 62), (-42, 66), (-96, 46)]],
        [((-20, -50), (-34, 0), (6, 56)), ((30, -44), (44, -10), (92, 2))],
        (202, 156, 1.12, 0), BESIDE,
    ),
    "fillet": Cut(
        [(-62, -28), (-34, -62), (14, -66), (56, -42), (68, 4), (48, 48), (4, 66), (-42, 52), (-66, 14)],
        [[(-58, -26), (-32, -57), (14, -61), (52, -38), (63, 4), (44, 44), (4, 61), (-40, 48), (-61, 13)]],
        [], (200, 154, 1.26, 0), ((126, 156, 1.02, -20), (274, 156, 1.02, 14)), marbling=5,
    ),
    "chuck": Cut(
        [(-120, -30), (-70, -62), (-10, -56), (40, -72), (100, -50), (122, 0), (96, 48), (40, 56), (-6, 72), (-70, 60), (-116, 28)],
        [[(-112, -24), (-70, -52), (-22, -46), (-30, -8), (-50, 44), (-72, 50), (-106, 24)],
         [(-8, -46), (40, -62), (94, -42), (112, 0), (82, 6), (30, -8), (-6, -14)],
         [(-14, -2), (24, 4), (84, 18), (90, 40), (38, 46), (-6, 62), (-34, 50)]],
        [((-90, 10), (-70, -14), (-56, -36)), ((20, -44), (54, -30), (88, -30)), ((-2, 44), (30, 24), (66, 32))],
        (200, 156, 1.14, 0), BESIDE, marbling=16,
    ),
    "t-bone": Cut(
        [(-106, -62), (-40, -76), (6, -70), (58, -78), (110, -46), (108, 6), (66, 46), (24, 82), (-14, 92), (-52, 58), (-98, 18), (-118, -26)],
        [[(-96, -44), (-46, -52), (-16, -44), (-14, 8), (-18, 66), (-50, 44), (-90, 10), (-104, -24)],
         [(18, -44), (58, -56), (96, -34), (94, 2), (58, 36), (22, 60), (14, 10)]],
        [((-70, -30), (-56, -4), (-40, 26)), ((44, -30), (56, -8), (40, 20))],
        (200, 152, 1.06, 0), ((124, 156, 0.61, -4), (274, 156, 0.61, 4)),
        bone=[(-84, -76), (-40, -80), (4, -74), (54, -82), (76, -70), (50, -58), (16, -52), (10, -20), (10, 40), (4, 78), (-6, 78), (-8, 40), (-8, -20), (-12, -50), (-44, -58), (-82, -60)],
    ),
    "flank": Cut(
        [(-134, -6), (-112, -40), (-50, -50), (30, -48), (98, -38), (134, -8), (122, 26), (60, 42), (-20, 46), (-92, 38)],
        [[(-130, -5), (-109, -36), (-50, -46), (30, -44), (95, -34), (129, -7), (118, 23), (59, 38), (-20, 42), (-90, 34)]],
        [], (200, 154, 1.08, -4), ((200, 118, 0.98, -3), (200, 206, 0.98, 2)), grain=(92, 27, 9), marbling=0,
    ),
    "skirt": Cut(
        [(-138, 2), (-118, -26), (-60, -34), (0, -24), (62, -36), (120, -28), (138, 0), (116, 26), (56, 24), (-4, 34), (-66, 26), (-118, 30)],
        [[(-132, 2), (-114, -20), (-60, -27), (0, -17), (62, -29), (116, -22), (130, 0), (112, 19), (56, 17), (-4, 27), (-66, 19), (-114, 23)]],
        [((-104, 14), (-50, 2), (20, 12))], (200, 152, 1.04, -12), ((200, 122, 0.98, -8), (200, 202, 0.98, -8)), grain=(0, 22, 15), marbling=0,
    ),
}  # fmt: skip


def _grain(cut: Cut, spot: tuple[float, float, float, float], color: str) -> list[str]:
    """The long muscle fibers of a flank, or the short ones across a skirt, cut to the lean."""
    wide, high, lines = cut.grain
    d = []
    for i in range(lines):
        t = i / (lines - 1) * 2 - 1
        if wide:
            run = [(-wide * (1.1 - 0.3 * t * t), t * high), (0, t * high - 5), (wide * (1.15 - 0.3 * t * t), t * high + 2)]
        else:
            run = [(t * 112 - 5, -high * 0.7), (t * 112 + 5, 0), (t * 112 - 3, high * 0.6)]
        (ax, ay), (bx, by), (cx, cy) = at(run, *spot)
        d.append(f"M{ax:.1f},{ay:.1f} Q{bx:.1f},{by:.1f} {cx:.1f},{cy:.1f}")
    fibers = " ".join(d)
    lit = _line(fibers, 1.4, ' stroke-opacity=".55"', _tint(color, 0.45))
    return [
        _line(fibers, 2.6, ' stroke-opacity=".6"', _shade(color, 0.36)),
        f'<g transform="translate(1.5 2)">{lit}</g>',
    ]


def _steak(name: str, color: str, spot: tuple[float, float, float, float]) -> str:
    """One steak of cut ``name`` at ``spot``."""
    cut = CUTS[name]
    whole = curve(at(cut.outline, *spot))
    out = [*lump(whole, FAT, 2, 7)]
    rng = random.Random(name)
    for lean in cut.lean:
        d = curve(at(lean, *spot))
        out += [_path(d, color, 1.2, stroke=_shade(color, 0.3)), over(d, "lump")]
        cx, cy = sum(x for x, _ in lean) / len(lean), sum(y for _, y in lean) / len(lean)
        flecks = []
        for _ in range(cut.marbling):  # each lies between the middle of the lean and a corner of it
            (ax, ay), t = rng.choice(lean), rng.uniform(0.1, 0.72)
            x, y = cx + (ax - cx) * t, cy + (ay - cy) * t
            run = [(x - rng.uniform(4, 11), y - 3), (x, y + rng.uniform(-5, 5)), (x + rng.uniform(4, 11), y + 2)]
            (px, py), (qx, qy), (rx, ry) = at(run, *spot)
            flecks.append(f"M{px:.1f},{py:.1f} Q{qx:.1f},{qy:.1f} {rx:.1f},{ry:.1f}")
        out += [_line(" ".join(flecks), 1.7, ' stroke-opacity=".7"', _mix(color, FAT, 0.8))] if flecks else []
    out += _grain(cut, spot, color) if cut.grain[2] else []
    for seam in cut.seams:
        (ax, ay), (bx, by), (cx, cy) = at(list(seam), *spot)
        out.append(_line(f"M{ax:.1f},{ay:.1f} Q{bx:.1f},{by:.1f} {cx:.1f},{cy:.1f}", 3, ' stroke-opacity=".85"', FAT))
    if cut.bone:
        d = curve(at(cut.bone, *spot))
        out += [_dim(d, 0.3), _path(d, BONE, 1.6, stroke=_shade(BONE, 0.45)), over(d, "side")]
    top = [min(cut.outline, key=lambda p: p[0] + p[1] * 2)]
    (gx, gy), = at([(top[0][0] * 0.8, top[0][1] * 0.72)], *spot)
    out.append(_highlight(f"M{gx - 12:.1f},{gy + 8:.1f} Q{gx + 2:.1f},{gy - 2:.1f} {gx + 24:.1f},{gy + 1:.1f}", 5, 0.45))
    return f'<g class="steak">{"".join(out)}</g>'


def steak(paint: str, fill: Fill, label: str | None, trim: str = BLACK, count: str = "1", *, cut: str) -> list[str]:
    """``count`` steaks of one ``cut`` on a black tray under film: one, or the two of a twin pack."""
    spots = (CUTS[cut].one,) if int(count) == 1 else CUTS[cut].two
    return packed(BLACK, "#1f2125", [_steak(cut, paint, spot) for spot in spots], label, trim)


DRAWINGS = {name: functools.partial(steak, cut=name) for name in CUTS}
