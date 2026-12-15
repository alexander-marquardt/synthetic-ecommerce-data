"""Toy shapes for the retail drawing kit (gen#201): sets, puzzles, games, dolls, ride-ons.

Each type of :mod:`toys_rows` has its own flat drawing in the kit's house style: outlines
in the kit's ink, the record's fill (color and pattern) on the product's main surface, so a
shopper tells a jigsaw from a board game and a balance bike from a scooter at thumbnail
size.

============  ===========================================================  ==================
shape         draws                                                        params
============  ===========================================================  ==================
building_set  a set's box, its art the theme, and one loose brick         theme, bricks
jigsaw        a finished puzzle cut into exactly ``pieces`` tiles, and     pieces, theme
              one loose piece (``class="cut-h"`` / ``"cut-v"`` per cut)
board_game    a track board, a hex board, a fan of cards or a party box    kind, theme
              (a themed game's name panel on its box, gen#960)
doll          a fashion, baby or rag doll, or a row of doll's house        kind, accessories,
              figures; each accessory beside it (``class="accessory"``)    counts
wooden_toy    stacking rings, a shape sorter, a train on its track, a      kind, counts,
              peg puzzle or a pull-along animal                            animal
role_play     a play kitchen, a tool bench, a doctor's case, a shop till   kind, counts
              or a tea set
craft_kit     a paint tin, a bead tray, slime tubs, yarn and needles or a  kind, counts
              pencil tin
ride_on       a balance bike, a scooter, a trike or a ride-on car, each    kind, wheels
              wheel a ``class="wheel"`` group
============  ===========================================================  ==================

Every shape also takes ``character``: the motif (:mod:`motifs`) of the style's invented
range, drawn on a round badge, so a range is recognised across kinds. ``counts`` is a set's
quantity per line of its contents ("12,2,1"): the shape draws each piece as a
``class="piece"`` group, so the drawn pieces are the row's ``piece_count``. A drawing never
prints a number: a building set's sizes share one box, so it carries no piece count.
Every param is a string with a default, so each shape also draws bare.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import dark_blues
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_toy_parts import (
    BLACK,
    HAIR,
    RAINBOW,
    SKIN,
    STEEL,
    WHITE,
    WOOD,
    _badge,
    _counts,
    _ell,
    _group,
    _n,
    _rect,
    _shadow,
    _star,
)
from synthetic_ecommerce_data.domains.retail.kit_toys_craft import craft_kit, ride_on

# --------------------------------------------------------------------------
# Building sets
# --------------------------------------------------------------------------


def _brick(x: float, y: float, w: float, h: float, studs: int, fill: str) -> list[str]:
    """A brick from the front: its body and a row of studs on top."""
    sw = w / studs
    out = [
        _rect(
            x + sw * i + sw * 0.2, y - h * 0.22, sw * 0.6, h * 0.24, _shade(fill, 0.1), 2, LW_DETAIL
        )
        for i in range(studs)
    ]
    return [*out, _rect(x, y, w, h, fill, 3)]


def _box_art(theme: str, x: float, y: float, w: float, h: float, ink: str) -> list[str]:
    """The theme's silhouette inside the box art window (x, y, w, h)."""
    cx, base = x + w / 2, y + h
    if theme == "space":
        rocket = f"M{cx:.1f},{y + 18:.1f} Q{cx + 26:.1f},{y + 50:.1f} {cx + 22:.1f},{base - 40:.1f} L{cx - 22:.1f},{base - 40:.1f} Q{cx - 26:.1f},{y + 50:.1f} {cx:.1f},{y + 18:.1f} Z"
        return [_path(f"M{x:.1f},{base - 18:.1f} Q{cx:.1f},{base - 40:.1f} {x + w:.1f},{base - 18:.1f} L{x + w:.1f},{base:.1f} L{x:.1f},{base:.1f} Z", _tint(ink, 0.5), LW_DETAIL),
                _path(f"M{cx - 22:.1f},{base - 60:.1f} L{cx - 42:.1f},{base - 34:.1f} L{cx - 20:.1f},{base - 40:.1f} Z M{cx + 22:.1f},{base - 60:.1f} L{cx + 42:.1f},{base - 34:.1f} L{cx + 20:.1f},{base - 40:.1f} Z", ink, LW_DETAIL),
                _path(rocket, WHITE, LW_DETAIL), _ell(cx, y + 62, 10, 10, ink, LW_DETAIL),
                _star(x + 30, y + 30, 9, WHITE), _star(x + w - 30, y + 48, 7, WHITE), _star(x + 40, y + 92, 6, WHITE)]  # fmt: skip
    if theme == "castle":
        out = []
        for tx in (x + 22, x + w - 62):
            d = (
                f"M{tx:.1f},{base:.1f} L{tx:.1f},{y + 40:.1f} "
                + " ".join(
                    f"L{tx + i * 10:.1f},{y + (30 if i % 2 else 40):.1f} L{tx + (i + 1) * 10:.1f},{y + (30 if i % 2 else 40):.1f}"
                    for i in range(4)
                )
                + f" L{tx + 40:.1f},{base:.1f} Z"
            )
            out.append(_path(d, _tint(ink, 0.35), LW_DETAIL))
        out.append(
            _path(
                f"M{x + 62:.1f},{base:.1f} L{x + 62:.1f},{y + 80:.1f} L{x + w - 62:.1f},{y + 80:.1f} L{x + w - 62:.1f},{base:.1f} Z",
                _tint(ink, 0.55),
                LW_DETAIL,
            )
        )
        out.append(
            _path(
                f"M{cx - 16:.1f},{base:.1f} L{cx - 16:.1f},{base - 30:.1f} Q{cx:.1f},{base - 48:.1f} {cx + 16:.1f},{base - 30:.1f} L{cx + 16:.1f},{base:.1f} Z",
                ink,
                LW_DETAIL,
            )
        )
        out.append(
            _path(
                f"M{x + 42:.1f},{y + 30:.1f} L{x + 42:.1f},{y + 10:.1f} L{x + 60:.1f},{y + 16:.1f} L{x + 42:.1f},{y + 22:.1f}",
                WHITE,
                LW_DETAIL,
            )
        )
        return out
    if theme == "city":
        out = []
        for bx, bw, bh in ((x + 14, 52, 0.72), (x + 72, 64, 0.9), (x + 142, w - 156, 0.6)):
            top = base - h * bh
            out.append(_rect(bx, top, bw, base - top, _tint(ink, 0.45), 2, LW_DETAIL))
            for wy in range(int(top) + 10, int(base) - 16, 18):
                for wx in (bx + 8, bx + bw / 2 + 2):
                    out.append(_rect(wx, wy, bw / 2 - 12, 9, WHITE, 1, 1))
        return out
    if theme == "dinosaurs":
        from synthetic_ecommerce_data.domains.retail import (
            motifs,  # deferred: motifs draws with this kit's shapes
        )

        return [_path(f"M{x + 10:.1f},{base:.1f} L{x + 60:.1f},{y + 40:.1f} L{x + 84:.1f},{y + 40:.1f} L{x + 134:.1f},{base:.1f} Z", _tint(ink, 0.35), LW_DETAIL),
                _path(f"M{x + 60:.1f},{y + 40:.1f} Q{x + 72:.1f},{y + 54:.1f} {x + 84:.1f},{y + 40:.1f}", "#e07a1f", LW_DETAIL),
                _path(f"M{x + 66:.1f},{y + 30:.1f} Q{x + 56:.1f},{y + 14:.1f} {x + 72:.1f},{y + 8:.1f} Q{x + 92:.1f},{y + 4:.1f} {x + 84:.1f},{y + 22:.1f}", "none", LW_DETAIL),
                motifs.motif_svg("dinosaur", WHITE, x + w - 62, base - 52, 120)]  # fmt: skip
    if theme == "farm":
        return [_path(f"M{cx - 64:.1f},{base:.1f} L{cx - 64:.1f},{y + 70:.1f} L{cx:.1f},{y + 22:.1f} L{cx + 64:.1f},{y + 70:.1f} L{cx + 64:.1f},{base:.1f} Z", _tint(ink, 0.2), LW_DETAIL),
                _rect(cx - 26, base - 60, 52, 60, WHITE, 1, LW_DETAIL),
                _line(f"M{cx - 26:.1f},{base - 60:.1f} L{cx + 26:.1f},{base:.1f} M{cx + 26:.1f},{base - 60:.1f} L{cx - 26:.1f},{base:.1f}", LW_DETAIL)]  # fmt: skip
    # animals: a treehouse in a round tree
    return [_rect(cx - 10, y + 80, 20, base - y - 80, "#8a5a3a", 2, LW_DETAIL), _ell(cx, y + 62, 70, 50, _tint(ink, 0.35), LW_DETAIL),
            _path(f"M{cx - 30:.1f},{y + 92:.1f} L{cx:.1f},{y + 66:.1f} L{cx + 30:.1f},{y + 92:.1f} Z", "#c8312e", LW_DETAIL),
            _rect(cx - 24, y + 92, 48, 34, WOOD, 1, LW_DETAIL), _ell(cx, y + 108, 7, 7, INK, 1)]  # fmt: skip


def building_set(
    paint: str,
    fill: Fill,
    label: str | None,
    theme: str = "city",
    bricks: str = "standard",
    character: str = "",
) -> list[str]:
    """A building set's box in three-quarter view, its art the ``theme``, and a loose brick:
    a 2 x 4 standard brick, or a large brick of two big studs for a toddler set."""
    x0, y0, x1, y1, dx, dy = 52, 96, 292, 326, 46, -34
    top = f"M{x0},{y0} L{x0 + dx},{y0 + dy} L{x1 + dx},{y0 + dy} L{x1},{y0} Z"
    side = f"M{x1},{y0} L{x1 + dx},{y0 + dy} L{x1 + dx},{y1 + dy} L{x1},{y1} Z"
    ink = _shade(fill.base, 0.45)
    out = [_shadow(200, 340, 170), _path(side, _shade(fill.base, 0.3)), _path(top, _tint(fill.base, 0.25)),
           _rect(x0, y0, x1 - x0, y1 - y0, paint, 2),
           _rect(x0 + 16, y0 + 26, x1 - x0 - 32, y1 - y0 - 50, _tint(fill.base, 0.78), 6, LW_DETAIL),
           *_box_art(theme, x0 + 16, y0 + 26, x1 - x0 - 32, y1 - y0 - 50, ink),
           _rect(x0 + 16, y0 + 8, 64, 12, WHITE, 3, 1)]  # fmt: skip
    if bricks == "large":
        out += _brick(250, 300, 112, 52, 2, "#2f8fc4")
    else:
        out += _brick(266, 318, 96, 28, 4, "#f2c94c")
    return [*out, *_badge(character)]


# --------------------------------------------------------------------------
# Jigsaw puzzles
# --------------------------------------------------------------------------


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
    """One straight cut across the board, with a knob bump in every cell when ``knob``."""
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
    return f'<path class="{cls}" d="{d}" fill="none" stroke="{INK}" stroke-width="{1.4 if knob else 0.7}" stroke-opacity="{0.8 if knob else 0.55}"/>'


def _loose_piece(cx: float, cy: float, s: float, paint: str) -> str:
    """One loose piece: a square with a knob out on two sides and a hole in on the others."""
    h = s / 2
    k = s * 0.2
    d = (
        f"M{cx - h:.1f},{cy - h:.1f} L{cx - k:.1f},{cy - h:.1f} C{cx - k * 1.6:.1f},{cy - h - k * 1.8:.1f} {cx + k * 1.6:.1f},{cy - h - k * 1.8:.1f} {cx + k:.1f},{cy - h:.1f} "
        f"L{cx + h:.1f},{cy - h:.1f} L{cx + h:.1f},{cy - k:.1f} C{cx + h + k * 1.8:.1f},{cy - k * 1.6:.1f} {cx + h + k * 1.8:.1f},{cy + k * 1.6:.1f} {cx + h:.1f},{cy + k:.1f} "
        f"L{cx + h:.1f},{cy + h:.1f} L{cx + k:.1f},{cy + h:.1f} C{cx + k * 1.6:.1f},{cy + h - k * 1.8:.1f} {cx - k * 1.6:.1f},{cy + h - k * 1.8:.1f} {cx - k:.1f},{cy + h:.1f} "
        f"L{cx - h:.1f},{cy + h:.1f} L{cx - h:.1f},{cy + k:.1f} C{cx - h + k * 1.8:.1f},{cy + k * 1.6:.1f} {cx - h + k * 1.8:.1f},{cy - k * 1.6:.1f} {cx - h:.1f},{cy - k:.1f} Z"
    )
    return f'<g class="loose" transform="rotate(-14 {cx:.1f} {cy:.1f})">{_path(d, paint)}</g>'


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
        _shadow(190, 300, 170),
        _rect(x, y, w, h, paint, 2),
        *_jig_picture(theme, x, y, w, h, fill),
    ]
    out += [_cut(True, y + h * r / rows, x, x + w, cols, knob) for r in range(1, rows)]
    out += [_cut(False, x + w * c / cols, y, y + h, rows, knob) for c in range(1, cols)]
    out += [_rect(x, y, w, h, "none", 2), _loose_piece(318, 318, 62, paint)]
    return [*out, *_badge(character)]


# --------------------------------------------------------------------------
# Board games
# --------------------------------------------------------------------------


def _die(x: float, y: float, s: float, pips: int) -> list[str]:
    spots = {
        1: [(0.5, 0.5)],
        3: [(0.25, 0.25), (0.5, 0.5), (0.75, 0.75)],
        5: [(0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75)],
    }[pips]
    return [
        _rect(x, y, s, s, WHITE, s * 0.18, LW_DETAIL),
        *(
            f'<circle cx="{x + s * a:.1f}" cy="{y + s * b:.1f}" r="{s * 0.08:.1f}" fill="{INK}"/>'
            for a, b in spots
        ),
    ]


def _pawn(cx: float, base: float, color: str) -> list[str]:
    return [_path(f"M{cx - 13:.1f},{base:.1f} L{cx - 6:.1f},{base - 30:.1f} L{cx + 6:.1f},{base - 30:.1f} L{cx + 13:.1f},{base:.1f} Z", color, LW_DETAIL),
            _ell(cx, base - 36, 9, 9, color, LW_DETAIL)]  # fmt: skip


def _card(x: float, y: float, w: float, h: float, turn: float, mark: str, color: str) -> str:
    cx, cy = x + w / 2, y + h / 2
    inner = [
        _rect(x, y, w, h, WHITE, 6, LW_DETAIL),
        _rect(x + 6, y + 6, w - 12, h - 12, "none", 4, 1),
    ]
    if mark == "star":
        inner.append(_star(cx, cy, w * 0.26, color, 1.2))
    else:
        inner.append(_ell(cx, cy, w * 0.22, w * 0.22, color, 1.2))
    inner.append(f'<circle cx="{x + 14:.1f}" cy="{y + 16:.1f}" r="4" fill="{color}"/>')
    return f'<g transform="rotate({turn:g} {x + w / 2:.1f} {y + h:.1f})">{"".join(inner)}</g>'


def board_game(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "family",
    character: str = "",
    theme: str = "",
) -> list[str]:
    """The game (:func:`_board`), and a themed game's theme on a name panel along the foot of
    its box (gen#960): the title shows the theme, so the picture does too, and two derived
    games of one kind draw different tiles."""
    out = _board(paint, fill, kind, character)
    return [*out, *_panel(24, 350, 230, 34, theme.title(), 22)] if theme else out


def _board(paint: str, fill: Fill, kind: str, character: str) -> list[str]:
    """A ``family`` game's square board with a track of squares round its edge, dice and
    pawns; a ``strategy`` game's board of hex tiles with pieces on it; a ``card`` game's
    tuck box and a fan of cards; a ``party`` game's box, a sand timer and a stack of cards.
    The kind may be a toy type's own words ("strategy board game", gen#960)."""
    kind = kind.lower().removesuffix(" board game")
    out = [_shadow(200, 344, 170)]
    if kind == "card":
        out += [_rect(46, 150, 120, 180, paint, 8), _rect(46, 150, 120, 38, _shade(fill.base, 0.2), 8, LW_DETAIL),
                _ell(106, 252, 34, 34, WHITE, LW_DETAIL)]  # fmt: skip
        out += [
            _card(196, 120, 110, 160, t, "star" if i % 2 else "dot", c)
            for i, (t, c) in enumerate(zip((-24, -12, 0, 12, 24), RAINBOW[::2], strict=False))
        ]
        return [*out, *_badge(character)]
    if kind == "party":
        out += [_rect(40, 120, 220, 200, paint, 6), _rect(40, 120, 220, 40, _shade(fill.base, 0.2), 6, LW_DETAIL),
                _ell(150, 240, 56, 40, WHITE, LW_DETAIL), _path("M126,230 Q150,214 174,230 Q150,262 126,230 Z", fill.base if fill.pattern == "solid" else INK, 1.2),
                # a sand timer
                _rect(282, 124, 64, 12, WOOD, 3, LW_DETAIL), _rect(282, 300, 64, 12, WOOD, 3, LW_DETAIL),
                _path("M292,136 L336,136 Q336,190 314,218 Q336,246 336,300 L292,300 Q292,246 314,218 Q292,190 292,136 Z", "#e3eef0", LW_DETAIL),
                _path("M300,300 Q314,262 328,300 Z M306,168 L322,168 Q318,190 314,200 Q310,190 306,168 Z", "#e6c46a", 1),
                # a stack of cards
                *[_rect(270 - i * 2, 322 - i * 4, 90, 26, WHITE, 4, 1.2) for i in range(4)]]  # fmt: skip
        return [*out, *_badge(character)]
    if kind == "strategy":
        out.append(_rect(30, 60, 340, 280, paint, 6))
        out.append(_rect(44, 74, 312, 252, _tint(fill.base, 0.85), 3, LW_DETAIL))
        r = 26.0
        tones = ("#8fc07a", "#e6c46a", "#c9a96e", "#7d8a99", "#5f9a4a")
        for row in range(5):
            for col in range(6):
                cx = 82 + col * r * 1.75 + (r * 0.87 if row % 2 else 0)
                cy = 104 + row * r * 1.5
                pts = " L".join(
                    f"{cx + r * math.cos(math.pi / 6 + i * math.pi / 3):.1f},{cy + r * math.sin(math.pi / 6 + i * math.pi / 3):.1f}"
                    for i in range(6)
                )
                out.append(_path(f"M{pts} Z", tones[(row * 2 + col) % 5], 1.2))
        out += [
            _rect(x, y, 16, 16, c, 2, LW_DETAIL)
            for x, y, c in (
                (120, 140, "#d93b30"),
                (210, 186, "#2f8fc4"),
                (260, 120, "#f4f1ea"),
                (160, 232, "#2f2f35"),
            )
        ]
        return [*out, *_badge(character)]
    # family: a track of squares round the board, a center panel, dice and pawns
    out += [_rect(36, 56, 328, 290, _tint(fill.base, 0.85), 6), _rect(36, 56, 328, 290, "none", 6)]
    n, s = 9, 328 / 9
    squares = (
        [(i, 0) for i in range(n)]
        + [(n - 1, j) for j in range(1, 8)]
        + [(i, 7) for i in range(n - 2, -1, -1)]
        + [(0, j) for j in range(6, 0, -1)]
    )
    sh = 290 / 8
    for k, (i, j) in enumerate(squares):
        out.append(_rect(36 + i * s, 56 + j * sh, s, sh, paint if k % 2 else WHITE, 0, 1.2))
    out += [_rect(36 + s * 1.6, 56 + sh * 1.6, s * 5.8, sh * 4.8, paint, 10, LW_DETAIL),
            _ell(200, 200, 58, 40, WHITE, LW_DETAIL)]  # fmt: skip
    out += [
        *_die(110, 238, 34, 5),
        *_die(156, 252, 34, 3),
        *_pawn(256, 266, "#f2c94c"),
        *_pawn(290, 250, "#2f8fc4"),
    ]
    return [*out, *_badge(character)]


# --------------------------------------------------------------------------
# Dolls
# --------------------------------------------------------------------------


def _accessories(n: int, x: float = 282, w: float = 88) -> list[str]:
    """Each accessory on its own card beside the doll (``class="accessory"``), the cards
    stacked down the product area's right side and centered on it (gen#1209: they were small
    tiles in its corner)."""
    glyphs = ("bag", "hat", "shoe", "brush")
    out = []
    step = min(150.0, 322 / max(n, 1))
    y0 = 196 - step * n / 2
    k = min(w, step - 8) / 44
    for i in range(n):
        y = y0 + i * step
        g = glyphs[i % len(glyphs)]
        inner = [_rect(x, y, w, step - 8, "#f4f1ea", 8, 1.2), _lit(f"M{x + 6:.1f},{y + 4:.1f} L{x + w - 6:.1f},{y + 4:.1f} L{x + w - 6:.1f},{y + 14:.1f} L{x + 6:.1f},{y + 14:.1f} Z", 0.6),
                 _dim(f"M{x + 2:.1f},{y + step - 20:.1f} L{x + w - 2:.1f},{y + step - 20:.1f} L{x + w - 6:.1f},{y + step - 10:.1f} L{x + 6:.1f},{y + step - 10:.1f} Z", 0.08)]  # fmt: skip
        cx, cy = x + w / 2, y + (step - 8) / 2
        if g == "bag":
            glyph = [
                _rect(cx - 14, cy - 6, 28, 18, "#e46aa0", 3, 1.2),
                _path(f"M{cx - 8:.1f},{cy - 6:.1f} Q{cx:.1f},{cy - 20:.1f} {cx + 8:.1f},{cy - 6:.1f}", "none", 1.2),
            ]  # fmt: skip
        elif g == "hat":
            glyph = [
                _ell(cx, cy + 6, 20, 6, "#e6c46a", 1.2),
                _path(f"M{cx - 10:.1f},{cy + 6:.1f} Q{cx:.1f},{cy - 16:.1f} {cx + 10:.1f},{cy + 6:.1f} Z", "#e6c46a", 1.2),
            ]  # fmt: skip
        elif g == "shoe":
            glyph = [
                _path(f"M{cx - 16:.1f},{cy + 8:.1f} L{cx - 14:.1f},{cy - 6:.1f} L{cx - 2:.1f},{cy - 4:.1f} Q{cx + 6:.1f},{cy + 4:.1f} {cx + 16:.1f},{cy + 4:.1f} L{cx + 16:.1f},{cy + 8:.1f} Z", "#d93b30", 1.2)
            ]  # fmt: skip
        else:
            glyph = [_rect(cx - 4, cy - 2, 22, 6, "#8a5a3a", 2, 1.2), _ell(cx - 10, cy + 1, 9, 7, "#9a9ca0", 1.2)]  # fmt: skip
        inner.append(f'<g transform="translate({cx:.1f} {cy:.1f}) scale({k:.2f}) translate({-cx:.1f} {-cy:.1f})">' + "".join(glyph) + "</g>")  # fmt: skip
        out.append(_group("accessory", inner))
    return out


def _figure(cx: float, base: float, h: float, w: float, paint: str) -> str:
    """One bendy figure ``h`` tall and ``w`` wide: legs, a body lit on its left and shaded at
    its foot, and a head with its hair (``class="piece"``)."""
    hr = min(w * 0.42, h * 0.13)
    top = base - h * 0.74
    return _group("piece", [
        _rect(cx - w * 0.36, base - h * 0.36, w * 0.32, h * 0.36, dark_blues.NAVY, 4, LW_DETAIL),
        _rect(cx + w * 0.04, base - h * 0.36, w * 0.32, h * 0.36, dark_blues.NAVY, 4, LW_DETAIL),
        _rect(cx - w / 2, top, w, h * 0.42, paint, w * 0.2),
        _lit(f"M{cx - w * 0.4:.1f},{top + 8:.1f} L{cx - w * 0.2:.1f},{top + 8:.1f} L{cx - w * 0.2:.1f},{top + h * 0.36:.1f} L{cx - w * 0.4:.1f},{top + h * 0.36:.1f} Z", 0.3),
        _dim(f"M{cx - w / 2 + 2:.1f},{top + h * 0.33:.1f} L{cx + w / 2 - 2:.1f},{top + h * 0.33:.1f} L{cx + w / 2 - 4:.1f},{top + h * 0.42 - 3:.1f} L{cx - w / 2 + 4:.1f},{top + h * 0.42 - 3:.1f} Z", 0.15),
        _rect(cx - hr * 0.3, top - hr * 0.3, hr * 0.6, hr * 0.5, SKIN, 2, 1.2),
        _ell(cx, top - hr * 1.1, hr, hr, SKIN, LW_DETAIL),
        _path(f"M{cx - hr:.1f},{top - hr * 1.1:.1f} Q{cx - hr:.1f},{top - hr * 2.3:.1f} {cx:.1f},{top - hr * 2.2:.1f} Q{cx + hr:.1f},{top - hr * 2.3:.1f} {cx + hr:.1f},{top - hr * 1.1:.1f} Q{cx:.1f},{top - hr * 1.6:.1f} {cx - hr:.1f},{top - hr * 1.1:.1f} Z", HAIR, 1.2),
        f'<circle cx="{cx - hr * 0.35:.1f}" cy="{top - hr * 1.05:.1f}" r="{hr * 0.09:.1f}" fill="{INK}"/>',
        f'<circle cx="{cx + hr * 0.35:.1f}" cy="{top - hr * 1.05:.1f}" r="{hr * 0.09:.1f}" fill="{INK}"/>'])  # fmt: skip


def _face(cx: float, cy: float, r: float, buttons: bool = False) -> list[str]:
    if buttons:
        eyes = [
            _ell(cx + dx, cy - r * 0.05, r * 0.13, r * 0.13, BLACK, 1)
            for dx in (-r * 0.35, r * 0.35)
        ]
    else:
        eyes = [
            f'<circle cx="{cx + dx:.1f}" cy="{cy - r * 0.05:.1f}" r="{r * 0.08:.1f}" fill="{INK}"/>'
            for dx in (-r * 0.35, r * 0.35)
        ]
    return [*eyes, _line(f"M{cx - r * 0.25:.1f},{cy + r * 0.35:.1f} Q{cx:.1f},{cy + r * 0.5:.1f} {cx + r * 0.25:.1f},{cy + r * 0.35:.1f}", 1.4),
            f'<circle cx="{cx - r * 0.55:.1f}" cy="{cy + r * 0.25:.1f}" r="{r * 0.12:.1f}" fill="#e88a8a" fill-opacity=".6"/>',
            f'<circle cx="{cx + r * 0.55:.1f}" cy="{cy + r * 0.25:.1f}" r="{r * 0.12:.1f}" fill="#e88a8a" fill-opacity=".6"/>']  # fmt: skip


def doll(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "fashion",
    accessories: str = "0",
    counts: str = "",
    character: str = "",
) -> list[str]:
    """A ``fashion`` doll (long hair, a full gown), a ``baby`` doll (bonnet, romper) or a
    ``rag`` doll (yarn hair, button eyes, arms out, a stitched dress), in the outfit's color,
    with each of its ``accessories`` on a card beside it; ``house`` draws a set's figures in a
    row, grown-ups first. Each is drawn to the product area's height and as wide as the room
    the cards leave, lit on its left and shaded on its right (gen#1209)."""
    if kind == "house":
        sizes = _counts(counts, (2, 2))
        hs = [316.0] * sizes[0] + [222.0] * sum(sizes[1:])
        step = 336 / max(len(hs), 1)
        out = [_shadow(200, 350, 168)]
        out += [
            _figure(32 + step * (i + 0.5), 348, h, step * 0.84, paint if i % 2 == 0 else _tint(fill.base, 0.4))
            for i, h in enumerate(hs)
        ]  # fmt: skip
        return [*out, *_badge(character)]
    acc = _n(accessories, 0)
    cx, r = (152.0, 118.0) if acc else (200.0, 160.0)
    out = [_shadow(cx, 350, r * 0.9)]
    if kind == "baby":
        bw = min(r * 0.7, 96.0)
        out += [_rect(cx - 58, 262, 50, 82, SKIN, 24), _rect(cx + 8, 262, 50, 82, SKIN, 24),
                _rect(cx - r, 170, 46, 96, SKIN, 23), _rect(cx + r - 46, 170, 46, 96, SKIN, 23),
                _rect(cx - bw, 158, bw * 2, 152, paint, 46),
                _lit(f"M{cx - bw + 12:.1f},{190:.1f} Q{cx - bw + 14:.1f},{168:.1f} {cx - bw + 40:.1f},{166:.1f} L{cx - bw + 40:.1f},{290:.1f} Q{16 + cx - bw:.1f},{280:.1f} {cx - bw + 12:.1f},{250:.1f} Z", 0.3),
                _dim(f"M{cx + bw - 40:.1f},{166:.1f} Q{cx + bw - 12:.1f},{170:.1f} {cx + bw - 8:.1f},{200:.1f} L{cx + bw - 8:.1f},{270:.1f} Q{cx + bw - 14:.1f},{300:.1f} {cx + bw - 40:.1f},{302:.1f} Z", 0.15),
                _rect(cx - 30, 196, 60, 54, _tint(fill.base, 0.5), 10, LW_DETAIL),
                _ell(cx, 102, 66, 64, SKIN),
                _path(f"M{cx - 72:.1f},{122:.1f} Q{cx - 78:.1f},{28:.1f} {cx:.1f},{30:.1f} Q{cx + 78:.1f},{28:.1f} {cx + 72:.1f},{122:.1f} Q{cx + 54:.1f},{70:.1f} {cx:.1f},{68:.1f} Q{cx - 54:.1f},{70:.1f} {cx - 72:.1f},{122:.1f} Z", _tint(fill.base, 0.25)),
                _lit(f"M{cx - 60:.1f},{88:.1f} Q{cx - 56:.1f},{40:.1f} {cx - 4:.1f},{38:.1f} Q{cx - 44:.1f},{52:.1f} {cx - 50:.1f},{82:.1f} Z", 0.35),
                *_face(cx, 112, 56), _ell(cx, 162, 22, 9, WHITE, LW_DETAIL)]  # fmt: skip
    elif kind == "rag":
        hem = r * 0.96
        out += [
            _rect(cx - 40, 296, 28, 46, WHITE, 6, LW),
            _rect(cx + 12, 296, 28, 46, WHITE, 6, LW),
        ]
        out += [
            _line(f"M{cx - 40:.1f},{306 + i * 10:.1f} L{cx - 12:.1f},{306 + i * 10:.1f} M{cx + 12:.1f},{306 + i * 10:.1f} L{cx + 40:.1f},{306 + i * 10:.1f}", 4, stroke="#d93b30")
            for i in range(4)
        ]  # fmt: skip
        out += [_ell(cx - 28, 344, 20, 8, BLACK, LW_DETAIL), _ell(cx + 28, 344, 20, 8, BLACK, LW_DETAIL),
                _path(f"M{cx - 34:.1f},{166:.1f} L{cx - r * 0.86:.1f},{230:.1f} L{cx - r * 0.8:.1f},{254:.1f} L{cx - 30:.1f},{214:.1f} Z M{cx + 34:.1f},{166:.1f} L{cx + r * 0.86:.1f},{230:.1f} L{cx + r * 0.8:.1f},{254:.1f} L{cx + 30:.1f},{214:.1f} Z", SKIN),
                _ell(cx - r * 0.86, 244, 17, 17, SKIN, LW_DETAIL), _ell(cx + r * 0.86, 244, 17, 17, SKIN, LW_DETAIL),
                _path(f"M{cx - 42:.1f},{158:.1f} L{cx + 42:.1f},{158:.1f} L{cx + hem:.1f},{318:.1f} Q{cx:.1f},{330:.1f} {cx - hem:.1f},{318:.1f} Z", paint),
                _lit(f"M{cx - 36:.1f},{166:.1f} L{cx - 16:.1f},{166:.1f} L{cx - hem * 0.5:.1f},{318:.1f} L{cx - hem * 0.86:.1f},{316:.1f} Z", 0.28),
                _dim(f"M{cx + 18:.1f},{166:.1f} L{cx + 40:.1f},{166:.1f} L{cx + hem - 6:.1f},{316:.1f} L{cx + hem * 0.55:.1f},{322:.1f} Z", 0.15),
                _line(f"M{cx - hem + 10:.1f},{308:.1f} Q{cx:.1f},{320:.1f} {cx + hem - 10:.1f},{308:.1f}", 1.4, ' stroke-dasharray="4 4"'),
                _rect(cx - 22, 226, 44, 40, _tint(fill.base, 0.5), 4, 1.4, ' stroke-dasharray="3 3"'),
                _ell(cx - 70, 116, 30, 48, "#e07a1f", LW_DETAIL), _ell(cx + 70, 116, 30, 48, "#e07a1f", LW_DETAIL),
                _ell(cx, 100, 62, 62, SKIN),
                _path(f"M{cx - 62:.1f},{96:.1f} Q{cx - 62:.1f},{34:.1f} {cx:.1f},{34:.1f} Q{cx + 62:.1f},{34:.1f} {cx + 62:.1f},{96:.1f} Q{cx + 30:.1f},{60:.1f} {cx:.1f},{68:.1f} Q{cx - 30:.1f},{60:.1f} {cx - 62:.1f},{96:.1f} Z", "#e07a1f"),
                _lit(f"M{cx - 50:.1f},{76:.1f} Q{cx - 44:.1f},{44:.1f} {cx - 6:.1f},{40:.1f} Q{cx - 36:.1f},{54:.1f} {cx - 42:.1f},{80:.1f} Z", 0.35)]  # fmt: skip
        out += [
            _path(f"M{cx - 50 + i * 12.5:.1f},{60 + abs(i - 4) * 5:.1f} Q{cx - 54 + i * 12.5:.1f},{44:.1f} {cx - 44 + i * 12.5:.1f},{38:.1f}", "none", 3, stroke=_shade("#e07a1f", 0.25))
            for i in range(9)
        ]  # fmt: skip
        out += _face(cx, 108, 56, buttons=True)
    else:
        out += [_path(f"M{cx - 60:.1f},{84:.1f} Q{cx - r * 0.66:.1f},{196:.1f} {cx - r * 0.6:.1f},{254:.1f} L{cx + r * 0.6:.1f},{254:.1f} Q{cx + r * 0.66:.1f},{196:.1f} {cx + 60:.1f},{84:.1f} Q{cx:.1f},{14:.1f} {cx - 60:.1f},{84:.1f} Z", "#e6c46a"),
                _lit(f"M{cx - 50:.1f},{90:.1f} Q{cx - r * 0.52:.1f},{190:.1f} {cx - r * 0.5:.1f},{240:.1f} L{cx - r * 0.38:.1f},{240:.1f} Q{cx - r * 0.38:.1f},{170:.1f} {cx - 38:.1f},{96:.1f} Z", 0.3),
                _rect(cx - 20, 296, 14, 46, SKIN, 5, LW_DETAIL), _rect(cx + 6, 296, 14, 46, SKIN, 5, LW_DETAIL),
                _ell(cx - 13, 344, 14, 6, "#d93b30", LW_DETAIL), _ell(cx + 13, 344, 14, 6, "#d93b30", LW_DETAIL),
                _path(f"M{cx - 26:.1f},{124:.1f} L{cx - r * 0.5:.1f},{232:.1f} L{cx - r * 0.5 + 12:.1f},{238:.1f} L{cx - 20:.1f},{160:.1f} Z M{cx + 26:.1f},{124:.1f} L{cx + r * 0.5:.1f},{232:.1f} L{cx + r * 0.5 - 12:.1f},{238:.1f} L{cx + 20:.1f},{160:.1f} Z", SKIN, LW_DETAIL),
                _path(f"M{cx - 30:.1f},{176:.1f} Q{cx - r * 0.55:.1f},{236:.1f} {cx - r:.1f},{312:.1f} Q{cx:.1f},{334:.1f} {cx + r:.1f},{312:.1f} Q{cx + r * 0.55:.1f},{236:.1f} {cx + 30:.1f},{176:.1f} Z", paint),
                _lit(f"M{cx - 26:.1f},{184:.1f} Q{cx - r * 0.5:.1f},{240:.1f} {cx - r * 0.88:.1f},{310:.1f} Q{cx - r * 0.66:.1f},{318:.1f} {cx - r * 0.48:.1f},{320:.1f} Q{cx - r * 0.3:.1f},{240:.1f} {cx - 12:.1f},{184:.1f} Z", 0.3),
                _dim(f"M{cx + 14:.1f},{184:.1f} Q{cx + r * 0.34:.1f},{240:.1f} {cx + r * 0.5:.1f},{322:.1f} Q{cx + r * 0.8:.1f},{318:.1f} {cx + r * 0.96:.1f},{312:.1f} Q{cx + r * 0.55:.1f},{238:.1f} {cx + 28:.1f},{182:.1f} Z", 0.15),
                _path(f"M{cx - 28:.1f},{120:.1f} L{cx + 28:.1f},{120:.1f} L{cx + 32:.1f},{180:.1f} L{cx - 32:.1f},{180:.1f} Z", paint),
                _rect(cx - 34, 172, 68, 12, _tint(fill.base, 0.4), 5, LW_DETAIL),
                _rect(cx - 7, 100, 14, 24, SKIN, 3, LW_DETAIL), _ell(cx, 78, 32, 38, SKIN),
                _path(f"M{cx - 34:.1f},{82:.1f} Q{cx - 34:.1f},{34:.1f} {cx:.1f},{36:.1f} Q{cx + 34:.1f},{34:.1f} {cx + 34:.1f},{82:.1f} Q{cx + 10:.1f},{54:.1f} {cx - 34:.1f},{82:.1f} Z", "#e6c46a"),
                _lit(f"M{cx - 26:.1f},{60:.1f} Q{cx - 20:.1f},{42:.1f} {cx:.1f},{40:.1f} Q{cx - 14:.1f},{50:.1f} {cx - 18:.1f},{64:.1f} Z", 0.4),
                *_face(cx, 84, 30)]  # fmt: skip
    return [*out, *_accessories(acc), *_badge(character, 52, 50)]


# --------------------------------------------------------------------------
# Wooden toys
# --------------------------------------------------------------------------


def _grain(x: float, y: float, w: float, h: float) -> str:
    return _line(
        " ".join(
            f"M{x + 6:.1f},{y + h * f:.1f} Q{x + w / 2:.1f},{y + h * f - 3:.1f} {x + w - 6:.1f},{y + h * f:.1f}"
            for f in (0.35, 0.7)
        ),
        0.8,
        ' stroke-opacity=".35"',
    )


def _block(x: float, y: float, w: float, h: float, color: str, r: float = 6) -> list[str]:
    """A wooden block in ``color``, lit along its top and shaded along its foot (gen#1209)."""
    band = max(4.0, h * 0.2)
    return [
        _rect(x, y, w, h, color, r),
        _lit(f"M{x + r:.1f},{y + 3:.1f} L{x + w - r:.1f},{y + 3:.1f} L{x + w - r:.1f},{y + band:.1f} L{x + r:.1f},{y + band:.1f} Z", 0.35),
        _dim(f"M{x + 2:.1f},{y + h - band:.1f} L{x + w - 2:.1f},{y + h - band:.1f} L{x + w - r:.1f},{y + h - 2:.1f} L{x + r:.1f},{y + h - 2:.1f} Z", 0.16),
    ]  # fmt: skip


def _shape_piece(g: str, sx: float, sy: float, c: str) -> str:
    """One shape of a sorter, about 50 across, as its own ``class="piece"`` group."""
    if g == "circle":
        p = _ell(sx, sy, 25, 25, c)
    elif g == "square":
        p = _rect(sx - 23, sy - 23, 46, 46, c, 3)
    elif g == "triangle":
        p = _path(f"M{sx - 27},{sy + 21} L{sx},{sy - 25} L{sx + 27},{sy + 21} Z", c)
    elif g == "star":
        p = _star(sx, sy, 29, c, LW)
    elif g == "hexagon":
        p = _path(
            "M"
            + " L".join(
                f"{sx + 25 * math.cos(k * math.pi / 3):.1f},{sy + 25 * math.sin(k * math.pi / 3):.1f}"
                for k in range(6)
            )
            + " Z",
            c,
        )
    else:
        p = _rect(sx - 24, sy - 16, 48, 32, c, 3)
    lit = _lit(f"M{sx - 14:.1f},{sy - 8:.1f} Q{sx - 10:.1f},{sy - 16:.1f} {sx:.1f},{sy - 16:.1f} L{sx:.1f},{sy - 10:.1f} Q{sx - 6:.1f},{sy - 10:.1f} {sx - 8:.1f},{sy - 4:.1f} Z", 0.5)  # fmt: skip
    return _group("piece", [p, lit])


def wooden_toy(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "stacking",
    counts: str = "",
    animal: str = "",
    character: str = "",
) -> list[str]:
    """``stacking`` rings on a peg, a ``sorter`` cube and its shapes, a ``train`` on its
    track, a ``puzzle`` board and its pieces (each piece a ``class="piece"`` group, as many
    as ``counts`` holds), or a ``pull_along`` whale or dog on wheels. A Natural colorway
    (``fill.base`` is the wood color) is unpainted, so its body shows the wood's grain.
    Each is drawn across the product area, its blocks lit along the top and shaded along the
    foot (gen#1209: they drew at a fifth to a third of it, most with no shading)."""
    out = [_shadow(200, 350, 172)]
    natural = fill.base.lower() == WOOD
    if kind == "stacking":
        rings, bases = (_counts(counts, (5, 1)) + [1])[:2]
        floor = 312.0 if bases else 350.0
        h = min(46.0, (floor - 80) / max(rings, 1))
        top = floor - rings * h
        out.append(_rect(189, top - 30, 22, floor - top + 30, WOOD, 4, LW_DETAIL))
        if bases:
            out.append(
                _group("piece", [*_block(50, 312, 300, 38, WOOD, 8), _grain(50, 312, 300, 38)])
            )
        for i in range(rings):
            w = 312 - i * (150 / max(rings - 1, 1))
            y = floor - (i + 1) * h
            ring = _block(200 - w / 2, y, w, h - 2, _tint(fill.base, 0.12 * i), (h - 2) / 2)
            out.append(_group("piece", ring))
        out += [_ell(200, top - 28, 30, 24, paint), _lit(f"M180,{top - 36:.1f} Q190,{top - 50:.1f} 206,{top - 48:.1f} Q192,{top - 42:.1f} 188,{top - 30:.1f} Z", 0.5)]  # fmt: skip
    elif kind == "sorter":
        cube, shapes = (_counts(counts, (1, 6)) + [0])[:2]
        if cube:
            out.append(_group("piece", [_path("M34,150 L86,98 L278,98 L226,150 Z", _tint(fill.base, 0.3)),
                                        _path("M226,150 L278,98 L278,298 L226,350 Z", _shade(fill.base, 0.2)),
                                        _rect(34, 150, 192, 200, paint, 2),
                                        _lit("M38,154 L222,154 L222,176 L38,176 Z", 0.3),
                                        _dim("M38,318 L222,318 L222,346 L38,346 Z", 0.14),
                                        _ell(96, 124, 20, 9, INK, 1), _path("M150,116 L184,116 L176,132 L142,132 Z", INK, 1),
                                        _path("M206,132 L218,110 L232,132 Z", INK, 1), _star(130, 260, 40, INK, 1)]))  # fmt: skip
        slots = [(306, 128), (352, 128), (306, 196), (352, 196), (306, 264), (352, 264), (306, 326), (352, 326)]  # fmt: skip
        draws = ("circle", "square", "triangle", "star", "hexagon", "rect")
        for i in range(shapes):
            sx, sy = slots[i % len(slots)]
            c = (paint, _tint(fill.base, 0.35), _shade(fill.base, 0.2))[i % 3]
            out.append(_shape_piece(draws[i % len(draws)], sx, sy, c))
    elif kind == "train":
        engines, cars, track = (_counts(counts, (1, 2, 6)) + [0, 0])[:3]
        seg = 340 / max(track, 1)
        for i in range(track):
            out.append(_group("piece", [_rect(30 + i * seg + 1, 322, seg - 2, 28, WOOD, 3, LW_DETAIL), _dim(f"M{32 + i * seg:.1f},{342:.1f} L{28 + (i + 1) * seg:.1f},{342:.1f} L{28 + (i + 1) * seg:.1f},{348:.1f} L{32 + i * seg:.1f},{348:.1f} Z", 0.2),
                                        _line(f"M{32 + i * seg:.1f},{331:.1f} L{28 + (i + 1) * seg:.1f},{331:.1f} M{32 + i * seg:.1f},{341:.1f} L{28 + (i + 1) * seg:.1f},{341:.1f}", 1)]))  # fmt: skip
        x = 32.0
        for i in range(cars):
            body = paint if i % 2 else _tint(fill.base, 0.25)
            out.append(_group("piece", [*_block(x + 10, 150, 80, 48, _shade(fill.base, 0.25) if natural else WOOD, 6),
                                        *_block(x, 196, 100, 100, body, 8),
                                        _ell(x + 24, 304, 18, 18, BLACK, LW_DETAIL), _ell(x + 76, 304, 18, 18, BLACK, LW_DETAIL)]))  # fmt: skip
            out.append(_rect(x + 98, 268, 10, 10, BLACK, 2, 1.2))
            x += 104
        if engines:
            out.append(_group("piece", [*_block(x, 128, 66, 168, paint, 6),
                                        _rect(x - 6, 112, 78, 20, _shade(fill.base, 0.3), 4, LW_DETAIL),
                                        _rect(x + 12, 146, 42, 36, WHITE, 4, LW_DETAIL),
                                        _rect(x + 92, 144, 22, 54, BLACK, 3, LW_DETAIL),
                                        *_block(x + 62, 194, 66, 102, paint, 8),
                                        _ell(x + 28, 300, 22, 22, BLACK, LW_DETAIL), _ell(x + 100, 300, 22, 22, BLACK, LW_DETAIL)]))  # fmt: skip
    elif kind == "puzzle":
        pieces = sum(_counts(counts, (6,)))
        from synthetic_ecommerce_data.domains.retail import (
            motifs,  # deferred: motifs draws with this kit's shapes
        )

        cols = max(1, math.ceil(pieces / 2))
        out += [_rect(32, 64, 336, 280, WOOD, 10), _grain(32, 64, 336, 280),
                _lit("M42,68 L358,68 L358,78 L42,78 Z", 0.4), _dim("M40,328 L360,328 L360,340 L40,340 Z", 0.18)]  # fmt: skip
        cw_, ch = 316 / cols, 130
        names = ("cat", "bird", "whale", "dinosaur", "cat", "bird")
        for i in range(pieces):
            cx = 42 + cw_ * (i % cols) + cw_ / 2
            cy = 76 + ch * (i // cols) + ch / 2
            c = (paint, _tint(fill.base, 0.35))[i % 2]
            out.append(_group("piece", [*_block(cx - cw_ / 2 + 6, cy - ch / 2 + 6, cw_ - 12, ch - 12, c, 14),
                                        motifs.motif_svg(names[i % len(names)], WHITE, cx, cy + 6, min(cw_, ch) * 1.1),
                                        _ell(cx, cy - ch / 2 + 24, 9, 9, "#d93b30", 1.2)]))  # fmt: skip
    elif animal == "dog":
        out += [_line("M352,206 Q388,270 352,316 Q318,348 250,342 Q180,336 140,352 Q100,366 62,352", 2.4),
                _ell(58, 352, 9, 9, "#d93b30", LW_DETAIL),
                _path("M38,176 Q10,150 22,112", "none", 10, stroke=_shade(fill.base, 0.2))]  # fmt: skip
        for i, x in enumerate((30, 126, 222)):
            out += _block(x, 134, 92, 160, paint if i % 2 == 0 else _tint(fill.base, 0.2), 16)
            out += [_grain(x, 134, 92, 160)] if natural else []
        out += [_ell(312, 126, 56, 52, paint), _ell(348, 156, 24, 20, _tint(fill.base, 0.3), LW_DETAIL),
                _path("M272,86 Q246,150 276,186 Q300,150 296,90 Z", _shade(fill.base, 0.3), LW_DETAIL),
                _lit("M278,98 Q296,76 326,78 Q300,90 288,112 Z", 0.45),
                _ell(368, 150, 8, 7, BLACK, 1), f'<circle cx="322" cy="116" r="5" fill="{INK}"/>']  # fmt: skip
        out += _wheel_pair(86, 274, 304, 44)
    else:
        out += [_line("M44,262 Q14,300 36,330 Q56,352 104,354", 2.4), _ell(108, 354, 9, 9, "#d93b30", LW_DETAIL),
                _path("M150,104 Q132,70 150,52 Q160,82 166,100 Q178,72 204,66 Q186,90 176,106 Z", "#9cc9e6", LW_DETAIL),
                _path("M332,214 L370,150 Q378,206 356,224 Q380,240 370,296 Z", _shade(fill.base, 0.2)),
                _path("M36,226 Q36,112 180,106 Q320,100 344,212 Q350,276 290,300 L96,300 Q36,296 36,226 Z", paint),
                _path("M52,262 Q180,292 324,260 Q312,292 288,300 L96,300 Q60,296 52,262 Z", _tint(fill.base, 0.45), LW_DETAIL),
                _lit("M54,214 Q60,124 180,116 Q290,112 324,176 Q256,142 172,146 Q94,154 80,222 Z", 0.35),
                _dim("M38,226 Q180,270 344,212 Q350,276 290,300 L96,300 Q40,292 38,226 Z", 0.16),
                _path("M180,236 Q214,268 250,240", "none", 1.6, ' stroke-opacity=".6"'),
                *([_grain(100, 150, 200, 90)] if natural else []),
                f'<circle cx="96" cy="196" r="7" fill="{INK}"/>']  # fmt: skip
        out += _wheel_pair(130, 262, 308, 36)
    return [*out, *_badge(character)]


def _wheel_pair(x1: float, x2: float, cy: float, r: float) -> list[str]:
    """A pull-along toy's two wooden-hubbed wheels, each with a gloss on its upper left."""
    out = []
    for cx in (x1, x2):
        out += [_ell(cx, cy, r, r, BLACK, LW_DETAIL), _ell(cx, cy, r * 0.45, r * 0.45, WOOD, LW_DETAIL),
                _lit(f"M{cx - r * 0.8:.1f},{cy - r * 0.1:.1f} Q{cx - r * 0.7:.1f},{cy - r * 0.7:.1f} {cx - r * 0.1:.1f},{cy - r * 0.8:.1f} L{cx - r * 0.1:.1f},{cy - r * 0.6:.1f} Q{cx - r * 0.55:.1f},{cy - r * 0.5:.1f} {cx - r * 0.6:.1f},{cy - r * 0.1:.1f} Z", 0.4)]  # fmt: skip
    return out


# --------------------------------------------------------------------------
# Role play
# --------------------------------------------------------------------------


def _teapot(cx: float, base: float, paint: str) -> str:
    return _group("piece", [_path(f"M{cx + 50:.1f},{base - 60:.1f} Q{cx + 92:.1f},{base - 80:.1f} {cx + 96:.1f},{base - 112:.1f} L{cx + 84:.1f},{base - 112:.1f} Q{cx + 80:.1f},{base - 86:.1f} {cx + 46:.1f},{base - 78:.1f} Z", paint, LW_DETAIL),
                            _path(f"M{cx - 52:.1f},{base - 90:.1f} Q{cx - 92:.1f},{base - 80:.1f} {cx - 56:.1f},{base - 36:.1f}", "none", 6),
                            _path(f"M{cx - 60:.1f},{base - 10:.1f} Q{cx - 74:.1f},{base - 100:.1f} {cx:.1f},{base - 104:.1f} Q{cx + 74:.1f},{base - 100:.1f} {cx + 60:.1f},{base - 10:.1f} Z", paint),
                            _ell(cx, base - 104, 32, 8, WHITE, LW_DETAIL), _ell(cx, base - 116, 8, 8, WHITE, LW_DETAIL)])  # fmt: skip


def _cup(cx: float, base: float, paint: str) -> str:
    return _group("piece", [_path(f"M{cx + 18:.1f},{base - 30:.1f} Q{cx + 34:.1f},{base - 26:.1f} {cx + 18:.1f},{base - 12:.1f}", "none", 3),
                            _path(f"M{cx - 22:.1f},{base - 40:.1f} L{cx + 22:.1f},{base - 40:.1f} Q{cx + 20:.1f},{base - 4:.1f} {cx:.1f},{base - 4:.1f} Q{cx - 20:.1f},{base - 4:.1f} {cx - 22:.1f},{base - 40:.1f} Z", paint)])  # fmt: skip


def role_play(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "kitchen",
    counts: str = "",
    character: str = "",
) -> list[str]:
    """A play ``kitchen`` (hob, oven door, sink and tap), a ``tool_bench`` (pegboard of
    tools, a vice), a ``doctor``'s case and stethoscope, a ``shop_till`` (keys, screen,
    drawer, scanner) or a ``tea_set``, each piece of which is a ``class="piece"`` group."""
    out = [_shadow(200, 346, 170)]
    if kind == "kitchen":
        out += [_rect(70, 40, 260, 96, _tint(fill.base, 0.55), 4), _rect(92, 56, 100, 14, WOOD, 2, LW_DETAIL),
                _ell(280, 80, 22, 22, WHITE, LW_DETAIL), _line("M280,80 L280,66 M280,80 L292,84", 1.6),
                _rect(56, 136, 288, 22, WOOD, 3), _rect(70, 158, 260, 182, paint, 4),
                _ell(118, 146, 30, 7, BLACK, LW_DETAIL), _ell(182, 146, 30, 7, BLACK, LW_DETAIL),
                _ell(272, 147, 40, 8, STEEL, LW_DETAIL), _path("M300,140 L300,112 Q300,100 286,100 L276,100", "none", 4, stroke=STEEL),
                _rect(86, 186, 130, 136, _shade(fill.base, 0.12), 6), _rect(106, 210, 90, 64, "#3a3f4a", 6, LW_DETAIL), _rect(110, 194, 82, 8, STEEL, 3, 1.2),
                _rect(234, 186, 80, 136, _shade(fill.base, 0.12), 6), _ell(300, 254, 5, 12, STEEL, 1.2)]  # fmt: skip
        out += [_ell(x, 172, 7, 7, WHITE, 1.2) for x in (100, 126, 152, 178)]
    elif kind == "tool_bench":
        out += [_rect(70, 50, 260, 126, _tint(fill.base, 0.6), 4)]
        out += [
            f'<circle cx="{x}" cy="{y}" r="2" fill="{INK}" fill-opacity=".4"/>'
            for x in range(86, 330, 22)
            for y in range(64, 170, 22)
        ]
        out += [_rect(100, 74, 14, 70, "#8a5a3a", 3, LW_DETAIL), _rect(84, 66, 46, 20, "#9a9ca0", 3, LW_DETAIL),
                _path("M170,70 L250,70 L250,92 L176,128 Z", STEEL, LW_DETAIL), _rect(250, 66, 20, 30, "#d93b30", 4, LW_DETAIL),
                _path("M290,70 L300,70 L300,140 Q308,150 296,160 Q284,150 290,140 Z", "#9a9ca0", LW_DETAIL),
                _rect(40, 176, 320, 28, paint, 4), _rect(60, 204, 24, 136, paint, 3), _rect(316, 204, 24, 136, paint, 3),
                _rect(84, 286, 232, 16, _shade(fill.base, 0.15), 3, LW_DETAIL),
                _rect(34, 150, 50, 30, "#9a9ca0", 3, LW_DETAIL), _line("M34,166 L14,166", 4), _ell(12, 166, 6, 6, "#d93b30", 1.2)]  # fmt: skip
    elif kind == "doctor":
        out += [_path("M150,150 L150,118 Q150,104 164,104 L236,104 Q250,104 250,118 L250,150", "none", 10, stroke=_shade(fill.base, 0.3)),
                _rect(70, 146, 260, 186, paint, 18), _rect(70, 146, 260, 32, _shade(fill.base, 0.15), 18, LW_DETAIL),
                _path("M184,206 L216,206 L216,232 L242,232 L242,264 L216,264 L216,290 L184,290 L184,264 L158,264 L158,232 L184,232 Z", WHITE, LW_DETAIL),
                _path("M290,160 Q350,190 340,260 Q330,320 290,330", "none", 5, stroke="#2f2f35"),
                _ell(290, 336, 18, 18, STEEL, LW_DETAIL), _path("M290,160 Q280,110 300,80 M290,160 Q330,120 330,80", "none", 4, stroke="#2f2f35"),
                _ell(300, 78, 6, 6, BLACK, 1), _ell(330, 78, 6, 6, BLACK, 1)]  # fmt: skip
    elif kind == "shop_till":
        out += [_rect(186, 70, 12, 60, "#9a9ca0", 3, LW_DETAIL), _rect(140, 40, 104, 46, "#3a3f4a", 6), _rect(150, 50, 84, 26, "#8fc07a", 3, 1.2),
                _path("M60,140 L300,140 L330,280 L40,280 Z", paint), _rect(30, 280, 320, 30, _shade(fill.base, 0.2), 4),
                _rect(46, 304, 288, 40, _tint(fill.base, 0.5), 4), _rect(176, 316, 48, 8, INK, 3, 1)]  # fmt: skip
        out += [
            _rect(96 + c * 36, 156 + r * 28, 28, 20, WHITE, 3, 1.2)
            for r in range(4)
            for c in range(5)
        ]
        out += [
            _path("M330,180 L376,170 L384,196 L346,204 L352,240 L334,244 Z", "#2f2f35", LW_DETAIL),
            _line("M376,170 L384,196", 3, stroke="#d93b30"),
        ]
        out += [_ell(x, 324, 10, 4, "#e6c46a", 1) for x in (80, 110, 280, 300)]
    else:  # tea_set
        pots, cups, saucers, jugs = (_counts(counts, (1, 4, 4, 1)) + [0, 0, 0])[:4]
        if jugs or pots:
            # One shelf under the jug and the pot: both stand on its top edge, y = 230.
            out.append(_rect(40, 230, 320, 8, WOOD, 2, LW_DETAIL, ' class="shelf"'))
        if jugs:
            out.append(_group("piece", [_path("M60,178 L46,170 L58,194 Z", paint, 1.4),
                                        _path("M60,176 L108,176 Q114,206 110,230 L58,230 Q54,206 60,176 Z", paint),
                                        _path("M108,184 Q130,194 110,216", "none", 3)]))  # fmt: skip
        if pots:
            out.append(_teapot(220, 240, paint))
        xs = [60 + i * (280 / max(max(cups, saucers) - 1, 1)) for i in range(max(cups, saucers))]
        for i in range(saucers):
            out.append(
                _group(
                    "piece",
                    [
                        _ell(xs[i], 316, 38, 10, WHITE, LW_DETAIL),
                        _ell(xs[i], 316, 26, 6, "none", 1),
                    ],
                )
            )
        for i in range(cups):
            out.append(_cup(xs[i], 316, paint))
    return [*out, *_badge(character)]


SHAPES = {"building_set": building_set, "jigsaw": jigsaw, "board_game": board_game, "doll": doll,
          "wooden_toy": wooden_toy, "role_play": role_play, "craft_kit": craft_kit, "ride_on": ride_on}  # fmt: skip

register(SHAPES)
