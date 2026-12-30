"""The textured drawings of a T-shirt and a celebration cake (gen#1559).

:mod:`textured_looks` says which categories are drawn with them. Each is lit from the upper left
by one gradient over the record's fill, with its material on top: a T-shirt's ribbed collar,
folds and stitched hems, a cake's piped and dripping icing. Each fills at least half of the
product area at every size and pack sold (``tests/test_textured_looks_1559.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mirror,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse, _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim


def _light(gid: str, lit: float = 0.34, dark: float = 0.3) -> str:
    """The gradient ``gid``: light from the upper left, shade at the lower right."""
    return (
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2=".55">'
        f'<stop offset="0" stop-color="#ffffff" stop-opacity="{lit:g}"/>'
        '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset=".58" stop-color="#000000" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#000000" stop-opacity="{dark:g}"/></linearGradient></defs>'
    )


def _shaded(d: str, paint: str, gid: str, width: float = 3.0) -> list[str]:
    """``d`` in ``paint`` under the light of gradient ``gid``."""
    return [_path(d, paint, width), f'<path d="{d}" fill="url(#{gid})"/>']


# --------------------------------------------------------------------------
# T-shirt
# --------------------------------------------------------------------------

_BODY = (
    "M150,44 Q200,58 250,44 L300,60 Q306,120 304,178 Q300,270 308,352 "
    "Q200,364 92,352 Q100,270 96,178 Q94,120 100,60 Z"
)
_SLEEVE = "M102,59 Q74,66 58,92 Q36,128 22,176 Q50,198 86,204 Q94,184 97,158 Q95,106 102,59 Z"


def jersey(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A cotton T-shirt laid flat: a ribbed crew collar, set-in sleeves, soft folds from the
    arms and stitched hems."""
    seam = _shade(fill.base, 0.45)
    collar = "M150,44 Q158,96 200,98 Q242,96 250,44 L238,40 Q232,82 200,84 Q168,82 162,40 Z"
    ribs = " ".join(
        f"M{x0},{y0} L{x1},{y1}"
        for x0, y0, x1, y1 in (
            (153, 56, 164, 52), (157, 68, 168, 62), (164, 80, 174, 71), (174, 90, 182, 78),
            (187, 96, 191, 82), (200, 98, 200, 84), (213, 96, 209, 82), (226, 90, 218, 78),
            (236, 80, 226, 71), (243, 68, 232, 62), (247, 56, 236, 52),
        )
    )  # fmt: skip
    folds = (
        "M98,166 Q128,190 142,232 Q118,206 97,196 Z",
        "M112,350 Q126,290 118,236 Q138,292 132,353 Z",
    )
    return [
        _light("tee-light"),
        _shadow(200, 358, 112),
        *_shaded(_SLEEVE, paint, "tee-light"),
        *_shaded(_mirror(_SLEEVE), paint, "tee-light"),
        *_shaded(_BODY, paint, "tee-light"),
        # the inside of the back, seen in the open neck
        _path("M162,40 Q200,52 238,40 Q232,82 200,84 Q168,82 162,40 Z", _shade(fill.base, 0.35), LW_DETAIL),
        _path(collar, paint, 2.2, ' class="part-collar"'),
        _line(ribs, 1.0, ' stroke-opacity=".6"', seam),
        # each fold is a shaded hollow with a lit ridge beside it
        *[_dim(d, 0.12) for f in folds for d in (f, _mirror(f))],
        _dim("M180,353 Q196,300 188,262 Q206,306 200,354 Z", 0.1),
        _highlight("M146,240 Q124,206 104,194 M140,350 Q144,296 128,246 M208,352 Q212,304 196,264 M262,348 Q258,296 272,246", 3.5, 0.3),
        _highlight("M112,72 Q106,120 109,160 M50,112 Q38,140 32,168", 5, 0.32),
        # the hems' twin stitching
        _line("M93,336 Q200,348 307,336 M93,341 Q200,353 307,341", 1.1, ' stroke-dasharray="4 3"', seam),
        _line("M27,163 Q54,184 90,190 M373,163 Q346,184 310,190", 1.1, ' stroke-dasharray="4 3"', seam),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Cake
# --------------------------------------------------------------------------


def _drip(cx: float, y: float, rx: float, ry: float, lengths: tuple[float, ...]) -> str:
    """Icing poured over a tier: its round top, and a drip of each of ``lengths`` down its front."""
    n = len(lengths)

    def edge(i: float) -> tuple[float, float]:
        x = -1 + 2 * i / n
        return cx + rx * x, y + ry * (1 - x * x) ** 0.5

    d = f"M{cx - rx:.1f},{y:.1f} "
    for i, length in enumerate(lengths):
        (x0, y0), (x1, y1) = edge(i), edge(i + 1)
        low = max(y0, y1) + length
        d += f"C{x0:.1f},{low:.1f} {x1:.1f},{low:.1f} {x1:.1f},{y1 + 5:.1f} "
    return d + f"L{cx + rx:.1f},{y:.1f} A{rx},{ry} 0 0 0 {cx - rx:.1f},{y:.1f} Z"


def _piping(cx: float, y: float, rx: float, ry: float, count: int, r: float) -> list[str]:
    """A row of piped icing shells round the front of a tier's foot, each with its own shade."""
    out = []
    for i in range(count):
        x = -1 + (2 * i + 1) / count
        px, py = cx + rx * x, y + ry * (1 - x * x) ** 0.5
        out.append(_ellipse(px, py, r, r * 0.82, "#fffaf0", 1.2))
        out.append(_dim(f"M{px + r * 0.8:.1f},{py - 2:.1f} Q{px + r * 0.7:.1f},{py + r * 0.8:.1f} {px - r * 0.4:.1f},{py + r * 0.7:.1f} Q{px + r * 0.4:.1f},{py + r * 0.4:.1f} {px + r * 0.8:.1f},{py - 2:.1f} Z", 0.2))
    return out


def _tier(cx: float, top: float, foot: float, rx: float, ry: float, paint: str) -> list[str]:
    """One round tier of cake, seen from a little above, under the cake's light."""
    d = f"M{cx - rx},{top} L{cx - rx},{foot} A{rx},{ry} 0 0 0 {cx + rx},{foot} L{cx + rx},{top} A{rx},{ry} 0 0 0 {cx - rx},{top} Z"
    return _shaded(d, paint, "cake-light")


def iced(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A two-tier celebration cake on its board: sponge in the record's fill, white icing dripping
    over each tier, piped shells round each foot, and two lit candles."""
    icing = "#fffdf7"
    candles = []
    for x in (178, 222):
        candles += [
            _path(f"M{x - 5},92 L{x - 5},52 L{x + 5},52 L{x + 5},92 Z", _tint(fill.base, 0.55), 1.4),
            _line(f"M{x - 5},64 L{x + 5},58 M{x - 5},76 L{x + 5},70 M{x - 5},88 L{x + 5},82", 2.2, stroke="#ffffff"),
            _path(f"M{x},51 Q{x - 10},40 {x},24 Q{x + 10},40 {x},51 Z", "#f6b23c", 1.2),
            _path(f"M{x},50 Q{x - 4},44 {x},36 Q{x + 4},44 {x},50 Z", "#fff3b0", 0),
        ]
    return [
        _light("cake-light", 0.4, 0.38),
        _shadow(200, 356, 172),
        _ellipse(200, 336, 172, 25, "#d9dde0", LW_DETAIL),
        _ellipse(200, 331, 172, 25, "#f3f4f5", LW_DETAIL),
        *_tier(200, 236, 322, 158, 26, paint),
        _path(_drip(200, 236, 158, 26, (14, 26, 12, 20, 10, 16, 10, 24, 12, 28, 14)), icing, 1.8),
        _dim("M96,236 A108,18 0 0 0 312,240 Q300,262 200,264 Q110,262 96,236 Z", 0.14),
        *_piping(200, 322, 158, 26, 19, 9),
        *_tier(200, 104, 232, 104, 17, paint),
        _path(_drip(200, 104, 104, 17, (18, 34, 14, 26, 40, 20, 32, 16)), icing, 1.8),
        *_piping(200, 232, 104, 17, 13, 8.5),
        _dim("M206,120 Q270,118 300,106 Q290,90 236,88 Q268,102 206,120 Z", 0.1),
        _highlight("M108,130 L108,204 M54,268 L54,304", 6, 0.45),
        *candles,
        *(_panel(100, 253, 200, 64, label, 46, rim=(158, 26)) if label else []),
    ]


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {"jersey": jersey, "iced": iced}
