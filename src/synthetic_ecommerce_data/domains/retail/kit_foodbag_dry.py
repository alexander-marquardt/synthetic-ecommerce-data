"""Rice, pasta, flour and granola in the bags they are sold in (gen#1195).

- ``grain bag``: a clear film brick of rice, quinoa or couscous, sealed at the top, a label on
  its front. Each kind has its own grain (:data:`GRAINS`).
- ``pasta bag``: a clear pillow bag of penne, fusilli or tagliatelle nests.
- ``long pasta bag``: a slim clear bag, spaghetti or linguine standing the whole length of it.
- ``flour bag``: a paper block bag, its top folded down, printed with the grain it is milled from.
- ``granola pouch``: a stand-up pouch with a window on the clusters and what is baked in them.

:mod:`bag_looks` says which SKU gets which, and reads the params from its record.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
import random

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _line,
    _mix,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_chocolate import _rect
from synthetic_ecommerce_data.domains.retail.kit_foodbag_parts import (
    Piece,
    crimp,
    house_color,
    inside,
    light,
    lit,
    pile,
    puckers,
    set_down,
    shared_seed,
    sheen,
    stage,
    sticker,
)
from synthetic_ecommerce_data.domains.retail.kit_foodbag_pieces import (
    chunk,
    cluster,
    fusilli,
    nest,
    pecan,
    penne,
    raisin,
    seed,
)
from synthetic_ecommerce_data.domains.retail.kit_snacks import Piece as Nut
from synthetic_ecommerce_data.domains.retail.kit_snacks import _almond, _cashew, _coconut, _hazelnut

#: The film bag's body under its seal, and the streaks of light on it.
BRICK = "M80,60 L320,60 C326,120 330,220 326,326 Q324,354 298,354 L102,354 Q76,354 74,326 C70,220 74,120 80,60 Z"
BRICK_SHEEN = "M92,84 C86,150 86,240 92,322 L102,322 C96,240 97,150 106,84 Z M300,300 C306,220 304,150 298,96 L304,96 C313,150 314,230 308,300 Z"
#: Kind -> a grain's length and width, how far it is mixed towards a darker husk, and its count.
GRAINS = {
    "basmati": (21.0, 4.0, 0.0),
    "long": (17.0, 5.2, 0.0),
    "jasmine": (15.5, 5.6, 0.0),
    "brown": (14.0, 6.4, 0.12),
    "quinoa": (7.6, 7.2, 0.06),
    "couscous": (5.8, 5.4, 0.04),
}


def _grain(x: float, y: float, a: float, length: float, width: float) -> str:
    """One grain as a closed lens, turned ``a`` radians about its center."""
    u, v = math.cos(a) * length / 2, math.sin(a) * length / 2
    p, q = -math.sin(a) * width * 0.98, math.cos(a) * width * 0.98
    return f"M{x - u:.1f},{y - v:.1f} Q{x + p:.1f},{y + q:.1f} {x + u:.1f},{y + v:.1f} Q{x - p:.1f},{y - q:.1f} {x - u:.1f},{y - v:.1f} Z"


def _grains(
    food: str, base: str, rng: random.Random, clear: tuple[float, float, float, float]
) -> list[str]:
    """The packed grains against the film: four layers, each lighter than the one behind it."""
    length, width, husk = GRAINS.get(food, GRAINS["long"])
    color = _mix(base, "#6a4320", husk)
    dark = _mix(color, "#6b5638", 0.55)
    small = length < 8
    step = math.sqrt(length * width) * (0.98 if small else 1.3)
    out = [_path("M60,50 L340,50 L340,360 L60,360 Z", _mix(color, "#6b5638", 0.42), 0)]
    for tone in (_mix(color, "#6b5638", 0.2), _mix(color, "#6b5638", 0.08), _tint(color, 0.4)):
        marks = []
        y = 60.0
        while y < 356:
            x = 70.0
            while x < 332:
                gx, gy = x + rng.uniform(-0.5, 0.5) * step, y + rng.uniform(-0.5, 0.5) * step
                x += step * 1.3
                if clear[0] + 8 < gx < clear[2] - 8 and clear[1] + 8 < gy < clear[3] - 8:
                    continue
                if small:
                    marks.append(f"M{gx:.0f},{gy:.1f} l.1,.1")
                else:
                    marks.append(_grain(gx, gy, rng.uniform(-1.35, 1.35), length, width))
            y += step * 1.3
        d = " ".join(marks)
        if small:  # a round grain is a dot of its dark edge under a dot of its color
            out += [_line(d, width + 1.2, "", dark), _line(d, width, "", tone)]
        else:
            out.append(_path(d, tone, 0.7, stroke=dark))
        if food == "quinoa":  # the pale germ that rings each seed
            out.append(_line(d, 1.8, "", _tint(color, 0.75)))
    return out


def _film_bag(
    name: str, body: str, seal: tuple[float, float, float, float], food: list[str], color: str,
    streaks: str,
) -> list[str]:  # fmt: skip
    """A clear bag of ``food``: the film's own light over it, and a printed seal at its top."""
    x0, x1, y, edge = seal
    return [
        *inside(name, body, food),
        *light(body),
        puckers(x0 + 8, x1 - 8, y, 26),
        sheen(streaks, 0.42),
        _path(body, "none"),
        *crimp(x0, x1, y, edge, color),
    ]


def grain_bag(
    paint: str, fill: Fill, label: str | None, food: str = "long", flavor: str = "", pack: str = "",
    tone: str = "", brand: str = "", film: str = "", seal: str = "", name: str = "",
) -> list[str]:  # fmt: skip
    """A clear brick bag, full of its own grain."""
    color = house_color(brand, "#5b7a4a")
    rng = shared_seed(food, brand)
    return [
        *stage(354, 136),
        *_film_bag(
            "brick",
            BRICK,
            (80, 320, 62, 34),
            _grains(food, fill.base, rng, (98, 150, 302, 280)),
            color,
            BRICK_SHEEN,
        ),
        *sticker(98, 150, 204, 130, label or name, flavor, color, brand, pack),
    ]


PILLOW = "M76,62 L324,62 C330,130 334,200 328,330 L72,330 C66,200 70,130 76,62 Z"


def pasta_bag(
    paint: str, fill: Fill, label: str | None, food: str = "penne", flavor: str = "", pack: str = "",
    tone: str = "", brand: str = "", film: str = "", seal: str = "", name: str = "",
) -> list[str]:  # fmt: skip
    """A clear pillow bag of short pasta or nests, sealed at the top and the foot."""
    color = house_color(brand, "#2f6b45")
    draw, r, dx, dy, turns = {
        "fusilli": (fusilli, 32.0, 1.4, 0.8, 80),
        "tagliatelle": (nest, 38.0, 1.6, 1.2, 40),
    }.get(food, (penne, 27.0, 1.2, 0.66, 80))
    box = (98.0, 112.0, 302.0, 222.0)
    shells: tuple[tuple[Piece, str], ...] = ((draw, fill.base),)
    heap = [
        _path("M60,50 L340,50 L340,340 L60,340 Z", _mix(fill.base, "#6a4a20", 0.5), 0),
        *pile(shells, r, (70, 74, 332, 336), shared_seed(food, brand), dx, dy, turns, box),
    ]
    streaks = "M88,90 C82,150 82,230 88,306 L98,306 C93,230 94,150 102,90 Z M310,300 C316,220 314,150 308,96 L314,96 C322,150 322,230 317,300 Z"
    return [
        *stage(356, 132),
        *_film_bag("pillow", PILLOW, (76, 324, 64, 36), heap, color, streaks),
        puckers(80, 320, 328, -22),
        *crimp(72, 328, 328, 354, color),
        *sticker(98, 112, 204, 116, label or name, flavor, color, brand, pack),
    ]


SLEEVE = "M100,64 L300,64 C304,130 306,240 303,332 L97,332 C94,240 96,130 100,64 Z"


def long_pasta_bag(
    paint: str, fill: Fill, label: str | None, food: str = "spaghetti", flavor: str = "", pack: str = "",
    tone: str = "", brand: str = "", film: str = "", seal: str = "", name: str = "",
) -> list[str]:  # fmt: skip
    """A clear bag of long pasta: every strand runs the length of it, their cut ends in view."""
    color = house_color(brand, "#2f6b45")
    rng = shared_seed(food, brand)
    flat = "linguine" in food
    wide = 8.6 if flat else 5.0
    strands: list[str] = [_path("M90,56 L310,56 L310,340 L90,340 Z", _shade(fill.base, 0.42), 0)]
    for layer, own in enumerate((_shade(fill.base, 0.16), fill.base)):
        x = 94.0 + layer * wide * 0.6
        while x < 308:
            top, lean = rng.uniform(74, 92), rng.uniform(-5, 5)
            d = f"M{x:.1f},{top:.1f} L{x + lean:.1f},{rng.uniform(318, 328):.1f}"
            strands += [
                f'<path d="{d}" fill="none" stroke="{_shade(fill.base, 0.46)}" stroke-width="{wide:g}"/>',
                f'<path d="{d}" fill="none" stroke="{own}" stroke-width="{wide - 1.4:g}"/>',
                f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="{wide * 0.2:.1f}" stroke-opacity=".55" transform="translate({-wide * 0.18:.1f} 0)"/>',
            ]
            x += wide * (1.25 if layer else 1.1)
    if food.startswith("pepper"):  # flecks of the black pepper in its dough
        flecks = " ".join(
            f"M{rng.uniform(98, 302):.1f},{rng.uniform(92, 322):.1f} l1.2,.9" for _ in range(150)
        )
        strands.append(_line(flecks, 1.9, "", "#3a3226"))
    streaks = "M110,92 C106,150 106,230 110,308 L118,308 C115,230 115,150 121,92 Z M287,304 C292,220 291,150 287,96 L292,96 C298,150 298,230 294,304 Z"
    return [
        *stage(358, 110),
        *_film_bag("sleeve", SLEEVE, (100, 300, 66, 34), strands, color, streaks),
        puckers(104, 296, 330, -20),
        *crimp(97, 303, 330, 358, color),
        *sticker(97, 150, 206, 112, label or name, flavor, color, brand, pack),
    ]


# --------------------------------------------------------------------------
# Flour
# --------------------------------------------------------------------------


def _ear(x: float, y: float, k: float, lean: float, color: str, beard: float) -> list[str]:
    """An ear of a cereal, its grains in pairs up the stalk; ``beard`` is the length of its awns."""
    out = [_line("M0,46 L0,-34", 2.6, stroke=_shade(color, 0.3))]
    for i in range(6):
        for s in (-1, 1):
            out.append(
                _line(
                    f"M{s * 5:g},{-34 + i * 11:g} l{s * (5 + beard * 0.3):.1f},{-beard - 8:.1f}",
                    1.2,
                    stroke=_shade(color, 0.15),
                )
            )
            d = f"M0,{-26 + i * 11:g} Q{s * 13:g},{-30 + i * 11:g} {s * 9:g},{-44 + i * 11:g} Q{s * 1:g},{-40 + i * 11:g} 0,{-26 + i * 11:g} Z"
            out += lit(d, color)
    out += lit("M0,-32 Q7,-44 0,-56 Q-7,-44 0,-32 Z", color)
    return [f'<g transform="translate({x:g} {y:g}) rotate({lean:g}) scale({k:g})">', *out, "</g>"]


#: Kind -> the color of its flour, and how its plant is drawn on the bag.
MILLED = {
    "wheat": ("#fbf5e6", "#dcae4e", 9),
    "wholemeal": ("#d9bd8e", "#c2873c", 9),
    "spelt": ("#dcc49a", "#c89a58", 0),
    "rye": ("#cdbda2", "#a5a06a", 22),
    "buckwheat": ("#cbb9a6", "#6e4a34", 0),
    "chickpea": ("#efd58f", "#d9b06a", 0),
}


def _buckwheat(r: float, color: str, rng: random.Random) -> list[str]:
    """A buckwheat seed: three-cornered, a ridge down its face."""
    return lit(f"M0,{-r:.1f} Q{r * 0.95:.1f},{r * 0.1:.1f} {r * 0.72:.1f},{r * 0.66:.1f} Q0,{r * 0.95:.1f} {-r * 0.72:.1f},{r * 0.66:.1f} Q{-r * 0.95:.1f},{r * 0.1:.1f} 0,{-r:.1f} Z",
               color, _line(f"M0,{-r * 0.9:.1f} Q{r * 0.2:.1f},0 0,{r * 0.75:.1f}", 1.6, stroke=_tint(color, 0.4)))  # fmt: skip


def _chickpea(r: float, color: str, rng: random.Random) -> list[str]:
    """A chickpea: round, creased, with its little beak."""
    d = f"M{-r * 0.2:.1f},{-r * 1.08:.1f} Q{r * 0.2:.1f},{-r * 0.86:.1f} {r * 0.5:.1f},{-r * 0.78:.1f} C{r * 1.2:.1f},{-r * 0.3:.1f} {r:.1f},{r * 0.9:.1f} 0,{r * 0.9:.1f} C{-r:.1f},{r * 0.9:.1f} {-r * 1.2:.1f},{-r * 0.3:.1f} {-r * 0.5:.1f},{-r * 0.8:.1f} Z"
    return lit(
        d,
        color,
        _line(
            f"M{-r * 0.1:.1f},{-r * 0.8:.1f} Q{r * 0.24:.1f},{-r * 0.1:.1f} {-r * 0.1:.1f},{r * 0.5:.1f}",
            1.5,
            stroke=_shade(color, 0.32),
        ),
    )


def _milled(food: str, y: float) -> list[str]:
    """The printed picture: a heap of the flour with the grain it is milled from above it."""
    flour, plant, beard = MILLED.get(food, MILLED["wheat"])
    heap = f"M92,{y + 44:g} Q112,{y + 26:g} 134,{y + 14:g} Q152,{y - 8:g} 166,{y - 4:g} Q186,{y - 2:g} 200,{y + 16:g} Q222,{y + 28:g} 244,{y + 44:g} Z"
    sift = f"M118,{y + 34:g} Q136,{y + 18:g} 152,{y + 10:g} M150,{y + 38:g} Q164,{y + 22:g} 178,{y + 18:g} M190,{y + 38:g} Q200,{y + 30:g} 212,{y + 30:g}"
    rng = random.Random(7)
    if food in ("buckwheat", "chickpea"):
        draw, r = (_buckwheat, 11.0) if food == "buckwheat" else (_chickpea, 11.5)
        spots = (
            (108, 34),
            (128, 38),
            (210, 38),
            (230, 34),
            (220, 20),
            (118, 18),
            (150, 40),
            (188, 40),
            (170, 42),
        )
        grain = [
            p
            for x, dy in spots
            for p in set_down(x, y + dy + 4, rng.uniform(-40, 40), draw(r, plant, rng))
        ]
        return [*lit(heap, flour, _line(sift, 1.6, stroke=_shade(flour, 0.2))), *grain]
    ears = [
        p
        for x, lean in ((116, -26), (168, 0), (220, 26))
        for p in _ear(x, y - 6, 0.62, lean, plant, beard)
    ]
    return [*ears, *lit(heap, flour, _line(sift, 1.6, stroke=_shade(flour, 0.2)))]


def flour_bag(
    paint: str, fill: Fill, label: str | None, food: str = "wheat", flavor: str = "", pack: str = "",
    tone: str = "", brand: str = "", film: str = "", seal: str = "", name: str = "",
) -> list[str]:  # fmt: skip
    """A paper block bag: a flat front, a gusseted side, and the top folded over and glued down."""
    front = "M54,78 L282,78 Q286,216 282,358 L54,358 Q50,216 54,78 Z"
    side = "M282,78 L344,56 Q348,196 344,330 L282,358 Q286,216 282,78 Z"
    top = "M54,78 L112,50 L344,56 L282,78 Z"
    flap = "M54,78 L282,78 L278,112 L58,112 Z"
    rng = random.Random(11)
    fibers = " ".join(
        f"M{rng.uniform(60, 272):.0f},{rng.uniform(116, 350):.0f} l{rng.uniform(4, 9):.1f},{rng.uniform(-3, 3):.1f}"
        for _ in range(110)
    )
    color = house_color(brand, "#8c3b2a")
    return [
        *stage(356, 150),
        _path(side, paint),
        f'<path d="{side}" fill="#000000" fill-opacity=".24"/>',
        _line("M313,68 Q318,200 313,344 M282,78 L313,128 L344,56", 1.6, ' stroke-opacity=".5"'),
        _path(top, paint, 2.4),
        f'<path d="{top}" fill="#ffffff" fill-opacity=".3"/>',
        _line("M112,50 L150,66 L306,66 M150,66 L120,78", 1.6, ' stroke-opacity=".5"'),
        _path(front, paint),
        *light(front),
        _line(fibers, 1.0, ' stroke-opacity=".28"', "#ffffff"),
        _line(fibers, 0.8, ' stroke-opacity=".12" transform="translate(6 9)"', "#000000"),
        _line("M66,122 Q70,220 64,350 M270,128 Q266,230 272,346 M58,150 L74,190 L60,236", 1.5, ' stroke-opacity=".2"', "#000000"),
        f'<path d="{flap}" fill="#000000" fill-opacity=".2" transform="translate(0 6)"/>',
        _path(flap, paint, 2.4),
        f'<path d="{flap}" fill="#ffffff" fill-opacity=".22"/>',
        _line("M66,84 L270,84", 2.2, ' stroke-opacity=".6"', "#ffffff"),
        _path(_rect(74, 134, 188, 208), _tint(fill.base, 0.88), 1.4),
        *sticker(74, 134, 188, 114, label or name, flavor, color, brand, pack),
        *_milled(food, 296),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Granola
# --------------------------------------------------------------------------

_OAT = "#cf9a56"


def _nut(draw: Nut) -> Piece:
    """One of :mod:`kit_snacks`' nuts as a piece of a pile, which sets it down and turns it."""

    def piece(r: float, color: str, rng: random.Random) -> list[str]:
        return draw(0, 0, r, 0, color, rng)

    return piece


#: Kind -> what is baked in with the oat clusters.
BAKED: dict[str, tuple[tuple[Piece, str], ...]] = {
    "almond": ((_nut(_almond), "#94572c"), (_nut(_almond), "#a8683a")),
    "fruit and nut": ((raisin, "#4a2438"), (_nut(_hazelnut), "#a8683a"), (raisin, "#5a2c30")),
    "pecan": ((pecan, "#8a4a24"),),
    "apple": ((chunk, "#f3e2a8"), (chunk, "#ecd592")),
    "coconut": ((_nut(_coconut), "#fbf6ea"), (_nut(_cashew), "#ecd09a")),
    "tropical": ((chunk, "#f2a63a"), (chunk, "#f6d64a"), (chunk, "#e8703a")),
    "seed": ((seed, "#7d9a4a"), (seed, "#d8cfae"), (seed, "#5a4a3a")),
    "oat": (),
}


def granola_pouch(
    paint: str, fill: Fill, label: str | None, food: str = "oat", flavor: str = "", pack: str = "",
    tone: str = "", brand: str = "", film: str = "", seal: str = "", name: str = "",
) -> list[str]:  # fmt: skip
    """A stand-up pouch in the record's color, a window on what it holds, its foot a rounded
    gusset; a press seal runs under its top where the record says it reseals."""
    body = "M82,30 L318,30 C322,90 332,170 336,290 Q338,340 318,352 Q200,366 82,352 Q62,340 64,290 C68,170 78,90 82,30 Z"
    window = "M96,214 Q96,200 110,200 L290,200 Q304,200 305,214 L312,304 Q312,322 296,324 Q200,336 104,324 Q88,322 88,304 Z"
    baked = BAKED.get(food, ())
    kinds: tuple[tuple[Piece, str], ...] = ((cluster, _OAT), (cluster, "#bd8644"), *baked)
    heap = [
        _path(window, "#6a4320", 0),
        *pile(kinds, 21, (92, 208, 312, 330), shared_seed(food, brand), 1.4, 1.02),
    ]
    zipper = [
        _line("M80,78 L320,78", 7, ' stroke-opacity=".28"', "#000000"),
        _line("M80,76 L320,76", 2.2, ' stroke-opacity=".75"', "#ffffff"),
        _line("M80,82 L320,82", 1.6, ' stroke-opacity=".5"', "#ffffff"),
    ]
    return [
        *stage(354, 132),
        _path(body, paint),
        *light(body),
        _line("M84,48 L316,48", 1.6, ' stroke-opacity=".4"', "#000000"),
        *(zipper if seal else []),
        _path("M80,56 L90,60 L80,64 Z M320,56 L310,60 L320,64 Z", "#ffffff", 1.2),
        _line("M66,300 Q200,346 334,300", 2, ' stroke-opacity=".45"', "#000000"),
        *inside("window", window, heap),
        sheen("M102,300 L98,220 Q98,208 112,208 L150,208 Q118,226 114,300 Z", 0.34),
        _line(window, 2.4, stroke=_tint(fill.base, 0.62)),
        *sticker(88, 106, 224, 88, label or name, flavor, house_color(brand, fill.base), brand, ""),
        *_stamp(pack, 306, 330),
    ]


def _stamp(pack: str, x: float, y: float) -> list[str]:
    """The weight on a small white oval, its right end at ``x``."""
    if not pack:
        return []
    return [
        _path(_rect(x - 70, y - 13, 70, 25), "#ffffff", LW_DETAIL),
        _word(pack, x - 35, y, 62, 18, INK),
    ]


DRAWINGS = {
    "grain bag": grain_bag,
    "pasta bag": pasta_bag,
    "long pasta bag": long_pasta_bag,
    "flour bag": flour_bag,
    "granola pouch": granola_pouch,
}
