"""The light, the seals, the label and the piles shared by the food bags (gen#1195).

:mod:`kit_foodbag_dry` (rice, pasta, flour, granola) and :mod:`kit_foodbag_film` (frozen
vegetables, sweets, battered fish, crisps) draw with these. Every drawing starts with
:func:`stage`: light from the left, shade at the right and foot, and the round light of a piece.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import random
import zlib
from collections.abc import Callable, Iterator

from synthetic_ecommerce_data.domains.retail import kit
from synthetic_ecommerce_data.domains.retail.ground_shadow import ellipse
from synthetic_ecommerce_data.domains.retail.house_styles import HOUSE_STYLES, mark_svg
from synthetic_ecommerce_data.domains.retail.kit import INK, LW_DETAIL, _line, _path, _shade, _word
from synthetic_ecommerce_data.domains.retail.kit_chocolate import _disc, _luminance, _rect

_STOPS = {
    "side": ((0, "#000000", 0.2), (0.09, "#ffffff", 0.34), (0.28, "#ffffff", 0), (0.68, "#000000", 0), (1, "#000000", 0.34)),
    "fall": ((0, "#ffffff", 0.2), (0.25, "#ffffff", 0), (0.7, "#000000", 0), (1, "#000000", 0.24)),
}  # fmt: skip
_PIECE = (
    '<radialGradient id="foodbag-piece" cx=".34" cy=".28" r=".8">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".55"/>'
    '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".3"/></radialGradient>'
)
#: A drawing of one piece about the origin, ``r`` its half length.
Piece = Callable[[float, str, random.Random], list[str]]


def stage(foot: float, half: float) -> list[str]:
    """The gradients of a drawing, and the shadow it stands on at ``foot``."""
    out = [_PIECE]
    for name, stops in _STOPS.items():
        ends = 'x2="1" y2="0"' if name == "side" else 'x2="0" y2="1"'
        marks = "".join(
            f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{opacity:g}"/>'
            for at, color, opacity in stops
        )
        out.append(
            f'<linearGradient id="foodbag-{name}" x1="0" y1="0" {ends}>{marks}</linearGradient>'
        )
    return [*out, ellipse(200, foot, half, 9, opacity=0.16)]


def light(d: str) -> list[str]:
    """The light across ``d`` and down it."""
    return [f'<path d="{d}" fill="url(#foodbag-{name})"/>' for name in _STOPS]


def sheen(d: str, opacity: float = 0.5) -> str:
    """A soft-edged streak of light on film."""
    return f'<path d="{d}" fill="#ffffff" fill-opacity="{opacity:g}"/>'


def inside(name: str, d: str, parts: list[str]) -> list[str]:
    """``parts`` seen only within ``d``; ``name`` is the outline's own, the same on every SKU."""
    cut = f"foodbag-{name}"
    return [
        f'<clipPath id="{cut}"><path d="{d}"/></clipPath>',
        f'<g clip-path="url(#{cut})">',
        *parts,
        "</g>",
    ]


def shared_seed(*words: str) -> random.Random:
    """The chance a pile is laid out by: the range and the words of its pack, so two ranges do
    not show one pile."""
    marks = kit._MARKS
    return random.Random(
        zlib.crc32("|".join([*words, marks.get("line", ""), marks.get("ending", "")]).encode())
    )


def house_color(brand: str, base: str) -> str:
    """The brand's own color, or ``base`` with no brand."""
    house = HOUSE_STYLES.get(brand)
    return house.color if house else base


def ink_on(color: str) -> str:
    """The lettering that reads on ``color``."""
    return INK if _luminance(color) > 0.3 else "#ffffff"


def crimp(x0: float, x1: float, y: float, edge: float, color: str) -> list[str]:
    """A heat seal from ``y`` to ``edge``: ribbed, its outer side cut in teeth."""
    n = max(8, round((x1 - x0) / 10) // 2 * 2)
    tooth = 5 if edge > y else -5
    teeth = " ".join(
        f"L{x0 + (x1 - x0) * i / n:.1f},{edge + (0 if i % 2 else tooth):.1f}" for i in range(n + 1)
    )
    d = f"M{x0:.1f},{y:.1f} {teeth} L{x1:.1f},{y:.1f} Z"
    middle = (y + edge) / 2
    rows = " ".join(
        f"M{x0 + 4:.1f},{at:.1f} L{x1 - 4:.1f},{at:.1f}" for at in (middle - 5, middle, middle + 5)
    )
    return [
        _path(d, color, 2.4),
        *light(d),
        _line(rows, 1.2, ' stroke-opacity=".32"', "#000000"),
        _line(rows, 1.0, ' stroke-opacity=".4" transform="translate(0 1.6)"', "#ffffff"),
    ]


def puckers(x0: float, x1: float, y: float, drop: float) -> str:
    """The creases film makes where it is gathered into a seal at ``y``."""
    n = 9
    folds = []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        lean = (x - (x0 + x1) / 2) * 0.05
        folds.append(
            f"M{x:.1f},{y:.1f} Q{x + lean:.1f},{y + drop * 0.5:.1f} {x + lean * 2 + (4 if i % 2 else -3):.1f},{y + drop * (1 if i % 2 else 0.65):.1f}"
        )
    return _line(" ".join(folds), 1.6, ' stroke-opacity=".3"', "#000000")


# --------------------------------------------------------------------------
# The label
# --------------------------------------------------------------------------


def _wrapped(text: str, chars: int) -> list[str]:
    rows = [""]
    for word in text.split():
        if rows[-1] and len(rows[-1]) + 1 + len(word) > chars:
            rows.append(word)
        else:
            rows[-1] = f"{rows[-1]} {word}".strip()
    return rows


def seal_mark(brand: str, x: float, y: float, size: float) -> list[str]:
    """The brand's mark on a white disc ``size`` across; nothing with no brand."""
    house = HOUSE_STYLES.get(brand)
    if not house:
        return []
    return [
        '<g class="brand-mark">',
        _path(_disc(x, y, size / 2, size / 2), "#ffffff", LW_DETAIL),
        mark_svg(house.mark, x, y, size * 0.68, house.color),
        "</g>",
    ]


def sticker(
    x: float, y: float, w: float, h: float, words: str, flavor: str, color: str, brand: str,
    pack: str,
) -> list[str]:  # fmt: skip
    """A printed label: the product's word, the food's full name, the range, the band of the
    style's flavor colors, the weight at its foot in ``color``, and the brand's mark on its rim."""
    marks = kit._MARKS
    cx, foot = x + w / 2, 24.0 if pack else 6.0
    out = [
        f'<path d="{_rect(x + 3, y + 5, w, h)}" fill="#000000" fill-opacity=".22"/>',
        _path(_rect(x, y, w, h), "#ffffff", LW_DETAIL),
    ]
    if pack:
        out += [
            _path(_rect(x, y + h - 24, w, 24), color, LW_DETAIL),
            _word(pack, cx, y + h - 12, w - 20, 19, ink_on(color)),
        ]
    if chips := [c for c in marks.get("chips", "").split(",") if c]:
        step = (w - 12) / len(chips)
        foot += 10
        out += [
            _path(_rect(x + 6 + i * step, y + h - foot, step, 7), c, 1.0)
            for i, c in enumerate(chips)
        ]
    if words in flavor:  # the label is cut short of the food's name: print the whole of it
        words, flavor = flavor, ""
    lines = [
        (row, 30.0, INK)
        for row in _wrapped(words, 16 if len(words) <= 16 else max(13, len(words) // 2 + 4))
    ]
    if flavor:
        lines.append((flavor, 17.0, INK))
    if line := marks.get("line", ""):
        rows = [line] if len(line) <= 26 else _wrapped(line, max(16, len(line) // 2 + 6))
        lines += [(row, 13.0, "#4a4f56") for row in rows]
    top = y + (21 if brand in HOUSE_STYLES else 5)
    sizes = [min(big, (w - 18) / (0.72 * len(text))) for text, big, _ in lines]
    for group in {(big, ink) for _, big, ink in lines}:  # the rows of one phrase are one size
        own = [i for i, (_, big, ink) in enumerate(lines) if (big, ink) == group]
        for i in own:
            sizes[i] = min(sizes[j] for j in own)
    room = y + h - foot - 3 - top
    tight = min(1.0, room / (1.16 * sum(sizes)))
    at = top + (room - 1.16 * tight * sum(sizes)) / 2
    for (text, _, ink), size in zip(lines, sizes, strict=True):
        step = 1.16 * size * tight
        out.append(_word(text, cx, at + step / 2, w, size * tight, ink))
        at += step
    return [*out, *seal_mark(brand, cx, y, 40)]


# --------------------------------------------------------------------------
# Piles
# --------------------------------------------------------------------------


def lit(d: str, color: str, *extra: str) -> list[str]:
    """A piece's outline in its color, its own marks, and the round light over them."""
    return [
        _path(d, color, 1.1, stroke=_shade(color, 0.48)),
        *extra,
        f'<path d="{d}" fill="url(#foodbag-piece)"/>',
    ]


def smooth(points: list[tuple[float, float]]) -> str:
    """The closed curve through the middles of the sides of ``points``: a soft irregular outline."""
    ends = zip(points, points[1:] + points[:1], strict=True)
    mids = [((a + c) / 2, (b + d) / 2) for (a, b), (c, d) in ends]
    turns = " ".join(
        f"Q{x:.1f},{y:.1f} {u:.1f},{v:.1f}" for (x, y), (u, v) in zip(points, mids, strict=True)
    )
    return f"M{mids[-1][0]:.1f},{mids[-1][1]:.1f} {turns} Z"


def set_down(x: float, y: float, turn: float, parts: list[str]) -> list[str]:
    """``parts``, drawn about the origin, turned and set down at ``(x, y)``."""
    return [
        f'<g class="piece" transform="translate({x:.1f} {y:.1f}) rotate({turn:.0f})">',
        *parts,
        "</g>",
    ]


def spots(
    box: tuple[float, float, float, float],
    dx: float,
    dy: float,
    rng: random.Random,
    clear: tuple[float, float, float, float] | None = None,
) -> Iterator[tuple[float, float]]:
    """The places of a pile over ``box``, back row first, each row between the pieces of the one
    behind; a place well inside ``clear`` is hidden by the label and left out."""
    x0, y0, x1, y1 = box
    row, y = 0, y0
    while y <= y1:
        x = x0 + (dx / 2 if row % 2 else 0)
        while x <= x1:
            if not clear or not (
                clear[0] + dx < x < clear[2] - dx and clear[1] + dy < y < clear[3] - dy
            ):
                yield x + rng.uniform(-0.14, 0.14) * dx, y + rng.uniform(-0.14, 0.14) * dy
            x += dx
        y += dy
        row += 1


def pile(
    kinds: tuple[tuple[Piece, str], ...], r: float, box: tuple[float, float, float, float],
    rng: random.Random, dx: float = 1.65, dy: float = 1.3, turns: float = 80,
    clear: tuple[float, float, float, float] | None = None,
) -> list[str]:  # fmt: skip
    """A pile of ``kinds`` over ``box``: ``dx`` and ``dy`` are the pitch in half lengths."""
    out: list[str] = []
    for x, y in spots(box, r * dx, r * dy, rng, clear):
        draw, color = kinds[rng.randrange(len(kinds))]
        color = kit._mix(color, "#5a3010", rng.uniform(0, 0.09))
        out += set_down(
            x, y, rng.uniform(-turns, turns), draw(r * rng.uniform(0.92, 1.08), color, rng)
        )
    return out
