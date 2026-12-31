"""Coffee beans in their valve bag, coffee pods in an open box, and cartons of sugar (gen#1195).
See :mod:`boxed_looks`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import random

from synthetic_ecommerce_data.domains.retail import kit_boxed_parts as parts
from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as pouch
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

BEAN = "#6b4128"
DARK_BEAN = "#3d2417"
KRAFT = "#b98d5e"


def _bean(color: str) -> list[str]:
    """A roasted bean about its middle, 40 long, its crease up."""
    return [
        *parts.rounded(parts.oval(0, 0, 20, 13), color, 1.6),
        _line("M-17,3 Q-7,-6 1,0 Q9,6 17,-3", 3, "", _shade(color, 0.5)),
        _highlight("M-10,-7 Q-2,-11 7,-9", 2, 0.55),
    ]


def bean_bag(
    paint: str,
    fill: Fill,
    label: str | None,
    origin: str = "",
    roast: str = "",
    weight: str = "",
    valve: str = "",
) -> list[str]:
    """A gusseted bag of whole beans: its crimped seal, its label, its valve where the record
    states one, and beans spilled at its foot."""
    front = "M78,58 L300,58 L310,120 Q316,240 310,350 L68,350 Q62,240 68,120 Z"
    side = "M302,60 L318,62 L344,120 Q350,236 342,334 L310,350 Q316,240 310,120 Z"
    seal = pouch.box(76, 32, 304, 62, 3)
    ink = parts.print_on(fill.accent)
    bean = DARK_BEAN if "dark" in roast.lower() else BEAN
    out = [
        *parts.stage(354, 160),
        _path(side, _shade(paint, 0.26), 2.8),
        pouch.over(side, "fall"),
        _line("M314,64 Q330,200 326,340", 1.8, ' stroke-opacity=".5"'),
        *pouch.cloth(front, paint, 3.0),
        *pouch.cloth(seal, _shade(paint, 0.06), 2.4),
        _line(" ".join(f"M{x},36 L{x},58" for x in range(84, 302, 8)), 1.1, ' stroke-opacity=".45"'),
        _highlight("M84,40 L296,40", 2, 0.5),
        _lit("M92,72 Q78,200 86,336 L104,336 Q96,200 112,72 Z", 0.24),
        _dim("M284,70 Q300,200 292,340 L306,340 Q310,220 298,70 Z", 0.12),
        _line("M96,72 Q132,90 190,76 M210,82 Q258,92 290,74", 1.6, ' stroke-opacity=".35"'),
    ]  # fmt: skip
    if valve:
        out += [
            f'<g class="valve">{_dim(parts.oval(191, 107, 18, 18), 0.25)}',
            *parts.rounded(parts.oval(189, 104, 17, 17), _tint(paint, 0.35), 2.0),
            _line(parts.oval(189, 104, 10, 10), 1.4, ' stroke-opacity=".6"'),
            _line("M184,104 l0,0.1 M194,104 l0,0.1 M189,99 l0,0.1 M189,109 l0,0.1", 3.2),
            "</g>",
        ]
    card = pouch.box(84, 134, 294, 262, 8)
    band = pouch.box(84, 134, 294, 172, 8)
    out += [
        _dim(pouch.box(87, 139, 297, 267, 8), 0.2),
        _path(card, "#fdfaf2", 2.0),
        _path(band, fill.accent, 1.6),
        *parts.words(origin or "Whole Beans", 189, 136, 190, 34, ink, 1),
        *parts.words(label or "Coffee", 189, 176, 190, 46, parts.DARK, 1),
        *parts.words(roast or "Whole Beans", 189, 219, 176, 20, "#6b5a48", 1),
        *([_word(weight, 189, 248, 120, 17, parts.DARK)] if weight else []),
        pouch.over(card, "side"),
    ]
    dice = random.Random("beans")
    beans = parts.Stamp(_bean(bean))
    out.append(beans.defs)
    for i, x in enumerate((60, 98, 134, 172, 212, 250, 290, 328, 78, 118, 156, 196, 236, 276, 314)):
        y = (320 if i < 8 else 343) + dice.uniform(-4, 4)
        out.append(beans.at(x, y, 1.08, dice.uniform(-70, 70), "bean"))
    return out


def pod_box(
    paint: str, fill: Fill, label: str | None, origin: str = "", count: str = "30", roast: str = ""
) -> list[str]:
    """The box open, every pod of the pack in its rows."""
    behind, before = parts.open_box(132, 290, paint, _shade(paint, 0.2))
    out = [
        *parts.stage(358, 160),
        *behind,
        *parts.words(origin or "Coffee", 200, 42, 240, 44, fill.accent, 1),
        *parts.words(roast, 200, 88, 220, 26, parts.CREAM, 1),
    ]
    across = 6
    pod = parts.Stamp(_pod(fill.accent))
    out.append(pod.defs)
    down = -(-int(count) // across)
    for i in range(int(count)):
        row, col = divmod(i, across)
        share = (row + 0.5) / down
        half = 142 + 24 * share
        x = 200 + half * (2 * (col + 0.5) / across - 1)
        out.append(pod.at(x, 137 + 146 * share, half / 166, 0, "pod"))
    return [
        *out,
        *before,
        *parts.words(label or "Coffee", 160, 298, 220, 48, fill.accent, 1),
        *_seal(308, 324, count),
    ]


def _pod(foil: str) -> list[str]:
    """A pod standing rim up: the kraft cup under its rim, the foil lid on top."""
    return [
        _path("M-23,1 L-17,17 Q0,23 17,17 L23,1 Z", _shade(KRAFT, 0.25), 1.6),
        *parts.rounded(parts.oval(0, 0, 25, 13), KRAFT, 1.8),
        _path(parts.oval(0, -1, 20, 9.6), foil, 1.2),
        _lit("M-17,-3 Q-10,-10 3,-10 Q-6,-4 -10,4 Z", 0.5),
        _line("M-9,0 Q0,-4 9,0", 1.2, ' stroke-opacity=".5"'),
    ]


def _seal(x: float, y: float, count: str) -> list[str]:
    """The count of the pack in a round print on the box."""
    return [
        _path(parts.oval(x, y, 34, 25), "#fdfaf2", 1.8),
        _word(count, x, y - 5, 44, 24, parts.DARK),
        _word("pods", x, y + 13, 40, 11, parts.DARK),
    ]


def _heap(cx: float, foot: float, wide: float, tall: float, sugar: str) -> list[str]:
    """A heap of sugar, its crystals catching the light."""
    d = (
        f"M{cx - wide:.1f},{foot:.1f} C{cx - wide * 0.6:.1f},{foot - tall * 0.25:.1f} {cx - wide * 0.4:.1f},{foot - tall:.1f} {cx:.1f},{foot - tall:.1f} "
        f"C{cx + wide * 0.42:.1f},{foot - tall:.1f} {cx + wide * 0.6:.1f},{foot - tall * 0.2:.1f} {cx + wide:.1f},{foot:.1f} Z"
    )
    spot = (cx, foot - tall * 0.34, wide * 0.62, tall * 0.3)
    return [
        _path(d, sugar, 1.8),
        pouch.over(d, "round"),
        parts.specks("dark crystals", 150, spot, 2.4, 2.0, _shade(sugar, 0.28)),
        parts.specks("bright crystals", 170, spot, 2.2, 2.0, _tint(sugar, 0.75)),
    ]


def sugar_carton(
    paint: str, fill: Fill, label: str | None, kind: str = "", weight: str = "", spout: str = ""
) -> list[str]:
    """A carton of sugar with a heap of its own crystals printed on the front, and a pour flap on
    top where the record says that it closes again."""
    x0, x1, y0, foot = 74, 290, 62, 354
    caster = parts.is_dark(paint) is False
    band = fill.accent if caster else _shade(paint, 0.42)
    window = pouch.box(x0 + 14, 214, x1 - 14, 340, 12)
    sugar = "#fdfdfb" if caster else _tint(paint, 0.12)
    out = [
        *parts.stage(356, 145),
        *parts.carton(x0, y0, x1, foot, paint, 42, 24),
        _path(parts.poly((x0, 92), (x1, 92), (x1, 200), (x0, 200)), band, 1.6),
        pouch.over(parts.poly((x0, 92), (x1, 92), (x1, 200), (x0, 200)), "side"),
        _path(parts.poly((x1, 92), (x1 + 42, 68), (x1 + 42, 176), (x1, 200)), _shade(band, 0.26), 1.6),
        *parts.words(kind or "White", 182, 98, 176, 52, parts.print_on(band), 1),
        *parts.words(label or "Sugar", 182, 150, 196, 42, parts.print_on(band), 1),
        _path(window, _shade(band, 0.35), 1.8),
        *_heap(182, 339, 90, 104, sugar),
        *([_path(pouch.box(194, 222, 268, 250, 6), "#fdfaf2", 1.4), _word(weight, 231, 236, 64, 18, parts.DARK)] if weight else []),
    ]  # fmt: skip
    if spout:
        out += [
            f'<g class="spout">{_path(parts.poly((206, 60), (226, 30), (296, 30), (276, 60)), _tint(paint, 0.2), 2.2)}',
            _path(parts.poly((276, 60), (296, 30), (298, 52)), _shade(paint, 0.22), 2.0),
            _dim(parts.poly((206, 60), (276, 60), (280, 54), (210, 54)), 0.25),
            _highlight("M230,34 L290,34", 2, 0.8),
            "</g>",
        ]
    return out


DRAWINGS = {"coffee bean bag": bean_bag, "coffee pod box": pod_box, "sugar carton": sugar_carton}
