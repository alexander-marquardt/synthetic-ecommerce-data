"""Kitchen utensil shapes for the retail drawing kit, split from :mod:`kit_tableware` (#1208).

``kitchen_utensil`` draws one utensil laid corner to corner, a grater, or a set standing in
its pot, lit on its left and shaded on its right. It lives here to keep each retail source
file under its line cap; :mod:`kit_tableware` imports this module, so the shape stays
registered with the rest of the tableware.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import re

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_garments import _dark
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _face, _lit, _rim_ell

STEEL = "#cfd5da"
STEEL_DARK = "#8f989f"
WOOD = "#b8875a"


def _ellipse(
    cx: float, cy: float, rx: float, ry: float, fill: str, width: float = LW, extra: str = ""
) -> str:
    return (
        f'<ellipse{extra} cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
        f'fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'
    )


def _circle(
    cx: float, cy: float, r: float, fill: str, width: float = LW_DETAIL, extra: str = ""
) -> str:
    return (
        f'<circle{extra} cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" '
        f'stroke="{INK}" stroke-width="{width}"/>'
    )


def _shadow(cx: float, cy: float, rx: float) -> str:
    return ground_shadow.ellipse(cx, cy, rx, rx * 0.08)


_D = re.compile(r' d="([^"]+)" fill="(?!none)')
_OVAL = re.compile(
    r'<ellipse[^>]* cx="([^"]+)" cy="([^"]+)" rx="([^"]+)" ry="([^"]+)" fill="(?!none)'
)


def _lit_over(parts: list[str]) -> list[str]:
    """``parts`` with the light laid over each filled path and ellipse (#1208)."""
    out = []
    for part in parts:
        out.append(part)
        if (path := _D.search(part)) is not None:
            out.append(_lit(path[1]))
        elif (oval := _OVAL.match(part)) is not None:
            out.append(_lit(_rim_ell(*map(float, oval.groups()))))
    return out


def _laid(
    parts: list[str], top: float, foot: float, length: float, wide: float = 1.0, across: float = 0.0
) -> str:
    """A long thing drawn upright on x = 0 from ``top`` to ``foot``, laid corner to corner across
    the product area at ``length`` (#1208), ``wide`` times its own width. One whose head is
    ``across`` wide is drawn shorter where that head would leave the area."""
    k = min(length / (foot - top), DIAGONAL / (foot - top + across * wide))
    return (
        f'<g class="laid" transform="translate(200 195) rotate(45) scale({k * wide:.3f} {k:.3f}) '
        f'translate(0 {-(top + foot) / 2:.1f})">{"".join(parts)}</g>'
    )


#: What a long thing laid corner to corner may measure, its length and its width together, and
#: stay on the product area; and the most a short knife is enlarged.
DIAGONAL, KNIFE_LARGEST = 472.0, 1.9

#: How wide a utensil's head is where its corners would leave the product area.
UTENSIL_ACROSS = {"tongs": 104.0, "masher": 80.0, "turner": 76.0, "peeler": 68.0, "spatula": 60.0}
#: Where a short utensil's handle ends, upright: a peeler is stubby.
UTENSIL_FOOT = {"peeler": 220.0, "masher": 270.0, "turner": 290.0, "spatula": 290.0}


def _utensil_handle(x: float, y0: float, y1: float, color: str) -> list[str]:
    """A long handle from the head (``y0``) down to its hanging hole near ``y1``."""
    return [
        _path(
            f"M{x - 7:.1f},{y0:.1f} L{x - 11:.1f},{y1 - 12:.1f} Q{x:.1f},{y1 + 8:.1f} {x + 11:.1f},{y1 - 12:.1f} L{x + 7:.1f},{y0:.1f} Z",
            color,
            extra=' class="handle"',
        ),
        _circle(x, y1 - 14, 3.8, "#fbfaf6", 1.0),
    ]


def _utensil_head(kind: str, x: float, top: float, paint: str) -> tuple[list[str], float]:
    """The working end of one utensil at ``top``; returns it and where the handle starts."""
    if kind == "spatula":
        d = f"M{x - 30:.1f},{top + 6:.1f} Q{x - 30:.1f},{top:.1f} {x - 22:.1f},{top:.1f} L{x + 22:.1f},{top:.1f} Q{x + 30:.1f},{top:.1f} {x + 30:.1f},{top + 6:.1f} L{x + 26:.1f},{top + 82:.1f} Q{x:.1f},{top + 96:.1f} {x - 26:.1f},{top + 82:.1f} Z"
        return [_path(d, paint, extra=' class="head"')], top + 90
    if kind == "turner":
        d = f"M{x - 38:.1f},{top + 6:.1f} L{x + 34:.1f},{top:.1f} L{x + 30:.1f},{top + 86:.1f} Q{x:.1f},{top + 100:.1f} {x - 28:.1f},{top + 88:.1f} Z"
        slots = _line(
            " ".join(
                f"M{x + dx:.1f},{top + 18:.1f} L{x + dx:.1f},{top + 70:.1f}"
                for dx in (-18, -6, 6, 18)
            ),
            4,
        )
        return [_path(d, paint, extra=' class="head"'), slots], top + 92
    if kind in ("ladle", "slotted spoon"):
        r = 40 if kind == "ladle" else 30
        out = [
            _ellipse(
                x,
                top + r * 0.9,
                r,
                r * 0.9 if kind == "ladle" else r * 1.25,
                paint,
                extra=' class="head"',
            )
        ]
        if kind == "ladle":
            out.append(
                _ellipse(
                    x,
                    top + r * 0.55,
                    r * 0.82,
                    r * 0.32,
                    _tint("#888888", 0.6),
                    LW_DETAIL,
                    extra=' fill-opacity=".35"',
                )
            )
        else:
            out += [
                _circle(x + dx, top + 22 + dy, 3.4, "#fbfaf6", 1.0)
                for dx in (-10, 0, 10)
                for dy in (0, 14, 28)
            ]
        return out, top + r * 1.9
    if kind == "whisk":
        loops = "".join(
            _path(
                f"M{x - 5:.1f},{top + 150:.1f} C{x - w:.1f},{top + 70:.1f} {x - w:.1f},{top:.1f} {x:.1f},{top:.1f} C{x + w:.1f},{top:.1f} {x + w:.1f},{top + 70:.1f} {x + 5:.1f},{top + 150:.1f}",
                "none",
                2.4,
                stroke=paint,
            )
            for w in (44, 30, 16)
        )
        return [
            loops,
            _path(
                f"M{x - 6:.1f},{top + 138:.1f} L{x + 6:.1f},{top + 138:.1f} L{x + 7:.1f},{top + 160:.1f} L{x - 7:.1f},{top + 160:.1f} Z",
                STEEL,
            ),
        ], top + 160
    if kind == "masher":
        d = f"M{x - 40:.1f},{top:.1f} L{x + 40:.1f},{top:.1f} L{x + 40:.1f},{top + 14:.1f} L{x - 40:.1f},{top + 14:.1f} Z"
        return [
            _path(d, paint, extra=' class="head"'),
            _line(f"M{x - 36:.1f},{top + 7:.1f} L{x + 36:.1f},{top + 7:.1f}", 1.0),
            *[_circle(x + dx, top + 7, 2.4, "#fbfaf6", 0.8) for dx in range(-30, 31, 10)],
            _path(
                f"M{x - 30:.1f},{top + 14:.1f} Q{x - 26:.1f},{top + 60:.1f} {x - 5:.1f},{top + 80:.1f} L{x + 5:.1f},{top + 80:.1f} Q{x + 26:.1f},{top + 60:.1f} {x + 30:.1f},{top + 14:.1f}",
                "none",
                4,
                stroke=STEEL_DARK,
            ),
        ], top + 80
    if kind == "peeler":
        return [
            _path(
                f"M{x - 34:.1f},{top:.1f} L{x - 26:.1f},{top:.1f} L{x - 4:.1f},{top + 60:.1f} L{x + 4:.1f},{top + 60:.1f} L{x + 26:.1f},{top:.1f} L{x + 34:.1f},{top:.1f} L{x + 10:.1f},{top + 70:.1f} L{x - 10:.1f},{top + 70:.1f} Z",
                paint,
                extra=' class="head"',
            ),
            _path(
                f"M{x - 28:.1f},{top + 8:.1f} L{x + 28:.1f},{top + 8:.1f} L{x + 28:.1f},{top + 18:.1f} L{x - 28:.1f},{top + 18:.1f} Z",
                STEEL,
                LW_DETAIL,
            ),
            _line(f"M{x - 24:.1f},{top + 13:.1f} L{x + 24:.1f},{top + 13:.1f}", 1.0),
        ], top + 66
    if kind == "tongs":
        arm = "M{a:.1f},{t:.1f} L{b:.1f},{u:.1f} L{c:.1f},{u:.1f} L{d:.1f},{t:.1f} Z"
        return [
            _path(arm.format(a=x - 44, b=x - 10, c=x - 2, d=x - 34, t=top, u=top + 200), STEEL),
            _path(arm.format(a=x + 34, b=x + 2, c=x + 10, d=x + 44, t=top, u=top + 200), STEEL),
            _path(
                f"M{x - 52:.1f},{top - 4:.1f} Q{x - 40:.1f},{top - 14:.1f} {x - 28:.1f},{top - 4:.1f} L{x - 30:.1f},{top + 30:.1f} L{x - 48:.1f},{top + 30:.1f} Z",
                paint,
                extra=' class="head"',
            ),
            _path(
                f"M{x + 28:.1f},{top - 4:.1f} Q{x + 40:.1f},{top - 14:.1f} {x + 52:.1f},{top - 4:.1f} L{x + 48:.1f},{top + 30:.1f} L{x + 30:.1f},{top + 30:.1f} Z",
                paint,
            ),
            _path(
                f"M{x - 14:.1f},{top + 140:.1f} L{x + 14:.1f},{top + 140:.1f} L{x + 12:.1f},{top + 210:.1f} L{x - 12:.1f},{top + 210:.1f} Z",
                paint,
            ),
        ], -1
    # a solid spoon
    return [
        _ellipse(x, top + 36, 28, 38, paint, extra=' class="head"'),
        _highlight(
            f"M{x - 14:.1f},{top + 22:.1f} Q{x - 10:.1f},{top + 10:.1f} {x:.1f},{top + 8:.1f}",
            3,
            0.6,
        ),
    ], top + 72


def _grater(paint: str, fill: Fill) -> list[str]:
    """A four-sided box grater: perforated steel sides, a handle and a base in the color."""
    holes = [
        _ellipse(x, y, 4, 2.4, "none", 1.0)
        for x in range(160, 241, 16)
        for y in range(130, 301, 18)
    ]
    parts = [
        *_face("M150,96 L250,96 L264,322 L136,322 Z", STEEL),
        _dark("M226,96 L250,96 L264,322 L240,322 Z", 0.14),
        *holes,
        *_face("M136,316 L264,316 L268,336 L132,336 Z", paint),
        *_face(
            "M170,96 Q170,52 200,52 Q230,52 230,96 L218,96 Q218,66 200,66 Q182,66 182,96 Z",
            paint,
            ' class="handle"',
        ),
    ]
    return [
        _LIT_DEFS,
        _shadow(200, 358, 130),
        f'<g transform="translate(200 195) scale(1.85 1.14) translate(-200 -194)">{"".join(parts)}</g>',
    ]


def _utensil_set(paint: str, fill: Fill) -> list[str]:
    """A pot holding a ladle, a turner, a spoon and a whisk, their heads in the record's color
    like the pot (a darkened head read as grey-taupe on a Cream set, gen#230)."""
    out = []
    for kind, x, top, tilt in (
        ("ladle", 150, 48, -10),
        ("turner", 200, 36, 0),
        ("whisk", 250, 50, 10),
        ("spoon", 226, 70, 5),
    ):
        head, start = _utensil_head(kind, 0, top, paint)
        handle = _utensil_handle(0, start, 300, _shade(fill.base, 0.2))
        out.append(
            f'<g transform="translate({x} 0) rotate({tilt} 0 300)">{"".join(_lit_over(head) + _lit_over(handle))}</g>'
        )
    out += [
        *_face("M100,172 L300,172 L286,338 L114,338 Z", paint, ' class="pot"'),
        _ellipse(200, 172, 100, 14, _shade(fill.base, 0.35), LW),
        _dark("M262,186 L299,184 L286,338 L254,338 Z", 0.12),
        _highlight("M122,200 L130,318", 7, 0.5),
    ]
    return [
        _LIT_DEFS,
        _shadow(200, 358, 150),
        f'<g transform="translate(200 195) scale(1.3 1.06) translate(-200 -187)">{"".join(out)}</g>',
    ]


def kitchen_utensil(paint: str, fill: Fill, label: str | None, kind: str = "spatula",
                    material: str = "silicone") -> list[str]:  # fmt: skip
    """One utensil laid corner to corner (#1208), its head in the record's color: a spatula, a
    slotted turner, a ladle, a slotted spoon, a balloon whisk, a pair of tongs, a masher, a Y
    peeler or a box grater; ``kind="set"`` draws a set standing in its pot. A wooden or stainless
    one draws its handle in that material."""
    if kind == "grater":
        return _grater(paint, fill)
    if kind == "set":
        return _utensil_set(paint, fill)
    mat = material.lower()
    handle = (
        WOOD
        if "wood" in mat or "bamboo" in mat
        else STEEL
        if "stainless" in mat
        else _shade(fill.base, 0.2)
    )
    top = 46.0
    head, start = _utensil_head(kind, 0, top, paint)
    parts, foot = _lit_over(head), 256.0  # the tongs end at their own joint
    if start > 0:
        foot = UTENSIL_FOOT.get(kind, 300.0)
        parts = [*_lit_over(_utensil_handle(0, start - 4, foot, handle)), *parts]
    return [
        _LIT_DEFS,
        _shadow(200, 352, 120),
        _laid(parts, top, foot, 385, 1.2, UTENSIL_ACROSS.get(kind, 0.0)),
    ]


register({"kitchen_utensil": kitchen_utensil})
