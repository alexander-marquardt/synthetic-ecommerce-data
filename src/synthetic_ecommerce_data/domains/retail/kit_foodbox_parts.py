"""The board, the film, the words and the light of the food boxes (gen#1195).

:mod:`kit_foodbox_packs` draws its cartons, rolls and wrappers with these, and
:mod:`kit_foodbox_foods` and :mod:`kit_foodbox_pasta` the foods printed on them or lying before
them. A piece of food is drawn about the origin, about 50 units from its middle to its edge, and set
down with :func:`put`. The light falls from the upper left.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
import random
import zlib

from synthetic_ecommerce_data.domains.retail import kit
from synthetic_ecommerce_data.domains.retail.ground_shadow import ellipse
from synthetic_ecommerce_data.domains.retail.house_styles import HOUSE_STYLES, mark_svg
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_chocolate import _disc, _luminance

GREY = "#4c545c"
CREAM = "#fbf7ec"

#: The light on a printed face, on a roll lying down, and on a rounded piece of food.
LIGHTS = (
    '<linearGradient id="foodbox-face" x1="0" y1="0" x2="1" y2=".8">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".3"/>'
    '<stop offset=".4" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".6" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".2"/></linearGradient>'
    '<linearGradient id="foodbox-roll" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".12"/>'
    '<stop offset=".14" stop-color="#ffffff" stop-opacity=".5"/>'
    '<stop offset=".36" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".6" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".4"/></linearGradient>'
    '<radialGradient id="foodbox-piece" cx=".34" cy=".28" r=".8">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".5"/>'
    '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".3"/></radialGradient>'
)


def stage(foot: float, half: float, middle: float = 200) -> list[str]:
    """The gradients of a drawing, and the shadow it stands on at ``foot``."""
    return [LIGHTS, ellipse(middle, foot, half, 8, opacity=0.18)]


# --------------------------------------------------------------------------
# Outlines
# --------------------------------------------------------------------------


def poly(*points: tuple[float, float]) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z"


def slab(x: float, y: float, w: float, h: float, r: float = 0) -> str:
    """A rectangle with corners of radius ``r``."""
    if not r:
        return poly((x, y), (x + w, y), (x + w, y + h), (x, y + h))
    u, v = x + w, y + h
    return (
        f"M{x + r:.1f},{y:.1f} L{u - r:.1f},{y:.1f} Q{u:.1f},{y:.1f} {u:.1f},{y + r:.1f} L{u:.1f},{v - r:.1f} "
        f"Q{u:.1f},{v:.1f} {u - r:.1f},{v:.1f} L{x + r:.1f},{v:.1f} Q{x:.1f},{v:.1f} {x:.1f},{v - r:.1f} "
        f"L{x:.1f},{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} Z"
    )


def smooth(points: list[tuple[float, float]]) -> str:
    """The closed curve through the middles of the sides of ``points``: a soft irregular outline."""
    ends = zip(points, points[1:] + points[:1], strict=True)
    mids = [((a + c) / 2, (b + d) / 2) for (a, b), (c, d) in ends]
    turns = " ".join(
        f"Q{x:.1f},{y:.1f} {u:.1f},{v:.1f}" for (x, y), (u, v) in zip(points, mids, strict=True)
    )
    return f"M{mids[-1][0]:.1f},{mids[-1][1]:.1f} {turns} Z"


def rough(rng: random.Random, rx: float, ry: float, n: int = 11, by: float = 0.08) -> str:
    """An oval that no tool cut: ``n`` corners, each up to ``by`` in or out."""
    out = []
    for i in range(n):
        a, k = math.tau * i / n, 1.04 + rng.uniform(-by, by)
        out.append((math.cos(a) * rx * k, math.sin(a) * ry * k))
    return smooth(out)


# --------------------------------------------------------------------------
# Pieces
# --------------------------------------------------------------------------


def lit(d: str, color: str, *marks: str, width: float = 1.3) -> list[str]:
    """A piece's outline in its color, its own marks, and the round light over them."""
    return [
        _path(d, color, width, stroke=_shade(color, 0.5)),
        *marks,
        f'<path d="{d}" fill="url(#foodbox-piece)"/>',
    ]


def dots(rng: random.Random, n: int, rx: float, ry: float, size: float, color: str, opacity: float = 0.8) -> str:
    """``n`` short flecks scattered over an oval."""
    out = []
    for _ in range(n):
        a, k = rng.uniform(0, math.tau), math.sqrt(rng.uniform(0, 1))
        out.append(f"M{math.cos(a) * rx * k:.1f},{math.sin(a) * ry * k:.1f} l{rng.uniform(-2, 2):.1f},{rng.uniform(-1.5, 1.5):.1f}")
    return _line(" ".join(out), size, f' stroke-opacity="{opacity:g}"', color)


def leaf(x: float, y: float, dx: float, dy: float, color: str = "#4f8a34") -> list[str]:
    """A leaf from its stalk at (x, y) to its tip (dx, dy) away, with its midrib."""
    px, py = -dy * 0.36, dx * 0.36
    d = (
        f"M{x:.1f},{y:.1f} Q{x + dx * 0.4 + px:.1f},{y + dy * 0.4 + py:.1f} {x + dx:.1f},{y + dy:.1f} "
        f"Q{x + dx * 0.4 - px:.1f},{y + dy * 0.4 - py:.1f} {x:.1f},{y:.1f} Z"
    )
    rib = f"M{x:.1f},{y:.1f} L{x + dx * 0.82:.1f},{y + dy * 0.82:.1f}"
    return lit(d, color, _line(rib, 1.1, "", _tint(color, 0.45)))


def put(x: float, y: float, size: float, parts: list[str], turn: float = 0, squash: float = 1) -> list[str]:
    """``parts``, drawn about the origin, set down at (x, y) at ``size`` of their own and turned."""
    turned = f" rotate({turn:.0f})" if turn else ""
    across = f"{size:.3g}" if squash == 1 else f"{size:.3g} {size * squash:.3g}"
    return [f'<g class="piece" transform="translate({x:.1f} {y:.1f}) scale({across}){turned}">', *parts, "</g>"]


def crowd(name: str, pieces: list[list[str]], places: list[tuple[float, float, float, float]]) -> list[str]:
    """``pieces`` in turn at each of ``places`` (x, y, size, turn), back one first. Each piece is
    written at its first place and used at the others, which keeps a bowl of flakes a small file;
    ``name`` is its own in one drawing."""
    n = len(pieces)
    out = []
    for i, (x, y, size, turn) in enumerate(places):
        at = f'class="piece" transform="translate({x:.1f} {y:.1f}) scale({size:.3g}) rotate({turn:.0f})"'
        if i < n:
            out.append(f'<g {at}><g id="foodbox-{name}-{i}">{"".join(pieces[i])}</g></g>')
        else:
            out.append(f'<use href="#foodbox-{name}-{i % n}" {at}/>')
    return out


def inside(name: str, d: str, parts: list[str]) -> list[str]:
    """``parts`` seen only within ``d``; ``name`` is the outline's own, the same on every SKU."""
    return [
        f'<clipPath id="foodbox-{name}"><path d="{d}"/></clipPath>',
        f'<g clip-path="url(#foodbox-{name})">',
        *parts,
        "</g>",
    ]


def seeded(*words: str) -> random.Random:
    """The chance a heap is laid out by: the same for the same words on every machine."""
    return random.Random(zlib.crc32("|".join(words).encode()))


# --------------------------------------------------------------------------
# Packs
# --------------------------------------------------------------------------


def house(brand: str, base: str) -> str:
    """The brand's own color, or a shade of ``base`` with no brand."""
    style = HOUSE_STYLES.get(brand)
    return style.color if style else _shade(base, 0.45)


def ink_on(color: str) -> str:
    """The lettering that reads on ``color``."""
    return INK if _luminance(color) > 0.3 else "#ffffff"


def seal(brand: str, x: float, y: float, size: float) -> list[str]:
    """The brand's mark on a white disc ``size`` across; nothing with no brand."""
    style = HOUSE_STYLES.get(brand)
    if not style:
        return []
    return [
        '<g class="brand-mark">',
        _path(_disc(x, y, size / 2, size / 2), "#ffffff", LW_DETAIL),
        mark_svg(style.mark, x, y, size * 0.66, style.color),
        "</g>",
    ]


def carton(x: float, y: float, w: float, h: float, dx: float, dy: float, paint: str, base: str) -> list[str]:
    """A carton seen a little from its right and from above: its front at (x, y), its side ``dx``
    wide and its top ``dy`` high, with the tucked flap's edges on the top."""
    front = slab(x, y, w, h)
    right = poly((x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h))
    top = poly((x, y), (x + dx, y - dy), (x + w + dx, y - dy), (x + w, y))
    flap = (
        f"M{x + dx * 0.55 + 6:.1f},{y - dy * 0.55:.1f} L{x + w + dx * 0.55 - 6:.1f},{y - dy * 0.55:.1f} "
        f"M{x + dx * 0.55 + 6:.1f},{y - dy * 0.55:.1f} L{x + 10:.1f},{y - 1:.1f} M{x + w + dx * 0.55 - 6:.1f},{y - dy * 0.55:.1f} L{x + w - 6:.1f},{y - 1:.1f}"
    )
    return [
        _path(right, _shade(base, 0.3)),
        _path(top, _tint(base, 0.3)),
        _line(flap, 1.3, ' stroke-opacity=".5"'),
        _path(front, paint),
        f'<path d="{front}" fill="url(#foodbox-face)"/>',
        f'<path d="{right}" fill="url(#foodbox-face)"/>',
    ]


def edges(x: float, y: float, w: float, h: float) -> list[str]:
    """The light a carton's front edges catch, laid last."""
    return [
        _highlight(f"M{x + 4:.1f},{y + h - 6:.1f} L{x + 4:.1f},{y + 4:.1f} L{x + w - 5:.1f},{y + 4:.1f}", 2.2, 0.55),
        _line(f"M{x + w - 2:.1f},{y + 6:.1f} L{x + w - 2:.1f},{y + h - 4:.1f}", 2, ' stroke-opacity=".22"', "#000000"),
    ]


def side_print(x: float, y: float, dx: float, dy: float, h: float, color: str) -> list[str]:
    """The small print on a carton's side: a ruled table, no words."""
    slope = dy / dx
    at = lambda u, v: f"{x + dx * u:.1f},{y + v - dx * u * slope:.1f}"  # noqa: E731
    rows = " ".join(f"M{at(0.22, h * t)} L{at(0.8, h * t)}" for t in (0.42, 0.48, 0.54, 0.6, 0.66, 0.72))
    table = f"M{at(0.16, h * 0.36)} L{at(0.86, h * 0.36)} L{at(0.86, h * 0.78)} L{at(0.16, h * 0.78)} Z"
    return [_path(table, CREAM, 1.1, ' fill-opacity=".85"'), _line(rows, 1.2, ' stroke-opacity=".6"', color)]


def crimped(x: float, y0: float, y1: float, reach: float, color: str) -> list[str]:
    """The heat seal of a wrapper's end from ``x`` out to ``x + reach``: ribbed, its edge in teeth."""
    n = max(6, round((y1 - y0) / 8) // 2 * 2)
    out = x + reach
    bite = -4 if reach > 0 else 4
    teeth = " ".join(
        f"L{out + (bite if i % 2 else 0):.1f},{y0 + (y1 - y0) * i / n:.1f}" for i in range(n + 1)
    )
    d = f"M{x:.1f},{y0:.1f} {teeth} L{x:.1f},{y1:.1f} Z"
    ribs = " ".join(f"M{x + reach * t:.1f},{y0 + 3:.1f} L{x + reach * t:.1f},{y1 - 3:.1f}" for t in (0.25, 0.5, 0.75))
    return [
        _path(d, color, 2, ' class="crimp"'),
        _line(ribs, 1.3, ' stroke-opacity=".35"', "#000000"),
        _line(ribs, 1.0, ' stroke-opacity=".5" transform="translate(1.6 0)"', "#ffffff"),
    ]


# --------------------------------------------------------------------------
# Words
# --------------------------------------------------------------------------


def lines(text: str, longest: int) -> list[str]:
    """``text`` on as few rows as hold ``longest`` letters each, broken between words."""
    rows: list[str] = []
    for word in text.split():
        if rows and len(rows[-1]) + 1 + len(word) <= longest:
            rows[-1] += f" {word}"
        else:
            rows.append(word)
    return rows


def say(rows: list[tuple[str, float, str]], x: float, y: float, w: float, h: float) -> list[str]:
    """Rows of (text, size, color) centered in the box (x, y, w, h), one under the other. Rows of
    one size keep one size, the largest that fits the width; all of them are smaller together where
    they stand too tall."""
    widest: dict[float, int] = {}
    for text, size, _ in rows:
        widest[size] = max(widest.get(size, 1), len(text))
    fit = [(text, min(size, w / (0.64 * widest[size])), color) for text, size, color in rows]
    tall = sum(size * 1.14 for _, size, _ in fit)
    k = min(1.0, h / tall) if tall else 1.0
    at, out = y + (h - tall * k) / 2, []
    for text, size, color in fit:
        size *= k
        out.append(_word(text, x + w / 2, at + size * 0.57, w * 1.05, size, color))
        at += size * 1.14
    return out


def range_name() -> str:
    """The range's name in the record: it rides to the kit's panel, as every grocery pack's does."""
    return kit._MARKS.get("line", "")


def names(name: str, label: str | None, size: float, ink: str, longest: int = 11, soft: str = GREY) -> list[tuple[str, float, str]]:
    """The words of a pack: its food, the product word where the food's name lacks it, its range."""
    said = {word.lower() for word in name.split()}
    more = " ".join(word for word in (label or "").split() if word.lower() not in said)
    rows = [(row, size, ink) for row in lines(name, longest)]
    rows += [(row, size * (0.62 if name else 1), ink) for row in lines(more, longest)]
    return rows + [(row, size * 0.4, soft) for row in lines(range_name(), 24)]


def weight(size: str, x: float, y: float, w: float, color: str) -> list[str]:
    """The size a pack states, on a tab about (x, y); nothing where the record states none."""
    if not size:
        return []
    h = w * 0.36
    return [
        _path(slab(x - w / 2, y - h / 2, w, h, h * 0.3), color, LW_DETAIL),
        _word(size, x, y, w * 0.86, h * 0.72, ink_on(color)),
    ]
