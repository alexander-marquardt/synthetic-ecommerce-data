"""Creams in the pack each is really sold in: an open jar or tub, or a tube (gen#1196).

Seven types share the ``moisturiser_jar`` shape. :mod:`textured_looks` gives each a look drawn here:

- ``face``: a glass jar of its line's form, opened, its lid leaning on it (:mod:`pack_looks`
  chooses the form, the lid, the emblem and the trim);
- ``eye``: a small pot with a thick clear wall, a spatula across its mouth;
- ``body``: a wide tub, its lid standing behind it;
- ``hand``: a crimped metal tube lying open, its cap beside it;
- ``foot``: a wide plastic tube standing on its flip cap;
- ``tint``: a tinted moisturiser's tube before a swipe of its shade;
- ``decant``: a travel set's empty screw-top pots, as many as its record says.

The light falls from the upper left, as in :mod:`kit_textured`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_home import GOLD, METAL, _lipstick_emblem, _text
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded
from synthetic_ecommerce_data.domains.retail.kit_textured_gifts import _round

Point = tuple[float, float]
#: One step down a side: the points it bends toward and ends at, each (half width, row).
Step = tuple[Point, ...]

#: The cream in a jar whose record does not color it.
CREAM = "#fbf3e4"
#: Clear glass and clear plastic over a pale paper.
CLEAR = "#e4eef0"
#: A round mouth seen from a little above: its depth over its width.
TILT = 0.19


def _lights() -> list[str]:
    """The gradients of the drawings here: a round wall, and a flat or gently bowed face."""
    return [_round("cream-round", 0.42, 0.34), _light("cream-face", 0.4, 0.26)]


def _oval(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as a path."""
    return (
        f"M{cx - rx:g},{cy:g} A{rx:g},{ry:g} 0 1 1 {cx + rx:g},{cy:g} "
        f"A{rx:g},{ry:g} 0 1 1 {cx - rx:g},{cy:g} Z"
    )


def _wall(cx: float, mouth: Point, side: tuple[Step, ...]) -> str:
    """A round pack's outline: ``side`` down from ``mouth`` on both sides of ``cx``, its foot bowed
    toward the viewer."""

    def step(points: Step, sign: int) -> str:
        return "LQC"[len(points) - 1] + " ".join(f"{cx + sign * x:g},{y:g}" for x, y in points)

    ends = [mouth, *(s[-1] for s in side)]
    down = " ".join(step(s, 1) for s in side)
    up = " ".join(step((*s[-2::-1], ends[i]), -1) for i, s in reversed(list(enumerate(side))))
    half, foot = ends[-1]
    bow = f"Q{cx:g},{foot + 0.22 * half:g} {cx - half:g},{foot:g}"
    return f"M{cx + mouth[0]:g},{mouth[1]:g} {down} {bow} {up} Z"


def _swirl(cx: float, cy: float, half: float, color: str) -> list[str]:
    """Cream heaped in a mouth ``2 * half`` wide at row ``cy``, turned up to a soft peak."""

    def at(dx: float, dy: float) -> str:
        return f"{cx + dx * half:.1f},{cy + dy * half:.1f}"

    heap = (
        f"M{at(-0.94, 0)} C{at(-0.9, -0.2)} {at(-0.62, -0.2)} {at(-0.52, -0.24)} "
        f"C{at(-0.42, -0.42)} {at(-0.16, -0.38)} {at(-0.06, -0.46)} "
        f"C{at(0.02, -0.54)} {at(0.1, -0.56)} {at(0.2, -0.54)} "
        f"C{at(0.12, -0.46)} {at(0.2, -0.4)} {at(0.34, -0.34)} "
        f"C{at(0.52, -0.28)} {at(0.56, -0.2)} {at(0.66, -0.17)} "
        f"C{at(0.84, -0.14)} {at(0.94, -0.08)} {at(0.94, 0)} "
        f"A{0.94 * half:.1f},{0.94 * half * TILT:.1f} 0 0 1 {at(-0.94, 0)} Z"
    )
    fold = _shade(color, 0.24)
    return [
        *_shaded(heap, color, "cream-face", LW_DETAIL),
        _line(
            f"M{at(-0.52, -0.24)} C{at(-0.3, -0.12)} {at(0.2, -0.12)} {at(0.4, -0.24)} "
            f"M{at(-0.8, -0.06)} C{at(-0.4, 0.09)} {at(0.4, 0.09)} {at(0.72, -0.08)} "
            f"M{at(-0.1, -0.42)} C{at(0, -0.34)} {at(0.1, -0.34)} {at(0.24, -0.38)}",
            2.2, "", fold,
        ),
        _highlight(f"M{at(-0.4, -0.27)} Q{at(-0.24, -0.36)} {at(-0.08, -0.38)}", 4, 0.9),
        _highlight(f"M{at(-0.76, -0.09)} Q{at(-0.62, -0.15)} {at(-0.48, -0.16)}", 4, 0.9),
    ]  # fmt: skip


def _mouth(cx: float, cy: float, half: float, wall: str, cream: str) -> list[str]:
    """An open jar's rim, the dark inside of its wall and the cream heaped in it."""
    inner = half - 9
    return [
        _path(_oval(cx, cy, half, half * TILT), _tint(wall, 0.45)),
        _path(_oval(cx, cy + 1, inner, inner * TILT), _shade(cream, 0.2), LW_DETAIL),
        *_swirl(cx, cy + 1, inner, cream),
    ]


# --------------------------------------------------------------------------
# Face cream
# --------------------------------------------------------------------------

#: A line's jar (``kit_packs.JARS`` names the same forms): its mouth and its side, on a center
#: line at 0, and the row its emblem is printed at.
FACE_JARS: dict[str, tuple[Point, tuple[Step, ...], float]] = {
    "wide": ((130, 112), (((136, 122),), ((136, 308),), ((136, 338), (106, 338))), 218),
    "tall": ((112, 92), (((118, 102),), ((118, 316),), ((118, 340), (94, 340))), 206),
    "bowl": ((142, 118), (((150, 190), (128, 262)), ((108, 326), (66, 336))), 204),
    "taper": ((146, 108), (((146, 124),), ((108, 336),)), 210),
    "footed": (
        (128, 104),
        (
            ((134, 200), (122, 256)),
            ((116, 290), (86, 296)),
            ((78, 304), (84, 318), (112, 320)),
            ((122, 324), (120, 340)),
        ),
        196,
    ),
    "squat": ((140, 146), (((152, 160),), ((152, 312),), ((152, 340), (124, 340))), 236),
    "apothecary": (
        (98, 100),
        (((98, 122),), ((150, 142), (150, 224)), ((150, 324), (92, 338))),
        212,
    ),
}
#: Where the jar stands, how much a lid leaning on it is turned away, and its largest radius.
JAR_X, TURNED, LID_MOST = 178, 0.7, 108


def _ring(r: float, color: str, width: float, cx: float = 0, cy: float = 0) -> str:
    return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="none" stroke="{color}" stroke-width="{width:g}"/>'


def _leaning_lid(top: str, right: float, foot: float, r: float, color: str, trim: str) -> list[str]:
    """A jar's lid of radius ``r`` standing on its edge at ``foot`` and leaning on the jar, its top
    toward the viewer and turned a little away: the lids of ``kit_packs.LIDS``. ``right`` is the
    column its far edge reaches."""
    cx = right - TURNED * r - 8
    marks: list[str]
    if top == "ribbed":
        notches = " ".join(
            f"M{(r - 9) * math.cos(a):.1f},{(r - 9) * math.sin(a):.1f} "
            f"L{r * math.cos(a):.1f},{r * math.sin(a):.1f}"
            for a in (2 * math.pi * k / 48 for k in range(48))
        )
        marks = [_line(notches, 1.8), _ring(r - 10, _shade(color, 0.35), 1.8)]
    elif top == "smooth":
        marks = [_ring(r - 7, trim, 9), _ring(r - 12, INK, 1.2)]
    elif top == "dome":
        marks = [
            _lit(_oval(-r * 0.2, -r * 0.24, r * 0.56, r * 0.5), 0.26),
            _ring(r - 5, trim, 7),
        ]
    elif top == "tiered":
        marks = _shaded(_oval(0, 0, r * 0.62, r * 0.62), color, "cream-face", LW_DETAIL)
    elif top == "knob":
        marks = [
            _dim(_oval(6, 6, r * 0.34, r * 0.34), 0.22),
            *_shaded(_oval(0, 0, r * 0.32, r * 0.32), trim, "cream-face", LW_DETAIL),
        ]
    else:  # low: a plain disk with a turned edge
        marks = [_ring(r - 6, _tint(color, 0.35), 2.4)]
    return [
        _dim(_oval(cx - 6, foot - 2, TURNED * r, 7), 0.16),
        f'<g transform="translate({cx:g} {foot - r:g}) scale({TURNED:g} 1)">',
        _path(_oval(12, 1, r, r - 1), _shade(color, 0.35)),
        *_shaded(_oval(0, 0, r, r), color, "cream-face"),
        *marks,
        _highlight(
            f"M{-r * 0.78:.1f},{-r * 0.1:.1f} Q{-r * 0.72:.1f},{-r * 0.6:.1f} "
            f"{-r * 0.24:.1f},{-r * 0.78:.1f}", 6, 0.6,
        ),
        "</g>",
    ]  # fmt: skip


def _ink_on(color: str) -> str:
    """The print that reads on ``color``."""
    dark = sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) < 3 * 110
    return "#f7f3ea" if dark else INK


def face(
    paint: str,
    fill: Fill,
    label: str | None,
    form: str = "wide",
    top: str = "ribbed",
    top_color: str = GOLD,
    emblem: str = "none",
    trim: str = METAL,
) -> list[str]:
    """A face cream's jar, open, with the cream turned up in it. The form, the lid, the emblem and
    the trim are its line's, as in :mod:`kit_packs`."""
    mouth, side, mark = FACE_JARS[form]
    body = _wall(JAR_X, mouth, side)
    word = label or "FACE CREAM"
    x = JAR_X - 48
    return [
        *_lights(),
        _shadow(200, 353, 160),
        *_shaded(body, paint, "cream-round"),
        # the trim at the neck, where the lid screws down
        _line(
            f"M{JAR_X - mouth[0]:g},{mouth[1] + 6:g} Q{JAR_X:g},{mouth[1] + 6 + 2 * mouth[0] * TILT:g} "
            f"{JAR_X + mouth[0]:g},{mouth[1] + 6:g}", 5, "", trim,
        ),
        *_mouth(JAR_X, mouth[1], mouth[0], fill.base, CREAM),
        *_lipstick_emblem(emblem, x, mark, trim),
        _text(x, mark + 38, word, 15, _ink_on(fill.base), ' font-weight="700" letter-spacing="1.5"'),
        _line(f"M{x - 40:g},{mark + 50:g} L{x + 40:g},{mark + 50:g}", 1.6, "", trim),
        *_leaning_lid(top, 374, 348, min(0.9 * mouth[0], LID_MOST), top_color, trim),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Eye cream
# --------------------------------------------------------------------------


def eye(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A small pot of eye cream: the cream in a cup inside a thick clear wall, a metal spatula
    across its mouth and its polished cap leaning on it."""
    cx, cream = 180, _tint(fill.base, 0.3)
    outer = _wall(cx, (138, 128), (((150, 140),), ((150, 306),), ((150, 340), (116, 340))))
    cup = _wall(cx, (122, 130), (((122, 236),), ((122, 292), (62, 292))))
    cap = _tint(_shade(fill.base, 0.12), 0.1)
    return [
        *_lights(),
        _shadow(200, 353, 164),
        _path(outer, CLEAR),
        _path(cup, paint, LW_DETAIL),
        f'<path d="{outer}" fill="url(#cream-round)"/>',
        # the light caught in the thick foot
        _lit("M86,312 Q180,348 274,312 Q250,334 180,336 Q110,334 86,312 Z", 0.75),
        _highlight("M42,152 L42,300", 5, 0.8),
        *_mouth(cx, 128, 138, CLEAR, cream),
        # the spatula, a little cream on its tip
        '<g transform="rotate(-17 230 104)">',
        *_shaded(
            "M168,98 Q186,86 212,97 L352,99 Q360,104 352,109 L212,111 Q186,122 168,110 Q162,104 168,98 Z",
            METAL,
            "cream-face",
            2,
        ),
        *_shaded(
            "M160,100 Q168,82 188,88 Q206,92 200,106 Q188,120 170,114 Q160,110 160,100 Z",
            cream,
            "cream-face",
            LW_DETAIL,
        ),
        "</g>",
        *_panel(64, 194, 138, 74, label, 30, rim=(122, 16)),
        *_leaning_lid("smooth", 374, 348, LID_MOST, cap, "#c3c9ce"),
    ]


# --------------------------------------------------------------------------
# Body cream
# --------------------------------------------------------------------------


def body(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A wide tub of body cream, open, its screw lid standing behind it."""
    cx, cream = 200, _tint(fill.base, 0.45)
    tub = _wall(cx, (156, 190), (((156, 204),), ((146, 312),), ((143, 338), (120, 338))))
    lid = _tint(fill.base, 0.72)
    grip = " ".join(
        f"M{200 + 138 * math.cos(a):.1f},{180 + 138 * math.sin(a):.1f} "
        f"L{200 + 147 * math.cos(a):.1f},{180 + 147 * math.sin(a):.1f}"
        for a in (math.pi * (1 + k / 44) for k in range(45))
    )
    return [
        *_lights(),
        _shadow(200, 353, 164),
        _path(_oval(207, 183, 148, 148), _shade(lid, 0.3)),
        *_shaded(_oval(200, 180, 148, 148), lid, "cream-face"),
        _line(grip, 1.8, ' stroke-opacity=".7"'),
        _ring(136, _shade(fill.base, 0.2), 2, 200, 180),
        _ring(112, fill.base, 5, 200, 180),
        _highlight("M80,136 Q100,76 160,56", 7, 0.8),
        *_shaded(tub, paint, "cream-round"),
        _line("M44,204 Q200,264 356,204", 2, ' stroke-opacity=".55"'),
        *_mouth(cx, 190, 156, fill.base, cream),
        *_panel(98, 246, 204, 82, label, 32, rim=(150, 22), lean=3),
        _highlight("M64,232 L70,312", 7, 0.55),
    ]


# --------------------------------------------------------------------------
# Tubes
# --------------------------------------------------------------------------


def _dollop(cx: float, foot: float, half: float, color: str) -> list[str]:
    """Cream squeezed out on the ground in a turned heap."""
    ry = half * 0.24
    return [
        _dim(_oval(cx, foot, half * 1.05, ry), 0.12),
        *_shaded(_oval(cx, foot - ry, half, ry * 1.25), color, "cream-face", LW_DETAIL),
        *_swirl(cx, foot - ry * 1.4, half * 0.94, color),
    ]


def hand(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A metal tube of hand cream lying open, its foot folded over, a ribbon of cream at its nozzle
    and its cap beside it."""
    metal = _tint(METAL, 0.2)
    tube = "M108,54 L292,54 C294,150 296,220 292,274 Q286,302 238,314 L162,314 Q114,302 108,274 C104,220 106,150 108,54 Z"
    teeth = " ".join(f"M{x},34 L{x},52" for x in range(116, 290, 8))
    band = "M107,116 Q200,126 293,116 L293,200 Q200,210 107,200 Z"
    return [
        *_lights(),
        _shadow(200, 353, 150),
        '<g transform="translate(-6 0) rotate(45 200 190) translate(200 190) scale(0.98) translate(-200 -190)">',
        *_shaded("M184,332 L216,332 L216,344 L184,344 Z", metal, "cream-round", 2),
        *_shaded(tube, paint, "cream-round"),
        # dents of the soft metal, and the bare metal of the shoulder
        _dim("M266,62 Q254,150 274,262 Q284,150 276,62 Z", 0.12),
        _lit("M136,62 Q148,150 136,262 Q122,150 126,62 Z", 0.4),
        *_shaded(
            "M110,284 Q122,304 164,314 L164,334 L236,334 L236,314 Q278,304 290,284 Q200,302 110,284 Z",
            metal,
            "cream-round",
            2,
        ),
        _line("M168,320 L232,320 M168,327 L232,327", 1.2),
        # the folded foot
        *_shaded(
            "M110,30 L290,30 Q294,42 294,56 L106,56 Q106,42 110,30 Z",
            _shade(fill.base, 0.1),
            "cream-face",
        ),
        _line(teeth, 1.4, ' stroke-opacity=".5"'),
        _path(band, _shade(fill.base, 0.32), LW_DETAIL),
        *_panel(114, 125, 172, 68, label, 30),
        _line("M150,222 L250,222 M164,234 L236,234", 2.4, ' stroke-opacity=".5"'),
        "</g>",
        *_dollop(84, 341, 58, _tint(fill.base, 0.4)),
        # the cap, standing on its flat end
        *_shaded(
            "M262,276 L340,276 L348,336 Q302,350 254,336 Z", _tint(fill.base, 0.35), "cream-round"
        ),
        _path(_oval(301, 276, 39, 9), _shade(fill.base, 0.35), 2),
        _line("M276,290 L271,338 M301,292 L301,342 M326,290 L331,338", 1.8, ' stroke-opacity=".5"'),
    ]


def foot(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A wide plastic tube of foot cream standing on its flip cap, a sole printed on it, beside a
    turn of its cream."""
    tube = "M52,42 L262,42 C262,130 256,210 246,276 Q157,292 68,276 C58,210 52,130 52,42 Z"
    toes = ((-15, -38, 7), (-3, -42, 5), (7, -40, 4.4), (15, -35, 4), (21, -28, 3.6))
    ink = _shade(fill.base, 0.55)
    return [
        *_lights(),
        _shadow(196, 353, 158),
        *_shaded("M72,274 Q157,292 242,274 L234,340 Q157,354 80,340 Z", _tint(fill.accent, 0.4) if fill.accent != "#ffffff" else _tint(fill.base, 0.5), "cream-round"),
        _line("M76,302 Q157,318 238,302", 2),
        _line("M136,312 Q157,320 178,312", 3, ' stroke-opacity=".7"'),
        *_shaded(tube, paint, "cream-round"),
        *_shaded("M50,28 L264,28 L264,50 L50,50 Z", _shade(fill.base, 0.1), "cream-face"),
        _line(" ".join(f"M{x},31 L{x},47" for x in range(58, 262, 7)), 1.2, ' stroke-opacity=".45"'),
        _highlight("M78,66 Q80,170 90,260", 8, 0.7),
        # the sole of a foot
        _path("M140,112 C138,92 178,92 176,116 C174,132 168,136 170,150 C172,166 146,168 146,150 C148,136 142,130 140,112 Z", ink, LW_DETAIL, stroke=ink),
        *[f'<circle cx="{160 + dx:g}" cy="{128 + dy:g}" r="{r:g}" fill="{ink}"/>' for dx, dy, r in toes],
        *_panel(78, 180, 158, 76, label, 30, rim=(98, 9), lean=3),
        *_dollop(306, 338, 62, _tint(fill.base, 0.4)),
    ]  # fmt: skip


#: A tinted moisturiser's line -> half the width of its tube at the crimp and at the shoulder.
TUBES = {
    "wide": (92, 84), "tall": (82, 76), "bowl": (94, 74), "taper": (98, 70),
    "footed": (88, 86), "squat": (100, 88), "apothecary": (86, 66),
}  # fmt: skip


def _tube_cap(top: str, cx: float, y: float, half: float, color: str, trim: str) -> list[str]:
    """The cap a tube stands on, from the shoulder at ``y`` to the ground: one per lid."""
    h, wide = 340 - y, half
    parts: list[str] = []
    if top == "dome":
        d = f"M{cx - wide:g},{y:g} L{cx + wide:g},{y:g} Q{cx + wide:g},{y + h:g} {cx + 0.6 * wide:g},{y + h:g} L{cx - 0.6 * wide:g},{y + h:g} Q{cx - wide:g},{y + h:g} {cx - wide:g},{y:g} Z"
    elif top == "tiered":
        d = f"M{cx - wide:g},{y:g} L{cx + wide:g},{y:g} L{cx + wide:g},{y + h / 2:g} L{cx + 0.74 * wide:g},{y + h / 2:g} L{cx + 0.74 * wide:g},{y + h:g} L{cx - 0.74 * wide:g},{y + h:g} L{cx - 0.74 * wide:g},{y + h / 2:g} L{cx - wide:g},{y + h / 2:g} Z"
    elif top == "knob":
        d = f"M{cx - 0.8 * wide:g},{y:g} L{cx + 0.8 * wide:g},{y:g} L{cx + wide:g},{y + h:g} L{cx - wide:g},{y + h:g} Z"
    else:
        d = f"M{cx - wide:g},{y:g} L{cx + wide:g},{y:g} L{cx + 0.95 * wide:g},{y + h:g} L{cx - 0.95 * wide:g},{y + h:g} Z"
    if top == "ribbed":
        n = int(wide // 6)
        parts = [
            _line(
                " ".join(
                    f"M{cx + 6 * k:g},{y + 8:g} L{cx + 6 * k:g},{y + h - 6:g}"
                    for k in range(1 - n, n)
                ),
                1.3,
                ' stroke-opacity=".5"',
            )
        ]
    elif top == "low":
        parts = [
            _line(f"M{cx - 0.97 * wide:g},{y + h / 2:g} L{cx + 0.97 * wide:g},{y + h / 2:g}", 1.6)
        ]
    return [
        *_shaded(d, color, "cream-round"),
        *parts,
        *_shaded(
            f"M{cx - wide:g},{y - 3:g} L{cx + wide:g},{y - 3:g} L{cx + wide:g},{y + 6:g} L{cx - wide:g},{y + 6:g} Z",
            trim,
            "cream-round",
            LW_DETAIL,
        ),
    ]


def tint(
    paint: str,
    fill: Fill,
    label: str | None,
    form: str = "wide",
    top: str = "ribbed",
    top_color: str = GOLD,
    emblem: str = "none",
    trim: str = METAL,
) -> list[str]:
    """A tinted moisturiser's tube, standing on its cap before a swipe of its shade. The width, the
    cap, the emblem and the trim are its line's."""
    wide, low = TUBES[form]
    cx, shell = 142, _tint(fill.accent, 0.35)
    tube = f"M{cx - wide:g},48 L{cx + wide:g},48 C{cx + wide:g},150 {cx + low + 4:g},210 {cx + low:g},274 Q{cx:g},284 {cx - low:g},274 C{cx - low - 4:g},210 {cx - wide:g},150 {cx - wide:g},48 Z"
    swipe = (
        "M218,74 C262,40 330,44 362,70 C374,96 356,112 366,140 C376,172 356,186 366,216 "
        "C374,250 354,262 360,292 C350,330 292,346 216,330 C196,250 196,150 218,74 Z"
    )
    return [
        *_lights(),
        _shadow(200, 353, 160),
        *_shaded(swipe, paint, "cream-face", LW_DETAIL),
        _line(
            "M246,72 C300,130 276,240 300,326 M284,60 C326,140 304,230 330,314 M326,58 C350,130 332,200 350,290",
            3,
            ' stroke-opacity=".6"',
            _shade(fill.base, 0.2),
        ),
        _highlight("M262,70 C306,140 288,230 312,316", 5, 0.5),
        *_tube_cap(top, cx, 280, low - 4, top_color, trim),
        *_shaded(tube, shell, "cream-round"),
        # the shade, printed round the shoulder
        _path(
            f"M{cx - low - 2:g},232 Q{cx:g},244 {cx + low + 2:g},232 L{cx + low:g},262 Q{cx:g},274 {cx - low:g},262 Z",
            paint,
            LW_DETAIL,
        ),
        *_shaded(
            f"M{cx - wide - 2:g},30 L{cx + wide + 2:g},30 L{cx + wide + 2:g},54 L{cx - wide - 2:g},54 Z",
            _shade(shell, 0.08),
            "cream-face",
        ),
        _line(
            " ".join(
                f"M{cx + 7 * k:g},33 L{cx + 7 * k:g},51"
                for k in range(-int(wide // 7), int(wide // 7) + 1)
            ),
            1.2,
            ' stroke-opacity=".45"',
        ),
        _highlight(f"M{cx - wide + 18:g},70 L{cx - low + 16:g},222", 7, 0.8),
        *_lipstick_emblem(emblem, cx, 92, trim),
        *_panel(cx - 58, 126, 116, 74, label, 30),
    ]


# --------------------------------------------------------------------------
# Travel set
# --------------------------------------------------------------------------


def _pot(cx: float, foot: float, half: float, clear: str, capped: bool = True) -> list[str]:
    """An empty clear pot standing at ``foot``, under its screw lid or open."""
    high = half * (1.16 if half > 60 else 1.3)
    top = foot - high
    wall = _wall(
        cx,
        (half * 0.9, top),
        (((half, top + 5),), ((half, foot - 12),), ((half, foot), (half * 0.84, foot))),
    )
    empty = _wall(
        cx,
        (half * 0.8, top + 4),
        (
            ((half * 0.8, foot - high * 0.3),),
            ((half * 0.8, foot - high * 0.16), (half * 0.6, foot - high * 0.16)),
        ),
    )
    out = [
        _path(wall, _tint(clear, 0.3), 2.4, ' class="pot"'),
        _path(empty, _shade(clear, 0.1), 1.2),
        f'<path d="{wall}" fill="url(#cream-round)"/>',
        _highlight(
            f"M{cx - half * 0.66:.1f},{top + high * 0.3:.1f} L{cx - half * 0.66:.1f},{foot - high * 0.26:.1f}",
            half * 0.09,
            0.9,
        ),
    ]
    if not capped:
        rim, hole = half * 0.9, half * 0.78
        thread = [
            _line(
                f"M{cx - rim:g},{top + k:g} Q{cx:g},{top + k + 2 * rim * TILT:g} {cx + rim:g},{top + k:g}",
                1.6,
                ' stroke-opacity=".55"',
            )
            for k in (7, 13)
        ]
        return [
            *out,
            *thread,
            _path(_oval(cx, top, rim, rim * TILT), _tint(clear, 0.5), 2.4),
            _path(_oval(cx, top + 1, hole, hole * TILT), _shade(clear, 0.24), 1.4),
        ]
    lid, deep = half * 1.04, half * 0.46
    skirt = _wall(cx, (lid, top - deep), (((lid, top + 4),),))
    ribs = " ".join(
        f"M{cx + lid * math.sin(a):.1f},{top - deep + 5 + lid * TILT * math.cos(a):.1f} l0,{deep - 2:.1f}"
        for a in (math.pi * k / 18 for k in range(-8, 9))
    )
    return [
        *out,
        _path(skirt, LID_WHITE, 2.4, ' class="pot-lid"'),
        f'<path d="{skirt}" fill="url(#cream-round)"/>',
        _line(ribs, 1.1, ' stroke-opacity=".4"'),
        *_shaded(_oval(cx, top - deep, lid, lid * TILT), LID_WHITE, "cream-face", 2),
    ]


LID_WHITE = "#f4f5f3"
#: How many pots a set holds -> where each stands, the ones behind or below first: its center, its
#: foot, its half width, and whether its lid is on. Ten are stacked.
SETS: dict[str, tuple[tuple[float, float, float, bool], ...]] = {
    "3": ((110, 228, 80, True), (290, 228, 80, True), (142, 340, 92, False)),
    "10": (
        *((x, 342, 43, True) for x in (71, 157, 243, 329)),
        *((x, 266, 43, True) for x in (114, 200, 286)),
        *((x, 190, 43, True) for x in (157, 243)),
        (200, 114, 43, True),
    ),
}


def decant(paint: str, fill: Fill, label: str | None, pots: str = "3") -> list[str]:
    """A travel set's empty clear pots with their screw lids, ``pots`` of them; one of three stands
    open, its lid beside it."""
    stood = [part for spot in SETS[pots] for part in _pot(*spot[:3], fill.base, spot[3])]
    loose = _leaning_lid("ribbed", 372, 344, 86, LID_WHITE, METAL) if pots == "3" else []
    return [*_lights(), _shadow(200, 351, 166), *stood, *loose]


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {
    "face": face, "eye": eye, "body": body, "hand": hand, "foot": foot, "tint": tint,
    "decant": decant,
}  # fmt: skip
