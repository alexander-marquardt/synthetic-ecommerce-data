"""The keyrings and the key clips of :mod:`kit_more`, each drawn as its own product (gen#1192).

A keyring is a charm or a leather fob on a split ring, shown in what its record sells it in: a
gift box (the brass fob, the pewter hare, the silver bee), or a gift card (the enamel fox, the
brass hedgehog). The two owls come in neither, so each is drawn alone. The charm is in the
record's color.

A key clip is the hardware that holds keys to a belt or a bag: a leather belt loop, a leather tab,
a brass trigger clip or a carabiner. It is long and thin, so it is drawn on the hanging card such a
clip is sold on; the record names no card.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail import wood_finish
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded
from synthetic_ecommerce_data.domains.retail.kit_watches import metal

STEEL = "#b9c0c7"
_LIGHT, _METAL = "key-light", "key-metal"
_STITCH = ' stroke-dasharray="5 4"'


def _circle(x: float, y: float, r: float, fill: str, width: float = 0, extra: str = "") -> str:
    edge = f' stroke="{INK}" stroke-width="{width:g}"' if width else ""
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}"{edge}{extra}/>'


def _annulus(x: float, y: float, r: float, wide: float) -> str:
    """A flat ring as an outline with a hole."""
    a, b = r + wide / 2, r - wide / 2
    return (
        f"M{x - a:g},{y:g} A{a:g},{a:g} 0 1 0 {x + a:g},{y:g} A{a:g},{a:g} 0 1 0 {x - a:g},{y:g} Z "
        f"M{x - b:g},{y:g} A{b:g},{b:g} 0 1 1 {x + b:g},{y:g} A{b:g},{b:g} 0 1 1 {x - b:g},{y:g} Z"
    )


def _metal(d: str, color: str, width: float = 2.4) -> list[str]:
    """A piece of polished metal."""
    return [_path(d, color, width, ' fill-rule="evenodd"'), f'<path d="{d}" fill="url(#{_METAL})" fill-rule="evenodd"/>']


def _split_ring(x: float, y: float, r: float, color: str) -> list[str]:
    """A split ring: two turns of wire, the end of the upper one seen."""
    a = math.radians(35)
    return [
        '<g class="split-ring">',
        _circle(x + 2, y + 4, r, "none", 0, ' stroke="#000000" stroke-opacity=".22" stroke-width="9"'),
        *_metal(_annulus(x, y, r, 11), color),
        _circle(x, y, r, "none", 0, f' stroke="{_shade(color, 0.5)}" stroke-width="1.3"'),
        _line(f"M{x + (r - 5) * math.sin(a):.1f},{y - (r - 5) * math.cos(a):.1f} L{x + (r + 5) * math.sin(a + 0.1):.1f},{y - (r + 5) * math.cos(a + 0.1):.1f}", 1.8),
        "</g>",
    ]


def _chain(y0: float, y1: float, color: str, x: float = 200) -> list[str]:
    """A short chain of oval links."""
    n = max(1, round((y1 - y0) / 15))
    step = (y1 - y0) / n
    out = []
    for i in range(n):
        y = y0 + (i + 0.5) * step
        rx = 7.5 if i % 2 == 0 else 3.5
        out += [
            f'<ellipse cx="{x:g}" cy="{y:.1f}" rx="{rx}" ry="{step * 0.68:.1f}" fill="none" stroke="{INK}" stroke-width="6.5"/>',
            f'<ellipse cx="{x:g}" cy="{y:.1f}" rx="{rx}" ry="{step * 0.68:.1f}" fill="none" stroke="{color}" stroke-width="3.8"/>',
        ]
    return out


def _cord(y0: float, y1: float, color: str) -> list[str]:
    """A doubled cotton cord, tied over the ring and threaded through the charm."""
    d = f"M193,{y0:g} Q186,{(y0 + y1) / 2:g} 196,{y1:g} M207,{y0:g} Q214,{(y0 + y1) / 2:g} 204,{y1:g}"
    return [_line(d, 8), _line(d, 5.4, ' class="cord"', color), _line(d, 1.4, ' stroke-dasharray="3 4" stroke-opacity=".6"', "#ffffff"), *_shaded(f"M188,{y0 - 2:g} Q200,{y0 - 9:g} 212,{y0 - 2:g} L212,{y0 + 11:g} Q200,{y0 + 17:g} 188,{y0 + 11:g} Z", color, _LIGHT, 2)]


# --------------------------------------------------------------------------
# Charms, each about the point (0, 0) and some 160 across
# --------------------------------------------------------------------------


def _eyes(x: float, y: float, r: float) -> list[str]:
    return [p for s in (-1, 1) for p in (_circle(s * x, y, r, "#1f2328"), _circle(s * x - r * 0.3, y - r * 0.35, r * 0.34, "#ffffff"))]


def fox(paint: str, fill: Fill) -> list[str]:
    """A fox's head in hard enamel: each color lies between raised metal lines."""
    line = "#cfa64a"
    face = "M-72,-78 L-34,-46 Q0,-58 34,-46 L72,-78 Q82,-28 72,4 Q48,58 0,84 Q-48,58 -72,4 Q-82,-28 -72,-78 Z"
    cheek = "M-73,0 Q-36,-6 -14,26 Q-10,52 0,62 L0,84 Q-48,58 -73,0 Z"
    ear = "M-64,-60 L-42,-40 Q-56,-30 -62,-14 Q-70,-36 -64,-60 Z"
    flip = _flip
    out = [_path(face, paint, 9), _path(face, paint, 5.5, "", line)]
    for d, color in ((cheek, "#fbf7ef"), (ear, _shade(fill.base, 0.55))):
        out += [_path(one, color, 3, "", line) for one in (d, flip(d))]
    return [
        *out,
        *_eyes(30, -6, 8),
        _path("M-13,60 Q0,52 13,60 Q10,76 0,80 Q-10,76 -13,60 Z", "#1f2328", 2, "", line),
        f'<path d="{face}" fill="url(#{_LIGHT})"/>',
        _highlight("M-60,-46 Q-70,-16 -60,8", 6, 0.6),
        _highlight("M-22,-42 Q0,-50 20,-43", 4, 0.5),
    ]


def _flip(d: str) -> str:
    """A path about (0, 0) turned over left to right."""
    out = []
    for word in d.split():
        if word == "Z":
            out.append(word)
            continue
        cmd = word[0] if word[0].isalpha() else ""
        x, y = word[len(cmd) :].split(",")
        out.append(f"{cmd}{-float(x):g},{y}")
    return " ".join(out)


def hare(paint: str, fill: Fill) -> list[str]:
    """A cast hare sitting up, its ears laid back, its fur chased into the metal."""
    body = "M-62,74 Q-76,26 -38,-4 Q-10,-24 6,-30 Q-2,-62 -22,-88 Q-24,-100 -12,-97 Q14,-82 26,-52 Q28,-82 20,-100 Q26,-110 36,-98 Q52,-70 48,-44 Q72,-34 76,-16 Q72,-4 52,0 Q50,26 42,42 Q46,58 62,68 Q64,78 54,80 L-52,80 Q-60,80 -62,74 Z"
    tail = "M-62,52 Q-82,46 -82,62 Q-80,78 -60,74 Z"
    cut = _shade(fill.base, 0.5)
    fur = " ".join(f"M{x},{y} q5,5 3,12" for x, y in ((-44, 14), (-30, 2), (-14, -6), (-26, 20), (-10, 12), (4, 2), (-44, 34), (20, -6), (18, 14), (28, 28), (-2, 28), (12, 34)))
    return [
        *_metal(tail, _tint(fill.base, 0.2)),
        *_metal(body, paint, 3),
        _line("M-48,76 Q-52,30 -12,30 Q20,34 16,66 Q14,76 2,78", 2.6, "", cut),
        _line("M30,44 Q26,64 32,76 M-12,-88 Q8,-66 16,-40 M28,-92 Q40,-68 38,-46", 2.2, "", cut),
        _line(fur, 1.8, ' stroke-opacity=".7"', cut),
        _circle(50, -26, 4.6, cut), _circle(48.6, -27.4, 1.4, "#ffffff"),
        _line("M72,-12 Q66,-10 62,-12", 1.8, "", cut),
        _highlight("M-56,40 Q-54,14 -28,0 M-14,-88 Q10,-68 18,-44", 4, 0.7),
    ]  # fmt: skip


def bee(paint: str, fill: Fill) -> list[str]:
    """A silver bee from above: veined wings, a furred back and a banded body."""
    cut = _shade(fill.base, 0.55)
    wing = "M-12,-18 Q-58,-66 -88,-40 Q-96,-10 -60,0 Q-30,4 -12,-6 Z"
    low = "M-12,-2 Q-52,2 -68,26 Q-62,46 -38,36 Q-18,24 -10,8 Z"
    body = "M0,-20 Q34,-10 32,30 Q26,68 0,88 Q-26,68 -32,30 Q-34,-10 0,-20 Z"
    out: list[str] = []
    for d in (low, _flip(low), wing, _flip(wing)):
        out += _metal(d, _tint(fill.base, 0.35), 2.6)
    veins = "M-14,-14 Q-52,-40 -82,-32 M-14,-10 Q-52,-18 -84,-20 M-44,-34 L-50,-14 M-64,-38 L-68,-16 M-14,2 Q-40,10 -60,28"
    out += [_line(veins, 1.7, ' stroke-opacity=".75"', cut), _line(_flip(veins), 1.7, ' stroke-opacity=".75"', cut)]
    bands = [f"M{-w},{y} Q0,{y + 12} {w},{y} L{w2},{y + 11} Q0,{y + 24} {-w2},{y + 11} Z" for y, w, w2 in ((8, 32, 33), (32, 32, 29), (54, 24, 17))]
    return [
        *out,
        *_metal(body, paint, 3),
        *(_path(b, cut, 1.4) for b in bands),
        *_metal("M0,-44 Q26,-40 26,-16 Q22,4 0,4 Q-22,4 -26,-16 Q-26,-40 0,-44 Z", fill.base, 2.8),
        _line(" ".join(f"M{x},{y} l2,7" for x, y in ((-14, -30), (-4, -34), (8, -31), (-18, -18), (-7, -21), (4, -20), (15, -19), (-11, -8), (1, -9), (11, -8))), 1.8, ' stroke-opacity=".7"', cut),
        *_metal("M-17,-50 Q-16,-70 0,-70 Q16,-70 17,-50 Q10,-40 0,-40 Q-10,-40 -17,-50 Z", fill.base, 2.6),
        _circle(-10, -55, 4.4, cut), _circle(10, -55, 4.4, cut),
        _line("M-6,-69 Q-12,-84 -24,-86 M6,-69 Q12,-84 24,-86", 3),
        _highlight("M-20,8 Q-24,36 -12,62 M-78,-38 Q-60,-50 -36,-38", 3.6, 0.85),
    ]  # fmt: skip


def hedgehog(paint: str, fill: Fill) -> list[str]:
    """A cast hedgehog, its spines in rows over its back."""
    cut = _shade(fill.base, 0.5)
    spikes = []
    for k in range(17):
        a = math.radians(-102 + k * 12)
        for da, r in ((-6, 74), (0, 88)):
            b = a + math.radians(da)
            spikes.append(f"{-12 + r * math.sin(b):.1f},{30 - r * math.cos(b) * 0.98:.1f}")
    back = "M" + " L".join(spikes) + " L66,58 L-76,58 Z"
    face = "M28,-18 Q58,-14 70,12 Q84,24 94,26 Q98,34 88,40 Q74,58 52,60 L24,60 Q10,20 28,-18 Z"
    rows = []
    for r in (26, 42, 58):
        for k in range(int(r / 4)):
            a = math.radians(-84 + k * 148 / (r / 4))
            x, y = -14 + r * math.sin(a), 32 - r * math.cos(a)
            rows.append(f"M{x:.1f},{y:.1f} l{9 * math.sin(a):.1f},{-9 * math.cos(a):.1f}")
    return [
        *_metal(back, paint, 3),
        _line(" ".join(rows), 3, ' stroke-opacity=".75"', cut),
        *_metal("M-52,56 Q-52,72 -36,72 L-26,72 Q-22,62 -28,56 Z M36,56 Q36,72 50,72 L60,72 Q62,62 58,56 Z", fill.base, 2.4),
        *_metal(face, _tint(fill.base, 0.3), 2.8),
        *_metal("M26,-14 Q18,-30 34,-32 Q46,-26 40,-12 Z", _tint(fill.base, 0.1), 2.2),
        _circle(60, 14, 5, cut), _circle(58.4, 12.4, 1.6, "#ffffff"),
        _circle(92, 29, 5.6, cut),
        _line("M84,42 Q74,48 66,44", 2, "", cut),
        _highlight("M-76,6 Q-66,-34 -28,-48", 5, 0.75),
    ]  # fmt: skip


#: A plump owl, in the outline of both its charms.
_OWL = "M-116,-104 Q-84,-90 -60,-92 Q0,-108 60,-92 Q84,-90 116,-104 Q112,-76 118,-44 Q138,14 120,62 Q92,112 0,116 Q-92,112 -120,62 Q-138,14 -118,-44 Q-112,-76 -116,-104 Z"
_OWL_WING = "M-119,-30 Q-82,-6 -76,42 Q-80,84 -104,86 Q-134,54 -126,0 Z"


def _owl_face(rim: str, eye: str, beak: str) -> list[str]:
    out = []
    for s in (-1, 1):
        out += [_circle(s * 44, -42, 41, rim, 2.6), _circle(s * 44, -42, 29, "#fbf7ef", 1.8), _circle(s * 42, -40, 17, eye), _circle(s * 42 - 6, -47, 5.5, "#ffffff")]
    return [*out, _path("M-14,-26 Q0,-36 14,-26 Q10,0 0,10 Q-10,0 -14,-26 Z", beak, 2.2)]


def wooden_owl(paint: str, fill: Fill) -> list[str]:
    """An owl cut from a thin board: the grain of the wood, its charred edge, its lines burned in."""
    dark = wood_finish._luma(fill.base) < 0.2
    burn = _tint(fill.base, 0.55) if dark else "#6b4526"
    edge = _shade(fill.base, 0.3) if dark else "#8a5f38"
    feathers = " ".join(f"M{x - 11},{y} Q{x},{y + 15} {x + 11},{y}" for row, y in enumerate((30, 50, 70, 90)) for x in range(-44 + 11 * (row % 2), 50, 22))
    wing = "M-112,-6 Q-96,14 -94,44 M-122,16 Q-108,34 -106,62 M-124,38 Q-116,54 -114,72"
    return [
        f'<g transform="translate(4 6)">{_path(_OWL, edge, 2.6)}</g>',
        *_shaded(_OWL, paint, _LIGHT, 2.8),
        wood_finish.upright_grain(-96, -82, 192, 176, fill.base, 4),
        _path(_OWL, "none", 2.4, ' stroke-opacity=".6"', burn),
        *(_circle(s * 44, -42, r, "none", 0, f' stroke="{burn}" stroke-width="{w}"') for s in (-1, 1) for r, w in ((41, 4), (28, 3))),
        *(_circle(s * 42, -40, 14, burn) for s in (-1, 1)), *(_circle(s * 42 - 5, -46, 4.5, _tint(fill.base, 0.6)) for s in (-1, 1)),
        _path("M-13,-24 Q0,-34 13,-24 Q9,0 0,9 Q-9,0 -13,-24 Z", burn, 1.6, "", burn),
        _line(feathers, 3, ' class="burned"', burn),
        *(_line(d, 3.2, ' class="burned"', burn) for w in (_OWL_WING, wing) for d in (w, _flip(w))),
        _highlight("M-106,-88 Q-106,-58 -112,-34", 4, 0.5),
    ]  # fmt: skip


def ceramic_owl(paint: str, fill: Fill) -> list[str]:
    """A glazed owl: a wet shine over brushed feathers and a little painted flower."""
    brush = _shade(fill.base, 0.5)
    belly = "M-64,26 Q0,-2 64,26 Q82,82 46,104 Q0,114 -46,104 Q-82,82 -64,26 Z"
    strokes = " ".join(f"M{x - 8},{y} Q{x},{y + 13} {x + 8},{y}" for row, y in enumerate((38, 58, 78)) for x in range(-40 + 10 * (row % 2), 46, 20) if abs(x) > 16 or row != 1)
    petals = "".join(_circle(9 * math.sin(math.radians(72 * k)), 64 - 9 * math.cos(math.radians(72 * k)), 6, "#d9647a", 1.2) for k in range(5))
    return [
        *_shaded(_OWL, paint, _LIGHT, 3.2),
        _path(belly, _tint(fill.base, 0.6), 1.8, ' stroke-opacity=".5"'),
        _line(strokes, 3, "", brush),
        petals, _circle(0, 64, 5, "#f0c040", 1.2),
        *(part for d in (_OWL_WING, _flip(_OWL_WING)) for part in (_path(d, _shade(fill.base, 0.18), 2.4), f'<path d="{d}" fill="url(#{_LIGHT})"/>')),
        *_owl_face(_tint(fill.base, 0.35), "#2b3038", "#e2a13c"),
        _dim("M-120,62 Q-92,112 0,116 Q92,112 120,62 Q86,98 0,102 Q-86,98 -120,62 Z", 0.14),
        '<path class="glaze" d="M-98,-76 Q-62,-86 -22,-86 Q-64,-74 -94,-50 Z" fill="#ffffff" fill-opacity=".62"/>',
        _highlight("M108,-28 Q122,18 110,50", 5, 0.5),
    ]  # fmt: skip


def fob(paint: str, fill: Fill, x: float = 0, half: float = 48, top: float = -84, foot: float = 92) -> list[str]:
    """A stitched leather fob, its strap folded through the ring and riveted."""
    d = f"M{x - half * 0.5:g},{top:g} L{x + half * 0.5:g},{top:g} Q{x + half:g},{top + 34:g} {x + half:g},{top + 70:g} L{x + half:g},{foot - 42:g} Q{x + half:g},{foot:g} {x:g},{foot:g} Q{x - half:g},{foot:g} {x - half:g},{foot - 42:g} L{x - half:g},{top + 70:g} Q{x - half:g},{top + 34:g} {x - half * 0.5:g},{top:g} Z"
    i = half - 8
    seam = f"M{x - i:g},{top + 74:g} L{x - i:g},{foot - 42:g} Q{x - i:g},{foot - 9:g} {x:g},{foot - 9:g} Q{x + i:g},{foot - 9:g} {x + i:g},{foot - 42:g} L{x + i:g},{top + 74:g}"
    thread = _tint(fill.base, 0.55)
    return [
        *_shaded(d, paint, _LIGHT, 3),
        _line(f"M{x - half:g},{top + 62:g} Q{x:g},{top + 72:g} {x + half:g},{top + 62:g}", 2.2, ' stroke-opacity=".7"'),
        _line(seam, 2, f' class="stitch"{_STITCH}', thread),
        _dim(f"M{x - half * 0.5:g},{top:g} L{x + half * 0.5:g},{top:g} L{x + half * 0.6:g},{top + 14:g} L{x - half * 0.6:g},{top + 14:g} Z", 0.25),
        _highlight(f"M{x - half + 15:g},{top + 84:g} L{x - half + 15:g},{foot - 48:g}", 6, 0.35),
    ]


# --------------------------------------------------------------------------
# What a keyring is sold in
# --------------------------------------------------------------------------


def _gift_box(parts: list[str], card: str, lining: str, care_card: bool) -> list[str]:
    """An open gift box from above, a keyring on its ``lining``, and its lid with a bow behind it."""
    lid = "M86,30 L356,30 Q364,30 364,38 L364,300 L78,300 L78,38 Q78,30 86,30 Z"
    outer = "M44,62 L330,62 Q338,62 338,70 L338,346 Q338,354 330,354 L44,354 Q36,354 36,346 L36,70 Q36,62 44,62 Z"
    inner = "M52,78 L322,78 L322,338 L52,338 Z"
    ribbon = "#d8b25a"
    bow = "M338,54 Q310,26 304,40 Q302,56 338,54 Q362,24 368,40 Q370,56 338,54 Z"
    out = [
        _shadow(194, 353, 158),
        *_shaded(lid, _shade(card, 0.1), _LIGHT, 2.8),
        *_shaded("M343,30 L356,30 L356,300 L343,300 Z", ribbon, _LIGHT, 1.8),
        *_shaded("M78,42 L364,42 L364,54 L78,54 Z", ribbon, _LIGHT, 1.8),
        *_shaded(bow, ribbon, _LIGHT, 2),
        *_shaded("M331,46 L346,46 L346,60 L331,60 Z", ribbon, _LIGHT, 2),
        *_shaded(outer, card, _LIGHT, 3),
        *_shaded(inner, lining, _LIGHT, 2.2),
        _dim("M52,78 L322,78 L322,94 L68,94 L68,338 L52,338 Z", 0.22),
        _highlight("M46,68 L326,68", 3, 0.6),
    ]  # fmt: skip
    if care_card:
        out.append(f'<g transform="translate(-16 2) rotate(7 284 292)">{_path("M248,262 L322,262 L322,322 L248,322 Z", "#fbf8f0", 1.8)}{_line("M258,276 L302,276 M258,288 L312,288 M258,300 L306,300", 1.8, "", "#a79c88")}</g>')
    return [*out, f'<g class="boxed" transform="translate(4.4 29) scale(0.913)">{"".join(parts)}</g>']


def _card(parts: list[str], color: str, accent: str) -> list[str]:
    """A hanging card with its punched slot, a printed border and the slits that hold the ring."""
    face = "M70,28 L330,28 Q340,28 340,38 L340,344 Q340,354 330,354 L70,354 Q60,354 60,344 L60,38 Q60,28 70,28 Z"
    return [
        _shadow(200, 353, 146),
        *_shaded(face, color, _LIGHT, 2.8),
        _path("M176,38 L224,38 Q230,38 230,43.5 Q230,49 224,49 L176,49 Q170,49 170,43.5 Q170,38 176,38 Z", "#fbfaf6", 1.8),
        _line("M72,58 L328,58 L328,342 L72,342 Z", 1.6, ' stroke-opacity=".7"', accent),
        *parts,
    ]


def _drop(x: float, y: float, parts: list[str], scale: float = 1.0, cls: str = "charm") -> str:
    """A charm moved to where it hangs."""
    return f'<g class="{cls}" transform="translate({x:g} {y:g}) scale({scale:g})">{"".join(parts)}</g>'


def _hung(kind: str, paint: str, fill: Fill, ring: str) -> list[str]:
    """The keyring itself: ring, chain, tab or cord, and its charm."""
    if kind == "fob":
        return [*_split_ring(200, 108, 40, ring), _drop(200, 230, fob(paint, fill, half=52, foot=94)), _circle(200, 170, 8, ring, 2), _circle(200, 170, 7, f"url(#{_METAL})")]
    if kind == "hare":
        tab = "M184,126 L216,126 L214,166 Q200,174 186,166 Z"
        return [*_split_ring(200, 100, 32, ring), _drop(200, 248, hare(paint, fill), 0.84), *_shaded(tab, "#7a4f2e", _LIGHT, 2.4), _line("M189,132 L190,162 M211,132 L210,162", 1.4, _STITCH, "#e8cfa8"), _circle(200, 158, 4.4, ring, 1.6)]
    if kind == "bee":
        return [*_split_ring(200, 102, 34, ring), *_chain(134, 166, ring), _drop(200, 236, bee(paint, fill), 1.06)]
    metals = {"fox": fox, "hedgehog": hedgehog}[kind]
    return [*_split_ring(200, 104, 32, ring), *_chain(134, 198 if kind == "fox" else 186, ring), _drop(200, 246, metals(paint, fill), 1.12)]


KINDS = ("fob", "fox", "hare", "bee", "hedgehog", "wooden owl", "owl")


def keyring(paint: str, fill: Fill, kind: str, ring: str) -> list[str]:
    """One keyring of :data:`KINDS`, in its box, on its card, or alone."""
    out = [_light(_LIGHT, 0.34, 0.28), metal(_METAL)]
    if kind in ("wooden owl", "owl"):
        draw: Callable[[str, Fill], list[str]] = wooden_owl if kind == "wooden owl" else ceramic_owl
        cord = "#8a6a48" if kind == "wooden owl" else "#4b5563"
        return [*out, _shadow(200, 354, 120), *_split_ring(200, 66, 32, STEEL), _drop(200, 229, draw(paint, fill), 1.12), *_cord(97, 139, cord), _circle(200, 139, 7, "#2f2a26", 2)]
    if kind in ("fox", "hedgehog"):
        plain = _hung(kind, paint, fill, STEEL if kind == "fox" else ring)
        return [*out, *_card(plain, "#f3ecdd", "#b59a63")]
    hung = _hung(kind, paint, fill, ring if kind == "fob" else STEEL)
    card, lining = {"fob": ("#8d6a48", "#f0e7d6"), "hare": ("#5d6b5f", "#efe9dc"), "bee": ("#2f4256", "#3d5671")}[kind]
    return [*out, *_gift_box(hung, card, lining, kind == "hare")]


# --------------------------------------------------------------------------
# Key clips
# --------------------------------------------------------------------------


def _trigger(x: float, y: float, color: str) -> list[str]:
    """A swivel trigger clip hanging from (x, y): its eye, its hook and its sprung gate."""
    hook = f"M{x - 9:g},{y + 22:g} L{x + 9:g},{y + 22:g} L{x + 12:g},{y + 34:g} Q{x + 34:g},{y + 50:g} {x + 32:g},{y + 78:g} Q{x + 26:g},{y + 108:g} {x:g},{y + 110:g} Q{x - 28:g},{y + 108:g} {x - 33:g},{y + 80:g} L{x - 19:g},{y + 78:g} Q{x - 16:g},{y + 95:g} {x:g},{y + 96:g} Q{x + 16:g},{y + 94:g} {x + 18:g},{y + 76:g} Q{x + 18:g},{y + 58:g} {x + 3:g},{y + 50:g} L{x - 12:g},{y + 42:g} Z"
    gate = f"M{x - 12:g},{y + 40:g} Q{x - 32:g},{y + 52:g} {x - 34:g},{y + 82:g} L{x - 22:g},{y + 84:g} Q{x - 20:g},{y + 62:g} {x - 4:g},{y + 50:g} Z"
    return [
        *_metal(f"M{x - 8:g},{y - 4:g} L{x + 8:g},{y - 4:g} L{x + 8:g},{y + 26:g} L{x - 8:g},{y + 26:g} Z", color),
        *_metal(f"M{x - 13:g},{y + 8:g} L{x + 13:g},{y + 8:g} L{x + 13:g},{y + 16:g} L{x - 13:g},{y + 16:g} Z", color),
        *_metal(hook, color, 2.8),
        *_metal(gate, _tint(color, 0.25)),
        _path(f"M{x - 33:g},{y + 56:g} L{x - 44:g},{y + 54:g} Q{x - 47:g},{y + 60:g} {x - 43:g},{y + 65:g} L{x - 32:g},{y + 66:g} Z", color, 2),
        _highlight(f"M{x + 24:g},{y + 56:g} Q{x + 29:g},{y + 76:g} {x + 20:g},{y + 94:g}", 3, 0.8),
    ]


def _belt_loop(paint: str, fill: Fill) -> list[str]:
    """A wide strap folded over a belt and closed by a press stud."""
    strap = "M152,76 Q152,64 164,64 L236,64 Q248,64 248,76 L248,178 Q248,196 232,200 L168,200 Q152,196 152,178 Z"
    flap = "M152,76 Q152,64 164,64 L236,64 Q248,64 248,76 L248,142 Q246,160 200,172 Q154,160 152,142 Z"
    thread = _tint(fill.base, 0.55)
    return [
        *_shaded(strap, _shade(fill.base, 0.12), _LIGHT, 2.8),
        _dim("M152,142 Q154,160 200,172 Q246,160 248,142 L248,156 Q246,174 200,186 Q154,174 152,156 Z", 0.3),
        *_shaded(flap, paint, _LIGHT, 2.8),
        _dim("M153,76 Q153,65 164,65 L236,65 Q247,65 247,76 L247,80 L153,80 Z", 0.25),
        _line("M160,82 L160,140 Q164,152 200,162 Q236,152 240,140 L240,82", 2, f' class="stitch"{_STITCH}', thread),
        _highlight("M170,88 L170,136", 7, 0.3),
        *_metal(_annulus(200, 138, 5, 10), STEEL, 2),
        _circle(200, 138, 9.5, STEEL, 2), _circle(200, 138, 9, f"url(#{_METAL})"),
    ]  # fmt: skip


def _carabiner(color: str) -> list[str]:
    """A D-shaped climbing-style clip with its sprung gate and a hinge pin at each end of it."""
    outer = "M146,100 Q150,66 190,64 L226,66 Q262,72 264,112 L256,236 Q250,274 210,278 L186,276 Q142,270 140,232 Z"
    inner = "M166,106 Q170,86 194,84 L222,86 Q242,90 244,114 L237,232 Q232,256 208,258 L190,257 Q162,252 160,230 Z"
    gate = "M244,118 L264,116 L257,226 L237,228 Z"
    return [
        *_metal(f"{outer} {inner}", color, 3),
        *_metal(gate, _tint(color, 0.35), 2.6),
        _circle(247, 220, 4.2, _shade(color, 0.3), 1.6), _circle(254, 124, 3.4, _shade(color, 0.3), 1.6),
        _line(" ".join(f"M{243 - i * 0.5:.1f},{158 + i * 8} L{261 - i * 0.5:.1f},{157 + i * 8}" for i in range(5)), 1.6, ' stroke-opacity=".6"'),
        _highlight("M152,104 Q156,76 190,71 L222,72 M149,118 L147,226", 4, 0.75),
    ]  # fmt: skip


CLIPS = ("belt clip", "leather clip", "brass clip", "carabiner")


def key_clip(paint: str, fill: Fill, kind: str) -> list[str]:
    """One key clip of :data:`CLIPS` with its key ring, on the card it hangs on in a shop. Its
    leather, or its metal where it has none, is in the record's color."""
    leather = kind in ("belt clip", "leather clip")
    if kind == "belt clip":
        parts = [*_belt_loop(paint, fill), *_trigger(200, 196, STEEL), *_split_ring(200, 314, 19, STEEL)]
    elif kind == "leather clip":
        tab = [*_trigger(200, 232, STEEL), _drop(200, 158, fob(paint, fill, half=40, top=-76, foot=86), cls="tab"), *_split_ring(200, 84, 25, STEEL), _circle(200, 130, 8, STEEL, 2), _circle(200, 130, 7, f"url(#{_METAL})")]
        parts = [f'<g transform="translate(14 20) scale(0.93)">{"".join(tab)}</g>']
    elif kind == "brass clip":
        big = f'<g transform="translate(200 62) scale(1.55) translate(-200 0)">{"".join(_trigger(200, 8, fill.base))}</g>'
        parts = [*_split_ring(200, 282, 44, fill.base), big]
    else:
        parts = [*_split_ring(196, 304, 34, STEEL), *_carabiner(fill.base)]
    card = ("#e9dfcb", "#a98f62") if leather else ("#46525f", "#c9d1d9")
    return [_light(_LIGHT, 0.3, 0.26), metal(_METAL), *_card(parts, *card)]
