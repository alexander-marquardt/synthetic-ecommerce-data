"""The light, the berries and the leaves shared by the treat, tool, plant and mushroom drawings
(gen#1197): :mod:`kit_treats`, :mod:`kit_tool_cases`, :mod:`kit_berry_plants` and
:mod:`kit_mushroom_kits`.

Every drawing starts with :func:`stage`: the gradients of the pouch drawings (light from the left,
shade at the right) and a round one for berries, caps and icing.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import hashlib
import math

from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as pouch
from synthetic_ecommerce_data.domains.retail.kit import INK, _line, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

LEAF = "#4f8f3c"
SOIL = "#4a372a"
SEED = "#f6dc7a"
YOLK = "#f2c14b"

_BALL = (
    '<radialGradient id="treat-ball" cx=".36" cy=".28" r=".78">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".6"/>'
    '<stop offset=".34" stop-color="#ffffff" stop-opacity=".06"/>'
    '<stop offset=".66" stop-color="#000000" stop-opacity=".05"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".36"/></radialGradient>'
)


def stage(y: float, rx: float) -> list[str]:
    """The gradients of a drawing, and the shadow it stands on at ``y``."""
    return [_BALL, *pouch.stage(y, rx)]


def ball(d: str) -> str:
    """The light of a round thing laid over ``d``."""
    return f'<path d="{d}" fill="url(#treat-ball)"/>'


def rounded(d: str, paint: str, width: float = 1.8) -> list[str]:
    """``d`` in ``paint``, lit as a round thing."""
    return [_path(d, paint, width), ball(d)]


def shaded(d: str, paint: str, width: float = 2.0) -> list[str]:
    """``d`` in ``paint``, lit as an upright cylinder."""
    return [_path(d, paint, width), pouch.over(d, "round")]


def at(x: float, y: float, scale: float, turn: float, parts: list[str], cls: str = "") -> str:
    """``parts``, drawn about their own origin, at (x, y): one ``cls`` item when it is named."""
    name = f' class="{cls}"' if cls else ""
    return f'<g{name} transform="translate({x:.1f} {y:.1f}) rotate({turn:g}) scale({scale:.3g})">{"".join(parts)}</g>'


class Stamp:
    """A part drawn many times: ``defs`` holds it once and :meth:`at` places a copy, so a tray of
    plants is one plant's worth of file. Its id is its own content's, so two drawings on one page
    never swap parts."""

    def __init__(self, drawn: list[str]) -> None:
        body = "".join(drawn)
        self.name = f"part-{hashlib.sha256(body.encode()).hexdigest()[:10]}"
        self.defs = f'<defs><g id="{self.name}">{body}</g></defs>'

    def at(
        self,
        x: float,
        y: float,
        scale: float,
        turn: float = 0,
        cls: str = "part",
        tall: float = 1.0,
    ) -> str:
        """A copy at (x, y), ``tall`` times its own proportions high."""
        size = f"{scale:.3g}" if tall == 1 else f"{scale:.3g} {scale * tall:.3g}"
        return f'<use class="{cls}" href="#{self.name}" transform="translate({x:.1f} {y:.1f}) rotate({turn:g}) scale({size})"/>'


def ellipse(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as a path of four curves, so a gradient or a hole can be laid on it."""
    k = 0.5523
    return (
        f"M{cx - rx:.1f},{cy:.1f} "
        f"C{cx - rx:.1f},{cy - k * ry:.1f} {cx - k * rx:.1f},{cy - ry:.1f} {cx:.1f},{cy - ry:.1f} "
        f"C{cx + k * rx:.1f},{cy - ry:.1f} {cx + rx:.1f},{cy - k * ry:.1f} {cx + rx:.1f},{cy:.1f} "
        f"C{cx + rx:.1f},{cy + k * ry:.1f} {cx + k * rx:.1f},{cy + ry:.1f} {cx:.1f},{cy + ry:.1f} "
        f"C{cx - k * rx:.1f},{cy + ry:.1f} {cx - rx:.1f},{cy + k * ry:.1f} {cx - rx:.1f},{cy:.1f} Z"
    )


def poly(points: list[tuple[float, float]], close: bool = True) -> str:
    """A path through ``points``."""
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + (" Z" if close else "")


_BERRY = "M0,46 C-20,40 -38,8 -33,-14 C-28,-34 28,-34 33,-14 C38,8 20,40 0,46 Z"
_CALYX = "M0,-20 L-26,-13 L-18,-25 L-31,-34 L-9,-32 L0,-44 L9,-32 L31,-34 L18,-25 L26,-13 Z"
_SEEDS = (
    (-17, -8),
    (0, -11),
    (17, -8),
    (-25, 5),
    (-9, 5),
    (9, 5),
    (25, 5),
    (-16, 19),
    (0, 20),
    (16, 19),
    (-7, 33),
    (7, 33),
)


def berry(color: str) -> list[str]:
    """A ripe strawberry about its middle, 92 tall: glossy, its seeds pitted, under a green calyx."""
    pits = " ".join(f"M{x},{y} l0,3.4" for x, y in _SEEDS)
    return [
        *rounded(_BERRY, color, 2.0),
        _line(pits, 4.2, ' stroke-opacity=".5"', _shade(color, 0.4)),
        _line(pits, 2.2, "", SEED),
        _path(_CALYX, LEAF, 1.6),
        _line("M0,-24 L-18,-29 M0,-24 L18,-29 M0,-24 L0,-38", 1.4, "", _shade(LEAF, 0.35)),
        _lit("M-24,-12 Q-22,-23 -9,-24 Q-19,-14 -19,-1 Z", 0.5),
    ]


def _leaflet(turn: float) -> str:
    """One toothed leaflet from the origin, 50 long, turned ``turn`` degrees from upright."""
    side = [
        (6, -6),
        (17, -14),
        (16, -19),
        (22, -25),
        (19, -30),
        (21, -37),
        (14, -42),
        (9, -49),
        (0, -52),
    ]
    points = [(0.0, 0.0), *side, *[(-x, y) for x, y in reversed(side[:-1])]]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return poly([(x * c - y * s, x * s + y * c) for x, y in points])


_TREFOIL = tuple(_leaflet(turn) for turn in (-72, 72, 0))


def trefoil(tone: float = 0.0) -> list[str]:
    """A strawberry leaf: three toothed leaflets from one stalk, 52 long, veined and lit.
    ``tone`` over 0 is a darker leaf behind, under 0 a paler one in front."""
    green = _shade(LEAF, tone) if tone >= 0 else _tint(LEAF, -tone)
    return [
        _path(" ".join(_TREFOIL), green, 1.8),
        _lit(
            "M0,-2 L-6,-6 L-17,-14 L-16,-19 L-22,-25 L-19,-30 L-21,-37 L-14,-42 L-9,-49 L0,-52 Z",
            0.2,
        ),
        _line(
            "M0,0 L0,-46 M0,-14 L-11,-21 M0,-14 L11,-21 M0,-26 L-12,-33 M0,-26 L12,-33 M0,0 L-42,-13 M0,0 L42,-13",
            1.5,
            "",
            _shade(green, 0.34),
        ),
    ]


def flower() -> list[str]:
    """A strawberry blossom, 30 across: five white petals round a yellow eye."""
    petals = " ".join(
        ellipse(9 * math.sin(a), -9 * math.cos(a), 7.4, 7.4)
        for a in (math.radians(72 * i) for i in range(5))
    )
    return [_path(petals, "#ffffff", 1.4), *rounded(ellipse(0, 0, 5, 5), YOLK, 1.2)]


def fit(drawn: list[str], scale: float, foot: float = 356) -> list[str]:
    """``drawn``, after its :func:`stage`, at ``scale`` about the middle of its foot."""
    own = len(stage(foot, 0))
    return [*drawn[:own], at(200 * (1 - scale), foot * (1 - scale), scale, 0, drawn[own:])]


def crown(spread: float, leaves: int, tall: float = 1.0, size: float = 0.7) -> list[str]:
    """A young plant's leaves about its crown at the origin: ``leaves`` trefoils of
    ``size`` on their stalks, fanned ``spread`` degrees each way, the ones at the sides behind the ones in the middle."""
    turns = [spread * (2 * i / (leaves - 1) - 1) for i in range(leaves)]
    out = []
    for i, turn in sorted(enumerate(turns), key=lambda row: -abs(row[1])):
        reach = tall * (30 if i % 2 else 42)
        x, y = reach * math.sin(math.radians(turn)), -reach * math.cos(math.radians(turn))
        out.append(_line(f"M0,0 Q{x * 0.3:.1f},{y * 0.7:.1f} {x:.1f},{y:.1f}", 4.5, "", INK))
        out.append(
            _line(f"M0,0 Q{x * 0.3:.1f},{y * 0.7:.1f} {x:.1f},{y:.1f}", 2.6, "", _tint(LEAF, 0.35))
        )
        out.append(
            at(
                x,
                y,
                size,
                turn * 0.8,
                trefoil(0.16 if abs(turn) > spread * 0.6 else -0.08 * (i % 2)),
            )
        )
    return out


def tag(x: float, y: float, w: float, h: float, picture: list[str]) -> str:
    """A grower's card at (x, y) with ``picture`` printed on it."""
    d = pouch.box(x, y, x + w, y + h, 7)
    return "".join(
        [
            f'<g class="card">{_dim(pouch.box(x + 3, y + 4, x + w + 3, y + h + 4, 7), 0.22)}',
            _path(d, "#fbf7ea", 2.0),
            *picture,
            pouch.over(d, "fall"),
            "</g>",
        ]
    )
