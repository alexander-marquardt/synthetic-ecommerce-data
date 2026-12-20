"""Own-kind shapes for the décor types the kit could not draw (gen#1022, slice 6).

Wall art, decorative objects, garden statues, faux florals and fountains, each in the kit's house
style with the record's fill on the product itself. Wall art is a flat front drawing; the other
four are drawn close up, lit from the left and shaded to the right, and fill half the product area
(gen#1372). Each is drawn from the attributes a record states, as slices 1, 2 and 4's shapes
(:mod:`kit_home_furniture`, :mod:`kit_storage_furniture`, :mod:`kit_bath_kitchen`) are: the variant
axis that changes how the piece looks is a param, the drawn count of panels, pieces and basins is
the stated count, and the material shows as a texture of its own (stone speckled, metal and resin
with a sheen, a glaze, wood grain, see-through glass).

=============  ============================================  ====================================
shape          draws                                         params
=============  ============================================  ====================================
wall_art       one or more panels hung side by side, each    panels, subject, frame
               a picture (abstract, landscape, botanical
               or geometric) on a canvas wrap or in a thin
               frame, or a wide frame with a mat
decor_object   a row of tabletop pieces, largest first: a    form, material, pieces
               sculpture, a bowl, a lantern or a lidded box
garden_statue  an animal, a figure, a sphere or an obelisk   form, base, material
               on its footing, on a plinth or not
faux_floral    an arrangement in a low pot, a wreath with a  form, bloom
               bow, a topiary or a potted tree, in leaf, in
               flower or with berries
fountain       a tiered fountain on its column, a wall       form, basins, material
               fountain on its back panel or a tabletop one
               in its tray, its basins spilling water
=============  ============================================  ====================================

:data:`PARAMS` is each shape's table of params and the values it draws; any other value is refused
with a ``ValueError`` naming the param. A White piece reads white (gen#226): a picture's subject is
drawn in the kit's book colors, leaves and water in their own, and what the product is drawn
against (a mat, a shelf, the ground) stays light. The kit's own ``ornament`` and ``stems`` shapes
(:mod:`kit_decor`) are unchanged, so no product drawn with them changes picture.

``drawings.render`` (:mod:`synthetic_ecommerce_data.drawings`) is the public call that draws
these shapes in a finish, and the built templates draw each of them (gen#1093).
"""

# ruff: noqa: E501 -- param tables and SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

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
from synthetic_ecommerce_data.domains.retail.kit_bath_kitchen import _cls
from synthetic_ecommerce_data.domains.retail.kit_furniture import (
    BOOKS,
    GLASS,
    METAL,
    _cabinet,
    _dim,
    _front,
    _grain,
    _lit,
    _quad,
    _rect,
    _side,
)
from synthetic_ecommerce_data.domains.retail.kit_home_furniture import FLOOR

#: Each shape's params and the values it draws, in the order a picker would list them.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "wall_art": {"panels": ("1", "2", "3"), "subject": ("abstract", "landscape", "botanical", "geometric"), "frame": ("canvas", "thin", "wide")},
    "decor_object": {"form": ("sculpture", "bowl", "lantern", "box"), "material": ("ceramic", "metal", "wood", "glass"), "pieces": ("1", "2", "3")},
    "garden_statue": {"form": ("animal", "figure", "sphere", "obelisk"), "base": ("none", "plinth"), "material": ("stone", "metal", "resin")},
    "faux_floral": {"form": ("arrangement", "wreath", "topiary", "tree"), "bloom": ("leaf", "flower", "berry")},
    "fountain": {"form": ("tiered", "wall", "tabletop"), "basins": ("1", "2", "3"), "material": ("stone", "metal", "resin")},
}  # fmt: skip

#: Fixed colors: what the product is drawn against stays light, so a White piece still reads white.
MAT = "#f6f5f1"
SHELF = "#ece9e4"
LEAF = "#5f7f4a"
LEAF_LIGHT = "#86a46a"
TRUNK = "#8a7a5a"
WATER = "#9cc3d6"
WHITE = "#ffffff"


def _valid(kind: str, /, **given: str) -> None:
    """Refuse a value the shape does not draw, naming the param."""
    for key, value in given.items():
        if value not in PARAMS[kind][key]:
            raise ValueError(f"unknown {kind} {key} {value!r}; one of {PARAMS[kind][key]}")


def _ellipse(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    fill: str,
    width: float = LW_DETAIL,
    rot: float = 0,
    cls: str = "",
) -> str:
    c = f' class="{cls}"' if cls else ""
    t = f' transform="rotate({rot:.0f} {cx:.1f} {cy:.1f})"' if rot else ""
    return f'<ellipse{c} cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{width}"{t}/>'


def _dot(cx: float, cy: float, r: float, fill: str, cls: str = "", width: float = 0) -> str:
    c = f' class="{cls}"' if cls else ""
    stroke = f' stroke="{INK}" stroke-width="{width}"' if width else ""
    return f'<circle{c} cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{stroke}/>'


def _texture(material: str, x: float, y: float, w: float, h: float, base: str) -> list[str]:
    """The material over a body's box: ``stone`` speckled (``class="speckle"``), ``metal`` two
    upright sheens and a dark edge, ``resin`` one soft curved sheen, ``ceramic`` a glaze line,
    ``wood`` its grain; ``glass`` is drawn see-through by its body, so it adds one highlight."""
    if material == "stone":
        return [
            _dot(
                x + w * (0.15 + 0.7 * ((k * 0.37) % 1)),
                y + h * (0.12 + 0.76 * ((k * 0.61) % 1)),
                1.8,
                _shade(base, 0.35),
                "speckle",
            )
            for k in range(1, 10)
        ]
    if material == "metal":
        return [
            _line(
                f"M{x + w * 0.22:.1f},{y + h * 0.12:.1f} L{x + w * 0.22:.1f},{y + h * 0.85:.1f}",
                3,
                ' class="sheen" stroke-opacity=".7"',
                WHITE,
            ),
            _line(
                f"M{x + w * 0.32:.1f},{y + h * 0.2:.1f} L{x + w * 0.32:.1f},{y + h * 0.6:.1f}",
                1.5,
                ' class="sheen" stroke-opacity=".6"',
                WHITE,
            ),
            _line(
                f"M{x + w * 0.85:.1f},{y + h * 0.1:.1f} L{x + w * 0.85:.1f},{y + h * 0.9:.1f}",
                2,
                ' stroke-opacity=".5"',
                _shade(base, 0.4),
            ),
        ]
    if material == "resin":
        return [
            _line(
                f"M{x + w * 0.2:.1f},{y + h * 0.7:.1f} Q{x + w * 0.18:.1f},{y + h * 0.25:.1f} {x + w * 0.45:.1f},{y + h * 0.15:.1f}",
                3.5,
                ' class="sheen" stroke-opacity=".75"',
                WHITE,
            )
        ]
    if material == "ceramic":
        return [
            _line(
                f"M{x + w * 0.15:.1f},{y + h * 0.3:.1f} L{x + w * 0.45:.1f},{y + h * 0.3:.1f}",
                3,
                ' class="glaze" stroke-opacity=".8"',
                WHITE,
            )
        ]
    if material == "wood":
        return [_grain(x, y, w, h, base)]
    return [
        _line(
            f"M{x + w * 0.75:.1f},{y + h * 0.2:.1f} L{x + w * 0.75:.1f},{y + h * 0.7:.1f}",
            2.5,
            ' class="highlight" stroke-opacity=".9"',
            WHITE,
        )
    ]


# --------------------------------------------------------------------------- wall art


def _subject(subject: str, x: float, y: float, w: float, h: float, i: int) -> list[str]:
    """A picture's subject inside its (x, y, w, h) area, in the kit's book colors; the ``i``-th
    panel of a set carries on where the one before it left off."""
    cx, cy = x + w / 2, y + h / 2
    if subject == "abstract":
        return [
            _ellipse(
                x + w * 0.35, y + h * 0.4, w * 0.25, h * 0.18, BOOKS[i % len(BOOKS)], LW_DETAIL
            ),
            _ellipse(
                x + w * 0.62,
                y + h * 0.58,
                w * 0.2,
                h * 0.22,
                BOOKS[(i + 2) % len(BOOKS)],
                LW_DETAIL,
            ),
            _dot(
                x + w * 0.3,
                y + h * 0.75,
                min(w, h) * 0.08,
                BOOKS[(i + 4) % len(BOOKS)],
                width=LW_DETAIL,
            ),
            _line(
                f"M{x + w * 0.1:.1f},{y + h * 0.2:.1f} Q{cx:.1f},{y + h * 0.05:.1f} {x + w * 0.9:.1f},{y + h * 0.3:.1f}",
                3,
                "",
                BOOKS[(i + 1) % len(BOOKS)],
            ),
            _line(
                f"M{x + w * 0.15:.1f},{y + h * 0.9:.1f} Q{cx:.1f},{y + h * 0.7:.1f} {x + w * 0.85:.1f},{y + h * 0.88:.1f}",
                2,
                "",
                BOOKS[(i + 3) % len(BOOKS)],
            ),
        ]
    if subject == "landscape":
        hz = y + h * 0.62
        return [
            _dot(x + w * (0.7 - 0.2 * i), y + h * 0.28, min(w, h) * 0.1, BOOKS[2], width=LW_DETAIL),
            _path(
                f"M{x:.1f},{hz:.1f} Q{x + w * 0.3:.1f},{hz - h * 0.25:.1f} {x + w * 0.6:.1f},{hz:.1f} Q{x + w * 0.8:.1f},{hz - h * 0.15:.1f} {x + w:.1f},{hz - h * 0.05:.1f} L{x + w:.1f},{y + h:.1f} L{x:.1f},{y + h:.1f} Q{x:.1f},{hz + h * 0.1:.1f} {x:.1f},{hz:.1f} Z",
                BOOKS[3],
                LW_DETAIL,
            ),
            _path(
                f"M{x:.1f},{y + h * 0.8:.1f} Q{cx:.1f},{y + h * 0.7:.1f} {x + w:.1f},{y + h * 0.82:.1f} L{x + w:.1f},{y + h:.1f} L{x:.1f},{y + h:.1f} Q{x:.1f},{y + h * 0.9:.1f} {x:.1f},{y + h * 0.8:.1f} Z",
                BOOKS[1],
                LW_DETAIL,
            ),
            _line(
                f"M{x + w * 0.15:.1f},{y + h * 0.18:.1f} Q{x + w * 0.2:.1f},{y + h * 0.14:.1f} {x + w * 0.25:.1f},{y + h * 0.18:.1f}",
                1.5,
            ),
        ]
    if subject == "botanical":
        out = [
            _line(
                f"M{cx:.1f},{y + h * 0.92:.1f} Q{cx - w * 0.1:.1f},{cy:.1f} {cx + w * 0.05:.1f},{y + h * 0.1:.1f}",
                2,
                "",
                BOOKS[3],
            )
        ]
        for k in range(4):
            ly = y + h * (0.25 + 0.17 * k)
            side = 1 if (k + i) % 2 else -1
            out.append(
                _ellipse(cx + side * w * 0.14, ly, w * 0.14, h * 0.05, BOOKS[3], 1.2, rot=side * 25)
            )
        return out
    # geometric: straight-edged blocks and a triangle, in the book colors
    return [
        _rect(x + w * 0.1, y + h * 0.1, w * 0.35, h * 0.35, BOOKS[(i + 1) % len(BOOKS)], LW_DETAIL),
        _rect(
            x + w * 0.52, y + h * 0.2, w * 0.38, h * 0.22, BOOKS[(i + 2) % len(BOOKS)], LW_DETAIL
        ),
        _path(
            f"M{x + w * 0.15:.1f},{y + h * 0.9:.1f} L{cx:.1f},{y + h * 0.5:.1f} L{x + w * 0.85:.1f},{y + h * 0.9:.1f} Z",
            BOOKS[(i + 4) % len(BOOKS)],
            LW_DETAIL,
        ),
        _line(f"M{x + w * 0.1:.1f},{y + h * 0.48:.1f} L{x + w * 0.9:.1f},{y + h * 0.48:.1f}", 2),
    ]


def wall_art(
    paint: str,
    fill: Fill,
    label: str | None,
    panels: str = "1",
    subject: str = "abstract",
    frame: str = "canvas",
) -> list[str]:
    """Exactly ``panels`` pieces (``class="panel"``) hung side by side on wires, each a picture of
    its ``subject`` on the record's ground: a ``canvas`` wrapped round its stretcher (its edge
    shows), a ``thin`` black frame, or a ``wide`` one (``class="frame"``, one a panel) round a mat
    (``class="mat"``)."""
    _valid("wall_art", panels=panels, subject=subject, frame=frame)
    n = int(panels)
    gap, top, h = 18.0, 82.0, 236.0
    pw = (312 - (n - 1) * gap) / n
    out: list[str] = []
    for i in range(n):
        x = 44 + i * (pw + gap)
        mid = x + pw / 2
        out.append(
            _line(
                f"M{mid - pw * 0.3:.1f},{top + 10:.1f} L{mid:.1f},{top - 26:.1f} L{mid + pw * 0.3:.1f},{top + 10:.1f}",
                1.4,
            )
        )
        if frame == "canvas":
            out.append(
                _path(
                    f"M{x + pw:.1f},{top:.1f} L{x + pw + 6:.1f},{top + 6:.1f} L{x + pw + 6:.1f},{top + h + 6:.1f} L{x + pw:.1f},{top + h:.1f} Z",
                    _shade(fill.base, 0.2),
                    LW_DETAIL,
                )
            )
            out.append(
                _path(
                    f"M{x:.1f},{top + h:.1f} L{x + pw:.1f},{top + h:.1f} L{x + pw + 6:.1f},{top + h + 6:.1f} L{x + 6:.1f},{top + h + 6:.1f} Z",
                    _shade(fill.base, 0.2),
                    LW_DETAIL,
                )
            )
            ix, iy, iw, ih = x, top, pw, h
        else:
            band = 6.0 if frame == "thin" else 14.0
            out.append(_rect(x, top, pw, h, METAL, LW, cls="frame"))
            ix, iy, iw, ih = x + band, top + band, pw - 2 * band, h - 2 * band
            if frame == "wide":
                out.append(_rect(ix, iy, iw, ih, MAT, LW_DETAIL, cls="mat"))
                ix, iy, iw, ih = ix + 12, iy + 12, iw - 24, ih - 24
        out.append(
            _rect(ix, iy, iw, ih, paint, LW if frame == "canvas" else LW_DETAIL, cls="panel")
        )
        out += _subject(subject, ix, iy, iw, ih, i)
    return out


# --------------------------------------------------------------------------- decorative objects


#: The shelf a decorative object stands on, seen a little from above: its back edge, where a piece
#: stands, its front edge and its lip's foot.
SHELF_Y = (314.0, 334.0, 342.0, 358.0)

#: A single piece's width, and the tallest any piece is drawn.
PIECE_W = {"sculpture": 240.0, "bowl": 316.0, "lantern": 240.0, "box": 300.0}

PIECE_H = 292.0

#: The share of the first piece's width that each next piece of a set stands in front of it.
OVERLAP = 0.25


def _oval(cx: float, cy: float, rx: float, ry: float, k: float = 0.5523, hole: bool = False) -> str:
    """A closed oval in curves, ``k`` its fullness (0.5523 an ellipse); a ``hole`` runs the other way."""
    a, b, s = rx * k, ry * k, -1 if hole else 1
    return (
        f"M{cx - s * rx:.1f},{cy:.1f} C{cx - s * rx:.1f},{cy - b:.1f} {cx - s * a:.1f},{cy - ry:.1f} {cx:.1f},{cy - ry:.1f}"
        f" C{cx + s * a:.1f},{cy - ry:.1f} {cx + s * rx:.1f},{cy - b:.1f} {cx + s * rx:.1f},{cy:.1f}"
        f" C{cx + s * rx:.1f},{cy + b:.1f} {cx + s * a:.1f},{cy + ry:.1f} {cx:.1f},{cy + ry:.1f}"
        f" C{cx - s * a:.1f},{cy + ry:.1f} {cx - s * rx:.1f},{cy + b:.1f} {cx - s * rx:.1f},{cy:.1f} Z"
    )


def _crescent(cx: float, cy: float, rx: float, ry: float, side: int, deep: float = 0.6) -> str:
    """The band down one side (-1 left, 1 right) of an oval body, for its light or its shade."""
    x, inner = cx + side * rx * 0.94, cx + side * rx * (1 - 2 * deep) * 0.6
    return f"M{cx + side * rx * 0.12:.1f},{cy - ry * 0.93:.1f} C{cx + side * rx * 0.7:.1f},{cy - ry * 0.9:.1f} {x:.1f},{cy - ry * 0.5:.1f} {x:.1f},{cy:.1f} C{x:.1f},{cy + ry * 0.5:.1f} {cx + side * rx * 0.7:.1f},{cy + ry * 0.9:.1f} {cx + side * rx * 0.12:.1f},{cy + ry * 0.93:.1f} C{inner:.1f},{cy + ry * 0.5:.1f} {inner:.1f},{cy - ry * 0.5:.1f} {cx + side * rx * 0.12:.1f},{cy - ry * 0.93:.1f} Z"


def _piece(
    form: str, material: str, x: float, bottom: float, w: float, h: float, paint: str, fill: Fill
) -> list[str]:
    """One tabletop piece standing on ``bottom``, its body ``class="piece"``, lit from the left."""
    top, cx = bottom - h, x + w / 2
    glass = ' fill-opacity=".35"' if material == "glass" else ""
    out: list[str] = [_dim(_oval(cx, bottom, w * 0.5, 7), 0.14)]  # its shadow on the shelf
    if form == "sculpture":  # an open loop on a block
        bh = h * 0.15
        ry = (h - bh) / 2 + 4
        cy, rx = top + ry, w / 2
        hx, hy, hrx, hry = cx + rx * 0.06, cy - ry * 0.08, rx * 0.34, ry * 0.4
        out += [_rect(x + w * 0.16, bottom - bh, w * 0.68, bh, _shade(paint, 0.12), LW_DETAIL),
                _lit(_quad((x + w * 0.17, bottom - bh + 2), (x + w * 0.42, bottom - bh + 2), (x + w * 0.38, bottom - 2), (x + w * 0.17, bottom - 2)), 0.3),
                _cls(_path(_oval(cx, cy, rx, ry, 0.66) + " " + _oval(hx, hy, hrx, hry, hole=True), paint, LW, glass), "piece")]  # fmt: skip
        # the light on the left limb, the shade on the right one and the hole's lit inner wall
        out += [_lit(f"M{cx - rx * 0.2:.1f},{cy - ry * 0.93:.1f} C{cx - rx * 0.75:.1f},{cy - ry * 0.86:.1f} {cx - rx * 0.94:.1f},{cy - ry * 0.5:.1f} {cx - rx * 0.94:.1f},{cy:.1f} C{cx - rx * 0.94:.1f},{cy + ry * 0.5:.1f} {cx - rx * 0.75:.1f},{cy + ry * 0.8:.1f} {cx - rx * 0.4:.1f},{cy + ry * 0.9:.1f} C{cx - rx * 0.6:.1f},{cy + ry * 0.4:.1f} {cx - rx * 0.6:.1f},{cy - ry * 0.4:.1f} {cx - rx * 0.2:.1f},{cy - ry * 0.93:.1f} Z", 0.34),
                _dim(f"M{cx + rx * 0.45:.1f},{cy - ry * 0.86:.1f} C{cx + rx * 0.85:.1f},{cy - ry * 0.7:.1f} {cx + rx * 0.95:.1f},{cy - ry * 0.3:.1f} {cx + rx * 0.95:.1f},{cy:.1f} C{cx + rx * 0.95:.1f},{cy + ry * 0.5:.1f} {cx + rx * 0.6:.1f},{cy + ry * 0.95:.1f} {cx - rx * 0.1:.1f},{cy + ry * 0.96:.1f} C{cx + rx * 0.5:.1f},{cy + ry * 0.6:.1f} {cx + rx * 0.72:.1f},{cy:.1f} {cx + rx * 0.45:.1f},{cy - ry * 0.86:.1f} Z", 0.14),
                _path(f"M{hx - hrx * 0.7:.1f},{hy - hry * 0.7:.1f} C{hx - hrx * 1.1:.1f},{hy - hry * 0.2:.1f} {hx - hrx * 1.1:.1f},{hy + hry * 0.4:.1f} {hx - hrx * 0.6:.1f},{hy + hry * 0.8:.1f} C{hx - hrx * 0.75:.1f},{hy + hry * 0.3:.1f} {hx - hrx * 0.75:.1f},{hy - hry * 0.2:.1f} {hx - hrx * 0.7:.1f},{hy - hry * 0.7:.1f} Z", _shade(fill.base, 0.3), 1.0)]  # fmt: skip
        box = (cx - rx * 0.6, cy + ry * 0.42, rx * 1.2, ry * 0.5) if material == "wood" else (cx - rx * 0.95, cy - ry * 0.6, rx * 0.95, ry * 1.2)
    elif form == "bowl":  # its mouth open to the eye, on a turned foot
        mouth = w * 0.13
        rim, foot = top + mouth, bottom - h * 0.1
        out += [_path(_quad((cx - w * 0.2, foot - 6), (cx + w * 0.2, foot - 6), (cx + w * 0.24, bottom), (cx - w * 0.24, bottom)), _shade(paint, 0.1), LW_DETAIL),
                _cls(_path(f"M{x:.1f},{rim:.1f} C{x + w * 0.02:.1f},{rim + (foot - rim) * 0.75:.1f} {x + w * 0.18:.1f},{foot:.1f} {cx:.1f},{foot:.1f} C{x + w * 0.82:.1f},{foot:.1f} {x + w * 0.98:.1f},{rim + (foot - rim) * 0.75:.1f} {x + w:.1f},{rim:.1f} Z", paint, LW, glass), "piece"),
                _lit(f"M{x + w * 0.03:.1f},{rim + 4:.1f} C{x + w * 0.06:.1f},{rim + (foot - rim) * 0.6:.1f} {x + w * 0.16:.1f},{foot - 8:.1f} {x + w * 0.4:.1f},{foot - 3:.1f} C{x + w * 0.28:.1f},{rim + (foot - rim) * 0.7:.1f} {x + w * 0.28:.1f},{rim + (foot - rim) * 0.4:.1f} {x + w * 0.3:.1f},{rim + 4:.1f} Z", 0.32),
                _dim(f"M{x + w * 0.97:.1f},{rim + 4:.1f} C{x + w * 0.94:.1f},{rim + (foot - rim) * 0.6:.1f} {x + w * 0.82:.1f},{foot - 6:.1f} {x + w * 0.52:.1f},{foot - 3:.1f} C{x + w * 0.68:.1f},{rim + (foot - rim) * 0.75:.1f} {x + w * 0.72:.1f},{rim + (foot - rim) * 0.4:.1f} {x + w * 0.72:.1f},{rim + 4:.1f} Z", 0.13),
                _ellipse(cx, rim, w / 2, mouth, _shade(fill.base, 0.08), LW_DETAIL),
                _ellipse(cx, rim + mouth * 0.12, w * 0.45, mouth * 0.8, _shade(fill.base, 0.24), 1.0),
                _lit(_oval(cx + w * 0.14, rim + mouth * 0.38, w * 0.24, mouth * 0.42), 0.25)]  # fmt: skip
        box = (x + w * 0.05, rim + mouth, w * 0.9, (foot - rim) * 0.6)
    elif form == "lantern":  # a glazed box under a pitched roof, its candle lit
        roof, foot = h * 0.2, h * 0.07
        bx, by, bw, bh = x + w * 0.05, top + roof, w * 0.9, h - roof - foot
        out += [_path(_oval(cx, top + 14, 15, 13) + " " + _oval(cx, top + 14, 8, 7, hole=True), paint, LW_DETAIL),
                _path(_quad((x, by), (cx - w * 0.16, top + 20), (cx + w * 0.16, top + 20), (x + w, by)), paint, LW_DETAIL),
                _lit(_quad((x + 8, by - 3), (cx - w * 0.15, top + 23), (cx - w * 0.03, top + 23), (cx - w * 0.18, by - 3)), 0.35),
                _cls(_rect(bx, by, bw, bh, paint, LW).replace("<rect", f"<rect{glass}", 1), "piece"),
                _rect(bx + w * 0.09, by + h * 0.05, bw - w * 0.18, bh - h * 0.1, GLASS, LW_DETAIL),
                _dot(cx, bottom - h * 0.42, w * 0.2, "#f7e3a1"),
                _rect(cx - w * 0.13, bottom - foot - h * 0.05 - h * 0.24, w * 0.26, h * 0.24, MAT, LW_DETAIL),
                _dim(_quad((cx + w * 0.04, bottom - foot - h * 0.28), (cx + w * 0.125, bottom - foot - h * 0.28), (cx + w * 0.125, bottom - foot - h * 0.055), (cx + w * 0.04, bottom - foot - h * 0.055)), 0.12),
                _ellipse(cx, bottom - foot - h * 0.35, w * 0.04, h * 0.055, BOOKS[2], 1.0),
                _lit(_quad((bx + w * 0.12, by + h * 0.06), (bx + w * 0.34, by + h * 0.06), (bx + w * 0.18, by + bh - h * 0.06), (bx + w * 0.12, by + bh - h * 0.06)), 0.5),
                _dim(_quad((bx + bw * 0.91, by + 2), (bx + bw - 2, by + 2), (bx + bw - 2, by + bh - 2), (bx + bw * 0.91, by + bh - 2)), 0.16),
                _rect(x, bottom - foot, w, foot, paint, LW_DETAIL),
                _dim(_quad((x + w * 0.6, bottom - foot + 2), (x + w - 2, bottom - foot + 2), (x + w - 2, bottom - 2), (x + w * 0.56, bottom - 2)), 0.16)]  # fmt: skip
        box = (bx, by, w * 0.09, bh) if material != "wood" else (x, bottom - foot, w, foot)
    else:  # box: a lidded box seen from in front, a little above and to the right
        d = w * 0.18
        fw, lid, rise = w - d, h * 0.22, d * 0.4
        ly = top + 14 + rise
        out += [_side(x + fw, ly + lid, h - 14 - rise - lid, d, paint),
                _cls(_rect(x, ly + lid, fw, bottom - ly - lid, paint, LW).replace("<rect", f"<rect{glass}", 1), "piece"),
                *_front(x, ly + lid, fw, bottom - ly - lid),
                _dim(_quad((x + 2, ly + lid + 2), (x + fw - 2, ly + lid + 2), (x + fw - 2, ly + lid + 9), (x + 2, ly + lid + 9)), 0.16),
                *_cabinet(x - 5, ly, fw + 10, lid, d, paint), *_front(x - 5, ly, fw + 10, lid),
                _dot(x + w / 2, ly - rise * 0.5 - 6, 11, paint, width=LW_DETAIL), _dot(x + w / 2 - 3, ly - rise * 0.5 - 9, 3.5, WHITE)]  # fmt: skip
        box = (x, ly + lid, fw, bottom - ly - lid)
    return out + _texture(material, *box, fill.base)


def decor_object(
    paint: str,
    fill: Fill,
    label: str | None,
    form: str = "sculpture",
    material: str = "ceramic",
    pieces: str = "1",
) -> list[str]:
    """Exactly ``pieces`` tabletop pieces (``class="piece"``) on a shelf seen a little from above,
    largest first, each smaller one standing a little in front of the last (gen#1372): a
    ``sculpture`` (an open loop on a block), a ``bowl``, a ``lantern`` with its candle or a lidded
    ``box``, in ``ceramic``, ``metal``, ``wood`` or see-through ``glass``."""
    _valid("decor_object", form=form, material=material, pieces=pieces)
    n = int(pieces)
    scales = (1.0, 0.78, 0.6)[:n]
    across = sum(scales) - OVERLAP * (n - 1)
    unit = min(PIECE_W[form], 332 / across)
    tall = 1.22 if form in ("sculpture", "lantern") and n == 1 else 1.4 if form in ("sculpture", "lantern") else 0.82 if n == 1 else 1.2
    back, stand, front, foot = SHELF_Y
    out = [_path(_quad((44, back), (356, back), (372, front), (28, front)), SHELF, LW_DETAIL),
           _lit(_quad((46, back + 2), (190, back + 2), (150, front - 2), (33, front - 2)), 0.5),
           _rect(28, front, 344, foot - front, _shade(SHELF, 0.12), LW_DETAIL)]  # fmt: skip
    x = 200 - across * unit / 2
    for s in scales:
        w = unit * s
        out += _piece(form, material, x, stand, w, min(PIECE_H, w * tall), paint, fill)
        x += w - OVERLAP * unit
    return out


# --------------------------------------------------------------------------- garden statues


#: A statue's footing or plinth: its half-width, and the plinth's height.
PLINTH = (152.0, 88.0)

#: How tall a statue's figure is, by its ``base``, and a sphere's radius.
STATUE_H = {"none": 288.0, "plinth": 206.0}

SPHERE_R = {"none": 132.0, "plinth": 96.0}


def _statue(
    form: str, base: str, ground: float, paint: str
) -> tuple[list[str], tuple[float, float, float, float]]:
    """The statue standing on ``ground``, lit from the left, and the box its texture covers."""
    h, cx = STATUE_H[base], 200.0
    top = ground - h
    if form == "animal":  # a sitting hare, looking right
        w = 128.0 if base == "none" else 118.0
        bx, by, hx, hy = cx - w * 0.12, ground - h * 0.33, cx + w * 0.56, ground - h * 0.62
        ears = [
            e
            for k, rot in enumerate((-16, 8))
            for e in (
                _ellipse(hx - w * 0.2 + k * w * 0.3, top + h * 0.2, w * 0.13, h * 0.2, paint, LW, rot=rot),
                _ellipse(hx - w * 0.19 + k * w * 0.3, top + h * 0.21, w * 0.06, h * 0.14, _shade(paint, 0.22), 1.0, rot=rot),
            )
        ]  # fmt: skip
        parts = [_ellipse(bx - w * 0.98, ground - h * 0.16, w * 0.2, h * 0.1, _tint(paint, 0.3), LW_DETAIL), *ears,
                 _ellipse(bx, by, w, h * 0.33, paint, LW), _lit(_crescent(bx, by, w, h * 0.33, -1), 0.32),
                 _dim(_crescent(bx, by, w, h * 0.33, 1), 0.14),
                 _ellipse(bx - w * 0.32, ground - h * 0.2, w * 0.52, h * 0.2, paint, LW_DETAIL), _lit(_crescent(bx - w * 0.32, ground - h * 0.2, w * 0.52, h * 0.2, -1), 0.28),
                 _ellipse(bx - w * 0.1, ground - h * 0.035, w * 0.5, h * 0.045, paint, LW_DETAIL),
                 _ellipse(cx + w * 0.62, ground - h * 0.04, w * 0.36, h * 0.05, paint, LW_DETAIL),
                 _ellipse(hx, hy, w * 0.42, h * 0.16, paint, LW), _lit(_crescent(hx, hy, w * 0.42, h * 0.16, -1), 0.3), _dim(_crescent(hx, hy, w * 0.42, h * 0.16, 1), 0.12),
                 _dot(hx + w * 0.14, hy - h * 0.035, 6, INK), _dot(hx + w * 0.12, hy - h * 0.042, 2, WHITE), _ellipse(hx + w * 0.4, hy + h * 0.01, w * 0.05, h * 0.018, _shade(paint, 0.4), 1.0)]  # fmt: skip
        return parts, (bx - w * 0.75, ground - h * 0.58, w * 1.5, h * 0.55)
    if form == "figure":  # a standing robed figure, its hands folded
        hw, neck, r = 132.0 if base == "none" else 120.0, top + h * 0.22, h * 0.12
        robe = f"M{cx - hw * 0.3:.1f},{neck:.1f} C{cx - hw * 0.75:.1f},{neck + h * 0.03:.1f} {cx - hw * 0.8:.1f},{neck + h * 0.3:.1f} {cx - hw:.1f},{ground:.1f} L{cx + hw:.1f},{ground:.1f} C{cx + hw * 0.8:.1f},{neck + h * 0.3:.1f} {cx + hw * 0.75:.1f},{neck + h * 0.03:.1f} {cx + hw * 0.3:.1f},{neck:.1f} Z"
        sleeve = f"M{cx - hw * 0.62:.1f},{top + h * 0.38:.1f} Q{cx:.1f},{top + h * 0.5:.1f} {cx + hw * 0.62:.1f},{top + h * 0.38:.1f} L{cx + hw * 0.68:.1f},{top + h * 0.54:.1f} Q{cx:.1f},{top + h * 0.72:.1f} {cx - hw * 0.68:.1f},{top + h * 0.54:.1f} Z"
        parts = [_path(robe, paint, LW),
                 _lit(f"M{cx - hw * 0.3:.1f},{neck + 4:.1f} C{cx - hw * 0.7:.1f},{neck + h * 0.04:.1f} {cx - hw * 0.76:.1f},{neck + h * 0.3:.1f} {cx - hw * 0.95:.1f},{ground - 3:.1f} L{cx - hw * 0.35:.1f},{ground - 3:.1f} Q{cx - hw * 0.2:.1f},{neck + h * 0.3:.1f} {cx - hw * 0.1:.1f},{neck + 4:.1f} Z", 0.3),
                 _dim(f"M{cx + hw * 0.3:.1f},{neck + 4:.1f} C{cx + hw * 0.7:.1f},{neck + h * 0.04:.1f} {cx + hw * 0.76:.1f},{neck + h * 0.3:.1f} {cx + hw * 0.95:.1f},{ground - 3:.1f} L{cx + hw * 0.35:.1f},{ground - 3:.1f} Q{cx + hw * 0.3:.1f},{neck + h * 0.3:.1f} {cx + hw * 0.1:.1f},{neck + 4:.1f} Z", 0.14),
                 _line(f"M{cx - hw * 0.35:.1f},{top + h * 0.7:.1f} L{cx - hw * 0.45:.1f},{ground - 6:.1f} M{cx + hw * 0.02:.1f},{top + h * 0.72:.1f} L{cx:.1f},{ground - 6:.1f} M{cx + hw * 0.38:.1f},{top + h * 0.7:.1f} L{cx + hw * 0.5:.1f},{ground - 6:.1f}", LW_DETAIL),
                 _path(sleeve, _shade(paint, 0.06), LW_DETAIL), _ellipse(cx, top + h * 0.53, hw * 0.16, h * 0.05, _tint(paint, 0.2), LW_DETAIL),
                 _ellipse(cx, top + r, r * 1.15, r * 1.05, _shade(paint, 0.12), LW), _ellipse(cx, top + r * 1.15, r * 0.74, r * 0.86, paint, LW_DETAIL),
                 _lit(_crescent(cx, top + r * 1.15, r * 0.74, r * 0.86, -1), 0.3),
                 _line(f"M{cx - r * 0.36:.1f},{top + r * 1.1:.1f} l{r * 0.22:.1f},0 M{cx + r * 0.14:.1f},{top + r * 1.1:.1f} l{r * 0.22:.1f},0 M{cx - r * 0.14:.1f},{top + r * 1.6:.1f} q{r * 0.14:.1f},4 {r * 0.28:.1f},0", 1.4)]  # fmt: skip
        return parts, (cx - hw * 0.7, top + h * 0.3, hw * 1.4, h * 0.68)
    if form == "sphere":  # a globe on a collar
        r = SPHERE_R[base]
        cy = ground - 16 - r
        parts = [_rect(cx - r * 0.5, ground - 22, r, 22, _shade(paint, 0.12), LW_DETAIL), _dot(cx, cy, r, paint, width=LW),
                 _lit(_crescent(cx, cy, r, r, -1), 0.32), _dim(_crescent(cx, cy, r, r, 1), 0.14),
                 _ellipse(cx, cy, r, r * 0.3, "none", LW_DETAIL), _ellipse(cx, cy, r * 0.3, r, "none", LW_DETAIL),
                 _lit(_oval(cx - r * 0.42, cy - r * 0.5, r * 0.18, r * 0.12), 0.6)]  # fmt: skip
        return parts, (cx - r * 0.75, cy - r * 0.75, 1.5 * r, 1.5 * r)
    # obelisk: a tapering shaft with a pointed tip, two carved bands and a step under it
    bw, tw = (114.0, 78.0) if base == "none" else (104.0, 78.0)
    tip, foot = top + h * 0.14, ground - 18
    lean = (foot - tip) / (bw - tw)
    parts = [_rect(cx - bw - 16, foot, 2 * bw + 32, 18, _shade(paint, 0.1), LW_DETAIL),
             _path(_quad((cx - bw, foot), (cx + bw, foot), (cx + tw, tip), (cx - tw, tip)), paint, LW),
             _path(_quad((cx - tw, tip), (cx + tw, tip), (cx, top)), paint, LW_DETAIL),
             _lit(_quad((cx - bw + 3, foot - 2), (cx - bw * 0.36, foot - 2), (cx - tw * 0.3, tip + 2), (cx, top + 4), (cx - tw + 3, tip)), 0.32),
             _dim(_quad((cx + bw - 3, foot - 2), (cx + bw * 0.42, foot - 2), (cx + tw * 0.4, tip + 2), (cx, top + 4), (cx + tw - 3, tip)), 0.14)]  # fmt: skip
    for t in (0.3, 0.76):
        y = tip + (foot - tip) * t
        a, b = tw + (y - tip) / lean, tw + (y + 14 - tip) / lean
        parts.append(_path(_quad((cx - a, y), (cx + a, y), (cx + b, y + 14), (cx - b, y + 14)), _shade(paint, 0.18), 1.2))
    return parts, (cx - tw, tip, 2 * tw, foot - tip)


def garden_statue(
    paint: str,
    fill: Fill,
    label: str | None,
    form: str = "animal",
    base: str = "none",
    material: str = "stone",
) -> list[str]:
    """A garden statue on its cast footing on the ground, close up and lit from the left (gen#1372):
    an ``animal`` (a sitting hare), a robed ``figure``, a ``sphere`` on a collar or an ``obelisk``,
    on a ``plinth`` (``class="plinth"``) or not, in ``stone`` (``class="speckle"``), ``metal`` or
    ``resin``."""
    _valid("garden_statue", form=form, base=base, material=material)
    half, tall = PLINTH
    out = [ground_shadow.ellipse(200, FLOOR, half + 14, 8)]
    edge = FLOOR - 18.0
    if base == "plinth":
        edge = FLOOR - tall
        out += [_cls(_rect(200 - half + 10, edge, 2 * half - 20, tall, paint, LW), "plinth"),
                _rect(200 - half + 34, edge + 30, 2 * half - 68, tall - 46, _shade(paint, 0.08), LW_DETAIL),
                *_front(200 - half + 10, edge, 2 * half - 20, tall),
                _dim(_quad((202 - half + 10, edge + 18), (198 + half - 10, edge + 18), (198 + half - 10, edge + 25), (202 - half + 10, edge + 25)), 0.16)]  # fmt: skip
    top = _quad((200 - half + 22, edge - 20), (200 + half - 22, edge - 20), (200 + half, edge), (200 - half, edge))
    out += [_path(top, paint, LW_DETAIL), _lit(_quad((200 - half + 24, edge - 18), (210, edge - 18), (170, edge - 2), (204 - half, edge - 2)), 0.35),
            _rect(200 - half, edge, 2 * half, 18, _shade(paint, 0.14), LW_DETAIL), _dim(_oval(204, edge - 8, half * 0.82, 8), 0.16)]  # fmt: skip
    parts, box = _statue(form, base, edge - 8, paint)
    return out + parts + _texture(material, *box, fill.base)


# --------------------------------------------------------------------------- faux florals


#: A leaf's shade, in the order a bunch repeats them: mid, light, dark.
LEAVES = (LEAF, LEAF_LIGHT, "#4b6a3a")

#: Where a potted floral's pot starts, and its width, by form.
POT = {"arrangement": (262.0, 190.0), "topiary": (268.0, 190.0), "tree": (264.0, 156.0)}


def _leaf(cx: float, cy: float, rx: float, ry: float, rot: float, k: int) -> list[str]:
    """One leaf in the ``k``-th green, its upper half lit and its rib drawn."""
    turn = f' transform="rotate({rot:.0f} {cx:.1f} {cy:.1f})"'
    return [_ellipse(cx, cy, rx, ry, LEAVES[k % len(LEAVES)], 1.2, rot=rot),
            f'<ellipse cx="{cx:.1f}" cy="{cy - ry * 0.4:.1f}" rx="{rx * 0.7:.1f}" ry="{ry * 0.4:.1f}" fill="#ffffff" fill-opacity="0.22" stroke="none"{turn}/>',
            _line(f"M{cx - rx * 0.8:.1f},{cy:.1f} L{cx + rx * 0.8:.1f},{cy:.1f}", 1.0, f' stroke-opacity=".45"{turn}')]  # fmt: skip


def _spray(cx: float, cy: float, reach: float, rx: float, ry: float, angles: list[float], k0: int = 0, flat: float = 1.0) -> list[str]:
    """Leaves pointing out from (``cx``, ``cy``), each ending ``reach`` from it, the farther ones first."""
    out: list[str] = []
    for k, a in enumerate(angles):
        t = math.radians(a)
        out += _leaf(cx + (reach - rx) * math.cos(t), cy + (reach - rx) * math.sin(t) * flat, rx, ry, a, k + k0)
    return out


def _sprig(cx: float, cy: float, r: float, bloom: str, paint: str, k: int) -> list[str]:
    """What sits at one stem tip: a leaf pair, a five-petal ``class="flower"`` or a cluster of
    three ``class="berry"``, each lit at its upper left."""
    if bloom == "flower":
        petals = [
            e
            for p in range(5)
            for px, py in ((cx + r * 0.6 * math.cos(math.radians(72 * p + 15 * k)), cy + r * 0.6 * math.sin(math.radians(72 * p + 15 * k))),)
            for e in (_dot(px, py, r * 0.5, paint, width=1.0), _lit(_oval(px - r * 0.12, py - r * 0.14, r * 0.24, r * 0.2), 0.35))
        ]  # fmt: skip
        return ['<g class="flower">', *petals, _dim(_oval(cx + r * 0.04, cy + r * 0.06, r * 0.42, r * 0.4), 0.14), _dot(cx, cy, r * 0.32, BOOKS[2], width=1.0), "</g>"]
    if bloom == "berry":
        return [
            '<g class="berry">',
            *[
                e
                for dx, dy in ((-1, 0), (1, 0), (0, -1.2))
                for bx, by in ((cx + r * 0.46 * dx, cy + r * 0.46 * dy),)
                for e in (_dot(bx, by, r * 0.44, paint, width=1.0), _lit(_oval(bx - r * 0.14, by - r * 0.16, r * 0.15, r * 0.12), 0.6))
            ],
            "</g>",
        ]  # fmt: skip
    return [*_leaf(cx - r * 0.55, cy, r * 0.85, r * 0.36, -30, 1), *_leaf(cx + r * 0.55, cy, r * 0.85, r * 0.36, 30, 1)]


def _pot(x: float, top: float, w: float, h: float, paint: str) -> list[str]:
    """A tapered pot under its rim, lit from the left."""
    body = _quad((x, top), (x + w, top), (x + w * 0.86, top + h), (x + w * 0.14, top + h))
    return [_cls(_path(body, paint, LW), "pot"),
            _lit(_quad((x + 3, top + 12), (x + w * 0.36, top + 12), (x + w * 0.34, top + h - 2), (x + w * 0.15, top + h - 2)), 0.32),
            _dim(_quad((x + w * 0.7, top + 12), (x + w - 3, top + 12), (x + w * 0.85, top + h - 2), (x + w * 0.66, top + h - 2)), 0.12),
            _rect(x - 6, top - 8, w + 12, 20, paint, LW_DETAIL, rx=3), _lit(_quad((x - 4, top - 6), (x + w * 0.35, top - 6), (x + w * 0.35, top + 10), (x - 4, top + 10)), 0.3)]  # fmt: skip


def _wreath(bloom: str, paint: str) -> list[str]:
    """A ring of leaves two deep round an open middle, hung by the bow at its foot."""
    cx, cy, r = 200.0, 186.0, 118.0
    out = [f'<circle class="ring" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{LEAVES[2]}" stroke-width="44"/>']
    for ring, (reach, n, rx, ry) in enumerate(((160.0, 20, 44.0, 21.0), (130.0, 18, 38.0, 19.0))):
        for k in range(n):
            a = 360 / n * k + 9 * ring
            t = math.radians(a)
            out += _leaf(cx + (reach - 24) * math.cos(t), cy + (reach - 24) * math.sin(t), rx, ry, a + 52, k + ring)
    for k in range(6):
        a = math.radians(60 * k - 60)
        out += _sprig(cx + r * math.cos(a), cy + r * math.sin(a), 30, bloom, paint, k)
    by = cy + r + 4
    for s in (-1, 1):
        tail = _quad((cx + s * 4, by + 8), (cx + s * 30, by + 4), (cx + s * 58, by + 50), (cx + s * 40, by + 44), (cx + s * 30, by + 54))
        loop = f"M{cx:.1f},{by:.1f} C{cx + s * 30:.1f},{by - 44:.1f} {cx + s * 84:.1f},{by - 38:.1f} {cx + s * 80:.1f},{by:.1f} C{cx + s * 84:.1f},{by + 34:.1f} {cx + s * 30:.1f},{by + 30:.1f} {cx:.1f},{by:.1f} Z"
        out += [_path(tail, _shade(paint, 0.12), LW_DETAIL), _path(loop, paint, LW_DETAIL),
                _dim(_oval(cx + s * 46, by - 1, 20, 12), 0.16), _lit(_oval(cx + s * 50, by - 20, 20, 6), 0.4)]  # fmt: skip
    return [*out, _cls(_rect(cx - 14, by - 14, 28, 28, paint, LW_DETAIL, rx=6), "bow"), _lit(_quad((cx - 10, by - 11), (cx, by - 11), (cx - 2, by + 10), (cx - 10, by + 10)), 0.35)]


def faux_floral(
    paint: str, fill: Fill, label: str | None, form: str = "arrangement", bloom: str = "flower"
) -> list[str]:
    """Artificial greenery, close up (gen#1372): an ``arrangement`` of leaves and stems in a low pot,
    a ``wreath`` hung by a bow (``class="bow"``), a clipped ``topiary`` ball or a potted ``tree``;
    ``leaf`` only, in ``flower`` (``class="flower"``) or with ``berry`` clusters (``class="berry"``).
    The pot or the bow, and the flowers and berries, take the record's color. A potted one stands on
    a ground shadow; a wreath hangs, so it has none."""
    _valid("faux_floral", form=form, bloom=bloom)
    if form == "wreath":
        return _wreath(bloom, paint)
    pot_top, pot_w = POT[form]
    out: list[str] = [ground_shadow.ellipse(200, FLOOR, pot_w * 0.5, 8)]
    if form == "arrangement":
        out += _spray(200, 232, 178, 66, 25, [-188 + 14 * k for k in range(15)], flat=1.06)
        out += _spray(200, 236, 122, 52, 23, [-190 + 20 * k for k in range(11)], 1)
        out += _spray(200, 240, 72, 40, 20, [-170 + 32 * k for k in range(6)], 2)
        tips: list[tuple[float, float]] = [(200 + x, y) for x, y in ((-118, 176), (-74, 104), (0, 78), (74, 104), (118, 176), (-42, 172), (44, 170))]
        size = 36.0
    elif form == "topiary":
        out += [_rect(188, 200, 24, pot_top - 200, TRUNK, LW_DETAIL), _dot(200, 148, 116, LEAF, width=LW)]
        for reach, n, k0 in ((121.0, 22, 0), (94.0, 16, 1), (62.0, 10, 2), (30.0, 5, 0)):
            out += _spray(200, 148, reach, 22, 13, [360 / n * k + 8 * k0 for k in range(n)], k0)
        tips = [(200 + 76 * math.cos(math.radians(a)), 148 + 76 * math.sin(math.radians(a))) for a in range(0, 360, 60)] + [(200, 148)]
        size = 25.0
    else:  # tree: a trunk and a canopy of large leaves
        out += [_path(_quad((188, pot_top), (212, pot_top), (207, 150), (195, 150)), TRUNK, LW_DETAIL), _dim(_quad((202, pot_top), (211, pot_top), (206, 150), (202, 150)), 0.2)]
        out += _spray(200, 140, 164, 58, 27, [24 * k - 6 for k in range(15)], flat=0.66)
        out += _spray(200, 138, 112, 50, 25, [36 * k + 10 for k in range(10)], 1, flat=0.7)
        out += _spray(200, 136, 60, 38, 20, [60 * k for k in range(6)], 2, flat=0.8)
        tips = [(200 + x, y) for x, y in ((-100, 130), (-44, 78), (48, 80), (102, 134), (0, 146))]
        size = 28.0
    for k, (tx, ty) in enumerate(tips):
        out += _sprig(tx, ty, size, bloom, paint, k)
    return out + _pot(200 - pot_w / 2, pot_top, pot_w, FLOOR - pot_top, paint)


# --------------------------------------------------------------------------- fountains


def _basin(cx: float, rim: float, half: float, depth: float, paint: str) -> list[str]:
    """One bowl (``class="basin"``) seen a little from above, lit from the left, water in it."""
    d = f"M{cx - half:.1f},{rim:.1f} C{cx - half * 0.92:.1f},{rim + depth * 0.8:.1f} {cx - half * 0.5:.1f},{rim + depth:.1f} {cx:.1f},{rim + depth:.1f} C{cx + half * 0.5:.1f},{rim + depth:.1f} {cx + half * 0.92:.1f},{rim + depth * 0.8:.1f} {cx + half:.1f},{rim:.1f} Z"
    ry = half * 0.13
    return [
        _cls(_path(d, paint, LW), "basin"),
        _lit(f"M{cx - half * 0.94:.1f},{rim + 4:.1f} C{cx - half * 0.85:.1f},{rim + depth * 0.7:.1f} {cx - half * 0.6:.1f},{rim + depth * 0.9:.1f} {cx - half * 0.2:.1f},{rim + depth * 0.95:.1f} L{cx - half * 0.3:.1f},{rim + 4:.1f} Z", 0.32),
        _dim(f"M{cx + half * 0.94:.1f},{rim + 4:.1f} C{cx + half * 0.85:.1f},{rim + depth * 0.7:.1f} {cx + half * 0.6:.1f},{rim + depth * 0.9:.1f} {cx + half * 0.2:.1f},{rim + depth * 0.95:.1f} L{cx + half * 0.5:.1f},{rim + 4:.1f} Z", 0.14),
        _ellipse(cx, rim, half, ry, _tint(paint, 0.2), LW_DETAIL),
        _ellipse(cx, rim + 1, half * 0.9, ry * 0.76, WATER, 1.0),
        _lit(_oval(cx - half * 0.35, rim - ry * 0.1, half * 0.36, ry * 0.36), 0.45),
    ]


def _curtain(cx: float, half: float, y0: float, y1: float) -> list[str]:
    """Water falling all round a basin's lip from ``y0`` to ``y1``: a see-through sheet (``class="water"``)."""
    out = [_path(f"M{cx - half:.1f},{y0:.1f} Q{cx - half * 1.05:.1f},{y0 + 8:.1f} {cx - half * 1.05:.1f},{y1:.1f} Q{cx:.1f},{y1 + half * 0.14:.1f} {cx + half * 1.05:.1f},{y1:.1f} Q{cx + half * 1.05:.1f},{y0 + 8:.1f} {cx + half:.1f},{y0:.1f} Z", WATER, 1.0, ' class="water" fill-opacity="0.6"')]
    for k in range(7):
        x = cx + half * (-0.86 + 0.287 * k)
        out.append(_highlight(f"M{x:.1f},{y0 + 10 + 5 * (k % 3):.1f} L{x * 1.0:.1f},{y1 - 4 - 7 * (k % 2):.1f}", 3.0 if k % 2 else 5.0, 0.6))
    return out


def _pool(cx: float, half: float, y: float, ry: float, paint: str) -> list[str]:
    """The round pool a fountain stands in, its water seen from above, its wall down to the floor."""
    wall = f"M{cx - half:.1f},{y:.1f} L{cx - half:.1f},{FLOOR - ry:.1f} C{cx - half:.1f},{FLOOR - ry * 0.45:.1f} {cx - half * 0.55:.1f},{FLOOR:.1f} {cx:.1f},{FLOOR:.1f} C{cx + half * 0.55:.1f},{FLOOR:.1f} {cx + half:.1f},{FLOOR - ry * 0.45:.1f} {cx + half:.1f},{FLOOR - ry:.1f} L{cx + half:.1f},{y:.1f} Z"
    side = f"L{cx - half * 0.3:.1f},{FLOOR - 3:.1f} C{cx - half * 0.7:.1f},{FLOOR - ry * 0.25:.1f} {cx - half + 3:.1f},{FLOOR - ry * 0.6:.1f} {cx - half + 3:.1f},{FLOOR - ry:.1f} Z"
    shade = f"L{cx + half * 0.3:.1f},{FLOOR - 3:.1f} C{cx + half * 0.7:.1f},{FLOOR - ry * 0.25:.1f} {cx + half - 3:.1f},{FLOOR - ry * 0.6:.1f} {cx + half - 3:.1f},{FLOOR - ry:.1f} Z"
    return [_path(wall, paint, LW), _lit(f"M{cx - half + 3:.1f},{y:.1f} L{cx - half * 0.3:.1f},{y:.1f} {side}", 0.3), _dim(f"M{cx + half - 3:.1f},{y:.1f} L{cx + half * 0.3:.1f},{y:.1f} {shade}", 0.14),
            _ellipse(cx, y, half, ry, _tint(paint, 0.2), LW), _ellipse(cx, y + 2, half * 0.92, ry * 0.8, WATER, LW_DETAIL), _lit(_oval(cx - half * 0.4, y, half * 0.34, ry * 0.3), 0.4)]  # fmt: skip


#: Each basin's (center, rim, half-width, depth), lowest first, by a fountain's form and count.
BASINS: dict[str, dict[int, tuple[tuple[float, float, float, float], ...]]] = {
    "tiered": {
        1: ((200, 138, 134, 54),),
        2: ((200, 196, 134, 48), (200, 106, 92, 40)),
        3: ((200, 222, 136, 42), (200, 152, 104, 36), (200, 90, 72, 30)),
    },
    "wall": {
        1: ((200, 206, 104, 50),),
        2: ((200, 228, 112, 40), (200, 156, 86, 36)),
        3: ((200, 240, 114, 34), (200, 186, 94, 30), (200, 134, 74, 28)),
    },
    "tabletop": {
        1: ((200, 138, 146, 72),),
        2: ((258, 206, 108, 52), (130, 116, 96, 56)),
        3: ((288, 226, 80, 42), (196, 160, 80, 44), (106, 92, 74, 44)),
    },
}


def fountain(
    paint: str,
    fill: Fill,
    label: str | None,
    form: str = "tiered",
    basins: str = "1",
    material: str = "stone",
) -> list[str]:
    """A fountain with exactly ``basins`` basins (``class="basin"``), its water falling from each in
    a see-through sheet (``class="water"``), close up and lit from the left (gen#1372): a ``tiered``
    one on its column in a round pool, a ``wall`` one on its arched back panel over a trough, or a
    ``tabletop`` one, its bowls on stones in a tray; in ``stone``, ``metal`` or ``resin``."""
    _valid("fountain", form=form, basins=basins, material=material)
    bowls = BASINS[form][int(basins)]
    out: list[str] = [ground_shadow.ellipse(200, FLOOR, 176, 8)]
    _, peak, _, _ = bowls[-1]
    if form == "tiered":
        out += _pool(200, 170, 292, 36, paint)
        fall = 300.0
        for cx, rim, half, depth in bowls:
            foot = fall
            out += [_rect(cx - 20, rim + depth * 0.8, 40, max(8.0, foot - rim - depth * 0.8), paint, LW_DETAIL), _dim(_quad((cx + 6, rim + depth), (cx + 18, rim + depth), (cx + 18, foot - 2), (cx + 6, foot - 2)), 0.16)]
            out += [*_curtain(cx, half * 0.97, rim, foot), *_basin(cx, rim, half, depth, paint)]
            fall = rim + 2
        out += [_rect(190, peak - 30, 20, 32, paint, LW_DETAIL), _dot(200, peak - 36, 14, paint, width=LW_DETAIL), _dot(196, peak - 41, 4, WHITE),
                _path(f"M200,{peak - 48:.1f} C170,{peak - 66:.1f} 152,{peak - 40:.1f} 150,{peak - 2:.1f} L160,{peak - 2:.1f} C164,{peak - 30:.1f} 180,{peak - 46:.1f} 200,{peak - 40:.1f} C220,{peak - 46:.1f} 236,{peak - 30:.1f} 240,{peak - 2:.1f} L250,{peak - 2:.1f} C248,{peak - 40:.1f} 230,{peak - 66:.1f} 200,{peak - 48:.1f} Z", WATER, 1.0, ' class="water" fill-opacity="0.7"')]  # fmt: skip
        box = (50.0, 322.0, 300.0, 26.0)
    elif form == "wall":
        panel = "M62,340 L62,110 C62,20 338,20 338,110 L338,340 Z"
        out += [_path(panel, paint, LW), _lit("M66,336 L66,112 C66,62 110,46 160,44 L132,336 Z", 0.3), _dim("M334,336 L334,112 C334,66 300,50 262,46 L286,336 Z", 0.12),
                _path("M84,330 L84,116 C84,46 316,46 316,116 L316,330 Z", "none", LW_DETAIL),
                _dot(200, peak - 46, 22, METAL, width=LW_DETAIL), _dot(193, peak - 53, 6, WHITE), _dot(200, peak - 40, 7, INK),
                _path(f"M195,{peak - 38:.1f} L205,{peak - 38:.1f} L209,{peak:.1f} L191,{peak:.1f} Z", WATER, 1.0, ' class="water"')]  # fmt: skip
        fall = 312.0
        for cx, rim, half, depth in bowls:
            out += [*_curtain(cx, half * 0.8, rim, fall), *_basin(cx, rim, half, depth, paint)]
            fall = rim + 2
        out += [_path(_quad((44, 298), (356, 298), (366, 312), (34, 312)), WATER, LW_DETAIL), _lit(_quad((52, 300), (180, 300), (160, 310), (42, 310)), 0.4), _rect(34, 312, 332, 40, paint, LW), *_front(34, 312, 332, 40)]
        box = (62.0, 96.0, 276.0, 190.0)
    else:  # tabletop: bowls on stones, cascading into a tray of pebbles
        tray = 296.0
        out += [_path(_quad((50, tray - 22), (350, tray - 22), (372, tray), (28, tray)), WATER, LW_DETAIL), _lit(_quad((54, tray - 20), (180, tray - 20), (160, tray - 2), (36, tray - 2)), 0.4)]
        for cx, rim, half, depth in reversed(bowls):  # the highest stands farthest back
            post = half * 0.52
            out += [_path(_quad((cx - post * 0.8, rim + depth * 0.7), (cx + post * 0.8, rim + depth * 0.7), (cx + post, tray - 6), (cx - post, tray - 6)), _shade(paint, 0.12), LW_DETAIL),
                    _lit(_quad((cx - post * 0.76, rim + depth), (cx - post * 0.2, rim + depth), (cx - post * 0.3, tray - 8), (cx - post * 0.95, tray - 8)), 0.25),
                    *_curtain(cx, half * 0.97, rim, tray - 8), *_basin(cx, rim, half, depth, paint)]  # fmt: skip
        out += [_ellipse(52 + 33 * k, tray - 4, 17, 10, (TRUNK, "#a89a7c", "#6f6552")[k % 3], 1.0) for k in range(10)]
        out += [_path(_quad((28, tray), (372, tray), (350, FLOOR), (50, FLOOR)), paint, LW), _lit(_quad((32, tray + 2), (150, tray + 2), (140, FLOOR - 2), (52, FLOOR - 2)), 0.3), _dim(_quad((270, tray + 2), (368, tray + 2), (348, FLOOR - 2), (262, FLOOR - 2)), 0.12)]
        box = (60.0, tray, 280.0, FLOOR - tray)
    return out + _texture(material, *box, fill.base)


register(
    {"wall_art": wall_art, "decor_object": decor_object, "garden_statue": garden_statue,
     "faux_floral": faux_floral, "fountain": fountain},
)  # fmt: skip
