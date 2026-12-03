"""Plain goods for the retail drawing kit (gen#34): small products of the breadth tier.

==============  ==========================================  ==============================
shape           draws                                       params
==============  ==========================================  ==============================
picture_hook    a card of ``count`` hooks under a blister,  pins (1, 2), count
                each a plate with its pin or pins
plant_pot       a tapered pot on its saucer, the rim        finish (plain, glazed)
                proud of the body
battery         a card of ``count`` cells standing under a  cell (AA, AAA), count
                blister, each with its band and tip
==============  ==========================================  ==============================

Each is drawn as it is sold, large, lit from the upper left and shaded on its right, on a ground
shadow (gen#1212): a pot fills the product area, and a pack of hooks or cells is the card it
hangs on in the shop, its own ``count`` of items on it (so :mod:`pack_copies` lays out no copies).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    PAPER,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: A cell's width and height in sheet units, in the proportion of its real size (IEC 60086).
CELLS = {"AA": (84, 290), "AAA": (60, 256)}
#: The card a pack hangs on: its box, the header the hang slot is cut in and the blister's box.
CARD = (66, 42, 268, 304)
HEADER = 60
BLISTER = (80, 112, 240, 222)


def _card(fill: Fill) -> list[str]:
    """The backing card in a pale tone of the accent, its header in the accent with a hang slot,
    and its shade down the right edge."""
    x, y, w, h = CARD
    return [
        ground_shadow.ellipse(204, 350, 140, 8),
        _rect(x, y, w, h, _tint(fill.accent, 0.82), 12),
        _rect(x, y, w, HEADER, fill.accent, 12),
        _rect(170, y + 18, 60, 14, PAPER, 7, LW_DETAIL),
        _dim(f"M{x + w - 22},{y + 6} L{x + w - 2},{y + 6} L{x + w - 2},{y + h - 6} "
             f"L{x + w - 22},{y + h - 6} Z", 0.12),
    ]  # fmt: skip


def _blister() -> list[str]:
    """The clear blister over the items: a pale film and its gloss."""
    x, y, w, h = BLISTER
    return [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#ffffff" '
        f'fill-opacity="0.22" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _highlight(f"M{x + 18},{y + 22} L{x + 18},{y + h - 22}", 6, 0.6),
    ]


def _grid(n: int, rows: int) -> list[tuple[int, int]]:
    """(row, column) of each of ``n`` items laid in ``rows`` rows, the top row the fuller."""
    per = -(-n // rows)
    return [(i // per, i % per) for i in range(n)]


def _hook(paint: str, fill: Fill, pins: int, x: float, y: float, k: float) -> str:
    """One picture hook, scaled ``k`` with its plate's top left at (x, y): a plate that curls out
    into a hook, lit on its left and shaded on its right, and ``pins`` slanted pins through it."""
    parts = [
        _path(
            "M150,70 C150,50 250,50 250,70 L250,190 C250,270 240,320 200,330 "
            "C160,340 130,310 136,270 L164,274 C160,296 176,306 196,300 "
            "C216,294 222,250 222,190 L178,190 L150,190 Z",
            paint,
        ),
        _dim("M222,66 L250,70 L250,190 C250,270 240,320 200,330 L196,300 "
             "C216,294 222,250 222,190 Z", 0.2),
        _lit("M156,72 L176,64 L176,186 L156,186 Z", 0.35),
    ]  # fmt: skip
    for i in range(pins):
        py = 110 + (0 if pins == 1 else i * 44)
        parts += [
            _ell(200, py, 11, 11, _shade(fill.base, 0.3)),
            _line(f"M204,{py - 4} L288,{py - 46}", 6),
        ]
    body = "".join(parts)
    return (
        f'<g class="hook" transform="translate({x - 136 * k:.1f} {y - 50 * k:.1f}) '
        f'scale({k:.4f})">{body}</g>'
    )


def picture_hook(
    paint: str, fill: Fill, label: str | None, pins: str = "1", count: str = "1"
) -> list[str]:
    """A card of ``count`` picture hooks under a blister, in two rows from four hooks up, each a
    plate that curls out into a hook with ``pins`` slanted pins through it."""
    n, p = int(count), int(pins)
    rows = 1 if n < 4 else 2
    per = -(-n // rows)
    bx, by, bw, bh = BLISTER
    k = min((bw - 24) / per / 156, (bh - 24) / rows / 292)
    out = _card(fill)
    for r, c in _grid(n, rows):
        cells = per if r < rows - 1 or n % per == 0 else n % per
        x0 = bx + (bw - cells * 156 * k) / 2 + c * 156 * k
        y0 = by + (bh - rows * 292 * k) / 2 + r * 292 * k
        out.append(_hook(paint, fill, p, x0, y0, k))
    return _label(out + _blister(), label)


def plant_pot(paint: str, fill: Fill, label: str | None, finish: str = "plain") -> list[str]:
    """A plant pot as wide as the product area: the rim in a lighter tone, the tapered body lit on
    its left and shaded on its right and under the rim, and the saucer; ``glazed`` adds a shine
    and a band."""
    out = [
        ground_shadow.ellipse(200, 350, 156, 8),
        _path("M64,322 L336,322 L324,346 L76,346 Z", _shade(fill.base, 0.3)),
        _path("M60,100 L98,326 C140,340 260,340 302,326 L340,100 Z", paint),
        _dim("M250,100 L340,100 L302,326 C284,332 266,335 240,337 Z", 0.2),
        _dim("M60,100 L340,100 L337,120 L63,120 Z", 0.22),
        _lit("M84,120 L124,120 L148,332 L112,328 Z", 0.3),
        _rect(40, 48, 320, 56, _tint(fill.base, 0.14), 8),
        _lit("M48,56 L110,56 L110,96 L48,96 Z", 0.3),
        _dim("M300,52 L356,52 L356,100 L300,100 Z", 0.18),
        _ell(200, 52, 152, 10, _shade(fill.base, 0.55), LW_DETAIL),
    ]
    if finish == "glazed":
        out += [
            _line("M80,226 C150,250 250,250 320,226", 3),
            _highlight("M102,140 L128,310", 10, 0.55),
            _highlight("M60,62 L120,62", 7, 0.55),
        ]
    return _label(out, label)


def _cell(paint: str, fill: Fill, cell: str, x: float, y: float, w: float, h: float) -> str:
    """One cell standing in the box (x, y, w, h): the body, its band, the raised positive tip, a
    highlight down its left and a shade down its right."""
    parts = [
        _rect(x, y + h * 0.05, w, h * 0.95, paint, w * 0.12),
        _rect(x, y + h * 0.05, w, h * 0.32, _tint(fill.base, 0.65), w * 0.12, LW_DETAIL),
        _rect(x + w * 0.3, y, w * 0.4, h * 0.07, "#b9bcc2", 3, LW_DETAIL),
        _dim(f"M{x + w * 0.7:.1f},{y + h * 0.06:.1f} L{x + w - 2:.1f},{y + h * 0.06:.1f} "
             f"L{x + w - 2:.1f},{y + h - 2:.1f} L{x + w * 0.7:.1f},{y + h - 2:.1f} Z", 0.3),
        _highlight(f"M{x + w * 0.22:.1f},{y + h * 0.12:.1f} L{x + w * 0.22:.1f},{y + h - 10:.1f}",
                   max(2.0, w * 0.08), 0.5),
    ]  # fmt: skip
    return f'<g class="cell" data-cell="{cell}">{"".join(parts)}</g>'


def battery(
    paint: str, fill: Fill, label: str | None, cell: str = "AA", count: str = "1"
) -> list[str]:
    """A card of ``count`` cells standing side by side under a blister, each as tall as the
    blister lets a cell of its size (``cell``) stand, with its band and positive tip."""
    n = int(count)
    w0, h0 = CELLS[cell]
    bx, by, bw, bh = BLISTER
    gap = 8
    h = bh - 28
    w = min(w0 * h / h0, (bw - 24 - gap * (n - 1)) / n)
    h = min(h, h0 * w / w0)
    x0 = bx + (bw - n * w - gap * (n - 1)) / 2
    y0 = by + (bh - h) / 2
    out = _card(fill)
    out += [_cell(paint, fill, cell, x0 + i * (w + gap), y0, w, h) for i in range(n)]
    return _label(out + _blister(), label)


SHAPES = {"picture_hook": picture_hook, "plant_pot": plant_pot, "battery": battery}
register(SHAPES)
