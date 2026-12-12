"""The craft kit and ride-on shapes of the toy kit (:mod:`kit_toys`)."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_toy_parts import (
    BLACK,
    RAINBOW,
    STEEL,
    WHITE,
    WOOD,
    _badge,
    _counts,
    _ell,
    _group,
    _n,
    _rect,
    _shadow,
    _star,
    _wheel,
)

# --------------------------------------------------------------------------
# Arts and crafts
# --------------------------------------------------------------------------


def _brush(x: float, y: float, turn: float, color: str) -> str:
    return _group("piece", [f'<g transform="rotate({turn:g} {x:.1f} {y:.1f})">',
                            _rect(x, y - 4, 120, 8, "#d93b30", 3, 1.2), _rect(x + 120, y - 5, 18, 10, STEEL, 1, 1.2),
                            _path(f"M{x + 138:.1f},{y - 5:.1f} Q{x + 160:.1f},{y:.1f} {x + 138:.1f},{y + 5:.1f} Z", color, 1.2), "</g>"])  # fmt: skip


def _pencil(x: float, y: float, w: float, h: float, color: str) -> str:
    return _group("piece", [_rect(x, y + w * 1.4, w, h - w * 1.4, color, 1, 1),
                            _path(f"M{x:.1f},{y + w * 1.4:.1f} L{x + w / 2:.1f},{y:.1f} L{x + w:.1f},{y + w * 1.4:.1f} Z", WOOD, 0.8),
                            _path(f"M{x + w * 0.35:.1f},{y + w * 0.5:.1f} L{x + w / 2:.1f},{y:.1f} L{x + w * 0.65:.1f},{y + w * 0.5:.1f} Z", color, 0.6)])  # fmt: skip


def craft_kit(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "painting",
    counts: str = "",
    character: str = "",
) -> list[str]:
    """An opened kit, every piece of ``counts`` drawn (``class="piece"``): a ``painting``
    tin of paint pans with brushes and a water pot; a ``bead`` tray of tubs with cords; a
    ``slime`` kit's tubs, glitter pots and cup; ``knitting`` needles, yarn and booklet; a
    ``coloring`` tin of pencils with a sharpener and a book. The kit's box is in the fill."""
    out = [_shadow(200, 352, 170)]
    if kind == "painting":
        pans, brushes, pots = (_counts(counts, (12, 2, 1)) + [0, 0])[:3]
        rows = 1 if pans <= 6 else 2
        cols = max(1, math.ceil(pans / rows))
        out += [
            _rect(34, 36, 300, 70, paint, 8),
            _rect(34, 112, 300, 140 if rows == 2 else 90, "#3a3f4a", 8),
        ]
        pw = 280 / cols
        for i in range(pans):
            x = 44 + pw * (i % cols)
            y = 124 + 62 * (i // cols)
            out.append(
                _group("piece", [_rect(x, y, pw - 8, 52, RAINBOW[i % len(RAINBOW)], 6, 1.4)])
            )
        for i in range(brushes):
            out.append(_brush(50, 290 + i * 26, -6 + i * 4, RAINBOW[i * 4 % len(RAINBOW)]))
        for _ in range(pots):
            out.append(
                _group(
                    "piece",
                    [
                        _path("M296,270 L360,270 L352,344 L304,344 Z", "#e3eef0"),
                        _path("M300,300 L356,300 L352,344 L304,344 Z", _tint("#2f8fc4", 0.5), 1.2),
                    ],
                )
            )
    elif kind == "bead":
        tubs, cords, trays = (_counts(counts, (8, 4, 1)) + [0, 0])[:3]
        if trays:
            out.append(
                _group(
                    "piece",
                    [
                        _rect(40, 60, 320, 200, paint, 12),
                        _rect(52, 72, 296, 176, _tint(fill.base, 0.5), 8, LW_DETAIL),
                    ],
                )
            )
        cols = max(1, math.ceil(tubs / 2))
        tw = 296 / cols
        for i in range(tubs):
            x, y = 52 + tw * (i % cols), 72 + 88 * (i // cols)
            c = RAINBOW[i % len(RAINBOW)]
            dots = "".join(
                f'<circle cx="{x + 12 + (k % 4) * (tw - 24) / 3:.1f}" cy="{y + 22 + (k // 4) * 18:.1f}" r="6" fill="{c}" stroke="{INK}" stroke-width=".8"/>'
                for k in range(12)
            )
            out.append(_group("piece", [_rect(x + 4, y + 6, tw - 8, 76, WHITE, 8, 1.4), dots]))
        for i in range(cords):
            out.append(
                _group(
                    "piece",
                    [
                        _path(
                            f"M{60 + i * 8:.1f},{280 + i * 16:.1f} Q{150:.1f},{262 + i * 16:.1f} {220:.1f},{290 + i * 16:.1f} T{350 - i * 6:.1f},{284 + i * 14:.1f}",
                            "none",
                            2.6,
                            stroke=RAINBOW[(i * 3 + 1) % len(RAINBOW)],
                        )
                    ],
                )
            )
    elif kind == "slime":
        tubs, glitter, cups = (_counts(counts, (6, 3, 1)) + [0, 0])[:3]
        out.append(_rect(30, 40, 340, 110, paint, 10))
        out.append(_rect(46, 56, 308, 78, _tint(fill.base, 0.6), 6, LW_DETAIL))
        cols = max(1, math.ceil(tubs / 2))
        for i in range(tubs):
            cx, cy = 66 + (i % cols) * 70, 200 + (i // cols) * 80
            c = RAINBOW[(i * 2) % len(RAINBOW)]
            out.append(_group("piece", [_path(f"M{cx - 28:.1f},{cy - 16:.1f} L{cx + 28:.1f},{cy - 16:.1f} L{cx + 24:.1f},{cy + 30:.1f} L{cx - 24:.1f},{cy + 30:.1f} Z", _tint(c, 0.3)),
                                        _rect(cx - 31, cy - 30, 62, 16, c, 4, LW_DETAIL)]))  # fmt: skip
        for i in range(glitter):
            x = 278 + i * 28
            out.append(_group("piece", [_rect(x, 180, 22, 60, "#e3eef0", 4, LW_DETAIL), _rect(x, 172, 22, 12, RAINBOW[(i * 3) % len(RAINBOW)], 2, 1.2),
                                        *(f'<circle cx="{x + 5 + (k % 3) * 6:.1f}" cy="{200 + (k // 3) * 10:.1f}" r="1.8" fill="#f2c94c"/>' for k in range(9))]))  # fmt: skip
        for _ in range(cups):
            out.append(
                _group(
                    "piece",
                    [
                        _path("M282,270 L354,270 L346,340 L290,340 Z", WHITE),
                        _line("M290,290 L346,290", 1),
                    ],
                )
            )
    elif kind == "knitting":
        needles, balls, books = (_counts(counts, (2, 3, 1)) + [0, 0])[:3]
        if books:
            out.append(_group("piece", [_rect(40, 60, 150, 200, paint, 4), _rect(56, 80, 118, 90, WHITE, 3, LW_DETAIL),
                                        _path("M80,150 Q115,90 150,150", "none", 2), _line("M60,196 L170,196 M60,212 L170,212 M60,228 L140,228", 1.2)]))  # fmt: skip
        for i in range(balls):
            cx, cy = (250, 240, 320)[i % 3] + (i // 3) * 20, (150, 280, 270)[i % 3]
            c = _tint(fill.base, 0.1 + 0.25 * i) if fill.pattern == "solid" else RAINBOW[i]
            wraps = " ".join(
                f"M{cx - 44:.1f},{cy - 30 + k * 14:.1f} Q{cx:.1f},{cy - 50 + k * 14:.1f} {cx + 44:.1f},{cy - 26 + k * 14:.1f}"
                for k in range(5)
            )
            out.append(
                _group(
                    "piece", [_ell(cx, cy, 52, 52, c), _line(wraps, 1.2, ' stroke-opacity=".55"')]
                )
            )
        for i in range(needles):
            x0, y0, x1, y1 = (190, 60, 330, 200) if i % 2 == 0 else (330, 60, 200, 210)
            out.append(
                _group(
                    "piece",
                    [
                        _line(f"M{x0},{y0} L{x1},{y1}", 6, stroke=WOOD),
                        _line(f"M{x0},{y0} L{x1},{y1}", 1),
                        _ell(x0, y0, 9, 9, "#d93b30", 1.4),
                    ],
                )
            )
    else:  # coloring
        pencils, sharpeners, books = (_counts(counts, (24, 1, 1)) + [0, 0])[:3]
        out += [
            _rect(30, 60, 340, 180, paint, 8),
            _rect(42, 72, 316, 156, _tint(fill.base, 0.7), 6, LW_DETAIL),
        ]
        pw = 300 / max(pencils, 1)
        for i in range(pencils):
            out.append(_pencil(50 + i * pw, 86, pw - 2, 130, RAINBOW[i % len(RAINBOW)]))
        for _ in range(books):
            out.append(
                _group(
                    "piece",
                    [
                        _rect(40, 262, 200, 90, WHITE, 3),
                        _star(140, 307, 30, "none", 1.6),
                        _line("M40,262 L40,352", 4),
                    ],
                )
            )
        for _ in range(sharpeners):
            out.append(
                _group(
                    "piece",
                    [_rect(280, 290, 54, 40, "#2f8fc4", 4), _ell(307, 310, 8, 8, BLACK, 1.2)],
                )
            )
    return [*out, *_badge(character)]


# --------------------------------------------------------------------------
# Ride-ons
# --------------------------------------------------------------------------


def _tire_gloss(cx: float, cy: float, r: float) -> str:
    """The light on a tire's upper left: a short white curve inside its rim. A quadratic, not
    an arc: ``motifs.drawn_box`` measures an arc a full radius about its chord's middle, which
    puts a big wheel's gloss off the sheet."""

    def at(deg: float, d: float) -> str:
        a = math.radians(deg)
        return f"{cx + d * math.cos(a):.1f},{cy + d * math.sin(a):.1f}"

    # the control point is where the tangents at both ends meet
    ride = r * 0.84
    control = at(225, ride / math.cos(math.radians(25)))
    return _highlight(f"M{at(200, ride)} Q{control} {at(250, ride)}", 4, 0.45)


def _scooter(paint: str, fill: Fill, three: bool) -> list[str]:
    """A kick scooter seen a little from above, so its deck shows: a deck with its grip tape,
    a stem to a T-bar with its grips, and two wheels, or three with two at the front."""
    deck = _shade(fill.base, 0.25)
    out = [_wheel(84, 316, 40, BLACK, "#e6c46a")]
    if three:
        out += [_wheel(348, 302, 38, _shade(BLACK, 0.2), "#e6c46a")]
    out += [
        _path("M74,262 L296,252 Q330,250 334,272 L330,300 L112,312 Q78,312 74,290 Z", paint),
        _path("M96,264 L292,256 Q312,256 314,268 L120,280 Q98,280 96,264 Z", "#3a3a40", LW_DETAIL),
        _path("M112,312 L330,300 L330,316 L114,328 Z", deck, LW_DETAIL),
        _path("M300,274 L336,270 L292,60 L268,64 Z", paint),
        _rect(272, 52, 26, 30, deck, 6, LW_DETAIL),
        _path("M206,52 L364,40 L366,60 L208,72 Z", "#2f2f35", LW_DETAIL),
        _rect(188, 44, 44, 34, BLACK, 12, LW_DETAIL),
        _rect(338, 30, 34, 34, BLACK, 12, LW_DETAIL),
        _wheel(300, 318, 42, BLACK, "#e6c46a"),
        _lit("M282,70 L294,68 L322,270 L308,272 Z", 0.4),
        _dim("M112,304 L330,292 L330,300 L112,312 Z", 0.2),
    ]
    out += [_tire_gloss(84, 316, 40), _tire_gloss(300, 318, 42)]
    return out


def _balance_bike(paint: str, fill: Fill) -> list[str]:
    """A balance bike from its side, nose right: two big wheels close together, a chunky frame
    from the rear axle to the head, a footrest, a padded saddle on its post, and the bars."""
    frame = paint if fill.pattern == "solid" else _shade(fill.base, 0.1)
    seat = _shade(fill.base, 0.45)
    return [
        _wheel(112, 278, 82, BLACK, STEEL, 12), _wheel(288, 278, 82, BLACK, STEEL, 12),
        _path("M94,282 L138,150 L262,118 Q290,112 294,140 L294,184 L196,210 L138,296 Q112,306 94,282 Z", frame),
        _path("M262,124 L294,118 L306,280 L280,284 Z", frame),
        _path("M254,126 L284,118 L272,68 L246,74 Z", frame),
        _rect(136, 228, 128, 22, _shade(fill.base, 0.3), 6),
        _rect(142, 108, 30, 66, STEEL, 4),
        _path("M72,118 Q150,78 230,102 L226,128 Q156,114 94,150 Q60,148 72,118 Z", seat),
        _path("M218,66 L330,54 L332,74 L220,86 Z", "#3a3a40", LW_DETAIL),
        _rect(192, 58, 42, 36, BLACK, 12, LW_DETAIL), _rect(316, 44, 48, 36, BLACK, 12, LW_DETAIL),
        _lit("M102,272 L144,156 L260,126 L264,142 L154,170 L116,282 Z", 0.35),
        _dim("M196,200 L294,176 L294,184 L196,210 L138,296 L128,288 Z", 0.2),
        _highlight("M90,122 Q150,94 214,104", 4, 0.5),
        _tire_gloss(112, 278, 82), _tire_gloss(288, 278, 82),
        _ell(112, 278, 10, 10, STEEL, LW_DETAIL), _ell(288, 278, 10, 10, STEEL, LW_DETAIL),
    ]  # fmt: skip


def _trike(paint: str, fill: Fill) -> list[str]:
    """A toddler trike from its side, nose right: a big front wheel with its pedals, two rear
    wheels under a storage bin, a bucket seat, the bars, and the parent's push handle."""
    seat, bin_ = _shade(fill.base, 0.4), _tint(fill.base, 0.25)
    return [
        _wheel(134, 300, 56, _shade(BLACK, 0.2), STEEL, 8),
        _line("M78,212 Q58,140 74,52", 12, stroke="#3a3a40"), _line("M78,212 Q58,140 74,52", 6, stroke=STEEL),
        _rect(40, 34, 92, 28, BLACK, 14, LW_DETAIL),
        _rect(34, 196, 98, 72, bin_, 10), _rect(28, 186, 110, 20, _shade(fill.base, 0.15), 8),
        _path("M66,268 L176,222 L256,168 Q290,152 296,180 L296,206 L196,262 L92,318 Q60,318 66,268 Z", paint),
        _wheel(100, 306, 56, BLACK, STEEL, 8),
        _path("M136,224 L128,118 Q128,96 152,96 L176,96 Q196,96 196,120 L196,196 L246,190 Q262,190 262,206 L254,222 L150,240 Z", seat),
        _path("M218,92 L330,78 L332,96 L220,110 Z", "#3a3a40", LW_DETAIL),
        _rect(194, 84, 40, 32, BLACK, 12, LW_DETAIL), _rect(316, 68, 46, 32, BLACK, 12, LW_DETAIL),
        _wheel(288, 280, 82, BLACK, STEEL, 10),
        _path("M262,168 L292,160 L300,280 L280,282 Z", paint),
        _path("M256,166 L284,158 L270,96 L246,102 Z", paint),
        _line("M288,280 L326,316", 8, stroke="#3a3a40"), _rect(310, 312, 40, 14, BLACK, 4, LW_DETAIL),
        _line("M288,280 L250,244", 8, stroke="#3a3a40"), _rect(226, 234, 40, 14, _shade(BLACK, 0.2), 4, LW_DETAIL),
        _lit("M140,214 L134,120 Q136,104 152,104 L160,104 L150,216 Z", 0.3),
        _lit("M74,262 L176,218 L256,170 L262,180 L182,232 L80,276 Z", 0.35),
        _dim("M196,250 L296,198 L296,206 L196,262 L92,318 L90,308 Z", 0.2),
        _dim("M34,248 L132,248 L132,268 L34,268 Z", 0.15),
        _tire_gloss(288, 280, 82), _tire_gloss(100, 306, 56),
    ]  # fmt: skip


def _car(paint: str, fill: Fill) -> list[str]:
    """A push-along ride-on car from its side, nose right: a rounded body over four wheels (the
    far two behind), its cabin with a window and a door, the seat behind the steering wheel and
    its horn, and the lights front and back."""
    trim = _shade(fill.base, 0.3)
    return [
        _wheel(128, 316, 38, _shade(BLACK, 0.2)), _wheel(318, 316, 38, _shade(BLACK, 0.2)),
        _path("M30,300 Q28,214 82,206 L112,204 L132,104 Q140,72 172,72 L238,72 Q268,72 280,104 L306,200 L330,204 Q372,212 370,300 Q370,320 350,320 L50,320 Q30,320 30,300 Z", paint),
        _path("M146,116 Q152,92 176,92 L200,92 L200,196 L130,196 Z", "#dcebef", LW_DETAIL),
        _path("M214,92 L234,92 Q256,92 264,116 L286,196 L214,196 Z", "#dcebef", LW_DETAIL),
        _path("M206,206 L206,300", "none", 3),
        _rect(214, 226, 30, 10, trim, 4, LW_DETAIL),
        _path("M150,164 L150,128 Q150,118 160,118 L176,118 Q184,118 184,128 L184,196 L150,196 Z", trim, LW_DETAIL),
        _line("M262,196 L236,154", 5), _ell(234, 150, 22, 8, "#3a3a40", LW_DETAIL), _ell(234, 150, 6, 3, "#f2c94c", 1),
        _ell(352, 240, 12, 16, "#f2c94c", LW_DETAIL), _ell(42, 238, 8, 14, "#d93b30", LW_DETAIL),
        _rect(36, 284, 334, 20, trim, 10),
        _wheel(104, 318, 42), _wheel(292, 318, 42),
        _lit("M40,290 Q38,226 84,216 L330,214 L330,236 L84,238 Q56,244 54,290 Z", 0.3),
        _dim("M300,206 L330,206 Q366,214 364,282 L320,282 Z", 0.18),
        _highlight("M150,86 Q160,80 196,80", 4, 0.6),
        _tire_gloss(104, 318, 42), _tire_gloss(292, 318, 42),
    ]  # fmt: skip


def ride_on(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "balance_bike",
    wheels: str = "2",
    character: str = "",
) -> list[str]:
    """A ``balance_bike`` (no pedals), a ``scooter`` (a deck and a T-bar; two wheels, or
    three with two at the front), a ``trike`` with its push handle, or a ride-on ``car``
    whose far wheels show behind its body; every wheel a ``class="wheel"`` group.
    Each is drawn across the product area, lit on its upper left and shaded below, on a ground
    shadow. A bike's wheel sizes are rungs of :mod:`size_ladder`, so each size is its own picture."""
    n = _n(wheels, 2)
    out = [_shadow(200, 360, 176)]
    if kind == "scooter":
        return [*out, *_scooter(paint, fill, n >= 3), *_badge(character, 160, 290, 18)]
    if kind == "trike":
        return [*out, *_trike(paint, fill), *_badge(character)]
    if kind == "car":
        return [*out, *_car(paint, fill), *_badge(character)]
    return [*out, *_balance_bike(paint, fill), *_badge(character)]
