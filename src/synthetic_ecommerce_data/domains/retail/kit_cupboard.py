"""The cupboard packs (gen#1517), shaded and glossed as the chocolate and the colas are, each beside
or over the food it holds.

=================  ====================================================  ===================
shape              draws                                                 params
=================  ====================================================  ===================
syrup_bottle       a handled bottle, its syrup over a pancake stack      flavor, pack_size
noodle_pack        a windowed bag behind a bowl of its noodles           flavor, pack_size
sprinkle_jar       a clear jar beside a cupcake topped from it           flavor, pack_size
creamer_bottle     a sleeved bottle beside a coffee swirled with it      flavor, pack_size
barbecue_bottle    a broad-shouldered bottle beside ribs in its glaze    flavor, pack_size
pastry_roll        a sleeved roll, its sheet run out over the worktop    flavor, pack_size
olive_jar          a jar of olives in brine behind a dish of them        flavor, pack_size
filled_pasta_tray  the filled pasta in a tray under film                 flavor, pack_size
=================  ====================================================  ===================

:data:`LOOKS` holds what each flavor shows. Each size is drawn in its own proportions
(``pack_scale_families/cupboard.py``). The pastry and the pasta are in :mod:`kit_cupboard_chilled`.
"""

# ruff: noqa: E501 -- one SVG path reads better on one line than wrapped.

from __future__ import annotations

import math
import random

from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    Fill,
    _mix,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_cold_drinks import _garnish
from synthetic_ecommerce_data.domains.retail.kit_cupboard_chilled import CHILLED_LOOKS, label_panel
from synthetic_ecommerce_data.domains.retail.kit_lunch import BASE, _dark, _ellipse, _gloss, _ground

#: A shape -> a flavor -> what its picture shows.
#: syrup_bottle: (syrup, what lies on the stack); noodle_pack: (form, noodle, strand width);
#: sprinkle_jar: (piece form, its colors, icing); creamer_bottle: (cream, what lies at the cup);
#: barbecue_bottle: (sauce, what lies beside the ribs); olive_jar: (olive, stuffing, flecks).
LOOKS: dict[str, dict[str, tuple]] = {
    "syrup_bottle": {
        "Maple & Vanilla Syrup": ("#a8521a", "vanilla"),
        "Golden Pancake Syrup": ("#e0961e", "butter"),
        "Agave & Ginger Syrup": ("#d8b04a", "ginger"),
        "Date & Cinnamon Syrup": ("#6a3216", "stick"),
        "Chocolate Syrup": ("#44200f", "cocoa"),
        "Salted Caramel Syrup": ("#c4742a", "caramel"),
        "Hazelnut Coffee Syrup": ("#8a4e24", "hazelnut"),
        "Strawberry Dessert Syrup": ("#c81e3a", "strawberry"),
    },
    "noodle_pack": {
        "Medium Egg Noodles": ("nest", "#f0c860", 5.5),
        "Fine Egg Noodles": ("nest", "#f4d478", 3.2),
        "Flat Rice Noodles": ("stick", "#f2ecd8", 8.0),
        "Brown Rice Noodles": ("stick", "#c8a070", 5.0),
        "Udon Noodles": ("stick", "#f6eccc", 10.5),
        "Soba Noodles": ("stick", "#9a7a62", 4.0),
        "Ramen Noodles": ("block", "#f2cc6a", 4.5),
        "Glass Noodles": ("nest", "#dfe8e6", 2.6),
    },
    "sprinkle_jar": {
        "Rainbow Sprinkles": ("rod", ("#e8384a", "#f4b42a", "#3a9ae0", "#4ab04a", "#f07ab0"), "#fbe6ee"),
        "Chocolate Sprinkles": ("rod", ("#4a2614", "#6a3a20", "#3a1c0e"), "#f6ead6"),
        "Pastel Sugar Pearls": ("pearl", ("#f4b8d0", "#b8d8f0", "#f8ecb0", "#c8e8c8", "#d8c8f0"), "#f0e6fa"),
        "Sugar Stars": ("star", ("#f2c02e", "#f8d868", "#e0a01e"), "#fdf6e4"),
        "Sugar Hearts": ("heart", ("#d8243e", "#f0708a", "#f8b0be"), "#fdeef0"),
        "Sugar Snowflakes": ("flake", ("#ffffff", "#d4e8f8"), "#a8d0ec"),
        "Mini Marshmallows": ("mallow", ("#fdf6f4", "#f8c0d0"), "#7a4a30"),
        "White Chocolate Curls": ("curl", ("#faecc4", "#f0dca8"), "#8a5636"),
    },
    "creamer_bottle": {
        "Original Dairy Creamer": ("#fdf8ea", ("coffee bean",)),
        "Vanilla Creamer": ("#fbeec4", ("vanilla",)),
        "Caramel Creamer": ("#eec48a", ("caramel",)),
        "Hazelnut Creamer": ("#ecd2ac", ("hazelnut",)),
        "Mocha Creamer": ("#c89c78", ("cocoa", "coffee bean")),
        "Oat Creamer": ("#f0e0bc", ("oat",)),
        "Almond Creamer": ("#f6e6d0", ("almond",)),
        "Coconut Creamer": ("#fbfcfa", ("coconut",)),
    },
    "barbecue_bottle": {
        "Original Barbecue Sauce": ("#7a2012", "tomato"),
        "Hickory Smoked Barbecue Sauce": ("#4a160c", "garlic"),
        "Honey Barbecue Sauce": ("#a8480e", "honey"),
        "Hot Chipotle Barbecue Sauce": ("#96200a", "chilli"),
        "Maple Barbecue Sauce": ("#84380e", "maple"),
        "Apple & Molasses Barbecue Sauce": ("#5a1e10", "apple"),
        "Sweet Mustard Barbecue Sauce": ("#c88414", "mustard"),
        "Korean Style Barbecue Sauce": ("#64121a", "sesame"),
    },
    "olive_jar": {
        "Pitted Green Olives": ("#98a63a", "hole", ()),
        "Pitted Black Olives": ("#3a2c38", "hole", ()),
        "Kalamata Olives": ("#6a2e46", "", ()),
        "Pimento Stuffed Olives": ("#a2ac44", "#d8301e", ()),
        "Garlic Stuffed Olives": ("#9caa48", "#fbf4dc", ()),
        "Lemon & Herb Olives": ("#8c9c34", "", ("#f4d43a", "#3f7a34")),
        "Almond Stuffed Olives": ("#a4a84a", "#dcae74", ()),
        "Anchovy Stuffed Olives": ("#94a24a", "#a06a5c", ()),
    },
    **CHILLED_LOOKS,
}  # fmt: skip


def _spot(x: float, y: float, rx: float, ry: float, color: str, turn: float = 0.0) -> str:
    """One small round or seed, edged in a darker shade of itself."""
    return (
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{color}" '
        f'stroke="{_shade(color, 0.4)}" stroke-width="1.4" transform="rotate({turn:.0f} {x:.1f} {y:.1f})"/>'
    )


def _stroke(d: str, color: str, width: float) -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round"/>'


def _cord(d: str, color: str, width: float) -> str:
    """A strand of noodle or a strip: its color over a darker edge, lit along its top."""
    return (
        _stroke(d, _shade(color, 0.42), width + 2.2)
        + _stroke(d, color, width)
        + _stroke(d, _tint(color, 0.45), max(0.8, width * 0.28))
    )


def _points(seed: str, count: int) -> list[tuple[float, float, float]]:
    """``count`` spread points of a unit disc, each with a turn in degrees."""
    rng = random.Random(f"cupboard:{seed}")
    out = []
    for k in range(count):  # a sunflower's spacing, so that none lies over another's middle
        far, turn = math.sqrt((k + 0.5) / count), k * 2.39996
        jitter = rng.uniform(-0.06, 0.06)
        out.append(
            (far * math.cos(turn) + jitter, far * math.sin(turn) - jitter, rng.uniform(-80, 80))
        )
    return out


def _extra(name: str, x: float, y: float, r: float) -> list[str]:
    """One piece of what flavors the product: the drinks' garnish, or one of the cupboard's own."""
    if name == "butter":  # a melting pat
        return [
            _path(f"M{x - r:g},{y - r * 0.2:g} L{x:g},{y - r * 0.7:g} L{x + r:g},{y - r * 0.3:g} L{x + r:g},{y + r * 0.2:g} L{x:g},{y + r * 0.75:g} L{x - r:g},{y + r * 0.3:g} Z", "#f0cc4a", LW_DETAIL, "", "#a8842a"),
            _path(f"M{x - r:g},{y - r * 0.2:g} L{x:g},{y - r * 0.7:g} L{x + r:g},{y - r * 0.3:g} L{x:g},{y + r * 0.25:g} Z", "#fbe68a", 1.5, "", "#a8842a"),
        ]  # fmt: skip
    if name == "stick":  # two cinnamon quills
        return [
            _cord(
                f"M{x - r * 1.3:g},{y + dy + r * 0.3:g} L{x + r * 1.3:g},{y + dy - r * 0.3:g}",
                "#a85a2a",
                r * 0.5,
            )
            for dy in (r * 0.3, -r * 0.3)
        ]
    if name in ("hazelnut", "almond", "oat"):
        shell, wide, tall = {
            "hazelnut": ("#b8743a", 0.78, 0.8),
            "almond": ("#c07c42", 0.5, 0.9),
            "oat": ("#ecd6a4", 0.34, 0.78),
        }[name]
        out = []
        for dx, dy, t in ((-0.7, 0.25, -35), (0.65, 0.2, 40), (0, -0.35, 5)):
            px, py = x + dx * r, y + dy * r
            out.append(_spot(px, py, r * wide, r * tall, shell, t))
            out.append(
                f'<path d="M{px:.1f},{py - r * tall * 0.7:.1f} Q{px + r * 0.12:.1f},{py:.1f} {px:.1f},{py + r * tall * 0.7:.1f}" fill="none" stroke="{_shade(shell, 0.3)}" stroke-width="1.6" transform="rotate({t} {px:.1f} {py:.1f})"/>'
            )
        return out
    if name == "coconut":  # half a shell
        return [
            _ellipse(x, y, r * 1.15, r * 0.95, "#6a4426", LW_DETAIL),
            _ellipse(x, y - r * 0.08, r * 0.98, r * 0.78, "#fdfdf8", 1.5),
            _ellipse(x, y - r * 0.02, r * 0.66, r * 0.48, "#dfe4de", 1.2),
        ]
    if name == "garlic":
        d = f"M{x:g},{y - r * 1.1:g} Q{x + r * 0.1:g},{y - r * 0.5:g} {x + r * 0.8:g},{y - r * 0.1:g} Q{x + r * 1.1:g},{y + r * 0.8:g} {x:g},{y + r * 0.85:g} Q{x - r * 1.1:g},{y + r * 0.8:g} {x - r * 0.8:g},{y - r * 0.1:g} Q{x - r * 0.1:g},{y - r * 0.5:g} {x:g},{y - r * 1.1:g} Z"
        ribs = f"M{x:g},{y - r * 0.6:g} Q{x - r * 0.55:g},{y:g} {x - r * 0.25:g},{y + r * 0.75:g} M{x:g},{y - r * 0.6:g} Q{x + r * 0.55:g},{y:g} {x + r * 0.25:g},{y + r * 0.75:g}"
        return [_path(d, "#f6f0e4", LW_DETAIL, "", "#9a8a78"), _stroke(ribs, "#c8b8a4", 2)]
    if name == "chilli":
        d = f"M{x - r * 1.2:g},{y - r * 0.5:g} Q{x - r * 0.2:g},{y - r * 1.0:g} {x + r * 0.4:g},{y:g} Q{x + r * 0.8:g},{y + r * 0.7:g} {x + r * 1.5:g},{y + r * 0.8:g} Q{x + r * 0.2:g},{y + r * 1.3:g} {x - r * 0.4:g},{y + r * 0.5:g} Q{x - r * 0.9:g},{y:g} {x - r * 1.2:g},{y - r * 0.5:g} Z"
        return [
            _path(d, "#c8200e", LW_DETAIL, "", "#6a0e06"),
            _cord(f"M{x - r * 1.1:g},{y - r * 0.6:g} L{x - r * 1.5:g},{y - r * 1.1:g}", "#4a8a34", 5),
            _gloss(f"M{x - r * 0.6:g},{y - r * 0.4:g} Q{x:g},{y - r * 0.2:g} {x + r * 0.3:g},{y + r * 0.3:g}", 3),
        ]  # fmt: skip
    if name == "maple":  # a maple leaf
        tips = ((0, -1.2), (0.25, -0.6), (0.75, -0.8), (0.65, -0.3), (1.2, -0.1), (0.7, 0.2),
                (0.75, 0.6), (0.15, 0.45), (0, 1.1), (-0.15, 0.45), (-0.75, 0.6), (-0.7, 0.2),
                (-1.2, -0.1), (-0.65, -0.3), (-0.75, -0.8), (-0.25, -0.6))  # fmt: skip
        d = "M" + " L".join(f"{x + a * r:.1f},{y + b * r:.1f}" for a, b in tips) + " Z"
        return [
            _path(d, "#d86a1e", LW_DETAIL, "", "#8a3a0e"),
            _stroke(f"M{x:g},{y + r * 0.9:g} L{x:g},{y - r * 0.6:g} M{x - r * 0.7:g},{y - r * 0.1:g} L{x:g},{y + r * 0.35:g} L{x + r * 0.7:g},{y - r * 0.1:g}", "#8a3a0e", 1.8),
        ]  # fmt: skip
    if name == "honey":  # a piece of comb
        out = []
        for dx, dy in ((-0.62, -0.36), (0.62, -0.36), (0, 0.0), (-0.62, 0.36), (0.62, 0.36)):
            cell = "M" + " L".join(
                f"{x + r * (dx + 0.42 * math.cos(k * math.pi / 3)):.1f},{y + r * (dy * 1.05 + 0.42 * math.sin(k * math.pi / 3)):.1f}"
                for k in range(6)
            )
            out.append(_path(cell + " Z", "#f2b02a", LW_DETAIL, "", "#a8660e"))
        return out
    if name in ("mustard", "sesame"):
        seed = {"mustard": "#e0b02a", "sesame": "#f8ecc8"}[name]
        flat = 0.13 if name == "mustard" else 0.08
        return [
            _spot(x + r * 1.1 * a, y + r * 0.6 * b, r * 0.14, r * flat, seed, t)
            for a, b, t in _points(name, 24)
        ]
    if name == "tomato":
        return [
            _ellipse(x, y, r, r * 0.9, "#d8301e", LW_DETAIL),
            _path(f"M{x:g},{y - r * 0.6:g} L{x - r * 0.6:g},{y - r * 0.85:g} L{x - r * 0.15:g},{y - r * 0.95:g} L{x:g},{y - r * 1.35:g} L{x + r * 0.15:g},{y - r * 0.95:g} L{x + r * 0.6:g},{y - r * 0.85:g} Z", "#3f8a34", 1.5, "", "#24561e"),
            _gloss(f"M{x - r * 0.6:g},{y - r * 0.1:g} Q{x - r * 0.5:g},{y - r * 0.4:g} {x - r * 0.3:g},{y - r * 0.5:g}", 3),
        ]  # fmt: skip
    return _garnish(name, x, y, r)


def _bottle(cx: float, top: float, outline: tuple[tuple[float, float], ...], half: float) -> str:
    """A round container's outline from (share of the height, share of the half width) points."""
    high = BASE - top
    right = [(cx + half * w, top + high * t) for t, w in outline]
    left = [(cx - half * w, top + high * t) for t, w in reversed(outline)]
    return _smooth(right, "M") + " " + _smooth(left, "L") + " Z"


def _smooth(points: list[tuple[float, float]], start: str) -> str:
    """The points joined by curves that leave and enter each one upright."""
    (x0, y0), *rest = points
    out = [f"{start}{x0:.1f},{y0:.1f}"]
    for x1, y1 in rest:
        mid = (y0 + y1) / 2
        out.append(f"C{x0:.1f},{mid:.1f} {x1:.1f},{mid:.1f} {x1:.1f},{y1:.1f}")
        x0, y0 = x1, y1
    return " ".join(out)


def _side(cx: float, half: float, top: float, low: float) -> str:
    """The shade down a container's right wall between two heights, inside its straight part."""
    return _dark(
        f"M{cx + half * 0.5:g},{top:g} L{cx + half - 2:g},{top:g} L{cx + half - 2:g},{low:g} "
        f"L{cx + half * 0.5:g},{low:g} Q{cx + half * 0.74:g},{(top + low) / 2:g} {cx + half * 0.5:g},{top:g} Z"
    )


def _wrap(cx: float, half: float, top: float, low: float, paint: str) -> str:
    """A printed band round a container, sagging toward the viewer."""
    return _path(
        f"M{cx - half:g},{top:g} Q{cx:g},{top + 12:g} {cx + half:g},{top:g} L{cx + half:g},{low:g} "
        f"Q{cx:g},{low + 12:g} {cx - half:g},{low:g} Z",
        paint,
        LW_DETAIL,
    )


def _label(cx: float, half: float, top: float, low: float, paint: str, word: str) -> list[str]:
    """The printed band with its white panel; the panel spans the band but for a margin."""
    return [
        _wrap(cx, half, top, low, paint),
        *label_panel(cx - half + 4, top + 14, 2 * half - 8, low - top - 18, word, 27),
    ]


# -- syrup -----------------------------------------------------------------------------------------


def syrup_bottle(paint: str, fill: Fill, label: str | None, flavor: str = "Golden Pancake Syrup",
                 pack_size: str = "250ml") -> list[str]:  # fmt: skip
    """A glass bottle with a loop handle, taller by size, and pancakes under its syrup."""
    syrup, extra = LOOKS["syrup_bottle"][flavor]
    top, a = {"250ml": (104.0, 73.0), "500ml": (78.0, 78.0), "750ml": (52.0, 83.0)}[pack_size]
    cx, high = 117.0, BASE - top
    body = _bottle(cx, top, ((0, 0.3), (0.16, 0.32), (0.36, 1), (0.94, 1), (1, 0.9)), a)
    neck = top + high * 0.1
    loop = f"M{cx - a * 0.3:g},{neck:g} C{cx - a * 1.1:g},{neck - 6:g} {cx - a * 1.1:g},{top + high * 0.34:g} {cx - a * 0.74:g},{top + high * 0.28:g}"
    plate, rx = 288.0, 90.0
    out = [
        _ground(204, 324),
        '<g class="cupboard">',
        _stroke(loop, _shade(syrup, 0.55), 17),
        _stroke(loop, _tint(syrup, 0.25), 11),
        _path(body, syrup, LW, ' class="bottle"'),
        _stroke(f"M{cx - a * 0.24:g},{top + 8:g} L{cx + a * 0.24:g},{top + 8:g}", _tint(syrup, 0.3), 5),
        *_label(cx, a, top + high * 0.44, BASE - 26, paint, label or "Syrup"),
        _side(cx, a, top + high * 0.36, BASE - 10),
        _path(f"M{cx - a * 0.38:g},{top - 24:g} L{cx + a * 0.38:g},{top - 24:g} L{cx + a * 0.4:g},{top + 6:g} L{cx - a * 0.4:g},{top + 6:g} Z", _shade(fill.base, 0.2), LW, ' class="cap"'),
        _stroke(f"M{cx - a * 0.14:g},{top - 18:g} L{cx - a * 0.14:g},{top} M{cx + a * 0.1:g},{top - 18:g} L{cx + a * 0.1:g},{top}", _shade(fill.base, 0.4), 2.5),
        _gloss(f"M{cx - a * 0.72:g},{top + high * 0.37:g} Q{cx - a * 0.5:g},{top + high * 0.27:g} {cx - a * 0.2:g},{top + high * 0.2:g}", 6),
        _ellipse(plate, BASE - 16, rx, 18, "#eef1f2"),
        _ellipse(plate, BASE - 20, rx - 14, 12, "#ffffff", 1.5),
    ]  # fmt: skip
    deep, cake = 25.0, "#dfa456"
    for k in range(6):
        y, w = BASE - 24 - deep * k, 77 - 2 * (k % 2)
        x = plate + (3, -3, 2, -2, 2, 0)[k]
        side = f"M{x - w:g},{y - deep:g} L{x - w:g},{y - 8:g} Q{x:g},{y + 20:g} {x + w:g},{y - 8:g} L{x + w:g},{y - deep:g} Z"
        out.append(_path(side, "#f4d694", LW_DETAIL, "", "#9a6428"))
        out.append(
            f'<ellipse cx="{x:g}" cy="{y - deep:g}" rx="{w:g}" ry="21" fill="{cake}" stroke="#9a6428" stroke-width="{LW_DETAIL}"/>'
        )
    up = BASE - 24 - deep * 6
    pour = (
        f"M{plate - 60:g},{up:g} Q{plate - 54:g},{up - 17:g} {plate:g},{up - 16:g} Q{plate + 56:g},{up - 16:g} {plate + 60:g},{up:g} "
        f"Q{plate + 70:g},{up + 10:g} {plate + 66:g},{up + 62:g} Q{plate + 58:g},{up + 74:g} {plate + 58:g},{up + 60:g} L{plate + 54:g},{up + 20:g} "
        f"Q{plate + 30:g},{up + 24:g} {plate + 24:g},{up + 92:g} Q{plate + 14:g},{up + 104:g} {plate + 6:g},{up + 90:g} L{plate + 2:g},{up + 28:g} "
        f"Q{plate - 24:g},{up + 24:g} {plate - 28:g},{up + 56:g} Q{plate - 38:g},{up + 68:g} {plate - 46:g},{up + 54:g} Q{plate - 48:g},{up + 20:g} {plate - 60:g},{up:g} Z"
    )
    return [
        *out,
        _path(pour, syrup, LW_DETAIL, ' class="poured"', _shade(syrup, 0.4)),
        _gloss(f"M{plate - 48:g},{up + 2:g} Q{plate - 30:g},{up - 9:g} {plate - 4:g},{up - 9:g}", 5),
        _gloss(f"M{plate + 14:g},{up + 40:g} L{plate + 15:g},{up + 80:g}", 4),
        *_extra(extra, plate + 20, up - 14, 21),
        _dark(f"M{plate + 52:g},{BASE - 30:g} L{plate + 76:g},{BASE - 38:g} L{plate + 76:g},{up + 4:g} L{plate + 66:g},{up + 14:g} Z"),
        "</g>",
    ]  # fmt: skip


# -- noodles ---------------------------------------------------------------------------------------


def _nest(x: float, y: float, rx: float, ry: float, color: str, width: float, seed: str) -> list[str]:  # fmt: skip
    """A coil of dried or cooked noodles: loop on loop round its middle."""
    rng = random.Random(f"nest:{seed}")
    out = [_ellipse(x, y, rx, ry, _shade(color, 0.3), LW_DETAIL)]
    for k in range(max(7, int(64 / (width + 1)))):
        s = 0.93 - 0.72 * ((k * 0.618) % 1)
        ox, oy = rng.uniform(-0.06, 0.06) * rx, rng.uniform(-0.06, 0.06) * ry
        a, b = rx * s * rng.uniform(0.92, 1.0), ry * s * rng.uniform(0.86, 1.0)
        cx, cy = x + ox, y + oy
        ring = f"M{cx - a:.1f},{cy:.1f} C{cx - a:.1f},{cy - b * 1.33:.1f} {cx + a:.1f},{cy - b * 1.33:.1f} {cx + a:.1f},{cy:.1f} C{cx + a:.1f},{cy + b * 1.33:.1f} {cx - a:.1f},{cy + b * 1.33:.1f} {cx - a:.1f},{cy:.1f}"
        out.append(_cord(ring, _shade(color, 0.05 * (k % 3)), width))
    return out


def _bundle(x: float, y: float, w: float, h: float, color: str, width: float) -> list[str]:
    """Straight dried noodles standing side by side, held by a paper band."""
    count = int(w / (width + 2.4))
    step = w / count
    x0 = x - step * (count - 1) / 2
    out = [
        _cord(
            f"M{x0 + step * k:.1f},{y - h / 2 + 5 * (k * 7 % 3):.1f} L{x0 + step * k:.1f},{y + h / 2 - 4 * (k * 5 % 3):.1f}",
            _shade(color, 0.06 * (k % 3)),
            width,
        )
        for k in range(count)
    ]
    band = f"M{x - w / 2 - 2:g},{y - 9:g} L{x + w / 2 + 2:g},{y - 9:g} L{x + w / 2 + 2:g},{y + 9:g} L{x - w / 2 - 2:g},{y + 9:g} Z"
    return [*out, _path(band, "#fbf6ea", LW_DETAIL, "", "#8a7a62")]


def _block(x: float, y: float, w: float, h: float, color: str, width: float) -> list[str]:
    """A pressed square of wavy noodles."""
    d = f"M{x - w / 2:g},{y - h / 2 + 8:g} Q{x - w / 2:g},{y - h / 2:g} {x - w / 2 + 8:g},{y - h / 2:g} L{x + w / 2 - 8:g},{y - h / 2:g} Q{x + w / 2:g},{y - h / 2:g} {x + w / 2:g},{y - h / 2 + 8:g} L{x + w / 2:g},{y + h / 2 - 8:g} Q{x + w / 2:g},{y + h / 2:g} {x + w / 2 - 8:g},{y + h / 2:g} L{x - w / 2 + 8:g},{y + h / 2:g} Q{x - w / 2:g},{y + h / 2:g} {x - w / 2:g},{y + h / 2 - 8:g} Z"
    out = [_path(d, _shade(color, 0.28), LW_DETAIL, "", _shade(color, 0.55))]
    rows = int((h - 8) / (width + 3.4))
    waves = max(3, int((w - 12) / 16))
    step = (w - 14) / waves
    for k in range(rows):
        py = y - h / 2 + 8 + (k + 0.3) * (h - 12) / rows
        wave = f"M{x - w / 2 + 7:.1f},{py:.1f}" + "".join(
            f" q{step / 4:.1f},{-5 if (i + k) % 2 else 5} {step / 2:.1f},0 t{step / 2:.1f},0"
            for i in range(waves)
        )
        out.append(_cord(wave, _shade(color, 0.05 * (k % 3)), width))
    return out


def noodle_pack(paint: str, fill: Fill, label: str | None, flavor: str = "Medium Egg Noodles",
                pack_size: str = "200g") -> list[str]:  # fmt: skip
    """A bag with a window onto the dried noodles, taller by size, and a bowl of them cooked."""
    form, color, width = LOOKS["noodle_pack"][flavor]
    top, pieces = {"200g": (92.0, 2), "300g": (62.0, 3), "400g": (32.0, 4)}[pack_size]
    left, right = 60.0, 292.0
    mid = (left + right) / 2
    teeth = "".join(f" l5.8,{-7 if k % 2 == 0 else 7}" for k in range(40))
    bag = f"M{left:g},{top:g}{teeth} L{right + 4:g},{top + 90:g} L{right:g},{BASE:g} L{left:g},{BASE:g} L{left - 4:g},{top + 90:g} Z"
    w0, w1 = top + 92, BASE - 20
    out = [
        _ground(200, 324),
        '<g class="cupboard">',
        _path(bag, paint, LW, ' class="bag"'),
        _stroke(f"M{left + 2:g},{top + 14:g} L{right - 2:g},{top + 14:g}", _shade(fill.base, 0.35), 2.5),
        _path(f"M{left + 16:g},{w0:g} L{right - 16:g},{w0:g} L{right - 16:g},{w1:g} L{left + 16:g},{w1:g} Z", "#f4f1e8", LW_DETAIL, ' class="window"'),
    ]  # fmt: skip
    wide = right - left - 40
    if form == "stick":
        each = wide / pieces
        for k in range(pieces):
            x = left + 20 + each * (k + 0.5)
            out += _bundle(x, (w0 + w1) / 2, each - 6, w1 - w0 - 12, color, width)
    else:
        rows = 1 if pieces == 2 else 2
        cols = 2
        for k in range(pieces):
            row, col = divmod(k, cols)
            alone = pieces == 3 and k == 2
            x = mid if alone else left + 20 + wide / cols * (col + 0.5)
            each = (w1 - w0) / rows
            y = w0 + each * (row + 0.5)
            if form == "nest":
                out += _nest(x, y, wide / 4 - 3, min(each / 2 - 5, 50), color, width, f"{x}:{y}")
            else:
                out += _block(x, y, wide / 2 - 8, min(each - 8, 100), color, width)
    bowl, rim, rx = 298.0, 278.0, 74.0
    dish = f"M{bowl - rx:g},{rim:g} C{bowl - rx + 4:g},{BASE - 14:g} {bowl - 34:g},{BASE - 8:g} {bowl - 30:g},{BASE:g} L{bowl + 30:g},{BASE:g} C{bowl + 34:g},{BASE - 8:g} {bowl + rx - 4:g},{BASE - 14:g} {bowl + rx:g},{rim:g} Z"
    ware = "#2f4a5a"
    return [
        *out,
        *label_panel(left + 16, top + 20, right - left - 32, 66, label or "Noodles", 40),
        _dark(f"M{right - 30:g},{top + 14:g} L{right:g},{top + 14:g} L{right + 4:g},{top + 90:g} L{right:g},{BASE:g} L{right - 30:g},{BASE:g} Q{right - 18:g},{(top + BASE) / 2:g} {right - 30:g},{top + 14:g} Z"),
        _gloss(f"M{left + 8:g},{top + 30:g} L{left + 6:g},{BASE - 40:g}", 5),
        _path(dish, ware, LW, ' class="bowl"'),
        _ellipse(bowl, rim, rx, 20, _shade(ware, 0.3)),
        *_nest(bowl, rim - 12, rx - 9, 26, color, width, flavor),
        *[_spot(bowl + 48 * a, rim - 18 + 14 * b, 5, 3, "#4f9a3e", t) for a, b, t in _points(f"onion:{flavor}", 9)],
        *[_cord(f"M{bowl - 6 + dx:g},{rim - 14:g} L{bowl + 50 + dx * 0.6:g},{rim - 120:g}", "#b87a42", 6) for dx in (0, 20)],
        _dark(f"M{bowl + 34:g},{rim + 18:g} L{bowl + rx:g},{rim:g} C{bowl + rx - 4:g},{BASE - 14:g} {bowl + 34:g},{BASE - 8:g} {bowl + 30:g},{BASE:g} L{bowl + 14:g},{BASE:g} Z"),
        _gloss(f"M{bowl - rx + 10:g},{rim + 22:g} Q{bowl - rx + 18:g},{BASE - 32:g} {bowl - 42:g},{BASE - 18:g}", 5),
        "</g>",
    ]  # fmt: skip


# -- baking decorations ----------------------------------------------------------------------------


def _bit(form: str, x: float, y: float, r: float, color: str, turn: float) -> str:
    """One decoration, ``r`` in reach."""
    edge = _shade(color, 0.35)
    if form == "pearl":
        shine = f'<circle cx="{x - r * 0.25:.1f}" cy="{y - r * 0.28:.1f}" r="{r * 0.2:.1f}" fill="#ffffff"/>'
        return _spot(x, y, r * 0.7, r * 0.7, color) + shine
    if form == "rod":
        d = f"M{x - r:.1f},{y:.1f} L{x + r:.1f},{y:.1f}"
        line = (
            _stroke(d, edge, r * 0.62 + 1.6)
            + _stroke(d, color, r * 0.62)
            + _stroke(d, _tint(color, 0.45), r * 0.16)
        )
        return f'<g transform="rotate({turn:.0f} {x:.1f} {y:.1f})">{line}</g>'
    if form == "mallow":
        d = f"M{x - r * 0.8:.1f},{y - r * 0.55:.1f} Q{x:.1f},{y - r * 1.0:.1f} {x + r * 0.8:.1f},{y - r * 0.55:.1f} L{x + r * 0.8:.1f},{y + r * 0.55:.1f} Q{x:.1f},{y + r * 1.0:.1f} {x - r * 0.8:.1f},{y + r * 0.55:.1f} Z"
        top = f"M{x - r * 0.8:.1f},{y - r * 0.55:.1f} Q{x:.1f},{y - r * 0.1:.1f} {x + r * 0.8:.1f},{y - r * 0.55:.1f}"
        return f'<g transform="rotate({turn / 2:.0f} {x:.1f} {y:.1f})">{_path(d, color, 1.4, "", edge)}{_stroke(top, edge, 1.2)}</g>'
    if form == "curl":
        d = f"M{x - r:.1f},{y + r * 0.4:.1f} C{x - r * 0.9:.1f},{y - r:.1f} {x + r * 0.2:.1f},{y - r:.1f} {x + r * 0.1:.1f},{y:.1f} C{x:.1f},{y + r * 0.7:.1f} {x + r * 0.9:.1f},{y + r * 0.7:.1f} {x + r:.1f},{y - r * 0.3:.1f}"
        return f'<g transform="rotate({turn:.0f} {x:.1f} {y:.1f})">{_cord(d, color, r * 0.42)}</g>'
    if form == "flake":
        arms = " ".join(
            f"M{x - r * math.cos(t):.1f},{y - r * math.sin(t):.1f} L{x + r * math.cos(t):.1f},{y + r * math.sin(t):.1f}"
            for t in (0.3, 0.3 + math.pi / 3, 0.3 + 2 * math.pi / 3)
        )
        return _stroke(arms, "#6a9cc4", r * 0.42 + 1.8) + _stroke(arms, color, r * 0.42)
    if form == "heart":
        d = f"M{x:.1f},{y + r * 0.9:.1f} C{x - r * 1.5:.1f},{y - r * 0.1:.1f} {x - r * 0.7:.1f},{y - r * 1.1:.1f} {x:.1f},{y - r * 0.35:.1f} C{x + r * 0.7:.1f},{y - r * 1.1:.1f} {x + r * 1.5:.1f},{y - r * 0.1:.1f} {x:.1f},{y + r * 0.9:.1f} Z"
    else:  # a star
        d = "M" + " L".join(
            f"{x + r * (1 if k % 2 == 0 else 0.48) * math.sin(k * math.pi / 5):.1f},{y - r * (1 if k % 2 == 0 else 0.48) * math.cos(k * math.pi / 5):.1f}"
            for k in range(10)
        )
        d += " Z"
    return f'<g transform="rotate({turn / 2:.0f} {x:.1f} {y:.1f})">{_path(d, color, 1.4, "", edge)}</g>'


#: The reach of each decoration, and how far its copies stand apart in the jar.
BITS = {"rod": (7.5, 11.0), "pearl": (8.0, 11.0), "star": (11.0, 15.0), "heart": (10.0, 15.0),
        "flake": (11.0, 17.0), "mallow": (13.0, 19.0), "curl": (13.0, 17.0)}  # fmt: skip


def sprinkle_jar(paint: str, fill: Fill, label: str | None, flavor: str = "Rainbow Sprinkles",
                 pack_size: str = "60g") -> list[str]:  # fmt: skip
    """A clear jar filled with the decorations, taller by size, and a cupcake topped with them."""
    form, colors, icing = LOOKS["sprinkle_jar"][flavor]
    top, a = {"60g": 122.0, "120g": 92.0, "180g": 62.0}[pack_size], 78.0
    cx, r, apart = 138.0, *BITS[form]
    jar = f"M{cx - a:g},{top:g} L{cx + a:g},{top:g} L{cx + a:g},{BASE - 14:g} Q{cx + a:g},{BASE:g} {cx + a - 14:g},{BASE:g} L{cx - a + 14:g},{BASE:g} Q{cx - a:g},{BASE:g} {cx - a:g},{BASE - 14:g} Z"
    rng = random.Random(f"sprinkle:{flavor}")
    out = [
        _ground(204, 324),
        '<g class="cupboard">',
        _path(jar, _tint(colors[0], 0.55), LW, ' class="jar"'),
    ]
    y, row = top + 8 + r, 0
    while y < BASE - r - 2:
        x = cx - a + r + 3 + (apart / 2 if row % 2 else 0)
        while x < cx + a - r - 2:
            color = colors[rng.randrange(len(colors))]
            out.append(_bit(form, x, y + rng.uniform(-1.5, 1.5), r, color, rng.uniform(-90, 90)))
            x += apart
        y, row = y + apart * 0.82, row + 1
    mid = (top + BASE) / 2 + 8
    out += [
        *_label(cx, a, mid - 54, mid + 50, paint, label or "Sprinkles"),
        _side(cx, a, top, BASE - 14),
        _gloss(f"M{cx - a + 12:g},{top + 12:g} L{cx - a + 12:g},{mid - 54:g}", 6),
        _gloss(f"M{cx - a + 12:g},{mid + 66:g} L{cx - a + 14:g},{BASE - 20:g}", 6),
        _path(f"M{cx - a - 4:g},{top - 40:g} Q{cx - a - 4:g},{top - 48:g} {cx - a + 6:g},{top - 48:g} L{cx + a - 6:g},{top - 48:g} Q{cx + a + 4:g},{top - 48:g} {cx + a + 4:g},{top - 40:g} L{cx + a + 4:g},{top + 2:g} L{cx - a - 4:g},{top + 2:g} Z", _shade(fill.base, 0.12), LW, ' class="lid"'),
        *[_stroke(f"M{cx - a + 8 + (2 * a - 16) * k / 11:.1f},{top - 36:g} L{cx - a + 8 + (2 * a - 16) * k / 11:.1f},{top - 6:g}", _shade(fill.base, 0.32), 2.5) for k in range(12)],
        _gloss(f"M{cx - a + 12:g},{top - 40:g} L{cx + a * 0.2:g},{top - 40:g}", 4),
    ]  # fmt: skip
    cup, w = 290.0, 74.0
    case = f"M{cup - w:g},{BASE - 84:g} L{cup + w:g},{BASE - 84:g} L{cup + w - 20:g},{BASE:g} L{cup - w + 20:g},{BASE:g} Z"
    out.append(_path(case, _tint(fill.base, 0.35), LW, ' class="case"'))
    for k in range(1, 10):
        t = k / 10
        out.append(
            _stroke(
                f"M{cup - w + 2 * w * t:.1f},{BASE - 76:g} L{cup - w + 20 + (2 * w - 40) * t:.1f},{BASE - 4:g}",
                _shade(fill.base, 0.15),
                2.5,
            )
        )
    for k, (half, y) in enumerate(((82, 266), (66, 232), (48, 200), (28, 172))):  # the piped swirl
        d = f"M{cup - half:g},{y:g} Q{cup - half - 6:g},{y - 26:g} {cup - half * 0.6:g},{y - 30:g} L{cup + half * 0.6:g},{y - 34:g} Q{cup + half + 8:g},{y - 30:g} {cup + half:g},{y - 4:g} Q{cup:g},{y + 26:g} {cup - half:g},{y:g} Z"
        out.append(_path(d, _shade(icing, 0.04 * (k % 2)), LW_DETAIL, "", _shade(icing, 0.45)))
    tip = f"M{cup - 15:g},142 Q{cup - 6:g},116 {cup + 10:g},110 Q{cup + 6:g},124 {cup + 17:g},140 Q{cup:g},152 {cup - 15:g},142 Z"
    out.append(_path(tip, icing, LW_DETAIL, "", _shade(icing, 0.45)))
    for k, (u, v, t) in enumerate(_points(f"top:{flavor}", 26 if apart < 15 else 17)):
        y = 206 + 60 * v
        spread = 16 + (y - 140) * 0.44
        out.append(_bit(form, cup + spread * u, y, r, colors[k % len(colors)], t))
    return [
        *out,
        _dark(f"M{cup + 46:g},{BASE - 74:g} L{cup + w:g},{BASE - 84:g} L{cup + w - 20:g},{BASE:g} L{cup + 30:g},{BASE:g} Z"),
        _gloss(f"M{cup - 68:g},252 Q{cup - 66:g},240 {cup - 46:g},238", 5),
        "</g>",
    ]  # fmt: skip


# -- creamer ---------------------------------------------------------------------------------------


def creamer_bottle(paint: str, fill: Fill, label: str | None, flavor: str = "Original Dairy Creamer",
                   pack_size: str = "250ml") -> list[str]:  # fmt: skip
    """A waisted bottle in a printed sleeve, taller by size, and a cup of coffee it is swirled in."""
    cream, extras = LOOKS["creamer_bottle"][flavor]
    top, a = {"250ml": (100.0, 78.0), "500ml": (74.0, 83.0), "750ml": (42.0, 88.0)}[pack_size]
    cx, high = 122.0, BASE - top
    body = _bottle(cx, top, ((0, 0.44), (0.06, 0.46), (0.26, 1), (0.56, 0.9), (0.84, 1), (0.95, 1), (1, 0.9)), a)  # fmt: skip
    wave = top + high * 0.3
    splash = (
        f"M{cx - a * 0.94:g},{wave + 12:g} C{cx - a * 0.6:g},{wave - 20:g} {cx - a * 0.3:g},{wave + 34:g} {cx:g},{wave + 4:g} "
        f"C{cx + a * 0.3:g},{wave - 22:g} {cx + a * 0.6:g},{wave + 26:g} {cx + a * 0.95:g},{wave - 2:g} "
        f"L{cx + a * 0.93:g},{wave + 22:g} C{cx + a * 0.5:g},{wave + 50:g} {cx + a * 0.3:g},{wave + 6:g} {cx:g},{wave + 30:g} C{cx - a * 0.3:g},{wave + 56:g} {cx - a * 0.6:g},{wave + 8:g} {cx - a * 0.93:g},{wave + 36:g} Z"
    )
    cup, rim, rx = 282.0, 212.0, 78.0
    mug = f"M{cup - rx:g},{rim:g} L{cup - rx + 6:g},{BASE - 34:g} Q{cup - rx + 10:g},{BASE - 6:g} {cup - 36:g},{BASE - 4:g} L{cup + 36:g},{BASE - 4:g} Q{cup + rx - 10:g},{BASE - 6:g} {cup + rx - 6:g},{BASE - 34:g} L{cup + rx:g},{rim:g} Z"
    coffee = "#7a4a2c"
    swirl = " L".join(
        f"{cup + 54 * t * math.cos(11 * t):.1f},{rim + 2 + 15 * t * math.sin(11 * t):.1f}"
        for t in (k / 40 for k in range(2, 41))
    )
    out = [
        _ground(206, 320),
        '<g class="cupboard">',
        _path(body, paint, LW, ' class="bottle"'),
        _path(splash, cream, 1.5, ' class="cream"', _shade(cream, 0.35)),
        *label_panel(cx - a * 0.86, top + high * 0.47, a * 1.72, 86, label or "Creamer", 32),
        _side(cx, a * 0.92, top + high * 0.28, BASE - 12),
        _path(f"M{cx - a * 0.5:g},{top - 26:g} Q{cx:g},{top - 36:g} {cx + a * 0.5:g},{top - 26:g} L{cx + a * 0.52:g},{top + 8:g} L{cx - a * 0.52:g},{top + 8:g} Z", "#f4f5f4", LW, ' class="cap"'),
        _stroke(f"M{cx - a * 0.48:g},{top - 10:g} L{cx + a * 0.48:g},{top - 10:g}", "#aab0b2", 2.5),
        _gloss(f"M{cx - a * 0.72:g},{top + high * 0.24:g} Q{cx - a * 0.6:g},{top + high * 0.15:g} {cx - a * 0.3:g},{top + high * 0.11:g}", 6),
        _gloss(f"M{cx - a * 0.84:g},{BASE - 62:g} L{cx - a * 0.84:g},{BASE - 26:g}", 6),
        _stroke(f"M{cup + rx - 4:g},{rim + 26:g} q26,-4 24,32 q-2,34 -34,34", "#9aa4a8", 15),
        _stroke(f"M{cup + rx - 4:g},{rim + 26:g} q26,-4 24,32 q-2,34 -34,34", "#f6f8f8", 9),
        _path(mug, "#f6f8f8", LW, ' class="mug"'),
        _ellipse(cup, rim, rx, 24, "#ffffff"),
        f'<ellipse class="coffee" cx="{cup:g}" cy="{rim + 3:g}" rx="{rx - 8:g}" ry="18" fill="{coffee}" stroke="#3a1e10" stroke-width="{LW_DETAIL}"/>',
        _stroke(f"M{swirl}", _shade(cream, 0.12), 8),
        _stroke(f"M{swirl}", cream, 5),
        _dark(f"M{cup + 34:g},{rim + 22:g} L{cup + rx - 1:g},{rim + 8:g} L{cup + rx - 6:g},{BASE - 34:g} Q{cup + rx - 10:g},{BASE - 6:g} {cup + 30:g},{BASE - 5:g} Z"),
        _gloss(f"M{cup - rx + 14:g},{rim + 34:g} L{cup - rx + 18:g},{BASE - 40:g}", 6),
        *[_stroke(f"M{cup + dx:g},{rim - 34:g} q-12,-16 0,-32 t0,-32", "#c4ccd0", 5) for dx in (-26, 6, 38)],
    ]  # fmt: skip
    for k, name in enumerate(extras):
        out += _extra(name, cup - 46 + 76 * k, BASE - 22, 22)
    return [*out, "</g>"]


# -- barbecue sauce --------------------------------------------------------------------------------


def barbecue_bottle(paint: str, fill: Fill, label: str | None, flavor: str = "Original Barbecue Sauce",
                    pack_size: str = "250ml") -> list[str]:  # fmt: skip
    """A broad-shouldered bottle of sauce, taller by size, and a rack of ribs glazed with it."""
    sauce, extra = LOOKS["barbecue_bottle"][flavor]
    top, a = {"250ml": (114.0, 74.0), "500ml": (80.0, 80.0), "750ml": (46.0, 86.0)}[pack_size]
    cx, high = 118.0, BASE - top
    body = _bottle(cx, top, ((0, 0.34), (0.13, 0.36), (0.27, 1), (0.9, 0.92), (1, 0.8)), a)
    low = BASE - 30
    out = [
        _ground(206, 322),
        '<g class="cupboard">',
        _path(body, sauce, LW, ' class="bottle"'),
        *_label(cx, a * 0.94, top + high * 0.37, low, paint, label or "Barbecue"),
        _side(cx, a * 0.92, top + high * 0.28, BASE - 12),
        _path(f"M{cx - a * 0.4:g},{top - 30:g} L{cx + a * 0.4:g},{top - 30:g} L{cx + a * 0.44:g},{top + 8:g} L{cx - a * 0.44:g},{top + 8:g} Z", "#2c2a2a", LW, ' class="cap"'),
        _stroke(f"M{cx - a * 0.4:g},{top - 12:g} L{cx + a * 0.4:g},{top - 12:g}", "#6a6666", 2.5),
        _gloss(f"M{cx - a * 0.26:g},{top - 22:g} L{cx - a * 0.24:g},{top - 2:g}", 4),
        _gloss(f"M{cx - a * 0.78:g},{top + high * 0.32:g} Q{cx - a * 0.7:g},{top + high * 0.24:g} {cx - a * 0.34:g},{top + high * 0.19:g}", 6),
        _path(f"M206,{BASE - 32:g} L366,{BASE - 32:g} L360,{BASE:g} L212,{BASE:g} Z", "#a87444", LW, ' class="board"'),
        _stroke(f"M222,{BASE - 16:g} L300,{BASE - 16:g} M316,{BASE - 10:g} L350,{BASE - 10:g}", "#7a5028", 2.5),
    ]  # fmt: skip
    meat = _mix(sauce, "#5e2412", 0.35)
    for k in range(5):  # the bones, standing out of the top of the rack
        x = 226 + 30 * k
        bone = f"M{x - 6:g},186 L{x - 7:g},150 Q{x - 13:g},136 {x - 1:g},138 Q{x + 1:g},143 {x + 4:g},138 Q{x + 15:g},138 {x + 8:g},152 L{x + 7:g},186 Z"
        out.append(_path(bone, "#f2e6cc", LW_DETAIL, "", "#8a7858"))
    humps = "".join(f" Q{226 + 30 * k:g},158 {241 + 30 * k:g},176" for k in range(5))
    foot = "".join(
        f" Q{346 - 30 * k:g},{BASE - 18:g} {331 - 30 * k:g},{BASE - 36:g}" for k in range(5)
    )
    out.append(
        _path(
            f"M211,176{humps} Q366,250 361,{BASE - 36:g}{foot} Q206,250 211,176 Z",
            meat,
            LW,
            ' class="ribs"',
        )
    )
    for k in range(1, 5):  # the dip between two ribs
        out.append(_stroke(f"M{211 + 30 * k:g},182 Q{214 + 30 * k:g},250 {211 + 30 * k:g},{BASE - 42:g}", _shade(meat, 0.4), 4.5))  # fmt: skip
    for k in range(5):  # the sauce on each: lit down its length, charred across
        x = 226 + 30 * k
        out += [
            *[_stroke(f"M{x - 9:g},{214 + 32 * n:g} L{x + 9:g},{206 + 32 * n:g}", _shade(meat, 0.55), 5) for n in range(3)],
            _gloss(f"M{x - 7:g},184 Q{x - 9:g},{220 + 12 * (k % 2):g} {x - 7:g},{246 + 16 * (k % 2):g}", 4),
        ]  # fmt: skip
    drip = f"M211,176{humps} Q362,196 356,216 Q349,226 344,212 Q336,196 326,204 Q322,236 314,228 Q308,202 296,204 Q288,250 278,240 Q276,204 262,204 Q256,226 248,218 Q244,200 232,206 Q226,242 217,230 Q208,200 211,176 Z"
    out.append(_path(drip, sauce, LW_DETAIL, ' class="glaze"', _shade(sauce, 0.5)))
    out += [
        _gloss(f"M{219 + 30 * k:g},178 Q{224 + 30 * k:g},171 {230 + 30 * k:g},173", 4)
        for k in range(5)
    ]
    return [
        *out,
        _dark(f"M354,182 L362,190 Q366,260 358,{BASE - 34:g} L344,{BASE - 30:g} Q356,250 354,182 Z"),
        *_extra(extra, 232, BASE - 24, 22),
        "</g>",
    ]  # fmt: skip


# -- olives ----------------------------------------------------------------------------------------


def _olive(x: float, y: float, r: float, skin: str, heart: str, turn: float) -> str:
    """One olive, its stuffing or the hole of its stone at one end."""
    parts = [_spot(x, y, r * 1.12, r * 0.88, skin)]
    if heart:
        inside = _shade(skin, 0.6) if heart == "hole" else heart
        parts.append(_spot(x + r * 0.66, y, r * 0.3, r * 0.4, inside))
    parts.append(
        f'<path d="M{x - r * 0.62:.1f},{y - r * 0.28:.1f} Q{x - r * 0.35:.1f},{y - r * 0.62:.1f} {x + r * 0.1:.1f},{y - r * 0.6:.1f}" fill="none" stroke="#ffffff" stroke-opacity=".6" stroke-width="{r * 0.18:.1f}" stroke-linecap="round"/>'
    )
    return f'<g class="olive" transform="rotate({turn:.0f} {x:.1f} {y:.1f})">{"".join(parts)}</g>'


def olive_jar(paint: str, fill: Fill, label: str | None, flavor: str = "Pitted Green Olives",
              pack_size: str = "160g") -> list[str]:  # fmt: skip
    """A screw-top jar of olives in brine, taller by size, and a dish of them in front."""
    skin, heart, flecks = LOOKS["olive_jar"][flavor]
    top, a, cx = {"160g": 116.0, "340g": 85.0, "550g": 54.0}[pack_size], 96.0, 153.0
    jar = f"M{cx - a * 0.86:g},{top:g} L{cx + a * 0.86:g},{top:g} Q{cx + a:g},{top + 8:g} {cx + a:g},{top + 30:g} L{cx + a:g},{BASE - 18:g} Q{cx + a:g},{BASE:g} {cx + a - 18:g},{BASE:g} L{cx - a + 18:g},{BASE:g} Q{cx - a:g},{BASE:g} {cx - a:g},{BASE - 18:g} L{cx - a:g},{top + 30:g} Q{cx - a:g},{top + 8:g} {cx - a * 0.86:g},{top:g} Z"
    rng = random.Random(f"olive:{flavor}")
    out = [
        _ground(200, 316),
        '<g class="cupboard">',
        _path(jar, _tint(skin, 0.62), LW, ' class="jar"'),
    ]
    r, y, row = 15.0, top + 26, 0
    while y < BASE - 12:
        x = cx - a + 20 + (15 if row % 2 else 0)
        while x < cx + a - 16:
            shade = _shade(skin, rng.uniform(0, 0.16))
            out.append(_olive(x, y, r, shade, heart, rng.uniform(-50, 50)))
            x += 31
        y, row = y + 24, row + 1
    if flecks:
        for k, (u, v, t) in enumerate(_points("flecks:jar", 30)):
            fx, fy = cx + (a - 12) * u, (top + BASE) / 2 + 10 + (BASE - top - 50) / 2 * v
            out.append(_spot(fx, fy, 8, 3, flecks[k % 2], t))
    mid = (top + BASE) / 2 - 14
    out += [
        *_label(cx, a, mid - 42, mid + 54, paint, label or "Olives"),
        _side(cx, a, top + 26, BASE - 16),
        _path(f"M{cx - a * 0.92:g},{top - 34:g} Q{cx - a * 0.92:g},{top - 40:g} {cx - a * 0.86:g},{top - 40:g} L{cx + a * 0.86:g},{top - 40:g} Q{cx + a * 0.92:g},{top - 40:g} {cx + a * 0.92:g},{top - 34:g} L{cx + a * 0.92:g},{top + 2:g} L{cx - a * 0.92:g},{top + 2:g} Z", _shade(fill.base, 0.25), LW, ' class="lid"'),
        _stroke(f"M{cx - a * 0.9:g},{top - 10:g} L{cx + a * 0.9:g},{top - 10:g}", _shade(fill.base, 0.45), 2.5),
        _gloss(f"M{cx - a * 0.78:g},{top - 28:g} L{cx + a * 0.1:g},{top - 28:g}", 5),
        _gloss(f"M{cx - a + 11:g},{top + 32:g} L{cx - a + 11:g},{mid - 48:g}", 6),
    ]  # fmt: skip
    dish, rim, rx = 284.0, 292.0, 82.0
    bowl = f"M{dish - rx:g},{rim:g} Q{dish - rx + 8:g},{BASE - 8:g} {dish - 36:g},{BASE:g} L{dish + 36:g},{BASE:g} Q{dish + rx - 8:g},{BASE - 8:g} {dish + rx:g},{rim:g} Z"
    out += [
        _path(bowl, "#f4efe4", LW, ' class="dish"'),
        _ellipse(dish, rim, rx, 20, "#dcd4c4"),
    ]
    spots = ((-54, -4), (-20, -2), (16, -3), (52, -3), (-38, -22), (-2, -23), (34, -21), (-16, -42), (18, -42))  # fmt: skip
    for k, (dx, dy) in enumerate(spots):
        out.append(_olive(dish + dx, rim + dy, 19, _shade(skin, 0.05 * (k % 3)), heart, (-25, 10, 35)[k % 3]))  # fmt: skip
    for k, (u, v, t) in enumerate(_points("flecks:dish", 12 if flecks else 0)):
        out.append(_spot(dish + 52 * u, rim - 20 + 24 * v, 8, 3, flecks[k % 2], t))
    return [
        *out,
        _path(f"M{dish - rx:g},{rim:g} Q{dish:g},{rim + 40:g} {dish + rx:g},{rim:g} Q{dish + rx - 8:g},{BASE - 8:g} {dish + 36:g},{BASE:g} L{dish - 36:g},{BASE:g} Q{dish - rx + 8:g},{BASE - 8:g} {dish - rx:g},{rim:g} Z", "#f4efe4", LW),
        _dark(f"M{dish + 40:g},{rim + 17:g} L{dish + rx - 2:g},{rim + 3:g} Q{dish + rx - 8:g},{BASE - 8:g} {dish + 36:g},{BASE:g} L{dish + 20:g},{BASE:g} Z"),
        _gloss(f"M{dish - rx + 14:g},{rim + 20:g} Q{dish - rx + 24:g},{BASE - 18:g} {dish - 44:g},{BASE - 10:g}", 5),
        "</g>",
    ]  # fmt: skip


#: The SKU fields each shape draws from, which ``grocery`` sets as its drawing params.
SKU_PARAMS = dict.fromkeys(LOOKS, ("flavor", "pack_size"))

register(
    {
        "syrup_bottle": syrup_bottle,
        "noodle_pack": noodle_pack,
        "sprinkle_jar": sprinkle_jar,
        "creamer_bottle": creamer_bottle,
        "barbecue_bottle": barbecue_bottle,
        "olive_jar": olive_jar,
    }
)
