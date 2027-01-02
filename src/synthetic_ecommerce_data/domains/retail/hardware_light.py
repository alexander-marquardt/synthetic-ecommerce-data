"""The light and the parts of the small hardware pictures (gen#1550, slice 3).

:func:`kit_drills.drill_bit_set`, :func:`kit_goods.cable_ties` and
:func:`kit_large_appliances.fridge_magnet` are drawn with it: a fluted steel bit, a molded nylon
tie and a glazed magnet. Each light is a wash of white and black, so it falls on any SKU color and
the color stays the one the SKU names. The light comes from the upper left, as
:data:`ground_shadow.LIGHT`.
"""

from __future__ import annotations

import re

from synthetic_ecommerce_data.domains.retail.film_pack import cast, wash
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    _highlight,
    _line,
    _path,
    _shade,
)

_W, _K = "#ffffff", "#000000"
#: The dark ferrite a magnet's glazed face sits on, and the paper it holds up.
FERRITE = "#33363c"
NOTE = "#fffdf4"


def _gradient(name: str, axis: str, *stops: tuple[float, str, float]) -> str:
    kind = "radialGradient" if axis.startswith("cx") else "linearGradient"
    drawn = "".join(
        f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{alpha:g}"/>'
        for at, color, alpha in stops
    )
    return f'<{kind} id="{name}" {axis}>{drawn}</{kind}>'


_ACROSS = 'x1="0" y1="0" x2="1" y2="0"'
_DOWN = 'x1="0" y1="0" x2="0" y2="1"'
_SLANT = 'x1="0" y1="0" x2="1" y2="1"'
#: What each light and material is, by the name a drawing asks for it by.
DEFS = {
    # a round steel rod: a bright line left of its middle, dark at both edges
    "hw-steel": _gradient("hw-steel", _ACROSS, (0, "#6d757f", 1), (0.3, "#f7f9fb", 1),
                          (0.55, "#b4bac2", 1), (0.85, "#6a727c", 1), (1, "#99a1ab", 1)),
    # a molded case lit from the top left
    "hw-case": _gradient("hw-case", _SLANT, (0, _W, 0.42), (0.35, _W, 0.04), (0.6, _K, 0),
                         (1, _K, 0.34)),
    # a sheet of paper, all but flat
    "hw-page": _gradient("hw-page", _SLANT, (0, _W, 0.3), (0.5, _K, 0), (1, _K, 0.13)),
    # the inside of the case: its rim shades the top
    "hw-well": _gradient("hw-well", _DOWN, (0, _K, 0.5), (0.16, _K, 0.14), (0.5, _K, 0),
                         (0.8, _W, 0), (1, _W, 0.16)),
    # a bar of rubber, a band of paper or a latch, rounded from top to bottom
    "hw-roll": _gradient("hw-roll", _DOWN, (0, _W, 0.12), (0.22, _W, 0.4), (0.5, _K, 0),
                         (1, _K, 0.36)),
    # a nylon strap across its width
    "hw-strap": _gradient("hw-strap", _ACROSS, (0, _K, 0.2), (0.16, _W, 0.5), (0.4, _W, 0.06),
                          (0.62, _K, 0.06), (1, _K, 0.4)),
    # a glazed dome
    "hw-dome": _gradient("hw-dome", 'cx="0.36" cy="0.3" r="0.76"', (0, _W, 0.62), (0.34, _W, 0.1),
                         (0.58, _K, 0.02), (1, _K, 0.46)),
    # the pebbled skin of molded plastic
    "hw-pebble": '<pattern id="hw-pebble" width="7" height="7" patternUnits="userSpaceOnUse">'
    f'<path d="M1.5,2 l.1,0 M5,5.4 l.1,0" stroke="{_K}" stroke-width="1.5" stroke-opacity=".22" '
    'stroke-linecap="round"/>'
    f'<path d="M1,1.4 l.1,0 M4.5,4.8 l.1,0" stroke="{_W}" stroke-width="1" stroke-opacity=".4" '
    'stroke-linecap="round"/></pattern>',
}  # fmt: skip
_USED = re.compile(r"url\(#(hw-[^)]+)\)")


def with_defs(parts: list[str]) -> list[str]:
    """``parts`` behind the lights and materials they use, each defined once."""
    used = dict.fromkeys(_USED.findall("".join(parts)))
    return ["".join(DEFS[name] for name in used), *parts]


def box(x: float, y: float, w: float, h: float, r: float) -> str:
    """A rounded box as a path, so one outline takes its paint, its wash and its shadow."""
    x1, y1 = x + w, y + h
    return (
        f"M{x + r:g},{y:g} L{x1 - r:g},{y:g} Q{x1:g},{y:g} {x1:g},{y + r:g} L{x1:g},{y1 - r:g} "
        f"Q{x1:g},{y1:g} {x1 - r:g},{y1:g} L{x + r:g},{y1:g} Q{x:g},{y1:g} {x:g},{y1 - r:g} "
        f"L{x:g},{y + r:g} Q{x:g},{y:g} {x + r:g},{y:g} Z"
    )


def raised(d: str, paint: str, light: str, width: float = LW_DETAIL) -> list[str]:
    """A part lying on another: its shadow, its paint and its light."""
    return [cast(d, 2.5, 4), _path(d, paint, width), wash(d, light)]


def _shank(x: float, w: float, top: float, shank: str) -> str:
    """What tells a bit's ``shank`` apart, on its first 24 units below ``top``: a hex tip's flats
    and its ball groove, an SDS shank's two slots. A round one is a plain, bright rod."""
    kind = f' class="shank-{shank}"'
    if shank == "hex":
        h, n = w * 0.58, w * 0.36
        right = [(0.7 * h, 0), (h, 4), (h, 9), (n, 12), (h, 15), (h, 24)]
        rim = [*right, *((-dx, dy) for dx, dy in reversed(right))]
        d = "M" + " L".join(f"{x + dx:.1f},{top + dy:.1f}" for dx, dy in rim) + " Z"
        flats = f"M{x - h * 0.4:.1f},{top + 15:.1f} v9 M{x + h * 0.4:.1f},{top + 15:.1f} v9"
        return _path(d, "url(#hw-steel)", 1, kind) + _line(flats, 0.9)
    if shank == "sds":
        return _line(
            f"M{x:.1f},{top + 5:.1f} v4 M{x:.1f},{top + 17:.1f} v4", max(2, w * 0.26), kind
        )
    return _highlight(f"M{x - w * 0.18:.1f},{top + 3:.1f} v16", max(0.8, w * 0.1), 0.8, kind)


def bit(x: float, w: float, top: float, tip: float, shank: str) -> str:
    """A twist drill bit ``w`` wide, its shank at ``top`` and its point at ``tip``: a steel rod,
    the flute winding round it with the light on its edge, and a ground point."""
    r, neck, end = w / 2, top + 50, tip - w * 0.6
    rod = (
        f"M{x - r:.1f},{top:.1f} L{x + r:.1f},{top:.1f} L{x + r:.1f},{end:.1f} "
        f"L{x:.1f},{tip:.1f} L{x - r:.1f},{end:.1f} Z"
    )
    pitch = max(7.0, w * 1.15)
    turns = [neck + pitch * i for i in range(int((end - neck) / pitch))]
    flute = " ".join(
        f"M{x - r:.1f},{y + pitch * 0.7:.1f} "
        f"Q{x + r * 0.2:.1f},{y + pitch * 0.5:.1f} {x + r:.1f},{y - pitch * 0.1:.1f} "
        f"L{x + r:.1f},{y + pitch * 0.24:.1f} "
        f"Q{x + r * 0.2:.1f},{y + pitch * 0.84:.1f} {x - r:.1f},{y + pitch * 1.04:.1f} Z"
        for y in turns
    )
    q = r - max(0.8, pitch * 0.06)
    edge = " ".join(
        f"M{x - q:.1f},{y + pitch * 1.06:.1f} "
        f"Q{x + r * 0.2:.1f},{y + pitch * 0.88:.1f} {x + q:.1f},{y + pitch * 0.3:.1f}"
        for y in turns
    )
    wound = ' class="flute" fill-opacity=".8"'
    return "".join(
        [
            cast(rod, 3, 4),
            _path(rod, "url(#hw-steel)", 1.2),
            _path(flute, "#3d454f", 0, wound, "none"),
            _highlight(edge, pitch * 0.12, 0.85),
            _shank(x, w, top, shank),
        ]
    )


def tie(x: float, w: float, top: int, tail: int, paint: str, base: str) -> list[str]:
    """A cable tie hanging from its head at ``top`` to its pointed ``tail``: a molded strap ``w``
    wide with a toothed track down it, and the ratchet head its tail threads through."""
    neck = top + 24
    strap = (
        f"M{x},{neck} L{x + w},{neck} L{x + w},{tail - 20} L{x + w * 0.68:.1f},{tail} "
        f"L{x + w * 0.32:.1f},{tail} L{x},{tail - 20} Z"
    )
    teeth = " ".join(
        f"M{x + w * 0.28:.1f},{y} h{w * 0.44:.1f}" for y in range(neck + 6, tail - 22, 5)
    )
    track = "#ffffff" if _dark(base) else INK
    head = box(x - 2, top, w + 4, 26, 4)
    slot = box(x + w * 0.24, top + 8, w * 0.52, 9, 1.5)
    return [
        cast(strap, 3, 4),
        _path(strap, paint, 1.6),
        wash(strap, "hw-strap"),
        _line(teeth, 1.5, ' class="teeth" stroke-opacity=".45"', track),
        cast(head, 2, 3),
        _path(head, paint, 1.8),
        wash(head, "hw-strap"),
        wash(head, "hw-roll"),
        _path(slot, _shade(base, 0.6), 1.2, ' class="ratchet"'),
    ]


def _dark(color: str) -> bool:
    """A color too dark for ink marks to show on it."""
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.299 * r + 0.587 * g + 0.114 * b < 80


def magnet(cx: float, cy: float, r: float, paint: str) -> str:
    """A round magnet: a glazed dome in ``paint`` on its ferrite disc, lit and glossy."""
    back, face = disc(cx + 2, cy + 5, r), disc(cx, cy, r)
    gloss = (
        f"M{cx - r * 0.68:.1f},{cy - r * 0.16:.1f} "
        f"Q{cx - r * 0.56:.1f},{cy - r * 0.6:.1f} {cx - r * 0.12:.1f},{cy - r * 0.7:.1f}"
    )
    bounce = (
        f"M{cx + r * 0.1:.1f},{cy + r * 0.84:.1f} "
        f"Q{cx + r * 0.6:.1f},{cy + r * 0.72:.1f} {cx + r * 0.8:.1f},{cy + r * 0.24:.1f}"
    )
    return "".join(
        [
            '<g class="magnet">',
            cast(back, 6, 9),
            _path(back, FERRITE, LW_DETAIL),
            _path(face, paint, LW_DETAIL),
            wash(face, "hw-dome"),
            _highlight(gloss, r * 0.13, 0.85),
            _highlight(bounce, r * 0.05, 0.4),
            "</g>",
        ]
    )


def disc(cx: float, cy: float, r: float) -> str:
    """A circle as a path, for the same reason as :func:`box`."""
    return f"M{cx - r:g},{cy:g} a{r:g},{r:g} 0 1 1 {2 * r:g},0 a{r:g},{r:g} 0 1 1 {-2 * r:g},0 Z"
