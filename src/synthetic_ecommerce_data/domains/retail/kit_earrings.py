"""The stud and hoop earrings of :mod:`kit_more`, drawn close up as a pair (gen#1192).

A stud is its stone in a claw setting of the record's metal, or a domed disc of mottled resin; each
lies with its post and its butterfly back in sight. A hoop has a hinged post and, where the record
names a stone, a faceted drop hung from it. They are lit from the upper left, like the earrings of
:mod:`kit_jewellery`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from itertools import pairwise

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit, _quad
from synthetic_ecommerce_data.domains.retail.kit_textured import _light

STEEL = "#cfd5da"
#: A clear cut stone, cubic zirconia, when the record names no other color.
CLEAR = "#e9f2f8"
#: What a resin's mottles run to, from the record's color: a burnt brown and a pale honey.
RESIN_DARK, RESIN_PALE = "#3a1c0a", "#f3cf8e"
KINDS = ("stud", "hoop")

Point = tuple[float, float]


def _at(cx: float, cy: float, r: float, degrees: float) -> Point:
    a = math.radians(degrees)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def _round_light(gid: str, lit: float, dark: float) -> str:
    """The gradient ``gid`` of a round, polished face."""
    return (
        f'<radialGradient id="{gid}" cx=".34" cy=".28" r=".8">'
        f'<stop offset="0" stop-color="#ffffff" stop-opacity="{lit:g}"/>'
        '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset=".6" stop-color="#000000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></radialGradient>'
    )


def _disc(cx: float, cy: float, r: float, paint: str, gid: str, width: float = LW_DETAIL) -> str:
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{paint}" stroke="{INK}" stroke-width="{width:g}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{gid})"/>'
    )


def _post(cx: float, cy: float, r: float, turn: float, metal: str) -> str:
    """The post that runs out from behind a stud's face, through the scrolls of its butterfly back."""
    scroll = "M{0},0 C{0},-34 {1},-36 {1},-12 C{1},-2 {2},-2 {2},-10"
    back = []
    for side in (1, -1):
        d = scroll.format(r + 30, r + 56, r + 44)
        if side < 0:
            d = d.replace(",-", ",").replace(",0 C", ",0 C")
        back += [_line(d, 13, "", INK), _line(d, 9.5, "", metal), _highlight(d, 2.4, 0.65, ' transform="translate(-1 -2)"')]
    rod = f"M{r - 14:g},0 L{r + 66:g},0"
    return (
        f'<g class="post" transform="translate({cx:g} {cy:g}) rotate({turn:g})">'
        + "".join(back)
        + _line(rod, 11, "", INK) + _line(rod, 8, "", metal) + _highlight(rod, 2.2, 0.7, ' transform="translate(0 -2)"')
        + "</g>"
    )  # fmt: skip


def _brilliant(cx: float, cy: float, r: float, gem: str) -> list[str]:
    """A round brilliant seen from above: its table, and the ring of stars, kites and girdle facets
    round it, each at its own angle to the light."""
    tones = (_tint(gem, 0.85), _tint(gem, 0.5), gem, _shade(gem, 0.1), _shade(gem, 0.2), _shade(gem, 0.32))
    edge = _shade(gem, 0.5)
    table = [_at(cx, cy, 0.5 * r, 22.5 + 45 * i) for i in range(8)]
    kite = [_at(cx, cy, 0.76 * r, 45 * (i + 1)) for i in range(8)]
    rim = [_at(cx, cy, r, 22.5 * (i + 1)) for i in range(16)]
    out = [f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{gem}"/>']

    def facet(pts: list[Point], tone: int) -> None:
        """One facet, a step brighter on the side toward the light and darker on the far one."""
        x, y = (sum(p[k] for p in pts) / len(pts) for k in (0, 1))
        away = round((x - cx + y - cy) / r)
        out.append(_path(_quad(*pts), tones[min(5, max(0, tone + away))], 0.9, ' class="facet"', edge))

    for i in range(8):
        facet([table[i], table[(i + 1) % 8], kite[i]], 1 + i % 2)
        facet([kite[i], rim[(2 * i) % 16], rim[(2 * i + 1) % 16]], 3)
        facet([kite[i], rim[(2 * i + 1) % 16], rim[(2 * i + 2) % 16]], 1)
        facet([table[(i + 1) % 8], kite[i], rim[(2 * i + 2) % 16], kite[(i + 1) % 8]], 2 + i % 2)
    # the pavilion's points, seen through the table
    inner = [_at(cx, cy, 0.22 * r, 45 * i) for i in range(8)]
    for i in range(8):
        facet([table[i], table[(i + 1) % 8], inner[(i + 1) % 8]], 4 * (i % 2))
        facet([table[i], inner[i], inner[(i + 1) % 8]], 3 - 3 * (i % 2))
        facet([(cx, cy), inner[i], inner[(i + 1) % 8]], 1 + 2 * (i % 2))
    x, y = _at(cx, cy, 0.6 * r, 232)
    k = 0.2 * r
    return [*out, _lit(f"M{x:.1f},{y - k:.1f} L{x + 0.16 * k:.1f},{y - 0.16 * k:.1f} L{x + k:.1f},{y:.1f} L{x + 0.16 * k:.1f},{y + 0.16 * k:.1f} L{x:.1f},{y + k:.1f} L{x - 0.16 * k:.1f},{y + 0.16 * k:.1f} L{x - k:.1f},{y:.1f} L{x - 0.16 * k:.1f},{y - 0.16 * k:.1f} Z", 0.95)]


def _set_stud(cx: float, cy: float, r: float, paint: str, fill: Fill, gem: str) -> list[str]:
    """A stone held by four claws in a round setting of the record's metal."""
    out = [
        _disc(cx, cy, r, paint, "stud-metal", 2.6),
        f'<circle cx="{cx:g}" cy="{cy:g}" r="{0.86 * r:.1f}" fill="none" stroke="{_shade(fill.base, 0.4)}" stroke-width="2"/>',
        *_brilliant(cx, cy, 0.82 * r, gem),
        f'<circle cx="{cx:g}" cy="{cy:g}" r="{0.82 * r:.1f}" fill="none" stroke="{_shade(fill.base, 0.55)}" stroke-width="1.8"/>',
    ]
    for turn in (45, 135, 225, 315):
        out.append(
            f'<g class="claw" transform="translate({cx:g} {cy:g}) rotate({turn})">'
            + _path(f"M{r + 3:.1f},-13 L{0.76 * r:.1f},-9 Q{0.64 * r:.1f},0 {0.76 * r:.1f},9 L{r + 3:.1f},13 Q{r + 7:.1f},0 {r + 3:.1f},-13 Z", paint, 1.8)
            + _dim(f"M{r + 3:.1f},{3 if turn in (45, 315) else -13} L{0.76 * r:.1f},{2 if turn in (45, 315) else -9} L{0.76 * r:.1f},{9 if turn in (45, 315) else -2} L{r + 3:.1f},{13 if turn in (45, 315) else -3} Z", 0.24)
            + _highlight(f"M{0.78 * r:.1f},0 L{0.94 * r:.1f},0", 3, 0.8)
            + "</g>"
        )
    return out


#: The mottles of a resin disc: (across, down, width, turn), in shares of its radius.
_MOTTLES = (
    (-0.5, -0.5, 0.3, -42), (0.02, -0.66, 0.24, -20), (0.36, -0.36, 0.3, -48), (-0.2, -0.12, 0.34, -30), (0.3, 0.02, 0.22, -55), (0.6, 0.12, 0.24, -62),
    (-0.66, 0.1, 0.22, -50), (-0.34, 0.42, 0.34, -24), (0.16, 0.42, 0.3, -44), (0.46, 0.56, 0.22, -38), (-0.04, 0.76, 0.18, -12), (0.12, -0.3, 0.2, -36),
)  # fmt: skip


def _resin_stud(cx: float, cy: float, r: float, paint: str, fill: Fill) -> list[str]:
    """A domed disc of resin in the record's color, dark and light mottles clouding into it."""
    dark, pale = _mix(fill.base, RESIN_DARK, 0.68), _mix(fill.base, RESIN_PALE, 0.55)
    clouds = []
    for i, (u, v, w, turn) in enumerate(_MOTTLES):
        k = w * r
        d = f"M{-k:.1f},{0.1 * k:.1f} Q{-0.9 * k:.1f},{-0.7 * k:.1f} {-0.2 * k:.1f},{-0.5 * k:.1f} Q{0.3 * k:.1f},{-0.9 * k:.1f} {0.8 * k:.1f},{-0.4 * k:.1f} Q{1.2 * k:.1f},{0.1 * k:.1f} {0.6 * k:.1f},{0.4 * k:.1f} Q{0.1 * k:.1f},{0.3 * k:.1f} {-0.3 * k:.1f},{0.6 * k:.1f} Q{-0.9 * k:.1f},{0.7 * k:.1f} {-k:.1f},{0.1 * k:.1f} Z"
        place = f"translate({cx + u * r:.1f} {cy + v * r:.1f})"
        color = pale if i % 3 == 2 else dark
        clouds += [  # a soft edge, then the darker middle
            f'<path class="mottle" transform="{place} rotate({turn}) scale(1.35 .62)" d="{d}" fill="{color}" fill-opacity=".34"/>',
            f'<path transform="{place} rotate({turn}) scale(1 .4)" d="{d}" fill="{color}" fill-opacity=".55"/>',
        ]
    return [
        _disc(cx, cy + 5, r, _shade(fill.base, 0.4), "stud-metal", 2.6),
        f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{paint}" stroke="{INK}" stroke-width="2"/>',
        *clouds,
        f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="url(#stud-resin)"/>',
        _highlight(f"M{cx - 0.72 * r:.1f},{cy - 0.1 * r:.1f} Q{cx - 0.68 * r:.1f},{cy - 0.6 * r:.1f} {cx - 0.16 * r:.1f},{cy - 0.72 * r:.1f}", 0.13 * r, 0.75),
        _highlight(f"M{cx + 0.3 * r:.1f},{cy + 0.8 * r:.1f} Q{cx + 0.66 * r:.1f},{cy + 0.62 * r:.1f} {cx + 0.8 * r:.1f},{cy + 0.26 * r:.1f}", 0.05 * r, 0.5),
    ]


def _hoop(cx: float, cy: float, r: float, tube: float, paint: str, fill: Fill) -> list[str]:
    """One round hoop of polished tube, open at the top where its post hooks into the catch."""
    ring = f"M{{0}},{cy:g} a{{1}},{{1}} 0 1,0 {{2}},0 a{{1}},{{1}} 0 1,0 -{{2}},0 Z"
    mid = r - tube / 2
    d = " ".join(ring.format(f"{cx - q:g}", f"{q:g}", f"{2 * q:g}") for q in (r, r - tube))

    def arc(q: float, a0: float, a1: float) -> str:
        (x0, y0), (x1, y1) = _at(cx, cy, q, a0), _at(cx, cy, q, a1)
        return f"M{x0:.1f},{y0:.1f} A{q:.1f},{q:.1f} 0 0 1 {x1:.1f},{y1:.1f}"

    def soft(q: float, a0: float, a1: float, w: float, color: str, opacity: float) -> str:
        return _line(arc(q, a0, a1), w, f' stroke-opacity="{opacity}"', color)

    return [
        _path(d, paint, 2.6, ' fill-rule="evenodd"'),
        soft(mid + 0.28 * tube, -20, 130, 0.38 * tube, _shade(fill.base, 0.6), 0.5),
        soft(mid - 0.3 * tube, 190, 300, 0.3 * tube, _shade(fill.base, 0.6), 0.45),
        soft(mid + 0.12 * tube, 165, 285, 0.24 * tube, "#ffffff", 0.85),
        soft(mid - 0.24 * tube, 20, 110, 0.16 * tube, "#ffffff", 0.7),
        # the hinge and the wire across the gap
        _path(f"M{cx - 20:g},{cy - r - 3:g} L{cx - 4:g},{cy - r - 3:g} L{cx - 4:g},{cy - r + tube + 3:g} L{cx - 20:g},{cy - r + tube + 2:g} Z", paint, 1.8),
        _line(f"M{cx - 10:g},{cy - r + 0.4 * tube:g} L{cx + 24:g},{cy - r + 0.62 * tube:g}", 7, "", INK),
        _line(f"M{cx - 10:g},{cy - r + 0.4 * tube:g} L{cx + 24:g},{cy - r + 0.62 * tube:g}", 4, "", _tint(fill.base, 0.45)),
    ]


def _drop(cx: float, top: float, half: float, high: float, stone: str, paint: str, fill: Fill) -> list[str]:
    """A pear-shaped faceted stone hung by its cap from a ring on the hoop."""
    y = top + 16

    def pear(k: float) -> list[Point]:
        """The pear's outline ``k`` of its full size, in 16 straight facets' corners."""
        pts = []
        for i in range(16):
            a = math.pi * 2 * i / 16
            u = (1 - math.cos(a)) / 2  # 0 at the point, 1 at the foot
            pts.append((cx + k * half * math.sin(a) * (0.42 + 0.68 * u), y + high * (0.58 + k * (u - 0.58))))
        return pts

    tones = (_tint(stone, 0.6), _shade(stone, 0.06), _tint(stone, 0.25), _shade(stone, 0.2), stone, _tint(stone, 0.45), _shade(stone, 0.13))
    edge = _shade(stone, 0.45)
    outer, mid, table = pear(1), pear(0.76), pear(0.46)
    out = [_path(_quad(*outer), stone, 2.4)]
    for i, ((a, b), (c, d)) in enumerate(zip(pairwise([*outer, outer[0]]), pairwise([*mid, mid[0]]), strict=True)):
        out.append(_path(_quad(a, b, d, c), tones[(5 * i) % 7], 0.9, ' class="facet"', edge))
    for i, ((a, b), (c, d)) in enumerate(zip(pairwise([*mid, mid[0]]), pairwise([*table, table[0]]), strict=True)):
        out.append(_path(_quad(a, b, d, c), tones[(3 * i + 2) % 7], 0.9, ' class="facet"', edge))
    whole = _quad(*outer)
    return [
        *out,
        _path(_quad(*table), _tint(stone, 0.35), 0.9, "", edge),
        f'<path d="{whole}" fill="url(#hoop-stone)"/>',
        _highlight(f"M{cx - 0.5 * half:.1f},{y + 0.66 * high:.1f} Q{cx - 0.44 * half:.1f},{y + 0.44 * high:.1f} {cx - 0.16 * half:.1f},{y + 0.3 * high:.1f}", 6, 0.85),
        _path(f"M{cx - 19:g},{y + 26:g} Q{cx - 15:g},{y - 4:g} {cx:g},{y - 6:g} Q{cx + 15:g},{y - 4:g} {cx + 19:g},{y + 26:g} L{cx + 7:g},{y + 20:g} L{cx:g},{y + 32:g} L{cx - 7:g},{y + 20:g} Z", paint, 1.8),
        _highlight(f"M{cx - 9:g},{y + 12:g} Q{cx - 7:g},{y + 2:g} {cx:g},{y:g}", 3, 0.8),
        f'<ellipse cx="{cx:g}" cy="{top:g}" rx="8" ry="14" fill="none" stroke="{INK}" stroke-width="7.5"/>',
        f'<ellipse cx="{cx:g}" cy="{top:g}" rx="8" ry="14" fill="none" stroke="{fill.base}" stroke-width="4.5"/>',
    ]


def earrings(
    paint: str, fill: Fill, label: str | None, kind: str = "stud", stone: str | None = None, material: str = "metal"
) -> list[str]:
    """A pair of earrings: ``stud`` (a stone in a claw setting, or a disc of mottled ``resin``) or
    ``hoop`` (with an optional faceted ``stone`` drop)."""
    if kind not in KINDS:
        raise ValueError(f"unknown earring kind {kind!r}; stud or hoop")
    if kind == "hoop":
        out = [_light("hoop-stone", 0.35, 0.28), _shadow(200, 360, 140)]
        for cx in (113.0, 287.0):
            if stone:
                out += [*_hoop(cx, 112, 82, 25, paint, fill), *_drop(cx, 190, 72, 156, stone, paint, fill)]
            else:
                out += _hoop(cx, 196, 84, 34, paint, fill)
    else:
        resin = material == "resin"
        metal = STEEL if resin else fill.base
        out = [_round_light("stud-metal", 0.55, 0.4), _round_light("stud-resin", 0.5, 0.5), _shadow(270, 362, 90)]
        for cx, cy, turn in ((130.0, 130.0, -38), (270.0, 260.0, 142)):
            out.append(_post(cx, cy, 98, turn, metal))
        for cx, cy in ((130.0, 130.0), (270.0, 260.0)):
            out += _resin_stud(cx, cy, 99, paint, fill) if resin else _set_stud(cx, cy, 97, paint, fill, stone or CLEAR)
    if label:
        out.append(_word(label, 200, 350, 150, 22))
    return out
