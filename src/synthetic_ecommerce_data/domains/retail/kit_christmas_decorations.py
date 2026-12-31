"""The Christmas tree decorations: glass, felt and wood snowflakes and stars (gen#1197).

Each is drawn as its record describes it: a flat cut-glass snowflake on a thread, a stitched felt
one, three shatterproof ones on the card they are given on, a mouth-blown star on a ribbon, six
wooden stars on jute loops and a hollow bauble star in its box of tissue. ``finish`` is the SKU's own
(:func:`kit_festive_parts.finished`). :mod:`christmas_garden_looks` says which product is which.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_festive_parts import (
    GOLD,
    JUTE,
    SILVER,
    dot,
    finished,
    flake,
    globe,
    light,
    moved,
    ribbon_bow,
    rounded,
    specks,
    star,
    twine,
    washed,
)

THREAD = "#8d8f98"


def _arms(cx: float, cy: float, r: float, at: float) -> list[tuple[float, float]]:
    """A point ``at`` of the way along each of a snowflake's six arms."""
    return [
        (cx + r * at * math.cos(math.radians(a)), cy + r * at * math.sin(math.radians(a)))
        for a in range(-90, 270, 60)
    ]


def _veins(cx: float, cy: float, r: float, at: float = 0.86) -> str:
    """The ridge down each arm of a snowflake and the two side ridges that meet it."""
    out = []
    for a in range(-90, 270, 60):
        ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
        tip = (cx + r * at * ux, cy + r * at * uy)
        out.append(f"M{cx:.1f},{cy:.1f} L{tip[0]:.1f},{tip[1]:.1f}")
        for side in (-1, 1):
            fx, fy = cx + r * 0.46 * ux, cy + r * 0.46 * uy
            b = math.radians(a + side * 42)
            out.append(f"M{fx:.1f},{fy:.1f} l{r * 0.34 * math.cos(b):.1f},{r * 0.34 * math.sin(b):.1f}")
    return " ".join(out)


def _facets(cx: float, cy: float, r: float) -> list[str]:
    """The cut faces of a glass snowflake: a hexagon at its heart, each side lit in its turn."""
    out = []
    corners = _arms(cx, cy, r, 0.36)
    for i, (x, y) in enumerate(corners):
        nx, ny = corners[(i + 1) % 6]
        mx, my = (x + nx) / 2 - cx, (y + ny) / 2 - cy
        toward = -(mx + 1.6 * my) / math.hypot(mx, my) / 1.9
        color, opacity = ("#ffffff", 0.12 + 0.45 * toward) if toward > 0 else ("#000000", 0.05 - 0.17 * toward)
        out.append(f'<path d="M{cx:g},{cy:g} L{x:.1f},{y:.1f} L{nx:.1f},{ny:.1f} Z" fill="{color}" fill-opacity="{opacity:.2f}"/>')
    ring = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in corners) + " Z"
    return [*out, _line(ring, 1.4, ' stroke-opacity=".5"')]


def glass_snowflake(paint: str, fill: Fill, label: str | None, finish: str = "") -> list[str]:
    """A flat snowflake of cut glass, bevelled at its edge, on a fine hanging thread."""
    cx, cy, r = 200, 212, 172
    d = rounded(flake(cx, cy, r, "cut"), 7)
    inner = rounded(flake(cx, cy, r * 0.86, "cut"), 6)
    edge = _shade(fill.base, 0.3)
    return [
        light("flake-light", 0.5, 0.3),
        _shadow(cx, 376, 108),
        _line(f"M{cx},52 Q{cx - 30},14 {cx},12 Q{cx + 30},14 {cx},52", 2.6, "", THREAD),
        # the thickness of the glass, seen under its lower edge
        f'<g transform="translate(4 6)">{_path(d, edge)}</g>',
        *finished(d, inner, paint, fill.base, finish, "flake-light", _arms(cx, cy, r, 0.62)),
        _line(d, 1.6, ' stroke-opacity=".7"', "#ffffff"),
        _line(_veins(cx, cy, r), 5, ' stroke-opacity=".26"', edge),
        moved("translate(-1.6 -2)", _line(_veins(cx, cy, r), 2.4, ' stroke-opacity=".8"', "#ffffff")),
        *_facets(cx, cy, r),
        dot(cx, 56, 6, _shade(edge, 0.3), 1.4),
        _highlight("M176,92 L190,70 M98,150 L82,142 M118,130 L104,120", 6, 0.75),
    ]


def felt_snowflake(paint: str, fill: Fill, label: str | None, finish: str = "") -> list[str]:
    """A snowflake cut by hand from two layers of wool felt and sewn round its edge."""
    cx, cy, r = 200, 212, 168
    d = rounded(flake(cx, cy, r, "soft"), 19)
    seam = rounded(flake(cx, cy, r * 0.9, "soft"), 17)
    thread = GOLD if finish == "Gilded" else ("#c8312e" if fill.base.startswith("#ef") else "#ffffff")
    wool = (_shade(fill.base, 0.16), _tint(fill.base, 0.3), _shade(fill.base, 0.09))
    name = f"wool-{fill.base.lstrip('#')}"
    return [
        light("felt-light", 0.24, 0.26),
        specks(name, wool, 170, 2.4, 72),
        _shadow(cx, 374, 104),
        *twine(f"M{cx - 7},58 Q{cx - 34},12 {cx},12 Q{cx + 34},12 {cx + 7},58", 4, thread if finish == "Gilded" else "#d9d2c2"),
        f'<g transform="translate(4 7)">{_path(d, _shade(fill.base, 0.28))}</g>',
        *finished(d, "", paint, fill.base, finish, "felt-light", _arms(cx, cy, r, 0.84)),
        washed(d, name),
        # a running stitch, sunk a little into the wool
        moved("translate(1.2 1.6)", _line(seam, 4.4, ' stroke-opacity=".3" stroke-dasharray="11 8"', "#000000")),
        _line(seam, 3.6, ' stroke-dasharray="11 8"', thread),
        _line(_veins(cx, cy, r, 0.7), 4, ' stroke-dasharray="9 7"', thread),
        dot(cx, cy, 15, _shade(thread, 0.08), LW_DETAIL),
        *[dot(cx + dx, cy + dy, 2.2, INK) for dx, dy in ((-4, -4), (4, -4), (-4, 4), (4, 4))],
        _highlight(f"M{cx - 10},{cy - 7} Q{cx - 5},{cy - 12} {cx + 2},{cy - 12}", 2.4, 0.7),
    ]


CARD = "#2f4a45"


def snowflake_trio(paint: str, fill: Fill, label: str | None, finish: str = "") -> list[str]:
    """Three molded snowflakes, large, middling and small, tied to the card they are given on."""
    board = rounded([(48, 26), (352, 26), (352, 366), (48, 366)], 16)
    r = 90
    d = rounded(flake(0, 0, r, "soft"), 7)
    # the one molding, drawn once and laid in its three sizes
    name = f"trio-{fill.base.lstrip('#')}-{finish.lower()}"
    molded = [
        _line(f"M-9,{-r - 12} L0,{-r + 7} L9,{-r - 12}", 2.4, "", GOLD),
        f'<path transform="translate(4 7)" d="{d}" fill="#000000" fill-opacity=".34"/>',
        *finished(d, "", paint, fill.base, finish, "trio-light", _arms(0, 0, r, 0.84), 2.6, 0.8),
        _line(_veins(0, 0, r), 5, ' stroke-opacity=".3"', _shade(fill.base, 0.45)),
        _line(_veins(-1, -1.4, r), 2.2, ' stroke-opacity=".85"', "#ffffff"),
        dot(0, 0, 8, _tint(fill.base, 0.35), 1.4),
    ]
    return [
        light("trio-card", 0.2, 0.3),
        light("trio-light", 0.6, 0.34),
        specks("trio-snow", ("#ffffff",), 9, 2.4, 96),
        _shadow(200, 366, 152),
        _path(board, CARD),
        washed(board, "trio-card"),
        f'<path d="{board}" fill="url(#trio-snow)" fill-opacity=".35"/>',
        _line(rounded([(60, 38), (340, 38), (340, 354), (60, 354)], 10), 2, "", GOLD),
        f'<rect x="176" y="46" width="48" height="13" rx="6.5" fill="#f7f4ec" stroke="{INK}" stroke-width="2"/>',
        f'<defs><g id="{name}">{"".join(molded)}</g></defs>',
        *[
            f'<use class="item" href="#{name}" transform="translate({x} {y}) scale({s})"/>'
            for x, y, s in ((162, 164, 1), (264, 276, 0.76), (118, 296, 0.52))
        ],
    ]


def _puffed(cx: float, cy: float, outer: float, inner: float) -> list[str]:
    """The faces of a blown star, a lit and a shaded one to each point, soft where they meet."""
    pts = star(cx, cy, outer * 0.96, inner * 0.97)
    out = []
    for k in range(10):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % 10]
        mx, my = (ax + bx) / 2 - cx, (ay + by) / 2 - cy
        far = math.hypot(mx, my)
        # the face leans to its own side of the point, so its two faces take unlike light
        side = 1 if k % 2 else -1
        toward = -(mx + 1.7 * my) / far / 2 + side * 0.4 * (my - mx * 0.4) / far
        color, opacity = ("#ffffff", min(0.42, 0.36 * toward)) if toward > 0 else ("#000000", min(0.22, -0.2 * toward))
        out.append(f'<path d="M{cx:g},{cy:g} L{ax:.1f},{ay:.1f} L{bx:.1f},{by:.1f} Z" fill="{color}" fill-opacity="{opacity:.2f}"/>')
    return out


def glass_star(paint: str, fill: Fill, label: str | None, finish: str = "") -> list[str]:
    """A mouth-blown star, plump and shining, hung from a satin ribbon."""
    cx, cy, outer, inner = 200, 234, 188, 112
    d = rounded(star(cx, cy, outer, inner), 30, 16)
    line = rounded(star(cx, cy, outer * 0.68, inner * 0.68), 20, 10)
    satin = "#a8262b" if fill.base.lower() not in ("#c8312e",) else "#2f6b3c"
    tips = star(cx, cy, outer * 0.8, inner)[::2]
    return [
        globe("blown-light", 0.62, 0.4),
        _shadow(cx, 386, 112),
        _line(f"M{cx - 4},62 Q{cx - 38},14 {cx},12 Q{cx + 38},14 {cx + 4},62", 12),
        _line(f"M{cx - 4},62 Q{cx - 38},14 {cx},12 Q{cx + 38},14 {cx + 4},62", 8.5, "", satin),
        *finished(d, line, paint, fill.base, finish, "blown-light", tips),
        *_puffed(cx, cy, outer - 10, inner),
        *ribbon_bow(cx, 62, satin, 0.9),
        # the window's reflection, and the light that comes back through the far side
        '<path d="M128,176 Q150,150 184,142 Q178,166 146,196 Q132,196 128,176 Z" fill="#ffffff" fill-opacity=".62"/>',
        _highlight("M64,186 Q90,176 118,178", 6, 0.7),
        _highlight("M252,296 Q284,276 290,244", 6, 0.4),
        dot(204, 136, 5, "#ffffff", 0, ' fill-opacity=".8"'),
    ]


#: The six stars of a set: center, radius and turn, the rearmost first.
SET = (
    (106, 118, 88, -9), (294, 116, 88, 10), (200, 164, 88, 3),
    (100, 274, 88, 8), (300, 274, 88, -7), (200, 304, 88, -3),
)  # fmt: skip


def wooden_stars(paint: str, fill: Fill, label: str | None, finish: str = "") -> list[str]:
    """Six flat stars sawn from thin wood and colored, each on its own loop of jute."""
    wood = "#d8b07a"
    out = [light("wood-light", 0.3, 0.26), _shadow(200, 380, 150)]
    for cx, cy, r, turn in SET:
        inner = r * 0.58
        d = rounded(star(cx, cy, r, inner, turn), 9)
        line = rounded(star(cx, cy, r * 0.72, inner * 0.72, turn), 6)
        a = math.radians(turn - 90)
        ux, uy = math.cos(a), math.sin(a)
        hx, hy = cx + ux * r * 0.76, cy + uy * r * 0.76
        end = (cx + ux * r * 1.16, cy + uy * r * 1.16)
        grain = " ".join(
            f"M{cx - w:.1f},{cy + y:.1f} Q{cx:.1f},{cy + y + bow:.1f} {cx + w:.1f},{cy + y:.1f}"
            for y, w, bow in ((-22, 60, 5), (-10, 47, -4), (3, 40, 5), (16, 40, -3), (30, 42, 4))
        )
        item = [
            # the sawn edge
            f'<g transform="translate(3.5 6)">{_path(d, _shade(wood, 0.12), 2.4)}</g>',
            *finished(d, line, paint, fill.base, finish, "wood-light", star(cx, cy, r * 0.44, r * 0.3, turn)[::2], 2.6, 0.62),
            _line(grain, 1.2, ' stroke-opacity=".32"', _shade(fill.base, 0.55)),
            dot(hx, hy, 4.6, _shade(wood, 0.5), 1.2),
            *twine(f"M{hx:.1f},{hy:.1f} Q{end[0] - 15:.1f},{end[1] + 3:.1f} {end[0]:.1f},{end[1]:.1f} Q{end[0] + 15:.1f},{end[1] + 3:.1f} {hx:.1f},{hy:.1f}", 3, JUTE),
        ]
        out.append(f'<g class="item">{"".join(item)}</g>')
    return out


def bauble_star(paint: str, fill: Fill, label: str | None, finish: str = "") -> list[str]:
    """A hollow glass star with a crown cap and a loop, lying in tissue in its own open box."""
    walls = rounded([(34, 34), (366, 34), (366, 362), (34, 362)], 10)
    well = rounded([(54, 54), (346, 54), (346, 342), (54, 342)], 6)
    tissue = rounded(
        [(60, 74), (96, 58), (138, 76), (190, 60), (232, 74), (286, 58), (340, 80), (332, 128), (344, 176),
         (330, 232), (342, 284), (330, 334), (276, 326), (226, 338), (170, 326), (118, 338), (62, 328),
         (72, 276), (58, 226), (72, 176), (58, 126)], 12)  # fmt: skip
    board = "#efe6d6"
    cx, cy, outer, inner = 200, 220, 134, 78
    d = rounded(star(cx, cy, outer, inner), 24, 12)
    line = rounded(star(cx, cy, outer * 0.66, inner * 0.66), 16)
    folds = (
        "M60,74 L120,128 L96,58 Z", "M190,60 L172,106 L232,74 Z", "M340,80 L282,124 L344,176 Z",
        "M58,226 L104,236 L72,276 Z", "M62,328 L116,292 L118,338 Z", "M330,334 L286,288 L276,326 Z",
        "M330,232 L300,224 L342,284 Z", "M170,326 L200,304 L226,338 Z",
    )  # fmt: skip
    return [
        light("box-light", 0.4, 0.2),
        globe("star-light", 0.66, 0.4),
        _shadow(200, 362, 166),
        _path(walls, board),
        washed(walls, "box-light"),
        _path(well, _shade(board, 0.4), LW_DETAIL),
        _path(tissue, "#fbfaf7", 1.4),
        washed(tissue, "box-light"),
        *[f'<path d="{f}" fill="#5a6472" fill-opacity="{0.1 + 0.03 * (i % 3):.2f}"/>' for i, f in enumerate(folds)],
        _line("M120,128 L96,58 M172,106 L190,60 M282,124 L340,80 M104,236 L58,226 M116,292 L62,328 M286,288 L330,334 M300,224 L330,232", 1.2, ' stroke-opacity=".3"'),
        f'<path transform="translate(6 11)" d="{d}" fill="#000000" fill-opacity=".22"/>',
        _line("M200,86 Q176,66 188,56 Q200,48 212,56 Q224,66 200,86", 2.4, "", _shade(SILVER, 0.4)),
        *finished(d, line, paint, fill.base, finish, "star-light", star(cx, cy, outer * 0.78, inner)[::2], 3, 0.8),
        *_puffed(cx, cy, outer - 8, inner),
        # the crown cap over the neck
        _path("M182,86 L218,86 L222,112 L213,106 L206,114 L200,106 L194,114 L187,106 L178,112 Z", SILVER, LW_DETAIL),
        _highlight("M188,90 L186,104", 3, 0.8),
        '<path d="M150,184 Q164,166 188,160 Q184,178 162,198 Q152,198 150,184 Z" fill="#ffffff" fill-opacity=".62"/>',
        _highlight("M102,190 Q120,182 138,184", 4.5, 0.7),
        _highlight("M238,270 Q258,256 262,236", 4.5, 0.4),
    ]


DRAWINGS = {
    "glass snowflake": glass_snowflake,
    "felt snowflake": felt_snowflake,
    "snowflake trio": snowflake_trio,
    "glass star": glass_star,
    "wooden stars": wooden_stars,
    "bauble star": bauble_star,
}
