"""Small goods whose names borrow a clothing noun (gen#326): shapes for the class-8 decoys.

Shoe laces, a suit carrier, a coat stand, sofa cover and throw, a wash bag, cable ties, jumper
cables, a bike pump and a foot pump: each is the real product, drawn as itself, so a decoy's
tile never shows the garment its title names. Every shape takes the record's fill as its main
color. The laces, jump leads, pumps, hook rail, coat stand and hangers, and the wash bag, cable
grip, sofa cover, garment bag and throw, are drawn filled, lit and shaded, to half the product
area or more, the coat stand to its own floor (gen#1212): docs/retail-prototype/goods-fill-1212.md.
"""

# ruff: noqa: E501 -- SVG path data, as the other kit files
from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

METAL = "#c9ced3"


def _dark(color: str) -> bool:
    """A color too dark for iron fittings to show on it (a black lead, a black rail)."""
    if not color.startswith("#") or len(color) != 7:
        return False
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.299 * r + 0.587 * g + 0.114 * b < 80


def _circle(cx: float, cy: float, r: float, sweep: int = 0) -> str:
    """A circle as two arcs, drawn one way (``sweep`` 0) or the other (1)."""
    return (
        f"M{cx + r:.1f},{cy:.1f} A{r:.1f},{r:.1f} 0 1 {sweep} {cx - r:.1f},{cy:.1f} "
        f"A{r:.1f},{r:.1f} 0 1 {sweep} {cx + r:.1f},{cy:.1f} Z"
    )


def _ring(cx: float, cy: float, inner: float, outer: float) -> str:
    """An annulus: the outer circle one way and the hole the other, so the hole stays unpainted."""
    return f"{_circle(cx, cy, outer)} {_circle(cx, cy, inner, 1)}"


def _crescent(cx: float, cy: float, r: float) -> str:
    """The lower right crescent of a disk, away from a light at the upper left: its shade."""
    return f"{_circle(cx, cy, r)} {_circle(cx - 0.17 * r, cy - 0.17 * r, 0.72 * r, 1)}"


def _curve(p0: tuple, c: tuple, p1: tuple, n: int = 12) -> list[tuple[float, float]]:
    """The quadratic curve from ``p0`` to ``p1`` pulled toward ``c``, as ``n + 1`` points."""
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, d = (1 - t) ** 2, 2 * t * (1 - t), t * t
        out.append((a * p0[0] + b * c[0] + d * p1[0], a * p0[1] + b * c[1] + d * p1[1]))
    return out


def _band(pts: list[tuple[float, float]], w0: float, w1: float | None = None) -> str:
    """A filled band along the polyline ``pts``, ``w0`` wide at its start and ``w1`` at its end:
    a cable, an arm or a leg as an outline, so it paints its area (a stroke paints none)."""
    w1 = w0 if w1 is None else w1
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        n = math.hypot(bx - ax, by - ay) or 1.0
        w = (w0 + (w1 - w0) * i / max(len(pts) - 1, 1)) / 2
        nx, ny = -(by - ay) / n * w, (bx - ax) / n * w
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    ring = left + right[::-1]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in ring) + " Z"


def _coil(cx: float, cy: float, r: float, paint: str, fill: Fill, hole: float = 9.0) -> list[str]:
    """A cord wound flat into a tight coil: its turns, a gloss to the upper left and a shade to
    the lower right."""
    turns = " ".join(
        f"M{cx + k:.1f},{cy:.1f} A{k:.1f},{k:.1f} 0 1 0 {cx - k:.1f},{cy:.1f} "
        f"A{k:.1f},{k:.1f} 0 1 0 {cx + k:.1f},{cy:.1f}"
        for k in range(int(hole) + 12, int(r) - 4, 11)
    )
    k = r * 0.8
    return [
        _path(_ring(cx, cy, hole, r), paint),
        _line(turns, 1.6, ' stroke-opacity=".7"', _shade(fill.base, 0.45)),
        _dim(_crescent(cx, cy, r), 0.22),
        _lit(_ring(cx, cy, 0.55 * r, 0.75 * r), 0.16),
        _highlight(
            f"M{cx - k:.1f},{cy - 0.25 * r:.1f} A{k:.1f},{k:.1f} 0 0 1 {cx - 0.25 * r:.1f},{cy - k:.1f}",
            5,
            0.55,
        ),
    ]


def _aglet(x: float, y: float, angle: float) -> str:
    """A lace's metal tip at ``(x, y)``, pointing ``angle`` degrees from the x axis."""
    return (
        f'<g transform="rotate({angle:g} {x:.1f} {y:.1f})">'
        f"{_path(f'M{x:.1f},{y - 7:.1f} L{x + 30:.1f},{y - 5:.1f} L{x + 30:.1f},{y + 5:.1f} L{x:.1f},{y + 7:.1f} Z', METAL, LW_DETAIL)}"
        f"</g>"
    )


def shoe_laces(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A pair of laces as sold, each wound flat into a coil, its free end out with a metal tip
    (gen#1212: the coils fill the product area)."""
    out = []
    for (cx, cy), tail, tip in (
        ((262, 240), [(346, 196), (368, 140), (352, 74)], ((352, 74), -100)),
        ((138, 150), [(54, 196), (34, 262), (56, 318)], ((56, 318), 70)),
    ):
        out += [_path(_band(_curve(*tail), 13), paint, LW_DETAIL), *_coil(cx, cy, 104, paint, fill)]
        out.append(_aglet(tip[0][0], tip[0][1], tip[1]))
    return out


def cable_ties(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A bundle of cable ties, ratchet heads at the top, held by a band."""
    out = []
    for i in range(7):
        x = 128 + 24 * i
        out += [
            _path(f"M{x},96 L{x + 12},96 L{x + 12},330 L{x},330 Z", paint, 2),
            _path(
                f"M{x - 2},84 L{x + 14},84 L{x + 14},108 L{x - 2},108 Z", _shade(fill.base, 0.2), 2
            ),
        ]
    out.append(_path("M112,214 L296,214 L296,244 L112,244 Z", "#f4f1ea", LW_DETAIL))
    return out


def _clamp(x: float, y: float, angle: float, grip: str) -> str:
    """A crocodile clamp whose lead enters at ``(x, y)``, its jaws pointing ``angle`` degrees
    from straight down: the colored grips, then the copper-toothed metal jaws."""
    parts = [
        _path(
            f"M{x - 22:.1f},{y:.1f} L{x + 22:.1f},{y:.1f} L{x + 20:.1f},{y + 62:.1f} L{x - 20:.1f},{y + 62:.1f} Z",
            grip,
        ),
        _lit(
            f"M{x - 18:.1f},{y + 4:.1f} L{x - 8:.1f},{y + 4:.1f} L{x - 8:.1f},{y + 58:.1f} L{x - 16:.1f},{y + 58:.1f} Z",
            0.35,
        ),
        _dim(
            f"M{x + 8:.1f},{y + 4:.1f} L{x + 20:.1f},{y + 4:.1f} L{x + 18:.1f},{y + 58:.1f} L{x + 8:.1f},{y + 58:.1f} Z",
            0.25,
        ),
        _path(
            f"M{x - 18:.1f},{y + 62:.1f} L{x + 18:.1f},{y + 62:.1f} L{x + 7:.1f},{y + 112:.1f} L{x - 7:.1f},{y + 112:.1f} Z",
            METAL,
            LW_DETAIL,
        ),
        _line(
            f"M{x - 12:.1f},{y + 76:.1f} L{x + 12:.1f},{y + 76:.1f} M{x - 10:.1f},{y + 90:.1f} L{x + 10:.1f},{y + 90:.1f}",
            2,
            "",
            "#b87333",
        ),
    ]
    return f'<g transform="rotate({angle:g} {x:.1f} {y:.1f})">{"".join(parts)}</g>'


def jumper_cables(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A pair of jump leads as sold, the two heavy leads wound together into one coil, a red and a
    black clamp at each end laid over its front (gen#1212: the coil fills the product area). One
    lead is the record's color, the other red or black, whichever it is not."""
    other = "#c8322b" if _dark(fill.base) else "#26262a"
    cx, cy = 200, 168
    out = [_path(_ring(cx, cy, 108, 146), paint)]
    out += _coil(cx, cy, 146, paint, fill, hole=108)[1:2]
    out += [_path(_ring(cx, cy, 62, 108), other, LW_DETAIL)]
    out += [
        _dim(_crescent(cx, cy, 146), 0.2),
        _lit(_ring(cx - 40, cy - 40, 70, 82), 0.28),
        _highlight(
            f"M{cx - 126:.1f},{cy - 30:.1f} Q{cx - 99:.1f},{cy - 99:.1f} {cx - 30:.1f},{cy - 126:.1f}", 6, 0.55
        ),
    ]
    for x, y, a, grip in (
        (112, 248, 32, "#c8322b"),
        (150, 262, 12, "#26262a"),
        (250, 262, -12, "#c8322b"),
        (288, 248, -32, "#26262a"),
    ):
        out.append(_clamp(x, y, a, grip))
    return out


#: The black plastic of a pump's handle, foot and pedal.
PLASTIC = "#2f3237"


def pump(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A bike floor pump: the barrel in the record's color between a T handle and a broad foot, a
    pressure gauge at its side and the hose up to its head (gen#1212: drawn large, so it fills
    the product area)."""
    return [
        ground_shadow.ellipse(200, 350, 170, 9),
        _path("M36,330 Q36,314 58,312 L342,312 Q364,314 364,330 L364,344 L36,344 Z", PLASTIC),
        _lit("M48,318 L352,318 L352,326 L48,326 Z", 0.3),
        f'<rect x="134" y="96" width="132" height="222" fill="{paint}" stroke="{INK}" stroke-width="{LW}"/>',
        _lit("M146,100 L176,100 L176,314 L146,314 Z", 0.32),
        _dim("M228,100 L264,100 L264,314 L228,314 Z", 0.22),
        f'<rect x="124" y="294" width="152" height="26" rx="6" fill="{PLASTIC}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<rect x="126" y="82" width="148" height="22" rx="6" fill="{PLASTIC}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<rect x="191" y="62" width="18" height="24" fill="{METAL}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<rect x="36" y="30" width="328" height="44" rx="22" fill="{PLASTIC}" stroke="{INK}" stroke-width="{LW}"/>',
        _highlight("M62,40 L338,40", 5, 0.45),
        _path(_band(_curve((134, 300), (70, 250), (92, 120)), 14), PLASTIC, LW_DETAIL),
        f'<rect x="80" y="96" width="26" height="34" rx="5" fill="{METAL}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _path(_circle(282, 254, 62), METAL),
        _path(_circle(282, 254, 50), "#f6f4ee", LW_DETAIL),
        _line("M282,254 L314,228 M244,254 L252,254 M282,216 L282,224 M320,254 L312,254", 2.4),
        _dim(_crescent(282, 254, 62), 0.18),
    ]


def foot_pump(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A foot pump seen from in front, above and to the right: a ribbed pedal on top of the
    pleated bellows in the record's color, a base below, a gauge in the pedal and the hose
    coiled at its side (gen#1212: a foot pump is not a bike pump)."""
    side = _shade(fill.base, 0.25) if fill.base.startswith("#") else PLASTIC
    pleats = (
        "M40,196 "
        + " ".join(f"L{52 if i % 2 else 40},{196 + 14 * i}" for i in range(1, 9))
        + " L40,312"
    )
    right = " ".join(f"L{278 if i % 2 else 290},{312 - 14 * i}" for i in range(1, 9))
    return [
        ground_shadow.ellipse(214, 346, 176, 10),
        _path("M40,312 L290,312 L364,252 L364,278 L290,338 L40,338 Z", PLASTIC),
        _dim("M290,312 L364,252 L364,278 L290,338 Z", 0.3),
        _path("M290,196 L364,136 L364,252 L290,312 Z", side),
        _path(f"{pleats} L290,312 {right} Z", paint),
        _line(
            " ".join(f"M50,{210 + 14 * i} L282,{210 + 14 * i}" for i in range(0, 8, 2)),
            1.4,
            ' stroke-opacity=".6"',
            INK,
        ),
        _line(
            " ".join(f"M290,{210 + 14 * i} L364,{150 + 14 * i}" for i in range(0, 8, 2)),
            1.4,
            ' stroke-opacity=".6"',
            INK,
        ),
        _lit("M54,200 L112,200 L112,308 L54,308 Z", 0.3),
        _path("M36,178 L294,178 L294,198 L36,198 Z", PLASTIC),
        _path("M294,178 L368,118 L368,138 L294,198 Z", PLASTIC),
        _dim("M294,178 L368,118 L368,138 L294,198 Z", 0.3),
        _path("M36,178 L110,118 L368,118 L294,178 Z", PLASTIC),
        _lit("M36,178 L110,118 L200,118 L126,178 Z", 0.2),
        _line(
            " ".join(f"M{70 + 30 * i},178 L{144 + 30 * i},118" for i in range(5)),
            2.2,
            ' stroke-opacity=".7"',
            "#55595f",
        ),
        f'<ellipse cx="264" cy="148" rx="32" ry="22" fill="{METAL}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<ellipse cx="264" cy="148" rx="24" ry="16" fill="#f6f4ee" stroke="{INK}" stroke-width="1"/>',
        _line("M264,148 L280,140", 2),
        _path(_band(_curve((330, 280), (380, 330), (300, 340)), 10), PLASTIC, LW_DETAIL),
    ]


def _iron(fill: Fill) -> str:
    """Hooks on a dark rail are polished metal; on a light one, dark iron."""
    return METAL if _dark(fill.base) else "#3a3d42"


def _robe_hook(x: float, top: float, iron: str) -> list[str]:
    """A robe hook screwed to the rail's front at ``top``: a plate, a long arm curling up to a
    ball tip at the bottom, lit on its left."""
    h = 150
    arm = (
        f"M{x - 13},{top} L{x - 13},{top + h} Q{x - 13},{top + h + 36} {x + 21},{top + h + 36} "
        f"Q{x + 55},{top + h + 36} {x + 55},{top + h} L{x + 55},{top + h - 24} L{x + 31},{top + h - 24} "
        f"L{x + 31},{top + h} Q{x + 31},{top + h + 12} {x + 21},{top + h + 12} "
        f"Q{x + 13},{top + h + 12} {x + 13},{top + h} L{x + 13},{top} Z"
    )
    return [
        _path(arm, iron),
        _dim(
            f"M{x + 2},{top + 6} L{x + 12},{top + 6} L{x + 12},{top + h} L{x + 2},{top + h} Z", 0.3
        ),
        _highlight(f"M{x - 6},{top + 30} L{x - 6},{top + h - 6}", 4, 0.5),
        _path(_circle(x + 43, top + h - 30, 15), iron, LW_DETAIL),
        _lit(_circle(x + 39, top + h - 34, 5), 0.5),
        f'<rect x="{x - 22}" y="{top - 22}" width="44" height="44" rx="10" fill="{iron}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _path(_circle(x, top, 5), METAL, 1),
    ]


def hook_rail(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A wall rail of four robe hooks: a board with a bevelled top and bottom edge, screwed to the
    wall at each end, the hooks hanging well below it (gen#1212: they fill the product area)."""
    iron = _iron(fill)
    out = [
        f'<rect x="36" y="52" width="328" height="120" rx="8" fill="{paint}" stroke="{INK}" stroke-width="{LW}"/>',
        _lit("M40,56 L360,56 L360,92 L40,92 Z", 0.3),
        _path(
            "M38,150 L362,150 L362,170 L38,170 Z",
            _shade(fill.base, 0.25) if fill.base.startswith("#") else paint,
            LW_DETAIL,
        ),
        _dim("M38,150 L362,150 L362,170 L38,170 Z", 0.2),
        _path(_circle(56, 112, 6), METAL, 1),
        _path(_circle(344, 112, 6), METAL, 1),
    ]
    for x in (92, 164, 236, 308):
        out += _robe_hook(x - 12, 118, iron)
    return out


def coat_stand(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A bentwood coat stand: a turned pole on three curved legs, four arms curling down to
    knobbed tips near its top, lit on its left (gen#1212: drawn to the product area's height; a
    pole cannot fill half of it, so its test names its own floor)."""
    dark = _shade(fill.base, 0.25) if fill.base.startswith("#") else paint
    out = [ground_shadow.ellipse(200, 352, 168, 9)]
    for dx in (-1, 1):
        foot = (200 + dx * 152, 346)
        out += [
            _path(
                _band(_curve((200 + dx * 8, 292), (200 + dx * 110, 280), foot), 28, 20),
                dark,
                LW_DETAIL,
            ),
            f'<ellipse cx="{foot[0]:.1f}" cy="{foot[1] + 2:.1f}" rx="18" ry="8" fill="{dark}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        ]
    for dx, y, reach in ((-1, 92, 150), (1, 92, 150), (-1, 132, 116), (1, 132, 116)):
        tip = (200 + dx * reach, y + 62)
        out += [
            _path(
                _band(_curve((200, y), (200 + dx * reach, y - 18), tip), 26, 20), paint, LW_DETAIL
            ),
            _dim(
                _band(
                    _curve((200, y + 6), (200 + dx * reach, y - 10), (tip[0], tip[1] + 2)), 10, 8
                ),
                0.2,
            ),
            _path(_circle(tip[0], tip[1], 14), dark, LW_DETAIL),
        ]
    out += [
        _path(_band([(200, 70), (200, 314)], 40, 44), paint),
        _lit("M186,74 L196,74 L196,310 L186,312 Z", 0.35),
        _dim("M206,74 L218,74 L220,312 L206,312 Z", 0.25),
        _path(_band([(200, 296), (200, 344)], 30, 22), dark, LW_DETAIL),
        f'<ellipse cx="200" cy="348" rx="16" ry="7" fill="{dark}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _path(_circle(200, 58, 24), paint),
        _lit(_circle(192, 50, 8), 0.4),
        f'<rect x="174" y="240" width="52" height="20" rx="6" fill="{dark}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
    ]
    return out


def hangers(paint: str, fill: Fill, label: str | None, nested: str = "5") -> list[str]:
    """Coat hangers as a pack holds them, five nested unless told otherwise: each a pair of broad
    shoulders sloping from a neck to rounded ends, over a bar, on a metal hook, its top lit and its
    underside shaded (gen#1212: the stack fills the product area)."""
    n = int(nested)
    gap = 34
    t0 = 196 - (124 + gap * (n - 1)) / 2 + 24
    bar = _shade(fill.base, 0.12) if fill.base.startswith("#") else paint
    out = []
    for k in range(n):
        t = t0 + gap * k
        top = f"M40,{t + 96:.1f} Q120,{t + 12:.1f} 200,{t:.1f} Q280,{t + 12:.1f} 360,{t + 96:.1f}"
        under = f"Q280,{t + 50:.1f} 200,{t + 40:.1f} Q120,{t + 50:.1f} 52,{t + 128:.1f}"
        arms = f"{top} Q374,{t + 112:.1f} 348,{t + 128:.1f} {under} Q26,{t + 112:.1f} 40,{t + 96:.1f} Z"
        out += [
            _path(_band(_curve((200, t + 6), (200, t - 40), (228, t - 30)), 7), METAL, 1.2),
            f'<rect x="52" y="{t + 116:.1f}" width="296" height="14" rx="4" fill="{bar}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
            f'<g class="hanger">{_path(arms, paint)}</g>',
            _lit(
                f"{top} L346,{t + 104:.1f} Q280,{t + 26:.1f} 200,{t + 16:.1f} Q120,{t + 26:.1f} 54,{t + 104:.1f} Z",
                0.32,
            ),
            _dim(
                f"M348,{t + 128:.1f} {under} L60,{t + 116:.1f} Q120,{t + 40:.1f} 200,{t + 30:.1f} Q280,{t + 40:.1f} 340,{t + 116:.1f} Z",
                0.28,
            ),
            f'<rect x="188" y="{t - 2:.1f}" width="24" height="18" rx="5" fill="{METAL}" stroke="{INK}" stroke-width="1"/>',
        ]
    return out


def _tube(pts: list[tuple[float, float]], widths: list[float]) -> str:
    """A filled band along ``pts`` whose width at each point is the matching ``widths`` entry."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        n = math.hypot(bx - ax, by - ay) or 1.0
        nx, ny = -(by - ay) / n * widths[i] / 2, (bx - ax) / n * widths[i] / 2
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    ring = left + right[::-1]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in ring) + " Z"


def _offset(pts: list[tuple[float, float]], d: float) -> list[tuple[float, float]]:
    """The polyline ``pts`` moved ``d`` along its left normal (its right for a negative ``d``)."""
    out = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        n = math.hypot(bx - ax, by - ay) or 1.0
        out.append((x - (by - ay) / n * d, y + (bx - ax) / n * d))
    return out


def _poly(pts: list[tuple[float, float]]) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def _diamonds(x0: float, y0: float, x1: float, y1: float, step: float) -> str:
    """A diamond weave of lines at 45 degrees, clipped to the box ``(x0, y0)``-``(x1, y1)``."""
    out = []
    for sign in (1, -1):
        c = -(x1 - x0) - (y1 - y0)
        while c < (x1 - x0) + (y1 - y0):
            # The line y - y0 = sign * (x - x0) + c, clipped to the box.
            pts = []
            for x in (x0, x1):
                y = y0 + sign * (x - x0) + c
                if y0 <= y <= y1:
                    pts.append((x, y))
            for y in (y0, y1):
                x = x0 + sign * (y - y0 - c)
                if x0 <= x <= x1:
                    pts.append((x, y))
            pts = sorted(set(pts))
            if len(pts) >= 2 and pts[0] != pts[-1]:
                out.append(f"M{pts[0][0]:.1f},{pts[0][1]:.1f} L{pts[-1][0]:.1f},{pts[-1][1]:.1f}")
            c += step
    return " ".join(out)


def garment_bag(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A long zipped suit carrier hanging from its hook: shoulders sloped over the hanger inside, a
    gusset down its side for more than one suit, a clear window, a zip down its front and a name
    tag (gen#1212: drawn to the product area's height, so it fills half of it)."""
    side = _shade(fill.base, 0.22)
    front = "M196,58 Q226,60 286,108 Q298,118 298,134 L300,354 L92,354 L94,134 Q94,118 106,108 Q166,60 196,58 Z"
    return [
        _path(_band(_curve((196, 62), (196, 20), (230, 34)), 7), METAL, 1.2),
        _path("M286,108 Q322,124 334,140 L340,338 L300,354 L298,134 Q298,118 286,108 Z", side),
        _dim("M298,126 Q326,132 334,140 L340,338 L300,354 Z", 0.14),
        _path(front, paint),
        _lit("M106,108 Q136,82 160,70 L160,354 L92,354 L94,134 Q94,118 106,108 Z", 0.3),
        _dim("M254,80 Q272,92 286,108 Q298,118 298,134 L300,354 L254,354 Z", 0.16),
        _dim("M93,320 L299,320 L300,354 L92,354 Z", 0.14),
        _line("M234,72 L240,348", 3, ' stroke-dasharray="6 4"'),
        f'<rect x="230" y="104" width="12" height="28" rx="4" fill="{METAL}" stroke="{INK}" stroke-width="1"/>',
        f'<rect x="122" y="102" width="92" height="120" rx="10" fill="#eef3f6" fill-opacity=".8" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _path("M150,106 L168,150 L186,106 Z", "#ffffff", LW_DETAIL),
        _path("M136,106 L150,106 L168,150 L160,218 L136,218 Z M200,106 L186,106 L168,150 L176,218 L200,218 Z", "#3d4654", LW_DETAIL),
        _highlight("M130,116 L130,210", 4, 0.6),
        f'<rect x="120" y="284" width="60" height="22" rx="3" fill="#f4f1ea" stroke="{INK}" stroke-width="1"/>',
    ]


def mesh_bag(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A zipped mesh wash bag standing filled: a soft square body of open diamond weave inside a
    bound edge, a zip across its top (gen#1212: drawn large, lit and shaded, so it fills the
    product area)."""
    mesh = _tint(fill.base, 0.55) if fill.base.startswith("#") else paint
    body = "M58,92 Q200,78 342,92 Q358,220 346,344 Q200,356 54,344 Q42,220 58,92 Z"
    inner = "M74,122 Q200,112 326,122 Q338,224 330,330 Q200,340 70,330 Q62,224 74,122 Z"
    return [
        ground_shadow.ellipse(200, 348, 158, 9),
        _path(body, paint),
        _path(inner, mesh, LW_DETAIL),
        _line(_diamonds(80, 128, 322, 326, 22), 1.2, ' stroke-opacity=".55"', _shade(fill.base, 0.3)),
        _lit("M74,122 Q200,112 290,118 Q170,196 71,306 Q62,200 74,122 Z", 0.32),
        _dim("M327,140 Q338,240 330,330 Q200,340 90,333 Q252,284 327,140 Z", 0.12),
        _path("M58,92 Q200,78 342,92 L340,118 Q200,104 60,118 Z", _shade(fill.base, 0.18), LW_DETAIL),
        _line("M70,105 Q200,92 330,105", 3, ' stroke-dasharray="3 3"'),
        f'<rect x="290" y="96" width="16" height="36" rx="5" fill="{METAL}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _highlight("M80,98 Q160,88 236,88", 4, 0.5),
    ]


def cable_grip(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A cable pulling grip (a "cable sock"): a woven steel mesh tube, a pulling eye at its closed
    end and its open mouth over a cable end, laid bent in a U (gen#1212: no longer the wash bag's
    drawing; bent, its true outline fills half of the product area)."""
    cx, cy, r = 200, 204, 110
    left = [(cx - r, 74 + 8 * k) for k in range(17)]
    arc = [
        (cx - r * math.cos(math.pi * k / 24), cy + r * math.sin(math.pi * k / 24))
        for k in range(1, 24)
    ]
    right = [(cx + r, cy - 8 * k) for k in range(15)]
    pts = left + arc + right
    widths = [min(30 + 8 * i, 96) for i in range(len(pts))]
    widths[-4:] = [100, 104, 108, 112]
    reach = [w / 2 - 6 for w in widths]
    side = [_offset(pts, reach[i])[i] for i in range(len(pts))], [_offset(pts, -reach[i])[i] for i in range(len(pts))]
    zig = [side[(i // 2) % 2][i] for i in range(0, len(pts), 2)]
    zag = [side[1 - (i // 2) % 2][i] for i in range(0, len(pts), 2)]
    tip = right[-1]
    return [
        ground_shadow.ellipse(200, 352, 168, 8),
        _path(_ring(cx - r, 50, 13, 26), METAL, LW_DETAIL),
        _path(f"M{tip[0] - 26:.1f},{tip[1] + 12:.1f} L{tip[0] - 26:.1f},32 L{tip[0] + 26:.1f},32 L{tip[0] + 26:.1f},{tip[1] + 12:.1f} Z", PLASTIC),
        _lit(f"M{tip[0] - 20:.1f},36 L{tip[0] - 8:.1f},36 L{tip[0] - 8:.1f},{tip[1]:.1f} L{tip[0] - 20:.1f},{tip[1]:.1f} Z", 0.3),
        f'<rect x="{tip[0] - 14:.1f}" y="30" width="28" height="10" fill="#b87333" stroke="{INK}" stroke-width="1"/>',
        _path(_tube(pts, widths), paint),
        _line(f"{_poly(zig)} {_poly(zag)}", 1.2, ' stroke-opacity=".5"', _shade(fill.base, 0.4)),
        _lit(_tube(_offset(pts, 22)[5:], [30] * (len(pts) - 5)), 0.3),
        _dim(_tube(_offset(pts, -24)[5:], [32] * (len(pts) - 5)), 0.24),
        _highlight(_poly(_offset(pts, 30)[6:-6]), 4, 0.5),
        f'<rect x="{tip[0] - 56:.1f}" y="{tip[1] - 8:.1f}" width="112" height="16" rx="5" fill="{METAL}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
    ]


def sofa_cover(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A stretch cover fitted over a sofa, so the sofa is drawn wearing it: back cushions, arms and
    seat under the one fabric, a gathered skirt along the hem (gen#1212: lit and shaded, drawn to
    the product area's width)."""
    hem = _shade(fill.base, 0.15)
    waves = " ".join(f"Q{x + 12},342 {x},328" for x in range(344, 32, -24))
    return [
        ground_shadow.ellipse(200, 346, 178, 9),
        _path("M64,80 Q200,58 336,80 L342,216 L58,216 Z", paint),
        _lit("M68,84 Q200,64 332,84 L334,120 Q200,100 66,120 Z", 0.3),
        _dim("M60,190 L340,190 L342,216 L58,216 Z", 0.2),
        _line("M200,72 L200,214", 1.4, ' stroke-dasharray="4 3"'),
        _path("M28,182 Q28,146 66,146 L106,146 L106,306 L28,306 Z", paint),
        _path("M372,182 Q372,146 334,146 L294,146 L294,306 L372,306 Z", paint),
        _lit("M34,180 Q34,154 66,154 L100,154 L100,176 Z", 0.3),
        _lit("M366,180 Q366,154 334,154 L300,154 L300,176 Z", 0.18),
        _dim("M28,210 L58,210 L58,306 L28,306 Z", 0.12),
        _dim("M342,182 L372,182 L372,306 L342,306 Z", 0.22),
        _path("M106,216 L294,216 L294,306 L106,306 Z", paint),
        _lit("M108,218 L292,218 L292,244 L108,244 Z", 0.24),
        _dim("M106,262 L294,262 L294,306 L106,306 Z", 0.2),
        _line("M200,216 L200,306", 1.4, ' stroke-dasharray="4 3"'),
        _path(f"M28,302 L372,302 L368,328 {waves} L28,328 Z", hem),
        _dim(f"M28,318 L372,318 L368,328 {waves} L28,328 Z", 0.18),
    ]


def throw(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A woven throw as sold, folded into a stack of layers: the top fold lit, each layer's
    rounded edge shaded under it, a woven stripe across it and its tassels hanging over the front
    (gen#1212: drawn to the product area's width, so it fills it)."""
    stripe = _shade(fill.base, 0.3)

    def back(x: float) -> float:
        return 84 + (x - 44) * 232 / 312

    out = [ground_shadow.ellipse(200, 340, 176, 9)]
    out.append(_path("M84,92 L316,92 L356,168 L44,168 Z", paint))
    for i in range(4):
        y = 168 + 40 * i
        out += [
            _path(f"M44,{y} L356,{y} Q364,{y + 20} 356,{y + 40} L44,{y + 40} Q36,{y + 20} 44,{y} Z", paint, LW_DETAIL),
            _dim(f"M42,{y + 22} L358,{y + 22} Q362,{y + 32} 356,{y + 40} L44,{y + 40} Q38,{y + 32} 42,{y + 22} Z", 0.2),
        ]
    for x in (104, 122, 262, 280):
        out += [
            _path(f"M{back(x):.1f},92 L{back(x + 10):.1f},92 L{x + 10},168 L{x},168 Z", stripe, 1),
            _path(f"M{x},168 L{x + 10},168 L{x + 10},328 L{x},328 Z", stripe, 1),
        ]
    out.append(_lit("M84,92 L316,92 L356,168 L44,168 Z", 0.3))
    out.append(_highlight("M96,100 L304,100", 4, 0.5))
    fringe = " ".join(f"M{x},170 L{x - 2},190" for x in range(52, 352, 12))
    out.append(_line(fringe, 2.4, "", _shade(fill.base, 0.1)))
    return out


SHAPES = {
    "shoe_laces": shoe_laces,
    "cable_ties": cable_ties,
    "jumper_cables": jumper_cables,
    "pump": pump,
    "foot_pump": foot_pump,
    "hook_rail": hook_rail,
    "coat_stand": coat_stand,
    "hangers": hangers,
    "garment_bag": garment_bag,
    "mesh_bag": mesh_bag,
    "cable_grip": cable_grip,
    "sofa_cover": sofa_cover,
    "throw": throw,
}
register(SHAPES)
