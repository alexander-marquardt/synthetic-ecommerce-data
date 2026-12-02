"""Small goods whose names borrow a clothing noun (gen#326): shapes for the class-8 decoys.

Shoe laces, a suit carrier, a coat stand, sofa cover and throw, a wash bag, cable ties, jumper
cables, a bike pump and a foot pump: each is the real product, drawn as itself, so a decoy's
tile never shows the garment its title names. Every shape takes the record's fill as its main
color. The laces, jump leads, pumps, hook rail, coat stand and hangers are drawn filled, lit and
shaded, to half the product area or more, the coat stand to its own floor (gen#1212):
docs/retail-prototype/goods-fill-1212.md.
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


def garment_bag(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A long zipped suit carrier with a hanging hook and a clear window."""
    return [
        _path("M110,96 Q200,76 290,96 L304,334 Q200,352 96,334 Z", paint),
        _line("M200,84 L200,52 C200,30 228,30 228,46", 6),
        _line("M200,96 L200,338", 3, ' stroke-dasharray="6 4"'),
        f'<rect x="132" y="150" width="56" height="90" rx="6" fill="#eef3f6" fill-opacity=".8" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        f'<rect x="196" y="190" width="8" height="26" rx="3" fill="{METAL}" stroke="{INK}" stroke-width="1"/>',
    ]


def mesh_bag(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A zipped mesh wash bag, a diamond weave over its body."""
    body = "M104,120 L296,120 L316,334 Q200,352 84,334 Z"
    weave = " ".join(f"M{90 + 20 * i},{128} L{70 + 20 * i},{340}" for i in range(14))
    weave += " " + " ".join(f"M{84},{150 + 24 * j} L{316},{150 + 24 * j}" for j in range(8))
    return [
        _path(body, _tint(fill.base, 0.55) if fill.base.startswith("#") else paint),
        _line(weave, 1.2, ' stroke-opacity=".5"', _shade(fill.base, 0.2)),
        _path("M104,120 L296,120 L296,146 L104,146 Z", paint, LW_DETAIL),
        f'<rect x="268" y="124" width="14" height="30" rx="4" fill="{METAL}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
    ]


def sofa_cover(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A stretch cover fitted over a sofa: back, arms and a gathered skirt along the hem."""
    skirt = "M70,272 Q86,300 102,272 Q118,300 134,272 Q150,300 166,272 Q182,300 198,272 Q214,300 230,272 Q246,300 262,272 Q278,300 294,272 Q310,300 326,272"
    return [
        _path("M92,110 Q200,92 308,110 L314,226 L86,226 Z", paint),
        _path("M52,176 Q52,150 78,150 L96,150 L96,282 L52,282 Z", _shade(fill.base, 0.12)),
        _path("M348,176 Q348,150 322,150 L304,150 L304,282 L348,282 Z", _shade(fill.base, 0.12)),
        _path("M96,226 L304,226 L304,282 L96,282 Z", paint),
        _line(skirt, 3),
        _line("M200,226 L200,282", 1.4, ' stroke-dasharray="4 3"'),
    ]


def throw(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A woven throw laid flat, banded at each end, with a tassel fringe."""
    out = [_path("M64,116 L336,116 L336,296 L64,296 Z", paint)]
    for y in (140, 272):
        out.append(
            f'<rect x="64" y="{y}" width="272" height="12" fill="{_shade(fill.base, 0.25)}" stroke="{INK}" stroke-width="1"/>'
        )
    fringe = (
        " ".join(f"M{x},296 L{x - 2},{322}" for x in range(72, 336, 12))
        + " "
        + " ".join(f"M{x},116 L{x - 2},{92}" for x in range(72, 336, 12))
    )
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
    "sofa_cover": sofa_cover,
    "throw": throw,
}
register(SHAPES)
