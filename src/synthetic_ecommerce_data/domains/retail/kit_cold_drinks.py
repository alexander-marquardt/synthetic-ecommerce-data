"""Bottled water, iced tea, energy drinks, kombucha and flavored milk (gen#1517), shaded and
glossed as the chocolate and the colas are, each beside a glass of the drink it holds.

==============  ==========================================================  ===================
shape           draws                                                       params
==============  ==========================================================  ===================
still_water     a clear ribbed bottle, the water through its wall           flavor, pack_size
iced_tea        a square-shouldered clear bottle of tea                     flavor, pack_size
slim_can        a slim ring-pull can with a lightning bolt                  flavor, pack_size
kombucha        an amber long-necked glass bottle with a crown cap          flavor, pack_size
flavored_milk   a waisted wide-mouthed bottle, the milk through its wall    flavor, pack_size
==============  ==========================================================  ===================

The glass holds the drink in its own color (:data:`DRINKS`) and what flavors it lies at its foot
(:data:`GARNISH`). Each size is drawn in its own proportions (``pack_scale_families/cold_drinks.py``).
"""

# ruff: noqa: E501 -- one SVG path reads better on one line than wrapped.

from __future__ import annotations

import math
from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    Fill,
    _mix,
    _panel,
    _path,
    _rim,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_lunch import BASE, _dark, _ellipse, _gloss, _ground


class Pack(NamedTuple):
    """One container: its outline as (share of the height from the top, share of the half width),
    where its shoulder ends, its label's top and bottom, its wall, and (top, half width) by size."""

    outline: tuple[tuple[float, float], ...]
    label: tuple[float, float]
    wall: tuple[str, float]  # a tint over the drink and its strength; strength 1 hides the drink
    sizes: dict[str, tuple[float, float]]


PACKS: dict[str, Pack] = {
    "still_water": Pack(
        ((0.05, 0.36), (0.12, 0.36), (0.3, 1), (0.42, 1), (0.45, 0.93), (0.48, 1), (0.8, 1),
         (0.83, 0.93), (0.86, 1), (0.96, 1), (1, 0.88)),
        (0.47, 0.8), ("#ffffff", 0.15), {"500ml": (84, 72), "1L": (56, 82), "1.5L": (30, 90)},
    ),
    "iced_tea": Pack(
        ((0.05, 0.46), (0.13, 0.46), (0.24, 0.98), (0.3, 1), (0.95, 1), (1, 0.92)),
        (0.42, 0.8), ("#ffffff", 0.08), {"500ml": (92, 72), "1L": (60, 83), "1.5L": (30, 92)},
    ),
    "slim_can": Pack(
        ((0.02, 0.84), (0.04, 0.84), (0.1, 1), (0.93, 1), (1, 0.84)),
        (0.55, 0.87), ("#c9ced3", 1), {"250ml": (74, 66), "355ml": (52, 75), "500ml": (30, 84)},
    ),
    "kombucha": Pack(
        ((0.04, 0.34), (0.26, 0.38), (0.46, 1), (0.95, 1), (1, 0.92)),
        (0.54, 0.86), ("#5a3212", 0.55), {"330ml": (74, 74), "500ml": (52, 83), "750ml": (30, 92)},
    ),
    "flavored_milk": Pack(
        ((0.06, 0.6), (0.14, 0.62), (0.34, 1), (0.6, 0.93), (0.86, 1), (0.95, 1), (1, 0.9)),
        (0.42, 0.77), ("#ffffff", 0.05), {"330ml": (100, 76), "500ml": (66, 84), "1L": (30, 94)},
    ),
}  # fmt: skip

#: A drink -> (its color as it is poured, what lies at the glass's foot).
DRINKS: dict[str, dict[str, tuple[str, tuple[str, ...]]]] = {
    "still_water": {
        "Still Spring Water": ("#cfe8f4", ("fern",)),
        "Gently Sparkling Spring Water": ("#d3ecf0", ("fern", "ice")),
        "Still Mineral Water": ("#c9e0f0", ("pebble",)),
        "Gently Sparkling Mineral Water": ("#cde6ea", ("pebble", "ice")),
        "Lemon & Lime Sparkling Water": ("#e6f0c0", ("lemon", "lime")),
        "Raspberry Sparkling Water": ("#f4ccd8", ("raspberry",)),
        "Black Cherry Sparkling Water": ("#e4b8c8", ("cherry",)),
        "Peach Still Water": ("#f8e0c4", ("peach",)),
        "Cucumber & Mint Still Water": ("#dcefd0", ("cucumber", "mint")),
        "Orange & Mango Still Water": ("#fbe2b0", ("orange", "mango")),
    },
    "iced_tea": {
        "Lemon Iced Tea": ("#c9822e", ("lemon",)),
        "Peach Iced Tea": ("#d08a3e", ("peach",)),
        "Raspberry Iced Tea": ("#b8502e", ("raspberry",)),
        "Mango Iced Tea": ("#d9962e", ("mango",)),
        "Green Iced Tea with Mint": ("#c8b850", ("mint",)),
        "Lime & Ginger Iced Tea": ("#c49a3a", ("lime", "ginger")),
        "Hibiscus Iced Tea": ("#a82e3a", ("hibiscus",)),
        "Unsweetened Iced Tea": ("#8f4f1e", ("ice",)),
    },
    "slim_can": {
        "Original Energy Drink": ("#e8c840", ("ice",)),
        "Zero Sugar Energy Drink": ("#eee6b0", ("ice",)),
        "Citrus Energy Drink": ("#f0dc50", ("lemon", "orange")),
        "Tropical Energy Drink": ("#f4a83a", ("pineapple", "passion fruit")),
        "Cherry Energy Drink": ("#c8283e", ("cherry",)),
        "Mango Energy Drink": ("#f2a82e", ("mango",)),
        "Blueberry Energy Drink": ("#6a56b0", ("blueberry",)),
        "Watermelon Energy Drink": ("#ee6a78", ("watermelon",)),
    },
    "kombucha": {
        "Original Kombucha": ("#d9a850", ("tea leaf",)),
        "Ginger & Lemon Kombucha": ("#e6c060", ("ginger", "lemon")),
        "Raspberry Kombucha": ("#d8566a", ("raspberry",)),
        "Hibiscus Kombucha": ("#c03a58", ("hibiscus",)),
        "Apple & Mint Kombucha": ("#d4c468", ("apple", "mint")),
        "Passion Fruit Kombucha": ("#e8a43c", ("passion fruit",)),
        "Blueberry Kombucha": ("#8a5a9a", ("blueberry",)),
        "Peach Kombucha": ("#eaa868", ("peach",)),
    },
    "flavored_milk": {
        "Chocolate Milk": ("#9a6848", ("cocoa",)),
        "Strawberry Milk": ("#f6b4c0", ("strawberry",)),
        "Banana Milk": ("#f8e6a0", ("banana",)),
        "Vanilla Milk": ("#faf0d8", ("vanilla",)),
        "Coffee Milk": ("#c49a78", ("coffee bean",)),
        "Caramel Milk": ("#dcae78", ("caramel",)),
        "Raspberry Milk": ("#ee9ab4", ("raspberry",)),
        "Mint Chocolate Milk": ("#b8d8c0", ("mint", "cocoa")),
    },
}
#: What lies at the glass's foot -> (its form, its outside color, its inside color).
GARNISH: dict[str, tuple[str, str, str]] = {
    "lemon": ("citrus", "#f2c81e", "#fbeb8a"),
    "lime": ("citrus", "#6aa832", "#cfe89a"),
    "orange": ("citrus", "#f08a1e", "#fcc46a"),
    "pineapple": ("citrus", "#b8862a", "#f8dc5a"),
    "cucumber": ("slice", "#3f7a34", "#d8ecb8"),
    "watermelon": ("slice", "#3f8a3a", "#ee4a5a"),
    "passion fruit": ("slice", "#6a2a5a", "#f0b02e"),
    "apple": ("slice", "#c8382e", "#fbf4d8"),
    "banana": ("slice", "#f0cc3a", "#fbf0c4"),
    "ginger": ("slice", "#b88a4e", "#f0dc9a"),
    "peach": ("stone fruit", "#f4a45a", "#e8604a"),
    "mango": ("stone fruit", "#f4b02e", "#e2603a"),
    "raspberry": ("berry", "#c8284e", "#ee6a86"),
    "strawberry": ("berry", "#d8283a", "#fbdc8a"),
    "blueberry": ("round", "#3e4a94", "#8a96d0"),
    "cherry": ("round", "#7a1228", "#d8566a"),
    "pebble": ("round", "#8f979c", "#c9d0d4"),
    "cocoa": ("cube", "#5a3018", "#8a5230"),
    "caramel": ("cube", "#c07a2a", "#eab866"),
    "ice": ("cube", "#c4dfec", "#f2fafd"),
    "coffee bean": ("bean", "#5a3018", "#2e160a"),
    "mint": ("leaf", "#3f9a4a", "#8fd08a"),
    "fern": ("leaf", "#4a8a4a", "#a4cc94"),
    "tea leaf": ("leaf", "#5a6a2e", "#a8b46a"),
    "hibiscus": ("leaf", "#b82246", "#ee7a94"),
    "vanilla": ("leaf", "#4e2e1a", "#a87a4a"),
}


def _garnish(name: str, cx: float, cy: float, r: float) -> list[str]:
    """One piece of what flavors the drink, ``r`` in radius."""
    form, outside, inside = GARNISH[name]
    edge = _shade(outside, 0.35)

    def disc(x: float, y: float, rad: float, fill: str, stroke: str = "none") -> str:
        return (
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.1f}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{LW_DETAIL}"/>'
        )

    shine = _gloss(
        f"M{cx - r * 0.6:.1f},{cy - r * 0.2:.1f} L{cx - r * 0.3:.1f},{cy - r * 0.6:.1f}", 3
    )
    if form in ("citrus", "slice"):
        out = [disc(cx, cy, r, outside, edge), disc(cx, cy, r * 0.82, inside)]
        turns = [k * math.pi / 4 for k in range(8)]
        if form == "citrus":
            out += [
                f'<path d="M{cx:g},{cy:g} L{cx + r * 0.78 * math.cos(t):.1f},'
                f'{cy + r * 0.78 * math.sin(t):.1f}" stroke="#ffffff" stroke-width="2.5"/>'
                for t in turns
            ]
        elif name not in ("ginger",):  # the pips
            pip = _shade(outside, 0.45)
            out += [
                disc(cx + r * 0.42 * math.cos(t), cy + r * 0.42 * math.sin(t), r * 0.07, pip)
                for t in turns
            ]
        return [*out, shine]
    if form == "stone fruit":  # whole, with its blush, the crease from its stalk and one leaf
        wide = r * (0.92 if name == "peach" else 1.08)
        leaf = f"M{cx:g},{cy - r * 0.8:g} Q{cx + r * 0.3:g},{cy - r * 1.5:g} {cx + r:g},{cy - r * 1.2:g} Q{cx + r * 0.7:g},{cy - r * 0.7:g} {cx:g},{cy - r * 0.8:g} Z"
        crease = f"M{cx:g},{cy - r * 0.8:g} Q{cx - r * 0.5:g},{cy - r * 0.1:g} {cx - r * 0.1:g},{cy + r * 0.6:g}"
        return [
            f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{wide:g}" ry="{r * 0.82:g}" fill="{outside}" stroke="{edge}" stroke-width="{LW_DETAIL}"/>',
            f'<ellipse cx="{cx + wide * 0.4:g}" cy="{cy + r * 0.1:g}" rx="{wide * 0.48:g}" ry="{r * 0.58:g}" fill="{inside}" fill-opacity=".55"/>',
            f'<path d="{crease}" fill="none" stroke="{edge}" stroke-width="2"/>',
            _path(leaf, "#4f9a3e", LW_DETAIL, "", "#2f6a28"),
            shine,
        ]
    if form == "berry":
        out = [
            _path(
                f"M{cx - r * 0.85:g},{cy - r * 0.3:g} C{cx - r * 0.7:g},{cy - r * 1.1:g} {cx + r * 0.7:g},{cy - r * 1.1:g} "
                f"{cx + r * 0.85:g},{cy - r * 0.3:g} C{cx + r * 0.8:g},{cy + r * 0.5:g} {cx + r * 0.3:g},{cy + r:g} {cx:g},{cy + r:g} "
                f"C{cx - r * 0.3:g},{cy + r:g} {cx - r * 0.8:g},{cy + r * 0.5:g} {cx - r * 0.85:g},{cy - r * 0.3:g} Z",
                outside, LW_DETAIL, "", edge,
            )
        ]  # fmt: skip
        spots = ((-0.45, -0.25), (0, -0.4), (0.45, -0.25), (-0.25, 0.15), (0.25, 0.15), (0, 0.55))
        out += [disc(cx + r * dx, cy + r * dy, r * 0.13, inside) for dx, dy in spots]
        cap = f"M{cx - r * 0.5:g},{cy - r * 0.95:g} L{cx:g},{cy - r * 0.6:g} L{cx + r * 0.5:g},{cy - r * 0.95:g} L{cx:g},{cy - r * 1.15:g} Z"
        return [*out, _path(cap, "#4f9a3e", LW_DETAIL, "", "#2f6a28")]
    if form == "round":
        return [
            disc(cx, cy, r * 0.8, outside, edge),
            disc(cx + r * 0.1, cy + r * 0.1, r * 0.3, _mix(outside, inside, 0.4)),
            shine,
        ]
    if form == "cube":
        s = r * 0.8
        top = f"M{cx - s:g},{cy - s * 0.5:g} L{cx:g},{cy - s:g} L{cx + s:g},{cy - s * 0.5:g} L{cx:g},{cy:g} Z"
        left = f"M{cx - s:g},{cy - s * 0.5:g} L{cx:g},{cy:g} L{cx:g},{cy + s:g} L{cx - s:g},{cy + s * 0.5:g} Z"
        right = f"M{cx + s:g},{cy - s * 0.5:g} L{cx:g},{cy:g} L{cx:g},{cy + s:g} L{cx + s:g},{cy + s * 0.5:g} Z"
        faces = ((top, inside), (left, _mix(outside, inside, 0.4)), (right, outside))
        return [_path(d, color, LW_DETAIL, "", edge) for d, color in faces]
    if form == "bean":
        return [
            f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{r * 0.85:g}" ry="{r * 0.6:g}" fill="{outside}" stroke="{edge}" stroke-width="{LW_DETAIL}"/>',
            f'<path d="M{cx - r * 0.7:g},{cy:g} Q{cx - r * 0.2:g},{cy - r * 0.4:g} {cx:g},{cy:g} T{cx + r * 0.7:g},{cy:g}" fill="none" stroke="{inside}" stroke-width="3"/>',
            shine,
        ]
    # a pair of leaves on one stem
    out = []
    for side in (-1, 1):
        tip = cx + side * r * 1.15
        d = f"M{cx:g},{cy + r * 0.7:g} Q{cx + side * r * 0.1:g},{cy - r * 0.8:g} {tip:g},{cy - r * 0.6:g} Q{tip:g},{cy + r * 0.6:g} {cx:g},{cy + r * 0.7:g} Z"
        out.append(_path(d, outside, LW_DETAIL, "", edge))
        out.append(
            f'<path d="M{cx:g},{cy + r * 0.7:g} L{cx + side * r * 0.85:g},{cy - r * 0.35:g}" stroke="{inside}" stroke-width="2.5"/>'
        )
    return out


def _outline(pack: Pack, cx: float, top: float, half: float, start: float = 0.0) -> str:
    """The container's closed outline from ``start`` (a share of its height) down."""
    points = [(max(t, start), w * half) for t, w in pack.outline]
    while len(points) > 1 and points[1][0] <= start:
        points.pop(0)
    ys = [(top + t * (BASE - top), w) for t, w in points]
    down = [f"M{cx + ys[0][1]:g},{ys[0][0]:g}"]
    rx, ry = _rim(ys[-1][1])
    up: list[str] = [f"A{rx:g},{ry * 0.6:g} 0 0 1 {cx - ys[-1][1]:g},{ys[-1][0]:g}"]
    for (y0, w0), (y1, w1) in zip(ys, ys[1:], strict=False):
        mid = (y0 + y1) / 2
        down.append(f"C{cx + w0:g},{mid:g} {cx + w1:g},{mid:g} {cx + w1:g},{y1:g}")
        up.insert(1, f"C{cx - w1:g},{mid:g} {cx - w0:g},{mid:g} {cx - w0:g},{y0:g}")
    return " ".join([*down, *up, "Z"])


def _wall_shade(pack: Pack, cx: float, top: float, half: float, start: float) -> str:
    """The shade down the right wall from ``start``, inside the outline at every height."""
    steps = [start + (0.99 - start) * k / 24 for k in range(25)]
    at = [(top + t * (BASE - top), _half_at(pack, t) * half) for t in steps]
    down = " L".join(f"{cx + w - 2:.1f},{y:.1f}" for y, w in at)
    back = " L".join(f"{cx + w * 0.62:.1f},{y:.1f}" for y, w in reversed(at))
    return _dark(f"M{down} L{back} Z")


def _half_at(pack: Pack, t: float) -> float:
    """The outline's half width at ``t`` of the height, as :func:`_outline`'s curves draw it."""
    for (t0, w0), (t1, w1) in zip(pack.outline, pack.outline[1:], strict=False):
        if t0 <= t <= t1:
            # the curve's control points sit at mid height, so its height is not linear in u
            lo, hi, want = 0.0, 1.0, (t - t0) / (t1 - t0)
            for _ in range(20):
                u = (lo + hi) / 2
                if 1.5 * u * (1 - u) + u**3 < want:
                    lo = u
                else:
                    hi = u
            return w0 + (w1 - w0) * (3 * lo**2 - 2 * lo**3)
    return pack.outline[-1][1]


def _glass(cx: float, liquid: str, cold: bool, fizzy: bool, straw: str | None) -> list[str]:
    """A tumbler of the drink: its color, ice in a cold one, bubbles in a fizzy one."""
    top, foot, a, b = 176.0, BASE - 6, 68.0, 52.0
    level = top + 26
    x = a - (a - b) * (level - top) / (foot - top)
    wall = f"M{cx - a:g},{top:g} L{cx - b:g},{foot:g} Q{cx:g},{foot + 16:g} {cx + b:g},{foot:g} L{cx + a:g},{top:g} Z"
    drink = f"M{cx - x + 4:g},{level:g} L{cx - b + 5:g},{foot - 8:g} Q{cx:g},{foot + 7:g} {cx + b - 5:g},{foot - 8:g} L{cx + x - 4:g},{level:g} Z"
    out = [
        _ellipse(cx, top, a, 15, "#f4f9fb"),
        _path(wall, "#eaf3f6", LW, ' class="glass"'),
        _path(drink, liquid, LW_DETAIL, ' class="drink"', _shade(liquid, 0.3)),
    ]
    if straw:
        out.append(
            _path(
                f"M{cx + 6:g},{level:g} L{cx + 34:g},{top - 62:g} L{cx + 46:g},{top - 58:g} L{cx + 19:g},{level:g} Z",
                straw,
                LW_DETAIL,
            )
        )
    out.append(_ellipse(cx, level, x - 4, 13, _tint(liquid, 0.35), LW_DETAIL))
    if cold:
        for dx, dy in ((-24, 6), (18, 12)):
            out += [f'<g opacity=".75">{"".join(_garnish("ice", cx + dx, level + dy, 24))}</g>']
    if fizzy:
        for k in range(14):
            bx, by = cx - 36 + (k * 29) % 73, level + 34 + (k * 47) % 92
            out.append(
                f'<circle cx="{bx:g}" cy="{by:g}" r="{2.5 + k % 3:g}" fill="#ffffff" fill-opacity=".7"/>'
            )
    return [
        *out,
        _dark(f"M{cx + a * 0.55:g},{top + 14:g} L{cx + a:g},{top:g} L{cx + b:g},{foot:g} L{cx + b * 0.5:g},{foot + 6:g} Z"),
        _gloss(f"M{cx - a + 14:g},{top + 26:g} L{cx - b + 10:g},{foot - 26:g}", 6),
    ]  # fmt: skip


def _bolt(cx: float, cy: float, s: float, color: str) -> str:
    points = ((0.15, -1), (-0.55, 0.15), (-0.05, 0.15), (-0.2, 1), (0.55, -0.25), (0.05, -0.25))
    d = " L".join(f"{cx + s * x:g},{cy + s * y:g}" for x, y in points)
    return _path(f"M{d} Z", color, LW_DETAIL, ' class="bolt"')


def _draw(shape: str, paint: str, fill: Fill, label: str, flavor: str, pack_size: str) -> list[str]:
    """The container on the left, its glass on the right, what flavors the drink between them."""
    pack, (liquid, garnish) = PACKS[shape], DRINKS[shape][flavor]
    top, half = pack.sizes[pack_size]
    cx, height = 136.0, BASE - top
    tint, strength = pack.wall
    fizzy = shape in ("slim_can", "kombucha") or "Sparkling" in flavor
    (y0, y1) = (top + t * height for t in pack.label)
    neck = pack.outline[0][1] * half
    rim = _rim(half)
    out = [_ground(200, 316), '<g class="cold-drink">']
    if shape == "slim_can":
        out.append(_path(_outline(pack, cx, top, half), paint, LW, ' class="can"'))
        out.append(_ellipse(cx, top + 0.03 * height, neck, neck * 0.17, tint))
        out.append(_ellipse(cx, top + 0.025 * height, 15, 4, _shade(tint, 0.25), LW_DETAIL))
        out.append(_bolt(cx, top + 0.34 * height, half * 0.62, _tint(fill.base, 0.75)))
    else:
        wall = _mix(liquid, tint, strength)
        out.append(_path(_outline(pack, cx, top, half), _tint(wall, 0.55), LW, ' class="bottle"'))
        out.append(
            _path(
                _outline(pack, cx, top, half - 4, 0.2),
                wall,
                LW_DETAIL,
                ' class="fill"',
                _shade(wall, 0.3),
            )
        )
        if shape == "still_water":
            for t in (0.45, 0.83):
                y = top + t * height
                out.append(
                    f'<path d="M{cx - half + 8:g},{y:g} Q{cx:g},{y + 16:g} {cx + half - 8:g},{y:g}" fill="none" stroke="#ffffff" stroke-opacity=".8" stroke-width="4"/>'
                )
        cap = neck + 5
        foot = top + pack.outline[0][0] * height + 10
        out.append(
            _path(
                f"M{cx - cap:g},{top:g} L{cx + cap:g},{top:g} L{cx + cap:g},{foot:g} Q{cx:g},{foot + 7:g} {cx - cap:g},{foot:g} Z",
                _shade(fill.base, 0.15), LW, ' class="cap"',
            )
        )  # fmt: skip
        out.append(_ellipse(cx, top, cap, cap * 0.17, _tint(fill.base, 0.25)))
        walls = [(y0 + (y1 - y0) * k / 12) for k in range(13)]
        at = [(y, _half_at(pack, (y - top) / height) * half) for y in walls]
        band = (
            f"M{cx - at[0][1]:.1f},{y0:.1f} A{rim[0]:g},{rim[1]:g} 0 0 0 {cx + at[0][1]:.1f},{y0:.1f} "
            + " ".join(f"L{cx + w:.1f},{y:.1f}" for y, w in at[1:])
            + f" A{rim[0]:g},{rim[1]:g} 0 0 1 {cx - at[-1][1]:.1f},{y1:.1f} "
            + " ".join(f"L{cx - w:.1f},{y:.1f}" for y, w in reversed(at[:-1]))
            + " Z"
        )
        out.append(_path(band, paint, LW_DETAIL, ' class="wrap"'))
    # the word fits its panel in a wide face too, under the range name (``kit._marked``)
    size = min(30.0, (2 * half - 32) / (0.72 * len(label)) / 0.8)
    shoulder = max(t for t, w in pack.outline if w < 1 and t < 0.4)
    out += [
        *_panel(cx - half + 9, y0 + 6, 2 * half - 18, y1 - y0 - 12, label, size, rim=rim),
        _wall_shade(pack, cx, top, half, pack.outline[1][0] + 0.02),
        _gloss(
            f"M{cx - half + 12:g},{top + (shoulder + 0.12) * height:g} L{cx - half + 12:g},{BASE - 26:g}", 7
        ),
        *_glass(
            302, liquid, shape != "flavored_milk", fizzy,
            _tint(fill.base, 0.2) if shape in ("iced_tea", "flavored_milk") else None,
        ),
    ]  # fmt: skip
    for k, x in enumerate((214.0, 254.0, 342.0)):
        out += _garnish(garnish[k % len(garnish)], x, BASE - 14 + (k % 2) * 4, 23)
    return [*out, "</g>"]


def still_water(paint: str, fill: Fill, label: str | None, flavor: str = "Still Spring Water",
                pack_size: str = "500ml") -> list[str]:  # fmt: skip
    """A clear ribbed bottle of water and a glass of it."""
    return _draw("still_water", paint, fill, label or "Water", flavor, pack_size)


def iced_tea(paint: str, fill: Fill, label: str | None, flavor: str = "Lemon Iced Tea",
             pack_size: str = "500ml") -> list[str]:  # fmt: skip
    """A square-shouldered bottle of iced tea and a glass of it with a straw."""
    return _draw("iced_tea", paint, fill, label or "Iced Tea", flavor, pack_size)


def slim_can(paint: str, fill: Fill, label: str | None, flavor: str = "Original Energy Drink",
             pack_size: str = "250ml") -> list[str]:  # fmt: skip
    """A slim can with a lightning bolt and a glass of the drink."""
    return _draw("slim_can", paint, fill, label or "Energy", flavor, pack_size)


def kombucha(paint: str, fill: Fill, label: str | None, flavor: str = "Original Kombucha",
             pack_size: str = "330ml") -> list[str]:  # fmt: skip
    """An amber bottle of kombucha and a fizzy glass of it."""
    return _draw("kombucha", paint, fill, label or "Kombucha", flavor, pack_size)


def flavored_milk(paint: str, fill: Fill, label: str | None, flavor: str = "Chocolate Milk",
                  pack_size: str = "330ml") -> list[str]:  # fmt: skip
    """A waisted bottle of flavored milk and a glass of it with a straw."""
    return _draw("flavored_milk", paint, fill, label or "Milk", flavor, pack_size)


#: The SKU fields each shape draws from, which ``grocery`` sets as its drawing params.
SKU_PARAMS = dict.fromkeys(PACKS, ("flavor", "pack_size"))

register(
    {
        "still_water": still_water,
        "iced_tea": iced_tea,
        "slim_can": slim_can,
        "kombucha": kombucha,
        "flavored_milk": flavored_milk,
    }
)
