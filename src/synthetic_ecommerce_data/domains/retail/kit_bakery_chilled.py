"""The bakery and chilled packs (gen#1517), shaded and glossed as the chocolate and the colas are,
each showing the food it holds, piece by piece where the pack states a count.

==============  =======================================================  ===================
shape           draws                                                    params
==============  =======================================================  ===================
egg_carton      an open carton, its eggs in two rows                     flavor, pack_size
cream_pot       a lidded pot beside a glass dish of its cream            flavor, pack_size
pastry_tray     pastries in a window tray                                flavor, pack_size
bagel_bag       bagels in a clear bag tied at its neck                   flavor, pack_size
flatbread_pack  a fanned stack of breads in a paper sleeve               flavor, pack_size
salad_bowl      a clear bowl heaped with the salad                       flavor, pack_size
burger_pack     patties on a tray under film                             flavor, pack_size
==============  =======================================================  ===================

:data:`LOOKS` holds what each flavor shows. Each size is drawn in its own proportions
(``pack_scale_families/bakery_chilled.py``).
"""

# ruff: noqa: E501 -- one SVG path reads better on one line than wrapped.

from __future__ import annotations

import math
import random

from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    Fill,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_cold_drinks import _garnish
from synthetic_ecommerce_data.domains.retail.kit_lunch import BASE, _dark, _ellipse, _gloss, _ground

#: A shape -> a flavor -> what its picture shows.
#: egg_carton: (shell, size, speckle or ""); cream_pot: (cream, how it sits, garnish);
#: pastry_tray: (form, pastry, filling); bagel_bag: (crumb, topping, topping's form);
#: flatbread_pack: (form, bread, flecks); salad_bowl: ((piece form, color), ...);
#: burger_pack: (patty, flecks).
LOOKS: dict[str, dict[str, tuple]] = {
    "egg_carton": {
        "Large Free Range Eggs": ("#d79a62", 1.0, ""),
        "Medium Free Range Eggs": ("#e0b083", 0.86, ""),
        "Mixed Size Free Range Eggs": ("#cc8c54", 0.0, ""),
        "Large Barn Eggs": ("#ecca9f", 1.0, ""),
        "Large White Eggs": ("#f8f4ec", 1.0, ""),
        "Blue Shell Eggs": ("#a4cec8", 0.94, ""),
        "Duck Eggs": ("#dfe8d4", 1.1, ""),
        "Quail Eggs": ("#e8dcc0", 0.72, "#5a4030"),
    },
    "cream_pot": {
        "Double Cream": ("#fbf2d6", "soft", "strawberry"),
        "Single Cream": ("#fdf8ea", "poured", "raspberry"),
        "Whipping Cream": ("#fdfaf0", "peak", "strawberry"),
        "Clotted Cream": ("#f4dc9c", "clotted", "raspberry"),
        "Sour Cream": ("#f8f7ef", "soft", "mint"),
        "Creme Fraiche": ("#f6f2e2", "soft", "blueberry"),
        "Extra Thick Double Cream": ("#f9ebc4", "clotted", "strawberry"),
        "Vanilla Whipping Cream": ("#fbeec8", "peak", "vanilla"),
    },
    "pastry_tray": {
        "Butter Croissants": ("croissant", "#dc9a48", ""),
        "Almond Croissants": ("croissant", "#d08c40", "#f6e6c0"),
        "Chocolate Croissants": ("croissant", "#c8823c", "#4a2414"),
        "Cinnamon Swirls": ("swirl", "#dea25a", "#8a4420"),
        "Raisin Swirls": ("swirl", "#e2b06a", "#4a2836"),
        "Maple & Pecan Plaits": ("plait", "#cc8a44", "#7a4220"),
        "Apple Turnovers": ("turnover", "#dfa654", "#e8dc8a"),
        "Vanilla Custard Danishes": ("danish", "#dca052", "#f8d860"),
        "Raspberry Danishes": ("danish", "#dca052", "#c8284e"),
        "Apricot Danishes": ("danish", "#dca052", "#f09a30"),
    },
    "bagel_bag": {
        "Plain Bagels": ("#d6a05a", "", ""),
        "Sesame Bagels": ("#d09650", "#f8ecc8", "seed"),
        "Poppy Seed Bagels": ("#d6a05a", "#2c3040", "seed"),
        "Wholemeal Bagels": ("#a06c3c", "#7a4c26", "seed"),
        "Cinnamon & Raisin Bagels": ("#b8763e", "#4a2430", "lump"),
        "Blueberry Bagels": ("#c09a7a", "#44407c", "lump"),
        "Red Onion Bagels": ("#d29a54", "#96386a", "shred"),
        "Cheddar & Jalapeno Bagels": ("#e2a840", "#4e8a34", "lump"),
    },
    "flatbread_pack": {
        "Plain Naan Breads": ("naan", "#ecd09a", ()),
        "Garlic & Coriander Naan Breads": ("naan", "#ecd09a", ("#4e8a34", "#fbf4dc")),
        "White Pitta Breads": ("pitta", "#f0dcb0", ()),
        "Wholemeal Pitta Breads": ("pitta", "#c09460", ("#8a5c30",)),
        "Plain Tortilla Wraps": ("round", "#f4e2b8", ()),
        "Wholemeal Tortilla Wraps": ("round", "#cca470", ("#8a5c30",)),
        "Rosemary & Sea Salt Flatbreads": ("slab", "#e6c07c", ("#3e6e3a", "#ffffff")),
        "Seeded Flatbreads": ("slab", "#dcb070", ("#5a3c22", "#f6e8c0")),
    },
    "salad_bowl": {
        "Potato Salad": (("chunk", "#f6e4a4"), ("chunk", "#fbf0c8"), ("leaf", "#5a9a3e")),
        "Coleslaw": (("shred", "#f4f0d0"), ("shred", "#e8842e"), ("shred", "#d4e0a4")),
        "Feta & Olive Salad": (("disc", "#cfe6a4"), ("chunk", "#ffffff"), ("ring", "#3c3048"), ("chunk", "#d8402e")),
        "Tomato & Basil Pasta Salad": (("tube", "#f4d68a"), ("chunk", "#d8402e"), ("leaf", "#4a8a34")),
        "Roasted Pepper Couscous Salad": (("grain", "#eccb7c"), ("grain", "#f4dc9c"), ("chunk", "#c8341e"), ("leaf", "#5a9a3e")),
        "Chicken Caesar Salad": (("leaf", "#8abc4a"), ("chunk", "#f2dcb4"), ("leaf", "#b4d678"), ("chunk", "#c8883e")),
        "Three Bean Salad": (("bean", "#8a2a26"), ("bean", "#f2e6c4"), ("shred", "#5a9a3e")),
        "Beetroot & Goat's Cheese Salad": (("chunk", "#8a1a48"), ("disc", "#fdfaf2"), ("leaf", "#4a8a3e")),
    },
    "burger_pack": {
        "Beef Burgers": ("#9a4a38", ("#c47a62", "#7a3224")),
        "Beef & Red Onion Burgers": ("#94463a", ("#b85a94", "#e4b4d0")),
        "Cheddar Beef Burgers": ("#9c4c36", ("#f4b63a", "#f8d070")),
        "Crispy Chicken Burgers": ("#dc9c44", ("#f2c878", "#b87428")),
        "Lamb & Mint Burgers": ("#a85c4c", ("#4e9a4a", "#7ab86a")),
        "Pork & Apple Burgers": ("#d49a84", ("#cfe08a", "#f0c8b4")),
        "Spicy Bean Burgers": ("#8c3c22", ("#e8b43a", "#5a1c14")),
        "Mushroom & Halloumi Burgers": ("#8c7050", ("#fbf4dc", "#5c4630")),
    },
}  # fmt: skip


def _units(pack_size: str) -> int:
    """How many pieces a pack holds: "6 pack" and "6 x 114g" are 6."""
    return int(pack_size.split()[0])


def _cells(count: int) -> list[tuple[float, float, float]]:
    """(x, y, radius) of each piece in a window from y 62 to 268."""
    if count == 2:
        return [(130.0, 166.0, 64.0), (270.0, 166.0, 64.0)]
    if count == 4:
        return [(x, y, 52.0) for y in (112.0, 216.0) for x in (130.0, 270.0)]
    return [(x, y, 43.0) for y in (114.0, 214.0) for x in (106.0, 200.0, 294.0)]


def _item(parts: list[str]) -> str:
    return f'<g class="item">{"".join(parts)}</g>'


def _dot(x: float, y: float, rx: float, ry: float, color: str, turn: float = 0.0) -> str:
    return (
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{color}" '
        f'stroke="{_shade(color, 0.35)}" stroke-width="1" transform="rotate({turn:.0f} {x:.1f} {y:.1f})"/>'
    )


def _line(d: str, color: str, width: float) -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round"/>'


def _oval(x: float, y: float, rx: float, ry: float, color: str) -> str:
    """A baked or grilled round: its color, edged in a darker one."""
    return (
        f'<ellipse cx="{x:g}" cy="{y:g}" rx="{rx:g}" ry="{ry:g}" fill="{color}" '
        f'stroke="{_shade(color, 0.45)}" stroke-width="{LW_DETAIL}"/>'
    )


def _scatter(seed: str, x: float, y: float, rx: float, ry: float, count: int,
             inner: float = 0.0) -> list[tuple[float, float, float]]:  # fmt: skip
    """(x, y, turn) of ``count`` points spread over an oval, outside ``inner`` of its radius."""
    rng = random.Random(f"bakery:{seed}")
    out = []
    for _ in range(count):
        turn, far = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(inner**2, 1))
        out.append(
            (x + rx * far * math.cos(turn), y + ry * far * math.sin(turn), rng.uniform(-60, 60))
        )
    return out


def _front(paint: str, label: str, left: float = 40.0, right: float = 360.0) -> list[str]:
    """The pack's printed band across its foot, with its label, shade and shine."""
    return [
        _path(f"M{left:g},272 L{right:g},272 L{right - 6:g},{BASE:g} L{left + 6:g},{BASE:g} Z", paint, LW),
        *_panel(104, 284, 192, 52, label, 32),
        _dark(f"M{right - 34:g},272 L{right:g},272 L{right - 6:g},{BASE:g} L{right - 38:g},{BASE:g} Z"),
    ]  # fmt: skip


# -- eggs ------------------------------------------------------------------------------------------


def _egg(x: float, foot: float, r: float, shell: str, speckle: str) -> str:
    """One egg standing on ``foot``, ``r`` in half width."""
    h = r * 2.6
    d = (
        f"M{x:g},{foot - h:g} C{x + r * 0.8:g},{foot - h:g} {x + r * 1.02:g},{foot - h * 0.5:g} {x + r:g},{foot - h * 0.36:g} "
        f"C{x + r:g},{foot - h * 0.1:g} {x + r * 0.5:g},{foot:g} {x:g},{foot:g} "
        f"C{x - r * 0.5:g},{foot:g} {x - r:g},{foot - h * 0.1:g} {x - r:g},{foot - h * 0.36:g} "
        f"C{x - r * 1.02:g},{foot - h * 0.5:g} {x - r * 0.8:g},{foot - h:g} {x:g},{foot - h:g} Z"
    )
    parts = [
        _path(d, shell, LW_DETAIL, "", _shade(shell, 0.45)),
        _dark(
            f"M{x + r * 0.35:g},{foot - h * 0.92:g} Q{x + r * 1.05:g},{foot - h * 0.5:g} {x + r * 0.95:g},{foot - h * 0.3:g} "
            f"L{x + r * 0.55:g},{foot - h * 0.2:g} Q{x + r * 0.6:g},{foot - h * 0.6:g} {x + r * 0.35:g},{foot - h * 0.92:g} Z"
        ),
    ]
    if speckle:
        for px, py, turn in _scatter(
            f"egg:{x:g}:{foot:g}", x, foot - h * 0.48, r * 0.75, h * 0.36, 16
        ):
            parts.append(_dot(px, py, r * 0.11, r * 0.08, speckle, turn))
    parts.append(
        _gloss(f"M{x - r * 0.55:g},{foot - h * 0.42:g} Q{x - r * 0.5:g},{foot - h * 0.7:g} {x - r * 0.2:g},{foot - h * 0.82:g}", max(3, r * 0.14))
    )  # fmt: skip
    return _item(parts)


def egg_carton(paint: str, fill: Fill, label: str | None, flavor: str = "Large Free Range Eggs",
               pack_size: str = "6 pack") -> list[str]:  # fmt: skip
    """An open carton: the printed lid behind, two rows of eggs, the pulp tray in front."""
    shell, size, speckle = LOOKS["egg_carton"][flavor]
    count = _units(pack_size)
    cols = count // 2
    half = {6: 134.0, 10: 158.0, 12: 170.0}[count]
    left, right, pulp = 200 - half, 200 + half, "#b9b0a0"
    step = (2 * half - 20) / cols
    r = min(step * 0.46, 40.0)
    out = [
        _ground(200, 2 * half),
        '<g class="bakery-chilled">',
        _path(f"M{left + 14:g},60 L{right - 14:g},60 L{right:g},214 L{left:g},214 Z", paint, LW, ' class="lid"'),
        _dark(f"M{right - 44:g},60 L{right - 14:g},60 L{right:g},214 L{right - 32:g},214 Z"),
        *_panel(118, 74, 164, 50, label or "Eggs", 32),
        _path(f"M{left:g},206 L{right:g},206 L{right:g},300 L{left:g},300 Z", _shade(pulp, 0.35), LW),
    ]  # fmt: skip
    for row, foot in enumerate((256.0, 308.0)):
        for k in range(cols):
            scale = size or (1.06, 0.82, 0.94)[(k + row) % 3]
            out.append(_egg(left + 10 + step * (k + 0.5), foot, r * scale, shell, speckle))
    scallops = " ".join(
        f"Q{left + 10 + step * (k + 0.5):g},{306:g} {left + 10 + step * (k + 1):g},{278:g}"
        for k in range(cols)
    )
    out.append(
        _path(f"M{left:g},278 L{left + 10:g},278 {scallops} L{right:g},278 L{right - 12:g},{BASE:g} L{left + 12:g},{BASE:g} Z", pulp, LW, ' class="tray"')
    )  # fmt: skip
    for k in range(1, cols):
        x = left + 10 + step * k
        out.append(
            _line(f"M{x:g},284 L{200 + (x - 200) * 0.95:g},{BASE - 8:g}", _shade(pulp, 0.25), 4)
        )
    return [
        *out,
        _dark(
            f"M{right - 34:g},282 L{right:g},278 L{right - 12:g},{BASE:g} L{right - 44:g},{BASE:g} Z"
        ),
        _gloss(f"M{left + 18:g},296 L{left + 24:g},{BASE - 16:g}", 5),
        "</g>",
    ]


# -- cream -----------------------------------------------------------------------------------------


def _dollop(x: float, y: float, cream: str, sits: str) -> list[str]:
    """The cream in its dish, by how it sits: poured flat, soft, whipped to a peak or clotted."""
    edge = _shade(cream, 0.3)
    if sits == "poured":
        return [
            _line(f"M{x - 46:g},{y:g} Q{x:g},{y + 14:g} {x + 46:g},{y:g}", _shade(cream, 0.12), 5)
        ]
    if sits == "peak":
        out = []
        for k, (rx, dy) in enumerate(((68, 0), (54, -24), (39, -46), (23, -66))):
            out.append(
                _path(
                    f"M{x - rx:g},{y + dy:g} Q{x - rx:g},{y + dy - 26:g} {x:g},{y + dy - 26:g} Q{x + rx:g},{y + dy - 26:g} {x + rx:g},{y + dy:g} Q{x:g},{y + dy + 24:g} {x - rx:g},{y + dy:g} Z",
                    _shade(cream, 0.03 * (k % 2)),
                    LW_DETAIL,
                    "",
                    edge,
                )
            )
        tip = f"M{x - 12:g},{y - 84:g} Q{x - 6:g},{y - 112:g} {x + 14:g},{y - 116:g} Q{x + 6:g},{y - 100:g} {x + 13:g},{y - 84:g} Z"
        return [*out, _path(tip, cream, LW_DETAIL, "", edge)]
    if sits == "clotted":
        out = []
        for k, (dx, dy, r) in enumerate(
            ((-42, -6, 26), (40, -8, 27), (-14, -24, 32), (24, -34, 24), (0, -2, 30))
        ):
            out.append(
                _path(
                    f"M{x + dx - r:g},{y + dy:g} Q{x + dx - r * 0.9:g},{y + dy - r:g} {x + dx - 2:g},{y + dy - r * 0.8:g} Q{x + dx + r:g},{y + dy - r * 0.9:g} {x + dx + r:g},{y + dy + 2:g} Q{x + dx:g},{y + dy + r * 0.8:g} {x + dx - r:g},{y + dy:g} Z",
                    _shade(cream, 0.05 * (k % 3)),
                    LW_DETAIL,
                    "",
                    edge,
                )
            )
        return out
    mound = f"M{x - 70:g},{y + 2:g} C{x - 62:g},{y - 40:g} {x - 24:g},{y - 34:g} {x - 12:g},{y - 58:g} C{x + 6:g},{y - 74:g} {x + 30:g},{y - 52:g} {x + 24:g},{y - 40:g} C{x + 52:g},{y - 38:g} {x + 66:g},{y - 20:g} {x + 70:g},{y + 2:g} Q{x:g},{y + 24:g} {x - 70:g},{y + 2:g} Z"
    fold = f"M{x - 44:g},{y - 10:g} Q{x - 4:g},{y - 6:g} {x + 24:g},{y - 40:g}"
    return [_path(mound, cream, LW_DETAIL, "", edge), _line(fold, _shade(cream, 0.14), 5)]  # fmt: skip


def cream_pot(paint: str, fill: Fill, label: str | None, flavor: str = "Double Cream",
              pack_size: str = "150ml") -> list[str]:  # fmt: skip
    """A lidded pot, taller by size, beside a glass dish of the cream."""
    cream, sits, garnish = LOOKS["cream_pot"][flavor]
    top, a = {"150ml": (166.0, 70.0), "300ml": (120.0, 80.0), "600ml": (72.0, 88.0)}[pack_size]
    cx, b = 128.0, a - 14
    t0, t1 = top + 30, BASE - 22
    body = f"M{cx - a:g},{top:g} L{cx - b:g},{BASE - 8:g} Q{cx:g},{BASE + 12:g} {cx + b:g},{BASE - 8:g} L{cx + a:g},{top:g} Z"
    x0, x1 = (a - 14 * (t - top) / (BASE - 8 - top) for t in (t0, t1))
    band = f"M{cx - x0:g},{t0:g} Q{cx:g},{t0 + 14:g} {cx + x0:g},{t0:g} L{cx + x1:g},{t1:g} Q{cx:g},{t1 + 14:g} {cx - x1:g},{t1:g} Z"
    dish, rim, rx = 290.0, 262.0, 86.0
    bowl = f"M{dish - rx:g},{rim:g} C{dish - rx + 8:g},{BASE - 20:g} {dish - 30:g},{BASE - 14:g} {dish - 26:g},{BASE - 8:g} L{dish - 40:g},{BASE:g} L{dish + 40:g},{BASE:g} L{dish + 26:g},{BASE - 8:g} C{dish + 30:g},{BASE - 14:g} {dish + rx - 8:g},{BASE - 20:g} {dish + rx:g},{rim:g} Z"
    return [
        _ground(206, 316),
        '<g class="bakery-chilled">',
        _path(body, "#fbf9f2", LW, ' class="pot"'),
        _path(band, paint, LW_DETAIL),
        _dark(f"M{cx + a * 0.55:g},{top:g} L{cx + a:g},{top:g} L{cx + b:g},{BASE - 8:g} L{cx + b * 0.55:g},{BASE:g} Z"),
        _path(f"M{cx - a - 4:g},{top - 14:g} L{cx + a + 4:g},{top - 14:g} L{cx + a + 4:g},{top:g} Q{cx:g},{top + 26:g} {cx - a - 4:g},{top:g} Z", _shade(fill.base, 0.12), LW, ' class="lid"'),
        _ellipse(cx, top - 14, a + 4, 18, _tint(fill.base, 0.3)),
        _gloss(f"M{cx - a + 14:g},{top + 24:g} L{cx - b + 10:g},{BASE - 30:g}", 6),
        *_panel(cx - b + 4, (t0 + t1) / 2 - 18, 2 * b - 8, 50, label or "Cream", 28),
        _path(bowl, "#e4eff3", LW, ' class="dish"'),
        _ellipse(dish, rim, rx, 24, "#f4f9fb"),
        f'<ellipse class="cream" cx="{dish:g}" cy="{rim + 2:g}" rx="{rx - 9:g}" ry="18" fill="{cream}" stroke="{_shade(cream, 0.3)}" stroke-width="{LW_DETAIL}"/>',
        *_dollop(dish, rim, cream, sits),
        *_garnish(garnish, dish + 50, rim - 8, 22),
        _dark(f"M{dish + 40:g},{rim + 22:g} L{dish + rx:g},{rim:g} Q{dish + rx - 8:g},{BASE - 26:g} {dish + 34:g},{BASE - 16:g} Z"),
        _gloss(f"M{dish - rx + 14:g},{rim + 26:g} Q{dish - 60:g},{BASE - 36:g} {dish - 44:g},{BASE - 28:g}", 5),
        "</g>",
    ]  # fmt: skip


# -- pastries --------------------------------------------------------------------------------------


def _pastry(x: float, y: float, r: float, form: str, crust: str, filling: str) -> str:
    """One pastry, ``r`` in half width."""
    edge, dark, light = _shade(crust, 0.5), _shade(crust, 0.22), _tint(crust, 0.35)
    shine = _gloss(
        f"M{x - r * 0.5:g},{y - r * 0.3:g} Q{x - r * 0.2:g},{y - r * 0.6:g} {x + r * 0.15:g},{y - r * 0.6:g}",
        r * 0.09,
    )
    if form == "croissant":
        body = f"M{x - r:g},{y + r * 0.6:g} C{x - r * 1.05:g},{y - r * 1.15:g} {x + r * 1.05:g},{y - r * 1.15:g} {x + r:g},{y + r * 0.6:g} C{x + r * 0.55:g},{y + r * 0.1:g} {x - r * 0.55:g},{y + r * 0.1:g} {x - r:g},{y + r * 0.6:g} Z"
        parts = [_path(body, crust, LW_DETAIL, "", edge)]
        for k in (-0.62, -0.32, 0.0, 0.32, 0.62):  # the rolled layers
            high = y - r * (0.72 - 0.75 * k * k)
            low = y + r * (0.24 + 0.3 * k * k)
            parts.append(
                _line(
                    f"M{x + r * k * 0.9:g},{high + 4:g} Q{x + r * (k + 0.16):g},{(high + low) / 2:g} {x + r * k:g},{low - 4:g}",
                    dark,
                    r * 0.07,
                )
            )
        if filling == "#4a2414":  # chocolate piped over it
            zig = " L".join(
                f"{x + r * (-0.6 + 0.15 * k):g},{y - r * (0.42 if k % 2 else 0.02):g}"
                for k in range(9)
            )
            parts.append(_line(f"M{zig}", filling, r * 0.08))
        elif filling:
            parts += [
                _dot(px, py, r * 0.12, r * 0.06, filling, t)
                for px, py, t in _scatter(
                    f"flake:{x:g}:{y:g}", x, y - r * 0.24, r * 0.62, r * 0.28, 14
                )
            ]
        return _item([*parts, shine])
    if form == "swirl":
        parts = [_oval(x, y, r * 0.96, r * 0.9, crust)]
        spiral = " L".join(
            f"{x + r * 0.8 * t * math.cos(15 * t):.1f},{y + r * 0.75 * t * math.sin(15 * t):.1f}"
            for t in (k / 60 for k in range(3, 61))
        )
        parts += [
            _line(f"M{spiral}", _shade(crust, 0.3), r * 0.13),
            _line(f"M{spiral}", filling if filling == "#8a4420" else light, r * 0.07),
        ]
        if filling != "#8a4420":
            parts += [
                _dot(px, py, r * 0.1, r * 0.075, filling, t)
                for px, py, t in _scatter(f"raisin:{x:g}:{y:g}", x, y, r * 0.75, r * 0.7, 11)
            ]
        return _item([*parts, shine])
    if form == "plait":
        parts = [
            _path(
                f"M{x - r:g},{y:g} Q{x - r * 0.9:g},{y - r * 0.62:g} {x:g},{y - r * 0.64:g} Q{x + r * 0.9:g},{y - r * 0.62:g} {x + r:g},{y:g} Q{x + r * 0.9:g},{y + r * 0.62:g} {x:g},{y + r * 0.64:g} Q{x - r * 0.9:g},{y + r * 0.62:g} {x - r:g},{y:g} Z",
                crust,
                LW_DETAIL,
                "",
                edge,
            )
        ]
        for k in range(-3, 4):
            px = x + r * 0.25 * k
            parts.append(
                _line(
                    f"M{px - r * 0.14:g},{y - r * 0.5:g} L{px + r * 0.1:g},{y:g} L{px - r * 0.14:g},{y + r * 0.5:g}",
                    dark,
                    r * 0.07,
                )
            )
        parts += [
            _dot(x + r * k, y + r * 0.08 * (-1) ** n, r * 0.16, r * 0.1, filling, 20)
            for n, k in enumerate((-0.6, -0.2, 0.2, 0.6))
        ]
        return _item([*parts, shine])
    if form == "turnover":
        parts = [
            _path(
                f"M{x - r:g},{y + r * 0.6:g} Q{x - r * 0.7:g},{y - r * 0.85:g} {x:g},{y - r * 0.85:g} Q{x + r * 0.7:g},{y - r * 0.85:g} {x + r:g},{y + r * 0.6:g} Q{x:g},{y + r * 0.78:g} {x - r:g},{y + r * 0.6:g} Z",
                crust,
                LW_DETAIL,
                "",
                edge,
            )
        ]
        parts += [
            _line(
                f"M{x + r * k:g},{y + r * 0.44:g} L{x + r * k * 1.04:g},{y + r * 0.62:g}",
                dark,
                r * 0.06,
            )
            for k in (-0.8, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.8)
        ]
        parts += [
            _path(
                f"M{x + r * k - r * 0.16:g},{y + r * 0.12:g} Q{x + r * k:g},{y - r * 0.36:g} {x + r * k + r * 0.12:g},{y - r * 0.4:g} Q{x + r * k + r * 0.06:g},{y - r * 0.08:g} {x + r * k - r * 0.16:g},{y + r * 0.12:g} Z",
                filling,
                1.5,
                "",
                edge,
            )
            for k in (-0.34, 0.02, 0.38)
        ]
        return _item([*parts, shine])
    s = r * 0.92  # a danish: a square with its corners folded in, the filling in the middle
    parts = [
        _path(
            f"M{x - s:g},{y - s * 0.8:g} Q{x:g},{y - s * 1.02:g} {x + s:g},{y - s * 0.8:g} Q{x + s * 1.08:g},{y:g} {x + s:g},{y + s * 0.8:g} Q{x:g},{y + s * 1.02:g} {x - s:g},{y + s * 0.8:g} Q{x - s * 1.08:g},{y:g} {x - s:g},{y - s * 0.8:g} Z",
            crust,
            LW_DETAIL,
            "",
            edge,
        )
    ]
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        parts.append(
            _path(
                f"M{x + sx * s * 0.92:g},{y + sy * s * 0.18:g} L{x + sx * s * 0.42:g},{y + sy * s * 0.4:g} L{x + sx * s * 0.2:g},{y + sy * s * 0.84:g} Q{x + sx * s * 0.6:g},{y + sy * s * 0.62:g} {x + sx * s * 0.92:g},{y + sy * s * 0.18:g} Z",
                light,
                1.5,
                "",
                dark,
            )
        )
    parts += [
        _oval(x, y, s * 0.5, s * 0.44, filling),
        _gloss(
            f"M{x - s * 0.28:g},{y - s * 0.1:g} Q{x - s * 0.18:g},{y - s * 0.28:g} {x + s * 0.06:g},{y - s * 0.28:g}",
            r * 0.08,
        ),
    ]
    return _item(parts)


def pastry_tray(paint: str, fill: Fill, label: str | None, flavor: str = "Butter Croissants",
                pack_size: str = "2 pack") -> list[str]:  # fmt: skip
    """Pastries on a pale card tray behind a printed front."""
    look = LOOKS["pastry_tray"][flavor]
    return [
        _ground(200, 316),
        '<g class="bakery-chilled">',
        _path(f"M54,46 L346,46 L360,64 L360,{BASE:g} L40,{BASE:g} L40,64 Z", _shade(fill.base, 0.2), LW, ' class="tray"'),
        _path("M54,58 L346,58 L346,276 L54,276 Z", _tint(fill.base, 0.86), LW_DETAIL),
        *(_pastry(x, y, r, *look) for x, y, r in _cells(_units(pack_size))),
        *_front(paint, label or "Pastries"),
        _gloss("M84,72 L64,128", 7),
        "</g>",
    ]  # fmt: skip


# -- bagels ----------------------------------------------------------------------------------------


def _bagel(x: float, y: float, r: float, crumb: str, topping: str, form: str) -> str:
    edge = _shade(crumb, 0.5)
    parts = [
        _oval(x, y, r, r * 0.92, crumb),
        f'<ellipse cx="{x:g}" cy="{y - r * 0.06:g}" rx="{r * 0.68:g}" ry="{r * 0.6:g}" fill="none" stroke="{_tint(crumb, 0.3)}" stroke-width="{r * 0.2:g}" stroke-opacity=".6"/>',
        _dark(
            f"M{x + r * 0.5:g},{y - r * 0.72:g} Q{x + r * 1.2:g},{y:g} {x + r * 0.4:g},{y + r * 0.8:g} Q{x + r * 0.84:g},{y:g} {x + r * 0.5:g},{y - r * 0.72:g} Z"
        ),
        f'<ellipse cx="{x:g}" cy="{y:g}" rx="{r * 0.24:g}" ry="{r * 0.2:g}" fill="{_shade(crumb, 0.55)}" stroke="{edge}" stroke-width="{LW_DETAIL}"/>',
    ]
    sizes = {"seed": (34, 0.06, 0.035), "lump": (12, 0.1, 0.08), "shred": (16, 0.16, 0.03)}
    if topping:
        count, rx, ry = sizes[form]
        parts += [
            _dot(px, py, r * rx, r * ry, topping, t)
            for px, py, t in _scatter(f"bagel:{x:g}:{y:g}", x, y, r * 0.86, r * 0.78, count, 0.45)
        ]
    parts.append(
        _gloss(
            f"M{x - r * 0.7:g},{y - r * 0.2:g} Q{x - r * 0.55:g},{y - r * 0.62:g} {x - r * 0.1:g},{y - r * 0.7:g}",
            r * 0.08,
        )
    )
    return _item(parts)


def bagel_bag(paint: str, fill: Fill, label: str | None, flavor: str = "Plain Bagels",
              pack_size: str = "4 pack") -> list[str]:  # fmt: skip
    """Bagels in a clear bag, its gathered neck held by a clip."""
    look = LOOKS["bagel_bag"][flavor]
    bag = f"M178,44 Q120,58 52,62 Q34,64 36,90 L40,{BASE:g} L360,{BASE:g} L364,90 Q366,64 348,62 Q280,58 222,44 Z"
    return [
        _ground(200, 320),
        '<g class="bakery-chilled">',
        _path("M178,46 L158,14 Q200,26 242,14 L222,46 Z", "#e6eef2", LW),
        _path(bag, "#eef4f6", LW, ' class="bag"'),
        *(_bagel(x, y + 4, r, *look) for x, y, r in _cells(_units(pack_size))),
        _path("M172,36 L228,36 L228,52 L172,52 Z", _shade(fill.base, 0.15), LW_DETAIL, ' class="clip"'),
        *_front(paint, label or "Bagels"),
        _gloss("M58,84 Q50,150 56,250", 7),
        _gloss("M336,84 Q344,120 342,160", 5),
        "</g>",
    ]  # fmt: skip


# -- flatbreads ------------------------------------------------------------------------------------


def _flat(form: str, x: float, y: float, bread: str) -> str:
    """One bread lying flat, seen from a little above, by its form's own outline."""
    edge = _shade(bread, 0.45)
    if form == "naan":  # a teardrop
        d = f"M{x - 150:g},{y + 6:g} C{x - 150:g},{y - 62:g} {x - 20:g},{y - 74:g} {x + 60:g},{y - 50:g} C{x + 120:g},{y - 34:g} {x + 152:g},{y - 14:g} {x + 152:g},{y:g} C{x + 146:g},{y + 22:g} {x + 60:g},{y + 62:g} {x - 20:g},{y + 64:g} C{x - 110:g},{y + 66:g} {x - 150:g},{y + 44:g} {x - 150:g},{y + 6:g} Z"
        return _path(d, bread, LW_DETAIL, "", edge)
    if form == "slab":  # a rough rectangle
        d = f"M{x - 128:g},{y - 52:g} Q{x:g},{y - 64:g} {x + 126:g},{y - 52:g} Q{x + 146:g},{y - 48:g} {x + 150:g},{y - 6:g} Q{x + 154:g},{y + 46:g} {x + 132:g},{y + 52:g} Q{x:g},{y + 64:g} {x - 134:g},{y + 52:g} Q{x - 154:g},{y + 44:g} {x - 150:g},{y:g} Q{x - 148:g},{y - 48:g} {x - 128:g},{y - 52:g} Z"
        return _path(d, bread, LW_DETAIL, "", edge)
    return _oval(x, y, *((152, 66) if form == "round" else (140, 52)), bread)


def flatbread_pack(paint: str, fill: Fill, label: str | None, flavor: str = "Plain Naan Breads",
                   pack_size: str = "2 pack") -> list[str]:  # fmt: skip
    """A stack of breads, one above the other, standing in a printed paper sleeve."""
    form, bread, flecks = LOOKS["flatbread_pack"][flavor]
    count = _units(pack_size)
    step = {2: 30.0, 4: 21.0, 6: 17.0}[count]
    low = 256.0
    out = [_ground(200, 316), '<g class="bakery-chilled">']
    for k in range(count):
        out.append(
            _item([_flat(form, 200 + 5 * (-1) ** k, low - step * k, _shade(bread, 0.05 * (k % 2)))])
        )
    x, y = 200 + 5 * (-1) ** (count - 1), low - step * (count - 1)
    for px, py, t in _scatter(f"char:{form}", x, y, 112, 38, 13):  # where the oven browned it
        out.append(
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="13" ry="6" fill="{_shade(bread, 0.38)}" fill-opacity=".6" transform="rotate({t / 3:.0f} {px:.1f} {py:.1f})"/>'
        )
    if flecks:
        for k, (px, py, t) in enumerate(_scatter(f"fleck:{flavor}", x, y, 122, 40, 46)):
            out.append(_dot(px, py, 5.5, 2.6, flecks[k % len(flecks)], t))
    return [
        *out,
        _gloss(f"M{x - 104:g},{y - 18:g} Q{x - 70:g},{y - 42:g} {x - 10:g},{y - 46:g}", 6),
        *_front(paint, label or "Flatbreads"),
        "</g>",
    ]  # fmt: skip


# -- prepared salads -------------------------------------------------------------------------------


def _piece(form: str, x: float, y: float, turn: float, color: str) -> str:
    """One piece of a salad."""
    edge = _shade(color, 0.35)
    if form == "chunk":
        d = f"M{x - 13:.1f},{y - 8:.1f} L{x + 3:.1f},{y - 13:.1f} L{x + 14:.1f},{y - 5:.1f} L{x + 12:.1f},{y + 9:.1f} L{x - 4:.1f},{y + 13:.1f} L{x - 14:.1f},{y + 5:.1f} Z"
    elif form == "leaf":
        d = f"M{x - 20:.1f},{y:.1f} Q{x - 6:.1f},{y - 15:.1f} {x + 20:.1f},{y:.1f} Q{x - 4:.1f},{y + 14:.1f} {x - 20:.1f},{y:.1f} Z M{x - 14:.1f},{y:.1f} L{x + 14:.1f},{y:.1f}"
    elif form == "shred":
        d = f"M{x - 24:.1f},{y:.1f} Q{x:.1f},{y - 13:.1f} {x + 24:.1f},{y + 2:.1f} L{x + 23:.1f},{y + 7:.1f} Q{x:.1f},{y - 6:.1f} {x - 23:.1f},{y + 5:.1f} Z"
    elif form == "tube":
        d = f"M{x - 18:.1f},{y - 7:.1f} L{x + 12:.1f},{y - 7:.1f} L{x + 18:.1f},{y + 7:.1f} L{x - 12:.1f},{y + 7:.1f} Z M{x - 10:.1f},{y - 2:.1f} L{x + 10:.1f},{y - 2:.1f}"
    elif form == "bean":
        d = f"M{x - 15:.1f},{y:.1f} C{x - 15:.1f},{y - 13:.1f} {x + 15:.1f},{y - 13:.1f} {x + 15:.1f},{y:.1f} C{x + 13:.1f},{y + 10:.1f} {x + 5:.1f},{y + 4:.1f} {x:.1f},{y + 4:.1f} C{x - 5:.1f},{y + 4:.1f} {x - 13:.1f},{y + 10:.1f} {x - 15:.1f},{y:.1f} Z"
    else:  # round: a disc, a grain, or an olive ring with its hole
        r = {"disc": 15.0, "grain": 6.0, "ring": 11.0}[form]
        hole = [_dot(x, y, r * 0.4, r * 0.34, _tint(color, 0.7))] if form == "ring" else []
        return "".join([_dot(x, y, r, r * 0.8, color, turn), *hole])
    return f'<path d="{d}" fill="{color}" stroke="{edge}" stroke-width="1.5" stroke-linejoin="round" transform="rotate({turn:.0f} {x:.1f} {y:.1f})"/>'


def salad_bowl(paint: str, fill: Fill, label: str | None, flavor: str = "Potato Salad",
               pack_size: str = "200g") -> list[str]:  # fmt: skip
    """A clear bowl heaped with the salad, deeper by size, a printed band around it."""
    pieces = LOOKS["salad_bowl"][flavor]
    rim, a = {"200g": (214.0, 138.0), "400g": (184.0, 152.0), "600g": (154.0, 164.0)}[pack_size]
    b = a - 34
    bowl = f"M{200 - a:g},{rim:g} C{200 - a + 6:g},{BASE - 40:g} {200 - b:g},{BASE:g} {200 - b + 14:g},{BASE:g} L{200 + b - 14:g},{BASE:g} C{200 + b:g},{BASE:g} {200 + a - 6:g},{BASE - 40:g} {200 + a:g},{rim:g} Z"
    bed = pieces[0][1]
    out = [
        _ground(200, 2 * b),
        '<g class="bakery-chilled">',
        _path(bowl, _tint(bed, 0.35), LW, ' class="bowl"'),
        _path(f"M{200 - a + 10:g},{rim + 4:g} C{200 - a * 0.7:g},{rim - 92:g} {200 + a * 0.7:g},{rim - 92:g} {200 + a - 10:g},{rim + 4:g} Q200,{rim + 52:g} {200 - a + 10:g},{rim + 4:g} Z", _shade(bed, 0.12), LW_DETAIL),
    ]  # fmt: skip
    heap = _scatter(f"salad:{flavor}", 200, rim - 20, a * 0.8, 42, 110)
    grains = _scatter(f"grain:{flavor}", 200, rim - 20, a * 0.84, 46, 260)
    small = [c for c in pieces if c[0] == "grain"]
    large = [c for c in pieces if c[0] != "grain"]
    if small:
        out += [
            _piece(*(small[k % len(small)][0], x, y, t, small[k % len(small)][1]))
            for k, (x, y, t) in enumerate(sorted(grains, key=lambda p: p[1]))
        ]
        heap = heap[:26]
    for k, (x, y, t) in enumerate(sorted(heap, key=lambda p: p[1])):
        form, color = large[k % len(large)]
        out.append(_piece(form, x, y, t, color))
    y0, y1 = rim + 50, BASE - 14
    x0, x1 = a - 12, b + 4
    return [
        *out,
        _path(f"M{200 - x0:g},{y0:g} Q200,{y0 + 22:g} {200 + x0:g},{y0:g} Q{200 + x0 - 4:g},{(y0 + y1) / 2 + 8:g} {200 + x1:g},{y1:g} Q200,{y1 + 10:g} {200 - x1:g},{y1:g} Q{200 - x0 + 4:g},{(y0 + y1) / 2 + 8:g} {200 - x0:g},{y0:g} Z", paint, LW_DETAIL, ' class="band"'),
        *_panel(122, (y0 + y1) / 2 - 16, 156, 46, label or "Salad", 30),
        _dark(f"M{200 + a * 0.62:g},{rim + 34:g} L{200 + a:g},{rim:g} C{200 + a - 6:g},{BASE - 40:g} {200 + b:g},{BASE:g} {200 + b - 24:g},{BASE:g} Q{200 + b:g},{BASE - 60:g} {200 + a * 0.62:g},{rim + 34:g} Z"),
        _gloss(f"M{200 - a + 14:g},{rim + 22:g} Q{200 - a + 20:g},{BASE - 60:g} {200 - b + 2:g},{BASE - 30:g}", 6),
        "</g>",
    ]  # fmt: skip


# -- burgers ---------------------------------------------------------------------------------------


def _patty(x: float, y: float, r: float, meat: str, flecks: tuple[str, ...], seed: str) -> str:
    ry, thick = r * 0.8, r * 0.2
    side = f"M{x - r:g},{y:g} L{x - r:g},{y + thick:g} A{r:g},{ry:g} 0 0 0 {x + r:g},{y + thick:g} L{x + r:g},{y:g} Z"
    parts = [
        _path(side, _shade(meat, 0.28), LW_DETAIL, "", _shade(meat, 0.5)),
        _oval(x, y, r, ry, meat),
    ]
    for k, (px, py, t) in enumerate(_scatter(f"patty:{seed}", x, y, r * 0.84, ry * 0.82, 34)):
        parts.append(_dot(px, py, r * 0.085, r * 0.05, flecks[k % len(flecks)], t))
    parts += [
        _line(
            f"M{x + r * k - r * 0.2:g},{y - ry * 0.62:g} L{x + r * k + r * 0.2:g},{y + ry * 0.62:g}",
            _shade(meat, 0.4),
            r * 0.05,
        )
        for k in (-0.4, 0.0, 0.4)
    ]
    parts.append(
        _gloss(
            f"M{x - r * 0.72:g},{y - ry * 0.25:g} Q{x - r * 0.5:g},{y - ry * 0.7:g} {x - r * 0.1:g},{y - ry * 0.8:g}",
            r * 0.08,
        )
    )
    return _item(parts)


def burger_pack(paint: str, fill: Fill, label: str | None, flavor: str = "Beef Burgers",
                pack_size: str = "2 x 114g") -> list[str]:  # fmt: skip
    """Patties on a dark tray under film, a printed sleeve across its foot."""
    meat, flecks = LOOKS["burger_pack"][flavor]
    return [
        _ground(200, 316),
        '<g class="bakery-chilled">',
        _path(f"M64,44 L336,44 Q362,44 362,70 L360,{BASE:g} L40,{BASE:g} L38,70 Q38,44 64,44 Z", "#3a3f44", LW, ' class="tray"'),
        _path("M70,54 L330,54 Q350,54 350,74 L350,276 L50,276 L50,74 Q50,54 70,54 Z", "#5a6168", LW_DETAIL),
        *(_patty(x, y - 6, r, meat, flecks, f"{x:g}:{y:g}") for x, y, r in _cells(_units(pack_size))),
        *_front(paint, label or "Burgers"),
        _gloss("M92,62 L60,136", 6),
        _gloss("M344,70 L326,112", 5),
        "</g>",
    ]  # fmt: skip


#: The SKU fields each shape draws from, which ``grocery`` sets as its drawing params.
SKU_PARAMS = dict.fromkeys(LOOKS, ("flavor", "pack_size"))

register(
    {
        "egg_carton": egg_carton,
        "cream_pot": cream_pot,
        "pastry_tray": pastry_tray,
        "bagel_bag": bagel_bag,
        "flatbread_pack": flatbread_pack,
        "salad_bowl": salad_bowl,
        "burger_pack": burger_pack,
    }
)
