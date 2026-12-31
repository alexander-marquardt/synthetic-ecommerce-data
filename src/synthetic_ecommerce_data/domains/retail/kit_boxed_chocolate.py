"""Four boxes of sweet things (gen#1195): foil chocolate coins, squares of tablet, and a train of
milk or of dark chocolate. See :mod:`boxed_looks`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import random
from collections.abc import Callable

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

MILK = "#8f5a38"
DARK_CHOCOLATE = "#55301f"
TABLET = "#dcab6c"
PAPER = "#f7ecd6"


def _coin(peeled: bool = False) -> list[str]:
    """A foil coin lying flat, 72 across: its milled rim and a star. A peeled one shows its
    chocolate under the turned-back foil."""
    face = MILK if peeled else parts.GOLD
    star = "M0,-15 L4,-5 L17,-4 L7,3 L10,13 L0,7 L-10,13 L-7,3 L-17,-4 L-4,-5 Z"
    out = parts.slab(
        parts.ring(0, 0, 35, 36, 0.8, 0.72),
        face,
        8,
        [
            _line(parts.oval(0, 0, 28, 20), 1.8, "", _shade(face, 0.36)),
            _path(star, _tint(face, 0.22), 1.2, "", _shade(face, 0.4)),
            _highlight("M-25,-9 Q-16,-20 2,-21", 3, 0.85),
        ],
    )
    if peeled:
        foil = (
            "M-36,2 C-34,-14 -22,-24 -6,-26 L-12,-12 L-20,-8 L-18,2 L-28,6 L-24,18 Q-36,14 -36,2 Z"
        )
        out += [
            _path(foil, _tint(parts.GOLD, 0.3), 1.8),
            _line("M-30,2 L-22,-6 M-24,-12 L-14,-18", 1.4, ' stroke-opacity=".6"'),
            _lit("M-32,-2 Q-28,-14 -14,-20 L-20,-10 Z", 0.6),
        ]
    return out


def coin_box(paint: str, fill: Fill, label: str | None, name: str = "") -> list[str]:
    """A small open box heaped with foil coins, two of them fallen out in front, one unwrapped."""
    behind, before = parts.open_box(130, 250, paint, _shade(paint, 0.3), foot=350, x0=44, x1=356)
    dice = random.Random("coins")
    out = [
        *parts.stage(356, 160),
        *behind,
        parts.at(200, 84, _coin(), 1.35, 0),
        parts.at(110, 86, _coin(), 0.86, -14),
        parts.at(290, 86, _coin(), 0.86, 14),
    ]
    coin = parts.Stamp(_coin())
    out.append(coin.defs)
    for y, across, wide in ((148, 5, 104), (172, 6, 118), (198, 5, 112), (224, 6, 128)):
        for i in range(across):
            x = 200 + wide * (2 * i / (across - 1) - 1)
            out.append(coin.at(x, y + dice.uniform(-5, 5), 1.0, dice.uniform(-24, 24), "coin"))
    return [
        *out,
        *before,
        *parts.words(name, 200, 258, 180, 56, parts.print_on(paint), 2),
        coin.at(84, 326, 1.02, -8, "coin"),
        parts.at(314, 324, _coin(peeled=True), 1.1, 6, "coin"),
    ]


def _tablet() -> list[str]:
    """A cut square of tablet: grainy, matt, its edges a little rough."""
    d = "M-25,-19 Q0,-22 25,-20 Q28,0 26,19 Q0,22 -26,20 Q-28,0 -25,-19 Z"
    return parts.slab(
        d,
        TABLET,
        11,
        [
            parts.specks("grain", 40, (0, 0, 22, 16), 2, 2, _tint(TABLET, 0.5)),
            parts.specks("grain, dark", 26, (0, 0, 22, 16), 2, 1.8, _shade(TABLET, 0.24)),
            _highlight("M-20,-16 L12,-17", 2, 0.7),
        ],
    )


def _bow(x: float, y: float, color: str) -> list[str]:
    left = "M0,0 C-20,-34 -62,-32 -58,-4 C-56,18 -20,14 0,0 Z"
    right = "M0,0 C20,-34 62,-32 58,-4 C56,18 20,14 0,0 Z"
    return [
        parts.at(
            x,
            y,
            [
                *pouch.cloth("M-4,4 L-34,44 L-18,40 L-12,50 L6,6 Z", _shade(color, 0.12), 1.8),
                *pouch.cloth("M4,4 L34,44 L18,40 L12,50 L-6,6 Z", _shade(color, 0.12), 1.8),
                *pouch.cloth(left, color, 2.0),
                *pouch.cloth(right, color, 2.0),
                _line("M-8,-2 Q-26,-12 -42,-8 M8,-2 Q26,-12 42,-8", 1.6, ' stroke-opacity=".5"'),
                *parts.rounded(pouch.box(-10, -10, 10, 11, 5), color, 2.0),
            ],
        )
    ]


def tablet_box(paint: str, fill: Fill, label: str | None, name: str = "") -> list[str]:
    """The gift box open: squares of tablet in paper cases, a bow on the lid."""
    behind, before = parts.open_box(128, 286, paint, PAPER)
    gold = parts.GOLD
    out = [
        *parts.stage(358, 160),
        *behind,
        *pouch.cloth(parts.poly((63, 70), (337, 70), (339, 90), (61, 90)), gold, 1.8),
        *_bow(200, 78, gold),
    ]
    square = parts.Stamp([_path(parts.ring(0, 6, 31, 20, 1.6, 0.8), "#fffaf0", 1.4), *_tablet()])
    out.append(square.defs)
    for row in range(3):
        share = (row + 0.5) / 3
        half = 144 + 22 * share
        for col in range(5):
            x = 200 + half * (2 * (col + 0.5) / 5 - 1)
            y = 128 + 146 * share
            out.append(square.at(x, y, half / 160, 0, "tablet"))
    return [
        *out,
        *before,
        *parts.words(name, 200, 294, 250, 56, parts.print_on(paint), 1),
        _line("M50,298 L58,346 M350,298 L342,346", 2, "", gold),
    ]


# --------------------------------------------------------------------------
# The chocolate train
# --------------------------------------------------------------------------


def _wheel(x: float, r: float, paint: str) -> list[str]:
    return [
        *parts.rounded(parts.oval(x, -r, r, r), _shade(paint, 0.12), 2.0),
        _line(parts.oval(x, -r, r * 0.62, r * 0.62), 1.6, "", _shade(paint, 0.45)),
        _line(f"M{x - r * 0.6:.1f},{-r} L{x + r * 0.6:.1f},{-r} M{x},{-1.6 * r:.1f} L{x},{-0.4 * r:.1f}", 2, "", _shade(paint, 0.45)),
    ]  # fmt: skip


def _engine(paint: str) -> list[str]:
    """The engine, its funnel to the left: 136 long, standing on the rail at the origin."""
    line = _shade(paint, 0.45)
    return [
        *pouch.cloth("M-68,-16 L-50,-36 L-46,-16 Z", paint, 2.0),
        *pouch.cloth(pouch.box(-56, -84, 16, -34, 12), _tint(paint, 0.06), 2.2),
        _highlight("M-46,-76 L8,-76", 4, 0.45),
        _line("M-34,-83 L-34,-35 M-8,-83 L-8,-35", 3, "", line),
        *pouch.cloth("M-48,-84 L-44,-104 L-52,-116 L-20,-116 L-28,-104 L-24,-84 Z", paint, 2.2),
        *parts.rounded("M-12,-84 Q-12,-100 0,-100 Q12,-100 12,-84 Z", paint, 2.0),
        *pouch.cloth(pouch.box(14, -108, 64, -30, 4), paint, 2.2),
        *pouch.cloth(pouch.box(6, -120, 70, -106, 5), _tint(paint, 0.1), 2.2),
        _path(pouch.box(25, -96, 53, -68, 4), _shade(paint, 0.42), 1.8),
        *pouch.cloth(pouch.box(-58, -38, 68, -22, 4), _shade(paint, 0.1), 2.0),
        *_wheel(-38, 14, paint),
        *_wheel(-6, 14, paint),
        *_wheel(42, 20, paint),
        _line("M-38,-14 L42,-18", 4, "", line),
    ]


def _carriage(paint: str) -> list[str]:
    """A carriage with three windows, on the rail at the origin."""
    return [
        *pouch.cloth(pouch.box(-60, -92, 60, -22, 6), paint, 2.2),
        *pouch.cloth("M-68,-90 Q-62,-108 -40,-108 L40,-108 Q62,-108 68,-90 Z", _tint(paint, 0.1), 2.2),
        *[
            p
            for x in (-36, 0, 36)
            for p in (
                _path(pouch.box(x - 13, -80, x + 13, -54, 4), _shade(paint, 0.42), 1.8),
                _highlight(f"M{x - 9},-56 L{x + 10},-56", 1.6, 0.35),
            )
        ],
        _line("M-54,-44 L54,-44 M-54,-34 L54,-34", 2.2, "", _shade(paint, 0.4)),
        _highlight("M-54,-103 L30,-103", 3, 0.4),
        *_wheel(-36, 14, paint),
        *_wheel(36, 14, paint),
    ]  # fmt: skip


def _coal_truck(paint: str) -> list[str]:
    """The open truck, heaped with chocolate buttons."""
    buttons = [
        p
        for x, y in ((-40, -78), (-18, -84), (6, -86), (28, -82), (44, -76), (-30, -92), (-6, -98), (18, -96), (4, -108))
        for p in parts.slab(parts.oval(x, y, 13, 9), _tint(paint, 0.1), 4, None, 1.4)
    ]  # fmt: skip
    return [
        *buttons,
        *pouch.cloth("M-62,-76 L62,-76 L54,-22 L-54,-22 Z", paint, 2.2),
        _line("M-34,-74 L-30,-24 M0,-74 L0,-24 M34,-74 L30,-24", 2.4, "", _shade(paint, 0.42)),
        _highlight("M-56,-71 L50,-71", 2.6, 0.45),
        *_wheel(-34, 14, paint),
        *_wheel(34, 14, paint),
    ]


def _track(y: float, x0: float, x1: float, paint: str) -> list[str]:
    """Rails and sleepers along ``y``."""
    ties = [
        p
        for x in range(int(x0) + 8, int(x1) - 6, 24)
        for p in pouch.cloth(pouch.box(x, y + 2, x + 13, y + 16, 2), _shade(paint, 0.08), 1.4)
    ]
    return [*ties, *pouch.cloth(pouch.box(x0, y - 1, x1, y + 6, 2), _tint(paint, 0.08), 1.6)]


def _train_box(chocolate: str, second: str, tracked: bool) -> Callable[..., list[str]]:
    """The drawing of a train of ``chocolate`` in its open gift box: the engine and its ``second``
    vehicle in front, two more behind, on a chocolate track when ``tracked``."""

    def drawn(paint: str, fill: Fill, label: str | None, name: str = "") -> list[str]:
        case = pouch.box(30, 32, 370, 356, 14)
        well = pouch.box(44, 84, 356, 344, 10)
        gold = parts.GOLD
        out = [
            *parts.stage(358, 165),
            *pouch.cloth(case, paint, 3.0),
            _highlight("M44,37 L340,37", 2.4, 0.5),
            *parts.words(name, 200, 40, 312, 40, _tint(gold, 0.35), 1),
            _path(well, PAPER, 2.4),
            _dim("M44,94 Q44,84 54,84 L346,84 Q356,84 356,94 L356,100 L44,100 Z", 0.24),
            _dim("M44,100 L52,100 L52,344 Q44,342 44,334 Z", 0.14),
            pouch.over(well, "side"),
        ]
        rows = (205, 326)
        for y in rows:
            if tracked:
                out += _track(y, 50, 350, chocolate)
            else:
                out += [_dim(parts.oval(200, y + 2, 146, 8), 0.2)]
        vehicles = {
            "carriage": ("carriage", _carriage(chocolate)),
            "truck": ("truck", _coal_truck(chocolate)),
        }
        hitch = _shade(chocolate, 0.3)
        out += [
            *[_line(f"M190,{y - 26} L212,{y - 26}", 7) + _line(f"M190,{y - 26} L212,{y - 26}", 3.4, "", hitch) for y in rows],
            parts.at(127, rows[0], vehicles["carriage"][1], 1.0, 0, "carriage"),
            parts.at(274, rows[0], vehicles["carriage"][1], 1.0, 0, "carriage"),
            parts.at(126, rows[1], _engine(chocolate), 1.0, 0, "engine"),
            parts.at(274, rows[1], vehicles[second][1], 1.0, 0, vehicles[second][0]),
        ]  # fmt: skip
        return out

    return drawn


DRAWINGS = {
    "chocolate coin box": coin_box,
    "tablet gift box": tablet_box,
    "milk chocolate train": _train_box(MILK, "carriage", True),
    "dark chocolate train": _train_box(DARK_CHOCOLATE, "truck", False),
}
