"""The parts of a bound paper good and the light on them: boards, page edges, a rounded spine, a
wire coil and a cover's sheen (gen#1548).

:mod:`kit_books` and :mod:`kit_office` build a book and a notebook from these. The light lies over
the cover's own color, so the color is painted as sold and only the light changes it.
:data:`LIGHT` goes once in a drawing; its ids are fixed, because every copy of it is the same. The
light comes from the upper left, as in :mod:`ground_shadow`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    PAPER,
    _line,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_sports import _rect

#: A part's box: its left, top, width and height.
Box = tuple[float, float, float, float]


def _gradient(gid: str, to: tuple[int, int], *stops: tuple[float, str, float]) -> str:
    """A linear gradient from the upper left corner of what it paints towards ``to``."""
    inner = "".join(
        f'<stop offset="{at:g}" stop-color="{ink}" stop-opacity="{alpha:g}"/>'
        for at, ink, alpha in stops
    )
    ends = f'x1="0" y1="0" x2="{to[0]}" y2="{to[1]}"'
    return f'<linearGradient id="{gid}" {ends}>{inner}</linearGradient>'


WHITE, BLACK = "#ffffff", "#000000"
#: The sheen across a cover, the round of a spine, and a shadow that fades to the right.
LIGHT = (
    _gradient("paper-cover", (1, 1), (0, WHITE, 0.34), (0.3, WHITE, 0.1), (0.42, WHITE, 0.2),
              (0.46, WHITE, 0), (0.62, BLACK, 0), (1, BLACK, 0.3))
    + _gradient("paper-spine", (1, 0), (0, BLACK, 0.34), (0.32, WHITE, 0.42), (0.6, WHITE, 0),
                (1, BLACK, 0.42))
    + _gradient("paper-fade", (1, 0), (0, BLACK, 0.42), (0.35, BLACK, 0.14), (1, BLACK, 0))
)  # fmt: skip
#: The gaps between the sheets of a page block.
SHEET_EDGE = "#a89c84"


def lit(cls: str, gradient: str, x: float, y: float, w: float, h: float, r: float = 0) -> str:
    """The box ``(x, y, w, h)`` painted with one of :data:`LIGHT`'s gradients."""
    return (
        f'<rect class="{cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" '
        f'fill="url(#{gradient})" stroke="none"/>'
    )


def cast(x: float, y: float, w: float, h: float, r: float = 3) -> str:
    """The soft shadow a panel ``(x, y, w, h)`` throws down and to the right."""
    return (
        f'<rect class="panel-shadow" x="{x + 3:g}" y="{y + 4:g}" width="{w:g}" height="{h:g}" '
        f'rx="{r:g}" fill="{BLACK}" fill-opacity=".24"/>'
    )


def page_edges(left: float, top: float, right: float, foot: float, depth: float) -> list[str]:
    """The sheets that show past a cover whose lower right corner is ``(right, foot)``: lines down
    its right side from ``top`` and along its foot from ``left``, within ``depth``."""
    out = []
    for k in range(1, 5):
        d = depth * k / 5
        out += [f"M{right + d:.1f},{top + d:.1f} L{right + d:.1f},{foot + d:.1f}",
                f"M{left + d:.1f},{foot + d:.1f} L{right + d:.1f},{foot + d:.1f}"]  # fmt: skip
    return [_line(d, 0.9, ' class="page-edge"', SHEET_EDGE) for d in out]


def cover(box: Box, paint: str, r: float) -> str:
    """The front cover, in the product's own ``paint``."""
    return _rect(*box, paint, r).replace("<rect ", '<rect class="cover" ', 1)


def sheen(box: Box, r: float) -> str:
    """The light across a cover, inside its outline."""
    x, y, w, h = box
    return lit("cover-light", "paper-cover", x + 1, y + 1, w - 2, h - 2, r)


def book_block(box: Box, base: str) -> list[str]:
    """What shows of a book behind its front cover: the back board and the page block, on the
    book's shadow on the ground."""
    x, y, w, h = box
    return [
        ground_shadow.ellipse(x + w / 2 - 4, y + h + 14, w / 2 + 34, 9),
        _rect(x - 14, y + 14, w + 32, h, _shade(base, 0.42), 4),
        _rect(x, y + 8, w + 13, h + 1, PAPER, 2, LW_DETAIL),
        *page_edges(x, y + 8, x + w, y + h, 10),
    ]


def spine(box: Box, base: str) -> list[str]:
    """A rounded spine left of the cover ``box``, with a pair of rules at its head and its foot."""
    x, y, _, h = box
    rules = (y + 26, y + 34, y + h - 34, y + h - 26)
    return [
        _rect(x - 26, y, 28, h, _shade(base, 0.2), 5),
        *(_line(f"M{x - 24},{at} L{x},{at}", 2.4, stroke=_tint(base, 0.45)) for at in rules),
        lit("spine-light", "paper-spine", x - 26, y, 28, h, 5),
    ]


def spine_shadow(box: Box) -> str:
    """The shadow the spine throws on the cover ``box``."""
    x, y, _, h = box
    return lit("spine-shadow", "paper-fade", x + 1, y + 1, 26, h - 2)


def emblem_shadow(emblem: list[str]) -> str:
    """The shadow of an emblem on its cover: ``emblem`` drawn in black, moved down and right."""
    at = 'transform="translate(3 4)" opacity=".26"'
    return f'<g class="emblem-shadow" {at}>{"".join(emblem)}</g>'


def title_bars(box: Box) -> list[str]:
    """The two bars at the foot of the cover ``box`` where the title and the author are printed."""
    x, y, w, h = box
    bars = ((x + 34, y + h - 66, w - 68, 12), (x + 54, y + h - 46, w - 108, 9))
    return [part for b in bars for part in (cast(*b), _rect(*b, PAPER, 3, LW_DETAIL))]


def notebook_block(box: Box, base: str) -> list[str]:
    """What shows of a notebook behind its front cover: the back board and its sheets, on the
    notebook's shadow on the ground."""
    x, y, w, h = box
    return [
        ground_shadow.ellipse(x + w / 2 + 4, y + h + 10, w / 2 + 16, 8),
        _rect(x + 11, y + 11, w, h, _shade(base, 0.4), 6),
        _rect(x + 8, y + 8, w, h, PAPER, 5, LW_DETAIL),
        *page_edges(x + 4, y + 4, x + w, y + h, 7),
    ]


def crease(box: Box, top: bool) -> str:
    """The fold a wire-bound cover opens on, beside the holes of its bound edge."""
    x, y, w, h = box
    d = (
        f"M{x + 4},{y + 22} L{x + w - 4},{y + 22}"
        if top
        else f"M{x + 22},{y + 4} L{x + 22},{y + h - 4}"
    )
    return _line(d, 2, ' stroke-opacity=".28"', BLACK)


def coil(cx: float, cy: float, top: bool, steel: str) -> list[str]:
    """One loop of a wire coil: the hole punched in the cover, and the steel ring through it, round
    the bound edge at ``(cx, cy)``, dark on its underside with a glint on its crown."""
    rx, ry = (5, 13) if top else (13, 5)
    hx, hy = (cx, cy + 11) if top else (cx + 11, cy)
    ring = f'cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx}" ry="{ry}" fill="none"'
    glint = (f"M{cx - 4.6:.1f},{cy - 5} Q{cx - 3:.1f},{cy - 13} {cx + 1:.1f},{cy - 12.6:.1f}" if top
             else f"M{cx - 12},{cy - 2} Q{cx - 9},{cy - 5.4:.1f} {cx + 2},{cy - 5}")  # fmt: skip
    return [
        f'<circle class="hole" cx="{hx:.1f}" cy="{hy:.1f}" r="3.6" fill="{_shade(PAPER, 0.8)}"/>',
        f'<ellipse {ring} stroke="{_shade(steel, 0.55)}" stroke-width="4.6"/>',
        f'<ellipse class="coil" {ring} stroke="{steel}" stroke-width="2.8"/>',
        _line(glint, 1.4, ' class="coil-light"', WHITE),
    ]
