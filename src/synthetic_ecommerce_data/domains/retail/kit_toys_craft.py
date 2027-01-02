"""The craft kit and ride-on shapes of the toy kit (:mod:`kit_toys`)."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail import kit_craft_kits
from synthetic_ecommerce_data.domains.retail import kit_toy_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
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
    STEEL,
    _badge,
    _counts,
    _ell,
    _n,
    _rect,
    _shadow,
    _wheel,
)

# --------------------------------------------------------------------------
# Arts and crafts
# --------------------------------------------------------------------------


#: Each kind's drawing, and the counts of a kit that states none. A kind that is none of these is
#: drawn as the coloring set.
KITS: dict[str, tuple[Callable[[str, Fill, int, int, int], list[str]], tuple[int, int, int]]] = {
    "painting": (kit_craft_kits.painting, (12, 2, 1)),
    "bead": (kit_craft_kits.beads, (8, 4, 1)),
    "slime": (kit_craft_kits.slime, (6, 3, 1)),
    "knitting": (kit_craft_kits.knitting, (2, 3, 1)),
    "coloring": (kit_craft_kits.coloring, (24, 1, 1)),
}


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
    ``coloring`` tin of pencils with a sharpener and a book. The kit's box is in the fill. Each
    kind is drawn by :mod:`kit_craft_kits`, lit and shaded (gen#1548)."""
    draw, default = KITS.get(kind, KITS["coloring"])
    first, second, third = (_counts(counts, default) + [0, 0])[:3]
    return [
        light.LIGHT,
        _shadow(200, 354, 170),
        *draw(paint, fill, first, second, third),
        *_badge(character, 338, 62),
    ]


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
