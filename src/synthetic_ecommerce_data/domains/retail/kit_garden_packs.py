"""Tulip bulbs, seeds and a bedding plant, in what each is sold in (gen#1197).

Nobody is sent a tulip in flower: ten, twenty or twenty-five bulbs come in a net under a printed
card, fifty in a sack, a dozen in a gift tin, and one kind already shooting in its pot. The flower
they grow into is printed on the pack in the record's color and in its own form (:func:`bloom`).
Seeds come in a paper packet with the vegetable on its front, and a daisy in a pot, in flower.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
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
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_festive_parts import (
    JUTE,
    dot,
    light,
    pot,
    rounded,
    washed,
)
from synthetic_ecommerce_data.domains.retail.kit_ornament_figures import pumpkin_body

LEAF = "#5c9148"
TUNIC = "#a5683a"
CARD = "#f8f4e8"


# --------------------------------------------------------------------------
# Tulips
# --------------------------------------------------------------------------


def _petal(x: float, wide: float, top: float, lean: float = 0) -> str:
    """A tulip petal from the flower's foot at (0, 0) to its tip, ``wide`` across at its belly."""
    return f"M{x * 0.3:g},0 C{x - wide:g},{-top * 0.1:g} {x - wide:g},{-top * 0.72:g} {x + lean:g},{-top:g} C{x + wide:g},{-top * 0.72:g} {x + wide:g},{-top * 0.1:g} {x * 0.3:g},0 Z"


def _fringed(x: float, wide: float, top: float, lean: float = 0) -> str:
    """:func:`_petal` with the edge of its upper part cut into a fine fringe."""
    foot, tip = (x * 0.3, 0.0), (x + lean, -top)
    left = [foot, (x - wide, -top * 0.1), (x - wide, -top * 0.72), tip]
    right = [foot, (x + wide, -top * 0.1), (x + wide, -top * 0.72), tip]
    up = [_on_curve(left, k / 14) for k in range(15)]
    down = [_on_curve(right, k / 14) for k in range(14, 0, -1)]
    cx, cy = x + lean / 2, -top * 0.5
    out = []
    around = [*up, *down]
    for i, (px, py) in enumerate(around):
        out.append((px, py))
        if py > -top * 0.42:  # the petal is whole below its shoulders
            continue
        nx, ny = around[(i + 1) % len(around)]
        for share in (0.25, 0.75):
            mx, my = px + (nx - px) * share, py + (ny - py) * share
            far = math.hypot(mx - cx, my - cy)
            out += [(mx + (mx - cx) / far * 9, my + (my - cy) / far * 9), (px + (nx - px) * (share + 0.2), py + (ny - py) * (share + 0.2))]
    return "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in out) + " Z"


def _on_curve(points: list[tuple[float, float]], t: float) -> tuple[float, float]:
    """The point ``t`` of the way along the cubic curve through its four control ``points``."""
    weights = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3)
    pairs = list(zip(weights, points, strict=True))
    return sum(w * p[0] for w, p in pairs), sum(w * p[1] for w, p in pairs)


def bloom(form: str, paint: str, base: str) -> list[str]:
    """A tulip flower 100 units tall on its foot at (0, 0), in the ``form`` a record names: a plain
    cup, a lily's pointed waist, a fringed or a feathered edge, or a double's many petals."""
    dark, pale, edge = _shade(base, 0.2), _tint(base, 0.28), _shade(base, 0.55)

    def petal(d: str, color: str, width: float = 1.8) -> str:
        return _path(d, color, width, "", edge)

    if form == "Lily-Flowered":
        side = "M0,0 C-44,-10 -36,-58 -30,-72 Q-34,-92 -56,-106 Q-20,-104 -8,-74 Q2,-40 0,0 Z"
        mirrored = "M0,0 C44,-10 36,-58 30,-72 Q34,-92 56,-106 Q20,-104 8,-74 Q-2,-40 0,0 Z"
        return [
            petal("M0,-10 C-34,-30 -26,-76 -20,-104 Q-4,-88 0,-70 Q4,-88 20,-104 C26,-76 34,-30 0,-10 Z", dark),
            petal(side, paint),
            petal(mirrored, dark),
            petal("M0,0 C-30,-8 -26,-66 0,-108 C26,-66 30,-8 0,0 Z", paint),
            _line("M0,-6 Q-3,-50 0,-94 M-24,-30 Q-26,-60 -34,-82", 1.6, ' stroke-opacity=".7"', pale),
        ]
    if form in ("Double Early", "Double Late"):
        out = [petal(_petal(x, 26, top, lean), color) for x, top, lean, color in ((-30, 92, -10, dark), (30, 92, 10, dark), (-12, 104, -6, dark), (14, 104, 6, dark))]
        out += [petal(_petal(x, 27, top, lean), color) for x, top, lean, color in ((-34, 66, -16, paint), (34, 66, 16, dark), (0, 90, 0, paint), (-20, 70, -8, pale), (22, 70, 8, paint), (0, 58, 0, pale))]
        return [*out, _line("M0,-8 L0,-44 M-22,-12 L-28,-50 M22,-12 L28,-50", 1.4, ' stroke-opacity=".5"', edge)]
    if form == "Fringed":
        return [
            petal(_fringed(-13, 24, 92), dark, 1.2),
            petal(_fringed(14, 24, 93), dark, 1.2),
            petal(_fringed(-24, 26, 86, -5), paint, 1.2),
            petal(_fringed(25, 25, 86, 5), dark, 1.2),
            petal(_fringed(0, 31, 88), paint, 1.2),
            _line("M0,-8 L0,-70 M-9,-10 Q-15,-40 -7,-62 M9,-10 Q15,-40 7,-62", 1.4, ' stroke-opacity=".55"', pale),
        ]
    if form == "Parrot":
        ragged = "M0,0 C-30,-2 -50,-22 -46,-44 L-60,-58 L-46,-62 L-56,-84 L-36,-80 L-34,-104 L-16,-86 L-2,-108 L12,-88 L30,-106 L32,-82 L56,-88 L46,-64 L60,-56 L46,-44 C50,-22 30,-2 0,0 Z"
        inner = "M0,0 C-26,-6 -34,-26 -26,-42 L-34,-56 L-20,-58 L-18,-78 L-4,-66 L6,-82 L14,-62 L32,-66 L24,-46 L34,-34 C32,-16 16,-4 0,0 Z"
        flames = "M-6,-10 Q-20,-34 -34,-56 M4,-10 Q22,-32 38,-56 M-2,-14 Q-8,-44 -10,-72 M4,-14 Q14,-44 16,-70"
        return [
            petal(ragged, dark),
            petal(inner, paint),
            _line(flames, 3.4, ' stroke-opacity=".75"', pale),
            _line("M-40,-58 L-28,-40 M44,-58 L32,-40", 3, ' stroke-opacity=".6"', _mix(base, LEAF, 0.6)),
        ]
    # single and triumph: a plain cup; a late one stands taller and closer
    slim = 0.88 if form == "Single Late" else 1.0
    return [
        petal(_petal(-13 * slim, 24 * slim, 96), dark),
        petal(_petal(14 * slim, 24 * slim, 97), dark),
        petal(_petal(-24 * slim, 26 * slim, 90, -4), paint),
        petal(_petal(25 * slim, 25 * slim, 90, 4), dark),
        petal(_petal(0, 31 * slim, 94), paint),
        _line("M0,-8 L0,-74 M-9,-10 Q-15,-40 -7,-66 M9,-10 Q15,-40 7,-66", 1.4, ' stroke-opacity=".55"', pale),
    ]


def _printed(form: str, paint: str, base: str) -> tuple[str, str]:
    """A tulip's flower as a definition, and its name: a pack prints it several times."""
    name = f"tulip-{form.lower().replace(' ', '-')}-{base.lstrip('#')}"
    return name, f'<defs><g id="{name}">{"".join(bloom(form, paint, base))}</g></defs>'


def _tulip(x: float, foot: float, tall: float, s: float, name: str, lean: float = 0) -> str:
    """The tulip ``name`` (:func:`_printed`), ``tall`` from its foot at (``x``, ``foot``) to its flower, with its two leaves."""
    stalk = f"M0,0 Q{lean * 0.4:g},{-tall * 0.5:g} {lean:g},{-tall:g}"
    leaves = (
        f"M0,0 C{-26 * s:g},{-tall * 0.2:g} {-30 * s:g},{-tall * 0.7:g} {-20 * s:g},{-tall * 0.95:g} C{-8 * s:g},{-tall * 0.6:g} {4 * s:g},{-tall * 0.3:g} 0,0 Z",
        f"M0,0 C{26 * s:g},{-tall * 0.15:g} {34 * s:g},{-tall * 0.5:g} {30 * s:g},{-tall * 0.8:g} C{12 * s:g},{-tall * 0.5:g} {-2 * s:g},{-tall * 0.25:g} 0,0 Z",
    )
    return (
        f'<g transform="translate({x:g} {foot:g})">'
        + _line(stalk, 7 * s + 2)
        + _line(stalk, 7 * s, "", _tint(LEAF, 0.15))
        + _path(leaves[0], LEAF, 1.4)
        + _path(leaves[1], _shade(LEAF, 0.18), 1.4)
        + f'<use href="#{name}" transform="translate({lean:g} {-tall + 2:g}) scale({s:g})"/></g>'
    )


#: Where the tunic of each fourth bulb is split: whole, on its left, whole, on its right.
SPLITS = ("", "M-14,-22 Q2,-10 -4,12 Q-20,8 -22,-6 Z", "", "M8,-26 Q24,-10 20,6 Q8,0 6,-14 Z")


def _bulb(x: float, y: float, r: float, turn: float, n: int) -> str:
    """A tulip bulb about (``x``, ``y``), ``r`` across its belly's half: its papery brown tunic
    split over the pale flesh, and the tuft of dry roots under it."""
    tone = (TUNIC, _tint(TUNIC, 0.14), _shade(TUNIC, 0.12))[n % 3]
    split = SPLITS[n % 4]
    body = "M0,-46 C6,-30 36,-22 36,6 C36,28 18,34 0,34 C-18,34 -36,28 -36,6 C-36,-22 -6,-30 0,-46 Z"
    return (
        f'<g class="bulb" transform="translate({x:.1f} {y:.1f}) rotate({turn:.0f}) scale({r / 36:.3f})">'
        + _line("M-10,33 L-13,40 M-3,34 L-3,42 M4,34 L6,41 M11,33 L15,39", 2, "", "#8a6a48")
        + _path(body, tone, 2.4)
        + (_path(split, "#f1e3c6", 1) if split else "")
        + _line("M-4,-34 Q-22,-14 -18,26 M2,-34 Q2,0 2,30 M5,-32 Q24,-12 19,24", 1.4, ' stroke-opacity=".5"', _shade(TUNIC, 0.5))
        + f'<path d="{body}" fill="url(#bulb-light)"/></g>'
    )


def _heap(n: int, x0: float, x1: float, top: float, foot: float, seed: str) -> list[tuple[float, float, float, float]]:
    """Where each of ``n`` bulbs lies in a box, back rows first: its center, half width and turn."""
    wide, tall = x1 - x0, foot - top
    across = max(3, round(math.sqrt(n * wide / tall / 0.92)))
    counts: list[int] = []
    while sum(counts) < n:
        counts.append(min(across - len(counts) % 2, n - sum(counts)))
    counts.reverse()  # a short row lies on top
    rng = random.Random(seed)
    step, rise = wide / across, tall / len(counts)
    r = min(step, rise * 1.1) * 0.5
    out = []
    for row, k in enumerate(counts):
        for i in range(k):
            x = (x0 + x1) / 2 + (i - (k - 1) / 2) * step + (rng.random() - 0.5) * step * 0.08
            y = top + rise * (row + 0.5) + (rng.random() - 0.5) * rise * 0.06
            out.append((x, y + r * 0.12, r, (rng.random() - 0.5) * 56))
    return out


def _count(n: str, cx: float, cy: float, color: str) -> list[str]:
    """The number of bulbs, on a round seal."""
    return [
        dot(cx, cy, 31, color, 2),
        dot(cx, cy, 26, "#ffffff"),
        _word(n, cx, cy - 6, 44, 28),
        _word("bulbs", cx, cy + 14, 40, 13),
    ]


def bulb_net(paint: str, fill: Fill, label: str | None, flower: str = "Single Early", held: str = "10") -> list[str]:
    """``held`` bulbs in a net, each of them drawn, under a folded card printed with the flower."""
    net = "M78,150 L322,150 Q360,176 366,256 Q370,352 320,372 Q200,390 80,372 Q30,352 34,256 Q40,176 78,150 Z"
    mesh = " ".join(f"M{x},140 L{x + 250},390 M{x + 250},140 L{x},390" for x in range(-216, 372, 19))
    card = rounded([(56, 20), (344, 20), (344, 172), (56, 172)], 7)
    sky = rounded([(66, 40), (334, 40), (334, 162), (66, 162)], 4)
    green = "#3f7a4b"
    name, printed = _printed(flower, paint, fill.base)
    flowers = [_tulip(x, 172, tall, s, name, lean) for x, tall, s, lean in ((102, 60, 0.52, -6), (202, 60, 0.52, 5), (152, 64, 0.62, 0))]
    return [
        light("bulb-light", 0.42, 0.42),
        light("card-light", 0.2, 0.14),
        printed,
        '<clipPath id="bulb-net"><path d="' + net + '"/></clipPath>',
        '<clipPath id="bulb-card"><path d="' + sky + '"/></clipPath>',
        _shadow(200, 380, 140),
        _path(net, "#6b4427"),
        *[_bulb(x, y, r, turn, i) for i, (x, y, r, turn) in enumerate(_heap(int(held), 48, 352, 168, 362, held))],
        _path(mesh, "none", 2.6, ' clip-path="url(#bulb-net)" stroke-opacity=".9"', "#e2762c"),
        _line(net, 3.4, "", _shade("#e2762c", 0.25)),
        _path(card, CARD),
        _path(sky, _tint("#8fc3dd", 0.35), 1.2),
        f'<g>{_path("M66,146 Q200,128 334,148 L334,162 L66,162 Z", _tint(LEAF, 0.25), 0.8)}</g>',
        *flowers,
        _path("M66,162 L334,162 L337,172 L63,172 Z", CARD, 0, "", "none"),
        *_count(held, 288, 92, green),
        washed(card, "card-light"),
        _path("M56,20 L344,20 L344,36 L56,36 Z", green, 1.6),
        '<rect x="182" y="23" width="36" height="9" rx="4.5" fill="#ffffff" stroke="#2b3440" stroke-width="1.4"/>',
        _line("M88,168 L104,168 M296,168 L312,168", 3.4, "", "#8d949c"),
        _highlight("M62,46 L62,150", 3, 0.7),
    ]  # fmt: skip


def bulb_sack(paint: str, fill: Fill, label: str | None, flower: str = "Single Late", held: str = "50") -> list[str]:
    """A jute sack with its neck rolled down, heaped with bulbs, a printed label sewn to it."""
    sack = "M62,150 C40,196 24,284 44,356 Q52,376 90,378 Q200,388 310,378 Q348,376 356,356 C376,284 360,196 338,150 Z"
    roll = "M52,142 Q48,168 66,174 Q200,196 334,174 Q352,168 348,142 Q344,126 328,132 Q200,154 72,132 Q56,126 52,142 Z"
    weft = " ".join(f"M36,{y} Q200,{y + 16} 364,{y}" for y in range(172, 380, 8))
    warp = " ".join(f"M{x},160 Q{200 + (x - 200) * 1.18:.0f},280 {200 + (x - 200) * 1.02:.0f},384" for x in range(66, 340, 9))
    tag = rounded([(102, 196), (298, 196), (298, 362), (102, 362)], 6)
    name, printed = _printed(flower, paint, fill.base)
    heap = ((104, 122), (150, 116), (200, 112), (250, 116), (296, 122), (126, 88), (176, 80), (226, 80), (276, 88), (152, 52), (202, 44), (250, 54))
    return [
        light("bulb-light", 0.42, 0.42),
        light("sack-light", 0.26, 0.4),
        printed,
        '<clipPath id="bulb-sack"><path d="' + sack + '"/></clipPath>',
        _shadow(200, 382, 154),
        _path("M66,150 Q80,60 200,28 Q320,60 334,150 Z", "#5b3a22", 1.6),
        *[_bulb(x, y + 4, 31, (i * 47) % 70 - 35, i) for i, (x, y) in enumerate(reversed(heap))],
        _path(sack, JUTE),
        _path(warp, "none", 1.5, ' clip-path="url(#bulb-sack)" stroke-opacity=".4"', _shade(JUTE, 0.5)),
        _path(weft, "none", 2, ' clip-path="url(#bulb-sack)" stroke-opacity=".45"', _tint(JUTE, 0.5)),
        washed(sack, "sack-light"),
        _path(roll, _tint(JUTE, 0.14)),
        _line("M60,150 Q200,176 340,150 M62,161 Q200,186 338,161", 1.6, ' stroke-opacity=".5"', _shade(JUTE, 0.5)),
        washed(roll, "sack-light"),
        _path(tag, CARD),
        *[_tulip(x, 350, tall, s, name, lean) for x, tall, s, lean in ((130, 72, 0.5, -4), (218, 62, 0.46, 5), (174, 84, 0.6, 0))],
        *_count(held, 266, 230, "#3f7a4b"),
        _line(rounded([(108, 202), (292, 202), (292, 356), (108, 356)], 4), 2, ' stroke-dasharray="7 5"', "#b8342f"),
        washed(tag, "sack-light"),
    ]  # fmt: skip


def bulb_tin(paint: str, fill: Fill, label: str | None, flower: str = "Fringed", held: str = "12") -> list[str]:
    """A dozen bulbs in a printed gift tin, its lid standing behind it and the planting notes
    tucked in beside them."""
    enamel = "#2f5d62"
    lid = rounded([(66, 18), (334, 18), (334, 200), (66, 200)], 16)
    panel = rounded([(80, 32), (320, 32), (320, 190), (80, 190)], 9)
    front = "M34,226 L366,226 L360,360 Q358,374 344,374 L56,374 Q42,374 40,360 Z"
    mouth = "M50,192 L350,192 L366,226 L34,226 Z"
    rows = [(74 + 50.4 * i, 212, 25, (i * 53) % 60 - 30) for i in range(6)] + [(74 + 50.4 * i, 232, 25, (i * 37) % 60 - 30) for i in range(6)]
    name, printed = _printed(flower, paint, fill.base)
    prints = [
        f'<use href="#{name}" transform="translate({x} {y}) scale(.34)"/>'
        for x, y in ((74, 302), (74, 364), (326, 302), (326, 364))
    ]
    return [
        light("bulb-light", 0.42, 0.42),
        light("tin-light", 0.4, 0.34),
        printed,
        _shadow(200, 376, 162),
        _path(lid, enamel),
        _path(panel, _tint("#8fc3dd", 0.4), 1.6),
        _path("M80,168 Q200,152 320,170 L320,181 Q320,190 311,190 L89,190 Q80,190 80,181 Z", _tint(LEAF, 0.2), 1),
        *[_tulip(x, 194, tall, s, name, lean) for x, tall, s, lean in ((118, 66, 0.62, -5), (240, 62, 0.62, -3), (290, 66, 0.6, 6), (178, 82, 0.74, 0))],
        washed(lid, "tin-light"),
        _highlight("M76,150 L76,36 Q78,26 92,26 L180,26", 3.4, 0.6),
        _path(mouth, "#3a2a20"),
        # the folded notes, standing at the back
        _path("M236,132 L318,140 L312,226 L230,220 Z", "#fdfbf4", 1.8),
        _line("M246,150 L306,156 M245,162 L305,168 M244,174 L290,178 M243,186 L303,192", 2, ' stroke-opacity=".55"'),
        *[_bulb(x, y, r, turn, i) for i, (x, y, r, turn) in enumerate(rows)],
        _path(front, enamel),
        _path("M34,226 L366,226 L365,240 L35,240 Z", _tint(enamel, 0.3), LW_DETAIL),
        *prints,
        _path(rounded([(112, 254), (288, 254), (288, 362), (112, 362)], 12), CARD, 1.8),
        _word(held, 200, 292, 90, 56, enamel),
        _word("tulip bulbs", 200, 336, 150, 24, enamel),
        washed(front, "tin-light"),
        _highlight("M48,250 L54,352", 5, 0.45),
    ]  # fmt: skip


def bulb_pot(paint: str, fill: Fill, label: str | None, flower: str = "Double Early", held: str = "") -> list[str]:
    """Tulips already shooting in a glazed pot: broad young leaves, buds that show their color,
    and a tag with the flower to come."""
    glaze = "#e9e2d2"
    top = 226

    def shoot(x: float, tall: float, lean: float, wide: float, tone: str) -> str:
        d = f"M{x - wide * 0.4:g},{top + 6} C{x - wide:g},{top - tall * 0.4:g} {x + lean - wide * 0.7:g},{top - tall * 0.8:g} {x + lean:g},{top - tall:g} C{x + lean + wide * 0.8:g},{top - tall * 0.6:g} {x + wide:g},{top - tall * 0.3:g} {x + wide * 0.4:g},{top + 6} Z"
        rib = f"M{x:g},{top} Q{x + lean * 0.3:g},{top - tall * 0.5:g} {x + lean:g},{top - tall * 0.92:g}"
        return _path(d, tone, 1.8) + washed(d, "leaf-light") + _line(rib, 1.4, ' stroke-opacity=".45"', _shade(LEAF, 0.55))

    def bud(x: float, tall: float, lean: float) -> list[str]:
        y = top - tall
        stalk = f"M{x},{top} Q{x + lean * 0.2:g},{top - tall * 0.5:g} {x + lean},{y + 6}"
        d = f"M{x + lean},{y + 10} C{x + lean - 34},{y + 2} {x + lean - 30},{y - 48} {x + lean},{y - 70} C{x + lean + 30},{y - 48} {x + lean + 34},{y + 2} {x + lean},{y + 10} Z"
        sheath = f"M{x + lean},{y + 10} C{x + lean - 34},{y + 2} {x + lean - 32},{y - 30} {x + lean - 20},{y - 52} Q{x + lean - 12},{y - 20} {x + lean},{y + 10} Z"
        return [
            _line(stalk, 11), _line(stalk, 8, "", _tint(LEAF, 0.18)),
            _path(d, paint, 2.2), washed(d, "leaf-light"),
            _path(f"M{x + lean},{y + 10} C{x + lean - 14},{y - 14} {x + lean - 10},{y - 50} {x + lean},{y - 70} C{x + lean + 12},{y - 48} {x + lean + 12},{y - 14} {x + lean},{y + 10} Z", _tint(fill.base, 0.2), 1.4),
            _path(sheath, _mix(fill.base, LEAF, 0.82), 1.4),
        ]  # fmt: skip

    leaves = [
        shoot(x, tall, lean, wide, tone)
        for x, tall, lean, wide, tone in (
            (88, 128, -46, 30, _shade(LEAF, 0.16)), (314, 132, 46, 30, _shade(LEAF, 0.2)), (150, 172, -18, 30, _shade(LEAF, 0.1)),
            (252, 170, 20, 30, _shade(LEAF, 0.16)),
        )
    ]  # fmt: skip
    near = [shoot(x, tall, lean, wide, tone) for x, tall, lean, wide, tone in ((116, 106, -28, 34, LEAF), (200, 104, -6, 36, _tint(LEAF, 0.08)), (286, 108, 28, 34, LEAF))]
    buds = [part for x, tall, lean in ((160, 134, -34), (242, 138, 36), (200, 138, 2), (106, 88, -40), (296, 90, 42)) for part in bud(x, tall, lean)]
    tag = rounded([(214, 256), (298, 256), (298, 356), (214, 356)], 6)
    return [
        light("leaf-light", 0.3, 0.26),
        _shadow(200, 384, 112),
        *leaves,
        *buds,
        *pot(200, 226, 386, 146, 106, glaze, 26),
        *near,
        # the glaze has run a little below the rim
        _path("M54,226 L54,252 Q70,270 84,256 Q104,286 122,262 Q146,290 168,264 Q196,292 220,264 Q246,290 268,262 Q290,284 312,258 Q330,270 346,252 L346,226 A146,17.5 0 0 1 54,226 Z", _shade(glaze, 0.1), 1.4),
        _highlight("M78,284 L96,356 M92,246 L132,254", 6, 0.75),
        _path(tag, "#ffffff", 2),
        _path(rounded([(221, 263), (291, 263), (291, 338), (221, 338)], 4), _tint("#8fc3dd", 0.4), 0.8),
        f'<g transform="translate(256 336) scale(.62)">{"".join(bloom(flower, paint, fill.base))}</g>',
        _line("M226,347 L286,347", 3, ' stroke-opacity=".6"'),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Seeds
# --------------------------------------------------------------------------


def _packet(variety: str, picture: list[str], band: str) -> list[str]:
    """A paper seed packet: a glued flap with a punched hole over the vegetable's ``picture``, its
    ``variety`` on a band below it and the sowing signs at its foot."""
    x0, x1, top, foot = 70, 330, 16, 372
    paper = rounded([(x0, top), (x1, top), (x1, foot), (x0, foot)], 4)
    sky = rounded([(x0 + 12, 74), (x1 - 12, 74), (x1 - 12, 266), (x0 + 12, 266)], 6)
    signs = []
    for i, x in enumerate((118, 172, 226, 280)):
        signs.append(dot(x, 344, 16, "#ffffff", 1.6))
        signs.append(
            (
                dot(x, 344, 6, "#e9a92f") + _line(" ".join(f"M{x + 8.5 * math.cos(a):.1f},{344 + 8.5 * math.sin(a):.1f} l{3.5 * math.cos(a):.1f},{3.5 * math.sin(a):.1f}" for a in (k * math.pi / 4 for k in range(8))), 1.8, "", "#e9a92f"),
                _path(f"M{x},333 Q{x + 11},348 {x},354 Q{x - 11},348 {x},333 Z", "#5b9bc8", 1.2),
                _line(f"M{x - 9},351 L{x + 9},351 M{x},349 L{x},335 M{x - 4},340 L{x},335 L{x + 4},340", 2),
                _path(f"M{x},354 L{x},343 Q{x - 12},343 {x - 10},334 Q{x},334 {x},343 Q{x + 1},335 {x + 10},336 Q{x + 11},345 {x},346", LEAF, 1.2),
            )[i]
        )
    return [
        light("packet-light", 0.3, 0.22),
        '<clipPath id="seed-window"><path d="' + sky + '"/></clipPath>',
        _shadow(200, 374, 142),
        _path(paper, CARD),
        _path(sky, _tint("#8fc3dd", 0.3), 1.4),
        *picture,
        _path(f"M{x0},{276} L{x1},{276} L{x1},{318} L{x0},{318} Z", band, 1.6),
        _word(variety, 200, 297, 236, 30, "#ffffff"),
        *signs,
        _path(f"M{x0},{top + 4} L{x1},{top + 4} L{x1},{60} L{x0},{60} Z", band, 1.6),
        _line(f"M{x0 + 4},{54} L{x1 - 4},{54}", 1.6, ' stroke-dasharray="6 4" stroke-opacity=".7"', "#ffffff"),
        dot(200, 36, 9, "#fbfaf6", 1.8),
        washed(paper, "packet-light"),
        _highlight(f"M{x0 + 6},{72} L{x0 + 6},{262}", 4, 0.7),
        _line(f"M{x1 - 7},{66} L{x1 - 7},{366}", 1.2, ' stroke-opacity=".3"'),
    ]  # fmt: skip


def _root(x: float, y: float, turn: float, paint: str, base: str) -> str:
    """A blunt-ended carrot with its feathery top, its crown at (``x``, ``y``)."""
    body = "M-19,-2 Q0,-13 19,-2 Q22,40 14,92 Q9,108 0,108 Q-9,108 -14,92 Q-22,40 -19,-2 Z"
    top = " ".join(f"M0,-4 Q{a * 0.4:g},{-b * 0.6:g} {a},{-b}" for a, b in ((-30, 44), (-15, 58), (0, 64), (16, 56), (31, 42)))
    tufts = "".join(
        _path(f"M{a * 0.3:g},{-b * 0.3:g} Q{a * 0.5 - 13:g},{-b * 0.8:g} {a},{-b - 7} Q{a * 0.5 + 13:g},{-b * 0.8:g} {a * 0.3:g},{-b * 0.3:g} Z", tone, 1)
        for a, b, tone in ((-30, 44, _shade(LEAF, 0.15)), (31, 42, _shade(LEAF, 0.2)), (-15, 58, LEAF), (16, 56, LEAF), (0, 64, _tint(LEAF, 0.14)))
    )
    return (
        f'<g transform="translate({x} {y}) rotate({turn})">{tufts}{_line(top, 2.4, "", _shade(LEAF, 0.35))}'
        f'{_path(body, paint, 2)}{washed(body, "packet-light")}'
        f'{_line("M-17,18 L-6,20 M17,34 L5,36 M-15,52 L-4,54 M14,68 L4,70 M-11,84 L-3,85", 1.4, "", _shade(base, 0.35))}'
        f'{_highlight("M-10,8 Q-12,40 -8,74", 3.6, 0.5)}</g>'
    )


def carrot_seeds(paint: str, fill: Fill, label: str | None, variety: str = "Carrot") -> list[str]:
    """A packet of carrot seed: a pulled bunch on its front, a pinch of the fine seed before it."""
    rng = random.Random("carrot seed")
    soil = _path("M82,226 Q200,206 318,228 L318,260 Q318,266 312,266 L88,266 Q82,266 82,260 Z", "#6d4c33", 1)
    bunch = [_root(x, y, turn, paint, fill.base) for x, y, turn in ((128, 146, 14), (272, 146, -14), (164, 142, 6), (236, 142, -6), (200, 140, 0))]
    pinch = [
        f'<ellipse class="seed" cx="0" cy="0" rx="5" ry="2.3" fill="{("#9a7443", "#b58d57", "#7f5d34")[i % 3]}" stroke="{INK}" stroke-width=".7" transform="translate({200 + 130 * (rng.random() + rng.random() - 1):.1f} {378 + rng.random() * 9:.1f}) rotate({rng.random() * 180:.0f})"/>'
        for i in range(46)
    ]
    return [*_packet(variety, [soil, *bunch], "#3f7a4b"), *pinch]


def pumpkin_seeds(paint: str, fill: Fill, label: str | None, variety: str = "Pumpkin") -> list[str]:
    """A packet of pumpkin seed: a giant on the ground on its front, its ten flat seeds before it."""
    ground = _path("M82,234 Q200,216 318,236 L318,260 Q318,266 312,266 L88,266 Q82,266 82,260 Z", _shade(LEAF, 0.1), 1)
    giant = [
        '<g transform="translate(88 67) scale(.56)">', *pumpkin_body(208, paint, fill.base, "packet-light"),
        _path("M180,84 Q186,62 172,46 L206,38 Q214,60 224,84 Q200,98 180,84 Z", "#6b7f3e", 2.4),
        _highlight("M70,186 Q76,146 102,122 M140,166 Q144,132 160,114", 9, 0.5), "</g>",
    ]  # fmt: skip
    vine = _line("M206,106 Q250,82 262,96 Q272,108 288,98", 3, "", _shade(LEAF, 0.3)) + _path("M284,96 Q276,76 296,72 Q300,62 310,74 Q318,90 304,102 Q292,110 284,96 Z", LEAF, 1.4)
    seed = "M0,-17 C8,-12 12,2 9,10 Q5,17 0,17 Q-5,17 -9,10 C-12,2 -8,-12 0,-17 Z"
    lie = ((92, 366, -70), (124, 376, 62), (152, 364, -20), (178, 380, 84), (206, 368, 30), (232, 380, -78), (258, 366, 12), (284, 378, 70), (312, 366, -40), (64, 378, 80))
    seeds = [
        f'<g class="seed" transform="translate({x} {y}) rotate({a})">{_path(seed, "#f3e6c4", 1.8)}{_path("M0,-10 C5,-6 7,3 5,8 Q3,12 0,12 Q-3,12 -5,8 C-7,3 -5,-6 0,-10 Z", "none", 1, "", "#b9a06a")}{_highlight("M-4,-4 Q-6,2 -4,7", 2, 0.8)}</g>'
        for x, y, a in lie
    ]
    return [*_packet(variety, [ground, vine, *giant], "#8a4a1c"), *seeds]


# --------------------------------------------------------------------------
# Bedding plant
# --------------------------------------------------------------------------


def _daisy(name: str, paint: str, base: str) -> str:
    """The flower head ``name``, 25 across its half: two rows of narrow petals round a yellow eye."""
    rows = []
    for ring, long in ((0, 25.0), (1, 22.5)):
        row = []
        for k in range(13):
            a = 2 * math.pi * (k + 0.5 * ring) / 13
            pts = [(long * at * math.cos(a + off), long * at * math.sin(a + off)) for at, off in ((0.25, -0.14), (0.86, -0.17), (1, 0), (0.86, 0.17), (0.25, 0.14))]
            row.append("M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts) + " Z")
        rows.append(" ".join(row))
    return (
        f'<g id="{name}">'
        + _path(rows[0], _shade(base, 0.14), 0.9, "", _shade(base, 0.55))
        + _path(rows[1], paint, 0.9, "", _shade(base, 0.5))
        + dot(0, 0, 8, "#f0bb2e", 1)
        + dot(-2, -2.5, 3.5, "#ffe38a")
        + "</g>"
    )


def daisy_pot(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A compact marguerite in its 12 cm pot: a dome of cut gray-green leaves covered in flowers."""
    rng = random.Random("marguerite")
    green = "#5f8a55"
    tones = (_tint(green, 0.24), green, _shade(green, 0.2))
    flower = f"daisy-{fill.base.lstrip('#')}"
    sprig = "M0,16 L-3,7 L-13,3 L-4,0 L-11,-9 L-2,-7 L0,-20 L2,-7 L11,-9 L4,0 L13,3 L3,7 Z"
    drawn = [
        _daisy(flower, paint, fill.base),
        *[f'<g id="daisy-leaf-{i}">{_path(sprig, tone, 0.9, "", _shade(green, 0.55))}</g>' for i, tone in enumerate(tones)],
    ]
    dome = "M38,146 C38,76 110,26 200,26 C290,26 362,76 362,146 C362,216 290,270 200,270 C110,270 38,216 38,146 Z"

    def leaf(x: float, y: float) -> str:
        turn = math.degrees(math.atan2(y - 250, x - 200)) + 90 + 30 * (rng.random() - 0.5)
        tone = min(2, int((x - 30) / 150 + rng.random() * 0.8))
        return f'<use href="#daisy-leaf-{tone}" transform="translate({x:.0f} {y:.0f}) rotate({turn:.0f})"/>'

    def at(across: float, tall: float, far: float, a: float) -> tuple[float, float]:
        return 200 + across * far * math.cos(a), 146 + tall * far * math.sin(a)

    # a fringe of leaves round the dome, then the leaves over it
    leaves = [leaf(*at(162, 120, 1, 2 * math.pi * k / 44)) for k in range(44)]
    leaves += [leaf(*at(158, 112, math.sqrt(rng.random()), rng.random() * 2 * math.pi)) for _ in range(150)]
    heads: list[tuple[float, float]] = []
    for _ in range(3000):
        x, y = at(152, 106, math.sqrt(rng.random()), rng.random() * 2 * math.pi)
        if all(math.hypot(x - hx, y - hy) > 36 for hx, hy in heads):
            heads.append((x, y))
    heads.sort(key=lambda p: p[1])
    clay = "#b8643c"
    tag = rounded([(222, 286), (280, 286), (280, 362), (222, 362)], 5)
    return [
        light("mound-light", 0.24, 0.36),
        f"<defs>{''.join(drawn)}</defs>",
        _shadow(200, 384, 100),
        *pot(200, 262, 386, 108, 78, clay, 24),
        _path(dome, _shade(green, 0.34), 1.6),
        *leaves,
        washed(dome, "mound-light"),
        # those high on the dome are seen the more from the side
        *[
            f'<use class="flower" href="#{flower}" transform="translate({x:.1f} {y:.1f}) rotate({(x - 200) * 0.16:.0f}) scale(1 {0.72 + 0.24 * (y - 30) / 230:.2f})"/>'
            for x, y in heads
        ],
        # the nursery's label, in the pot
        _path(tag, "#fdfcf8", 1.8),
        _path(rounded([(227, 291), (275, 291), (275, 336), (227, 336)], 3), _tint(LEAF, 0.35), 0.8),
        f'<use href="#{flower}" transform="translate(251 313) scale(.76)"/>',
        _line("M230,346 L272,346 M230,354 L260,354", 2.2, ' stroke-opacity=".6"'),
        _highlight("M112,302 L128,364", 6, 0.35),
    ]


DRAWINGS = {
    "bulb net": bulb_net,
    "bulb sack": bulb_sack,
    "bulb tin": bulb_tin,
    "bulb pot": bulb_pot,
    "carrot seeds": carrot_seeds,
    "pumpkin seeds": pumpkin_seeds,
    "daisy pot": daisy_pot,
}
