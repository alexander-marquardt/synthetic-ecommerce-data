"""Coffee, seasoning, baby food and a storage jar, each in the jar it is sold in (gen#1196).

All are the ``jar`` shape of :mod:`kit`, and :mod:`jar_goods_looks` picks the look named here from a
product's type and title. The record's color is what the jar holds, seen through the glass; a
storage jar is sold empty, so its color is the glass's.

===============  ===========================================  ===============================
look             the jar and its closure                      what it holds
===============  ===========================================  ===============================
instant coffee   a waisted glass jar, a ribbed plastic lid    freeze-dried granules
ground coffee    a straight glass jar, a rolled metal lid     fine grounds; hazelnuts are
                                                              printed on a hazelnut one
rub shaker       a shaker with a flip-top sifter              a coarse rub, a steak on it
peppercorns      a spice jar under a dark lid                 whole peppercorns
fried onions     a clear tapered tub under a snap lid         crisp onion rings
baby food ...    a squat jar, a twist lid with its button     a purée, its fruit printed
storage jar      a glass jar with a clip lid and its seal     nothing
===============  ===========================================  ===============================
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
import random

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
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_dry_jar_parts import (
    CLEAR,
    LIGHTS,
    box,
    chunk,
    disc,
    dot,
    filled,
    glazed,
    grain,
    grained,
    lit,
    screw_lid,
    shell,
    shines,
    wrapped,
)

CREAM = "#f3e8d2"
STEEL = "#c3c8cc"
#: The brown of coffee whose record gives its pack's color instead.
ROAST = "#5a3a26"

_chunk, _fine, _speck, _corn = chunk(4.6), dot(1.1), chunk(2.6), dot(6.4)


def _is_roast(color: str) -> bool:
    """Whether ``color`` is a coffee's brown and not the color of a pack."""
    return int(color[1:3], 16) < 0xB0


def _cup(cx: float, cy: float, ink: str) -> list[str]:
    """A printed cup of coffee with its steam."""
    return [
        _path(f"M{cx + 20:g},{cy - 2:g} Q{cx + 38:g},{cy - 4:g} {cx + 34:g},{cy + 8:g} Q{cx + 30:g},{cy + 16:g} {cx + 16:g},{cy + 14:g}", "none", 3.4, stroke=ink),
        _path(f"M{cx - 24:g},{cy - 6:g} L{cx + 24:g},{cy - 6:g} Q{cx + 22:g},{cy + 20:g} {cx + 8:g},{cy + 20:g} L{cx - 8:g},{cy + 20:g} Q{cx - 22:g},{cy + 20:g} {cx - 24:g},{cy - 6:g} Z", ink, 0, stroke="none"),
        _path(f"M{cx - 32:g},{cy + 25:g} L{cx + 32:g},{cy + 25:g}", "none", 3.4, stroke=ink),
        _path(" ".join(f"M{cx + dx:g},{cy - 12:g} q-5,-5 0,-10 t0,-10" for dx in (-10, 2, 14)), "none", 2.2, stroke=ink),
    ]  # fmt: skip


def _beans(cx: float, cy: float, bean: str) -> list[str]:
    """Three printed coffee beans."""
    out = []
    for dx, dy, turn in ((-30, 4, -28), (0, -5, 18), (30, 5, 40)):
        out.append(
            f'<g transform="translate({cx + dx:g} {cy + dy:g}) rotate({turn})">'
            f'<ellipse cx="0" cy="0" rx="18" ry="12" fill="{bean}" stroke="{_shade(bean, 0.5)}" stroke-width="1.4"/>'
            f'<path d="M-17,0 Q-6,-6 0,0 T17,0" fill="none" stroke="{_shade(bean, 0.6)}" stroke-width="2.4"/>'
            f'<path d="M-10,-6 Q-4,-9 3,-9" fill="none" stroke="#ffffff" stroke-width="2" stroke-opacity=".5"/></g>'
        )
    return out


def _hazelnuts(cx: float, cy: float) -> list[str]:
    """Two printed hazelnuts and a leaf."""
    out = [
        _path(f"M{cx + 18:g},{cy - 6:g} Q{cx + 34:g},{cy - 24:g} {cx + 58:g},{cy - 8:g} Q{cx + 42:g},{cy + 10:g} {cx + 18:g},{cy - 6:g} Z", "#7f9a52", 1.4),
        _line(f"M{cx + 20:g},{cy - 6:g} L{cx + 50:g},{cy - 8:g}", 1.2),
    ]  # fmt: skip
    for dx in (-26, 6):
        x = cx + dx
        out += [
            _path(f"M{x - 17:g},{cy - 2:g} Q{x - 15:g},{cy + 19:g} {x:g},{cy + 21:g} Q{x + 15:g},{cy + 19:g} {x + 17:g},{cy - 2:g} Z", "#b9763a", 1.4),
            _path(f"M{x - 18:g},{cy:g} Q{x - 16:g},{cy - 17:g} {x:g},{cy - 20:g} Q{x + 16:g},{cy - 17:g} {x + 18:g},{cy:g} Q{x:g},{cy + 7:g} {x - 18:g},{cy:g} Z", "#e2c08a", 1.4),
            _highlight(f"M{x - 9:g},{cy + 6:g} Q{x - 8:g},{cy + 13:g} {x - 3:g},{cy + 16:g}", 2.4, 0.6),
        ]  # fmt: skip
    return out


def instant_coffee(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A waisted glass jar of freeze-dried granules under a tall ribbed lid."""
    cx, half, foot = 200, 118, 356
    brown = fill.base if _is_roast(fill.base) else ROAST
    lid = _shade(brown, 0.45) if brown == fill.base else fill.base

    def side(half: float, y0: float, y1: float, r: float) -> str:
        """The body pinched for the hand, ``half`` wide at its shoulder and foot."""
        waist = half - 12
        return (
            f"M{cx - half + 22:g},{y0:g} L{cx + half - 22:g},{y0:g} Q{cx + half:g},{y0:g} {cx + half:g},{y0 + 24:g} "
            f"Q{cx + half:g},{y0 + 48:g} {cx + waist:g},{y0 + 74:g} L{cx + waist:g},{y1 - 74:g} "
            f"Q{cx + half:g},{y1 - 50:g} {cx + half:g},{y1 - r:g} Q{cx + half:g},{y1:g} {cx + half - r:g},{y1:g} "
            f"L{cx - half + r:g},{y1:g} Q{cx - half:g},{y1:g} {cx - half:g},{y1 - r:g} "
            f"Q{cx - half:g},{y1 - 50:g} {cx - waist:g},{y1 - 74:g} L{cx - waist:g},{y0 + 74:g} "
            f"Q{cx - half:g},{y0 + 48:g} {cx - half:g},{y0 + 24:g} Q{cx - half:g},{y0:g} {cx - half + 22:g},{y0:g} Z"
        )

    marks = ((_tint(brown, 0.3), _chunk), (_tint(brown, 0.14), _chunk), (_shade(brown, 0.42), _chunk), (_shade(brown, 0.2), _chunk))
    glass = side(half, 104, foot, 26)
    return [
        LIGHTS,
        _shadow(cx, 354, 122),
        _path(box(cx - 88, 92, 176, 22), CLEAR),
        _path(glass, CLEAR),
        *grained(side(half - 6, 116, foot - 11, 22), brown, grain(f"granule-{brown[1:]}", 64, 9, marks, 7)),
        *glazed(glass),
        *screw_lid(cx, 98, 44, 96, lid, ribs=21),
        *wrapped(cx, half - 12, 214, 82, label, 34, head=54, tone=_tint(brown, 0.78)),
        *_cup(cx, 200, _shade(brown, 0.25)),
        *shines(cx, half, 108, foot),
        _highlight(f"M{cx - 84},350 L{cx + 84},350", 3, 0.6),
    ]  # fmt: skip


def ground_coffee(paint: str, fill: Fill, label: str | None, nut: bool = False) -> list[str]:
    """A straight glass jar of fine grounds under a rolled metal lid, its kraft label printed with
    beans, or with hazelnuts for a hazelnut coffee."""
    cx, half, foot = 200, 116, 356
    marks = ((_tint(paint, 0.4), _fine), (_shade(paint, 0.5), _fine), (_tint(paint, 0.18), _fine), (_shade(paint, 0.3), _fine))
    glass = shell(cx, 100, half, 74, 88, 106, foot, 22)
    return [
        LIGHTS,
        _shadow(cx, 354, 120),
        _path(glass, CLEAR),
        *filled(cx, half - 6, 128, foot - 11, 16, paint, grain(f"grounds-{paint[1:]}", 48, 15, marks, 2)),
        *glazed(glass),
        *screw_lid(cx, 108, 46, 80, STEEL),
        *wrapped(cx, half, 218, 88, label, 34, head=50, tone="#cda878"),
        *(_hazelnuts(cx - 8, 204) if nut else _beans(cx, 204, _mix(paint, "#6a4528", 0.4))),
        *shines(cx, half, 104, foot),
        _highlight(f"M{cx - 90},350 L{cx + 90},350", 3, 0.6),
    ]  # fmt: skip


def _steak(cx: float, cy: float) -> list[str]:
    """A printed steak: its rim of fat, its bone and the marks of the grill."""
    rim = f"M{cx - 44:g},{cy + 2:g} Q{cx - 46:g},{cy - 20:g} {cx - 14:g},{cy - 20:g} Q{cx + 10:g},{cy - 20:g} {cx + 28:g},{cy - 13:g} Q{cx + 52:g},{cy - 6:g} {cx + 44:g},{cy + 9:g} Q{cx + 36:g},{cy + 22:g} {cx + 6:g},{cy + 18:g} Q{cx - 40:g},{cy + 24:g} {cx - 44:g},{cy + 2:g} Z"
    return [
        _path(rim, "#f1d9c0", LW_DETAIL),
        f'<g transform="translate({cx * 0.18:g} {cy * 0.18:g}) scale(.82)">{_path(rim, "#a8432f", 1.4)}</g>',
        _line(" ".join(f"M{cx + dx:g},{cy + 11:g} l12,-22" for dx in (-30, -12, 6, 22)), 3, ' stroke-opacity=".6"', "#5c2016"),
    ]


def rub_shaker(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A shaker of coarse steak rub: a flip-top sifter cap over a glass body."""
    cx, half, foot, cap = 200, 108, 356, "#262a2f"
    marks = (
        (_shade(paint, 0.6), _speck), (_tint(paint, 0.35), _speck), ("#a63a22", _speck),
        ("#f1e6d4", _fine), (_shade(paint, 0.3), _speck), ("#c98a3c", _speck),
    )  # fmt: skip
    glass = shell(cx, 92, half, 88, 100, 116, foot, 20)
    flap = f"M{cx - 88},56 Q{cx - 86},32 {cx - 66},31 L{cx + 66},31 Q{cx + 86},32 {cx + 88},56 Z"
    return [
        LIGHTS,
        _shadow(cx, 354, 112),
        _path(glass, CLEAR),
        *filled(cx, half - 6, 134, foot - 10, 14, paint, grain(f"rub-{paint[1:]}", 56, 12, marks, 4)),
        *glazed(glass),
        *lit(box(cx - 96, 56, 192, 40, 5), cap),
        *lit(flap, _tint(cap, 0.12)),
        _path(box(cx - 24, 47, 48, 12, 4), _tint(cap, 0.3), LW_DETAIL),
        _path(" ".join(f"M{cx + dx},66 L{cx + dx},90" for dx in range(-84, 85, 12)), "none", 1.4, ' stroke-opacity=".6"', "#000000"),
        _highlight(f"M{cx - 72},40 L{cx - 10},40", 3.4, 0.45),
        *wrapped(cx, half, 216, 92, label, 34, head=52, tone="#2d2320"),
        *_steak(cx, 202),
        *shines(cx, half, 112, foot),
    ]  # fmt: skip


def peppercorns(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A spice jar of whole peppercorns under a dark lid, a sprig of pepper on its tag."""
    cx, half, foot = 200, 112, 356
    glass = shell(cx, 90, half, 82, 100, 130, foot, 30)
    rows = []
    rng = random.Random("peppercorns")
    crease = 'fill="none" stroke="#b7a591" stroke-opacity=".7"'
    for row in range(17):
        y = 344 - row * 13
        for k in range(17):
            x = cx - 104 + k * 13 + (row % 2) * 6.5 + rng.random() * 3
            if abs(x - cx) > half - 14 or (y > 330 and abs(x - cx) > half - 26):
                continue
            skin = _mix(paint, rng.choice(("#5a3d28", "#000000", "#6b5a4a", "#3a2a22")), 0.45)
            r = 6.6 + rng.random() * 1.4
            rows.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{skin}" />'
                f'<path d="M{x - 3:.1f},{y - 2:.1f} q2,-3 5,-2 M{x - 2:.1f},{y + 3:.1f} q3,1 5,-1" {crease}/>'
            )
    tag = "#f0e4c8"
    stem = [_path(f"M{cx - 44},226 Q{cx - 4},214 {cx + 42},244", "none", 3, stroke="#5d7440")]
    for dx, dy, turn in ((-34, 222, -150), (-6, 218, -70), (22, 226, -40)):
        stem.append(f'<path transform="translate({cx + dx} {dy}) rotate({turn})" d="M0,0 Q18,-15 40,0 Q18,15 0,0 Z" fill="#7a9a58" stroke="#42542c" stroke-width="1.2"/>')
    for k in range(9):
        x, y = cx - 14 + (k % 2) * 11 + k * 1.2, 240 + k * 6
        stem.append(f'<circle cx="{x:.1f}" cy="{y}" r="6.4" fill="{"#a63a2a" if k % 3 == 0 else "#33302c"}" stroke="{INK}" stroke-width="1"/><circle cx="{x - 2:.1f}" cy="{y - 2}" r="1.7" fill="#ffffff" fill-opacity=".7"/>')
    paper = box(cx - 66, 196, 132, 116, 10)
    return [
        LIGHTS,
        _shadow(cx, 354, 114),
        _path(glass, CLEAR),
        _path(shell(cx, half - 20, half - 6, 128, 128, 142, foot - 9, 24), paint, 1),
        f'<g stroke="#120e0c" stroke-width="1">{"".join(rows)}</g>',
        *glazed(glass),
        *screw_lid(cx, 98, 44, 90, fill.accent, ribs=17),
        *lit(paper, tag, "jar-flat", LW_DETAIL),
        *stem,
        *shines(cx, half, 116, foot),
    ]  # fmt: skip


def fried_onions(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A clear tapered tub of crisp fried onions under a snap lid, an onion on its label."""
    cx, foot = 200, 356
    tub = f"M{cx - 134},104 L{cx + 134},104 L{cx + 112},340 Q{cx + 110},{foot} {cx + 94},{foot} L{cx - 94},{foot} Q{cx - 110},{foot} {cx - 112},340 Z"
    held = f"M{cx - 126},124 L{cx + 126},124 L{cx + 106},336 Q{cx + 104},348 {cx + 92},348 L{cx - 92},348 Q{cx - 104},348 {cx - 106},336 Z"
    rng, crisps, crust = random.Random("onions"), [], _mix(paint, "#5a2a0a", 0.75)
    for row in range(13):
        y = 336 - row * 17
        reach = 92 + row * 1.6
        for k in range(10):
            x = cx - reach + (k + 0.5 * (row % 2)) * 2 * reach / 9.6
            if abs(x - cx) > reach:
                continue
            tone = rng.choice((_tint(paint, 0.3), paint, _mix(paint, "#a8560f", 0.4), _mix(paint, "#8a4210", 0.65)))
            size, turn = 11 + rng.random() * 5, rng.randrange(360)
            crisps.append(
                f'<g transform="translate({x:.0f} {y}) rotate({turn})"><path d="M{-size:.1f},2 Q{-size * 0.6:.1f},{-size:.1f} {size * 0.3:.1f},{-size * 0.7:.1f} Q{size:.1f},{-size * 0.4:.1f} {size:.1f},{size * 0.4:.1f} Q{size * 0.5:.1f},{-size * 0.1:.1f} 0,{-size * 0.1:.1f} Q{-size * 0.6:.1f},0 {-size:.1f},2 Z" '
                f'fill="{tone}" stroke="{crust}" stroke-width="1"/></g>'
            )
    onion = [
        _path(f"M{cx},204 Q{cx - 8},222 {cx - 34},232 Q{cx - 52},246 {cx - 44},268 Q{cx - 32},290 {cx},292 Q{cx + 32},290 {cx + 44},268 Q{cx + 52},246 {cx + 34},232 Q{cx + 8},222 {cx},204 Z", "#c98638", LW_DETAIL),
        _line(f"M{cx},208 Q{cx - 34},244 {cx - 16},290 M{cx},208 Q{cx + 34},244 {cx + 16},290 M{cx},208 L{cx},291", 1.4, stroke="#7d4a16"),
        _line(f"M{cx - 9},293 l-4,8 M{cx},293 l0,9 M{cx + 9},293 l4,8", 1.6, stroke="#7d4a16"),
        _highlight(f"M{cx - 34},262 Q{cx - 38},248 {cx - 24},238", 4, 0.65),
    ]  # fmt: skip
    return [
        LIGHTS,
        _shadow(cx, 354, 120),
        _path(tub, CLEAR),
        _path(held, _mix(paint, "#7a3c10", 0.7), 1),
        *crisps,
        *glazed(tub),
        *lit(f"M{cx - 72},186 L{cx + 72},186 L{cx + 68},316 L{cx - 68},316 Z", "#f6efe0", "jar-flat", LW_DETAIL),
        *onion,
        *lit(box(cx - 142, 74, 284, 34, 8), fill.accent),
        disc(cx, 74, 138, 15, _tint(fill.accent, 0.2), 3),
        disc(cx, 73, 118, 11, _tint(fill.accent, 0.08), 1),
        _highlight(f"M{cx - 98},69 Q{cx - 60},63 {cx - 6},62", 3, 0.45),
        _highlight(f"M{cx - 122},132 L{cx - 106},318", 6, 0.6),
    ]  # fmt: skip


def _banana_mango(cx: float, cy: float) -> list[str]:
    return [
        _path(f"M{cx + 8:g},{cy + 12:g} Q{cx + 4:g},{cy - 20:g} {cx + 32:g},{cy - 22:g} Q{cx + 58:g},{cy - 18:g} {cx + 50:g},{cy + 6:g} Q{cx + 38:g},{cy + 26:g} {cx + 8:g},{cy + 12:g} Z", "#ee9a3a", LW_DETAIL),
        f'<ellipse cx="{cx + 38:g}" cy="{cy - 4:g}" rx="12" ry="14" fill="#d9542e" fill-opacity=".45"/>',
        _path(f"M{cx - 54:g},{cy - 22:g} Q{cx - 44:g},{cy + 8:g} {cx + 2:g},{cy + 6:g} L{cx + 8:g},{cy + 13:g} Q{cx - 8:g},{cy + 30:g} {cx - 32:g},{cy + 24:g} Q{cx - 60:g},{cy + 14:g} {cx - 60:g},{cy - 20:g} Z", "#f7d63e", LW_DETAIL),
        _line(f"M{cx - 56:g},{cy - 12:g} Q{cx - 44:g},{cy + 18:g} {cx + 4:g},{cy + 11:g}", 1.2, stroke="#a8801a"),
        _highlight(f"M{cx + 16:g},{cy - 6:g} Q{cx + 20:g},{cy - 15:g} {cx + 29:g},{cy - 16:g}", 3, 0.7),
    ]  # fmt: skip


def _potato_carrot(cx: float, cy: float) -> list[str]:
    return [
        _path(f"M{cx - 58:g},{cy + 6:g} Q{cx - 46:g},{cy - 20:g} {cx - 18:g},{cy - 18:g} Q{cx + 10:g},{cy - 10:g} {cx + 8:g},{cy + 4:g} Q{cx - 8:g},{cy + 24:g} {cx - 34:g},{cy + 20:g} Q{cx - 54:g},{cy + 18:g} {cx - 58:g},{cy + 6:g} Z", "#b0553c", LW_DETAIL),
        _line(f"M{cx - 42:g},{cy - 2:g} l8,2 M{cx - 24:g},{cy + 8:g} l8,1 M{cx - 20:g},{cy - 8:g} l7,2", 1.4, stroke="#6d2c1c"),
        _path(f"M{cx + 36:g},{cy - 14:g} q-4,-14 4,-16 q2,8 0,14 q8,-14 16,-8 q-4,10 -14,13 Z", "#6f9a45", 1.4),
        _path(f"M{cx + 30:g},{cy - 14:g} Q{cx + 42:g},{cy - 20:g} {cx + 50:g},{cy - 8:g} Q{cx + 30:g},{cy + 18:g} {cx - 2:g},{cy + 26:g} Q{cx + 8:g},{cy + 2:g} {cx + 30:g},{cy - 14:g} Z", "#f08a2c", LW_DETAIL),
        _line(f"M{cx + 28:g},{cy - 8:g} l8,8 M{cx + 18:g},{cy + 4:g} l6,6", 1.4, stroke="#a8541a"),
    ]  # fmt: skip


def _porridge(cx: float, cy: float) -> list[str]:
    return [
        _path(f"M{cx - 42:g},{cy - 4:g} L{cx + 42:g},{cy - 4:g} Q{cx + 38:g},{cy + 26:g} {cx + 14:g},{cy + 26:g} L{cx - 14:g},{cy + 26:g} Q{cx - 38:g},{cy + 26:g} {cx - 42:g},{cy - 4:g} Z", "#6fa3c4", LW_DETAIL),
        disc(cx, cy - 4, 42, 9, "#f7ead0"),
        _path(f"M{cx + 12:g},{cy - 6:g} L{cx + 46:g},{cy - 28:g}", "none", 6, stroke="#b98a52"),
        _highlight(f"M{cx - 32:g},{cy + 6:g} Q{cx - 28:g},{cy + 18:g} {cx - 18:g},{cy + 20:g}", 3, 0.6),
    ]  # fmt: skip


def _apple_pear(cx: float, cy: float) -> list[str]:
    return [
        _path(f"M{cx + 28:g},{cy - 26:g} Q{cx + 38:g},{cy - 24:g} {cx + 40:g},{cy - 8:g} Q{cx + 56:g},{cy + 4:g} {cx + 48:g},{cy + 18:g} Q{cx + 28:g},{cy + 32:g} {cx + 8:g},{cy + 18:g} Q{cx:g},{cy + 4:g} {cx + 16:g},{cy - 8:g} Q{cx + 18:g},{cy - 24:g} {cx + 28:g},{cy - 26:g} Z", "#c3cf55", LW_DETAIL),
        _path(f"M{cx - 28:g},{cy - 12:g} Q{cx - 52:g},{cy - 22:g} {cx - 54:g},{cy + 2:g} Q{cx - 50:g},{cy + 28:g} {cx - 28:g},{cy + 24:g} Q{cx - 6:g},{cy + 28:g} {cx - 2:g},{cy + 2:g} Q{cx - 4:g},{cy - 22:g} {cx - 28:g},{cy - 12:g} Z", "#cc4436", LW_DETAIL),
        _line(f"M{cx - 28:g},{cy - 10:g} q0,-10 6,-16 M{cx + 28:g},{cy - 25:g} q0,-6 5,-9", 2.6, stroke="#5b4028"),
        _highlight(f"M{cx - 46:g},{cy + 4:g} Q{cx - 46:g},{cy - 8:g} {cx - 38:g},{cy - 10:g} M{cx + 12:g},{cy + 8:g} Q{cx + 14:g},{cy - 1:g} {cx + 20:g},{cy - 4:g}", 3, 0.65),
    ]  # fmt: skip


#: A baby food's look -> what is printed over its label.
FLAVORS = {
    "baby food, banana and mango": _banana_mango,
    "baby food, root vegetables": _potato_carrot,
    "baby food, porridge": _porridge,
    "baby food, apple and pear": _apple_pear,
}


def baby_food(look: str, paint: str, fill: Fill, label: str | None) -> list[str]:
    """A squat jar of purée under a twist lid, its safety button on top, its flavor printed over
    the label."""
    cx, half, foot = 200, 136, 354
    glass = shell(cx, 116, half, 96, 112, 142, foot, 34)
    lid = "#f7f4ec" if fill.accent == "#ffffff" else fill.accent
    return [
        LIGHTS,
        _shadow(cx, 352, 138),
        _path(glass, CLEAR),
        *filled(cx, half - 7, 142, foot - 11, 28, paint, top=_tint(paint, 0.35)),
        # the swirls the spoon leaves in the purée, against the glass
        _path(f"M{cx - 122},172 Q{cx - 60},150 {cx + 4},166 T{cx + 122},160 M{cx - 118},330 Q{cx - 40},312 {cx + 20},328 T{cx + 112},318", "none", 5, ' stroke-opacity=".35"', _shade(paint, 0.35)),
        _path(f"M{cx - 120},164 Q{cx - 60},142 {cx + 4},158 T{cx + 122},152", "none", 4, ' stroke-opacity=".6"', _tint(paint, 0.6)),
        *glazed(glass),
        *screw_lid(cx, 124, 58, 104, lid),
        # the button that pops up when the seal is broken
        disc(cx, 57, 34, 4.6, _tint(paint, 0.2), 1.2),
        *wrapped(cx, half, 238, 84, label, 40, head=60, tone=_tint(paint, 0.72)),
        *FLAVORS[look](cx, 218),
        *shines(cx, half, 122, foot),
    ]  # fmt: skip


def storage_jar(paint: str, fill: Fill, label: str | None) -> list[str]:
    """An empty clear glass jar with a clip lid: its glass stopper, its rubber seal and the wire
    bail that closes it."""
    cx, half, foot, seal = 200, 122, 356, "#d9763c"
    wire = fill.accent
    glass = shell(cx, 104, half, 98, 106, 134, foot, 30)
    inside = shell(cx, 96, half - 9, 104, 112, 140, foot - 16, 26)
    lid = f"M{cx - 112},84 Q{cx - 112},56 {cx - 84},50 Q{cx},36 {cx + 84},50 Q{cx + 112},56 {cx + 112},84 Z"
    # the wire runs from its hinge on the right over the lid to the lever that pulls it tight
    bail = f"M{cx + 106},111 L{cx + 130},108 L{cx + 127},72 Q{cx + 124},44 {cx + 88},42 Q{cx},26 {cx - 88},42 Q{cx - 124},44 {cx - 127},72 L{cx - 131},104"
    clip = f"M{cx - 106},111 L{cx - 131},104 L{cx - 134},146 Q{cx - 138},168 {cx - 146},176"
    return [
        LIGHTS,
        _shadow(cx, 354, 124),
        _path(glass, _shade(paint, 0.12)),
        _path(inside, paint, 1.2, stroke=_shade(paint, 0.45)),
        # the far side of the foot, and the thick glass under it
        f'<ellipse cx="{cx}" cy="322" rx="{half - 14}" ry="15" fill="{_tint(paint, 0.4)}" stroke="{_shade(paint, 0.4)}" stroke-width="1.4"/>',
        f'<ellipse cx="{cx}" cy="325" rx="{half - 34}" ry="8" fill="{_shade(paint, 0.12)}" fill-opacity=".8"/>',
        # a panel pressed into the glass, where a label goes
        _path(box(cx - 62, 182, 124, 88, 16), _tint(paint, 0.3), 1.6, stroke=_shade(paint, 0.4)),
        _highlight(f"M{cx - 52},260 L{cx - 52},200 Q{cx - 52},192 {cx - 42},192 L{cx + 30},192", 2.4, 0.9),
        *glazed(glass),
        *lit(box(cx - 116, 84, 232, 15, 6), seal, width=LW_DETAIL),
        *lit(lid, _tint(paint, 0.2)),
        f'<ellipse cx="{cx}" cy="58" rx="70" ry="9" fill="{_shade(paint, 0.1)}" stroke="{_shade(paint, 0.45)}" stroke-width="1.4"/>',
        _highlight(f"M{cx - 98},76 Q{cx - 96},62 {cx - 74},57", 5, 0.85),
        # the band under the lip that holds the wires, the hinge behind and the clip in front
        *lit(box(cx - 108, 106, 216, 9, 3), wire, width=1.2),
        _path(bail, "none", 7),
        _path(bail, "none", 3.6, stroke=_tint(wire, 0.35)),
        _path(clip, "none", 8),
        _path(clip, "none", 4.4, stroke=_tint(wire, 0.35)),
        *shines(cx, half, 128, foot),
        _highlight(f"M{cx - 84},349 L{cx + 84},349", 4, 0.8),
        _highlight(f"M{cx + 66},300 Q{cx + 96},286 {cx + 98},250", 4, 0.6),
    ]  # fmt: skip


DRAWINGS = {
    "instant coffee": instant_coffee,
    "ground coffee": ground_coffee,
    "hazelnut coffee": functools.partial(ground_coffee, nut=True),
    "rub shaker": rub_shaker,
    "peppercorns": peppercorns,
    "fried onions": fried_onions,
    "storage jar": storage_jar,
    **{look: functools.partial(baby_food, look) for look in FLAVORS},
}
