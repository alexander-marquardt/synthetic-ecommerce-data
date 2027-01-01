"""The light on the games and the play sets: a sheen, a round part, a cast shadow and the lit top
and dark side of a box (gen#1548, slice 2).

:mod:`kit_toys_games`, :mod:`kit_toys_role_play`, :mod:`kit_toys_play`,
:mod:`kit_toy_word_decoys`, :mod:`kit_decor` and :mod:`kit_lighting` (gen#1205) lay these over a
product's own colors, so each part keeps the color it is sold in and only the light changes it.
:data:`LIGHT` goes once in a drawing; its ids are fixed, because every copy of it is the same.
The light comes from the upper left, as in :mod:`ground_shadow`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import LW_DETAIL, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_toy_parts import WHITE, _ell, _rect

LIT, DARK = "#ffffff", "#000000"
Stop = tuple[float, str, float]


def _stops(stops: tuple[Stop, ...]) -> str:
    return "".join(
        f'<stop offset="{at:g}" stop-color="{ink}" stop-opacity="{alpha:g}"/>'
        for at, ink, alpha in stops
    )


def _across(gid: str, x2: int, y2: int, *stops: Stop) -> str:
    """A linear gradient from the upper left corner of what it paints towards ``(x2, y2)``."""
    ends = f'x1="0" y1="0" x2="{x2}" y2="{y2}"'
    return f'<linearGradient id="toy-{gid}" {ends}>{_stops(stops)}</linearGradient>'


def _round(gid: str, at: float, *stops: Stop) -> str:
    """A radial gradient whose focus is ``at`` across and down what it paints."""
    where = f'cx=".5" cy=".5" r=".55" fx="{at:g}" fy="{at:g}"'
    return f'<radialGradient id="toy-{gid}" {where}>{_stops(stops)}</radialGradient>'


#: ``sheen`` lies over a flat face, ``tube`` over an upright round one, ``ball`` over a knob or a
#: head, ``fade`` under an overhang and ``spot`` on the ground under a small piece.
LIGHT = (
    _across("sheen", 1, 1, (0, LIT, 0.36), (0.3, LIT, 0.1), (0.42, LIT, 0.2), (0.46, LIT, 0),
            (0.62, DARK, 0), (1, DARK, 0.26))
    + _across("tube", 1, 0, (0, DARK, 0.2), (0.24, LIT, 0.5), (0.5, LIT, 0), (1, DARK, 0.34))
    + _round("ball", 0.3, (0, LIT, 0.75), (0.35, LIT, 0.12), (0.6, DARK, 0), (1, DARK, 0.36))
    + _across("fade", 0, 1, (0, DARK, 0.36), (1, DARK, 0))
    + _round("spot", 0.5, (0, DARK, 0.42), (0.55, DARK, 0.24), (1, DARK, 0))
)  # fmt: skip


def wash(d: str, light: str) -> str:
    """The path ``d`` painted with :data:`LIGHT`'s gradient ``light``."""
    return f'<path class="light" d="{d}" fill="url(#toy-{light})" stroke="none"/>'


def wash_rect(x: float, y: float, w: float, h: float, light: str, r: float = 0) -> str:
    return (
        f'<rect class="light" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'rx="{r:g}" fill="url(#toy-{light})" stroke="none"/>'
    )


def wash_ell(cx: float, cy: float, rx: float, ry: float, light: str) -> str:
    return (
        f'<ellipse class="light" cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
        f'fill="url(#toy-{light})" stroke="none"/>'
    )


def cast(x: float, y: float, w: float, h: float, r: float = 3, by: float = 4) -> str:
    """The shadow the panel ``(x, y, w, h)`` throws ``by`` to the right and a little more down."""
    return (
        f'<rect class="cast" x="{x + by:.1f}" y="{y + by * 1.3:.1f}" width="{w:.1f}" '
        f'height="{h:.1f}" rx="{r:g}" fill="{DARK}" fill-opacity=".24"/>'
    )


def face(x: float, y: float, w: float, h: float, paint: str, r: float = 4,
         width: float = LW_DETAIL) -> list[str]:  # fmt: skip
    """A flat panel in ``paint`` with the sheen across it."""
    return [_rect(x, y, w, h, paint, r, width), wash_rect(x, y, w, h, "sheen", r)]


def raised(x: float, y: float, w: float, h: float, paint: str, r: float = 4,
           by: float = 4) -> list[str]:  # fmt: skip
    """A :func:`face` standing off what is behind it, on its cast shadow."""
    return [cast(x, y, w, h, r, by), *face(x, y, w, h, paint, r)]


def tube(x: float, y: float, w: float, h: float, paint: str, r: float = 3) -> list[str]:
    """An upright round part: a leg, a post or a handle."""
    return [_rect(x, y, w, h, paint, r, LW_DETAIL), wash_rect(x, y, w, h, "tube", r)]


def ball(cx: float, cy: float, rx: float, paint: str, ry: float | None = None) -> list[str]:
    """A round knob, head or dish, lit on its upper left."""
    ry = rx if ry is None else ry
    return [_ell(cx, cy, rx, ry, paint, LW_DETAIL), wash_ell(cx, cy, rx, ry, "ball")]


def box(x: float, y: float, w: float, h: float, paint: str, base: str, right: float,
        up: float) -> list[str]:  # fmt: skip
    """A box seen from its front left corner: the front ``(x, y, w, h)`` in ``paint``, its lit top
    going back ``up`` and its dark side going back ``right``. ``base`` is the plain color the top
    and the side are mixed from."""
    top = (f"M{x:.1f},{y:.1f} L{x + right:.1f},{y - up:.1f} L{x + w + right:.1f},{y - up:.1f} "
           f"L{x + w:.1f},{y:.1f} Z")  # fmt: skip
    side = (f"M{x + w:.1f},{y:.1f} L{x + w + right:.1f},{y - up:.1f} "
            f"L{x + w + right:.1f},{y + h - up:.1f} L{x + w:.1f},{y + h:.1f} Z")  # fmt: skip
    return [
        _path(top, _tint(base, 0.35), LW_DETAIL, ' class="box-top"'),
        _path(side, _shade(base, 0.38), LW_DETAIL, ' class="box-side"'),
        *face(x, y, w, h, paint, 1),
    ]


def playing_card(x: float, y: float, w: float, h: float, turn: float, pip: str, ink: str) -> str:
    """A card with ``pip`` (drawn round 0,0) at its middle and an index dot in two corners, turned
    by ``turn`` about the middle of its foot, on the shadow it throws."""
    cx, cy = x + w / 2, y + h / 2
    dots = ((x + 15, y + 17), (x + w - 15, y + h - 17))
    inner = [
        *raised(x, y, w, h, WHITE, 8, 3),
        _rect(x + 6, y + 6, w - 12, h - 12, "none", 5, 1),
        *(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.5" fill="{ink}"/>' for a, b in dots),
        f'<g transform="translate({cx:.1f} {cy:.1f})">{pip}</g>',
    ]
    return f'<g class="card" transform="rotate({turn:g} {cx:.1f} {y + h:.1f})">{"".join(inner)}</g>'
