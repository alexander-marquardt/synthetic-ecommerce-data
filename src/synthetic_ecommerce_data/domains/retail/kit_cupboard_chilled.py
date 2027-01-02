"""The ready-made pastry and the filled pasta (gen#1517), shaded as :mod:`kit_cupboard`'s packs are.

=================  ====================================================  ===================
shape              draws                                                 params
=================  ====================================================  ===================
pastry_roll        a sleeved roll, its sheet run out over the worktop    flavor, pack_size
filled_pasta_tray  the filled pasta in a tray under film                 flavor, pack_size
=================  ====================================================  ===================
"""

# ruff: noqa: E501 -- one SVG path reads better on one line than wrapped.

from __future__ import annotations

import math
import random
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
#: pastry_roll: (form, dough, flecks); filled_pasta_tray: (form, dough, filling's flecks).
CHILLED_LOOKS: dict[str, dict[str, tuple]] = {
    "pastry_roll": {
        "Puff Pastry": ("layered", "#f4e6c4", ""),
        "All Butter Puff Pastry": ("layered", "#f6dc98", ""),
        "Shortcrust Pastry": ("plain", "#efdcae", ""),
        "Sweet Shortcrust Pastry": ("plain", "#f2d8a0", "#ffffff"),
        "Filo Pastry": ("sheets", "#faf4e2", ""),
        "Wholemeal Shortcrust Pastry": ("plain", "#cfa878", "#8a5c34"),
        "Chocolate Shortcrust Pastry": ("plain", "#6e4228", "#3e2212"),
        "Gluten Free Puff Pastry": ("layered", "#f0e4d0", "#cbb48a"),
    },
    "filled_pasta_tray": {
        "Spinach & Ricotta Tortellini": ("tortellini", "#9cb85a", ("#3f7a34", "#fbf8e8")),
        "Four Cheese Ravioli": ("ravioli", "#f4d470", ("#fdf0b8", "#f0b83a")),
        "Mushroom Ravioli": ("ravioli", "#ecd090", ("#8a6a4a", "#5c4430")),
        "Beef Ragu Tortellini": ("tortellini", "#f2cc68", ("#a8381e", "#7a2a18")),
        "Chicken & Basil Tortellini": ("tortellini", "#f6dc8c", ("#4a8a3a", "#f4e4c8")),
        "Tomato & Mozzarella Ravioli": ("ravioli", "#ec9a5c", ("#d0341e", "#fdf8ec")),
        "Butternut Squash & Sage Ravioli": ("ravioli", "#f0b048", ("#d9781e", "#5a7a44")),
        "Salmon & Dill Ravioli": ("ravioli", "#f6e0a0", ("#f0846a", "#4a8a4a")),
    },
}


def _stroke(d: str, color: str, width: float) -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round"/>'


def _fleck(x: float, y: float, rx: float, ry: float, color: str, turn: float) -> str:
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{color}" transform="rotate({turn:.0f} {x:.1f} {y:.1f})"/>'


# -- pastry ----------------------------------------------------------------------------------------


def label_rows(label: str, width: float, height: float) -> tuple[list[str], float]:
    """``label`` in the one to three rows of whole words that print it largest in a box, and the
    size of its letters. No row ends on "&"."""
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
        if any(row.endswith("&") for row in rows):
            continue
        size = min(height / (1.08 * len(rows)), width / (0.7 * max(map(len, rows))))
        if size >= best[1]:  # of two breaks at one size, the later keeps the flavor together
            best = (rows, size)
    return best


def label_panel(x: float, y: float, w: float, h: float, label: str, most: float) -> list[str]:
    """A white panel with the flavor and the product in rows of at most ``most``, the range name
    under them and a band of the flavor's color."""
    marks, cx = kit._MARKS, x + w / 2
    low, rows_low = y + h - 5, y + h - 25
    rows, size = label_rows(label, w - 10, rows_low - y - 4)
    size = min(size, most)
    top = (y + 4 + rows_low - size * 1.08 * len(rows)) / 2
    out = [
        f'<rect class="label" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="6" fill="#ffffff" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
    ]
    out += [
        f'<text x="{cx:g}" y="{top + size * (0.9 + 1.08 * k):.1f}" font-family="{FONT}" font-weight="700" font-size="{size:.1f}" text-anchor="middle" fill="{INK}">{escape(row)}</text>'
        for k, row in enumerate(rows)
    ]
    if line := marks.get("line"):
        out.append(_word(line, cx, low - 12, w - 10, 11, "#5a5f66"))
    if chips := marks.get("chips"):
        colors = chips.split(",")
        step = (w - 10) / len(colors)
        out += [
            f'<rect x="{x + 5 + k * step:.1f}" y="{low - 5:g}" width="{step:.1f}" height="6" fill="{c}" stroke="{INK}" stroke-width="1"/>'
            for k, c in enumerate(colors)
        ]
    return out


def _rolled(y: float, r: float, left: float, right: float, dough: str) -> list[str]:
    """A roll of pastry lying across the picture, the spiral of its sheet at the right end."""
    edge = _shade(dough, 0.5)
    spiral = " L".join(
        f"{right + 0.36 * r * 0.9 * t * math.cos(20 * t):.1f},{y + r * 0.9 * t * math.sin(20 * t):.1f}"
        for t in (k / 70 for k in range(4, 71))
    )
    return [
        _path(f"M{left:g},{y - r:g} L{right:g},{y - r:g} L{right:g},{y + r:g} L{left:g},{y + r:g} Q{left - r * 0.4:g},{y:g} {left:g},{y - r:g} Z", dough, LW, ' class="roll"'),
        _dark(f"M{left - r * 0.16:g},{y + r * 0.4:g} L{right:g},{y + r * 0.4:g} L{right:g},{y + r:g} L{left:g},{y + r:g} Z"),
        _gloss(f"M{left + 10:g},{y - r * 0.55:g} L{right - 14:g},{y - r * 0.55:g}", 6),
        _ellipse(right, y, r * 0.38, r, _shade(dough, 0.06)),
        _stroke(f"M{spiral}", edge, 2.4),
    ]  # fmt: skip


def pastry_roll(paint: str, fill: Fill, label: str | None, flavor: str = "Puff Pastry",
                pack_size: str = "320g") -> list[str]:  # fmt: skip
    """A rolled sheet of pastry in its printed sleeve, its end run out flat in front. A larger pack
    is a thicker roll."""
    form, dough, flecks = CHILLED_LOOKS["pastry_roll"][flavor]
    r = {"320g": 44.0, "375g": 52.0, "500g": 62.0}[pack_size]
    edge = _shade(dough, 0.5)
    sheet = BASE - 158
    left, right = 52.0, 340.0
    out = [_ground(200, 322), '<g class="cupboard">']
    paper = f"M44,{sheet - 6:g} L352,{sheet - 6:g} L372,{BASE - 2:g} L28,{BASE - 2:g} Z"
    out.append(_path(paper, "#f6f4ee", LW_DETAIL, ' class="paper"', "#a8a298"))
    layers = {"layered": 4, "plain": 2, "sheets": 5}[form]
    for k in range(layers):  # the sheet's edge: the leaves of a puff, the thin sheets of a filo
        dy = 3.6 * (layers - 1 - k)
        slip = 5 * (layers - 1 - k) if form == "sheets" else 0
        tone = _shade(dough, 0.12 if k % 2 == 0 and k < layers - 1 else 0)
        d = f"M{left + 2:g},{sheet - 8:g} L{right - 4:g},{sheet - 8:g} L{right + 16 - slip:g},{BASE - 22 + dy:g} L{left - 16 + slip:g},{BASE - 22 + dy:g} Z"
        out.append(_path(d, tone, LW_DETAIL, "", edge))
    if form == "sheets":  # a corner turned back, thin enough to show the sheet below
        out.append(
            _path(
                f"M{right + 15:g},{BASE - 22:g} L{right - 62:g},{BASE - 22:g} Q{right - 34:g},{BASE - 66:g} {right + 6:g},{BASE - 88:g} Z",
                _shade(dough, 0.1),
                LW_DETAIL,
                "",
                edge,
            )
        )
    rng = random.Random(f"pastry:{flavor}")
    for _ in range(70 if flecks else 0):
        v = rng.random()
        x = 200 + rng.uniform(-1, 1) * (136 + 14 * v)
        out.append(_fleck(x, sheet + 128 * v, 3.2, 1.8, flecks, rng.uniform(-60, 60)))
    if form == "layered":  # the faint folds of the lamination
        for k in range(1, 4):
            y = sheet + 34 * k
            out.append(
                _stroke(
                    f"M{left - 2 - 3 * k:g},{y:g} Q200,{y + 7:g} {right + 2 + 3 * k:g},{y:g}",
                    _shade(dough, 0.12),
                    2.4,
                )
            )
    if form == "plain":  # a round cut from it, and the prick of a fork
        out.append(
            f'<ellipse cx="248" cy="{sheet + 84:g}" rx="58" ry="32" fill="{_tint(dough, 0.12)}" stroke="{_shade(dough, 0.35)}" stroke-width="2.4" stroke-dasharray="9 5"/>'
        )
        out += [
            _fleck(112 + 18 * k, sheet + 74 + 20 * n, 2.6, 2.2, _shade(dough, 0.45), 0)
            for k in range(4)
            for n in range(3)
        ]
    out.append(
        _gloss(f"M{left + 6:g},{sheet + 30:g} L{left - 4:g},{BASE - 50:g}", 6),
    )
    mid = sheet - r + 14
    out += _rolled(mid, r, left, right, dough)
    x0, x1 = 92.0, 296.0
    sleeve = f"M{x0:g},{mid - r - 3:g} L{x1:g},{mid - r - 3:g} Q{x1 + 14:g},{mid:g} {x1:g},{mid + r + 3:g} L{x0:g},{mid + r + 3:g} Q{x0 - 14:g},{mid:g} {x0:g},{mid - r - 3:g} Z"
    return [
        *out,
        _path(sleeve, paint, LW, ' class="sleeve"'),
        _dark(f"M{x0 - 5:g},{mid + r * 0.45:g} L{x1 + 5:g},{mid + r * 0.45:g} L{x1:g},{mid + r + 3:g} L{x0:g},{mid + r + 3:g} Z"),
        *label_panel(x0 + 8, mid - 33, x1 - x0 - 16, 66, label or "Pastry", 36),
        _gloss(f"M{x0 + 6:g},{mid - r + 7:g} L{x1 - 12:g},{mid - r + 7:g}", 4),
        "</g>",
    ]  # fmt: skip


# -- filled pasta ----------------------------------------------------------------------------------


def _ravioli(x: float, y: float, r: float, dough: str, filling: tuple[str, str], seed: str) -> str:
    """A square of pasta with a pinked edge, domed over its filling."""
    edge, teeth = _shade(dough, 0.5), 7
    step = 2 * r / teeth
    sides = []
    for dx, dy, ox, oy in ((1, 0, -1, -1), (0, 1, 1, -1), (-1, 0, 1, 1), (0, -1, -1, 1)):
        for k in range(teeth):
            px, py = x + ox * r + dx * step * k, y + oy * r + dy * step * k
            sides.append(f"{px:.1f},{py:.1f}")
            sides.append(f"{px + dx * step / 2 - dy * 4:.1f},{py + dy * step / 2 + dx * 4:.1f}")
    rng = random.Random(f"ravioli:{seed}")
    spots = [
        _fleck(
            x + rng.uniform(-0.42, 0.42) * r,
            y + rng.uniform(-0.42, 0.42) * r,
            r * 0.12,
            r * 0.08,
            filling[k % 2],
            rng.uniform(-60, 60),
        )
        for k in range(12)
    ]
    q = r * 0.66
    dome = f"M{x - q:g},{y - q * 0.7:g} Q{x - q:g},{y - q:g} {x - q * 0.7:g},{y - q:g} L{x + q * 0.7:g},{y - q:g} Q{x + q:g},{y - q:g} {x + q:g},{y - q * 0.7:g} L{x + q:g},{y + q * 0.7:g} Q{x + q:g},{y + q:g} {x + q * 0.7:g},{y + q:g} L{x - q * 0.7:g},{y + q:g} Q{x - q:g},{y + q:g} {x - q:g},{y + q * 0.7:g} Z"
    return "".join([
        '<g class="item">',
        _path("M" + " L".join(sides) + " Z", dough, LW_DETAIL, "", edge),
        _path(dome, _tint(dough, 0.28), 1.8, "", _shade(dough, 0.3)),
        *spots,
        _dark(f"M{x + q:g},{y - q * 0.7:g} L{x + q:g},{y + q * 0.7:g} Q{x + q:g},{y + q:g} {x + q * 0.7:g},{y + q:g} L{x - q * 0.7:g},{y + q:g} Q{x + q * 0.66:g},{y + q * 0.66:g} {x + q:g},{y - q * 0.7:g} Z"),
        _gloss(f"M{x - q * 0.7:g},{y - q * 0.2:g} Q{x - q * 0.7:g},{y - q * 0.7:g} {x - q * 0.1:g},{y - q * 0.74:g}", r * 0.09),
        "</g>",
    ])  # fmt: skip


def _tortellini(x: float, y: float, r: float, dough: str, filling: tuple[str, str], turn: float) -> str:  # fmt: skip
    """A filled half moon wrapped into a ring, its fold standing up and its ends crossed in front."""
    edge, dark = _shade(dough, 0.5), _shade(dough, 0.2)
    fold = f"M{x - r * 0.9:g},{y - r * 0.05:g} Q{x - r * 0.6:g},{y - r * 1.12:g} {x:g},{y - r * 1.05:g} Q{x + r * 0.6:g},{y - r * 1.12:g} {x + r * 0.9:g},{y - r * 0.05:g} Q{x:g},{y - r * 0.5:g} {x - r * 0.9:g},{y - r * 0.05:g} Z"
    ring = f"M{x - r:g},{y + r * 0.1:g} C{x - r:g},{y - r * 0.75:g} {x + r:g},{y - r * 0.75:g} {x + r:g},{y + r * 0.1:g} C{x + r:g},{y + r * 0.7:g} {x + r * 0.5:g},{y + r * 0.95:g} {x + r * 0.1:g},{y + r * 0.85:g} L{x - r * 0.1:g},{y + r * 0.85:g} C{x - r * 0.5:g},{y + r * 0.95:g} {x - r:g},{y + r * 0.7:g} {x - r:g},{y + r * 0.1:g} Z"
    knot = f"M{x - r * 0.3:g},{y + r * 0.38:g} L{x + r * 0.26:g},{y + r * 0.34:g} L{x + r * 0.36:g},{y + r * 0.92:g} Q{x:g},{y + r * 1.1:g} {x - r * 0.26:g},{y + r * 0.9:g} Z"
    shown = [
        _fleck(x + a * r, y + b * r, r * 0.13, r * 0.09, filling[k % 2], 25 * k)
        for k, (a, b) in enumerate(
            ((-0.7, 0.0), (-0.6, 0.36), (-0.42, -0.2), (0.44, -0.2), (0.62, 0.32), (0.74, 0.04))
        )  # fmt: skip
    ]
    return "".join([
        f'<g class="item" transform="rotate({turn:g} {x:g} {y:g})">',
        _path(fold, dark, LW_DETAIL, "", edge),
        _path(ring, dough, LW_DETAIL, "", edge),
        *shown,
        _dark(f"M{x + r * 0.66:g},{y - r * 0.34:g} Q{x + r * 1.05:g},{y:g} {x + r * 0.9:g},{y + r * 0.5:g} Q{x + r * 0.6:g},{y + r * 0.9:g} {x + r * 0.3:g},{y + r * 0.86:g} Q{x + r * 0.86:g},{y + r * 0.3:g} {x + r * 0.66:g},{y - r * 0.34:g} Z"),
        f'<ellipse cx="{x:g}" cy="{y + r * 0.16:g}" rx="{r * 0.3:g}" ry="{r * 0.18:g}" fill="{_shade(dough, 0.5)}" stroke="{edge}" stroke-width="1.8"/>',
        _path(knot, _tint(dough, 0.2), 1.8, "", edge),
        _gloss(f"M{x - r * 0.82:g},{y:g} Q{x - r * 0.72:g},{y - r * 0.32:g} {x - r * 0.3:g},{y - r * 0.4:g}", r * 0.1),
        "</g>",
    ])  # fmt: skip


def filled_pasta_tray(paint: str, fill: Fill, label: str | None, flavor: str = "Four Cheese Ravioli",
                      pack_size: str = "250g") -> list[str]:  # fmt: skip
    """The pasta in a pale tray under film, a printed band across its foot; a larger pack is a taller
    tray with a row more."""
    form, dough, filling = CHILLED_LOOKS["filled_pasta_tray"][flavor]
    top, rows, cols = {"250g": (106.0, 2, 4), "300g": (74.0, 3, 5), "600g": (34.0, 4, 5)}[pack_size]
    foot = 262.0
    left, right = 56.0, 344.0
    out = [
        _ground(200, 322),
        '<g class="cupboard">',
        _path(f"M{left + 20:g},{top:g} L{right - 20:g},{top:g} Q{right:g},{top:g} {right:g},{top + 20:g} L{right:g},{BASE - 12:g} Q{right:g},{BASE:g} {right - 12:g},{BASE:g} L{left + 12:g},{BASE:g} Q{left:g},{BASE:g} {left:g},{BASE - 12:g} L{left:g},{top + 20:g} Q{left:g},{top:g} {left + 20:g},{top:g} Z", "#e4eaec", LW, ' class="tray"'),
        _path(f"M{left + 22:g},{top + 10:g} L{right - 22:g},{top + 10:g} Q{right - 10:g},{top + 10:g} {right - 10:g},{top + 22:g} L{right - 10:g},{foot:g} L{left + 10:g},{foot:g} L{left + 10:g},{top + 22:g} Q{left + 10:g},{top + 10:g} {left + 22:g},{top + 10:g} Z", _shade(dough, 0.42), LW_DETAIL),
    ]  # fmt: skip
    wide, tall = (right - left - 24) / cols, (foot - top - 14) / rows
    r = min(wide, tall) / 2 * (0.9 if form == "ravioli" else 0.92)
    for k in range(rows * cols):
        row, col = divmod(k, cols)
        x, y = left + 12 + wide * (col + 0.5), top + 12 + tall * (row + 0.5)
        if form == "ravioli":
            out.append(_ravioli(x, y, r, dough, filling, f"{flavor}:{k}"))
        else:
            out.append(
                _tortellini(x, y, r, dough, filling, (-14, 10, 22, -6, 16)[(k * 3 + row) % 5])
            )
    return [
        *out,
        _path(f"M{left:g},{foot:g} L{right:g},{foot:g} L{right:g},{BASE - 12:g} Q{right:g},{BASE:g} {right - 12:g},{BASE:g} L{left + 12:g},{BASE:g} Q{left:g},{BASE:g} {left:g},{BASE - 12:g} Z", paint, LW, ' class="band"'),
        *label_panel(84, foot + 8, 232, 72, label or "Filled Pasta", 38),
        _dark(f"M{right - 30:g},{foot:g} L{right:g},{foot:g} L{right:g},{BASE - 12:g} Q{right:g},{BASE:g} {right - 12:g},{BASE:g} L{right - 36:g},{BASE:g} Z"),
        _gloss(f"M{left + 44:g},{top + 16:g} L{left + 16:g},{top + 62:g}", 7),
        _gloss(f"M{right - 18:g},{top + 30:g} L{right - 40:g},{top + 66:g}", 5),
        "</g>",
    ]  # fmt: skip


register({"pastry_roll": pastry_roll, "filled_pasta_tray": filled_pasta_tray})
