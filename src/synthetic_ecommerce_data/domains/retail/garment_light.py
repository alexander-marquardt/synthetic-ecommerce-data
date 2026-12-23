"""The light on a garment laid flat (#1189): one leg, one skirt or one sleeve at a time.

A pair of trousers lit as one shape would have a bright left leg and a dark right one. Here each
part is given as its two edges, top to bottom, and is lit from the left and shaded to the right
between them, so the bands follow a flared, tapered or curved leg down to its hem. The bands are
translucent and lie over the record's own fill, so a printed or colored fabric still shows its
pattern.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import bag_light, ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import _highlight, _line
from synthetic_ecommerce_data.domains.retail.kit_garments import Pt, _dark, _f, _x_at, smooth

#: The heights a band is sampled at between a part's top and its hem.
_STEPS = 24
#: The band along a part's hem that is dimmed, as a share of its height.
_FOOT = 0.88


def edge(points: list[Pt]) -> list[Pt]:
    """The polyline of the spline the kit draws through ``points``."""
    return bag_light.points(f"M{_f(points[0])} {smooth(points)}")


def _between(left: list[Pt], right: list[Pt], low: float, high: float, start: float) -> str:
    """The path of the strip between ``low`` and ``high`` (shares of the way from the edge ``left``
    to the edge ``right``), from ``start`` (a share of the height) to the hem."""
    top = max(left[0][1], right[0][1])
    foot = min(left[-1][1], right[-1][1])
    ys = [top + (foot - top) * (start + (1 - start) * k / _STEPS) for k in range(_STEPS + 1)]

    def at(share: float) -> list[Pt]:
        return [(_x_at(left, y) + (_x_at(right, y) - _x_at(left, y)) * share, y) for y in ys]

    return "M" + " L".join(_f(p) for p in [*at(low), *at(high)[::-1]]) + " Z"


def lit(left: list[Pt], right: list[Pt]) -> list[str]:
    """The light and shade on the part between the edges ``left`` and ``right``."""
    shine = [(_x_at(left, y) * 0.86 + _x_at(right, y) * 0.14, y) for _, y in left[2:-3]]
    return [
        _light(_between(left, right, 0.0, 0.34, 0.0), 0.16),
        _light(_between(left, right, 0.08, 0.2, 0.0), 0.2),
        _dark(_between(left, right, 0.68, 1.0, 0.0), 0.1),
        _dark(_between(left, right, 0.86, 1.0, 0.0), 0.12),
        _dark(_between(left, right, 0.0, 1.0, _FOOT), 0.08),
        _highlight("M" + " L".join(_f(p) for p in shine), 3, 0.5),
    ]


def _light(d: str, opacity: float) -> str:
    return f'<path d="{d}" fill="#ffffff" fill-opacity="{opacity:g}" stroke="none"/>'


def fold(d: str) -> str:
    """A soft crease in the cloth: a dark line with a light one beside it."""
    return _line(d, 1.8, ' stroke-opacity=".45"')


def ground(y: float, rx: float) -> str:
    """The shadow a garment lies on (``class="ground"``: not a part of the figure)."""
    return ground_shadow.ellipse(200, y, rx, 9, opacity=0.16)
