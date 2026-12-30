"""The bag of nuts, popcorn or coconut chips (gen#1515).

==========  =======================================================  ============
shape       draws                                                    params
==========  =======================================================  ============
snack_bag   a filled foil bag, crimped at both ends, lit from the    snack,
            left: its label, a window onto the pile it holds, the    pack_size,
            pack size, and a few pieces spilled at its foot          brand
==========  =======================================================  ============

``snack`` names what the bag holds ("Salted Peanuts"), and :func:`contents` reads from its words
the pieces to draw (:data:`PIECES`) and what coats them (:data:`COATS`): salt crystals, a honey
glaze, sugar, toffee. So a new flavor in these words draws itself, and one whose piece no word
names is refused rather than drawn as another nut. The bag is its brand's own color
(:mod:`house_styles`) with the brand's mark on it and the flavor's color as the accent; the pile
is laid out by the product's range name, so two ranges do not show one pile. A bag draws its own
weight, so the pack scale (gen#543) gives it no factor
(docs/retail-prototype/nuts-popcorn-1515.md).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math
import random
import zlib
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail import kit
from synthetic_ecommerce_data.domains.retail.house_styles import HOUSE_STYLES, mark_svg
from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _line,
    _mix,
    _panel,
    _path,
    _shade,
    _word,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_chocolate import (
    _disc,
    _rect,
    _scaled,
    _tag,
    own_scale,
    wrapper_color,
)

#: A bag's full weight, and the smallest scale a lighter one is drawn at.
FULL_G, SMALLEST = 200.0, 0.92
#: The round light on every piece, and the light across the bag: bright on the left, dark right.
LIGHT = (
    '<radialGradient id="snack-light" cx=".34" cy=".28" r=".8">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".6"/>'
    '<stop offset=".4" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".32"/></radialGradient>'
    '<linearGradient id="snack-foil" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".26"/>'
    '<stop offset=".1" stop-color="#ffffff" stop-opacity=".34"/>'
    '<stop offset=".26" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".7" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".36"/></linearGradient>'
)
#: The window's outline, and the bag's body between its two seals.
WINDOW = "M92,176 Q92,160 108,160 L292,160 Q308,160 308,176 L314,292 Q314,308 298,308 L102,308 Q86,308 86,292 Z"
BODY = "M84,56 L316,56 C322,120 340,190 338,262 Q337,306 326,334 L74,334 Q63,306 62,262 C60,190 78,120 84,56 Z"

#: One piece: its center, half its length, its turn in degrees, its color, and its own chance.
Piece = Callable[[float, float, float, float, str, random.Random], list[str]]


def _lit(d: str, color: str, extra: list[str]) -> list[str]:
    """A piece's outline in its color, its own marks, and the light over them."""
    return [
        _path(d, color, 1.2, stroke=_shade(color, 0.5)),
        *extra,
        f'<path d="{d}" fill="url(#snack-light)" stroke="none"/>',
    ]


def _oval(cx: float, cy: float, rx: float, ry: float, color: str) -> list[str]:
    """A lit round part. An ellipse and not a path: a pile of popcorn holds hundreds."""
    at = f'cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}"'
    return [f'<ellipse {at} fill="{color}" stroke="{_shade(color, 0.5)}" stroke-width="1"/>',
            f'<ellipse {at} fill="url(#snack-light)"/>']  # fmt: skip


def _placed(cls: str, cx: float, cy: float, turn: float, parts: list[str]) -> list[str]:
    """``parts``, drawn about the origin, turned and set down at ``(cx, cy)``."""
    at = f"translate({cx:.1f} {cy:.1f}) rotate({turn:.0f})"
    return [f'<g class="piece {cls}" transform="{at}">', *parts, "</g>"]


def _peanut(cx: float, cy: float, r: float, turn: float, color: str, rng: random.Random) -> list[str]:
    """A shelled peanut: a plump oval, the seam between its halves and its small tip."""
    a, b = r, r * 0.66
    seam = _line(f"M{-a * 0.8:.1f},{b * 0.1:.1f} Q0,{b * 0.42:.1f} {a * 0.86:.1f},{-b * 0.05:.1f}", 1.4, stroke=_shade(color, 0.4))
    tip = _path(_disc(a * 0.92, -b * 0.05, r * 0.16, r * 0.13), _shade(color, 0.25), 0.8)
    return _placed("peanut", cx, cy, turn, [tip, *_lit(_disc(0, 0, a, b), color, [seam])])


def _cashew(cx: float, cy: float, r: float, turn: float, color: str, rng: random.Random) -> list[str]:
    """A cashew: a thick crescent, one end fuller than the other, its crease along the back."""
    d = (f"M{-r:.1f},{r * 0.4:.1f} C{-r * 1.2:.1f},{-r * 0.3:.1f} {-r * 0.62:.1f},{-r * 0.84:.1f} {r * 0.06:.1f},{-r * 0.76:.1f} "
         f"C{r * 0.76:.1f},{-r * 0.7:.1f} {r * 1.26:.1f},{-r * 0.24:.1f} {r * 1.12:.1f},{r * 0.2:.1f} "
         f"C{r * 1.02:.1f},{r * 0.54:.1f} {r * 0.62:.1f},{r * 0.5:.1f} {r * 0.4:.1f},{r * 0.26:.1f} "
         f"C{r * 0.2:.1f},{r * 0.06:.1f} {-r * 0.1:.1f},{r * 0.1:.1f} {-r * 0.18:.1f},{r * 0.42:.1f} "
         f"C{-r * 0.28:.1f},{r * 0.84:.1f} {-r * 0.86:.1f},{r * 0.86:.1f} {-r:.1f},{r * 0.4:.1f} Z")  # fmt: skip
    crease = _line(f"M{-r * 0.72:.1f},{-r * 0.02:.1f} C{-r * 0.5:.1f},{-r * 0.5:.1f} {r * 0.4:.1f},{-r * 0.56:.1f} {r * 0.72:.1f},{r * 0.1:.1f}",
                   1.2, stroke=_shade(color, 0.3))  # fmt: skip
    return _placed("cashew", cx, cy, turn, _lit(d, color, [crease]))


def _almond(cx: float, cy: float, r: float, turn: float, color: str, rng: random.Random) -> list[str]:
    """An almond in its skin: a pointed drop with the grain running from its tip."""
    d = (f"M{r * 1.1:.1f},0 C{r * 0.6:.1f},{-r * 0.62:.1f} {-r * 0.3:.1f},{-r * 0.76:.1f} {-r * 0.8:.1f},{-r * 0.42:.1f} "
         f"C{-r * 1.1:.1f},{-r * 0.2:.1f} {-r * 1.1:.1f},{r * 0.2:.1f} {-r * 0.8:.1f},{r * 0.42:.1f} "
         f"C{-r * 0.3:.1f},{r * 0.76:.1f} {r * 0.6:.1f},{r * 0.62:.1f} {r * 1.1:.1f},0 Z")  # fmt: skip
    grain = _line(" ".join(f"M{r * 0.8:.1f},{r * t * 0.2:.1f} Q0,{r * t:.1f} {-r * 0.76:.1f},{r * t * 0.6:.1f}" for t in (-0.42, 0.0, 0.42)),
                  1.0, stroke=_shade(color, 0.45))  # fmt: skip
    return _placed("almond", cx, cy, turn, _lit(d, color, [grain]))


def _hazelnut(cx: float, cy: float, r: float, turn: float, color: str, rng: random.Random) -> list[str]:
    """A hazelnut: a round nut with its pale rough cap."""
    q = r * 0.74
    cap = _path(_disc(q * 0.5, 0, q * 0.36, q * 0.62), _mix(color, "#f3dfb8", 0.6), 0.8, stroke=_shade(color, 0.3))
    return _placed("hazelnut", cx, cy, turn, _lit(_disc(0, 0, q, q * 0.95), color, [cap]))


def _brazil(cx: float, cy: float, r: float, turn: float, color: str, rng: random.Random) -> list[str]:
    """A brazil nut: a long pale wedge with strips of its brown skin left on it."""
    d = (f"M{-r * 1.2:.1f},{r * 0.2:.1f} C{-r * 0.8:.1f},{-r * 0.6:.1f} {r * 0.7:.1f},{-r * 0.74:.1f} {r * 1.2:.1f},{r * 0.06:.1f} "
         f"C{r * 0.8:.1f},{r * 0.6:.1f} {-r * 0.7:.1f},{r * 0.68:.1f} {-r * 1.2:.1f},{r * 0.2:.1f} Z")  # fmt: skip
    skin = _line(f"M{-r * 0.8:.1f},{-r * 0.06:.1f} Q0,{-r * 0.42:.1f} {r * 0.8:.1f},{-r * 0.06:.1f} M{-r * 0.5:.1f},{r * 0.3:.1f} Q0,{r * 0.42:.1f} {r * 0.5:.1f},{r * 0.26:.1f}",
                 2.4, stroke="#8a5a34")  # fmt: skip
    return _placed("brazil", cx, cy, turn, _lit(d, color, [skin]))


def _popcorn(cx: float, cy: float, r: float, turn: float, color: str, rng: random.Random) -> list[str]:
    """A popped kernel: puffed lobes round a middle one, the brown hull showing between them."""
    out = []
    n = rng.choice((4, 5, 5))
    for i in range(n):
        a = math.tau * i / n + rng.uniform(-0.25, 0.25)
        q = r * rng.uniform(0.46, 0.6)
        out += _oval(r * 0.56 * math.cos(a), r * 0.52 * math.sin(a), q, q * 0.92, color)
    hull = _path(_disc(r * 0.16, r * 0.2, r * 0.24, r * 0.15), "#a8662a", 0.8, stroke="#7a4518")
    out += [*_oval(-r * 0.08, -r * 0.1, r * 0.5, r * 0.44, color), hull]
    return _placed("popcorn", cx, cy, turn, out)


def _coconut(cx: float, cy: float, r: float, turn: float, color: str, rng: random.Random) -> list[str]:
    """A coconut chip: a thin curled shaving, toasted brown along its outer edge."""
    b = rng.uniform(0.7, 0.95)
    outer = f"M{-r * 1.15:.1f},{r * 0.3:.1f} C{-r * 0.6:.1f},{-r * b:.1f} {r * 0.6:.1f},{-r * b:.1f} {r * 1.15:.1f},{r * 0.3:.1f}"
    d = f"{outer} C{r * 0.9:.1f},{r * 0.72:.1f} {r * 0.4:.1f},{r * 0.46:.1f} 0,{r * 0.5:.1f} C{-r * 0.4:.1f},{r * 0.46:.1f} {-r * 0.9:.1f},{r * 0.72:.1f} {-r * 1.15:.1f},{r * 0.3:.1f} Z"
    fold = _line(f"M{-r * 0.8:.1f},{r * 0.26:.1f} Q0,{-r * 0.24:.1f} {r * 0.8:.1f},{r * 0.26:.1f}", 1.0, stroke=_shade(color, 0.25))
    return _placed("coconut", cx, cy, turn, _lit(d, color, [fold, _line(outer, 2.6, stroke="#a8692f")]))


#: What a word in ``snack`` names: the pieces it draws, each with its own color. The first word
#: found is the one drawn, so "Mixed Nuts" is a mix and a popcorn is popcorn whatever flavors it.
PIECES: dict[str, tuple[tuple[Piece, str], ...]] = {
    "mixed": ((_peanut, "#d9a55c"), (_almond, "#94572c"), (_cashew, "#ecd09a"), (_hazelnut, "#a8683a"), (_brazil, "#e6cfa2")),
    "popcorn": ((_popcorn, "#fbf1d6"),),
    "peanut": ((_peanut, "#dca75e"),),
    "cashew": ((_cashew, "#ecd09a"),),
    "almond": ((_almond, "#94572c"),),
    "hazelnut": ((_hazelnut, "#a8683a"),),
    "brazil": ((_brazil, "#e6cfa2"),),
    "coconut": ((_coconut, "#fbf6ea"),),
}  # fmt: skip


def _salt(r: float, rng: random.Random) -> list[str]:
    """Salt: small white crystals, square and turned every way."""
    d = ""
    for _ in range(5):
        x, y = rng.uniform(-0.62, 0.62) * r, rng.uniform(-0.42, 0.36) * r
        s, a = rng.uniform(1.8, 2.7), rng.uniform(0, math.pi / 2)
        u, v = s * math.cos(a), s * math.sin(a)
        d += f"M{x + u:.1f},{y + v:.1f} L{x - v:.1f},{y + u:.1f} L{x - u:.1f},{y - v:.1f} L{x + v:.1f},{y - u:.1f} Z "
    return [f'<path class="salt" d="{d.strip()}" fill="#ffffff" stroke="#8c8f94" stroke-width=".5"/>']


def _glint(cls: str, r: float) -> list[str]:
    """The hard wet highlight of a glaze or a toffee coat."""
    d = f"M{-r * 0.56:.1f},{-r * 0.2:.1f} Q{-r * 0.2:.1f},{-r * 0.56:.1f} {r * 0.3:.1f},{-r * 0.44:.1f}"
    return [_tag(cls, _line(d, r * 0.17, ' stroke-opacity=".9"', "#ffffff"))]


def _honey(r: float, rng: random.Random) -> list[str]:
    """A honey glaze: a run of thicker honey over the piece, and its wet highlight."""
    d = _disc(r * rng.uniform(0.1, 0.3), -r * 0.22, r * 0.42, r * 0.16)
    return [f'<path d="{d}" fill="#a85a08" fill-opacity=".55" stroke="none"/>', *_glint("honey", r)]


def _toffee(r: float, rng: random.Random) -> list[str]:
    return _glint("toffee", r)


def _sugar(r: float, rng: random.Random) -> list[str]:
    """Sugar: a patch of thin golden syrup melted on the piece."""
    d = _disc(r * rng.uniform(-0.3, 0.3), -r * rng.uniform(0.0, 0.3), r * 0.4, r * 0.24)
    return [f'<path class="sugar" d="{d}" fill="#eab04a" fill-opacity=".6" stroke="none"/>']


#: What a word in ``snack`` coats every piece with: the tint it gives the piece (a color and how
#: far towards it), and what it leaves on top. "Sweet & Salty" is both.
COATS: dict[str, tuple[tuple[str, float] | None, Callable[[float, random.Random], list[str]]]] = {
    "honey": (("#d08a1e", 0.62), _honey),
    "toffee": (("#b8681c", 0.78), _toffee),
    "caramel": (("#b8681c", 0.78), _toffee),
    "sweet": (None, _sugar),
    "salt": (None, _salt),
}


def contents(snack: str) -> tuple[tuple[tuple[Piece, str], ...], tuple[str, ...]]:
    """The pieces ``snack`` holds and the :data:`COATS` on them, by the words it is named in."""
    words = snack.lower()
    pieces = next((p for word, p in PIECES.items() if word in words), None)
    if pieces is None:
        raise ValueError(f"{snack!r} names no piece a snack bag draws: add its word to kit_snacks.PIECES ({', '.join(PIECES)})")
    return pieces, tuple(word for word in COATS if word in words)


def _coated(pieces: tuple[tuple[Piece, str], ...], coats: tuple[str, ...], i: int, x: float, y: float, r: float,
            rng: random.Random) -> list[str]:  # fmt: skip
    """The ``i``-th piece of a pile, set down at ``(x, y)`` under its coats."""
    draw, color = pieces[i % len(pieces)]
    for tint, _ in (COATS[c] for c in coats):
        color = _mix(color, *tint) if tint else color
    color = _mix(color, "#5a3010", rng.uniform(0.0, 0.1))  # no two pieces roast alike
    turn = rng.uniform(-70, 70)
    body = draw(x, y, r, turn, color, rng)
    top = [part for c in coats for part in COATS[c][1](r, rng)]
    # the coat lies level under the light, whichever way its piece is turned
    return [*body, f'<g transform="translate({x:.1f} {y:.1f})">', *top, "</g>"] if top else body


def _pile(pieces: tuple[tuple[Piece, str], ...], coats: tuple[str, ...], rng: random.Random) -> list[str]:
    """The window's pile, back row first, each row set between the pieces of the one behind."""
    r = 19.5
    out: list[str] = []
    i = rng.randrange(len(pieces))
    for row, y in enumerate((172.0, 199.0, 226.0, 253.0, 280.0, 304.0)):
        for col in range(7 if row % 2 else 6):
            x = 200 + (col - (3 if row % 2 else 2.5)) * 37 + rng.uniform(-4, 4)
            out += _coated(pieces, coats, i, x, y + rng.uniform(-4, 4), r * rng.uniform(0.94, 1.12), rng)
            i += 1
        i += 2  # a mix does not line its nuts up in columns
    return out


def _seal(y: float, edge: float, color: str) -> list[str]:
    """A crimped seal ``y`` to ``edge``, its outer side cut in teeth."""
    left, right = 82.0, 318.0
    tooth = -5 if edge < y else 5
    n = 24
    teeth = " ".join(f"L{left + (right - left) * i / n:.1f},{edge + (tooth if i % 2 else 0):.1f}" for i in range(n + 1))
    ribs = " ".join(f"M{x},{y:.0f} L{x},{edge:.0f}" for x in range(92, 316, 9))
    return [_path(f"M{left},{y:.1f} {teeth} L{right},{y:.1f} Z", _shade(color, 0.18)),
            _line(ribs, 1.0, ' stroke-opacity=".35"')]  # fmt: skip


def snack_bag(
    paint: str, fill: Fill, label: str | None, snack: str = "", pack_size: str | None = None,
    brand: str | None = None,
) -> list[str]:  # fmt: skip
    """A filled bag of ``snack``: see the module docstring. With no ``brand`` it is the flavor's
    own color (or its patterned ``paint``) and carries no mark; with no ``pack_size`` it prints
    none and is drawn at the full weight's size; with nothing named it holds mixed nuts."""
    pieces, coats = contents(snack or label or "Mixed Nuts")
    marks = kit._MARKS
    rng = random.Random(zlib.crc32(f"{snack}|{marks.get('line')}|{marks.get('ending')}".encode()))
    house = HOUSE_STYLES.get(brand or "")
    solid = wrapper_color(house.color if house else fill.base)
    bag = solid if house or fill.pattern == "solid" else paint
    k = own_scale(pack_size, FULL_G, SMALLEST)
    out = [
        *_seal(58, 32, solid),
        *_seal(332, 352, solid),
        _tag("bag", _path(BODY, bag)),
        f'<path d="{BODY}" fill="url(#snack-foil)" stroke="none"/>',
        # the foil puckers where it is sealed
        _line("M110,62 Q114,74 108,88 M160,62 Q158,70 162,78 M246,62 Q250,72 244,80 M292,62 Q288,76 296,92 "
              "M104,328 Q108,320 104,314 M296,328 Q292,320 298,314", 1.6, ' stroke-opacity=".4"'),
        _tag("accent", _path(_rect(83, 60, 234, 8), fill.base, 1.0)),
    ]  # fmt: skip
    if house:
        out += [
            '<g class="brand-mark">',
            _path(_disc(118, 114, 25, 25), "#ffffff", LW_DETAIL),
            mark_svg(house.mark, 118, 114, 33, solid),
            "</g>",
            *_panel(152, 80, 156, 70, label, 30),
        ]
    else:
        out += _panel(104, 80, 192, 70, label, 36)
    out += [
        '<clipPath id="snack-window">' + f'<path d="{WINDOW}"/></clipPath>',
        _tag("window", _path(WINDOW, _shade(solid, 0.6), 1.0)),
        '<g clip-path="url(#snack-window)">',
        *_pile(pieces, coats, rng),
        "</g>",
        _line(WINDOW, 3.0, stroke=_mix(solid, "#ffffff", 0.55)),
        _line("M104,196 Q104,174 126,172 L170,171", 5, ' stroke-opacity=".5"', "#ffffff"),
    ]
    if pack_size:
        out += [
            _tag("weight", _path("M244,286 L322,286 L322,316 L244,316 Z", "#ffffff", LW_DETAIL)),
            _word(pack_size, 283, 301, 70, 24),
        ]
    start = rng.randrange(len(pieces))
    for i, (x, y) in enumerate(((70, 334), (112, 346), (158, 340), (206, 350), (254, 342), (300, 348), (338, 334))):
        out += _coated(pieces, coats, start + i, x, y, 20.0, rng)
    ground = (f'<ellipse class="ground" cx="200" cy="{195 + 163 * k:.1f}" rx="{164 * k:.1f}" ry="12" '
              'fill="#000000" fill-opacity=".16"/>')  # fmt: skip
    return [LIGHT, ground, *_scaled(k, out, "snack-bag")]


register({"snack_bag": snack_bag})
