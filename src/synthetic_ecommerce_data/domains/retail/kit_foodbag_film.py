"""Frozen vegetables, battered fish, sweets and crisps in the bags they are sold in (gen#1195).

- ``frozen bag``: a glossy printed pillow bag, sealed top and foot, with a heap of its vegetable.
- ``fish bag``: a wide flat frozen bag showing the battered fillets, one for each 140 g it holds.
- ``sweets bag``: a clear bag of its own sweets under a folded header card.
- ``crisps bag``: a puffed foil bag in its flavor's color, crimped at both ends, the crisps in
  their own cut on its front.

:mod:`bag_looks` says which SKU gets which, and reads the params from its record.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
import random
import re

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_chocolate import _disc
from synthetic_ecommerce_data.domains.retail.kit_foodbag_parts import (
    crimp,
    house_color,
    inside,
    light,
    pile,
    puckers,
    seal_mark,
    set_down,
    shared_seed,
    sheen,
    smooth,
    stage,
    sticker,
)
from synthetic_ecommerce_data.domains.retail.kit_foodbag_pieces import SWEETS, VEGETABLES, colored

#: A pillow bag's body between its two seals.
PILLOW = "M78,58 L322,58 C330,120 338,190 334,262 Q333,304 324,334 L76,334 Q67,304 66,262 C62,190 70,120 78,58 Z"


def frozen_bag(
    paint: str, fill: Fill, label: str | None, food: str = "mixed", flavor: str = "", pack: str = "",
    tone: str = "", brand: str = "", film: str = "", seal: str = "", name: str = "",
) -> list[str]:  # fmt: skip
    """A glossy frozen bag in the brand's color, its vegetable heaped across the lower front."""
    color = house_color(brand, fill.base)
    pieces, r = VEGETABLES.get(food, VEGETABLES["mixed"])
    frost = "M56,196 Q96,168 140,186 Q200,206 262,182 Q306,166 344,190 L344,340 L56,340 Z"
    rows = {
        "fries": (0.75, 0.42, 34),
        "broccoli": (1.5, 1.0, 30),
        "roast potatoes": (1.55, 0.95, 80),
    }.get(food, (1.75, 1.45, 80))
    heap = [
        _path(frost, "#e6f1f6", 0),
        _line("M56,196 Q96,168 140,186 Q200,206 262,182 Q306,166 344,190", 5, "", "#ffffff"),
        *pile(colored(pieces, fill.base), r, (70, 224, 334, 340), shared_seed(food, brand), *rows),
    ]
    gloss = (
        "M88,84 C80,140 76,210 80,300 L92,300 C88,210 92,140 104,84 Z "
        "M306,86 C314,140 320,190 317,250 L310,250 C312,190 306,140 298,86 Z M112,76 Q190,88 270,74 L268,81 Q190,96 112,83 Z"
    )
    return [
        *stage(356, 132),
        _path(PILLOW, color),
        *inside("frozen", PILLOW, heap),
        *light(PILLOW),
        puckers(84, 316, 60, 30),
        puckers(84, 316, 332, -24),
        sheen(gloss, 0.46),
        _path(PILLOW, "none"),
        *crimp(78, 322, 60, 34, color),
        *crimp(76, 324, 332, 356, color),
        *sticker(94, 100, 212, 106, label or name, flavor, _shade(color, 0.2), brand, pack),
    ]


# --------------------------------------------------------------------------
# Battered fish
# --------------------------------------------------------------------------


def _fillet(r: float, batter: str, beer: bool, rng: random.Random) -> list[str]:
    """One battered fillet, long and tapering to its tail, broken open at the thick end on its
    white flakes. Beer batter puffs up smooth and blistered; a crispy one is rough with crumbs."""
    upper = [
        (-1.0, 0.3),
        (-0.76, 0.42),
        (-0.5, 0.45),
        (-0.24, 0.42),
        (0.02, 0.36),
        (0.26, 0.27),
        (0.48, 0.19),
        (0.68, 0.14),
        (0.84, 0.2),
        (1.02, 0.27),
    ]
    jag = 0.022 if beer else 0.036
    edge = [
        (
            x * r + rng.uniform(-3, 3),
            (y * side + 0.1 * (1 - x * x) - 0.05 + rng.uniform(-jag, jag)) * r,
        )
        for side, row in ((-1, upper), (1, [*upper[::-1]]))
        for x, y in row
    ]
    edge.insert(len(upper), (r * 0.93, 0.0))  # the notch of the tail
    d = smooth(edge)
    marks = []
    for _ in range(26 if beer else 60):
        x = rng.uniform(-0.56, 0.86)
        deep = 0.34 - 0.24 * max(0.0, x)
        y = rng.uniform(-deep, deep) * 0.86 + 0.1 * (1 - x * x) - 0.05
        x, y = x * r, y * r
        if beer:  # blisters in the puffed batter
            w = rng.uniform(2.5, 6.5)
            marks.append(
                _path(
                    _disc(x, y, w, w * 0.66), _tint(batter, 0.24), 0.9, stroke=_shade(batter, 0.24)
                )
            )
        else:
            crumb = _mix(batter, rng.choice(("#fff0c8", "#8a4a14")), 0.42)
            marks.append(
                _path(
                    f"M{x:.1f},{y:.1f} l4,-2.4 l3,2.8 l-3.4,2.6 Z",
                    crumb,
                    0.6,
                    stroke=_shade(batter, 0.35),
                )
            )
    q = r * 0.36  # the broken end: a rim of batter round flakes of white fish
    cut = f"M{-r * 0.72:.1f},{-q * 1.06:.1f} Q{-r * 0.56:.1f},{-q * 0.4:.1f} {-r * 0.64:.1f},0 Q{-r * 0.54:.1f},{q * 0.6:.1f} {-r * 0.7:.1f},{q * 1.14:.1f} Q{-r * 0.98:.1f},{q * 1.06:.1f} {-r * 0.98:.1f},{q * 0.1:.1f} Q{-r * 0.98:.1f},{-q * 0.9:.1f} {-r * 0.72:.1f},{-q * 1.06:.1f} Z"
    flakes = " ".join(
        f"M{-r * (0.94 - 0.02 * abs(i)):.1f},{q * 0.3 * i:.1f} Q{-r * 0.8:.1f},{q * (0.3 * i - 0.16):.1f} {-r * 0.66:.1f},{q * (0.3 * i + 0.06):.1f}"
        for i in range(-2, 4)
    )
    glow = _line(
        f"M{-r * 0.44:.1f},{-r * 0.24:.1f} Q0,{-r * 0.27:.1f} {r * 0.5:.1f},{-r * 0.06:.1f}",
        5,
        ' stroke-opacity=".4"',
        "#ffffff",
    )
    return [
        '<g class="fish">',
        _path(d, batter, 1.8, stroke=_shade(batter, 0.55)),
        *marks,
        f'<path d="{d}" fill="url(#foodbag-fall)"/>',
        glow,
        _path(cut, "#fbf8f0", 2.6, stroke=_shade(batter, 0.3)),
        _line(flakes, 1.8, "", "#cfc6b4"),
        "</g>",
    ]


#: The weight of one fillet: a pack of four is sold as four of 140 g.
FILLET_G = 140


def fish_bag(
    paint: str, fill: Fill, label: str | None, food: str = "beer batter", flavor: str = "", pack: str = "280g",
    tone: str = "", brand: str = "", film: str = "", seal: str = "", name: str = "",
) -> list[str]:  # fmt: skip
    """A wide flat bag from the freezer: the brand's color over a frosted front, its fillets."""
    color = house_color(brand, "#2f5f8a")
    body = "M52,62 Q200,52 348,62 C356,130 358,240 350,330 Q200,342 50,330 C42,240 44,130 52,62 Z"
    frost = "M36,166 Q100,142 176,160 Q270,182 364,150 L364,350 L36,350 Z"
    beer = food != "crispy batter"
    batter = _mix(fill.base, "#c47a22", 0.12 if beer else 0.4)
    grams = float(m[0]) if (m := re.match(r"\d+", pack)) else 280.0
    n = max(1, round(grams / FILLET_G))
    rng = shared_seed(food, brand)
    if n == 1:
        fillets = set_down(200, 258, -7, _fillet(134, batter, beer, rng))
    else:
        fillets = [
            p
            for x, y, turn in ((192, 222, -7), (208, 292, -4))
            for p in set_down(x, y, turn, _fillet(126, batter, beer, rng))
        ]
    print_ = [
        _path(frost, "#dcebf3", 0),
        _line("M36,166 Q100,142 176,160 Q270,182 364,150", 6, "", "#ffffff"),
        *fillets,
    ]
    gloss = "M66,80 C58,140 56,240 64,316 L78,316 C70,240 72,140 84,80 Z M330,84 C340,140 341,220 335,300 L327,300 C332,220 331,140 320,84 Z"
    return [
        *stage(358, 150),
        _path(body, color),
        *inside("fish", body, print_),
        *light(body),
        puckers(58, 342, 64, 26),
        puckers(58, 342, 328, -20),
        sheen(gloss, 0.44),
        _path(body, "none"),
        *crimp(50, 350, 64, 36, color),
        *crimp(48, 352, 328, 356, color),
        *sticker(86, 84, 228, 96, label or name, flavor, _shade(color, 0.2), brand, pack),
    ]


# --------------------------------------------------------------------------
# Sweets
# --------------------------------------------------------------------------


def sweets_bag(
    paint: str, fill: Fill, label: str | None, food: str = "jellies", flavor: str = "", pack: str = "",
    tone: str = "", brand: str = "", film: str = "", seal: str = "", name: str = "",
) -> list[str]:  # fmt: skip
    """A clear bag of the sweets its record names, under a card folded over its top and stapled.
    The card is the record's color, or the SKU's own flavor's. A film's sweets carry its emblem
    in the middle of the bag, so their name stands on the card."""
    base = tone or fill.base
    bag = "M76,96 L324,96 C332,170 334,260 327,338 L334,356 L66,356 L73,338 C66,260 68,170 76,96 Z"
    card = "M70,34 L330,34 L330,112 L70,112 Z"
    pieces, r = SWEETS.get(food, SWEETS["jellies"])
    clear = None if film else (92.0, 168.0, 308.0, 282.0)
    heap = [
        _path("M60,90 L340,90 L340,360 L60,360 Z", _mix(_shade(base, 0.35), "#7a6a5a", 0.35), 0),
        *pile(
            colored(pieces, base),
            r,
            (80, 118, 334, 346),
            shared_seed(food, brand, flavor),
            1.62,
            1.18,
            80,
            clear,
        ),
    ]
    streaks = "M86,130 C80,190 80,260 86,326 L97,326 C92,260 93,190 100,130 Z M310,320 C317,250 316,180 310,126 L316,126 C325,180 325,250 318,320 Z"
    staples = [
        _line(f"M{x - 12},100 L{x + 12},100", 3.4, "", "#8d949b")
        + _line(f"M{x - 11},99 L{x + 11},99", 1.2, "", "#ffffff")
        for x in (112, 288)
    ]
    out = [
        *stage(356, 132),
        *inside("sweets", bag, heap),
        *light(bag),
        puckers(92, 308, 110, 30),
        puckers(80, 320, 338, -20),
        # the heat seal across the foot, flat and clear
        _path("M73,338 L327,338 L334,356 L66,356 Z", "#e9edf0", 1.2, ' fill-opacity=".85"'),
        _line("M72,343 L328,343 M70,348 L330,348", 1.1, ' stroke-opacity=".4"'),
        sheen(streaks, 0.46),
        _path(bag, "none"),
        f'<path d="{card}" fill="#000000" fill-opacity=".24" transform="translate(0 6)"/>',
        _path(card, base if fill.pattern == "solid" else paint),
        *light(card),
        _line("M72,41 L328,41", 2, ' stroke-opacity=".7"', "#ffffff"),
        _path(
            "M176,50 Q176,45 181,45 L193,45 Q200,38 207,45 L219,45 Q224,45 224,50 Q224,55 219,55 L181,55 Q176,55 176,50 Z",
            _shade(base, 0.6),
            1.4,
        ),
        *staples,
    ]
    if film:
        return [
            *out,
            _path(_disc(200, 206, 50, 50), "#ffffff", LW_DETAIL),
            *sticker(92, 60, 216, 46, name or label or "", "", base, "", ""),
            *seal_mark(brand, 296, 318, 40),
        ]
    return [
        *out,
        _line("M70,70 L330,70", 5, ' stroke-opacity=".85"', "#ffffff"),
        _line("M70,79 L330,79", 2, ' stroke-opacity=".7"', "#ffffff"),
        *sticker(92, 168, 216, 114, label or name, flavor, base, brand, pack),
    ]


# --------------------------------------------------------------------------
# Crisps
# --------------------------------------------------------------------------


def _crisp(r: float, color: str, cut: str, rng: random.Random) -> list[str]:
    """One crisp in its own cut: a thin slice, wavy at its rim and curled up along one side,
    browner toward its edge."""
    n = 14
    lobes = rng.uniform(0, math.tau)
    rim = []
    for i in range(n):
        a = math.tau * i / n
        q = 1 + 0.05 * math.sin(3 * a + lobes) + rng.uniform(-0.035, 0.035)
        rim.append((math.cos(a) * r * q, math.sin(a) * r * 0.74 * q))
    d = smooth(rim)
    ink, b = _shade(color, 0.5), r * 0.74
    if cut in ("ridged", "crinkle", "lattice"):
        ribs, wave = 9 if cut == "ridged" else 6, 0.0 if cut == "ridged" else 0.09
        lines = []
        for i in range(ribs):
            t = -0.82 + 1.64 * i / (ribs - 1)
            h = math.sqrt(1 - t * t) * 0.9
            lines.append(
                f"M{t * r:.1f},{-b * h:.1f} Q{(t + wave) * r:.1f},{-b * h / 2:.1f} {t * r:.1f},0 Q{(t - wave) * r:.1f},{b * h / 2:.1f} {t * r:.1f},{b * h:.1f}"
            )
        ridge = " ".join(lines)
        marks = [
            _line(ridge, r * 0.1, ' stroke-opacity=".6"', _shade(color, 0.28)),
            _line(
                ridge,
                r * 0.05,
                f' stroke-opacity=".8" transform="translate({r * 0.075:.1f} 0)"',
                "#fff6d0",
            ),
        ]
    else:  # the blisters the fat raises
        marks = [
            _path(
                _disc(x * r, y * b, q * r, q * r * 0.7),
                _tint(color, 0.34),
                0.8,
                stroke=_shade(color, 0.2),
            )
            for x, y, q in (
                (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(0.04, 0.12))
                for _ in range(9)
            )
        ]
    if cut == "lattice":  # its rows of holes show the dark behind
        marks += [
            _path(_soft_hole(x * r, y * b, r * 0.1), _shade(color, 0.66), 0.6, stroke=ink)
            for x in (-0.66, -0.33, 0, 0.33, 0.66)
            for y in (-0.56, 0, 0.56)
            if abs(x) + abs(y) < 1.1
        ]
    brown = _line(d, r * 0.13, ' stroke-opacity=".34"', "#b0662a")
    # the side that curls toward the viewer: its pale underside, and the shade in the hollow
    hollow = f"M{-r * 0.82:.1f},{-b * 0.1:.1f} Q{-r * 0.1:.1f},{b * 0.34:.1f} {r * 0.86:.1f},{b * 0.06:.1f} Q{r * 0.5:.1f},{b * 0.86:.1f} {-r * 0.1:.1f},{b * 0.84:.1f} Q{-r * 0.7:.1f},{b * 0.7:.1f} {-r * 0.82:.1f},{-b * 0.1:.1f} Z"
    curl = f"M{-r * 0.94:.1f},{b * 0.1:.1f} Q{-r * 0.6:.1f},{b * 0.98:.1f} 0,{b:.1f} Q{r * 0.66:.1f},{b * 0.98:.1f} {r * 0.95:.1f},{b * 0.16:.1f} Q{r * 0.6:.1f},{b * 0.74:.1f} 0,{b * 0.76:.1f} Q{-r * 0.6:.1f},{b * 0.7:.1f} {-r * 0.94:.1f},{b * 0.1:.1f} Z"
    out = [_path(d, color, 1.2, stroke=ink), *marks, brown]
    if cut == "thick":
        out = [
            f'<g transform="translate(0 {r * 0.16:.1f})">{_path(d, _shade(color, 0.3), 1.2, stroke=ink)}</g>',
            *out,
        ]
    return [
        *out,
        f'<path d="{hollow}" fill="#8a4a14" fill-opacity=".16"/>',
        _path(curl, _tint(color, 0.45), 1.0, stroke=ink),
    ]


def _soft_hole(x: float, y: float, q: float) -> str:
    return f"M{x:.1f},{y - q:.1f} L{x + q:.1f},{y:.1f} L{x:.1f},{y + q:.1f} L{x - q:.1f},{y:.1f} Z"


def _cheese_crisp(r: float, color: str, rng: random.Random) -> list[str]:
    """A baked cheese crisp: a round lacy wafer full of bubbles."""
    holes = [
        _path(
            _disc(x * r, y * r * 0.8, q * r, q * r * 0.8),
            _shade(color, 0.32),
            0.8,
            stroke=_shade(color, 0.45),
        )
        for x, y, q in (
            (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(0.05, 0.12))
            for _ in range(12)
        )
    ]
    d = _disc(0, 0, r * 0.92, r * 0.78)
    return [
        _path(d, color, 1.2, stroke=_shade(color, 0.5)),
        *holes,
        _line(d, r * 0.12, ' stroke-opacity=".4"', "#a8501a"),
        _line(
            f"M{-r * 0.6:.1f},{-r * 0.3:.1f} Q{-r * 0.2:.1f},{-r * 0.62:.1f} {r * 0.3:.1f},{-r * 0.56:.1f}",
            3,
            ' stroke-opacity=".6"',
            "#ffffff",
        ),
    ]


def crisps_bag(
    paint: str, fill: Fill, label: str | None, food: str = "plain", flavor: str = "", pack: str = "",
    tone: str = "", brand: str = "", film: str = "", seal: str = "", name: str = "",
) -> list[str]:  # fmt: skip
    """A puffed bag in its flavor's color, crimped at both ends, crisps tumbling over its foot."""
    base = tone or fill.base
    color = base if fill.pattern == "solid" else paint
    rng = shared_seed(food, brand, flavor)
    gold = "#e9b64c" if food != "cheese" else "#e08a2a"
    thrown = (
        (104, 306, -30),
        (292, 300, 24),
        (150, 270, 14),
        (250, 266, -18),
        (128, 326, 10),
        (276, 330, -8),
        (200, 254, 4),
        (172, 312, -22),
        (232, 316, 20),
        (202, 296, 0),
    )
    crisps: list[str] = []
    for x, y, turn in thrown:
        own = _mix(gold, "#fbe6a0", rng.uniform(0, 0.4))
        r = 36 * rng.uniform(0.94, 1.08)
        piece = _cheese_crisp(r, own, rng) if food == "cheese" else _crisp(r, own, food, rng)
        crisps += set_down(
            x + rng.uniform(-5, 5), y + rng.uniform(-4, 4), turn + rng.uniform(-14, 14), piece
        )
    burst = "M50,262 Q120,204 200,212 Q282,204 350,262 L350,344 L50,344 Z"
    gloss = (
        "M90,86 C80,150 76,220 84,304 L97,304 C90,220 94,150 108,86 Z "
        "M304,90 C316,150 322,220 316,296 L307,296 C312,220 306,150 294,90 Z"
    )
    return [
        *stage(356, 128),
        _path(PILLOW, color),
        *inside("crisps", PILLOW, [_path(burst, _tint(base, 0.3), 0), *crisps]),
        *light(PILLOW),
        puckers(84, 316, 60, 40),
        puckers(84, 316, 332, -30),
        sheen(gloss, 0.5),
        _path(PILLOW, "none"),
        *crimp(78, 322, 60, 34, base),
        *crimp(76, 324, 332, 356, base),
        *sticker(94, 104, 212, 114, label or name, flavor, _shade(base, 0.25), brand, pack),
    ]


DRAWINGS = {
    "frozen bag": frozen_bag,
    "fish bag": fish_bag,
    "sweets bag": sweets_bag,
    "crisps bag": crisps_bag,
}
