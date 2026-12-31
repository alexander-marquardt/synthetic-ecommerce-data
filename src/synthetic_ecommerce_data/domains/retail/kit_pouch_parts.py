"""The light, the seams and the small goods shared by the pouch drawings (gen#1194).

:mod:`kit_pouch_bags`, :mod:`kit_pouch_sets` and :mod:`kit_pouch_cases` draw with these. Every
drawing starts with :func:`stage`, which holds the three gradients its parts are lit by: light from
the left, shade at the right, and a darker foot.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import bag_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_accessories import HARDWARE, _band, _circle, _rect
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

STEEL = "#c3c7cc"
RUBBER = "#33363b"
#: How far short of its cloth's edge a line of :func:`hatch` ends.
INSET = 6.0

_GRADIENTS = (
    ("pouch-side", 'x2="1" y2="0"', ((0, "#ffffff", 0.3), (0.34, "#ffffff", 0.04), (0.62, "#000000", 0.03), (1, "#000000", 0.3))),
    ("pouch-fall", 'x2="0" y2="1"', ((0, "#ffffff", 0.22), (0.3, "#ffffff", 0), (0.66, "#000000", 0), (1, "#000000", 0.24))),
    ("pouch-round", 'x2="1" y2="0"', ((0, "#000000", 0.16), (0.26, "#ffffff", 0.5), (0.52, "#ffffff", 0), (1, "#000000", 0.36))),
)  # fmt: skip


def stage(y: float, rx: float) -> list[str]:
    """The gradients of a drawing, and the shadow it stands on at ``y``."""
    out = []
    for gid, ends, stops in _GRADIENTS:
        marks = "".join(
            f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{opacity:g}"/>'
            for at, color, opacity in stops
        )
        out.append(f'<linearGradient id="{gid}" x1="0" y1="0" {ends}>{marks}</linearGradient>')
    return [*out, light.ground(y, rx)]


def fit(drawn: list[str], scale: float) -> list[str]:
    """``drawn``, after its :func:`stage`, at ``scale`` about the ground: a case that fills its whole
    outline is drawn a little smaller, so it takes up as much of the picture as the bags do."""
    own = len(_GRADIENTS)
    place = f'<g transform="translate({200 * (1 - scale):.1f} {355 * (1 - scale):.1f}) scale({scale:g})">'
    return [*drawn[:own], f"{place}{''.join(drawn[own:])}</g>"]


def named(x: float, y: float, w: float, h: float, label: str | None, size: float) -> list[str]:
    """The label's panel, or nothing for a product that has no label."""
    return _panel(x, y, w, h, label, size) if label else []


def over(d: str, gid: str) -> str:
    """The light of gradient ``gid`` laid over ``d``."""
    return f'<path d="{d}" fill="url(#pouch-{gid})"/>'


def cloth(d: str, paint: str, width: float = 3.0) -> list[str]:
    """``d`` in ``paint``, lit from the left and darker toward its foot."""
    return [_path(d, paint, width), over(d, "side"), over(d, "fall")]


def patch(d: str, paint: str, drop: float = 6) -> list[str]:
    """A pocket or flap laid on a bag: its shadow ``drop`` below it, then the part itself."""
    return [f'<g transform="translate(0 {drop:g})">{_dim(d, 0.24)}</g>', *cloth(d, paint, 2.4)]


def box(x0: float, y0: float, x1: float, y1: float, r: float = 18) -> str:
    """A rounded rectangle as a path."""
    return (
        f"M{x0 + r:g},{y0:g} L{x1 - r:g},{y0:g} Q{x1:g},{y0:g} {x1:g},{y0 + r:g} "
        f"L{x1:g},{y1 - r:g} Q{x1:g},{y1:g} {x1 - r:g},{y1:g} "
        f"L{x0 + r:g},{y1:g} Q{x0:g},{y1:g} {x0:g},{y1 - r:g} "
        f"L{x0:g},{y0 + r:g} Q{x0:g},{y0:g} {x0 + r:g},{y0:g} Z"
    )


def hatch(d: str, angle: float, step: float, shift: float = 0.0) -> str:
    """Parallel lines ``step`` apart at ``angle`` degrees, moved ``shift`` across themselves and cut
    :data:`INSET` short of the convex outline ``d``: the seams of a quilt, the ribs of a waffle, a
    weave."""
    along = (math.cos(math.radians(angle)), math.sin(math.radians(angle)))
    across = (-along[1], along[0])
    poly = light.points(d)
    depth = [x * across[0] + y * across[1] for x, y in poly]
    low, high = min(depth), max(depth)
    out = []
    for i in range(1, int((high - low) / step) + 1):
        at = low + i * step
        if at >= high:
            break
        ends = []
        for j in range(len(poly)):
            a, b = depth[j - 1], depth[j]
            if (a - at) * (b - at) < 0:
                t = (at - a) / (b - a)
                (ax, ay), (bx, by) = poly[j - 1], poly[j]
                ends.append((ax + (bx - ax) * t, ay + (by - ay) * t))
        if len(ends) == 2:
            (ax, ay), (bx, by) = ends
            length = math.hypot(bx - ax, by - ay)
            if length <= 3 * INSET:
                continue
            ux, uy = (bx - ax) / length * INSET, (by - ay) / length * INSET
            ax, ay, bx, by = ax + ux, ay + uy, bx - ux, by - uy
            dx, dy = across[0] * shift, across[1] * shift
            out.append(f"M{ax + dx:.1f},{ay + dy:.1f} L{bx + dx:.1f},{by + dy:.1f}")
    return " ".join(out)


def zipped(d: str, x: float, y: float, teeth: str = HARDWARE) -> list[str]:
    """A zip along ``d``, straight or curved, with its pull hanging at (x, y)."""
    return [_line(d, 11), _line(d, 5, light.ZIP, teeth), *light.pull(x, y)]


def strap(d: str, color: str, width: float) -> list[str]:
    """A webbing strap along ``d`` with a lit edge and its ribs."""
    return [
        *_band(d, color, width),
        _line(d, width * 0.55, ' stroke-dasharray="2 4" stroke-opacity=".28"', "#000000"),
        _highlight(d, 1.8, 0.35),
    ]


def clip(x: float, y: float, w: float = 62, h: float = 44) -> list[str]:
    """A side-release buckle centered on (x, y)."""
    x0, y0 = x - w / 2, y - h / 2
    return [
        _rect(x0, y0, w, h, RUBBER, 8, 2.2),
        _rect(x0 + w * 0.36, y0 + 7, w * 0.28, h - 14, _tint(RUBBER, 0.22), 4, 1.4),
        _line(f"M{x0 + 8:g},{y0 + 9:g} L{x0 + 8:g},{y0 + h - 9:g} M{x0 + w - 8:g},{y0 + 9:g} L{x0 + w - 8:g},{y0 + h - 9:g}", 3),
        _highlight(f"M{x0 + 9:g},{y0 + 5:g} L{x0 + w - 10:g},{y0 + 5:g}", 2.2, 0.55),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# The small goods a set holds, each one ``class="item"`` group standing on ``foot``
# --------------------------------------------------------------------------


def _item(*parts: str) -> str:
    return f'<g class="item">{"".join(parts)}</g>'


def _round(d: str, paint: str, width: float = 2.0) -> list[str]:
    return [_path(d, paint, width), over(d, "round")]


def _slab(x: float, y: float, w: float, h: float, r: float = 5) -> str:
    return box(x, y, x + w, y + h, r)


def bottle(cx: float, foot: float, w: float, h: float, color: str, cap: str) -> str:
    """A bottle of wash: a screw cap, round shoulders and a pale label."""
    top = foot - h
    neck = h * 0.2
    body = (
        f"M{cx - w * 0.22:.1f},{top + neck:.1f} L{cx + w * 0.22:.1f},{top + neck:.1f} "
        f"Q{cx + w / 2:.1f},{top + neck + 4:.1f} {cx + w / 2:.1f},{top + neck + w * 0.42:.1f} "
        f"L{cx + w / 2:.1f},{foot - 6:.1f} Q{cx + w / 2:.1f},{foot:.1f} {cx + w / 2 - 6:.1f},{foot:.1f} "
        f"L{cx - w / 2 + 6:.1f},{foot:.1f} Q{cx - w / 2:.1f},{foot:.1f} {cx - w / 2:.1f},{foot - 6:.1f} "
        f"L{cx - w / 2:.1f},{top + neck + w * 0.42:.1f} Q{cx - w / 2:.1f},{top + neck + 4:.1f} {cx - w * 0.22:.1f},{top + neck:.1f} Z"
    )
    tag = _slab(cx - w / 2 + 1, top + h * 0.48, w - 2, h * 0.32, 1)
    return _item(
        *_round(_slab(cx - w * 0.27, top, w * 0.54, neck + 1, 4), cap),
        _path(body, color, 2.0),
        _path(tag, _tint(color, 0.78), 1.2),
        _line(f"M{cx - w * 0.28:.1f},{top + h * 0.58:.1f} L{cx + w * 0.28:.1f},{top + h * 0.58:.1f} M{cx - w * 0.18:.1f},{top + h * 0.69:.1f} L{cx + w * 0.18:.1f},{top + h * 0.69:.1f}", 2.2, ' stroke-opacity=".5"'),
        over(body, "round"),
    )  # fmt: skip


def tube(cx: float, foot: float, w: float, h: float, color: str, cap: str) -> str:
    """A squeezed tube standing on its cap, crimped flat at the top."""
    top, lid = foot - h, h * 0.17
    body = (
        f"M{cx - w / 2:.1f},{top:.1f} L{cx + w / 2:.1f},{top:.1f} L{cx + w / 2 - 1:.1f},{top + 10:.1f} "
        f"Q{cx + w * 0.46:.1f},{foot - h * 0.4:.1f} {cx + w * 0.36:.1f},{foot - lid:.1f} "
        f"L{cx - w * 0.36:.1f},{foot - lid:.1f} Q{cx - w * 0.46:.1f},{foot - h * 0.4:.1f} {cx - w / 2 + 1:.1f},{top + 10:.1f} Z"
    )
    return _item(
        *_round(body, color),
        _line(f"M{cx - w / 2 + 2:.1f},{top + 9:.1f} L{cx + w / 2 - 2:.1f},{top + 9:.1f}", 1.6),
        _circle(cx, top + h * 0.34, w * 0.2, _tint(color, 0.72), 1.4),
        _line(f"M{cx - w * 0.24:.1f},{top + h * 0.56:.1f} L{cx + w * 0.24:.1f},{top + h * 0.56:.1f} M{cx - w * 0.16:.1f},{top + h * 0.64:.1f} L{cx + w * 0.16:.1f},{top + h * 0.64:.1f}", 2.2, ' stroke-opacity=".5"'),
        *_round(_slab(cx - w * 0.38, foot - lid, w * 0.76, lid, 4), cap),
    )  # fmt: skip


def balm(cx: float, foot: float, w: float, h: float, color: str, lid: str) -> str:
    """A low screw-top tin or jar of balm."""
    return _item(
        *_round(_slab(cx - w * 0.46, foot - h * 0.6, w * 0.92, h * 0.6, 6), color),
        *_round(_slab(cx - w / 2, foot - h, w, h * 0.48, 5), lid),
        _highlight(f"M{cx - w * 0.38:.1f},{foot - h + 5:.1f} L{cx + w * 0.3:.1f},{foot - h + 5:.1f}", 2, 0.7),
    )  # fmt: skip


def stick(cx: float, foot: float, w: float, h: float, shade: str, case: str) -> str:
    """An open lipstick, or a lip balm: the slanted bullet, its gold collar and its case."""
    top = foot - h
    bullet = (
        f"M{cx - w * 0.3:.1f},{top + h * 0.42:.1f} L{cx - w * 0.3:.1f},{top + h * 0.17:.1f} "
        f"Q{cx - w * 0.1:.1f},{top:.1f} {cx + w * 0.3:.1f},{top:.1f} L{cx + w * 0.3:.1f},{top + h * 0.42:.1f} Z"
    )
    return _item(
        *_round(bullet, shade),
        *_round(_slab(cx - w * 0.38, top + h * 0.4, w * 0.76, h * 0.17, 2), HARDWARE),
        *_round(_slab(cx - w / 2, top + h * 0.56, w, h * 0.44, 4), case),
    )


def mascara(cx: float, foot: float, w: float, h: float, color: str) -> str:
    """A closed mascara: a long capped cylinder with a gold ring."""
    top = foot - h
    return _item(
        *_round(_slab(cx - w / 2, top + h * 0.48, w, h * 0.52, 5), color),
        *_round(_slab(cx - w / 2, top, w, h * 0.46, 7), color),
        *_round(_slab(cx - w / 2 - 1, top + h * 0.45, w + 2, h * 0.05, 1), HARDWARE, 1.4),
    )


def compact(cx: float, foot: float, r: float, powder: str, case: str) -> str:
    """An open powder compact: the mirror in its lid behind, the pressed powder in front."""
    pan, lid = foot - r * 0.62, foot - r * 1.72
    glint = f"M{cx - r * 0.55:.1f},{lid + r * 0.2:.1f} L{cx + r * 0.1:.1f},{lid - r * 0.62:.1f} L{cx + r * 0.4:.1f},{lid - r * 0.5:.1f} L{cx - r * 0.3:.1f},{lid + r * 0.42:.1f} Z"
    return _item(
        _circle(cx, lid, r * 0.94, case, 2.2),
        _circle(cx, lid, r * 0.76, "#d5e3ea", 1.6),
        _lit(glint, 0.7),
        f'<ellipse cx="{cx:.1f}" cy="{pan + r * 0.12:.1f}" rx="{r:.1f}" ry="{r * 0.5:.1f}" fill="{_shade(case, 0.3)}" stroke="{INK}" stroke-width="2"/>',
        f'<ellipse cx="{cx:.1f}" cy="{pan:.1f}" rx="{r:.1f}" ry="{r * 0.5:.1f}" fill="{case}" stroke="{INK}" stroke-width="2"/>',
        f'<ellipse cx="{cx:.1f}" cy="{pan:.1f}" rx="{r * 0.78:.1f}" ry="{r * 0.36:.1f}" fill="{powder}" stroke="{INK}" stroke-width="1.4"/>',
        f'<ellipse cx="{cx:.1f}" cy="{pan:.1f}" rx="{r * 0.78:.1f}" ry="{r * 0.36:.1f}" fill="url(#pouch-side)"/>',
        _line(f"M{cx - r * 0.4:.1f},{pan + r * 0.1:.1f} Q{cx:.1f},{pan - r * 0.2:.1f} {cx + r * 0.4:.1f},{pan + r * 0.1:.1f}", 1.6, ' stroke-opacity=".5"', _shade(powder, 0.3)),
    )  # fmt: skip


def pads(x: float, foot: float, w: float, h: float, color: str) -> str:
    """A soft pack of maternity pads: a pillow of film, sealed at both ends, a pad on its front."""
    y = foot - h
    pack = (
        f"M{x:.1f},{y + 4:.1f} Q{x + w / 2:.1f},{y - 4:.1f} {x + w:.1f},{y + 4:.1f} L{x + w:.1f},{foot - 2:.1f} "
        f"Q{x + w / 2:.1f},{foot + 2:.1f} {x:.1f},{foot - 2:.1f} Z"
    )
    pad = _slab(x + w * 0.28, y + h * 0.2, w * 0.44, h * 0.6, w * 0.2)
    return _item(
        *cloth(pack, color, 2),
        _line(f"M{x + 7:.1f},{y + 5:.1f} L{x + 7:.1f},{foot - 3:.1f} M{x + w - 7:.1f},{y + 5:.1f} L{x + w - 7:.1f},{foot - 3:.1f}", 1.4, ' stroke-opacity=".6"'),
        _path(pad, "#ffffff", 1.6),
        _line(_slab(x + w * 0.34, y + h * 0.27, w * 0.32, h * 0.46, w * 0.15), 1.2, ' stroke-dasharray="3 3" stroke-opacity=".6"'),
    )  # fmt: skip
