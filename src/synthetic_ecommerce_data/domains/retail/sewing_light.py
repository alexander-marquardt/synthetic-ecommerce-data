"""The light, the steel and the thread the sewing pictures are drawn with (gen#1550).

:mod:`kit_sewing`'s fabric and :mod:`kit_sewing_notions`' pins, needles and embroidery kits share
them. Each light is a wash of white and black, so it falls on any SKU color, a pattern included,
and the color stays the one the SKU names. :data:`LIGHT` holds the gradients; a drawing that uses a
wash starts with it.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import LW_DETAIL, _path


def _stops(*stops: tuple[float, str, float]) -> str:
    return "".join(
        f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{alpha:g}"/>'
        for at, color, alpha in stops
    )


_W, _K = "#ffffff", "#000000"
LIGHT = (
    # a flat face, lit from the top left
    '<linearGradient id="sew-face" x1="0" y1="0" x2="1" y2="1">'
    + _stops((0, _W, 0.36), (0.42, _W, 0), (0.58, _K, 0), (1, _K, 0.24))
    + "</linearGradient>"
    # a rounded length lying across the sheet: a cloth's fold, a skein, a raised paper ridge
    '<linearGradient id="sew-roll" x1="0" y1="0" x2="0" y2="1">'
    + _stops((0, _K, 0.06), (0.16, _W, 0.36), (0.46, _W, 0), (0.6, _K, 0), (1, _K, 0.36))
    + "</linearGradient>"
    # the turn of a cloth into its fold, at the right
    '<linearGradient id="sew-fold" x1="0" y1="0" x2="1" y2="0">'
    + _stops((0, _K, 0.16), (0.05, _K, 0), (0.84, _K, 0), (0.93, _W, 0.2), (1, _K, 0.3))
    + "</linearGradient>"
    # a round head or a padded petal
    '<radialGradient id="sew-ball" cx=".34" cy=".28" r=".8">'
    + _stops((0, _W, 0.7), (0.4, _W, 0), (0.6, _K, 0), (1, _K, 0.4))
    + "</radialGradient>"
    # a cloth stretched in a hoop: shaded where it meets the wood
    '<radialGradient id="sew-dome" cx=".5" cy=".53" r=".52">'
    + _stops((0, _W, 0.4), (0.6, _W, 0), (0.8, _K, 0), (1, _K, 0.26))
    + "</radialGradient>"
    # polished steel, bright down its left
    '<linearGradient id="sew-steel" x1="0" y1="0" x2="1" y2="0">'
    + _stops((0, "#7d8590", 1), (0.32, "#fbfcfd", 1), (0.6, "#b3bac3", 1), (1, "#5d6570", 1))
    + "</linearGradient>"
)
STEEL_PAINT = "url(#sew-steel)"
#: The dark edge of a steel part, thinner than the kit's ink so the metal shows.
STEEL_EDGE = "#49505a"


def wash(d: str, light: str) -> str:
    """The light ``light`` (face, roll, fold, ball or dome) over the face ``d``."""
    return f'<path class="lit" d="{d}" fill="url(#sew-{light})" stroke="none"/>'


def cast(d: str, dx: float = 4, dy: float = 5, opacity: float = 0.2) -> str:
    """The shadow the part ``d`` throws on what lies under it."""
    return (
        f'<path class="cast" d="{d}" transform="translate({dx:g} {dy:g})" fill="{_K}" '
        f'fill-opacity="{opacity:g}" stroke="none"/>'
    )


def threads(d: str, color: str, width: float, opacity: float = 1.0) -> str:
    """Threads along ``d``: strokes in their own color, never the brand's ink or dash."""
    return (
        f'<path class="thread" d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" '
        f'stroke-opacity="{opacity:g}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def steel(d: str) -> str:
    """A polished steel part."""
    return _path(d, STEEL_PAINT, 0.8, stroke=STEEL_EDGE)


def box(x: float, y: float, w: float, h: float, r: float) -> str:
    """A rounded box as a path, so one outline takes its paint, its wash and its shadow."""
    across, down = w - 2 * r, h - 2 * r
    return (
        f"M{x + r:g},{y:g} h{across:g} q{r:g},0 {r:g},{r:g} v{down:g} q0,{r:g} {-r:g},{r:g} "
        f"h{-across:g} q{-r:g},0 {-r:g},{-r:g} v{-down:g} q0,{-r:g} {r:g},{-r:g} Z"
    )


def disc(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as a path, for the same reason as :func:`box`."""
    arc = f"a{rx:g},{ry:g} 0 1 0"
    return f"M{cx - rx:g},{cy:g} {arc} {2 * rx:g},0 {arc} {-2 * rx:g},0 Z"


def lit(d: str, paint: str, light: str, width: float = LW_DETAIL) -> list[str]:
    """A part in its paint with its light over it."""
    return [_path(d, paint, width), wash(d, light)]
