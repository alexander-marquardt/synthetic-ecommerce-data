"""The food printed on a tin's label (gen#1195).

Each picture is drawn about (0, 0), 156 wide and 100 high at most, and the label places it.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import _highlight, _line, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_tin_parts import leaf, oval

LINE = 1.5


def _lump(d: str, color: str, extra: str = "") -> str:
    return _path(d, color, LINE, extra, _shade(color, 0.55))


def _round(x: float, y: float, r: float, color: str) -> list[str]:
    """A ball of ``color``: its shaded far side and its gloss."""
    return [
        _lump(oval(x, y, r, r), color),
        f'<path d="M{x + r * 0.95:.1f},{y - r * 0.2:.1f} A{r:g},{r:g} 0 0 1 {x - r * 0.5:.1f},{y + r * 0.86:.1f} Q{x + r * 0.5:.1f},{y + r * 0.6:.1f} {x + r * 0.95:.1f},{y - r * 0.2:.1f} Z" fill="#000000" fill-opacity=".18"/>',
        _highlight(f"M{x - r * 0.55:.1f},{y - r * 0.25:.1f} Q{x - r * 0.4:.1f},{y - r * 0.6:.1f} {x:.1f},{y - r * 0.62:.1f}", max(1.4, r * 0.16), 0.75),
    ]  # fmt: skip


def _tomato(x: float, y: float, r: float) -> list[str]:
    calyx = " ".join(
        f"M{x:g},{y - r * 0.72:.1f} L{x + r * 0.62 * math.cos(a):.1f},{y - r * 0.72 + r * 0.34 * math.sin(a):.1f}"
        for a in (0.3, 1.1, 2.0, 2.8, 3.8, 5.4)
    )
    return [*_round(x, y, r, "#d23a26"), _line(calyx, r * 0.13, "", "#3f7d34")]


def _basil(x: float, y: float) -> list[str]:
    return [*leaf(x, y, -26, -14, "#3f8a3c"), *leaf(x, y, 24, -18, "#4b9a45"), *leaf(x, y, 0, -30, "#57a84f")]


def _dice(spots: tuple[tuple[float, float], ...], color: str, s: float = 11) -> list[str]:
    """Cut chunks: each a lit top over a front."""
    out = []
    for x, y in spots:
        out += [
            _lump(f"M{x - s:g},{y - s * 0.3:.1f} L{x - s * 0.2:.1f},{y - s * 0.8:.1f} L{x + s:g},{y - s * 0.4:.1f} L{x + s * 0.9:.1f},{y + s * 0.5:.1f} L{x + s * 0.1:.1f},{y + s * 0.9:.1f} L{x - s * 0.9:.1f},{y + s * 0.4:.1f} Z", color),
            f'<path d="M{x - s * 0.8:.1f},{y - s * 0.3:.1f} L{x - s * 0.2:.1f},{y - s * 0.65:.1f} L{x + s * 0.8:.1f},{y - s * 0.32:.1f} L{x + s * 0.1:.1f},{y + s * 0.1:.1f} Z" fill="#ffffff" fill-opacity=".38"/>',
        ]
    return out  # fmt: skip


def chopped_tomatoes() -> list[str]:
    heap = ((-52, 34), (-28, 38), (-4, 34), (20, 39), (46, 34), (64, 38), (-40, 20), (30, 22))
    return [*_tomato(-34, -8, 32), *_tomato(30, -12, 34), *_dice(heap, "#d9432c"), *_basil(2, 26)]


def whole_tomatoes() -> list[str]:
    pool = "M-74,26 Q-70,8 -40,14 Q0,4 42,14 Q72,8 74,28 Q66,48 0,48 Q-66,48 -74,26 Z"
    return [
        _lump(pool, "#b9281c"),
        *_tomato(-42, 4, 28), *_tomato(40, 6, 28), *_tomato(0, -12, 32),
        _highlight("M-60,34 Q-20,44 30,40", 3, 0.5),
    ]  # fmt: skip


def baked_beans() -> list[str]:
    bean, out = "#d2762c", [_lump("M-76,16 Q-60,-34 0,-38 Q60,-34 76,16 Q60,48 0,48 Q-60,48 -76,16 Z", "#a9421c")]
    spots = (
        (-28, -24, 20), (4, -28, -12), (34, -20, 30), (-52, -4, -30), (-20, -4, 12), (14, -6, 40), (46, -2, -14),
        (-60, 18, 24), (-34, 18, -20), (-4, 16, 16), (28, 18, -24), (58, 18, 34), (-44, 36, 8), (-14, 36, -12), (18, 37, 10), (44, 35, -20),
    )  # fmt: skip
    for x, y, a in spots:
        out.append(
            f'<g transform="translate({x} {y}) rotate({a})">'
            + _lump("M-15,-1 C-15,-12 13,-12 15,-1 C16,9 6,10 0,6 C-6,10 -15,9 -15,-1 Z", bean)
            + _highlight("M-9,-4 Q-2,-8 7,-5", 2.6, 0.75)
            + "</g>"
        )
    return out


def coconut_milk() -> list[str]:
    shell, flesh = "#6b4226", "#fffdf6"
    fibers = " ".join(f"M{-52 + k * 9},{-30 + abs(4 - k) * 2.4:.1f} L{-50 + k * 9},{-12 + abs(4 - k):.1f}" for k in range(9))
    splash = "M-70,40 Q-66,26 -46,30 Q-34,14 -22,28 Q4,22 18,30 Q36,18 46,30 Q70,28 72,42 Q40,50 0,49 Q-50,50 -70,40 Z"
    return [
        # the far half, whole side out, then the near half open with its milk
        _lump(oval(-16, -8, 42, 38), shell),
        _line(fibers, 1.6, ' stroke-opacity=".6"', _tint(shell, 0.45)),
        _lump(oval(26, 4, 44, 40), shell),
        _lump(oval(26, 1, 38, 34), flesh),
        _lump(oval(26, 7, 27, 21), "#e9e6da"),
        _lump(oval(26, 11, 25, 16), "#ffffff"),
        _highlight("M10,6 Q22,0 38,4", 2.4, 1),
        _lump(splash, "#ffffff"),
        _line("M-52,40 Q-20,34 20,41", 1.4, ' stroke-opacity=".35"'),
    ]  # fmt: skip


def chickpeas() -> list[str]:
    pea, out = "#dcb26a", []
    rows = ((-26, 5, -52), (-9, 6, -62), (9, 6, -58), (28, 7, -66), (-42, 2, -14))
    for y, n, x0 in sorted(rows):
        for k in range(n):
            x = x0 + k * 22 + (3 if k % 2 else 0)
            out += [*_round(x, y + (2 if k % 2 else -1), 13, pea), _line(f"M{x + 2},{y + 1} q4,3 3,8", 1.3, ' stroke-opacity=".7"', _shade(pea, 0.5))]
    return out


def _peach_slice(x: float, y: float, a: float) -> str:
    return (
        f'<g transform="translate({x} {y}) rotate({a})">'
        + _lump("M-32,8 Q-22,-22 0,-22 Q22,-22 32,8 Q16,-4 0,-4 Q-16,-4 -32,8 Z", "#f0942e")
        + '<path d="M-27,2 Q-16,-7 0,-7 Q16,-7 27,2 Q16,-4 0,-4 Q-16,-4 -27,2 Z" fill="#c8421c" fill-opacity=".6"/>'
        + _highlight("M-19,-9 Q-10,-17 6,-17", 3, 0.8)
        + "</g>"
    )


def peach_slices() -> list[str]:
    return [
        *_round(-34, -12, 32, "#ee8a3a"),
        '<path d="M-60,-28 A32,32 0 0 0 -50,14 Q-44,-10 -60,-28 Z" fill="#c22f2a" fill-opacity=".55"/>',
        _line("M-32,-43 Q-24,-14 -34,18", 1.8, ' stroke-opacity=".5"', "#8a3a12"),
        *leaf(-32, -42, 36, -4, "#4b9a45"),
        _peach_slice(28, -12, 20), _peach_slice(44, 12, 8), _peach_slice(-6, 32, -8), _peach_slice(34, 38, 4),
    ]  # fmt: skip


def _segment(x: float, y: float, a: float, s: float = 1) -> str:
    return (
        f'<g transform="translate({x} {y}) rotate({a}) scale({s})">'
        + _lump("M-24,6 Q-20,-18 2,-18 Q22,-16 24,6 Q0,16 -24,6 Z", "#f38b1c")
        + _line("M-14,3 L-8,-11 M-4,6 L-1,-13 M7,6 L7,-12 M16,4 L13,-9", 1.2, ' stroke-opacity=".6"', "#ffd9a0")
        + _highlight("M-16,-7 Q-10,-13 0,-14", 2.4, 0.8)
        + "</g>"
    )


def mandarins() -> list[str]:
    return [
        *_round(-30, -10, 33, "#ee7a14"),
        *leaf(-30, -41, 34, -5, "#3f8a3c"),
        _line("M-33,-42 L-29,-36", 4, "", "#4a6a2a"),
        _segment(28, -16, 14), _segment(52, 8, -20), _segment(8, 22, -6), _segment(-34, 36, 6), _segment(34, 36, 4),
    ]  # fmt: skip


def stewed_apples() -> list[str]:
    apple = "M-30,-28 C-58,-44 -70,-10 -56,16 C-48,34 -36,32 -30,28 C-22,32 -10,32 -2,14 C10,-14 -6,-44 -30,-28 Z"
    chunks = ((20, -4), (44, 4), (62, 22), (24, 20), (4, 34), (40, 36), (-18, 40), (62, 40))
    return [
        _lump(apple, "#8fbf3f"),
        '<path d="M-6,-32 C10,-14 -2,20 -20,30 Q-8,30 -2,14 C6,-4 4,-22 -6,-32 Z" fill="#000000" fill-opacity=".16"/>',
        _highlight("M-54,-8 Q-52,-26 -40,-28", 5, 0.75),
        _line("M-30,-27 Q-30,-40 -22,-48", 3.2, "", "#6b4226"),
        *leaf(-28, -36, 28, -8, "#4b9a45"),
        *_dice(chunks, "#ecd083", 13),
    ]  # fmt: skip


def _soup(color: str, garnish: list[str]) -> list[str]:
    """A bowl of soup with its spoon and a turn of steam."""
    bowl = "M-66,-2 A66,17 0 0 0 66,-2 Q62,40 26,46 L-26,46 Q-62,40 -66,-2 Z"
    return [
        _line("M-22,-24 q-8,-9 0,-17 q6,-6 1,-10 M4,-26 q-8,-9 0,-15 q6,-6 1,-11", 3, ' stroke-opacity=".75"', "#ffffff"),
        _lump(oval(0, -2, 66, 17), "#f4f1ea"),
        _lump(oval(0, 0, 57, 12.5), color),
        _highlight("M-46,-2 Q-30,-9 -4,-9", 2.6, 0.6),
        *garnish,
        _lump(bowl, "#f4f1ea"),
        '<path d="M66,-2 Q62,40 26,46 L4,46 Q46,34 50,10 Q62,6 66,-2 Z" fill="#000000" fill-opacity=".14"/>',
        _line("M-60,16 Q0,36 60,16", 4, "", color),
        _highlight("M-50,20 Q-44,34 -30,40", 4, 0.95),
    ]


def tomato_soup() -> list[str]:
    return _soup("#cf3b22", [*leaf(2, 2, -18, -5, "#4b9a45"), *leaf(2, 2, 20, -4, "#3f8a3c")])


def leek_soup() -> list[str]:
    rings = "".join(_lump(oval(x, y, 7, 3), "#a9cf74") + _line(oval(x, y, 3.6, 1.4), 1, "", "#5c8f3a") for x, y in ((-18, 2), (6, -4), (24, 3)))
    return _soup("#e9e2b8", [rings])


def carrot_soup() -> list[str]:
    return _soup("#e8842a", [*leaf(-4, 2, -14, -6, "#4b9a45"), *leaf(-4, 2, 13, -7, "#57a84f"), *leaf(-4, 3, 18, 3, "#3f8a3c")])


def new_potatoes() -> list[str]:
    skin, out = "#e3c684", []
    for x, y, a, s in ((-24, -20, -12, 1), (22, -22, 14, 1.05), (-46, 12, 10, 1), (0, 8, -8, 1.1), (46, 10, 8, 1), (-24, 34, 4, 0.95), (26, 35, -10, 1)):
        out.append(
            f'<g transform="translate({x} {y}) rotate({a}) scale({s})">'
            + _lump("M-27,2 C-28,-20 24,-24 28,-2 C30,20 -24,22 -27,2 Z", skin)
            + '<path d="M28,-2 C30,20 -20,21 -26,8 C-4,14 20,10 28,-2 Z" fill="#000000" fill-opacity=".14"/>'
            + _line("M-8,2 l4,1 M10,-6 l4,1 M4,8 l3,0", 1.8, ' stroke-opacity=".6"', _shade(skin, 0.5))
            + _highlight("M-17,-6 Q-10,-13 4,-14", 3.6, 0.7)
            + "</g>"
        )
    return [*out, *leaf(2, 22, -20, -8, "#4b9a45"), *leaf(2, 22, 18, -10, "#57a84f")]


def carrots() -> list[str]:
    coin, out = "#ee8426", []
    root = "M-70,-34 C-62,-50 -44,-44 -38,-36 L46,-8 Q56,-4 45,-1 L-44,-10 C-66,-8 -76,-22 -70,-34 Z"
    out += [
        *leaf(-66, -30, -10, -20, "#4b9a45"), *leaf(-66, -30, 12, -20, "#57a84f"),
        _lump(root, "#ea7a1c"),
        _line("M-46,-36 l-4,9 M-26,-28 l-3,8 M-2,-20 l-3,7 M18,-13 l-2,5", 1.6, ' stroke-opacity=".6"', "#a84a0c"),
        _highlight("M-58,-36 Q-46,-40 -32,-31 L0,-20", 3, 0.6),
    ]  # fmt: skip
    for x, y in ((-54, 14), (-22, 10), (12, 14), (46, 12), (-38, 32), (-4, 32), (30, 34), (62, 32)):
        out += [
            _lump(oval(x, y + 4, 18, 11), _shade(coin, 0.2)),
            _lump(oval(x, y, 18, 11), coin),
            f'<path d="{oval(x, y, 8, 4.6)}" fill="#f7b04e"/>',
            _highlight(f"M{x - 13},{y - 3} Q{x - 8},{y - 8} {x + 2},{y - 8}", 2, 0.75),
        ]
    return out


def sweetcorn() -> list[str]:
    cob = "M-62,2 C-62,-28 -20,-34 24,-30 C58,-26 72,-10 72,-4 C70,8 50,22 16,24 C-24,28 -60,26 -62,2 Z"
    rows = "".join(
        _lump(f"M{x - 6.5:.1f},{y - 5} q6.5,-5 13,0 l0,9 q-6.5,4 -13,0 Z", "#f6c832")
        for y, x0, n in ((-19, -34, 7), (-7, -46, 9), (5, -46, 9), (16, -34, 6))
        for x in (x0 + 13 * k for k in range(n))
    )
    loose = [e for x, y in ((-40, 40), (-14, 43), (12, 38), (36, 42), (58, 34)) for e in _round(x, y, 7.5, "#f6c832")]
    return [
        _lump("M-30,-34 Q-78,-34 -78,2 Q-78,34 -24,32 Q-50,20 -52,0 Q-50,-22 -30,-34 Z", "#6aa84a"),
        _lump(cob, "#e0a81c"),
        rows,
        _lump("M-76,0 Q-66,40 0,28 Q-36,18 -46,2 Q-60,-6 -76,0 Z", "#7fbf57"),
        _highlight("M-26,-22 Q6,-29 38,-22", 3.4, 0.7),
        *loose,
    ]


def _fish(color: str, x: float = 0, y: float = 0, s: float = 1) -> str:
    """A tuna: a dark back, a silver belly, a crescent tail and its row of finlets."""
    body = "M-62,2 C-44,-26 10,-28 44,-4 L52,-3 L52,4 L44,5 C10,26 -40,26 -62,2 Z"
    belly = "M-62,2 C-30,8 10,8 46,2 L44,5 C10,26 -40,26 -62,2 Z"
    return (
        f'<g transform="translate({x} {y}) scale({s})">'
        + _lump("M48,0 Q60,-12 76,-28 Q68,0 76,28 Q60,12 48,1 Z", _shade(color, 0.2))
        + _lump("M-14,-20 Q-2,-40 12,-38 Q6,-28 10,-20 Z", _shade(color, 0.2))
        + _lump("M-4,20 Q8,38 20,36 Q14,28 18,16 Z", _shade(color, 0.2))
        + _lump(body, color)
        + f'<path d="{belly}" fill="#e6edf0" fill-opacity=".92"/>'
        + _line("M-40,-10 Q-32,2 -40,14", 1.6, "", _shade(color, 0.5))
        + _line("M22,-15 l4,-6 M30,-11 l4,-6 M38,-7 l4,-5 M26,16 l4,6 M34,12 l4,5", 2.4, "", "#e8c23a")
        + _lump("M-34,4 Q-18,6 -10,14 Q-24,16 -34,4 Z", _shade(color, 0.25))
        + '<circle cx="-48" cy="-3" r="4.4" fill="#ffffff"/><circle cx="-48" cy="-3" r="2.4" fill="#1b2530"/>'
        + _highlight("M-36,-14 Q-10,-21 18,-13", 3, 0.6)
        + "</g>"
    )


def _drops(spots: tuple[tuple[float, float, float], ...], color: str) -> list[str]:
    return [
        _lump(f"M{x},{y - s} Q{x + s * 0.9:.1f},{y + s * 0.2:.1f} {x},{y + s * 0.8:.1f} Q{x - s * 0.9:.1f},{y + s * 0.2:.1f} {x},{y - s} Z", color)
        for x, y, s in spots
    ]


def tuna_in_water() -> list[str]:
    waves = "M-72,30 q9,-9 18,0 t18,0 t18,0 t18,0 t18,0 t18,0 t18,0 t18,0"
    return [_fish("#33609c"), _line(waves, 4, "", "#5fb0d8"), _line(waves.replace("30", "40", 1), 3, "", "#9ad0e8"), *_drops(((-66, -26, 7), (52, -36, 6)), "#8fcbe6")]


def tuna_in_oil() -> list[str]:
    return [_fish("#46688c", 0, -10), *_olives(4, 32)]


def _olives(x: float, y: float) -> list[str]:
    """A sprig of olive leaves with two olives on it."""
    out = [_line(f"M{x - 58},{y + 4} Q{x},{y - 10} {x + 58},{y + 2}", 2.4, "", "#6d7a34")]
    for dx, dy, lx, ly in ((-46, 1, 18, -14), (-24, -3, 18, -14), (2, -4, 20, -13), (28, -2, 22, -12), (-34, 0, 16, 13), (22, -3, 22, 13)):
        out += leaf(x + dx, y + dy, lx, ly, "#7f9a4a")
    for dx in (-10, 8):
        out += [_lump(oval(x + dx, y + 8, 7.5, 10), "#6f8a2c"), _highlight(f"M{x + dx - 3},{y + 3} l0,6", 2.2, 0.8)]
    return out


def _steak(x: float, y: float, s: float) -> str:
    """A thick tuna steak: rings of grain round its bone."""
    meat = "#d98f86"
    return (
        f'<g transform="translate({x} {y}) scale({s})">'
        + _lump("M-38,0 L-38,12 Q-30,30 2,30 Q34,28 38,10 L38,0 Z", _shade(meat, 0.28))
        + _lump("M-38,0 C-38,-26 -12,-28 0,-18 C14,-30 40,-24 38,0 C36,22 -36,24 -38,0 Z", meat)
        + _line("M-28,0 C-26,-16 -10,-16 -2,-8 M28,0 C26,-18 10,-18 2,-8 M-20,8 Q0,16 22,7 M-18,0 Q-12,-8 -6,-3 M18,0 Q12,-9 6,-3", 1.8, ' stroke-opacity=".8"', "#f6d3cb")
        + _line("M0,-17 L0,14", 2, ' stroke-opacity=".6"', _shade(meat, 0.4))
        + _highlight("M-29,-10 Q-20,-21 -8,-18", 3, 0.7)
        + "</g>"
    )  # fmt: skip


def steaks_in_brine() -> list[str]:
    return [_steak(24, -14, 1), _steak(-24, 14, 1.1), *_drops(((-60, -26, 9), (-42, -36, 7), (62, 30, 9)), "#8fcbe6")]


def steaks_in_sunflower_oil() -> list[str]:
    petals = "".join(
        f'<g transform="translate(42 -14) rotate({a})">' + _lump("M0,-12 Q9,-24 0,-34 Q-9,-24 0,-12 Z", "#f5bf1e") + "</g>"
        for a in range(0, 360, 30)
    )
    return [petals, _lump(oval(42, -14, 13, 13), "#5a3a1e"), _line("M36,-18 l0,1 M42,-20 l0,1 M48,-17 l0,1 M38,-11 l0,1 M45,-9 l0,1", 2.4, "", "#b98a4a"), _steak(-22, 12, 1.2)]


def sardines() -> list[str]:
    """Three sardines side by side, heads to the left."""
    out = []
    for x, y in ((8, -32), (-6, 0), (8, 32)):
        out.append(
            f'<g transform="translate({x} {y}) scale(1.5 1)">'
            + _lump("M46,0 L64,-12 Q60,0 64,12 Z", "#6f8794")
            + _lump("M-60,0 C-46,-16 10,-17 50,-2 L50,2 C10,16 -46,15 -60,0 Z", "#8fa6b2")
            + '<path d="M-60,0 C-30,4 20,4 50,1 L50,2 C10,16 -46,15 -60,0 Z" fill="#f1f5f6"/>'
            + _line("M-42,-10 Q-36,0 -42,10", 1.5, "", "#40525c")
            + _line("M-28,-5 l1,0 M-16,-6 l1,0 M-4,-6 l1,0 M8,-6 l1,0 M20,-5 l1,0", 3.2, "", "#3c5866")
            + '<circle cx="-49" cy="-3" r="2.6" fill="#16202a"/>'
            + _highlight("M-32,-10 Q-6,-14 24,-8", 2.4, 0.8)
            + "</g>"
        )
    return out
