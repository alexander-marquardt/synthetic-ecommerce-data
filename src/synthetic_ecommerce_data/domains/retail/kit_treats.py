"""Six iced cupcakes, fifty foil cupcake cases, sugared ring doughnuts and a punnet of strawberries,
each drawn as it is sold (gen#1197). See :mod:`treat_tool_looks` for which product gets which.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as pouch
from synthetic_ecommerce_data.domains.retail import kit_treat_parts as parts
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

SPONGE = "#e3b66f"
CARD = "#c9a677"
CHERRY = "#c3202f"

# --------------------------------------------------------------------------
# Cupcakes
# --------------------------------------------------------------------------


def _pleats(top: float, bottom: float, y0: float, y1: float, n: int, bow: float = 0.0) -> str:
    """The shaded side of each of ``n`` pleats of a case, from its rim at ``y0`` to its foot."""
    out = []
    for i in range(n):
        a, b = 2 * (i + 0.5) / n - 1, 2 * (i + 1) / n - 1
        out.append(
            f"M{top * a:.1f},{y0 + bow * math.sqrt(max(0, 1 - a * a)):.1f} L{top * b:.1f},{y0 + bow * math.sqrt(max(0, 1 - b * b)):.1f} "
            f"L{bottom * b:.1f},{y1 + bow * 0.6 * math.sqrt(max(0, 1 - b * b)):.1f} L{bottom * a:.1f},{y1 + bow * 0.6 * math.sqrt(max(0, 1 - a * a)):.1f} Z"
        )
    return " ".join(out)


def _swirl(icing: str) -> list[str]:
    """Buttercream piped round and up in three turns to a point."""
    tiers = (
        "M-62,-50 C-74,-66 -60,-84 -40,-84 L42,-92 C64,-90 74,-68 61,-52 C40,-34 -42,-34 -62,-50 Z",
        "M-48,-80 C-58,-94 -46,-110 -28,-110 L32,-117 C50,-114 57,-96 46,-83 C28,-68 -32,-67 -48,-80 Z",
        "M-32,-107 C-40,-118 -28,-130 -14,-136 C-4,-141 0,-150 -2,-158 C14,-154 34,-134 31,-113 C22,-98 -20,-97 -32,-107 Z",
    )
    ridges = (
        "M-46,-44 Q-34,-66 -20,-84 M-22,-39 Q-6,-62 6,-88 M6,-38 Q24,-60 32,-90 M34,-42 Q52,-62 54,-84",
        "M-34,-74 Q-24,-92 -14,-111 M-10,-70 Q4,-92 12,-114 M18,-72 Q34,-90 38,-112",
        "M-18,-101 Q-6,-118 -2,-140 M6,-100 Q18,-118 12,-140",
    )
    out = []
    for tier, ridge in zip(tiers, ridges, strict=True):
        out += parts.rounded(tier, icing, 2.0)
        out.append(_line(ridge, 2.4, ' stroke-opacity=".55"', _shade(icing, 0.36)))
    return [
        *out,
        _highlight("M-52,-66 Q-46,-76 -34,-78", 4, 0.7),
        _highlight("M-38,-95 Q-33,-103 -22,-105", 3.4, 0.7),
        _highlight("M-22,-117 Q-14,-126 -5,-132", 3, 0.7),
    ]


def _cupcake(icing: str, case: str, cherry: bool) -> list[str]:
    """One iced cupcake standing on the origin, 158 tall, in its pleated paper case."""
    cup = "M-52,-50 L52,-50 L39,-2 Q0,6 -39,-2 Z"
    top = [
        _line("M4,-168 Q8,-186 26,-192", 3.6, "", "#5b7f34"),
        *parts.rounded(parts.ellipse(0, -160, 16, 15), CHERRY, 1.8),
        _highlight("M-9,-164 Q-7,-170 -1,-171", 3, 0.85),
    ]
    return [
        *parts.shaded(cup, case, 2.0),
        _dim(_pleats(52, 39, -50, 0, 13), 0.26),
        _path("M-56,-46 Q0,-30 56,-46 L54,-56 L-54,-56 Z", SPONGE, 1.6),
        *_swirl(icing),
        *(top if cherry else []),
    ]


def _cupcakes(icing: str, fill: Fill, label: str | None, cherry: bool) -> list[str]:
    """Six cupcakes in two rows on a card tray that has their name on its front."""
    case = fill.accent if not cherry else _tint(icing, 0.72)
    tray = "M34,318 L366,318 L358,360 L42,360 Z"
    laid = [(x, 214, 1.02) for x in (94, 200, 306)] + [(x, 336, 1.06) for x in (88, 200, 312)]
    one = parts.Stamp(_cupcake(icing, case, cherry))
    return [
        *parts.stage(360, 165),
        one.defs,
        _path("M62,204 L338,204 L366,320 L34,320 Z", _shade(CARD, 0.22), 2.2),
        *[one.at(x, y, s, cls="cupcake") for x, y, s in laid],
        *pouch.cloth(tray, CARD, 2.4),
        _highlight("M42,322 L358,322", 2, 0.6),
        *([_word(label, 200, 339, 250, 28)] if label else []),
    ]


def swirl_cupcakes(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Six cupcakes under swirled buttercream."""
    return _cupcakes(paint, fill, label, cherry=False)


def cherry_cupcakes(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Six cupcakes under swirled icing with a cherry on top of each."""
    return _cupcakes(paint, fill, label, cherry=True)


# --------------------------------------------------------------------------
# Foil cupcake cases
# --------------------------------------------------------------------------

#: A foil case: its half width at the rim and the foot, its height, its rim's depth and its pleats.
CASE_TOP, CASE_FOOT, CASE_TALL, CASE_DEEP, PLEATS = 66.0, 46.0, 52.0, 17.0, 17
#: How many cases one stack nests, and how far each stands out of the one under it.
NEST, STEP = 10, 12.0


def _frill(front: bool, half: float, deep: float) -> list[tuple[float, float]]:
    """The crimped rim of a case, its back half or its front half, left to right."""
    n = 2 * PLEATS
    out = []
    for i in range(n + 1):
        a = math.pi * i / n
        wave = 1.0 + (0.035 if i % 2 else -0.035)
        out.append((-half * wave * math.cos(a), (deep if front else -deep) * wave * math.sin(a)))
    return out


def _case_wall(foil: str, tall: float) -> list[str]:
    """The outside of a case whose rim is centered on the origin, ``tall`` of it in sight."""
    front = _frill(True, CASE_TOP, CASE_DEEP)
    half = CASE_TOP + (CASE_FOOT - CASE_TOP) * tall / CASE_TALL
    foot = [
        (half * math.cos(math.pi * i / 8), tall + 11 * math.sin(math.pi * i / 8)) for i in range(9)
    ]
    wall, rim = parts.poly(front + foot), parts.poly(front, close=False)
    return [
        *parts.shaded(wall, foil, 1.5),
        _dim(_pleats(CASE_TOP, half, 0, tall, PLEATS, CASE_DEEP), 0.2),
        _line(rim, 2.6, ' stroke-opacity=".8"', "#ffffff"),
        _line(rim, 0.9),
    ]


def _case_mouth(foil: str) -> list[str]:
    """The open mouth of the top case: its pleated inside, and its flat floor."""
    rim = _frill(False, CASE_TOP, CASE_DEEP) + _frill(True, CASE_TOP, CASE_DEEP)[::-1]
    mouth = parts.poly(rim)
    rays = " ".join(f"M{x:.1f},{y:.1f} L{x * 0.6:.1f},{y * 0.42 + 7:.1f}" for x, y in rim[::2])
    floor = parts.ellipse(0, 7, CASE_TOP * 0.58, CASE_DEEP * 0.42)
    return [
        _path(mouth, _shade(foil, 0.14), 1.6),
        pouch.over(mouth, "round"),
        _line(rays, 1.3, ' stroke-opacity=".45"'),
        _path(floor, _tint(foil, 0.3), 1.0),
        _line(mouth, 1.6),
    ]


def foil_cases(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Fifty foil cupcake cases, nested in five stacks of ten."""
    nested = parts.Stamp(_case_wall(paint, STEP + 8))
    whole = parts.Stamp(_case_wall(paint, CASE_TALL))
    height = STEP * (NEST - 1)
    laid = [(98, 180), (200, 174), (302, 180), (130, 293), (270, 293)]
    mouth = parts.Stamp(_case_mouth(paint))
    out = [*parts.stage(360, 160), nested.defs, whole.defs, mouth.defs]
    for x, foot in laid:
        rims = [mouth.at(0, 0, 1)]
        rims += [
            (nested if i < NEST - 1 else whole).at(0, STEP * i, 1, cls="case") for i in range(NEST)
        ]
        out.append(parts.at(x, foot - height, 1.05 if foot < 250 else 1.1, 0, rims))
    return out


# --------------------------------------------------------------------------
# Doughnuts
# --------------------------------------------------------------------------


def _doughnut(dough: str, sugar: str) -> list[str]:
    """A ring doughnut from above about its middle, 172 across, rolled in sugar."""
    outer = parts.ellipse(0, 0, 86, 82)
    # the hole runs the other way round, so it is cut out whichever fill rule reads it
    hole = (
        "M-24,0 C-24,12 -13,22 0,22 C13,22 24,12 24,0 C24,-12 13,-22 0,-22 C-13,-22 -24,-12 -24,0 Z"
    )
    band = f"{parts.ellipse(0, 0, 80, 76)} M-72,0 C-72,38 -40,68 0,68 C40,68 72,38 72,0 C72,-38 40,-68 0,-68 C-40,-68 -72,-38 -72,0 Z"
    grains, size = [], []
    for i in range(150):
        r = 28 + 54 * math.sqrt((i + 0.5) / 150)
        a = i * 2.39996
        grains.append(f"M{r * math.cos(a):.1f},{r * 0.95 * math.sin(a):.1f} l.1,0")
        size.append(i % 3)
    sugared = [
        _line(
            " ".join(g for g, s in zip(grains, size, strict=True) if s == k),
            2.4 + 1.1 * k,
            ' stroke-opacity=".92"',
            sugar,
        )
        for k in range(3)
    ]
    return [
        _path(f"{outer} {hole}", dough, 2.4),
        _path(band, _tint(dough, 0.34), 0.01, "", _tint(dough, 0.34)),
        parts.ball(f"{outer} {hole}"),
        _line(
            "M-34,0 C-34,17 -18,31 0,31 C18,31 34,17 34,0 C34,-17 18,-31 0,-31 C-18,-31 -34,-17 -34,0 Z",
            12,
            ' stroke-opacity=".28"',
            _shade(dough, 0.5),
        ),
        _highlight("M-58,-20 Q-48,-52 -14,-60", 13, 0.42),
        *sugared,
        _line(hole, 2.4),
    ]


def sugar_rings(paint: str, fill: Fill, label: str | None, count: str = "4") -> list[str]:
    """A pack of ring doughnuts rolled in sugar, laid out flat."""
    n = int(count)
    across = max(1, round(math.sqrt(n)))
    rows = math.ceil(n / across)
    size = min(344 / across, 334 / rows)
    ring = parts.Stamp(_doughnut(paint, fill.accent))
    out = [*parts.stage(195 + size * rows / 2 - 4, 150), ring.defs]
    for i in range(n):
        row, column = divmod(i, across)
        here = min(across, n - row * across)
        x = 200 + size * (column - (here - 1) / 2)
        y = 195 + size * (row - (rows - 1) / 2)
        out.append(ring.at(x, y, size / 175, 37 * i % 360, "doughnut"))
    return out


# --------------------------------------------------------------------------
# Strawberries
# --------------------------------------------------------------------------

#: Weight -> the punnet's half width at its rim and its foot, its rim and the rows heaped in it
#: (their height over the rim and their berries), back row first.
PUNNETS: dict[str, tuple[float, float, float, tuple[tuple[float, int], ...]]] = {
    "400 g": (156, 132, 232, ((-112, 4), (-64, 5), (-18, 5))),
    "800 g": (170, 146, 226, ((-142, 4), (-98, 5), (-54, 6), (-12, 6))),
}


def berry_punnet(paint: str, fill: Fill, label: str | None, weight: str = "400 g") -> list[str]:
    """Ripe strawberries heaped over the rim of a molded card punnet that states its weight."""
    rim, foot, y0, heap = PUNNETS.get(weight, PUNNETS["400 g"])
    front = f"M{200 - rim:g},{y0:g} L{200 + rim:g},{y0:g} L{200 + foot:g},352 Q{200 + foot:g},358 {194 + foot:g},358 L{206 - foot:g},358 Q{200 - foot:g},358 {200 - foot:g},352 Z"
    lip = pouch.box(200 - rim - 6, y0 - 8, 200 + rim + 6, y0 + 12, 9)
    ribs = " ".join(
        f"M{200 + rim * t:.1f},{y0 + 16:g} L{200 + foot * t:.1f},350"
        for t in (-0.86, -0.72, -0.58, 0.58, 0.72, 0.86)
    )
    ripe = parts.Stamp(parts.berry(paint))
    out = [
        *parts.stage(358, 150),
        ripe.defs,
        _path(
            f"M{212 - rim:g},{y0:g} L{222 - rim:g},{y0 - 40:g} L{178 + rim:g},{y0 - 40:g} L{188 + rim:g},{y0:g} Z",
            _shade(CARD, 0.35),
            2.0,
        ),
    ]
    for row, (rise, n) in enumerate(heap):
        wide = rim - 60 + 8 * row
        for i in range(n):
            x = 200 + wide * (2 * i / (n - 1) - 1)
            turn = (53 * (i + 3 * row)) % 90 - 45
            out.append(ripe.at(x, y0 + rise + (7 if i % 2 else 0), 1.0, turn, "berry"))
    label_box = pouch.box(140, y0 + 34, 260, y0 + 94, 8)
    return [
        *out,
        *pouch.cloth(front, CARD, 2.4),
        _line(ribs, 5, ' stroke-opacity=".2"', "#000000"),
        *pouch.cloth(lip, _tint(CARD, 0.14), 2.0),
        _path(label_box, "#fbf7ea", 1.8),
        _word(weight, 200, y0 + 64, 104, 32),
        _lit(label_box, 0.1),
    ]


DRAWINGS = {
    "berry punnet": berry_punnet,
    "cherry cupcakes": cherry_cupcakes,
    "foil cases": foil_cases,
    "sugar rings": sugar_rings,
    "swirl cupcakes": swirl_cupcakes,
}
