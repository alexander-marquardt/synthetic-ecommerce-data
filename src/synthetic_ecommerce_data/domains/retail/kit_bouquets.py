"""The hand-tied bouquets of :mod:`kit_more`, drawn in the flowers and the wrapping their records
state (gen#1192).

Every flower head is its own petals, lit from the upper left. ``wrap`` is how the bouquet comes: in
a kraft paper cone, in a collar of paper round a hand-tied bunch, in an open gift box, or in clear
film over a bag of water.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    Fill,
    _highlight,
    _line,
    _mix,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded

GOLD, KRAFT, GREEN = "#d6b56a", "#c9a77c", "#5a8f4a"
TWINE = "#b98d55"
WRAPS = ("kraft", "collar", "gift box", "water")
LEAVES = ("rose", "eucalyptus", "ruscus")
#: The heads in each row, back row first, by how many flowers the bouquet has.
ROWS = {5: (2, 3), 6: (3, 3), 7: (3, 4), 8: (3, 3, 2), 9: (3, 4, 2), 10: (3, 4, 3), 11: (4, 4, 3), 12: (4, 5, 3)}

Head = tuple[float, float, float]


def _heads(n: int) -> list[Head]:
    """Where the ``n`` heads sit, (x, y, radius), back row first: a low dome over the wrapping."""
    rows = ROWS[n]
    r = {2: 50.0, 3: 46.0}[len(rows)] - (0.9 * (n - 8) if n > 8 else 0)
    gap = 1.56 * r
    out = []
    for j, count in enumerate(rows):
        y = (84.0 if len(rows) == 3 else 100.0) + j * 1.24 * r
        for i in range(count):
            u = i - (count - 1) / 2
            out.append((200 + u * gap, y + 4.5 * u * u, r))
    return out


def _blob(x: float, y: float, r: float, turn: float, wide: float = 1.0) -> str:
    """The rounded outline of one cupped petal, its free edge ``r`` out from (x, y) at ``turn``."""
    a = math.radians(turn)
    c, s = math.cos(a), math.sin(a)

    def at(u: float, v: float) -> str:
        return f"{x + (u * c - v * s) * r:.1f},{y + (u * s + v * c) * r:.1f}"

    w = wide
    return (
        f"M{at(-0.25, -0.5 * w)} C{at(0.2, -1.0 * w)} {at(0.9, -0.85 * w)} {at(0.97, -0.2 * w)} "
        f"Q{at(1.05, 0)} {at(0.97, 0.2 * w)} C{at(0.9, 0.85 * w)} {at(0.2, 1.0 * w)} {at(-0.25, 0.5 * w)} Z"
    )


def _rose(x: float, y: float, r: float, paint: str, base: str, turn: float) -> str:
    """An open rose from above: three rings of petals round a tight spiral heart, each petal's edge
    lit toward the light and its root in the shade of the ring inside it."""
    edge, deep = _shade(base, 0.42), _shade(base, 0.3)
    out = [_path(" ".join(_blob(x + 0.3 * r * math.cos(math.radians(turn + 72 * i)), y + 0.3 * r * math.sin(math.radians(turn + 72 * i)), 0.7 * r, turn + 72 * i) for i in range(5)), paint, 3.4, ' class="bloom"')]
    for ring, (count, off, size, tone) in enumerate(((5, 0.3, 0.7, 0.0), (5, 0.16, 0.56, 0.07), (4, 0.07, 0.4, 0.15))):
        start = turn + 36 * ring
        for i in range(count):
            a = start + 360 / count * i
            px, py = x + off * r * math.cos(math.radians(a)), y + off * r * math.sin(math.radians(a))
            facing = math.cos(math.radians(a + 120))  # 1 toward the light, -1 away from it
            color = _shade(base, tone + 0.1 * (1 - facing) / 2) if facing < 0.3 else _tint(_shade(base, tone), 0.16 * facing)
            out.append(_path(_blob(px, py, size * r, a), color, 1.1, "", edge))
            # the petal's rolled lip
            lip = [(px + size * r * 0.86 * math.cos(math.radians(a + d)), py + size * r * 0.86 * math.sin(math.radians(a + d))) for d in (-34, 0, 34)]
            (x0, y0), (x1, y1), (x2, y2) = lip
            out.append(_highlight(f"M{x0:.1f},{y0:.1f} Q{x1 + 0.1 * (x1 - x):.1f},{y1 + 0.1 * (y1 - y):.1f} {x2:.1f},{y2:.1f}", 0.055 * r, 0.5 if facing > -0.3 else 0.2))
    k = 0.24 * r
    heart = f"M{x - k:.1f},{y:.1f} C{x - k:.1f},{y - 1.2 * k:.1f} {x + k:.1f},{y - 1.2 * k:.1f} {x + k:.1f},{y:.1f} C{x + k:.1f},{y + 1.1 * k:.1f} {x - 0.7 * k:.1f},{y + 1.1 * k:.1f} {x - 0.7 * k:.1f},{y:.1f} C{x - 0.6 * k:.1f},{y - 0.7 * k:.1f} {x + 0.5 * k:.1f},{y - 0.7 * k:.1f} {x + 0.5 * k:.1f},{y:.1f} Q{x + 0.3 * k:.1f},{y + 0.5 * k:.1f} {x - 0.2 * k:.1f},{y + 0.3 * k:.1f}"
    return "".join([
        *out,
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{k:.1f}" fill="{deep}"/>',
        _line(heart, 0.05 * r, "", _shade(base, 0.55)),
        _highlight(heart, 0.035 * r, 0.45, ' transform="translate(-1 -1.2)"'),
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.98 * r:.1f}" fill="url(#bloom-light)"/>',
    ])  # fmt: skip


def _gerbera(x: float, y: float, r: float, paint: str, base: str, turn: float) -> str:
    """A gerbera: two rings of long narrow petals round a dark eye ringed with pollen."""
    edge = _shade(base, 0.45)
    out = []
    for ring, (reach, tone) in enumerate(((1.06, _shade(base, 0.16)), (0.9, paint))):
        petals = []
        for i in range(18):
            a = turn + 20 * i + 10 * ring
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))

            def at(u: float, v: float, c: float = c, s: float = s) -> str:
                return f"{x + (u * c - v * s) * r:.1f},{y + (u * s + v * c) * r:.1f}"

            petals.append(f"M{at(0.2, 0)} C{at(0.45, -0.17)} {at(reach - 0.1, -0.16)} {at(reach, 0)} C{at(reach - 0.1, 0.16)} {at(0.45, 0.17)} {at(0.2, 0)} Z")
        out.append(_path(" ".join(petals), tone, 1.1, ' class="bloom"' if ring else "", edge))
    ribs = " ".join(f"M{x + 0.4 * r * math.cos(a):.1f},{y + 0.4 * r * math.sin(a):.1f} L{x + 0.78 * r * math.cos(a):.1f},{y + 0.78 * r * math.sin(a):.1f}" for a in (math.radians(turn + 20 * i + 10) for i in range(18)))
    dots = [(x + q * r * math.cos(a), y + q * r * math.sin(a)) for q, n in ((0.3, 18), (0.2, 11)) for a in (2 * math.pi * i / n for i in range(n))]
    return "".join([
        *out,
        _highlight(ribs, 1.4, 0.4),
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.36 * r:.1f}" fill="#4a3018" stroke="{INK}" stroke-width="1.2"/>',
        *[f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{0.04 * r:.1f}" fill="#e9b64a"/>' for px, py in dots],
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.11 * r:.1f}" fill="#8f9a45"/>',
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#bloom-light)"/>',
    ])  # fmt: skip


def _leaf(x: float, y: float, n: float, width: float, turn: float, color: str, glossy: bool = True) -> str:
    """One leaf from its stalk at (x, y), ``n`` long, its lower half shaded and its midrib drawn."""
    h = width / 1.5
    up = f"C{0.2 * n:.1f},{-h:.1f} {0.68 * n:.1f},{-h:.1f} {n:.1f},0"
    down = f"C{0.68 * n:.1f},{h:.1f} {0.2 * n:.1f},{h:.1f} 0,0"
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({turn:g})">'
        f'<path class="leaf" fill="{color}" d="M0,0 {up} {down} Z" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
        + _dim(f"M0,0 L{n:.1f},0 {down} Z", 0.18)
        + _line(f"M0,0 L{0.92 * n:.1f},0", 1.1, "", _shade(color, 0.4))
        + (_highlight(f"M{0.2 * n:.1f},{-0.3 * h:.1f} Q{0.45 * n:.1f},{-0.55 * h:.1f} {0.72 * n:.1f},{-0.32 * h:.1f}", 2.4, 0.45) if glossy else "")
        + "</g>"
    )


def _sprig(x: float, y: float, n: float, turn: float, color: str, leaves: str) -> str:
    """A stem of foliage from (x, y): eucalyptus in paired round leaves, ruscus or rose in pointed
    ones, each stem ending in a leaf."""
    a = math.radians(turn)
    out = [_line(f"M{x:.1f},{y:.1f} L{x + 0.9 * n * math.cos(a):.1f},{y + 0.9 * n * math.sin(a):.1f}", 3, "", _shade(color, 0.35))]
    size, width, spread = {"eucalyptus": (0.34, 0.32, 62), "ruscus": (0.42, 0.18, 42), "rose": (0.5, 0.3, 48)}[leaves]
    steps = (0.3, 0.52, 0.74) if leaves != "rose" else (0.45,)
    for t in steps:
        px, py = x + t * n * math.cos(a), y + t * n * math.sin(a)
        out += [_leaf(px, py, size * n * (1.1 - 0.35 * t), width * n * (1.1 - 0.35 * t), turn + side * spread, color, leaves != "eucalyptus") for side in (-1, 1)]
    px, py = x + 0.78 * n * math.cos(a), y + 0.78 * n * math.sin(a)
    return "".join([*out, _leaf(px, py, size * n * 0.8, width * n * 0.8, turn, color, leaves != "eucalyptus")])


def _greens(foliage: str, leaves: str) -> list[str]:
    """The foliage that shows round the heads: seven sprigs fanned over the dome."""
    return [
        _sprig(x, y, n, turn, foliage, leaves)
        for x, y, n, turn in (
            (96, 150, 76, -164), (304, 150, 76, -16), (104, 120, 92, -136), (296, 120, 92, -44),
            (152, 92, 70, -112), (248, 92, 70, -68), (200, 84, 62, -90),
        )
    ]  # fmt: skip


def _bow(x: float, y: float, k: float, color: str) -> list[str]:
    """A tied satin bow, ``k`` across each loop, its tails hanging."""
    dark = _shade(color, 0.3)
    out = []
    for s in (-1, 1):
        tail = f"M{x:g},{y:g} Q{x + s * 0.2 * k:.1f},{y + 0.5 * k:.1f} {x + s * 0.5 * k:.1f},{y + 1.05 * k:.1f} L{x + s * 0.66 * k:.1f},{y + 0.9 * k:.1f} L{x + s * 0.84 * k:.1f},{y + 0.94 * k:.1f} Q{x + s * 0.5 * k:.1f},{y + 0.4 * k:.1f} {x:g},{y:g} Z"
        loop = f"M{x:g},{y:g} C{x + s * 0.4 * k:.1f},{y - 0.62 * k:.1f} {x + s * k:.1f},{y - 0.6 * k:.1f} {x + s * k:.1f},{y - 0.04 * k:.1f} C{x + s * k:.1f},{y + 0.44 * k:.1f} {x + s * 0.4 * k:.1f},{y + 0.34 * k:.1f} {x:g},{y:g} Z"
        hole = f"M{x + s * 0.3 * k:.1f},{y - 0.06 * k:.1f} C{x + s * 0.5 * k:.1f},{y - 0.34 * k:.1f} {x + s * 0.84 * k:.1f},{y - 0.34 * k:.1f} {x + s * 0.84 * k:.1f},{y - 0.04 * k:.1f} C{x + s * 0.8 * k:.1f},{y + 0.18 * k:.1f} {x + s * 0.5 * k:.1f},{y + 0.14 * k:.1f} {x + s * 0.3 * k:.1f},{y - 0.06 * k:.1f} Z"
        out += [*_shaded(tail, color, "wrap-light", 1.8), *_shaded(loop, color, "wrap-light", 1.8), _path(hole, dark, 1.1), _highlight(f"M{x + s * 0.3 * k:.1f},{y - 0.32 * k:.1f} Q{x + s * 0.6 * k:.1f},{y - 0.52 * k:.1f} {x + s * 0.84 * k:.1f},{y - 0.34 * k:.1f}", 2.6, 0.7)]
    knot = f"M{x - 0.18 * k:.1f},{y - 0.2 * k:.1f} Q{x:g},{y - 0.28 * k:.1f} {x + 0.18 * k:.1f},{y - 0.2 * k:.1f} L{x + 0.16 * k:.1f},{y + 0.2 * k:.1f} Q{x:g},{y + 0.27 * k:.1f} {x - 0.16 * k:.1f},{y + 0.2 * k:.1f} Z"
    return [*out, *_shaded(knot, color, "wrap-light", 1.8)]


def _stems(top: float, foot: float, spread: float, color: str, n: int = 9) -> list[str]:
    """The cut stems of a hand-tied bunch, crossing at the tie and fanning out below it."""
    out = []
    for i in range(n):
        u = 2 * i / (n - 1) - 1
        d = f"M{200 - 10 * u:.1f},{top:g} L{200 + spread * u:.1f},{foot - 5 * u * u:.1f}"
        out += [_line(d, 9.5, "", INK), _line(d, 7, "", _shade(color, 0.12 + 0.2 * (i % 3) / 2)), _highlight(d, 1.8, 0.4, ' transform="translate(-1.6 0)"')]
    return out


def _creases(color: str, *lines: str) -> list[str]:
    """Folds in paper: each a dark line with the light caught beside it."""
    d = " ".join(lines)
    return [_line(d, 1.5, ' stroke-opacity=".6"', _shade(color, 0.45)), _highlight(d, 1.8, 0.45, ' transform="translate(2.4 1)"')]


def _kraft(paper: str, stem: str) -> tuple[list[str], list[str]]:
    """(behind the flowers, before them): a cone of wrapping paper tied with a ribbon bow, the long
    stems showing at its foot."""
    back = "M36,186 L58,92 L112,112 L146,60 L200,88 L254,60 L288,112 L342,92 L364,186 Q200,262 36,186 Z"
    left = "M30,168 Q96,210 214,226 L250,300 L222,332 L160,332 L130,290 Z"
    right = "M370,168 Q292,214 176,232 L172,332 L240,332 L270,290 Z"
    return [*_stems(316, 360, 52, stem, 11), *_shaded(back, _tint(paper, 0.28), "wrap-light", 2.6)], [
        *_shaded(left, _shade(paper, 0.06), "wrap-light"),
        *_shaded(right, paper, "wrap-light"),
        *_creases(paper, "M84,200 L160,296", "M130,216 L176,296", "M330,196 L236,296", "M290,214 L216,300", "M244,224 L204,292"),
        _dim("M370,168 Q292,214 176,232 L176,244 Q296,226 362,184 Z", 0.14),
    ]


def _collar(paper: str, stem: str) -> tuple[list[str], list[str]]:
    """(behind, before): a hand-tied bunch standing in a short ruffled collar of paper, its stems
    long and bare below the tie."""
    back = "M30,178 L44,108 L92,112 L118,58 L170,72 L200,44 L230,72 L282,58 L308,112 L356,108 L370,178 Q200,262 30,178 Z"
    front = "M28,168 Q58,206 92,192 Q118,226 154,206 Q178,236 204,212 Q234,234 254,204 Q288,222 312,190 Q346,202 372,168 L342,216 Q292,258 238,284 L162,284 Q104,256 58,216 Z"
    return [*_shaded(back, _tint(paper, 0.3), "wrap-light", 2.6), *_stems(272, 360, 66, stem)], [
        *_shaded(front, paper, "wrap-light"),
        *_creases(paper, "M70,206 L176,280", "M112,214 L186,280", "M154,210 L194,278", "M204,216 L202,278", "M254,210 L210,278", "M296,212 L218,280", "M338,200 L226,280"),
        _dim("M372,168 L342,216 Q292,258 238,284 L214,284 Q300,230 312,190 Q346,202 372,168 Z", 0.1),
    ]


def _gift_box(paper: str) -> tuple[list[str], list[str]]:
    """(behind, before): an open square gift box, its inside behind the flowers and its front before
    them."""
    inside = "M48,196 L80,150 L320,150 L352,196 L352,230 L48,230 Z"
    front = "M42,200 L358,200 L346,358 L54,358 Z"
    lip = "M36,194 L364,194 L361,218 L39,218 Z"
    return [*_shaded(inside, _shade(paper, 0.3), "wrap-light", 2.6)], [
        *_shaded(front, paper, "wrap-light"),
        _dim("M40,218 L360,218 L358,230 L42,230 Z", 0.2),
        *_shaded(lip, _tint(paper, 0.2), "wrap-light", 2.4),
        _highlight("M44,199 L352,199", 2.4, 0.6),
        _highlight("M56,238 L66,346", 4, 0.4),
    ]


def _water(stem: str) -> tuple[list[str], list[str]]:
    """(behind, before): clear film gathered under the heads and round a bag of water that the stems
    stand in."""
    film, water = "#e3eff3", "#a9d3e2"
    back = "M34,176 L50,96 L104,110 L140,58 L200,84 L260,58 L296,110 L350,96 L366,176 Q200,250 34,176 Z"
    bag = "M176,258 C96,262 78,300 88,334 Q98,358 200,358 Q302,358 312,334 C322,300 304,262 224,258 Z"
    level = "M84,296 Q200,312 316,296 Q318,318 311,335 Q300,357 200,357 Q100,357 89,335 Q82,318 84,296 Z"
    sheet = "M30,166 Q108,222 200,226 Q292,222 370,166 Q318,232 236,262 L164,262 Q82,232 30,166 Z"
    return [*_shaded(back, film, "wrap-light", 2.4)], [
        _path(bag, film, 2.6),
        _path(level, water, 1.4, "", _shade(water, 0.35)),
        *_stems(250, 344, 62, stem, 9),
        f'<path class="water" d="{level}" fill="{water}" fill-opacity=".5"/>',
        f'<path d="{bag}" fill="url(#wrap-light)"/>',
        _highlight("M104,290 Q98,318 112,338 M124,282 Q118,300 120,314", 6, 0.85),
        _highlight("M292,288 Q302,316 290,338", 3.5, 0.7),
        *[f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" fill-opacity=".5" stroke="#ffffff" stroke-width="1.2"/>' for x, y, r in ((138, 326, 4), (150, 314, 2.6), (262, 322, 4.4), (252, 338, 3), (276, 310, 2.6))],
        _path(sheet, film, 2.4, ' fill-opacity=".9"'),
        f'<path d="{sheet}" fill="url(#wrap-light)"/>',
        *_creases(film, "M76,206 L178,258", "M124,220 L188,256", "M200,228 L200,256", "M276,220 L212,256", "M324,206 L222,258"),
        _lit("M52,186 Q84,212 122,222 L172,258 L160,258 Q92,230 52,186 Z", 0.8),
    ]


def bouquet(
    paint: str,
    fill: Fill,
    label: str | None,
    stems: str = "9",
    foliage: str = GREEN,
    wrap: str = "kraft",
    leaves: str = "rose",
    flowers: str = "rose",
    ribbon: str = "twine",
) -> list[str]:
    """A bouquet of ``stems`` flowers in the record's fill: roses, or roses with gerberas among them
    (``rose, gerbera``), with sprigs of ``leaves`` in ``foliage``, wrapped as ``wrap`` says and tied
    with twine or a gold ribbon."""
    n = int(stems)
    if n not in ROWS:
        raise ValueError(f"a bouquet has 5 to 12 stems, not {n}")
    if wrap not in WRAPS or leaves not in LEAVES:
        raise ValueError(f"unknown wrap {wrap!r} or leaves {leaves!r}")
    kinds = flowers.split(", ")
    draw = {"rose": _rose, "gerbera": _gerbera}
    green = _shade(GREEN, 0.15)
    back, front = {
        "kraft": lambda: _kraft(KRAFT, green),
        "collar": lambda: _collar(_mix(KRAFT, "#f6efe2", 0.55), green),
        "gift box": lambda: _gift_box(_mix(KRAFT, "#f6efe2", 0.35)),
        "water": lambda: _water(green),
    }[wrap]()
    out = [
        _light("wrap-light", 0.36, 0.26),
        '<radialGradient id="bloom-light" cx=".3" cy=".24" r=".85"><stop offset="0" stop-color="#ffffff" stop-opacity=".34"/>'
        '<stop offset=".4" stop-color="#ffffff" stop-opacity="0"/><stop offset=".58" stop-color="#000000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000000" stop-opacity=".34"/></radialGradient>',
        _shadow(200, 358, 150 if wrap == "gift box" else 80),
        *back,
        *_greens(foliage, leaves),
    ]  # fmt: skip
    heads = _heads(n)
    for i, (x, y, r) in enumerate(heads):
        out.append(draw[kinds[i % len(kinds)]](x, y, r, paint, fill.base, 47.0 * i))
    # a few leaves before the heads, in the gaps between the rows
    for x, y, turn in ((126, 196, -150), (276, 196, -30), (200, 208, -90)):
        out.append(_leaf(x, y, 44, 26 if leaves != "ruscus" else 17, turn, foliage, leaves != "eucalyptus"))
    out += front
    tie = {"kraft": 300.0, "collar": 284.0, "gift box": 276.0, "water": 262.0}[wrap]
    if wrap == "gift box":
        band = "M44,262 L356,262 L354,290 L46,290 Z"
        out += [*_shaded(band, GOLD, "wrap-light", 1.8), _highlight("M50,267 L350,267", 2, 0.6)]
    elif ribbon == "gold":
        band = f"M134,{tie - 14:g} Q200,{tie:g} 266,{tie - 14:g} L256,{tie + 10:g} Q200,{tie + 22:g} 144,{tie + 10:g} Z"
        out += [*_shaded(band, GOLD, "wrap-light", 1.8)]
    else:
        half = 42 if wrap != "kraft" else 64
        for k in (-7, 0, 7):
            d = f"M{200 - half},{tie + k:g} Q200,{tie + k + 9:g} {200 + half},{tie + k:g}"
            out += [_line(d, 7.5, "", INK), _line(d, 5, ' stroke-dasharray="5 1.5"', TWINE), _highlight(d, 1.3, 0.5, ' stroke-dasharray="3 4"')]
    out += _bow(200, tie + 2, 48, GOLD if ribbon == "gold" else TWINE)
    return [*out, *(_panel(150, 318, 100, 30, label, 18) if label else [])]
