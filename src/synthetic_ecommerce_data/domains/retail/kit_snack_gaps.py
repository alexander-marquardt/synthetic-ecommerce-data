"""The packs of the snack gaps (gen#1517): crackers, tortilla chips, dried fruit, jerky, protein
bars and protein powder, lit from the left and shaded, each showing the food it holds.

=============  ==========================================================  ===================
shape          draws                                                       params
=============  ==========================================================  ===================
cracker_box    a carton with a stack of its crackers in front              flavor, pack_size
tortilla_bag   a crimped foil bag, a window on its chips, more at its foot  flavor, pack_size
fruit_pouch    a stand-up pouch with a zip, its fruit in a round window    flavor, pack_size
jerky_pouch    a hang-sell pouch, its strips in a window and at its foot   flavor, pack_size
protein_bar    a bar and its inside, a pile of four, or a box of twelve    flavor, pack_size
protein_tub    a tub with a ribbed lid, a scoop heaped with its powder     flavor, pack_size
=============  ==========================================================  ===================

:data:`LOOKS` holds what each flavor shows. Each size is drawn in its own proportions
(``pack_scale_families/snack_gaps.py``), and a pack prints its flavor's whole name over as many
lines as it needs (:func:`_title`).
"""

# ruff: noqa: E501 -- one SVG path reads better on one line than wrapped.

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence
from html import escape

from synthetic_ecommerce_data.domains.retail import kit
from synthetic_ecommerce_data.domains.retail.kit import (
    FONT,
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _path,
    _shade,
    _tint,
    _word,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_lunch import BASE, _dark, _ellipse, _gloss, _ground

#: A shape -> a flavor -> what its picture shows.
#: cracker_box: (form, crust, topping colors); tortilla_bag: (chip, dust colors);
#: fruit_pouch: ((piece form, color), ...); jerky_pouch: (meat, flecks);
#: protein_bar: (coat, inside, bits); protein_tub: powder.
LOOKS: dict[str, dict[str, tuple]] = {
    "cracker_box": {
        "Lightly Salted Crackers": ("round", "#e8bd72", ("#ffffff", "#fff8e6")),
        "Cheddar Crackers": ("square", "#eb962c", ("#f8c45c", "#c86a14")),
        "Rosemary Crackers": ("square", "#e6c17e", ("#3f6e3a", "#5f8f4a")),
        "Black Pepper Crackers": ("round", "#e3bb78", ("#2e2a28", "#5a4a3c")),
        "Seeded Rye Crackers": ("finger", "#a87444", ("#f0deb0", "#4a2e1c")),
        "Poppy Seed Crackers": ("round", "#e8c482", ("#2c3040", "#454a62")),
        "Wholemeal Crackers": ("square", "#bd854a", ("#8a5a2c", "#dcb07a")),
        "Gluten Free Rice Crackers": ("round", "#f6ead0", ("#7a5430", "#e4d0a4")),
    },
    "tortilla_bag": {
        "Lightly Salted Tortilla Chips": ("#f2cc6e", ("#ffffff", "#fff8e0")),
        "Nacho Cheese Tortilla Chips": ("#f0a83a", ("#d8541c", "#f8d070")),
        "Blue Corn Tortilla Chips": ("#56587c", ("#ffffff", "#8a8cae")),
        "Jalapeno Tortilla Chips": ("#ecc868", ("#3f8a34", "#86b84a")),
        "Smoky Barbecue Tortilla Chips": ("#d98a48", ("#7a2a18", "#b0482a")),
        "Tomato Salsa Tortilla Chips": ("#eeb25a", ("#cc3420", "#3f8a34")),
        "Sour Cream & Chive Tortilla Chips": ("#f4d88c", ("#4a8a3a", "#ffffff")),
        "Multigrain Tortilla Chips": ("#cc9a58", ("#6a4424", "#f0dcae")),
    },
    "fruit_pouch": {
        "Dried Mango Slices": (("strip", "#f4a42c"), ("strip", "#ee901c")),
        "Dried Apricots": (("dimple", "#e8862c"), ("dimple", "#d97020")),
        "Dried Cranberries": (("berry", "#a01f34"), ("berry", "#7c1428")),
        "Dried Apple Rings": (("ring", "#f0dca8"), ("ring", "#e6cc8e")),
        "Dried Banana Chips": (("coin", "#f2d47c"), ("coin", "#e8c260")),
        "Dried Pineapple Chunks": (("chunk", "#f6d046"), ("chunk", "#eebc2e")),
        "Dried Strawberries": (("heart", "#c42c40"), ("heart", "#a41e34")),
        "Dried Tropical Fruit Mix": (("chunk", "#f6d046"), ("strip", "#f09a28"), ("chunk", "#ea6a3a"), ("berry", "#6a3a28"), ("coin", "#fbf4e2")),
    },
    "jerky_pouch": {
        "Original Beef Jerky": ("#7c3626", ("#a85a40", "#54200f")),
        "Peppered Beef Jerky": ("#643024", ("#1e1a18", "#c8b8a0")),
        "Teriyaki Beef Jerky": ("#8a4420", ("#f2e2b4", "#5a260c")),
        "Smoky Barbecue Beef Jerky": ("#6c2a20", ("#a83c20", "#3a120c")),
        "Sweet & Spicy Beef Jerky": ("#963420", ("#e8502c", "#f0b040")),
        "Honey Turkey Jerky": ("#c08448", ("#f0c060", "#8a5426")),
        "Maple Bacon Jerky": ("#a8443a", ("#f0c4a4", "#6c201c")),
        "Lemon Pepper Salmon Jerky": ("#dc7a58", ("#3a302c", "#f4dc70")),
    },
    "protein_bar": {
        "Chocolate Brownie Protein Bars": ("#4c2818", "#6c3c24", ("#2e160c", "#8c5636")),
        "Salted Caramel Protein Bars": ("#8a5230", "#d89a4a", ("#f4d08a", "#a8601e")),
        "Peanut Butter Protein Bars": ("#a8682e", "#dcae68", ("#f0d09a", "#9a6224")),
        "Cookies & Cream Protein Bars": ("#f2ead8", "#e4d8c0", ("#2e2420", "#4a3a34")),
        "White Chocolate & Raspberry Protein Bars": ("#f6ead0", "#f0c8c4", ("#c82c50", "#e8708a")),
        "Coconut & Almond Protein Bars": ("#54301c", "#f4ecdc", ("#ffffff", "#b07a44")),
        "Lemon Oat Protein Bars": ("#f4e6a8", "#e6ca88", ("#f8dc50", "#b8904c")),
        "Vegan Cocoa & Orange Protein Bars": ("#40241a", "#5c3424", ("#f09030", "#2a140c")),
    },
    "protein_tub": {
        "Chocolate Whey Protein Powder": ("#a87858",),
        "Vanilla Whey Protein Powder": ("#f2e2b4",),
        "Strawberry Whey Protein Powder": ("#f0b0ba",),
        "Banana Whey Protein Powder": ("#f4e08a",),
        "Unflavored Whey Protein Powder": ("#f2ece0",),
        "Vegan Chocolate Pea Protein Powder": ("#96684a",),
        "Vegan Vanilla Soy Protein Powder": ("#ecdcae",),
        "Vanilla Egg White Protein Powder": ("#f8f0d8",),
    },
}  # fmt: skip

#: Draws the ``i``-th piece of a heap about (x, y), ``r`` in half width.
Piece = Callable[[random.Random, int, float, float, float], str]

#: The light on a round piece, across a pack, and down a flat carton.
LIGHT = (
    '<radialGradient id="snackgap-piece" cx=".34" cy=".26" r=".85">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".5"/>'
    '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".3"/></radialGradient>'
    '<linearGradient id="snackgap-pack" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".24"/>'
    '<stop offset=".12" stop-color="#ffffff" stop-opacity=".36"/>'
    '<stop offset=".3" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".68" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".34"/></linearGradient>'
    '<linearGradient id="snackgap-flat" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".3"/>'
    '<stop offset=".5" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".2"/></linearGradient>'
)


def _lit(d: str, light: str = "piece") -> str:
    """The light laid over an outline."""
    return f'<path d="{d}" fill="url(#snackgap-{light})" stroke="none"/>'


def _solid(d: str, color: str, light: str = "piece") -> list[str]:
    """An outline in its color, edged in a darker one, under the light."""
    return [_path(d, color, 1.4, stroke=_shade(color, 0.5)), _lit(d, light)]


def _stroke(d: str, color: str, width: float, opacity: float = 1.0) -> str:
    return (
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" '
        f'stroke-opacity="{opacity:g}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def _rect(x: float, y: float, w: float, h: float, r: float) -> str:
    """A rounded rectangle as a path."""
    return (
        f"M{x + r:.1f},{y:.1f} L{x + w - r:.1f},{y:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} "
        f"L{x + w:.1f},{y + h - r:.1f} Q{x + w:.1f},{y + h:.1f} {x + w - r:.1f},{y + h:.1f} "
        f"L{x + r:.1f},{y + h:.1f} Q{x:.1f},{y + h:.1f} {x:.1f},{y + h - r:.1f} "
        f"L{x:.1f},{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} Z"
    )


def _disc(x: float, y: float, rx: float, ry: float) -> str:
    """An ellipse as a path."""
    return (
        f"M{x - rx:.1f},{y:.1f} A{rx:.1f},{ry:.1f} 0 1 1 {x + rx:.1f},{y:.1f} "
        f"A{rx:.1f},{ry:.1f} 0 1 1 {x - rx:.1f},{y:.1f} Z"
    )


def _placed(x: float, y: float, turn: float, parts: list[str], cls: str = "piece") -> str:
    """``parts``, drawn about the origin, turned and set down at (x, y)."""
    at = f"translate({x:.1f} {y:.1f}) rotate({turn:.0f})"
    return f'<g class="{cls}" transform="{at}">{"".join(parts)}</g>'


def _flecks(rng: random.Random, rx: float, ry: float, colors: tuple[str, ...], count: int,
            size: float) -> list[str]:  # fmt: skip
    """``count`` crumbs, seeds or crystals of ``colors`` over an oval about the origin."""
    out = []
    for i in range(count):
        turn, far = rng.uniform(0, math.tau), math.sqrt(rng.uniform(0, 1))
        x, y = rx * far * math.cos(turn), ry * far * math.sin(turn)
        s, color = size * rng.uniform(0.7, 1.3), colors[i % len(colors)]
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{s:.1f}" ry="{s * 0.6:.1f}" fill="{color}" '
            f'stroke="{_shade(color, 0.3)}" stroke-width=".5" transform="rotate({rng.randrange(180)} {x:.1f} {y:.1f})"/>'
        )
    return out


def lines_of(label: str, width: float, height: float) -> tuple[list[str], float]:
    """``label`` in the one to three lines of whole words that print it largest in a box, and that
    type size. No line ends on "&"."""
    words = label.split()
    n = len(words)
    cuts = [
        (),
        *((a,) for a in range(1, n)),
        *((a, b) for a in range(1, n) for b in range(a + 1, n)),
    ]
    best: tuple[list[str], float] = ([label], 0.0)
    for cut in cuts:
        edges = (0, *cut, n)
        rows = [" ".join(words[a:b]) for a, b in zip(edges, edges[1:], strict=False)]
        size = min(height / (1.1 * len(rows)), width / (0.66 * max(map(len, rows))))
        # of two breaks at one size, the one with the shorter longest line reads better
        better = (size, -max(map(len, rows))) > (best[1], -max(map(len, best[0])))
        if better and not any(row.endswith("&") for row in rows[:-1]):
            best = (rows, size)
    return best


def _title(x: float, y: float, w: float, h: float, label: str, sag: float = 0.0,
           band: bool = True) -> list[str]:  # fmt: skip
    """A white panel with the product's name in lines, its range and a ``band`` of its flavor
    color. ``sag`` is how far the panel's edges bow where it wraps a round tub."""
    marks, cx = kit._MARKS, x + w / 2
    line, chips = marks.get("line"), marks.get("chips") if band else None
    foot = (16 if line else 0) + (9 if chips else 0)
    rows, size = lines_of(label, w - 14, h - 10 - foot - sag / 2)
    top = y + 5 + sag * 0.75 + (h - 10 - foot - sag / 2 - size * 1.1 * len(rows)) / 2
    panel = _rect(x, y, w, h, 7)
    if sag:
        panel = f"M{x:g},{y:g} Q{cx:g},{y + 2 * sag:g} {x + w:g},{y:g} L{x + w:g},{y + h:g} Q{cx:g},{y + h + 2 * sag:g} {x:g},{y + h:g} Z"
    out = [_path(panel, "#ffffff", LW_DETAIL, ' class="label"')]
    out += [
        f'<text x="{cx:g}" y="{top + size * (0.86 + 1.1 * i):.1f}" font-family="{FONT}" font-weight="700" '
        f'font-size="{size:.1f}" text-anchor="middle" fill="{INK}">{escape(row)}</text>'
        for i, row in enumerate(rows)
    ]
    low = y + h + sag * 0.75
    if line:
        out.append(_word(line, cx, low - 6 - (9 if chips else 0) - 7, w - 14, 13, "#5a5f66"))
    if chips:
        colors = chips.split(",")
        each = (w - 40) / len(colors)
        out += [
            _path(_rect(x + 20 + each * i, low - 12, each, 6, 2), c, 0.8)
            for i, c in enumerate(colors)
        ]
    return out


def _weight(x: float, y: float, text: str) -> list[str]:
    """The pack's size in a small white flash centered on (x, y)."""
    return [
        _path(_rect(x - 36, y - 13, 72, 26, 13), "#ffffff", LW_DETAIL),
        _word(text, x, y, 62, 17),
    ]


def _heap(
    draw: Piece, rng: random.Random, spots: Sequence[tuple[float, float]], r: float
) -> list[str]:
    """One piece on each spot, no two at one size or turn."""
    return [
        draw(rng, i, x + rng.uniform(-3, 3), y + rng.uniform(-3, 3), r * rng.uniform(0.92, 1.1))
        for i, (x, y) in enumerate(spots)
    ]


def _rows_of(
    left: float, right: float, top: float, foot: float, r: float
) -> list[tuple[float, float]]:
    """The spots of a heap that covers a window, back row first, each row set between the last."""
    spots = []
    step, rise = r * 1.5, r * 1.05
    for k in range(int((foot - top) / rise) + 2):
        x = left + (step / 2 if k % 2 else 0)
        while x <= right + r * 0.4:
            spots.append((x, top + k * rise))
            x += step
    return spots


# -- crackers --------------------------------------------------------------------------------------


def _cracker(x: float, y: float, r: float, form: str, crust: str, bits: tuple[str, ...],
             seed: str, turn: float = 0.0, squash: float = 1.0) -> str:  # fmt: skip
    """One cracker, its edge crimped, pricked with holes and scattered with its topping."""
    rng = random.Random(f"cracker:{seed}")
    rx, ry = {"round": (r, r), "square": (r * 0.92, r * 0.92), "finger": (r * 1.2, r * 0.7)}[form]
    ry *= squash
    if form == "round":
        teeth = 22
        d = "M" + " L".join(
            f"{rx * k * math.cos(t):.1f},{ry * k * math.sin(t):.1f}"
            for t, k in ((math.tau * i / (2 * teeth), 1.0 if i % 2 else 0.95) for i in range(2 * teeth))
        ) + " Z"  # fmt: skip
    else:
        n, m = 9, 9 if form == "square" else 5
        edge = [(-rx + 2 * rx * i / n, -ry) for i in range(n)] + [
            (rx, -ry + 2 * ry * i / m) for i in range(m)
        ]
        edge += [(-a, -b) for a, b in edge]
        d = "M" + " L".join(
            f"{a * k:.1f},{b * k:.1f}" for (a, b), k in ((p, 1.0 if i % 2 else 0.96) for i, p in enumerate(edge))
        ) + " Z"  # fmt: skip
    hole = _shade(crust, 0.45)
    side = f'<path d="{d}" transform="translate(0 {r * 0.1:.1f})" fill="{_shade(crust, 0.34)}" stroke="{_shade(crust, 0.55)}" stroke-width="1.2"/>'
    inner = d if form == "round" else _rect(-rx * 0.86, -ry * 0.86, rx * 1.72, ry * 1.72, r * 0.1)
    toast = f'<path d="{inner}" fill="{_tint(crust, 0.2)}" fill-opacity=".7" stroke="none" transform="scale(.84)"/>'
    holes = [
        f'<ellipse cx="{rx * a:.1f}" cy="{ry * b:.1f}" rx="{r * 0.045:.1f}" ry="{r * 0.045 * squash:.1f}" fill="{hole}"/>'
        for a, b in ((-0.45, -0.4), (0, -0.52), (0.45, -0.4), (-0.52, 0.06), (0, 0), (0.52, 0.06), (-0.4, 0.48), (0, 0.55), (0.4, 0.48))
    ]  # fmt: skip
    parts = [
        side,
        *_solid(d, crust),
        toast,
        *holes,
        *_flecks(rng, rx * 0.72, ry * 0.72, bits, 20, r * 0.055),
    ]
    return _placed(x, y, turn, parts)


def cracker_box(paint: str, fill: Fill, label: str | None, flavor: str = "Lightly Salted Crackers",
                pack_size: str = "150g") -> list[str]:  # fmt: skip
    """A carton, its end in shadow, with a stack and a leaning pair of its crackers in front."""
    form, crust, bits = LOOKS["cracker_box"][flavor]
    top, w, stack = {"150g": (86.0, 222.0, 4), "200g": (60.0, 232.0, 6), "300g": (36.0, 244.0, 8)}[
        pack_size
    ]
    left, right, end = 40.0, 40.0 + w, 40.0 + w + 44
    front = f"M{left:g},{top + 16:g} L{right:g},{top + 16:g} L{right:g},{BASE - 4:g} L{left:g},{BASE - 4:g} Z"
    side = f"M{right:g},{top + 16:g} L{end:g},{top + 4:g} L{end:g},{BASE - 24:g} L{right:g},{BASE - 4:g} Z"
    lid = f"M{left:g},{top + 16:g} L{left + 40:g},{top:g} L{end:g},{top + 4:g} L{right:g},{top + 16:g} Z"
    low = top + 132
    out = [
        LIGHT,
        _ground(206, 332),
        '<g class="snack-gap">',
        _path(side, _shade(fill.base, 0.34), LW, ' class="end"'),
        _path(lid, _tint(fill.base, 0.35), LW),
        _path(front, paint, LW, ' class="front"'),
        # the photograph on the carton: crackers on a pale ground
        _path(f"M{left + 2:g},{low:g} Q{left + w / 2:g},{low - 26:g} {right - 2:g},{low + 8:g} L{right - 2:g},{BASE - 6:g} L{left + 2:g},{BASE - 6:g} Z", _tint(fill.base, 0.78), LW_DETAIL),
        _cracker(left + 48, low + 52, 38, form, crust, bits, f"{flavor}:a", -14),
        _cracker(left + 122, low + 42, 38, form, crust, bits, f"{flavor}:b", 10),
        _cracker(left + 84, BASE - 58, 42, form, crust, bits, f"{flavor}:c", 4),
        _lit(front, "flat"),
        *_title(left + 14, top + 34, w - 28, 84, label or "Crackers"),
        *_weight(left + 46, BASE - 26, pack_size),
        _dark(f"M{right - 12:g},{top + 18:g} L{right:g},{top + 16:g} L{right:g},{BASE - 4:g} L{right - 12:g},{BASE - 4:g} Z"),
        _gloss(f"M{left + 9:g},{top + 30:g} L{left + 9:g},{BASE - 24:g}", 5),
    ]  # fmt: skip
    for i in range(stack):  # the stack, seen from a little above
        x = 300 + (4 if i % 2 else -4)
        out.append(_cracker(x, BASE - 20 - i * 12, 58, form, crust, bits, f"{flavor}:{i}", 0, 0.34))
    out.append(_cracker(228, BASE - 36, 38, form, crust, bits, f"{flavor}:lean", -12))
    return [*out, "</g>"]


# -- tortilla chips --------------------------------------------------------------------------------


def _chip(color: str, dust: tuple[str, ...]) -> Piece:
    """A drawer of one tortilla chip: a bowed triangle, blistered and dusted."""

    def draw(rng: random.Random, i: int, x: float, y: float, r: float) -> str:
        tone = _shade(color, rng.uniform(0, 0.12))
        pts = [
            (r * 1.12 * k * math.cos(t), r * 1.12 * k * math.sin(t))
            for t, k in (
                (-math.pi / 2 + math.tau * n / 3, rng.uniform(0.94, 1.08)) for n in range(3)
            )
        ]
        mids = [
            ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            for a, b in ((pts[n], pts[(n + 1) % 3]) for n in range(3))
        ]
        d = f"M{pts[0][0] * 0.93 + mids[2][0] * 0.07:.1f},{pts[0][1] * 0.93 + mids[2][1] * 0.07:.1f} "
        for n in range(3):
            p, m, q = pts[n], mids[n], pts[(n + 1) % 3]
            d += f"Q{p[0]:.1f},{p[1]:.1f} {p[0] * 0.9 + m[0] * 0.1:.1f},{p[1] * 0.9 + m[1] * 0.1:.1f} "
            d += f"Q{m[0] * 1.24:.1f},{m[1] * 1.24:.1f} {q[0] * 0.9 + m[0] * 0.1:.1f},{q[1] * 0.9 + m[1] * 0.1:.1f} "
        d += "Z"
        blisters = [
            _path(
                _disc(r * a, r * b, r * s, r * s * 0.7),
                _tint(tone, 0.28),
                0.8,
                stroke=_shade(tone, 0.28),
            )
            for a, b, s in ((-0.2, 0.1, 0.16), (0.24, 0.2, 0.12), (0.02, -0.34, 0.12))
        ]
        rim = f'<path d="{d}" transform="translate(1.5 {r * 0.11:.1f})" fill="{_shade(tone, 0.42)}" stroke="none"/>'
        parts = [
            rim,
            *_solid(d, tone),
            *blisters,
            *_flecks(rng, r * 0.5, r * 0.46, dust, 14, r * 0.06),
        ]
        return _placed(x, y, rng.uniform(-60, 60), parts)

    return draw


def _crimp(x0: float, x1: float, y0: float, y1: float, color: str) -> list[str]:
    """A bag's heat seal between ``y0`` and its toothed edge ``y1``."""
    n, out = 26, 5 if y1 > y0 else -5
    teeth = " ".join(
        f"L{x0 + (x1 - x0) * i / n:.1f},{y1 + (out if i % 2 else 0):.1f}" for i in range(n + 1)
    )
    ribs = " ".join(
        f"M{x:.1f},{y0:.1f} L{x:.1f},{y1:.1f}"
        for x in (x0 + 8 + 9 * k for k in range(int((x1 - x0 - 10) / 9)))
    )
    return [_path(f"M{x0:g},{y0:g} {teeth} L{x1:g},{y0:g} Z", _shade(color, 0.16), LW_DETAIL), _stroke(ribs, INK, 1, 0.35)]  # fmt: skip


def tortilla_bag(paint: str, fill: Fill, label: str | None, flavor: str = "Lightly Salted Tortilla Chips",
                 pack_size: str = "100g") -> list[str]:  # fmt: skip
    """A filled foil bag with a window onto its chips, and a few of them at its foot."""
    color, dust = LOOKS["tortilla_bag"][flavor]
    top, half = {"100g": (72.0, 122.0), "200g": (48.0, 136.0), "400g": (28.0, 150.0)}[pack_size]
    rng = random.Random(f"tortilla:{flavor}:{pack_size}")
    a, b, y0, y1 = 200 - half, 200 + half, top + 20, BASE - 22
    body = (
        f"M{a:g},{y0:g} L{b:g},{y0:g} C{b + 10:g},{y0 + 60:g} {b + 18:g},{y1 - 90:g} {b + 2:g},{y1:g} "
        f"L{a - 2:g},{y1:g} C{a - 18:g},{y1 - 90:g} {a - 10:g},{y0 + 60:g} {a:g},{y0:g} Z"
    )
    wt, wb = top + 130, BASE - 44
    window = f"M200,{wt:g} Q206,{wt:g} 212,{wt + 10:g} L{b - 12:g},{wb - 8:g} Q{b - 6:g},{wb:g} {b - 18:g},{wb:g} L{a + 18:g},{wb:g} Q{a + 6:g},{wb:g} {a + 12:g},{wb - 8:g} L188,{wt + 10:g} Q194,{wt:g} 200,{wt:g} Z"
    draw = _chip(color, dust)
    foot = [(x, BASE - 20 + (4 if k % 2 else -4)) for k, x in enumerate((78, 138, 200, 262, 322))]
    return [
        LIGHT,
        _ground(200, 2 * half + 20),
        '<g class="snack-gap">',
        *_crimp(a, b, y0 + 2, top, fill.base),
        *_crimp(a, b, y1 - 2, BASE, fill.base),
        _path(body, paint, LW, ' class="bag"'),
        _stroke(f"M{a + 6:g},{y0 + 18:g} L{b - 6:g},{y0 + 18:g}", _tint(fill.base, 0.55), 5),
        f'<clipPath id="snackgap-chips-{pack_size}"><path d="{window}"/></clipPath>',
        _path(window, _shade(fill.base, 0.62), LW_DETAIL),
        f'<g clip-path="url(#snackgap-chips-{pack_size})">',
        *_heap(draw, rng, _rows_of(a + 14, b - 14, wt + 12, wb, 30), 34),
        "</g>",
        _stroke(window, _tint(fill.base, 0.6), 4),
        _lit(body, "pack"),
        *_title(a + 22, top + 46, 2 * half - 44, 78, label or "Tortilla Chips"),
        *_weight(b - 50, wt + 24, pack_size),
        _stroke(f"M{a + 24:g},{y0 + 4:g} Q{a + 30:g},{y0 + 26:g} {a + 20:g},{y0 + 44:g} M{b - 24:g},{y0 + 4:g} Q{b - 30:g},{y0 + 26:g} {b - 18:g},{y0 + 50:g} M{a + 20:g},{y1 - 4:g} Q{a + 24:g},{y1 - 20:g} {a + 14:g},{y1 - 36:g}", INK, 1.6, 0.4),
        _dark(f"M{b - 26:g},{y0:g} L{b:g},{y0:g} C{b + 10:g},{y0 + 60:g} {b + 18:g},{y1 - 90:g} {b + 2:g},{y1:g} L{b - 22:g},{y1:g} Q{b - 6:g},{(y0 + y1) / 2:g} {b - 26:g},{y0:g} Z"),
        _gloss(f"M{a + 8:g},{y0 + 34:g} Q{a - 2:g},{(y0 + y1) / 2:g} {a + 6:g},{y1 - 40:g}", 7),
        *_heap(draw, rng, foot, 32),
        "</g>",
    ]  # fmt: skip


# -- dried fruit -----------------------------------------------------------------------------------


def _fruit(looks: tuple[tuple[str, str], ...]) -> Piece:
    """A drawer of one piece of dried fruit, wrinkled as drying leaves it."""

    def draw(rng: random.Random, i: int, x: float, y: float, r: float) -> str:
        form, base = looks[i % len(looks)]
        color = _shade(base, rng.uniform(0, 0.1))
        dark, light = _shade(color, 0.3), _tint(color, 0.4)
        turn = rng.uniform(-50, 50)
        if form == "strip":
            d = f"M{-r * 1.35:.1f},{r * 0.2:.1f} C{-r * 1.1:.1f},{-r * 0.6:.1f} {-r * 0.2:.1f},{-r * 0.3:.1f} {r * 0.3:.1f},{-r * 0.52:.1f} C{r * 0.9:.1f},{-r * 0.74:.1f} {r * 1.5:.1f},{-r * 0.3:.1f} {r * 1.3:.1f},{r * 0.1:.1f} C{r * 0.9:.1f},{r * 0.5:.1f} {r * 0.2:.1f},{r * 0.22:.1f} {-r * 0.3:.1f},{r * 0.5:.1f} C{-r * 0.8:.1f},{r * 0.74:.1f} {-r * 1.5:.1f},{r * 0.6:.1f} {-r * 1.35:.1f},{r * 0.2:.1f} Z"
            marks = [_stroke(f"M{-r * 1.05:.1f},{r * k:.1f} Q{-r * 0.2:.1f},{r * (k - 0.28):.1f} {r:.1f},{r * (k - 0.3):.1f}", dark, 1.3, 0.7) for k in (0.1, 0.34)]  # fmt: skip
        elif form == "dimple":
            d = _disc(0, 0, r, r * 0.82)
            marks = [
                _path(_disc(r * 0.08, r * 0.02, r * 0.44, r * 0.3), _shade(color, 0.2), 1, stroke=dark),
                _stroke(" ".join(f"M{r * 0.52 * math.cos(t):.1f},{r * 0.4 * math.sin(t):.1f} L{r * 0.84 * math.cos(t + 0.2):.1f},{r * 0.68 * math.sin(t + 0.2):.1f}" for t in (k * math.tau / 9 for k in range(9))), dark, 1.3, 0.6),
            ]  # fmt: skip
        elif form == "berry":
            r *= 0.78
            d = "M" + " L".join(f"{r * k * math.cos(t):.1f},{r * 0.8 * k * math.sin(t):.1f}" for t, k in ((n * math.tau / 11, rng.uniform(0.84, 1.08)) for n in range(11))) + " Z"  # fmt: skip
            marks = [_stroke(f"M{-r * 0.6:.1f},{-r * 0.1:.1f} Q{-r * 0.1:.1f},{r * 0.3:.1f} {r * 0.6:.1f},{-r * 0.06:.1f} M{-r * 0.3:.1f},{r * 0.4:.1f} Q0,{r * 0.2:.1f} {r * 0.36:.1f},{r * 0.42:.1f} M{-r * 0.2:.1f},{-r * 0.5:.1f} L{r * 0.1:.1f},{-r * 0.16:.1f}", dark, 1.5, 0.8)]  # fmt: skip
        elif form == "ring":
            hole = f"M{r * 0.3:.1f},0 A{r * 0.3:.1f},{r * 0.26:.1f} 0 1 0 {-r * 0.3:.1f},0 A{r * 0.3:.1f},{r * 0.26:.1f} 0 1 0 {r * 0.3:.1f},0 Z"
            d = f"{_disc(0, 0, r, r * 0.88)} {hole}"
            marks = [_stroke(_disc(0, 0, r * 0.94, r * 0.82), "#b8502e", 2.4, 0.75), _stroke(" ".join(f"M{r * 0.42 * math.cos(t):.1f},{r * 0.38 * math.sin(t):.1f} L{r * 0.74 * math.cos(t):.1f},{r * 0.64 * math.sin(t):.1f}" for t in (k * math.tau / 10 for k in range(10))), dark, 1.1, 0.5)]  # fmt: skip
            body = [
                f'<path d="{d}" fill="{color}" fill-rule="evenodd" stroke="{_shade(color, 0.5)}" stroke-width="1.4"/>',
                *marks,
            ]
            shine = _stroke(
                f"M{-r * 0.6:.1f},{-r * 0.3:.1f} Q{-r * 0.34:.1f},{-r * 0.62:.1f} {r * 0.1:.1f},{-r * 0.66:.1f}",
                "#ffffff",
                2.2,
                0.7,
            )
            return _placed(x, y, turn, [*body, shine])
        elif form == "coin":
            d = _disc(0, 0, r * 0.92, r * 0.78)
            seeds = " ".join(
                f"M{r * 0.1 * math.cos(t):.1f},{r * 0.1 * math.sin(t):.1f} L{r * 0.3 * math.cos(t):.1f},{r * 0.26 * math.sin(t):.1f}"
                for t in (k * math.tau / 3 for k in range(3))
            )
            marks = [
                _stroke(_disc(0, 0, r * 0.66, r * 0.54), light, 2.4, 0.8),
                _stroke(seeds, _shade(color, 0.5), 2),
            ]
        elif form == "chunk":
            d = f"M{-r * 0.85:.1f},{-r * 0.3:.1f} L{-r * 0.3:.1f},{-r * 0.76:.1f} L{r * 0.74:.1f},{-r * 0.56:.1f} L{r * 0.9:.1f},{r * 0.3:.1f} L{r * 0.2:.1f},{r * 0.76:.1f} L{-r * 0.76:.1f},{r * 0.5:.1f} Z"
            marks = [
                _path(f"M{-r * 0.85:.1f},{-r * 0.3:.1f} L{-r * 0.3:.1f},{-r * 0.76:.1f} L{r * 0.74:.1f},{-r * 0.56:.1f} L{r * 0.22:.1f},{-r * 0.1:.1f} Z", light, 1, stroke=dark),
                _stroke(f"M{r * 0.22:.1f},{-r * 0.1:.1f} L{r * 0.2:.1f},{r * 0.7:.1f} M{-r * 0.5:.1f},{r * 0.0:.1f} L{-r * 0.44:.1f},{r * 0.46:.1f} M{-r * 0.14:.1f},{r * 0.04:.1f} L{-r * 0.1:.1f},{r * 0.56:.1f}", dark, 1.2, 0.7),
            ]  # fmt: skip
        else:  # a halved strawberry: its pale heart and its seeds
            d = f"M0,{r * 0.95:.1f} C{-r * 0.5:.1f},{r * 0.7:.1f} {-r:.1f},{-r * 0.1:.1f} {-r * 0.7:.1f},{-r * 0.6:.1f} Q{-r * 0.3:.1f},{-r * 0.9:.1f} 0,{-r * 0.62:.1f} Q{r * 0.3:.1f},{-r * 0.9:.1f} {r * 0.7:.1f},{-r * 0.6:.1f} C{r:.1f},{-r * 0.1:.1f} {r * 0.5:.1f},{r * 0.7:.1f} 0,{r * 0.95:.1f} Z"
            marks = [_path(f"M0,{r * 0.5:.1f} Q{-r * 0.4:.1f},0 0,{-r * 0.34:.1f} Q{r * 0.4:.1f},0 0,{r * 0.5:.1f} Z", _tint(color, 0.55), 1, stroke=_tint(color, 0.2)),
                     *(f'<ellipse cx="{r * a:.1f}" cy="{r * b:.1f}" rx="1.3" ry="2" fill="#f6dc8a"/>' for a, b in ((-0.5, -0.3), (0.5, -0.3), (-0.48, 0.06), (0.48, 0.06), (-0.28, 0.44), (0.28, 0.44)))]  # fmt: skip
        return _placed(x, y, turn, [*_solid(d, color), *marks])

    return draw


def fruit_pouch(paint: str, fill: Fill, label: str | None, flavor: str = "Dried Mango Slices",
                pack_size: str = "100g") -> list[str]:  # fmt: skip
    """A stand-up pouch with a zip and a round window, some of its fruit in front."""
    draw = _fruit(LOOKS["fruit_pouch"][flavor])
    top, half = {"100g": (72.0, 116.0), "250g": (48.0, 130.0), "500g": (28.0, 144.0)}[pack_size]
    rng = random.Random(f"fruit:{flavor}:{pack_size}")
    a, b = 200 - half, 200 + half
    body = (
        f"M{a + 8:g},{top:g} L{b - 8:g},{top:g} Q{b:g},{top:g} {b:g},{top + 8:g} L{b + 6:g},{BASE - 26:g} "
        f"Q{b + 6:g},{BASE - 4:g} {b - 18:g},{BASE - 4:g} Q200,{BASE + 8:g} {a + 18:g},{BASE - 4:g} "
        f"Q{a - 6:g},{BASE - 4:g} {a - 6:g},{BASE - 26:g} L{a:g},{top + 8:g} Q{a:g},{top:g} {a + 8:g},{top:g} Z"
    )
    cy, ry = (top + 122 + BASE - 40) / 2, (BASE - 40 - top - 122) / 2
    rx = half - 22
    window = _disc(200, cy, rx, ry)
    foot = [
        (x, BASE - 14 + (4 if k % 2 else -3)) for k, x in enumerate((92, 136, 180, 224, 268, 310))
    ]
    return [
        LIGHT,
        _ground(200, 2 * half + 16),
        '<g class="snack-gap">',
        _path(body, paint, LW, ' class="pouch"'),
        _path(f"M{a + 1:g},{top + 2:g} L{b - 1:g},{top + 2:g} L{b:g},{top + 16:g} L{a:g},{top + 16:g} Z", _shade(fill.base, 0.2), LW_DETAIL),
        _stroke(f"M{a + 6:g},{top + 26:g} L{b - 6:g},{top + 26:g} M{a + 6:g},{top + 31:g} L{b - 6:g},{top + 31:g}", _tint(fill.base, 0.6), 2),
        _path(f"M{a - 5:g},{BASE - 40:g} Q200,{BASE - 14:g} {b + 5:g},{BASE - 40:g} L{b + 6:g},{BASE - 26:g} Q{b + 6:g},{BASE - 4:g} {b - 18:g},{BASE - 4:g} Q200,{BASE + 8:g} {a + 18:g},{BASE - 4:g} Q{a - 6:g},{BASE - 4:g} {a - 6:g},{BASE - 26:g} Z", _shade(fill.base, 0.22), LW_DETAIL, ' class="gusset"'),
        f'<clipPath id="snackgap-fruit-{pack_size}"><path d="{window}"/></clipPath>',
        _path(window, _shade(fill.base, 0.55), LW_DETAIL),
        f'<g clip-path="url(#snackgap-fruit-{pack_size})">',
        *_heap(draw, rng, _rows_of(200 - rx, 200 + rx, cy - ry + 6, cy + ry, 25), 26),
        "</g>",
        _stroke(window, _tint(fill.base, 0.65), 5),
        _lit(body, "pack"),
        *_title(a + 18, top + 40, 2 * half - 36, 74, label or "Dried Fruit"),
        *_weight(b - 42, top + 130, pack_size),
        _dark(f"M{b - 20:g},{top + 2:g} L{b:g},{top + 8:g} L{b + 6:g},{BASE - 26:g} L{b - 18:g},{BASE - 6:g} Q{b - 2:g},{cy:g} {b - 20:g},{top + 2:g} Z"),
        _gloss(f"M{a + 10:g},{top + 44:g} L{a + 5:g},{BASE - 60:g}", 6),
        *_heap(draw, rng, foot, 24),
        "</g>",
    ]  # fmt: skip


# -- jerky -----------------------------------------------------------------------------------------


def _jerky(meat: str, flecks: tuple[str, ...]) -> Piece:
    """A drawer of one strip of jerky: torn edges, the grain of the meat and its seasoning."""

    def draw(rng: random.Random, i: int, x: float, y: float, r: float) -> str:
        color = _shade(meat, rng.uniform(0, 0.16))
        long, tall, n = r * 2.0, r * 0.52, 9
        over = [(-long + 2 * long * k / n, -tall * rng.uniform(0.74, 1.1)) for k in range(n + 1)]
        under = [(-a, tall * rng.uniform(0.74, 1.1)) for a, _ in over]
        d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in over + under) + " Z"
        grain = " ".join(
            f"M{-long * rng.uniform(0.7, 0.92):.1f},{tall * k:.1f} Q{rng.uniform(-10, 10):.1f},{tall * (k + rng.uniform(-0.3, 0.3)):.1f} {long * rng.uniform(0.7, 0.92):.1f},{tall * (k + 0.05):.1f}"
            for k in (-0.6, -0.3, 0.02, 0.34, 0.64)
        )
        parts = [
            f'<path d="{d}" transform="translate(1 {tall * 0.24:.1f})" fill="{_shade(color, 0.5)}" stroke="none"/>',
            *_solid(d, color),
            _stroke(grain, _shade(color, 0.36), 2, 0.75),
            _stroke(f"M{-long * 0.72:.1f},{-tall * 0.45:.1f} Q{-long * 0.2:.1f},{-tall * 0.66:.1f} {long * 0.36:.1f},{-tall * 0.44:.1f}", "#ffffff", 2.4, 0.4),
            *_flecks(rng, long * 0.84, tall * 0.7, flecks, 20, r * 0.07),
        ]  # fmt: skip
        return _placed(x, y, rng.uniform(-16, 16), parts)

    return draw


def jerky_pouch(paint: str, fill: Fill, label: str | None, flavor: str = "Original Beef Jerky",
                pack_size: str = "30g") -> list[str]:  # fmt: skip
    """A matt pouch with a hang hole, a wide window on its strips and two strips in front."""
    meat, flecks = LOOKS["jerky_pouch"][flavor]
    draw = _jerky(meat, flecks)
    top, half = {"30g": (64.0, 112.0), "75g": (44.0, 126.0), "150g": (28.0, 142.0)}[pack_size]
    rng = random.Random(f"jerky:{flavor}:{pack_size}")
    a, b = 200 - half, 200 + half
    body = _rect(a, top, 2 * half, BASE - 2 - top, 12)
    hang = f"M176,{top + 15:g} Q176,{top + 10:g} 181,{top + 10:g} L192,{top + 10:g} Q200,{top + 2:g} 208,{top + 10:g} L219,{top + 10:g} Q224,{top + 10:g} 224,{top + 15:g} Q224,{top + 20:g} 219,{top + 20:g} L181,{top + 20:g} Q176,{top + 20:g} 176,{top + 15:g} Z"
    wt, wb = top + 142, BASE - 42
    window = f"M{a + 16:g},{wt + 12:g} Q200,{wt - 14:g} {b - 16:g},{wt + 12:g} L{b - 16:g},{wb:g} Q200,{wb + 14:g} {a + 16:g},{wb:g} Z"
    spots = [
        (x + (18 if k % 2 else -18), wt + 8 + 23 * k)
        for k in range(int((wb - wt) / 23) + 2)
        for x in (200 - half * 0.62, 200 + half * 0.5)
    ]
    return [
        LIGHT,
        _ground(200, 2 * half + 8),
        '<g class="snack-gap">',
        _path(body, _shade(fill.base, 0.12), LW, ' class="pouch"'),
        _path(f"M{a + 1:g},{top + 30:g} L{b - 1:g},{top + 30:g} L{b - 1:g},{top + 130:g} L{a + 1:g},{top + 130:g} Z", paint, LW_DETAIL),
        _path(hang, "#ffffff", LW_DETAIL, ' class="hang-hole"'),
        _stroke(f"M{a + 5:g},{top + 27:g} L{b - 5:g},{top + 27:g}", _tint(fill.base, 0.55), 2.4),
        f'<clipPath id="snackgap-jerky-{pack_size}"><path d="{window}"/></clipPath>',
        _path(window, _shade(fill.base, 0.72), LW_DETAIL),
        f'<g clip-path="url(#snackgap-jerky-{pack_size})">',
        *_heap(draw, rng, spots, 38),
        "</g>",
        _stroke(window, _tint(fill.base, 0.5), 3.5),
        _lit(body, "pack"),
        *_title(a + 16, top + 38, 2 * half - 32, 84, label or "Jerky"),
        *_weight(200, top + 138, pack_size),
        _dark(f"M{b - 16:g},{top + 2:g} L{b - 4:g},{top + 4:g} L{b:g},{top + 14:g} L{b:g},{BASE - 14:g} L{b - 16:g},{BASE - 4:g} Z"),
        _gloss(f"M{a + 9:g},{top + 20:g} L{a + 9:g},{BASE - 40:g}", 5),
        draw(rng, 0, 132, BASE - 16, 38),
        draw(rng, 1, 262, BASE - 18, 40),
        "</g>",
    ]  # fmt: skip


# -- protein bars ----------------------------------------------------------------------------------


def _bar(x: float, y: float, w: float, h: float, color: str, label: str, size: str = "") -> str:
    """One wrapped bar, lying on its back: crimped ends, its name on a white panel, and its
    ``size`` under it when the bar is large enough to print one."""
    tall = h - 46 if size else h - 12
    d = f"M{x + 18:g},{y:g} L{x + w - 18:g},{y:g} Q{x + w - 10:g},{y + h / 2:g} {x + w - 18:g},{y + h:g} L{x + 18:g},{y + h:g} Q{x + 10:g},{y + h / 2:g} {x + 18:g},{y:g} Z"
    ends = []
    for near, far in ((x + 20, x), (x + w - 20, x + w)):
        teeth = " ".join(
            f"L{far + (0 if k % 2 else (5 if far > near else -5)):.1f},{y + 2 + (h - 4) * k / 10:.1f}"
            for k in range(11)
        )
        ends.append(
            _path(
                f"M{near:g},{y + 2:g} {teeth} L{near:g},{y + h - 2:g} Z",
                _shade(color, 0.2),
                LW_DETAIL,
            )
        )
        ends.append(_stroke(" ".join(f"M{near + (far - near) * k:.1f},{y + 6:g} L{near + (far - near) * k:.1f},{y + h - 6:g}" for k in (0.35, 0.65)), INK, 1, 0.4))  # fmt: skip
    return f'<g class="item">{"".join([*ends, _path(d, color, LW_DETAIL), _lit(d, "pack"), *_title(x + 46, y + (14 if size else 6), w - 92, tall, label, band=bool(size)), _dark(f"M{x + 16:g},{y + h * 0.84:g} L{x + w - 15:g},{y + h * 0.84:g} L{x + w - 18:g},{y + h:g} L{x + 18:g},{y + h:g} Z"), _gloss(f"M{x + 28:g},{y + 6:g} L{x + 42:g},{y + 6:g}", 4), *(_weight(x + w / 2, y + h - 17, size) if size else ())])}</g>'


def _naked(x: float, y: float, w: float, h: float, look: tuple, seed: str) -> list[str]:
    """The end of a bar out of its wrapper: its coat, and the bitten face with what is in it."""
    coat, inside, bits = look
    rng = random.Random(f"bar:{seed}")
    d = _rect(x, y, w, h, 14)
    ripples = " ".join(f"M{x + w * k:.1f},{y + 8:g} Q{x + w * k + 14:.1f},{y + h / 2:g} {x + w * k:.1f},{y + h - 8:g}" for k in (0.2, 0.4, 0.6))  # fmt: skip
    face = f"M{x + w * 0.74:.1f},{y + 1:g} Q{x + w * 0.66:.1f},{y + h * 0.17:.1f} {x + w * 0.76:.1f},{y + h * 0.33:.1f} Q{x + w * 0.66:.1f},{y + h * 0.5:.1f} {x + w * 0.76:.1f},{y + h * 0.67:.1f} Q{x + w * 0.66:.1f},{y + h * 0.84:.1f} {x + w * 0.74:.1f},{y + h - 1:g} L{x + w - 12:g},{y + h - 1:g} Q{x + w:g},{y + h:g} {x + w:g},{y + h - 14:g} L{x + w:g},{y + 14:g} Q{x + w:g},{y:g} {x + w - 12:g},{y + 1:g} Z"
    crumbs = _placed(
        x + w * 0.88, y + h / 2, 0, _flecks(rng, w * 0.09, h * 0.42, bits, 26, 5), "crumbs"
    )
    return [*_solid(d, coat, "flat"), _stroke(ripples, _tint(coat, 0.22), 4, 0.7), _path(face, inside, LW_DETAIL, stroke=_shade(inside, 0.5)), _lit(face, "flat"), crumbs]  # fmt: skip


def protein_bar(paint: str, fill: Fill, label: str | None, flavor: str = "Chocolate Brownie Protein Bars",
                pack_size: str = "60g") -> list[str]:  # fmt: skip
    """One wrapped bar over the bar itself, four wrapped bars in a pile, or a display box of twelve."""
    look, name, color = LOOKS["protein_bar"][flavor], label or "Protein Bars", fill.base
    if pack_size == "60g":  # the one bar in its wrapper, and what is inside it
        bar = _bar(32, 62, 336, 138, color, name, pack_size)
        bare = [
            '<g class="inside" transform="rotate(5 200 284)">',
            *_naked(44, 228, 312, 104, look, flavor),
            "</g>",
        ]
        return [LIGHT, _ground(204, 300), '<g class="snack-gap">', *bare,
                f'<g transform="rotate(-6 200 130)">{bar}</g>', "</g>"]  # fmt: skip
    if pack_size == "4 x 60g":
        rows = [(36, 268), (52, 194), (30, 120), (48, 46)]
        bars = [_bar(x, y, 320, 80, color, name) for x, y in rows]
        return [LIGHT, _ground(206, 320), '<g class="snack-gap">', *bars, "</g>"]
    lip, back = 196.0, 60.0
    front = f"M30,{lip:g} L370,{lip:g} L362,{BASE:g} L38,{BASE:g} Z"
    out = [
        LIGHT,
        _ground(200, 330),
        '<g class="snack-gap">',
        _path(f"M52,{back:g} Q52,{back - 14:g} 66,{back - 14:g} L334,{back - 14:g} Q348,{back - 14:g} 348,{back:g} L370,{lip:g} L30,{lip:g} Z", paint, LW, ' class="back"'),
        _dark(f"M300,{back - 12:g} L334,{back - 14:g} Q348,{back - 14:g} 348,{back:g} L370,{lip:g} L318,{lip:g} Z"),
        _word(pack_size, 200, back + 8, 200, 30, "#ffffff"),
    ]  # fmt: skip
    for row, (y, left, step, h) in enumerate(((94.0, 52.0, 50.0, 70.0), (136.0, 40.0, 54.0, 80.0))):
        for k in range(6):  # two rows of six, standing on end
            x, w = left + step * k, step - 5
            d = f"M{x:g},{y + 12:g} L{x + w:g},{y + 12:g} L{x + w:g},{y + h:g} L{x:g},{y + h:g} Z"
            teeth = " ".join(
                f"L{x + w * n / 8:.1f},{y + (0 if n % 2 else 4):.1f}" for n in range(9)
            )
            band = _path(
                f"M{x + 1:g},{y + 24:g} L{x + w - 1:g},{y + 24:g} L{x + w - 1:g},{y + 40:g} L{x + 1:g},{y + 40:g} Z",
                look[0],
                1,
            )
            crimp = _path(
                f"M{x:g},{y + 13:g} {teeth} L{x + w:g},{y + 13:g} Z", _shade(color, 0.28), LW_DETAIL
            )
            tone = _tint(color, 0.28 if row else 0.14)
            out.append(
                f'<g class="item">{crimp}{_path(d, tone, LW_DETAIL)}{band}{_lit(d, "pack")}</g>'
            )
    return [
        *out,
        _path(front, paint, LW, ' class="front"'),
        _lit(front, "flat"),
        *_title(62, lip + 20, 276, 112, name),
        _dark(f"M30,{lip + 138:g} L369,{lip + 138:g} L362,{BASE:g} L38,{BASE:g} Z"),
        _gloss(f"M46,{lip + 8:g} L300,{lip + 8:g}", 5),
        "</g>",
    ]


# -- protein powder --------------------------------------------------------------------------------


def _mound(cx: float, foot: float, half: float, tall: float, color: str, seed: str) -> list[str]:
    """A heap of powder: a soft peak, grains on it and a few loose at its foot."""
    rng = random.Random(f"powder:{seed}")
    d = f"M{cx - half:g},{foot:g} C{cx - half * 0.7:g},{foot - tall * 0.3:g} {cx - half * 0.4:g},{foot - tall * 0.9:g} {cx - half * 0.06:g},{foot - tall:g} C{cx + half * 0.3:g},{foot - tall * 1.02:g} {cx + half * 0.6:g},{foot - tall * 0.3:g} {cx + half:g},{foot:g} Q{cx:g},{foot + 10:g} {cx - half:g},{foot:g} Z"
    grains = _placed(
        cx,
        foot - tall * 0.3,
        0,
        _flecks(rng, half * 0.56, tall * 0.28, (_shade(color, 0.14), _tint(color, 0.5)), 46, 1.9),
        "grains",
    )
    slope = _stroke(
        f"M{cx - half * 0.3:g},{foot - tall * 0.56:g} Q{cx - half * 0.1:g},{foot - tall * 0.4:g} {cx - half * 0.16:g},{foot - tall * 0.12:g} M{cx + half * 0.16:g},{foot - tall * 0.7:g} Q{cx + half * 0.3:g},{foot - tall * 0.4:g} {cx + half * 0.5:g},{foot - tall * 0.16:g}",
        _shade(color, 0.18),
        3,
        0.8,
    )
    return [*_solid(d, color), slope, grains]  # fmt: skip


def protein_tub(paint: str, fill: Fill, label: str | None, flavor: str = "Chocolate Whey Protein Powder",
                pack_size: str = "500g") -> list[str]:  # fmt: skip
    """A dark tub under a ribbed screw lid, a wrapped label, and a scoop of powder in front."""
    powder = LOOKS["protein_tub"][flavor][0]
    top, half = {"500g": (72.0, 104.0), "1kg": (46.0, 116.0), "2kg": (28.0, 130.0)}[pack_size]
    cx, tub, foot = 42 + half, "#33363c", BASE - 12
    a, b, s = cx - half, cx + half, top + 54
    body = f"M{a + 8:g},{s - 8:g} Q{a:g},{s:g} {a:g},{s + 14:g} L{a:g},{foot - 10:g} Q{a:g},{foot:g} {a + 14:g},{foot + 4:g} Q{cx:g},{foot + 18:g} {b - 14:g},{foot + 4:g} Q{b:g},{foot:g} {b:g},{foot - 10:g} L{b:g},{s + 14:g} Q{b:g},{s:g} {b - 8:g},{s - 8:g} Z"
    wrap = f"M{a:g},{s + 20:g} Q{cx:g},{s + 40:g} {b:g},{s + 20:g} L{b:g},{foot - 18:g} Q{cx:g},{foot + 4:g} {a:g},{foot - 18:g} Z"
    lid = f"M{a + 4:g},{top + 12:g} L{a + 2:g},{s - 8:g} Q{cx:g},{s + 14:g} {b - 2:g},{s - 8:g} L{b - 4:g},{top + 12:g} Z"
    ribs = " ".join(
        f"M{cx + (half - 5) * math.sin(t):.1f},{top + 14 + 14 * math.cos(t):.1f} L{cx + (half - 3) * math.sin(t):.1f},{s - 9 + 18 * math.cos(t):.1f}"
        for t in (math.pi / 2 * k / 13 for k in range(-12, 13))
    )
    sx, sy = 300.0, BASE - 46
    scoop = f"M{sx - 44:g},{sy:g} L{sx - 34:g},{BASE - 10:g} Q{sx:g},{BASE + 6:g} {sx + 34:g},{BASE - 10:g} L{sx + 44:g},{sy:g} Z"
    return [
        LIGHT,
        _ground(206, 320),
        '<g class="snack-gap">',
        _path(body, tub, LW, ' class="tub"'),
        _path(wrap, paint, LW_DETAIL),
        _path(lid, _shade(fill.base, 0.45), LW, ' class="lid"'),
        _stroke(ribs, "#000000", 2, 0.35),
        _ellipse(cx, top + 12, half - 4, 15, _shade(fill.base, 0.28)),
        _stroke(f"M{cx - half + 20:g},{top + 10:g} Q{cx:g},{top - 6:g} {cx + half - 30:g},{top + 6:g}", "#ffffff", 3, 0.5),
        _lit(body, "pack"),
        _lit(lid, "pack"),
        *_title(a + 12, s + 42, 2 * half - 24, 100, label or "Protein Powder", 9),
        *_weight(a + 54, foot - 32, pack_size),
        _dark(f"M{b - 22:g},{s - 4:g} L{b - 8:g},{s - 8:g} Q{b:g},{s:g} {b:g},{s + 14:g} L{b:g},{foot - 10:g} L{b - 22:g},{foot + 6:g} Z"),
        _gloss(f"M{a + 9:g},{s + 34:g} L{a + 9:g},{foot - 30:g}", 6),
        *_mound(254, BASE - 2, 96, 64, powder, flavor),
        _path(f"M{sx + 34:g},{sy - 2:g} L{sx + 72:g},{sy - 34:g} Q{sx + 82:g},{sy - 38:g} {sx + 84:g},{sy - 26:g} L{sx + 44:g},{sy + 12:g} Z", _shade(fill.base, 0.1), LW_DETAIL, ' class="handle"'),
        *_mound(sx, sy + 4, 42, 34, powder, f"{flavor}:scoop"),
        _path(scoop, _tint(fill.base, 0.12), LW, ' class="scoop"'),
        _lit(scoop, "pack"),
        _stroke(f"M{sx - 40:g},{sy + 12:g} Q{sx:g},{sy + 20:g} {sx + 40:g},{sy + 12:g}", "#ffffff", 2, 0.5),
        "</g>",
    ]  # fmt: skip


#: The SKU fields each shape draws from, which ``grocery`` sets as its drawing params.
SKU_PARAMS = dict.fromkeys(LOOKS, ("flavor", "pack_size"))

register(
    {
        "cracker_box": cracker_box,
        "tortilla_bag": tortilla_bag,
        "fruit_pouch": fruit_pouch,
        "jerky_pouch": jerky_pouch,
        "protein_bar": protein_bar,
        "protein_tub": protein_tub,
    }
)
