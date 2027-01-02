"""A socket set in its open molded case, with every socket, ratchet, extension bar and adaptor its
record counts (gen#1195). See :mod:`boxed_looks`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit_boxed_parts as parts
from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as pouch
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

STEEL = "#ccd1d7"
BED = "#2f3338"
#: The bed the sockets stand in: its left, top, right and foot.
WELL = (46.0, 172.0, 356.0, 342.0)


def _socket(r: float) -> list[str]:
    """A socket standing in its hole, seen from above: a chrome wall round a six-sided mouth."""
    mouth = parts.poly(
        *[(r * 0.6 * math.cos(a), r * 0.6 * math.sin(a)) for a in (math.tau * i / 6 for i in range(6))]
    )  # fmt: skip
    return [
        _path(parts.oval(1, 2.4, r + 1.6, r + 1.6), "#15181b", 0.8),
        *parts.rounded(parts.oval(0, 0, r, r), STEEL, 1.5),
        _path(mouth, "#3a4047", 1.1),
        _highlight(f"M{-r * 0.8:.1f},{-r * 0.1:.1f} Q{-r * 0.7:.1f},{-r * 0.75:.1f} {r * 0.05:.1f},{-r * 0.8:.1f}", 1.5, 0.95),
    ]  # fmt: skip


def _ratchet(grip: str) -> list[str]:
    """A ratchet lying from its head at the origin to the right, 190 long."""
    handle = pouch.box(98, -10, 190, 10, 9)
    return [
        f'<g transform="translate(2 4)">{_dim("M-20,0 L0,-20 L22,-7 L190,-9 L190,9 L22,7 L0,20 Z", 0.4)}</g>',
        *parts.shaded("M12,-7 L104,-6 L104,6 L12,7 Z", STEEL, 1.6),
        *parts.rounded("M-20,0 Q-20,-20 0,-20 Q18,-19 26,-7 L26,7 Q18,19 0,20 Q-20,20 -20,0 Z", STEEL, 1.8),
        _path(parts.oval(-1, 0, 11, 11), _shade(STEEL, 0.22), 1.4),
        _path(pouch.box(-6, -5, 4, 5, 1), _tint(STEEL, 0.4), 1.2),
        *pouch.cloth(handle, grip, 1.8),
        _line("M112,-9 L112,9 M122,-9 L122,9 M132,-9 L132,9 M142,-9 L142,9", 1.6, ' stroke-opacity=".6"'),
        _highlight("M104,-6 L182,-6", 2, 0.6),
        _highlight("M22,-4 L96,-3", 2, 0.9),
    ]  # fmt: skip


def _extension(long: float) -> list[str]:
    """An extension bar from the origin to the right: its square drive, its bar and its socket."""
    return [
        _dim(pouch.box(2, -4, long + 2, 12, 3), 0.4),
        *pouch.cloth(pouch.box(0, -5, 12, 5, 1), _tint(STEEL, 0.2), 1.4),
        *pouch.cloth(pouch.box(10, -7, long - 22, 7, 2), STEEL, 1.6),
        *pouch.cloth(pouch.box(long - 24, -10, long, 10, 3), _shade(STEEL, 0.08), 1.6),
        _highlight(f"M16,-3 L{long - 30:g},-3", 2.2, 0.95),
    ]


def _adaptor() -> list[str]:
    """A bit adaptor: a short socket with a hexagon in its end."""
    return [
        _dim(pouch.box(2, -7, 38, 13, 3), 0.4),
        *pouch.cloth(pouch.box(0, -10, 24, 10, 3), STEEL, 1.6),
        *pouch.cloth(pouch.box(22, -6, 38, 6, 1), _shade(STEEL, 0.14), 1.4),
        _highlight("M4,-6 L20,-6", 2, 0.95),
    ]


def _rows(count: int, across: int) -> list[int]:
    """``count`` sockets in rows of at most ``across``, the odd ones in the first rows."""
    down = -(-count // across)
    each, extra = divmod(count, down)
    return [each + 1 if i < extra else each for i in range(down)]


def socket_case(
    paint: str,
    fill: Fill,
    label: str | None,
    metric: str = "10",
    imperial: str = "0",
    ratchets: str = "0",
    extensions: str = "0",
    adaptors: str = "0",
) -> list[str]:
    """The case open on its hinge: the drive tools clipped in the lid, the sockets by size in the
    tray, the metric ones over the imperial."""
    lid = pouch.box(32, 30, 368, 152, 14)
    tray = pouch.box(28, 158, 372, 354, 14)
    x0, y0, x1, y1 = WELL
    out = [
        *parts.stage(358, 165),
        *pouch.cloth(lid, paint, 3.0),
        _path(pouch.box(42, 40, 358, 142, 8), BED, 1.8),
        _dim("M43,42 L357,42 L357,52 L43,52 Z", 0.35),
        *[p for x in (78, 268) for p in pouch.cloth(pouch.box(x, 146, x + 54, 164, 4), _shade(paint, 0.2), 1.8)],
        *pouch.cloth(tray, paint, 3.0),
        _path(pouch.box(x0 - 6, y0 - 4, x1 + 4, y1 + 2, 8), BED, 1.8),
        _dim(f"M{x0 - 4},{y0 - 2} L{x1 + 2},{y0 - 2} L{x1 + 2},{y0 + 6} L{x0 - 4},{y0 + 6} Z", 0.35),
        _highlight("M46,35 L350,35", 2.4, 0.5),
        _highlight("M42,163 L350,163", 2.4, 0.5),
        *[p for x in (92, 256) for p in [*pouch.cloth(pouch.box(x, 342, x + 52, 362, 5), fill.accent, 2.0), _highlight(f"M{x + 7},347 L{x + 45},347", 2, 0.6)]],
    ]  # fmt: skip
    # the lid: ratchets, then bars, then adaptors; its right end is kept for the printed count
    bars, tools = int(extensions), int(ratchets)
    small = int(adaptors)
    pitch = 90 / (tools + 1)
    for i in range(tools):
        out.append(parts.at(70, 46 + pitch * (i + 0.5), _ratchet(fill.accent), 0.94, 0, "ratchet"))
    room = (300 - 44 * small) / max(1, bars)
    foot = 122
    for i in range(bars):
        out.append(parts.at(50 + room * i, foot, _extension(room - 14), 1.0, 0, "extension"))
    for i in range(small):
        out.append(parts.at(50 + 300 - 44 * small + 44 * i, foot, _adaptor(), 0.98, 0, "adaptor"))
    # the tray: rows of sockets, each row from small to large
    kinds = [(n, name) for n, name in ((int(metric), "METRIC"), (int(imperial), "IMPERIAL")) if n]
    across = 10 if sum(n for n, _ in kinds) <= 40 else 15
    rows = [(n, name) for count, name in kinds for n in _rows(count, across)]
    heads = 12.0
    tall = (y1 - y0 - heads * len(kinds)) / len(rows)
    y, named = y0, ""
    for n, name in rows:
        if name != named:
            out.append(_word(name, (x0 + x1) / 2, y + 6, 120, 10, "#f1f3f5"))
            y, named = y + heads, name
        wide = (x1 - x0) / across
        most = min(wide, tall) / 2 - 1.6
        inset = (x1 - x0 - wide * n) / 2
        for i in range(n):
            r = most * (0.7 + 0.3 * i / (n - 1))
            out.append(
                parts.at(x0 + inset + wide * (i + 0.5), y + tall / 2, _socket(r), 1.0, 0, "socket")
            )
        y += tall
    return [*out, _lit("M36,170 L64,162 L40,330 L34,340 Z", 0.12)]


DRAWINGS = {"socket case": socket_case}
