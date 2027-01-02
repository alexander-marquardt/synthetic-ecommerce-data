"""Racket Sports Glasses (gen#1520, slice 2): Sports & Outdoors > Team & Racket Sports > Racket Sports Eyewear.

Squash, racquetball and pickleball glasses: a one-piece polycarbonate lens in a padded frame,
held by temples (``Wraparound``) or by an elastic strap (``Strap``, the drawing's ``style``).
Every pair is rated to ASTM F803, the standard for racket sports eye protection; a pair rated to
ANSI Z87.1 as well is sold for the workshop too. :mod:`multi_path` files every pair under
``Eyewear > Sports Eyewear`` as well, and a pair with both ratings under both protective places
(``Eyewear > Protective Glasses`` and ``Workshop & Safety > Safety > Eye Protection > Protective
Glasses``). A breadth type: ``derivable`` True, so the scaled build draws more pairs by the values
the titles show (the lens coating, the frame style and the sport). The rating is drawn for each
derived pair too, and about half the pairs carry both. A derived pair's description is its
template's with each changed value swapped for the new one, so a description states the four
values in their own words and says nothing else that holds for one value alone. The frame is the
SKU's color; each SKU is a color in a size.
"""

# ruff: noqa: E501 -- data rows and SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import sports_helpers as sh
from synthetic_ecommerce_data.domains.retail.breadth_rows import Row
from synthetic_ecommerce_data.domains.retail.fitness_team_rows import TEAM
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    register,
)
from synthetic_ecommerce_data.domains.retail.type_registry import TypeSpec

PATH = (*TEAM, "Racket Sports Eyewear")
SPORT = "ASTM F803"
#: The rating of a pair sold for the workshop too: :func:`work_rated` reads it.
SPORT_AND_WORK = "ASTM F803 and ANSI Z87.1"

_FRAME = "M30,170 Q200,120 370,170 Q376,262 318,284 Q262,300 236,250 Q200,230 164,250 Q138,300 82,284 Q24,262 30,170 Z"
_LENS = "M48,180 Q200,138 352,180 Q356,252 312,268 Q266,282 244,244 Q200,220 156,244 Q134,282 88,268 Q44,252 48,180 Z"
#: Lens coating -> the lens's tint: a photochromic lens is drawn darkened, as on an outdoor court.
_TINTS = {"anti-fog": "#d6ebf5", "scratch-resistant": "#e4e8ee", "photochromic": "#6f6a86"}


def racket_glasses(paint: str, fill: Fill, label: str | None, style: str = "wraparound", lens: str = "anti-fog", sport: str = "squash") -> list[str]:
    """Racket sports glasses from the front: a wide one-piece lens in a padded frame, with a
    rubber nose bridge. ``wraparound`` pairs end in short temples; ``strap`` pairs in side clips
    and an elastic strap across the back. ``lens`` is the coating: ``anti-fog`` (clear, vent slots
    in the brow), ``scratch-resistant`` (clear, a hard-coat sheen) or ``photochromic`` (darkened).
    ``sport`` marks the brow: a racquetball pair has a vented brow bar, a pickleball pair a
    printed brow stripe, a squash pair a plain brow. The frame takes the style's color."""
    lens = lens.lower()
    dark = _shade(fill.base, 0.35)
    out: list[str] = []
    if style.lower() == "strap":
        out += [
            _line("M14,214 Q200,20 386,214", 18, stroke=INK),
            _line("M14,214 Q200,20 386,214", 12, stroke=dark),
            _path("M10,190 L40,186 L44,236 L14,240 Z", dark, LW),
            _path("M390,190 L360,186 L356,236 L386,240 Z", dark, LW),
        ]
    else:
        out += [_line(d, 11, stroke=INK) for d in ("M34,184 L8,166", "M366,184 L392,166")]
        out += [_line(d, 7, stroke=paint) for d in ("M34,184 L8,166", "M366,184 L392,166")]
    out += [
        _path(_FRAME, paint, LW),
        _path(_LENS, _TINTS.get(lens, _TINTS["anti-fog"]), LW_DETAIL, ' fill-opacity=".92"'),
        _path("M176,238 Q200,222 224,238 L220,262 Q200,250 180,262 Z", dark, LW_DETAIL),
        _line("M60,170 Q200,128 340,170", 3, stroke=dark),
        _highlight("M74,196 Q110,176 150,172", 6, 0.8),
        _highlight("M262,174 Q300,178 326,196", 4, 0.6),
    ]
    if sport.lower() == "racquetball":
        out += [f'<circle cx="{x}" cy="{150 - abs(200 - x) // 12}" r="5" fill="{INK}"/>' for x in (90, 130, 270, 310)]
    elif sport.lower() == "pickleball":
        out += [_line("M70,160 Q200,122 330,160", 6, stroke=_shade(fill.base, 0.5))]
    if lens == "anti-fog":
        out += [_line(f"M{x},152 L{x + 22},148", 4, stroke=INK) for x in (120, 178, 236)]
    elif lens == "scratch-resistant":
        out += [_highlight("M96,250 Q200,214 304,250", 5, 0.7)]
    return out


register({"racket_glasses": racket_glasses})


def work_rated(rec: dict) -> bool:
    """Whether ``rec`` is rated for work as well as for its sport."""
    return any(e["key"] == "safety_rating" and e["value"] == SPORT_AND_WORK for e in rec["attributes"])


def _attrs(coating: str, frame: str, sport: str, rating: str) -> tuple[tuple, ...]:
    return (
        sh._a("lens_coating", "Lens coating", coating),
        sh._a("frame_style", "Frame style", frame),
        sh._a("racket_sport", "Sport", sport),
        sh._a("safety_rating", "Safety rating", rating),
        sh._a("lens_material", "Lens material", "Polycarbonate"),
    )


def _sizes(price: float) -> tuple[tuple[str, float], ...]:
    return sh._words(("S", price), ("M", price), ("L", price))


def _r(code: str, coating: str, frame: str, sport: str, brand: str, price: float, desc: str, colors: tuple, rating: str) -> Row:
    return sh._row(code, f"{coating} {frame} {sport} Glasses", brand, PATH, "Racket Sports Glasses", price, "racket_glasses",
                desc, colors, _attrs(coating, frame, sport, rating), _sizes(price), "size", (("style", frame.lower()), ("lens", coating.lower()), ("sport", sport.lower())))


SPEC = TypeSpec(
    key="racket_sports_eyewear",
    department="Sports & Outdoors",
    product_type="Racket Sports Glasses",
    derivable=True,
    rows=(
        _r("RSEAWS", "Anti-Fog", "Wraparound", "Squash", sh._W, 34.0,
           "Squash glasses in a wraparound style with an anti-fog one-piece polycarbonate lens, rated to ASTM F803 and ANSI Z87.1.",
           (sh.BLACK, sh.BLUE, sh.RED), SPORT_AND_WORK),
        _r("RSESSS", "Scratch-Resistant", "Strap", "Squash", sh._H, 29.0,
           "Squash glasses in a strap style with a padded bridge and a scratch-resistant polycarbonate lens, rated to ASTM F803.",
           (sh.YELLOW, sh.BLACK, sh.WHITE), SPORT),
        _r("RSEASR", "Anti-Fog", "Strap", "Racquetball", sh._L, 39.0,
           "Racquetball glasses with an anti-fog polycarbonate lens in a padded frame, strap style, rated to ASTM F803 and ANSI Z87.1.",
           (sh.GREEN, sh.BLUE, sh.BLACK), SPORT_AND_WORK),
        _r("RSESWR", "Scratch-Resistant", "Wraparound", "Racquetball", sh._W, 24.0,
           "Racquetball glasses with a scratch-resistant polycarbonate lens, in a wraparound style with a padded frame, rated to ASTM F803.",
           (sh.RED, sh.WHITE, sh.YELLOW), SPORT),
        _r("RSEPWP", "Photochromic", "Wraparound", "Pickleball", sh._H, 44.0,
           "Pickleball glasses with a photochromic one-piece polycarbonate lens, in a wraparound style, rated to ASTM F803 and ANSI Z87.1.",
           (sh.WHITE, sh.GREEN, sh.BLUE), SPORT_AND_WORK),
        _r("RSEPSP", "Photochromic", "Strap", "Pickleball", sh._L, 36.0,
           "Pickleball glasses in a strap style with a padded bridge and a photochromic polycarbonate lens, rated to ASTM F803.",
           (sh.BLUE, sh.RED, sh.GREEN), SPORT),
    ),
)  # fmt: skip
