"""The jigsaw and the board games of the toy kit (:mod:`kit_toys`), lit and shaded (gen#1548).

A jigsaw is a finished puzzle on its card, the lit edge of every piece beside its cut. A board is
a thick slab with its dice and pawns standing on it; a card or a party game is its box, seen from
its front left corner, with what it holds beside it. The light is :mod:`kit_toy_light`'s.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import kit_toy_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_toy_parts import (
    RAINBOW,
    WHITE,
    WOOD,
    _badge,
    _ell,
    _n,
    _rect,
    _shadow,
    _star,
)

#: The grey card a jigsaw's picture is glued to.
CARD = "#b9ab94"


def grid(pieces: int) -> tuple[int, int]:
    """(rows, columns) with rows x columns == pieces, the shape nearest a 4:5 landscape board."""
    pairs = [(r, pieces // r) for r in range(1, int(math.isqrt(pieces)) + 1) if pieces % r == 0]
    return min(pairs, key=lambda rc: abs(rc[0] / rc[1] - 0.72))


#: A breadth jigsaw's theme (gen#960) -> the picture :func:`_jig_picture` draws for it.
JIG_THEMES = {"world map": "maps", "dinosaur": "dinosaurs", "landscape": "landscapes"}


def _jig_picture(theme: str, x: float, y: float, w: float, h: float, fill: Fill) -> list[str]:
    base = y + h
    if theme == "space":
        out = [_ell(x + w * 0.72, y + h * 0.38, 46, 46, "#e07a1f", LW_DETAIL), _ell(x + w * 0.72, y + h * 0.38, 76, 14, "none", 2.4),
               _path(f"M{x + 70:.1f},{y + 40:.1f} A36,36 0 1,0 {x + 98:.1f},{y + 104:.1f} A28,28 0 1,1 {x + 70:.1f},{y + 40:.1f} Z", "#f2e9b8", LW_DETAIL)]  # fmt: skip
        out += [
            _star(x + sx * w, y + sy * h, 7, WHITE, 1)
            for sx, sy in (
                (0.1, 0.75),
                (0.35, 0.2),
                (0.45, 0.65),
                (0.9, 0.85),
                (0.55, 0.9),
                (0.2, 0.5),
            )
        ]
        return out
    if theme == "maps":
        return [_path(f"M{x + 30:.1f},{y + 40:.1f} Q{x + 90:.1f},{y + 20:.1f} {x + 110:.1f},{y + 70:.1f} Q{x + 100:.1f},{y + 120:.1f} {x + 80:.1f},{y + 200:.1f} Q{x + 50:.1f},{y + 130:.1f} {x + 30:.1f},{y + 40:.1f} Z", "#8fc07a", LW_DETAIL),
                _path(f"M{x + 150:.1f},{y + 30:.1f} Q{x + 230:.1f},{y + 10:.1f} {x + 270:.1f},{y + 60:.1f} Q{x + 230:.1f},{y + 90:.1f} {x + 200:.1f},{y + 80:.1f} Q{x + 190:.1f},{y + 160:.1f} {x + 160:.1f},{y + 150:.1f} Q{x + 140:.1f},{y + 90:.1f} {x + 150:.1f},{y + 30:.1f} Z", "#e6c46a", LW_DETAIL),
                _path(f"M{x + 230:.1f},{y + 160:.1f} Q{x + 270:.1f},{y + 150:.1f} {x + 280:.1f},{y + 190:.1f} Q{x + 250:.1f},{y + 210:.1f} {x + 230:.1f},{y + 160:.1f} Z", "#d98a5a", LW_DETAIL)]  # fmt: skip
    if theme == "seaside":
        return [_ell(x + w * 0.8, y + 50, 26, 26, "#f2c94c", LW_DETAIL),
                _path(f"M{x:.1f},{y + h * 0.55:.1f} Q{x + w * 0.25:.1f},{y + h * 0.5:.1f} {x + w * 0.5:.1f},{y + h * 0.55:.1f} T{x + w:.1f},{y + h * 0.55:.1f} L{x + w:.1f},{base:.1f} L{x:.1f},{base:.1f} Z", _shade(fill.base, 0.3), LW_DETAIL),
                _path(f"M{x + 40:.1f},{y + h * 0.5:.1f} L{x + 110:.1f},{y + h * 0.5:.1f} L{x + 98:.1f},{y + h * 0.6:.1f} L{x + 52:.1f},{y + h * 0.6:.1f} Z M{x + 74:.1f},{y + h * 0.5:.1f} L{x + 74:.1f},{y + h * 0.2:.1f} L{x + 104:.1f},{y + h * 0.46:.1f} Z", WHITE, LW_DETAIL)]  # fmt: skip
    if theme == "dinosaurs":
        from synthetic_ecommerce_data.domains.retail import (
            motifs,  # deferred: motifs draws with this kit's shapes
        )

        return [_path(f"M{x:.1f},{y + h * 0.7:.1f} Q{x + w / 2:.1f},{y + h * 0.6:.1f} {x + w:.1f},{y + h * 0.72:.1f} L{x + w:.1f},{base:.1f} L{x:.1f},{base:.1f} Z", "#8fc07a", LW_DETAIL),
                _path(f"M{x + 20:.1f},{y + h * 0.66:.1f} L{x + 80:.1f},{y + 40:.1f} L{x + 104:.1f},{y + 40:.1f} L{x + 160:.1f},{y + h * 0.64:.1f} Z", "#8a6a5a", LW_DETAIL),
                motifs.motif_svg("dinosaur", "#f2c94c", x + w * 0.72, y + h * 0.55, 170)]  # fmt: skip
    # landscapes: snowy peaks over a lake
    return [_path(f"M{x:.1f},{y + h * 0.62:.1f} L{x + w * 0.28:.1f},{y + h * 0.18:.1f} L{x + w * 0.5:.1f},{y + h * 0.5:.1f} L{x + w * 0.7:.1f},{y + h * 0.12:.1f} L{x + w:.1f},{y + h * 0.6:.1f} L{x + w:.1f},{y + h * 0.66:.1f} L{x:.1f},{y + h * 0.66:.1f} Z", "#7d8a99", LW_DETAIL),
            _path(f"M{x + w * 0.21:.1f},{y + h * 0.29:.1f} L{x + w * 0.28:.1f},{y + h * 0.18:.1f} L{x + w * 0.34:.1f},{y + h * 0.27:.1f} Z M{x + w * 0.64:.1f},{y + h * 0.22:.1f} L{x + w * 0.7:.1f},{y + h * 0.12:.1f} L{x + w * 0.77:.1f},{y + h * 0.23:.1f} Z", WHITE, 1.2),
            _path(f"M{x:.1f},{y + h * 0.66:.1f} L{x + w:.1f},{y + h * 0.66:.1f} L{x + w:.1f},{base:.1f} L{x:.1f},{base:.1f} Z", _tint("#2f8fc4", 0.35), LW_DETAIL),
            _path(f"M{x:.1f},{y + h * 0.86:.1f} Q{x + w / 2:.1f},{y + h * 0.78:.1f} {x + w:.1f},{y + h * 0.88:.1f} L{x + w:.1f},{base:.1f} L{x:.1f},{base:.1f} Z", "#5f9a4a", LW_DETAIL)]  # fmt: skip


def _cut(horizontal: bool, at: float, a: float, b: float, cells: int, knob: float) -> str:
    """One straight cut across the board, with a knob bump in every cell when ``knob``, on the lit
    edge of the pieces below it or to its right."""
    if knob <= 0:
        d = (
            f"M{a:.1f},{at:.1f} L{b:.1f},{at:.1f}"
            if horizontal
            else f"M{at:.1f},{a:.1f} L{at:.1f},{b:.1f}"
        )
    else:
        step, parts = (b - a) / cells, []
        for i in range(cells):
            s0, mid = a + i * step, a + (i + 0.5) * step
            k = knob if (i + int(at)) % 2 else -knob
            seg = [
                (s0, 0),
                (mid - knob * 0.6, 0),
                (mid - knob, k),
                (mid + knob, k),
                (mid + knob * 0.6, 0),
                (a + (i + 1) * step, 0),
            ]
            pts = [(p, at + o) if horizontal else (at + o, p) for p, o in seg]
            parts.append(
                ("M" if i == 0 else "L")
                + f"{pts[0][0]:.1f},{pts[0][1]:.1f} L{pts[1][0]:.1f},{pts[1][1]:.1f} C{pts[2][0]:.1f},{pts[2][1]:.1f} {pts[3][0]:.1f},{pts[3][1]:.1f} {pts[4][0]:.1f},{pts[4][1]:.1f} L{pts[5][0]:.1f},{pts[5][1]:.1f}"
            )
        d = " ".join(parts)
    cls = "cut-h" if horizontal else "cut-v"
    by, width = (1.5, 1.6) if knob else (0.8, 0.8)
    return (
        f'<path class="cut-light" d="{d}" transform="translate({by:g} {by:g})" fill="none" stroke="{WHITE}" stroke-width="{width:g}" stroke-opacity=".5"/>'
        f'<path class="{cls}" d="{d}" fill="none" stroke="{INK}" stroke-width="{1.4 if knob else 0.7}" stroke-opacity="{0.8 if knob else 0.55}"/>'
    )


def _loose_piece(cx: float, cy: float, s: float, paint: str) -> str:
    """One loose piece on its own shadow, its card showing under its picture: a square with a knob
    out on two sides and a hole in on the others."""
    h = s / 2
    k = s * 0.2
    d = (
        f"M{cx - h:.1f},{cy - h:.1f} L{cx - k:.1f},{cy - h:.1f} C{cx - k * 1.6:.1f},{cy - h - k * 1.8:.1f} {cx + k * 1.6:.1f},{cy - h - k * 1.8:.1f} {cx + k:.1f},{cy - h:.1f} "
        f"L{cx + h:.1f},{cy - h:.1f} L{cx + h:.1f},{cy - k:.1f} C{cx + h + k * 1.8:.1f},{cy - k * 1.6:.1f} {cx + h + k * 1.8:.1f},{cy + k * 1.6:.1f} {cx + h:.1f},{cy + k:.1f} "
        f"L{cx + h:.1f},{cy + h:.1f} L{cx + k:.1f},{cy + h:.1f} C{cx + k * 1.6:.1f},{cy + h - k * 1.8:.1f} {cx - k * 1.6:.1f},{cy + h - k * 1.8:.1f} {cx - k:.1f},{cy + h:.1f} "
        f"L{cx - h:.1f},{cy + h:.1f} L{cx - h:.1f},{cy + k:.1f} C{cx - h + k * 1.8:.1f},{cy + k * 1.6:.1f} {cx - h + k * 1.8:.1f},{cy - k * 1.6:.1f} {cx - h:.1f},{cy - k:.1f} Z"
    )
    under = f'<g transform="translate(2 5)">{_path(d, CARD, LW_DETAIL)}</g>'
    return f'<g class="loose" transform="rotate(-14 {cx:.1f} {cy:.1f})">{under}{_path(d, paint, LW_DETAIL)}{light.wash(d, "sheen")}</g>'


def jigsaw(
    paint: str,
    fill: Fill,
    label: str | None,
    pieces: str = "100",
    theme: str = "landscapes",
    character: str = "",
) -> list[str]:
    """A finished puzzle of ``pieces`` tiles: rows x columns cuts over the ``theme`` picture
    (knobbed at 100 pieces or fewer), and one loose piece lifted off at the corner. A theme may
    be a breadth jigsaw's own word ("world map", "dinosaur", "landscape", gen#960)."""
    theme = JIG_THEMES.get(theme.lower(), theme.lower())
    n = max(1, _n(pieces, 100))
    rows, cols = grid(n)
    x, y, w, h = 34.0, 46.0, 300.0, 240.0
    knob = min(w / cols, h / rows) * 0.18 if n <= 100 else 0.0
    out = [
        light.LIGHT,
        _shadow(190, 300, 170),
        light.cast(x, y, w, h, 3, 9),
        _rect(x + 4, y + 6, w, h, CARD, 3, LW_DETAIL),
        _rect(x, y, w, h, paint, 2),
        *_jig_picture(theme, x, y, w, h, fill),
        light.wash_rect(x, y, w, h, "sheen", 2),
    ]
    out += [_cut(True, y + h * r / rows, x, x + w, cols, knob) for r in range(1, rows)]
    out += [_cut(False, x + w * c / cols, y, y + h, rows, knob) for c in range(1, cols)]
    out += [
        _rect(x, y, w, h, "none", 2),
        light.wash_ell(324, 350, 46, 12, "spot"),
        _loose_piece(318, 318, 62, paint),
    ]
    return [*out, *_badge(character)]


# --------------------------------------------------------------------------
# Board games
# --------------------------------------------------------------------------


def _quad(*pts: tuple[float, float]) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def _die(x: float, y: float, s: float, pips: int) -> list[str]:
    """A die from its front left corner: its front with ``pips``, its lit top and its dark side."""
    spots = {
        1: [(0.5, 0.5)],
        3: [(0.25, 0.25), (0.5, 0.5), (0.75, 0.75)],
        5: [(0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75)],
    }[pips]
    d = s * 0.3
    return [
        light.wash_ell(x + s * 0.7, y + s, s * 0.95, s * 0.26, "spot"),
        _path(_quad((x, y), (x + d, y - d), (x + s + d, y - d), (x + s, y)), WHITE, LW_DETAIL),
        _path(_quad((x + s, y), (x + s + d, y - d), (x + s + d, y + s - d), (x + s, y + s)), "#b4b0a8", LW_DETAIL),
        *light.face(x, y, s, s, "#f4f1ea", s * 0.1),
        *(
            f'<circle cx="{x + s * a:.1f}" cy="{y + s * b:.1f}" r="{s * 0.08:.1f}" fill="{INK}"/>'
            for a, b in spots
        ),
    ]  # fmt: skip


def _pawn(cx: float, base: float, color: str) -> list[str]:
    """A turned pawn on its shadow: a flared body and a round head."""
    body = (f"M{cx - 19:.1f},{base - 5:.1f} Q{cx - 5:.1f},{base - 18:.1f} {cx - 7:.1f},{base - 44:.1f} L{cx + 7:.1f},{base - 44:.1f} "
            f"Q{cx + 5:.1f},{base - 18:.1f} {cx + 19:.1f},{base - 5:.1f} Q{cx:.1f},{base + 7:.1f} {cx - 19:.1f},{base - 5:.1f} Z")  # fmt: skip
    return [
        light.wash_ell(cx + 8, base, 30, 9, "spot"),
        _path(body, color, LW_DETAIL),
        light.wash(body, "tube"),
        *light.ball(cx, base - 53, 13, color),
    ]


def _name(x: float, y: float, w: float, h: float, theme: str) -> list[str]:
    """The game's name on a raised panel."""
    return [light.cast(x, y, w, h, 6, 3), *_panel(x, y, w, h, theme.title(), 22)]


def board_game(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "family",
    character: str = "",
    theme: str = "",
) -> list[str]:
    """A ``family`` game's board with a track of squares round its edge, dice and pawns; a
    ``strategy`` game's board of hex tiles with pieces on it; a ``card`` game's tuck box and a fan
    of cards; a ``party`` game's box, a sand timer and a stack of cards. The kind may be a toy
    type's own words ("strategy board game", gen#960). A themed game's name is on a panel on its
    board or its box (gen#960): the title shows the theme, so the picture does too, and two derived
    games of one kind draw different tiles."""
    kind = kind.lower().removesuffix(" board game")
    draw = {"card": _card_game, "party": _party, "strategy": _strategy}.get(kind, _family)
    return [light.LIGHT, _shadow(200, 344, 170), *draw(paint, fill, theme), *_badge(character)]


def _card_game(paint: str, fill: Fill, theme: str) -> list[str]:
    """The tuck box, and five cards fanned out before it."""
    out = [
        *light.box(30, 124, 134, 212, paint, fill.base, 20, 15),
        *light.raised(30, 124, 134, 40, _shade(fill.base, 0.2), 2, 3),
        *light.ball(78, 236, 34, WHITE),
        _star(78, 236, 20, fill.base, 1.2),
    ]
    for i, (turn, ink) in enumerate(zip((-20, -10, 0, 10, 20), RAINBOW[::2], strict=False)):
        pip = _star(0, 0, 32, ink, 1.2) if i % 2 else "".join(light.ball(0, 0, 27, ink))
        out.append(light.playing_card(178, 146, 120, 176, turn, pip, ink))
    return [*out, *(_name(26, 296, 170, 32, theme) if theme else [])]


def _party(paint: str, fill: Fill, theme: str) -> list[str]:
    """The box with its lid on, a sand timer and a stack of question cards."""
    glass = "M290,126 L358,126 Q360,186 330,218 Q360,250 358,310 L290,310 Q288,250 318,218 Q288,186 290,126 Z"
    mouth = 262 if theme else 238
    return [
        *light.box(32, 120, 226, 216, paint, fill.base, 22, 18),
        *light.raised(28, 112, 234, 46, _shade(fill.base, 0.2), 3, 4),
        *light.raised(76, mouth - 42, 138, 84, WHITE, 42, 3),
        _path(f"M112,{mouth - 12} Q145,{mouth - 34} 178,{mouth - 12} Q145,{mouth + 38} 112,{mouth - 12} Z", fill.base if fill.pattern == "solid" else INK, 1.2),
        light.wash_ell(330, 326, 50, 12, "spot"),
        _path(glass, "#dbe8ec", LW_DETAIL),
        _path("M298,310 Q324,250 350,310 Z M302,170 L346,170 Q340,196 324,214 Q308,196 302,170 Z", "#e0b04e", 1),
        light.wash(glass, "tube"),
        *(part for y in (112, 308) for part in light.tube(284, y, 80, 16, WOOD)),
        *(_rect(250 - i * 2, 330 - i * 5, 104, 22, WHITE, 3, 1) for i in range(4)),
        light.wash_rect(244, 315, 104, 22, "sheen", 3),
        *(_name(44, 172, 204, 38, theme) if theme else []),
    ]  # fmt: skip


def _hexes(at: list[tuple[float, float]], r: float) -> list[str]:
    turns = [math.pi / 6 + i * math.pi / 3 for i in range(6)]
    return [_quad(*((x + r * math.cos(a), y + r * math.sin(a)) for a in turns)) for x, y in at]


def _strategy(paint: str, fill: Fill, theme: str) -> list[str]:
    """A framed board of thick hex tiles, four blocks on them."""
    r = 26.0
    tones = ("#8fc07a", "#e6c46a", "#c9a96e", "#7d8a99", "#5f9a4a")
    cells = [(row, col) for row in range(5) for col in range(6)]
    at = [
        (82 + col * r * 1.75 + (r * 0.87 if row % 2 else 0), 106 + row * r * 1.5)
        for row, col in cells
    ]
    out = [
        light.cast(30, 60, 340, 280, 6, 7),
        _rect(33, 67, 340, 280, _shade(fill.base, 0.42), 6, LW_DETAIL),
        *light.face(30, 60, 340, 280, paint, 6),
        _rect(44, 74, 312, 252, _tint(fill.base, 0.8), 3, LW_DETAIL),
        light.wash_rect(44, 74, 312, 14, "fade"),
        *(_path(d, _shade("#8a7a5c", 0.3), 1.2) for d in _hexes([(x + 2, y + 4) for x, y in at], r)),
    ]  # fmt: skip
    for (row, col), d in zip(cells, _hexes(at, r - 0.6), strict=True):
        out += [_path(d, tones[(row * 2 + col) % 5], 1), light.wash(d, "sheen")]
    blocks = (
        (112, 142, "#d93b30"),
        (206, 182, "#2f8fc4"),
        (252, 122, WHITE),
        (158, 226, "#3f3f47"),
    )
    for x, y, color in blocks:
        out += [
            light.wash_ell(x + 17, y + 23, 22, 8, "spot"),
            *light.box(x, y, 22, 22, color, color, 7, 7),
        ]
    if theme:
        return [*out, *_name(70, 290, 260, 32, theme)]
    return [*out, *_die(292, 288, 26, 5), *_die(248, 292, 26, 3)]


def _family(paint: str, fill: Fill, theme: str) -> list[str]:
    """A square board on its thickness: a track of squares, a center panel, dice and pawns."""
    n, x0, y0, w, h = 9, 34.0, 54.0, 328.0, 288.0
    s, sh = w / n, h / 8
    squares = (
        [(i, 0) for i in range(n)]
        + [(n - 1, j) for j in range(1, 8)]
        + [(i, 7) for i in range(n - 2, -1, -1)]
        + [(0, j) for j in range(6, 0, -1)]
    )
    out = [
        light.cast(x0, y0, w, h, 6, 8),
        _rect(x0 + 4, y0 + 8, w, h, _shade(fill.base, 0.42), 6, LW_DETAIL),
        _rect(x0, y0, w, h, _tint(fill.base, 0.85), 4),
        *(_rect(x0 + i * s, y0 + j * sh, s, sh, paint if k % 2 else WHITE, 0, 1.2)
          for k, (i, j) in enumerate(squares)),
        # the lit upper left edge of every square
        _line(" ".join(f"M{x0 + i * s + 2.4:.1f},{y0 + (j + 1) * sh - 3:.1f} L{x0 + i * s + 2.4:.1f},{y0 + j * sh + 2.4:.1f} L{x0 + (i + 1) * s - 3:.1f},{y0 + j * sh + 2.4:.1f}"
                       for i, j in squares), 1.6, ' stroke-opacity=".5"', WHITE),
        light.wash_rect(x0, y0, w, h, "sheen", 4),
        *light.raised(x0 + s * 1.4, y0 + sh * 1.4, s * 6.2, sh * 5.2, paint, 10, 4),
    ]  # fmt: skip
    if theme:
        out += _name(96, 118, 204, 44, theme)
    else:
        out += [*light.raised(134, 114, 128, 76, WHITE, 38, 3), _star(198, 154, 30, "#f2c94c", 1.2)]
    return [*out, *_die(104, 222, 42, 5), *_die(166, 238, 42, 3), *_pawn(248, 276, "#f2c94c"),
            *_pawn(290, 262, "#2f8fc4")]  # fmt: skip
