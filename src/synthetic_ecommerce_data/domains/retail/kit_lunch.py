"""The soup pot, the dip tub and the sandwich pack (gen#1517), shaded and glossed as the
chocolate and the colas are, each showing the food it holds.

=============  ==========================================================  ===================
shape          draws                                                       params
=============  ==========================================================  ===================
soup_pot       a lidded pot, a full bowl of its soup in front of it        flavor, pack_size
dip_tub        an open tub from a little above, the dip swirled in it      flavor, pack_size
sandwich_pack  cut wedges in a card pack, the filling between the slices   flavor, pack_size
=============  ==========================================================  ===================

Each size is drawn in its own proportions (``pack_scale_families/lunch.py``).
"""

# ruff: noqa: E501 -- one SVG path reads better on one line than wrapped.

from __future__ import annotations

import math
import random

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)

#: The SKU fields each shape draws from, which ``grocery`` sets as its drawing params.
SKU_PARAMS = {
    "soup_pot": ("flavor", "pack_size"),
    "dip_tub": ("flavor", "pack_size"),
    "sandwich_pack": ("flavor", "pack_size"),
}
#: A soup or dip -> (its color, the colors of the pieces in it).
FOODS: dict[str, tuple[str, tuple[str, ...]]] = {
    "Tomato & Basil Soup": ("#d4472b", ("#3f7d34", "#e8735a")),
    "Leek & Potato Soup": ("#dfe0b0", ("#8fb35a", "#f4efd0")),
    "Chicken & Sweetcorn Soup": ("#ecd48a", ("#f2b91f", "#f7ead0")),
    "Carrot & Ginger Soup": ("#e8842e", ("#f6b56a", "#4d8a3a")),
    "Mushroom Soup": ("#b99c7c", ("#7a5a40", "#e6d6c0")),
    "Red Lentil Soup": ("#d07a34", ("#e9a55c", "#a8431f")),
    "Butternut Squash Soup": ("#eda63c", ("#f8d08a", "#6b4a22")),
    "Pea & Mint Soup": ("#7fb24a", ("#4f8a2c", "#b6d98a")),
    "Minestrone Soup": ("#c9522e", ("#f1dc9c", "#e8842e", "#4f8a3a")),
    "Spicy Black Bean Soup": ("#5c3530", ("#241616", "#c8402e")),
    "Broccoli & Cheddar Soup": ("#c9c866", ("#3f7a2e", "#f0b63a")),
    "Beef & Barley Soup": ("#8a5230", ("#e8842e", "#e6d2a4", "#5a2c1c")),
    "Hummus": ("#e4cd98", ("#c98a2e", "#8a5a2a")),
    "Red Pepper Hummus": ("#dd8a5c", ("#b52e20", "#7a2016")),
    "Caramelized Onion Hummus": ("#cfa874", ("#7a4420", "#a86a34")),
    "Guacamole": ("#9dbb52", ("#c8352e", "#f0f0dc", "#4a7a2c")),
    "Tomato Salsa": ("#cf3b28", ("#f0e4dc", "#4a8a3a", "#ea7a5a")),
    "Tzatziki": ("#f4f6ec", ("#7fae5a", "#4a7a3a")),
    "Sour Cream & Chive Dip": ("#faf7ec", ("#4a8a3a", "#6aa84f")),
    "Garlic & Herb Dip": ("#f3eed8", ("#5a8a3a", "#c9c08a")),
    "Beetroot & Mint Dip": ("#b8346e", ("#7a1f48", "#4a8a3a")),
    "Smoky Eggplant Dip": ("#b7a288", ("#5a3f4a", "#a8431f")),
    "Nacho Cheese Dip": ("#f0a024", ("#c8352e", "#3f7a2e")),
    "Spinach & Artichoke Dip": ("#d8dcae", ("#35682c", "#a8b878")),
}
#: A sandwich -> (its bread's color, its filling's layers from the top).
SANDWICHES: dict[str, tuple[str, tuple[str, ...]]] = {
    "Egg & Cress Sandwich": ("#c99a62", ("#6aa84f", "#f7e08a", "#f4d24a")),
    "Cheese & Pickle Sandwich": ("#c99a62", ("#f2b632", "#6b3a22")),
    "Chicken & Bacon Sandwich": ("#f0dcb0", ("#7fb24a", "#f3e2c8", "#b04a3a")),
    "Ham & Cheese Sandwich": ("#f0dcb0", ("#f2b632", "#ee9aa4", "#d4472b")),
    "Tuna & Cucumber Sandwich": ("#c99a62", ("#a8cf7a", "#dcc0a4")),
    "Prawn Mayonnaise Sandwich": ("#c99a62", ("#f7a48c", "#fbe0cc")),
    "Chicken Salad Sandwich": ("#c99a62", ("#7fb24a", "#d4472b", "#f3e2c8")),
    "Roast Beef & Horseradish Sandwich": ("#f0dcb0", ("#4f8a3a", "#8a3a32", "#f7f2e2")),
    "Hummus & Carrot Sandwich": ("#c99a62", ("#e8842e", "#e4cd98", "#3f7a2e")),
    "Turkey & Cranberry Sandwich": ("#c99a62", ("#7fb24a", "#efdcc4", "#a8203a")),
    "Smoked Salmon & Soft Cheese Sandwich": ("#c99a62", ("#f58a68", "#fbf8ec")),
    "Mozzarella & Tomato Sandwich": ("#f0dcb0", ("#4a8a3a", "#fbf7ea", "#d4472b")),
}
BASE = 350.0
POT = "#f7f5ee"


def _ground(cx: float, width: float) -> str:
    return (
        f'<ellipse class="ground" cx="{cx:g}" cy="{BASE + 2:g}" rx="{width / 2 + 16:g}" ry="11" '
        'fill="#000000" fill-opacity=".14"/>'
    )


def _gloss(d: str, width: float) -> str:
    return (
        f'<path class="gloss" d="{d}" fill="none" stroke="#ffffff" stroke-width="{width:g}" '
        'stroke-linecap="round" stroke-opacity=".7"/>'
    )


def _dark(d: str) -> str:
    """The shade down a round pack's right side."""
    return f'<path class="shade" d="{d}" fill="#000000" fill-opacity=".13" stroke="none"/>'


def _ellipse(cx: float, cy: float, rx: float, ry: float, fill: str, width: float = LW) -> str:
    return (
        f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx:g}" ry="{ry:g}" fill="{fill}" '
        f'stroke="{INK}" stroke-width="{width}"/>'
    )


def _surface(cx: float, cy: float, rx: float, ry: float, flavor: str, pieces: int) -> list[str]:
    """A soup's or a dip's surface: its color, a swirl in a lighter one, its pieces and a shine."""
    color, bits = FOODS[flavor]
    rng = random.Random(f"lunch:{flavor}")
    out = [_ellipse(cx, cy, rx, ry, color, LW_DETAIL)]
    swirl = " ".join(
        f"{'M' if i == 0 else 'L'}{cx + rx * 0.8 * t * math.cos(9 * t):.1f},"
        f"{cy + ry * 0.8 * t * math.sin(9 * t):.1f}"
        for i, t in enumerate(k / 36 for k in range(4, 37))
    )
    for stroke, width, dy in ((_shade(color, 0.22), 9, 2), (_tint(color, 0.4), 6, 0)):
        out.append(
            f'<path class="swirl" d="{swirl}" transform="translate(0 {dy})" fill="none" '
            f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>'
        )
    for i in range(pieces):
        turn, far = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(0.03, 0.72))
        x, y = cx + rx * far * math.cos(turn), cy + ry * far * math.sin(turn)
        size, bit = rng.uniform(5, 9), bits[i % len(bits)]
        out.append(
            f'<ellipse class="piece" cx="{x:.1f}" cy="{y:.1f}" rx="{size:.1f}" ry="{size * 0.6:.1f}" '
            f'transform="rotate({rng.randrange(-50, 50)} {x:.1f} {y:.1f})" fill="{bit}" '
            f'stroke="{_shade(bit, 0.35)}" stroke-width="1"/>'
        )
    out.append(
        _gloss(
            f"M{cx - rx * 0.78:g},{cy - ry * 0.3:g} Q{cx - rx * 0.6:g},{cy - ry * 0.72:g} "
            f"{cx - rx * 0.2:g},{cy - ry * 0.84:g}",
            5,
        )
    )
    return out


def soup_pot(
    paint: str,
    fill: Fill,
    label: str | None,
    flavor: str = "Tomato & Basil Soup",
    pack_size: str = "300g",
) -> list[str]:
    """A lidded pot of soup with a full bowl of it in front; a 600g pot is taller."""
    a, b, cx = 118.0, 100.0, 178.0
    top = 72.0 if pack_size == "600g" else 112.0
    lean = (a - b) / (BASE - top)
    body = (
        f"M{cx - a:g},{top:g} L{cx + a:g},{top:g} L{cx + b:g},{BASE - 10:g} "
        f"C{cx + b:g},{BASE + 8:g} {cx - b:g},{BASE + 8:g} {cx - b:g},{BASE - 10:g} Z"
    )
    t0, t1 = top + 34, BASE - 26
    x0, x1 = a - lean * (t0 - top), a - lean * (t1 - top)
    band = (
        f"M{cx - x0:g},{t0:g} Q{cx:g},{t0 + 16:g} {cx + x0:g},{t0:g} L{cx + x1:g},{t1:g} "
        f"Q{cx:g},{t1 + 16:g} {cx - x1:g},{t1:g} Z"
    )
    bowl, bowl_y, rx = 262.0, 268.0, 104.0
    dish = (
        f"M{bowl - rx:g},{bowl_y:g} C{bowl - rx + 6:g},{BASE - 6:g} {bowl - 40:g},{BASE:g} {bowl - 34:g},{BASE:g} "
        f"L{bowl + 34:g},{BASE:g} C{bowl + 40:g},{BASE:g} {bowl + rx - 6:g},{BASE - 6:g} {bowl + rx:g},{bowl_y:g} Z"
    )
    return [
        _ground(200, 312),
        '<g class="lunch">',
        _path(body, POT, LW, ' class="pot"'),
        _path(band, paint, LW_DETAIL),
        _dark(
            f"M{cx + a * 0.55:g},{top:g} L{cx + a:g},{top:g} L{cx + b:g},{BASE - 10:g} L{cx + b * 0.55:g},{BASE:g} Z"
        ),
        _path(
            f"M{cx - a - 5:g},{top - 16:g} L{cx + a + 5:g},{top - 16:g} L{cx + a + 5:g},{top:g} "
            f"Q{cx:g},{top + 30:g} {cx - a - 5:g},{top:g} Z",
            _shade(fill.base, 0.12),
            LW,
            ' class="lid"',
        ),
        _ellipse(cx, top - 16, a + 5, 24, _tint(fill.base, 0.3)),
        _gloss(f"M{cx - a + 16:g},{top + 26:g} L{cx - b + 12:g},{BASE - 34:g}", 7),
        _gloss(
            f"M{cx - a * 0.7:g},{top - 24:g} Q{cx - 20:g},{top - 36:g} {cx + a * 0.2:g},{top - 34:g}",
            5,
        ),
        *_panel(cx - 88, t0 + 22, 150, 52, label or "Soup", 30),
        _path(dish, "#fbfaf5", LW, ' class="bowl"'),
        _dark(
            f"M{bowl + 30:g},{BASE:g} C{bowl + 40:g},{BASE:g} {bowl + rx - 6:g},{BASE - 6:g} {bowl + rx:g},{bowl_y:g} "
            f"L{bowl + 62:g},{bowl_y + 24:g} Z"
        ),
        _ellipse(bowl, bowl_y, rx, 38, "#ffffff"),
        *_surface(bowl, bowl_y + 3, rx - 12, 30, flavor, 16),
        "</g>",
    ]


def dip_tub(
    paint: str, fill: Fill, label: str | None, flavor: str = "Hummus", pack_size: str = "200g"
) -> list[str]:
    """An open tub of dip seen from a little above; a 300g tub is deeper."""
    a, b, ry = 156.0, 128.0, 74.0
    top = 138.0 if pack_size == "300g" else 166.0
    foot = BASE - 30
    body = (
        f"M{200 - a:g},{top:g} L{200 - b:g},{foot:g} C{200 - b + 12:g},{BASE + 12:g} "
        f"{200 + b - 12:g},{BASE + 12:g} {200 + b:g},{foot:g} L{200 + a:g},{top:g} Z"
    )
    return [
        _ground(200, 2 * b),
        '<g class="lunch">',
        _path(body, paint, LW, ' class="tub"'),
        _dark(
            f"M{200 + a * 0.6:g},{top + 50:g} L{200 + a:g},{top:g} L{200 + b:g},{foot:g} "
            f"Q{200 + b * 0.8:g},{BASE - 6:g} {200 + b * 0.55:g},{BASE - 4:g} Z"
        ),
        _ellipse(200, top, a + 6, ry, _tint(fill.base, 0.75)),
        *_surface(200, top + 4, a - 12, ry - 14, flavor, 26),
        _gloss(f"M{200 - a + 18:g},{top + 54:g} L{200 - b + 16:g},{foot - 4:g}", 7),
        *_panel(118, max(top + ry + 8, foot - 58), 164, 56, label or "Dip", 32),
        "</g>",
    ]


def _wedge(
    x: float, y: float, w: float, h: float, bread: str, layers: tuple[str, ...]
) -> list[str]:
    """One cut face: two slices of bread, crust at the back edge, the filling between them."""
    rng = random.Random(f"wedge:{x:g}:{bread}:{layers}")
    slice_w = w * 0.27
    crust = _shade(bread, 0.4)
    out = []
    for left in (x, x + w - slice_w):
        d = f"M{left:g},{y + 12:g} Q{left + slice_w / 2:g},{y - 4:g} {left + slice_w:g},{y + 12:g} L{left + slice_w:g},{y + h:g} L{left:g},{y + h:g} Z"
        out.append(_path(d, _tint(bread, 0.45), LW_DETAIL, ' class="bread"', crust))
        for _ in range(14):
            px, py = rng.uniform(left + 5, left + slice_w - 5), rng.uniform(y + 20, y + h - 8)
            out.append(
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="2.2" ry="1.5" fill="{_shade(bread, 0.18)}"/>'
            )
    inner, step = x + slice_w, (w - 2 * slice_w) / len(layers)
    for i, color in enumerate(layers):
        left = inner + i * step
        waves = " ".join(
            f"Q{left + step + 7 * (-1) ** k:g},{y + 14 + (h - 14) * (k + 0.5) / 6:.1f} {left + step:g},{y + 14 + (h - 14) * (k + 1) / 6:.1f}"
            for k in range(6)
        )
        out.append(
            _path(
                f"M{left - 2:g},{y + 14:g} L{left + step:g},{y + 14:g} {waves} L{left - 2:g},{y + h:g} Z",
                color,
                LW_DETAIL,
                ' class="filling"',
                _shade(color, 0.35),
            )
        )
    out.append(_gloss(f"M{x + 6:g},{y + 26:g} L{x + 6:g},{y + h * 0.6:g}", 4))
    return out


def sandwich_pack(
    paint: str,
    fill: Fill,
    label: str | None,
    flavor: str = "Egg & Cress Sandwich",
    pack_size: str = "180g",
) -> list[str]:
    """The cut faces of two wedges (three at 270g) in an open card pack, the label along its foot."""
    bread, layers = SANDWICHES[flavor]
    count = 3 if pack_size == "270g" else 2
    left, right, top, band = 44.0, 356.0, 66.0, 276.0
    width = (right - left - 24) / count
    out = [
        _ground(200, right - left),
        '<g class="lunch">',
        _path(
            f"M{left:g},{top:g} L{left + 34:g},{top - 24:g} L{right - 34:g},{top - 24:g} L{right:g},{top:g} "
            f"L{right:g},{BASE:g} L{left:g},{BASE:g} Z",
            _shade(fill.base, 0.3),
            LW,
            ' class="card"',
        ),
        _path(
            f"M{left + 8:g},{top + 4:g} L{right - 8:g},{top + 4:g} L{right - 8:g},{band:g} L{left + 8:g},{band:g} Z",
            _tint(fill.base, 0.82),
            LW_DETAIL,
            ' class="window"',
        ),
    ]
    for i in range(count):
        out += _wedge(left + 14 + i * width, top + 14, width - 6, band - top - 8, bread, layers)
    return [
        *out,
        _path(
            f"M{left:g},{band:g} L{right:g},{band:g} L{right:g},{BASE:g} L{left:g},{BASE:g} Z",
            paint,
            LW,
        ),
        _dark(
            f"M{right - 30:g},{top:g} L{right:g},{top:g} L{right:g},{BASE:g} L{right - 30:g},{BASE:g} Z"
        ),
        _gloss(f"M{left + 60:g},{top + 16:g} L{left + 24:g},{top + 96:g}", 8),
        *_panel(96, band + 12, 208, 50, label or "Sandwich", 32),
        "</g>",
    ]


register({"soup_pot": soup_pot, "dip_tub": dip_tub, "sandwich_pack": sandwich_pack})
