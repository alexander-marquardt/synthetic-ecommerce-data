"""Laundry powder with its scoop, laundry sheets in their card sleeve, and sachets of washing
machine descaler (gen#1195). See :mod:`boxed_looks`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit_boxed_parts as parts
from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as pouch
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

POWDER = "#f7f9fc"
BLUE = "#3f86c6"


def _blossom(petals: str, eye: str, n: int = 5) -> list[str]:
    """A flower 60 across, seen from the front."""
    out = []
    for i in range(n):
        a = math.tau * i / n
        out += parts.rounded(parts.oval(17 * math.sin(a), -17 * math.cos(a), 13, 13), petals, 1.4)
    return [*out, *parts.rounded(parts.oval(0, 0, 8, 8), eye, 1.2)]


def _daisy() -> list[str]:
    petals = "".join(
        f'<g transform="rotate({30 * i})">{_path(parts.oval(0, -19, 5, 12), "#ffffff", 1.2)}</g>'
        for i in range(12)
    )
    return [petals, *parts.rounded(parts.oval(0, 0, 9, 9), "#f2c230", 1.2)]


def _wave() -> list[str]:
    d = "M-32,14 C-22,-22 14,-30 24,-4 C16,-12 4,-8 6,4 C8,14 24,14 32,10 L32,24 L-32,24 Z"
    return [
        *parts.rounded(d, "#3f9fc6", 1.6),
        _line("M-26,14 Q-10,4 0,16 Q12,22 30,17", 2.4, "", "#ffffff"),
    ]


def _log() -> list[str]:
    """A cut stick of sandalwood, its end toward us, and a chip of it."""
    wood = "#b87f4c"
    return [
        *parts.shaded("M-30,-10 L16,-22 L24,8 L-22,20 Z", _shade(wood, 0.16), 1.8),
        *parts.rounded(parts.oval(-26, 5, 13, 16), _tint(wood, 0.3), 1.8),
        _line(parts.oval(-26, 5, 8, 10) + parts.oval(-26, 5, 3.4, 4.4), 1.3, "", _shade(wood, 0.25)),
        _line("M-8,-8 L14,-14 M-6,2 L18,-4 M-8,12 L18,4", 1.4, ' stroke-opacity=".5"'),
    ]  # fmt: skip


def _bubble() -> list[str]:
    return [
        *parts.rounded(parts.oval(0, 0, 24, 24), "#cfe7f5", 1.4),
        _highlight("M-14,-4 Q-12,-14 -2,-16", 4, 0.9),
        *parts.rounded(parts.oval(24, 16, 9, 9), "#cfe7f5", 1.2),
    ]


#: Words of a scent -> what is printed for it; any other scent, or none, gets soap bubbles.
SCENTS = (
    ("blossom", lambda: _blossom("#f7c3d3", "#c94f74")),
    ("ocean", _wave),
    ("meadow", _daisy),
    ("sandalwood", _log),
    ("", _bubble),
)


def scent_print(scent: str) -> list[str]:
    """The picture printed for ``scent``."""
    return next(draw() for word, draw in SCENTS if word in scent.lower())


def powder_box(
    paint: str, fill: Fill, label: str | None, scent: str = "", washes: str = ""
) -> list[str]:
    """The cardboard box of powder, and its scoop heaped full in front."""
    ink = parts.print_on(paint)
    panel = pouch.box(56, 92, 284, 206, 12)
    picture = scent_print(scent)
    heap = "M222,296 C234,262 262,250 288,254 C318,250 338,270 346,296 Z"
    cup = "M216,294 L352,294 L338,344 Q334,354 322,354 L246,354 Q234,354 230,344 Z"
    return [
        *parts.stage(356, 164),
        *parts.carton(40, 60, 300, 344, paint, 42, 26),
        *parts.words(scent, 170, 64, 240, 28, ink, 1),
        _dim(pouch.box(59, 97, 287, 211, 12), 0.18),
        _path(panel, "#fdfdfd", 2.0),
        *parts.words("Laundry", 170, 95, 190, 28, parts.DARK, 1),
        *parts.words(label or "Powder", 170, 119, 206, 54, _shade(BLUE, 0.3), 1),
        *(parts.words(f"{washes} washes", 170, 173, 190, 29, parts.DARK, 1) if washes else []),
        pouch.over(panel, "side"),
        parts.at(94, 262, picture, 1.35, -10),
        parts.at(174, 248, picture, 1.0, 12),
        parts.at(150, 312, picture, 0.8, 4),
        # the scoop
        _dim(parts.oval(286, 352, 76, 9), 0.24),
        *parts.rounded(heap, POWDER, 1.8),
        parts.specks("powder", 60, (284, 280, 48, 13), 2, 2.2, "#aebfd2"),
        parts.specks("blue powder", 16, (284, 280, 46, 12), 2, 3, BLUE),
        *pouch.cloth("M222,312 L170,318 Q158,320 158,330 Q158,342 172,341 L228,336 Z", _tint(BLUE, 0.35), 2.2),
        *parts.shaded(cup, _tint(BLUE, 0.35), 2.4),
        _highlight("M224,300 L344,300", 3, 0.8),
        _line("M244,312 L250,342 M322,312 L317,342", 1.4, ' stroke-opacity=".35"'),
    ]  # fmt: skip


def sheet_sleeve(paint: str, fill: Fill, label: str | None, scent: str = "") -> list[str]:
    """A card sleeve with thin sheets of detergent drawn out of its top."""
    out = parts.stage(356, 140)
    for i, (turn, tall) in enumerate(((-9, 40), (7, 34), (-1, 50))):
        sheet = pouch.box(-98, -150, 98, 60, 4)
        tone = _shade("#f4f8fb", 0.05 * (2 - i))
        out.append(
            parts.at(
                188,
                236 - tall,
                [
                    f'<g transform="translate(4 3)">{_dim(sheet, 0.14)}</g>',
                    *pouch.cloth(sheet, tone, 1.8),
                    _line(pouch.hatch(sheet, 45, 17), 1.2, "", "#b9cbd8"),
                    _line(pouch.hatch(sheet, -45, 17), 1.2, "", "#b9cbd8"),
                    _highlight("M-90,-143 L80,-143", 2, 0.9),
                ],
                1.0,
                turn,
                "sheet",
            )
        )
    front = "M58,122 L150,122 Q190,162 230,122 L322,122 L322,352 L58,352 Z"
    side = parts.poly((322, 122), (338, 114), (338, 342), (322, 352))
    band = parts.poly((58, 172), (322, 172), (322, 252), (58, 252))
    picture = scent_print(scent)
    return [
        *out,
        _dim("M84,114 L150,114 Q190,152 230,114 L292,114 L292,124 L230,124 Q190,164 150,124 L84,124 Z", 0.2),
        _path(side, _shade(paint, 0.24), 2.4),
        *pouch.cloth(front, paint, 2.8),
        _highlight("M64,127 L146,127", 2, 0.6),
        _path(band, fill.accent, 1.6),
        pouch.over(band, "side"),
        *parts.words("Laundry", 190, 175, 200, 28, parts.print_on(fill.accent), 1),
        *parts.words(label or "Sheets", 190, 198, 244, 52, parts.print_on(fill.accent), 1),
        *parts.words(scent, 190, 258, 230, 30, parts.DARK, 1),
        parts.at(108, 318, picture, 0.86, -8),
        parts.at(190, 318, picture, 0.98, 6),
        parts.at(272, 318, picture, 0.86, -4),
    ]  # fmt: skip


def _washer() -> list[str]:
    """A front-loading washing machine, 96 by 112, water turning behind its door."""
    return [
        *pouch.cloth(pouch.box(-48, -56, 48, 56, 7), "#ffffff", 2.0),
        _line("M-48,-32 L48,-32", 1.8),
        *parts.rounded(parts.oval(30, -44, 6, 6), "#c9d2da", 1.4),
        _path(pouch.box(-38, -50, -8, -39, 2), "#c9d2da", 1.2),
        *parts.rounded(parts.oval(0, 11, 34, 34), "#c9d2da", 2.0),
        *parts.rounded(parts.oval(0, 11, 25, 25), "#bfe0f2", 1.8),
        _path("M-25,13 Q-12,4 0,13 Q12,22 25,12 C25,46 -25,46 -25,13 Z", BLUE, 1.2),
        _lit("M-17,4 Q-12,-10 2,-10 Q-8,-4 -11,6 Z", 0.8),
    ]


def _sachet(paint: str, name: str) -> list[str]:
    """A foil sachet about its middle, 190 by 250, sealed at its head and foot."""
    d = "M-95,-122 L95,-122 Q90,0 95,122 L-95,122 Q-90,0 -95,-122 Z"
    ribs = " ".join(f"M{x},-120 L{x},-104 M{x},104 L{x},120" for x in range(-88, 92, 8))
    band = "M-93,-94 L93,-94 L91,-34 L-91,-34 Z"
    return [
        f'<g transform="translate(5 6)">{_dim(d, 0.24)}</g>',
        *pouch.cloth(d, paint, 2.6),
        _line("M-94,-102 L94,-102 M-94,102 L94,102", 1.8),
        _line(ribs, 1.2, ' stroke-opacity=".45"'),
        _path(band, BLUE, 1.6),
        *parts.words(name, 0, -92, 168, 56, "#ffffff", 2),
        parts.at(0, 34, _washer(), 1.12),
        pouch.over(d, "side"),
        _highlight("M-82,-26 Q-78,40 -84,96", 5, 0.8),
        _dim("M70,-98 Q62,0 72,98 L88,98 Q82,0 88,-98 Z", 0.07),
    ]


def descaler_sachets(paint: str, fill: Fill, label: str | None, name: str = "") -> list[str]:
    """Three sachets of descaler, fanned."""
    return [
        *parts.stage(354, 150),
        parts.at(142, 206, _sachet(_shade(paint, 0.08), name), 0.98, -13, "sachet"),
        parts.at(262, 206, _sachet(_shade(paint, 0.04), name), 0.98, 13, "sachet"),
        parts.at(202, 208, _sachet(paint, name), 1.14, 0, "sachet"),
    ]


DRAWINGS = {
    "laundry powder box": powder_box,
    "laundry sheet sleeve": sheet_sleeve,
    "descaler sachets": descaler_sachets,
}
