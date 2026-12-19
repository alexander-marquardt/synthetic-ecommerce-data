"""Tableware and kitchen utensil shapes for the retail drawing kit (gen#198).

Each kind of the tableware rows (:mod:`tableware_rows`) has its own flat drawing in the
kit's house style: outlines in the kit's ink, the record's fill (color and pattern) on
the product's main surface, so a shopper tells a plate from a bowl, a fork from a spoon
and a chef's knife from a bread knife at thumbnail size.

==============  ==================================================  =======================
shape           draws                                               params
==============  ==================================================  =======================
plate           a plate seen from well above, its rim and well,     kind, diameter, finish
                over a dimension line
bowl            a deep bowl, its rim showing the inside             kind
cutlery_piece   one piece laid corner to corner, or a set side by   piece, handle, count, edge,
                side in its case; ``upright`` on a pack's card      upright
kitchen_knife   a knife laid corner to corner by its dimension      kind, blade, blade_max
                line; a block set draws the block and its handles
drinking_glass  a glass in the record's tint: stemmed or tumbler    kind
kitchen_utensil one utensil laid corner to corner, a grater or a    kind, material
                set in its pot standing
chopping_board  a board from above its front edge, a hanging hole   material, groove
grill_press     a cast-iron steak weight: a ribbed slab under a     --
                wooden bar handle
colander        a perforated bowl on a foot ring, with handles      material
==============  ==================================================  =======================

Each is lit on its left, shaded on its right and stands on a ground shadow (#1208).

Every params value is a string, as a style row's ``params`` carry it, and every param has
a default, so each shape also draws bare (as a motif does).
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
from synthetic_ecommerce_data.domains.retail.kit_home import _dim
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _face, _lit, _rim_ell

STEEL = "#cfd5da"
STEEL_DARK = "#8f989f"
WOOD = "#b8875a"
WOOD_DARK = "#7d5634"
BLACK = "#2f2f35"


def _num(value: str, default: float) -> float:
    """The number at the head of a param ("27", "27 cm"), else ``default``."""
    try:
        return float(str(value).split()[0])
    except (ValueError, IndexError):
        return default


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


# --------------------------------------------------------------------------
# Plates and bowls
# --------------------------------------------------------------------------

#: Plate kind -> (well radius as a share of the rim's, the view's squash, an oval's stretch).
PLATE_KINDS = {
    "dinner": (0.68, 0.8, 1.0),
    "side": (0.66, 0.8, 1.0),
    "pasta": (0.56, 0.82, 1.0),
    "serving platter": (0.74, 0.74, 1.0),
}
#: The smallest and widest plate, in cm, and half the width each is drawn (#1208): a small plate
#: is a little narrower than a wide one, and still holds half of the product area.
PLATE_CM, PLATE_RX = (20.0, 36.0), (160.0, 170.0)


def _plate_rx(cm: float) -> float:
    """Half the width a plate ``cm`` across is drawn."""
    (c0, c1), (r0, r1) = PLATE_CM, PLATE_RX
    return r0 + (r1 - r0) * (min(max(cm, c0), c1) - c0) / (c1 - c0)


def plate(paint: str, fill: Fill, label: str | None, kind: str = "dinner", diameter: str = "27",
          finish: str = "") -> list[str]:  # fmt: skip
    """A plate seen from well above: the rim in the fill, the well a shade inside it, lit on its
    left and shaded on its right (#1208).

    A small plate draws a little narrower than a large one (``_plate_rx``), and the dimension
    line under it names the size. A pasta plate's well is deep (its inner wall shows); a serving
    platter is an oval. A ``rim band`` finish draws a dark band round the edge."""
    well, squash, _ = PLATE_KINDS.get(kind, PLATE_KINDS["dinner"])
    cm = _num(diameter, 27.0)
    rx = _plate_rx(cm)
    ry = rx * squash
    cx, cy = 200.0, 36 + ry
    out = [
        f"<defs>{_LIT_DEFS}</defs>",
        _shadow(cx, cy + ry + 14, rx * 0.95),
        _ellipse(cx, cy + 10, rx * 0.98, ry * 0.98, _shade(fill.base, 0.25)),
        _ellipse(cx, cy, rx, ry, paint, extra=' class="rim"'),
        _lit(_rim_ell(cx, cy, rx, ry)),
    ]
    if "band" in finish.lower():
        out.append(
            _ellipse(cx, cy, rx * 0.94, ry * 0.94, "none", 6,
                     extra=f' stroke-opacity=".9" style="stroke:{_shade(fill.base, 0.55)}"')
        )  # fmt: skip
    wy = cy + (6 if kind == "pasta" else 2)
    out += [
        _ellipse(
            cx, wy, rx * well, ry * well, _tint(fill.base, 0.35), LW_DETAIL, extra=' class="well"'
        ),
        _lit(_rim_ell(cx, wy, rx * well, ry * well)),
    ]
    if kind == "pasta":  # the deep well's far wall in shadow
        out.append(
            _dark(
                f"M{cx - rx * well:.1f},{wy:.1f} A{rx * well:.1f},{ry * well:.1f} 0 0 1 {cx + rx * well:.1f},{wy:.1f} "
                f"A{rx * well:.1f},{ry * well * 0.72:.1f} 0 0 0 {cx - rx * well:.1f},{wy:.1f} Z",
                0.16,
            )
        )
    out.append(
        _highlight(
            f"M{cx - rx * 0.84:.1f},{cy - ry * 0.16:.1f} Q{cx - rx * 0.72:.1f},{cy - ry * 0.68:.1f} {cx - rx * 0.24:.1f},{cy - ry * 0.83:.1f}",
            6,
            0.6,
        )
    )
    out += _dim(cx - rx, cy + ry + 30, cx + rx, cy + ry + 30, f"{cm:g} cm")
    return out


#: Bowl kind -> (half the rim's width, depth, half the foot's width, half the rim's depth on the sheet).
BOWL_KINDS = {
    "cereal": (158, 178, 72, 82),
    "soup": (156, 172, 66, 88),
    "pasta": (168, 152, 84, 118),
    "salad": (168, 182, 86, 88),
    "serving": (170, 184, 92, 92),
    "mixing": (150, 234, 78, 74),
}


def bowl(paint: str, fill: Fill, label: str | None, kind: str = "cereal") -> list[str]:
    """A bowl seen from above at an angle: the outside in the fill, lit on its left and shaded
    on its right, the rim's ellipse showing the inside a shade lighter (#1208). Each kind has its
    own width and depth; a soup bowl swells, a mixing bowl is deep and has a pouring lip."""
    w, h, foot, ry = BOWL_KINDS.get(kind, BOWL_KINDS["cereal"])
    cx = 200.0
    top = 195 - (h + 12 - ry) / 2
    bottom = top + h
    swell = 1.08 if kind == "soup" else 1.0
    body = (
        f"M{cx - w:.1f},{top:.1f} C{cx - w * swell:.1f},{top + h * 0.7:.1f} {cx - foot - 34:.1f},{bottom:.1f} {cx - foot:.1f},{bottom:.1f} "
        f"L{cx + foot:.1f},{bottom:.1f} C{cx + foot + 34:.1f},{bottom:.1f} {cx + w * swell:.1f},{top + h * 0.7:.1f} {cx + w:.1f},{top:.1f} Z"
    )
    out = [
        f"<defs>{_LIT_DEFS}</defs>",
        _shadow(cx, bottom + 16, w * 0.85),
        _path(
            f"M{cx - foot:.1f},{bottom - 2:.1f} L{cx - foot + 6:.1f},{bottom + 12:.1f} L{cx + foot - 6:.1f},{bottom + 12:.1f} L{cx + foot:.1f},{bottom - 2:.1f} Z",
            _shade(fill.base, 0.25),
        ),
    ]
    if kind == "mixing":  # the pouring lip on the right of the rim
        out.append(
            _path(
                f"M{cx + w - 14:.1f},{top - 26:.1f} Q{cx + w + 26:.1f},{top - 14:.1f} {cx + w + 22:.1f},{top + 2:.1f} Q{cx + w + 4:.1f},{top + 20:.1f} {cx + w - 4:.1f},{top + 24:.1f} Z",
                paint,
            )
        )
    out += [
        *_face(body, paint, ' class="bowl"'),
        _ellipse(cx, top, w, ry, _tint(fill.base, 0.4)),
        _lit(_rim_ell(cx, top, w, ry)),
        _dark(
            f"M{cx - w + 6:.1f},{top:.1f} A{w - 6:.1f},{ry - 4:.1f} 0 0 1 {cx + w - 6:.1f},{top:.1f} A{w - 6:.1f},{ry * 0.55:.1f} 0 0 0 {cx - w + 6:.1f},{top:.1f} Z",
            0.14,
        ),
        _highlight(
            f"M{cx - w * 0.88:.1f},{top + h * 0.34:.1f} Q{cx - w * 0.8:.1f},{top + h * 0.64:.1f} {cx - w * 0.56:.1f},{top + h * 0.84:.1f}",
            7,
            0.5,
        ),
    ]
    return out


# --------------------------------------------------------------------------
# Cutlery and knives
# --------------------------------------------------------------------------

#: A cutlery set's case and its lining.
CASE, LINING = "#4a3a30", "#e9e2d0"
#: Cutlery piece -> (its head, its length on the sheet, the head's size).
PIECES = {
    "dinner knife": ("knife", 290, 1.0),
    "steak knife": ("steak", 280, 1.0),
    "steak knife and fork": ("steak", 280, 1.0),
    "dinner fork": ("fork", 285, 1.0),
    "dessert spoon": ("spoon", 255, 0.9),
    "teaspoon": ("spoon", 200, 0.68),
    "serving spoon": ("spoon", 310, 1.2),
}


def _cutlery_head(head: str, top: float, s: float, metal: str, edge: str = "serrated") -> list[str]:
    """The working end of one piece, its tip at ``top``, centered on x = 0."""
    if head == "fork":
        w, tine = 19 * s, 56 * s
        d = f"M{-w:.1f},{top + 6:.1f}"
        xs = [-w + i * (2 * w) / 7 for i in range(8)]
        for i in range(0, 8, 2):
            d += f" L{xs[i]:.1f},{top:.1f} L{xs[i + 1]:.1f},{top:.1f} L{xs[i + 1]:.1f},{top + tine:.1f}"
            if i + 2 < 8:
                d += f" L{xs[i + 2]:.1f},{top + tine:.1f}"
        d += f" L{w:.1f},{top + tine + 22 * s:.1f} Q{w:.1f},{top + tine + 46 * s:.1f} 6,{top + tine + 62 * s:.1f} L-6,{top + tine + 62 * s:.1f} Q{-w:.1f},{top + tine + 46 * s:.1f} {-w:.1f},{top + tine + 22 * s:.1f} Z"
        return [_path(d, metal)]
    if head == "spoon":
        rx, ry = 22 * s, 36 * s
        return [
            _path(
                f"M-6,{top + ry * 1.7:.1f} L-5,{top + ry * 2.3:.1f} L5,{top + ry * 2.3:.1f} L6,{top + ry * 1.7:.1f} Z",
                metal,
            ),
            _ellipse(0, top + ry, rx, ry, metal),
            _ellipse(
                0,
                top + ry * 0.95,
                rx * 0.72,
                ry * 0.75,
                "none",
                LW_DETAIL,
                extra=' stroke-opacity=".45"',
            ),
            _highlight(
                f"M{-rx * 0.6:.1f},{top + ry * 0.7:.1f} Q{-rx * 0.5:.1f},{top + ry * 0.25:.1f} {-rx * 0.1:.1f},{top + ry * 0.15:.1f}",
                3,
                0.8,
            ),
        ]
    if head == "steak" and edge == "straight":  # a plain pointed blade, no teeth
        return [
            _path(
                f"M2,{top:.1f} Q12,{top + 40:.1f} 11,{top + 140:.1f} L-11,{top + 140:.1f} L-11,{top + 30:.1f} Q-8,{top + 14:.1f} 2,{top:.1f} Z",
                metal,
            ),
            _highlight(f"M-5,{top + 34:.1f} L-5,{top + 128:.1f}", 3, 0.7),
        ]
    if head == "steak":
        teeth = " ".join(f"L{-11 + (i % 2) * 4:.1f},{top + 30 + i * 8:.1f}" for i in range(14))
        return [
            _path(
                f"M2,{top:.1f} Q12,{top + 40:.1f} 11,{top + 140:.1f} L-11,{top + 140:.1f} L-11,{top + 30:.1f} {teeth} L-11,{top + 140:.1f} L-11,{top + 30:.1f} Q-8,{top + 14:.1f} 2,{top:.1f} Z",
                metal,
            )
        ]
    return [  # a dinner knife: a rounded tip, a straight back
        _path(
            f"M-3,{top:.1f} Q12,{top + 10:.1f} 12,{top + 40:.1f} L11,{top + 140:.1f} L-10,{top + 140:.1f} L-10,{top + 12:.1f} Q-10,{top:.1f} -3,{top:.1f} Z",
            metal,
        ),
        _highlight(f"M-4,{top + 18:.1f} L-4,{top + 128:.1f}", 3, 0.7),
    ]


def _cutlery_handle(handle: str, y0: float, y1: float, paint: str, fill: Fill) -> list[str]:
    """The handle from the neck (``y0``) to the end (``y1``), centered on x = 0."""
    d = f"M-6,{y0:.1f} L-13,{y1 - 14:.1f} Q-13,{y1:.1f} 0,{y1:.1f} Q13,{y1:.1f} 13,{y1 - 14:.1f} L6,{y0:.1f} Z"
    if handle == "wooden":
        return [
            _path(d, WOOD, extra=' class="handle"'),
            _line(
                f"M-4,{y0 + 30:.1f} Q-1,{(y0 + y1) / 2:.1f} -5,{y1 - 20:.1f} M4,{y0 + 40:.1f} Q7,{(y0 + y1) / 2 + 10:.1f} 3,{y1 - 14:.1f}",
                1.2,
                stroke=WOOD_DARK,
            ),
            _circle(0, y0 + 26, 2.6, STEEL, 0.8),
            _circle(0, y1 - 22, 2.6, STEEL, 0.8),
        ]
    out = [
        _path(d, paint, extra=' class="handle"'),
        _highlight(f"M-6,{y0 + 14:.1f} L-9,{y1 - 18:.1f}", 3, 0.5),
    ]
    if handle == "hammered":
        out += [
            _circle(
                -3 + 6 * (i % 2), y0 + 18 + i * 11, 2.6, "none", 0.9, extra=' stroke-opacity=".55"'
            )
            for i in range(int((y1 - y0 - 30) / 11))
        ]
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


def _cutlery_parts(
    h: str, ln: float, sc: float, handle: str, paint: str, fill: Fill, edge: str
) -> list[str]:
    """One whole piece upright on x = 0, its foot at y = 340, lit down its left side."""
    top = 340.0 - ln
    neck = top + (
        140 if h in ("knife", "steak") else 56 * sc + 62 * sc if h == "fork" else 36 * sc * 2.3
    )
    return [
        *_lit_over(_cutlery_head(h, top, sc, paint, edge)),
        *_lit_over(_cutlery_handle(handle, neck, 340.0, paint, fill)),
    ]


def cutlery_piece(paint: str, fill: Fill, label: str | None, piece: str = "dinner fork",
                  handle: str = "plain", count: str = "1",
                  edge: str = "serrated", upright: str = "") -> list[str]:  # fmt: skip
    """One piece of cutlery laid corner to corner, in the record's finish; a set lies side by
    side in its open case, ``count`` pieces in all (#1208).

    The piece's head (tines, a spoon's bowl, a rounded or a serrated pointed blade) and
    its length tell the pieces apart. A wooden handle is wood with two rivets; a hammered one
    carries its dimples. A steak knife's ``edge`` is serrated (teeth) or straight (plain). A
    ``steak knife and fork`` set lays its knives and forks alternately. ``upright`` set stands
    the one piece up, as a pack's card holds it."""
    head, length, s = PIECES.get(piece, PIECES["dinner fork"])
    n = max(1, min(int(_num(count, 1)), 12))
    defs = f"<defs>{_LIT_DEFS}</defs>"
    if n == 1:
        parts = [
            '<g class="piece">',
            *_cutlery_parts(head, length, s, handle, paint, fill, edge),
            "</g>",
        ]
        if upright:
            return [defs, f'<g transform="translate(200 0)">{"".join(parts)}</g>']
        return [
            defs,
            _shadow(200, 352, 120),
            _laid(parts, 340 - length, 340, 380 + (length - 200) * 0.3, 1.15),
        ]
    out = [
        *_face(
            "M44,30 L356,30 Q368,30 368,42 L368,344 Q368,356 356,356 L44,356 Q32,356 32,344 L32,42 Q32,30 44,30 Z",
            CASE,
        ),
        *_face("M50,46 L350,46 L350,340 L50,340 Z", LINING),
    ]
    pitch = 292 / n
    wide = min(1.5, pitch / 27)
    for i in range(n):
        h, ln, sc = (
            ("fork", 285, 1.0) if piece == "steak knife and fork" and i % 2 else (head, length, s)
        )
        parts = _cutlery_parts(h, ln, sc, handle, paint, fill, edge)
        out.append(
            f'<g class="piece" transform="translate({54 + pitch * (i + 0.5):.1f} -6) scale({wide:.3f} 1)">{"".join(parts)}</g>'
        )
    out.append(
        _path("M50,206 L350,206 L350,222 L50,222 Z", CASE, LW_DETAIL, extra=' fill-opacity=".85"')
    )
    return [
        defs,
        _shadow(200, 348, 145),
        f'<g class="case" transform="translate(200 193) scale(.9) translate(-200 -193)">{"".join(out)}</g>',
    ]


#: Kitchen knife kind -> (blade height at the heel, the tip's shape, a serrated edge).
KNIFE_KINDS = {
    "chef's": (60, "curve", False),
    "santoku": (54, "sheep", False),
    "bread": (36, "round", True),
    "paring": (30, "point", False),
    "carving": (34, "point", False),
    "utility": (34, "point", False),
}
#: Sheet units per cm of blade: a 25 cm blade and its handle fill the width.
KNIFE_SCALE = 9.6
#: What a long thing laid corner to corner may measure, its length and its width together, and
#: stay on the product area; and the most a short knife is enlarged.
DIAGONAL, KNIFE_LARGEST = 472.0, 1.9
#: A knife's dimension line, below its edge, and what the line and its chip take there.
KNIFE_DIM, KNIFE_BELOW = 26, 36


def _knife(x0: float, y: float, kind: str, blade_cm: float, paint: str, fill: Fill) -> list[str]:
    """One knife lying flat, its handle's end at ``x0`` and its edge's heel at ``y``."""
    h, tip, serrated = KNIFE_KINDS.get(kind, KNIFE_KINDS["chef's"])
    bl = blade_cm * KNIFE_SCALE
    hx = x0 + 104  # the bolster
    end = hx + 12 + bl
    spine = y - h
    if tip == "curve":
        blade = f"M{hx + 12:.1f},{spine:.1f} L{end - bl * 0.25:.1f},{spine + 4:.1f} Q{end - 10:.1f},{spine + h * 0.45:.1f} {end:.1f},{y - h * 0.15:.1f} Q{end - bl * 0.3:.1f},{y + 4:.1f} {hx + 12:.1f},{y:.1f} Z"
    elif tip == "sheep":
        blade = f"M{hx + 12:.1f},{spine:.1f} L{end - bl * 0.3:.1f},{spine:.1f} Q{end:.1f},{spine + 6:.1f} {end:.1f},{y - 4:.1f} L{hx + 12:.1f},{y:.1f} Z"
    elif tip == "round":
        blade = f"M{hx + 12:.1f},{spine:.1f} L{end - 14:.1f},{spine:.1f} Q{end:.1f},{spine + 2:.1f} {end:.1f},{y - h / 2:.1f} Q{end:.1f},{y:.1f} {end - 14:.1f},{y:.1f} L{hx + 12:.1f},{y:.1f} Z"
    else:
        blade = f"M{hx + 12:.1f},{spine:.1f} L{end - bl * 0.35:.1f},{spine:.1f} Q{end - bl * 0.1:.1f},{spine + h * 0.3:.1f} {end:.1f},{y - h * 0.25:.1f} Q{end - bl * 0.4:.1f},{y + 2:.1f} {hx + 12:.1f},{y:.1f} Z"
    out = [
        '<g class="knife">',
        *_face(blade, STEEL),
        _highlight(
            f"M{hx + 22:.1f},{spine + 7:.1f} L{end - bl * 0.4:.1f},{spine + 7:.1f}", 3, 0.75
        ),
    ]
    if serrated:
        out.append(
            _line(
                " ".join(
                    f"M{x:.1f},{y:.1f} Q{x + 5:.1f},{y - 7:.1f} {x + 10:.1f},{y:.1f}"
                    for x in range(int(hx + 16), int(end - 22), 10)
                ),
                1.2,
            )
        )
    if tip == "sheep":  # the hollow-ground dimples of a santoku
        out += [
            _ellipse(x, y - 12, 5, 3, "none", 1.1, extra=' stroke-opacity=".6"')
            for x in range(int(hx + 34), int(end - 50), 26)
        ]
    out += [
        _path(
            f"M{hx:.1f},{y - h * 0.62 - 6:.1f} L{hx + 14:.1f},{spine - 2:.1f} L{hx + 14:.1f},{y + 2:.1f} L{hx:.1f},{y + 4:.1f} Z",
            STEEL_DARK,
        ),
        *_face(
            f"M{x0:.1f},{y - 26:.1f} Q{x0 - 4:.1f},{y - 8:.1f} {x0 + 6:.1f},{y + 6:.1f} L{hx:.1f},{y + 4:.1f} L{hx:.1f},{y - h * 0.62 - 6:.1f} Q{x0 + 50:.1f},{y - 34:.1f} {x0:.1f},{y - 26:.1f} Z",
            paint,
            ' class="handle"',
        ),
        *[_circle(x0 + 26 + i * 28, y - 12, 3.4, STEEL, 1.0) for i in range(3)],
        "</g>",
    ]
    return out


def kitchen_knife(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "chef's",
    blade: str = "20",
    blade_max: str = "",
) -> list[str]:
    """A kitchen knife laid corner to corner (#1208), the handle in the record's color.

    A chef's knife has a deep curved blade, a santoku a sheepsfoot tip and dimples, a
    bread knife a long serrated edge with a round end, a paring knife a short point. The
    dimension line names the blade's length, or the range ``blade``-``blade_max`` when the
    style is sold in several (one image serves every length). ``kind="block"`` draws a knife block set."""
    if kind == "block":
        return _knife_block(paint, fill)
    cm = _num(blade, 20.0)
    bl = cm * KNIFE_SCALE
    h = KNIFE_KINDS.get(kind, KNIFE_KINDS["chef's"])[0]
    # a paring knife's short line would hide under "8 cm blade": its chip says "8 cm"
    hi = _num(blade_max, cm) if blade_max else cm
    span = f"{cm:g}-{hi:g}" if hi != cm else f"{cm:g}"
    text = f"{span} cm blade" if 10 + 7 * len(f"{span} cm blade") + 20 <= bl else f"{span} cm"
    k = min((DIAGONAL + 60) / (116 + bl + h + KNIFE_BELOW), KNIFE_LARGEST)
    parts = [*_knife(0, 0, kind, cm, paint, fill), *_dim(116, KNIFE_DIM, 116 + bl, KNIFE_DIM, text)]
    return [
        f"<defs>{_LIT_DEFS}</defs>",
        _shadow(200, 352, 130),
        f'<g class="laid" transform="translate(200 195) rotate(-44) scale({k:.3f}) '
        f'translate({-(116 + bl) / 2:.1f} {(h - KNIFE_BELOW) / 2:.1f})">{"".join(parts)}</g>',
    ]


def _knife_block(paint: str, fill: Fill) -> list[str]:
    """An angled block in the record's color with five handles of rising size."""
    out = []
    for i, (x, w) in enumerate(((150, 22), (182, 24), (214, 26), (246, 24), (276, 20))):
        y = 120 - i * 6 + (i % 2) * 14
        out += _face(
            f"M{x - w / 2:.1f},{y + 70:.1f} L{x - w / 2 - 22:.1f},{y:.1f} Q{x - 22:.1f},{y - 14:.1f} {x + w / 2 - 22:.1f},{y:.1f} L{x + w / 2:.1f},{y + 70:.1f} Z",
            BLACK,
            ' class="handle"',
        )
        out.append(_circle(x - 15, y + 30, 2.6, STEEL, 0.8))
    out += [
        *_face("M110,178 L290,150 L330,336 L136,340 Z", paint, ' class="block"'),
        _dark("M290,150 L330,336 L300,338 L268,156 Z", 0.18),
        _line("M126,250 L300,236 M132,296 L314,288", 1.2),
        _highlight("M126,196 L148,322", 5, 0.4),
    ]
    return [
        f"<defs>{_LIT_DEFS}</defs>",
        _shadow(200, 354, 150),
        f'<g transform="translate(200 195) scale(1.36 1.3) translate(-218 -216)">{"".join(out)}</g>',
    ]


# --------------------------------------------------------------------------
# Glassware
# --------------------------------------------------------------------------


def _bowl_glass(
    cx: float, top: float, w: float, h: float, stem_to: float, foot: float, flare: float
) -> tuple[str, str, str]:
    """A stemmed glass's bowl, stem and foot paths: ``w`` half the rim, ``h`` the bowl's depth."""
    bowl_d = (
        f"M{cx - w:.1f},{top:.1f} C{cx - w * flare:.1f},{top + h * 0.7:.1f} {cx - 10:.1f},{top + h:.1f} {cx - 4:.1f},{top + h + 6:.1f} "
        f"L{cx + 4:.1f},{top + h + 6:.1f} C{cx + 10:.1f},{top + h:.1f} {cx + w * flare:.1f},{top + h * 0.7:.1f} {cx + w:.1f},{top:.1f} Z"
    )
    stem = f"M{cx - 4:.1f},{top + h + 4:.1f} L{cx - 4:.1f},{stem_to:.1f} L{cx + 4:.1f},{stem_to:.1f} L{cx + 4:.1f},{top + h + 4:.1f} Z"
    foot_d = f"M{cx - foot:.1f},{stem_to + 8:.1f} Q{cx:.1f},{stem_to - 10:.1f} {cx + foot:.1f},{stem_to + 8:.1f} Q{cx:.1f},{stem_to + 18:.1f} {cx - foot:.1f},{stem_to + 8:.1f} Z"
    return bowl_d, stem, foot_d


#: Stemmed glass kind -> (half the rim, bowl depth, how far the bowl swells past the rim).
STEMMED = {"wine": (96, 168, 1.14), "champagne flute": (48, 214, 1.1), "gin": (128, 150, 1.12)}
#: Tumbler kind -> (half the rim, half the base, height).
TUMBLERS = {"highball": (92, 80, 292), "tumbler": (150, 130, 250), "beer": (94, 76, 292)}


def drinking_glass(
    paint: str, fill: Fill, label: str | None, kind: str = "wine", ribbed: str = ""
) -> list[str]:
    """A glass in the record's tint, its outline in ink, lit on its left and shaded on its right
    (#1208): a stemmed wine glass, a tall flute or a balloon gin glass, or a highball, a
    heavy-based tumbler or a pint glass. ``ribbed`` set draws vertical ribs down a tumbler's
    body (gen#230)."""
    cx = 200.0
    glaze = ' class="glass" fill-opacity=".55"'
    rim_tint = _tint(fill.base, 0.6)
    defs = f"<defs>{_LIT_DEFS}</defs>"
    if kind in STEMMED:
        w, h, flare = STEMMED[kind]
        top = 50.0 if kind != "gin" else 58.0
        stem_to = 340.0
        bowl_d, stem, foot_d = _bowl_glass(
            cx, top, w, h, stem_to, 92 if kind != "champagne flute" else 66, flare
        )
        return [
            defs,
            _shadow(cx, stem_to + 14, 80),
            *_face(foot_d, paint, glaze),
            *_face(stem, paint, glaze),
            *_face(bowl_d, paint, glaze),
            _ellipse(cx, top, w, w * 0.18, rim_tint, LW_DETAIL),
            _highlight(
                f"M{cx - w * 0.78:.1f},{top + 26:.1f} Q{cx - w * 0.84:.1f},{top + h * 0.45:.1f} {cx - w * 0.44:.1f},{top + h * 0.8:.1f}",
                7,
                0.75,
            ),
        ]
    if kind == "carafe":  # a wine carafe: a wide base, a narrow neck and a flared lip (gen#449)
        body = "M66,342 Q14,226 148,166 L166,110 L154,44 L246,44 L234,110 L252,166 Q386,226 334,342 Q200,362 66,342 Z"
        return [
            defs,
            _shadow(cx, 354, 140),
            *_face(body, paint, glaze),
            _path(
                "M50,254 Q200,284 350,254 Q356,300 334,342 Q200,362 66,342 Q44,300 50,254 Z",
                _shade(fill.base, 0.12),
                LW_DETAIL,
                extra=' fill-opacity=".35"',
            ),
            _ellipse(cx, 44, 46, 9, rim_tint, LW_DETAIL),
            _highlight("M76,262 Q84,216 138,192", 8, 0.75),
        ]
    w, base, height = TUMBLERS.get(kind, TUMBLERS["tumbler"])
    bottom = 344.0
    top = bottom - height
    rim, foot = w * 0.2, base * 0.12
    curve = f"Q{cx:.1f},{bottom + foot:.1f} {cx + base:.1f},{bottom:.1f}"
    if kind == "beer":  # a nonic pint: the bulge a little below the rim
        body = f"M{cx - w:.1f},{top:.1f} L{cx - w - 9:.1f},{top + 44:.1f} L{cx - w + 3:.1f},{top + 66:.1f} L{cx - base:.1f},{bottom:.1f} {curve} L{cx + w - 3:.1f},{top + 66:.1f} L{cx + w + 9:.1f},{top + 44:.1f} L{cx + w:.1f},{top:.1f} Z"
    else:
        body = f"M{cx - w:.1f},{top:.1f} L{cx - base:.1f},{bottom:.1f} {curve} L{cx + w:.1f},{top:.1f} Z"
    thick = 34 if kind == "tumbler" else 18
    ribs = []
    if ribbed:
        ribs = [
            _line(
                " ".join(
                    f"M{cx - w + 2 * w * t:.1f},{top + 22:.1f} "
                    f"L{cx - base + 2 * base * t:.1f},{bottom - thick - 4:.1f}"
                    for t in (0.14, 0.26, 0.38, 0.5, 0.62, 0.74, 0.86)
                ),
                1.6,
                extra=' class="ribs" stroke-opacity=".6"',
            )
        ]
    return [
        defs,
        _shadow(cx, bottom + 10, w + 6),
        *_face(body, paint, glaze),
        _path(
            f"M{cx - base - 1:.1f},{bottom - thick:.1f} Q{cx:.1f},{bottom - thick + foot:.1f} {cx + base + 1:.1f},{bottom - thick:.1f} L{cx + base:.1f},{bottom:.1f} Q{cx:.1f},{bottom + foot:.1f} {cx - base:.1f},{bottom:.1f} Z",
            _shade(fill.base, 0.15),
            LW_DETAIL,
            extra=' fill-opacity=".7"',
        ),
        _ellipse(cx, top, w, rim, rim_tint, LW_DETAIL),
        *ribs,
        _highlight(
            f"M{cx - w * 0.76:.1f},{top + rim + 12:.1f} L{cx - base * 0.76:.1f},{bottom - thick - 12:.1f}",
            9,
            0.7,
        ),
    ]


# --------------------------------------------------------------------------
# Kitchen utensils
# --------------------------------------------------------------------------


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
        f"<defs>{_LIT_DEFS}</defs>",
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
        f"<defs>{_LIT_DEFS}</defs>",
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
        f"<defs>{_LIT_DEFS}</defs>",
        _shadow(200, 352, 120),
        _laid(parts, top, foot, 385, 1.2, UTENSIL_ACROSS.get(kind, 0.0)),
    ]


# --------------------------------------------------------------------------
# Boards and colanders
# --------------------------------------------------------------------------


def chopping_board(
    paint: str, fill: Fill, label: str | None, material: str = "wood", groove: str = ""
) -> list[str]:
    """A board seen from above its front edge, the edge showing and a hanging hole (#1208): wood
    has a flowing grain, bamboo its glued strips, plastic a juice groove, glass a shine and feet.
    ``groove`` set draws the juice groove round the edge on any material (gen#230)."""
    mat = material.lower()
    top = "M70,52 L330,52 L368,312 L32,312 Z"
    out = [
        f"<defs>{_LIT_DEFS}</defs>",
        ground_shadow.ellipse(200, 346, 160, 12),
        *_face("M32,312 L368,312 L364,338 L36,338 Z", _shade(fill.base, 0.22)),
        *_face(top, paint, ' class="board"' + (' fill-opacity=".6"' if mat == "glass" else "")),
        _ellipse(200, 74, 18, 8, "#fbfaf6", LW_DETAIL),
    ]
    if "bamboo" in mat:
        out.append(
            _line(
                " ".join(f"M{70 + i * 26:.1f},52 L{32 + i * 33.6:.1f},312" for i in range(1, 10)),
                1.2,
                extra=' stroke-opacity=".6"',
            )
        )
    elif "wood" in mat:
        out.append(
            _line(
                "M62,120 Q150,86 220,112 T340,112 M54,176 Q160,140 240,170 T348,164 M46,232 Q140,206 214,236 T354,224 M40,284 Q150,262 230,286 T362,276",
                1.4,
                extra=' stroke-opacity=".55"',
            )
        )
    elif "glass" in mat:
        out += [
            _highlight("M96,220 L206,86", 10, 0.8),
            *[
                _ellipse(x, y, 9, 5, BLACK, 1.0)
                for x, y in ((84, 66), (316, 66), (52, 298), (348, 298))
            ],
        ]
    else:
        groove = groove or "plastic"  # a plastic board always has its juice groove
    if groove:
        out.append(
            _path(
                "M86,92 L314,92 L342,292 L58,292 Z",
                "none",
                3,
                extra=' class="groove"' if groove != "plastic" else "",
                stroke=_shade(fill.base, 0.35),
            )
        )
    return out


def colander(
    paint: str, fill: Fill, label: str | None, material: str = "stainless steel"
) -> list[str]:
    """A colander: a perforated bowl on a foot ring with two handles. A collapsible silicone
    one shows its folding ribs, an enamel one a dark rim band, a plastic one slotted holes."""
    mat = material.lower()
    cx, top, w, h = 200.0, 116.0, 142.0, 204.0
    bottom = top + h
    body = f"M{cx - w:.1f},{top:.1f} C{cx - w:.1f},{top + h * 0.8:.1f} {cx - 90:.1f},{bottom:.1f} {cx - 64:.1f},{bottom:.1f} L{cx + 64:.1f},{bottom:.1f} C{cx + 90:.1f},{bottom:.1f} {cx + w:.1f},{top + h * 0.8:.1f} {cx + w:.1f},{top:.1f} Z"
    out = [
        f"<defs>{_LIT_DEFS}</defs>",
        _shadow(cx, bottom + 30, 110),
        _path(
            f"M{cx - 64:.1f},{bottom - 2:.1f} L{cx - 74:.1f},{bottom + 22:.1f} L{cx + 74:.1f},{bottom + 22:.1f} L{cx + 64:.1f},{bottom - 2:.1f} Z",
            _shade(fill.base, 0.25),
        ),
        _path(
            f"M{cx - w + 4:.1f},{top + 10:.1f} Q{cx - w - 40:.1f},{top + 8:.1f} {cx - w - 30:.1f},{top + 34:.1f} Q{cx - w - 10:.1f},{top + 40:.1f} {cx - w + 6:.1f},{top + 34:.1f}",
            "none",
            7,
        ),
        _path(
            f"M{cx + w - 4:.1f},{top + 10:.1f} Q{cx + w + 40:.1f},{top + 8:.1f} {cx + w + 30:.1f},{top + 34:.1f} Q{cx + w + 10:.1f},{top + 40:.1f} {cx + w - 6:.1f},{top + 34:.1f}",
            "none",
            7,
        ),
        *_face(body, paint, ' class="colander"'),
        _ellipse(cx, top, w, 72, _tint(fill.base, 0.4)),
        _lit(_rim_ell(cx, top, w, 72)),
        _dark(
            f"M{cx - w + 6:.1f},{top:.1f} A{w - 6:.1f},68 0 0 1 {cx + w - 6:.1f},{top:.1f} A{w - 6:.1f},44 0 0 0 {cx - w + 6:.1f},{top:.1f} Z",
            0.14,
        ),
    ]
    if "collapsible" in mat or "silicone" in mat:
        out.append(
            _line(
                " ".join(
                    f"M{cx - w * f:.1f},{top + h * t:.1f} Q{cx:.1f},{top + h * t + 60:.1f} {cx + w * f:.1f},{top + h * t:.1f}"
                    for f, t in ((0.96, 0.42), (0.86, 0.64), (0.7, 0.84))
                ),
                2.2,
            )
        )
    if "enamel" in mat:
        out.append(_ellipse(cx, top, w, 72, "none", 7, extra=f' style="stroke:{BLACK}"'))
    hole = (
        (lambda x, y: _ellipse(x, y, 2.2, 6, "#fbfaf6", 0.9))
        if "plastic" in mat
        else (lambda x, y: _circle(x, y, 3.2, "#fbfaf6", 0.9))
    )
    for row, (y, half) in enumerate(((top + 96, 112), (top + 126, 100), (top + 156, 80))):
        n = int(2 * half / 20)
        out += [hole(cx - half + 10 + i * 20 + (row % 2) * 10, y) for i in range(n)]
    return out


def grill_press(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A cast-iron steak weight (grill press): a ribbed slab seen from above its front edge,
    a wooden bar handle on two posts. The slab is the record's color (#1208)."""
    ribs = " ".join(
        f"M{62 - 32 * t:.1f},{130 + 170 * t:.1f} L{338 + 32 * t:.1f},{130 + 170 * t:.1f}"
        for t in (i / 8 for i in range(1, 8))
    )
    return [
        f"<defs>{_LIT_DEFS}</defs>",
        _shadow(200, 344, 160),
        *_face("M30,300 L370,300 L366,334 L34,334 Z", _shade(fill.base, 0.25)),
        *_face("M62,130 L338,130 L370,300 L30,300 Z", paint, ' class="slab"'),
        _line(ribs, 2.6, ' stroke-opacity=".55"', _shade(fill.base, 0.5)),
        *_face("M108,96 L132,96 L132,214 L108,214 Z", STEEL),
        *_face("M268,96 L292,96 L292,214 L268,214 Z", STEEL),
        _path("M84,78 Q200,40 316,78 L316,116 Q200,80 84,116 Z", WOOD, extra=' class="handle"'),
        _lit("M84,78 Q200,40 316,78 L316,116 Q200,80 84,116 Z", "hh-tube"),
        _highlight("M58,282 L82,152", 5, 0.4),
    ]


register({
    "plate": plate,
    "bowl": bowl,
    "cutlery_piece": cutlery_piece,
    "kitchen_knife": kitchen_knife,
    "drinking_glass": drinking_glass,
    "kitchen_utensil": kitchen_utensil,
    "chopping_board": chopping_board,
    "colander": colander,
    "grill_press": grill_press,
})  # fmt: skip

#: The shapes this module adds, in its table's order.
SHAPES = ("plate", "bowl", "cutlery_piece", "kitchen_knife", "drinking_glass",
          "kitchen_utensil", "chopping_board", "colander", "grill_press")  # fmt: skip
