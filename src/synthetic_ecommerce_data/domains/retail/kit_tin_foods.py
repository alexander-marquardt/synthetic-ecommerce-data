"""Tinned food as it is sold: a ribbed steel can with a ring pull and a paper label (gen#1195).

A standard can is 73 by 110 mm and stands tall; a fish can is squat, so it is seen from higher up,
over its lid; sardines lie in a flat oblong tin with rounded corners. The label is the record's
color, with a picture of the food (:mod:`kit_tin_food_pictures`), its name, the range's name and
the size the record states. Its border is its brand's (:func:`tin_looks.trim`).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail import kit
from synthetic_ecommerce_data.domains.retail import kit_tin_food_pictures as pictures
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_tin_parts import (
    LIGHTS,
    PAPER,
    STEEL,
    band,
    box,
    frieze,
    gloss,
    lines,
    lit,
    oval,
    ribs,
    ring_pull,
    say,
    side,
    steel_lid,
)

GREY = "#4c545c"


class Food(NamedTuple):
    """What one can holds: its printed picture, the name a record with no label word prints, and
    how it is packed, set small under the name."""

    picture: Callable[[], list[str]] | None = None
    name: str = ""
    packed: str = ""


class Can(NamedTuple):
    """A round can on the sheet: its half width, its rim's depth, the rows of its rim and its foot."""

    half: float
    ry: float
    top: float
    foot: float


STANDARD = Can(104, 20.8, 45, 338)
#: 99 by 62 mm (400 g of fish) and 84 by 37 mm (145 g and the like).
FISH_400 = Can(156, 47, 94, 282)
FISH_145 = Can(168, 68, 110, 244)


def _names(food: Food, label: str | None, size: float) -> list[tuple[str, float, str]]:
    """The label's words: the food, how it is packed, and the range's name in the record."""
    rows = [(row, size, INK) for row in lines(label or food.name, 11)]
    if len(rows) > 1:
        rows = [(text, size * 0.82, color) for text, _, color in rows]
    if food.packed:
        rows.append((food.packed, size * 0.5, GREY))
    # the range's name rides to the kit's panel, as every grocery pack's does
    rows += [(row, size * 0.42, GREY) for row in lines(kit._MARKS.get("line", ""), 24)]
    return rows


def _body(can: Can, paint: str, base: str, trim: str, seam: float, tall: float = 15) -> list[str]:
    """The steel with its beads, the paper round it from ``seam`` under the rim to ``seam`` over the
    foot, and the brand's border, ``tall`` high, at the paper's two edges."""
    half, ry, top, foot = can
    dark = _shade(base, 0.45)
    beads = tuple(top + seam + (foot - top - 2 * seam) * k / 9 for k in range(2, 8))
    return [
        *lit(side(200, half, ry, top, foot), STEEL, "tin-steel"),
        *ribs(200, half, ry, (top + seam * 0.55, foot - seam * 0.5)),
        _path(band(200, half, ry, top + seam, foot - seam), paint, LW_DETAIL),
        *(ribs(200, half, ry, beads, 0.3) if half < 150 else []),
        *frieze(200, half, ry, top + seam, top + seam + tall, dark, PAPER, trim),
        *frieze(200, half, ry, foot - seam - tall, foot - seam, dark, PAPER, trim),
    ]


def _lit_label(can: Can, seam: float) -> list[str]:
    half, ry, top, foot = can
    return [f'<path d="{band(200, half, ry, top + seam, foot - seam)}" fill="url(#tin-round)"/>']


def can(
    food: Food, paint: str, fill: Fill, label: str | None, size: str = "", trim: str = "stripes"
) -> list[str]:
    """A standard can: the food in a pale window, its names on white under it, the size at the foot."""
    half, ry, top, foot = STANDARD
    window = _tint(fill.base, 0.62)
    out = [LIGHTS, _shadow(200, 354, 104), *_body(STANDARD, paint, fill.base, trim, 17)]
    if food.picture:
        out += [
            _path(oval(200, 144, 86, 49), window, LW_DETAIL),
            f'<g transform="translate(200 144)">{"".join(food.picture())}</g>',
        ]
    out += [
        _path(band(200, half, ry, 184, 278), PAPER, LW_DETAIL),
        *say(_names(food, label, 30), 200, 209, 176),
    ]
    if size:
        out += [_word(size, 200, 311, 70, 15, PAPER if _dark(fill.base) else INK)]
    return [
        *out,
        *_lit_label(STANDARD, 17),
        *steel_lid(200, top, half, ry),
        *gloss(200, half, 96, foot - 34),
    ]


def _dark(color: str) -> bool:
    """Whether ``color`` takes pale words."""
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.299 * r + 0.587 * g + 0.114 * b < 140


def fish_can(
    shape: Can, food: Food, paint: str, fill: Fill, label: str | None, size: str = "", trim: str = "stripes"
) -> list[str]:  # fmt: skip
    """A squat can seen over its lid: the fish at the left of its label, the names at the right."""
    half, ry, top, foot = shape
    seam, tall = 8, 10
    x, scale = half * 0.45, 0.84
    # the label's middle row where the names stand, on the rim's arc
    middle = (top + foot) / 2 + ry * 0.9
    rows = _names(food, label, 25 if shape is FISH_145 else 32)
    if size:
        rows.append((size, 13, INK))
    y = middle - sum(height * 1.16 for _, height, _ in rows) / 2
    return [
        LIGHTS,
        _shadow(200, foot + ry - 4, half),
        *_body(shape, paint, fill.base, trim, seam, tall),
        _path(band(200, half, ry, top + seam + tall, foot - seam - tall), _tint(fill.base, 0.8), LW_DETAIL),
        *([f'<g transform="translate({200 - x:.1f} {middle:.1f}) scale({scale})">{"".join(food.picture())}</g>'] if food.picture else []),
        *say(rows, 200 + x, y, half * 0.84),
        *_lit_label(shape, seam),
        *steel_lid(200, top, half, ry),
        *gloss(200, half, top + ry * 0.9, foot + ry * 0.2),
    ]  # fmt: skip


def sardine_tin(
    paint: str, fill: Fill, label: str | None, size: str = "", trim: str = "stripes"
) -> list[str]:
    """A flat oblong tin of sardines seen from above: rounded corners, a printed lid with a ring
    pull at its end, and the double seam round it."""
    lid = box(30, 86, 340, 186, 58)
    foot = "M30,144 L30,250 Q30,308 88,308 L312,308 Q370,308 370,250 L370,144 Z"
    print_ = box(46, 98, 308, 160, 46)
    return [
        LIGHTS,
        _shadow(200, 306, 160),
        *lit(foot, STEEL, "tin-steel"),
        _line("M32,238 Q34,290 90,291 L310,291 Q366,290 368,238", 1.8, ' stroke-opacity=".4"'),
        *lit(lid, _tint(STEEL, 0.2), "tin-lid"),
        *lit(print_, paint, "tin-flat", LW_DETAIL),
        _line(box(54, 105, 292, 146, 40), 2, "", PAPER),
        _path(box(120, 113, 218, 76, 14), _tint(fill.base, 0.72), 1.4),
        f'<g transform="translate(228 151) scale(.98 .74)">{"".join(pictures.sardines())}</g>',
        _path(box(120, 196, 218, 48, 14), PAPER, 1.4),
        *say([(label or "Sardines", 25, INK), ("in olive oil", 14, GREY)], 229, 199, 200),
        *ring_pull(86, 172, 0.9, 25),
        _line("M120,113 M66,140 Q58,180 68,214", 1.4, ' stroke-opacity=".35"'),
        _highlight("M42,150 Q44,102 92,94 L176,92", 4, 0.8),
        _highlight("M60,284 Q74,298 100,299", 3, 0.7),
    ]  # fmt: skip


#: look -> the food its standard can holds.
CANS = {
    "can": Food(name="Tinned Food"),
    "can, baked beans": Food(pictures.baked_beans, "Baked Beans"),
    "can, carrot soup": Food(pictures.carrot_soup, "Carrot Soup", "with coriander"),
    "can, carrots": Food(pictures.carrots, "Sliced Carrots", "in water"),
    "can, chickpeas": Food(pictures.chickpeas, "Chickpeas"),
    "can, chopped tomatoes": Food(pictures.chopped_tomatoes, "Tomatoes", "chopped, with basil"),
    "can, coconut milk": Food(pictures.coconut_milk, "Coconut Milk"),
    "can, leek soup": Food(pictures.leek_soup, "Leek & Potato", "soup"),
    "can, mandarins": Food(pictures.mandarins, "Mandarin Oranges", "in light juice"),
    "can, new potatoes": Food(pictures.new_potatoes, "New Potatoes", "in water"),
    "can, peach slices": Food(pictures.peach_slices, "Peach Slices"),
    "can, stewed apples": Food(pictures.stewed_apples, "Stewed Apples", "in syrup"),
    "can, sweetcorn": Food(pictures.sweetcorn, "Sweetcorn"),
    "can, tomato soup": Food(pictures.tomato_soup, "Roasted Tomato", "soup"),
    "can, tomatoes in juice": Food(pictures.whole_tomatoes, "Tomatoes", "in tomato juice"),
}
#: look -> the squat can it is sold in, and its fish.
FISH = {
    "fish can, tuna in oil": (FISH_145, Food(pictures.tuna_in_oil, "Tuna", "in olive oil")),
    "fish can, tuna in water": (FISH_400, Food(pictures.tuna_in_water, "Tuna", "in spring water")),
    "fish can, steaks in brine": (FISH_145, Food(pictures.steaks_in_brine, "Tuna Steaks", "in brine")),
    "fish can, steaks in oil": (
        FISH_145,
        Food(pictures.steaks_in_sunflower_oil, "Tuna Steaks", "in sunflower oil"),
    ),
}
#: look -> its drawing, called as a shape's own is.
DRAWINGS = {
    **{look: functools.partial(can, food) for look, food in CANS.items()},
    **{look: functools.partial(fish_can, *own) for look, own in FISH.items()},
    "sardine tin": sardine_tin,
}
