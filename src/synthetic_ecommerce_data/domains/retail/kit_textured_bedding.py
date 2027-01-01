"""The textured drawings of an eyeliner on its card, a mattress protector, a mattress topper, a bath
mat, a stack of towels, a bed pillow, a folded sheet set and a throw (gen#1191, slice 1).

:mod:`textured_looks` says which categories are drawn with :data:`DRAWINGS`; the plain drawings of
:mod:`kit_home`, :mod:`kit_softfurn` and :mod:`kit_bedding_storage` stay for every other use of
the shapes. Each is lit from the upper left by a gradient over the record's paint, so a print's
pattern still shows, with its own material on top: a quilt's stitching, foam's dimples, a mat's
pile, a towel's terry loops and woven border, a pillow's fill, a sheet's weave and a throw's knit.
Each keeps the params of the drawing it replaces (a topper's depth, a mat's texture, a pillow's
fill and support, a sheet's material, a throw's edge), and each fills at least half of the product
area at every size and pack sold, inside the product area (``tests/test_textured_bedding_1191.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_bedding_storage import GEL, SUPPORT, ZIP
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_home import MATTRESS_CM, _cm
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded
from synthetic_ecommerce_data.domains.retail.kit_textured_gifts import _round

Point = tuple[float, float]


def _at(a: Point, b: Point, t: float) -> Point:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _xy(p: Point) -> str:
    return f"{p[0]:.1f},{p[1]:.1f}"


def _on(quad: tuple[Point, Point, Point, Point], u: float, v: float) -> Point:
    """The point ``u`` along and ``v`` down the top face ``quad`` (A, B, C, D: back left, back
    right, front right, front left)."""
    a, b, c, d = quad
    return _at(_at(a, b, u), _at(d, c, u), v)


def _diamonds(quad: tuple[Point, Point, Point, Point], n: int) -> str:
    """A quilt's diamond stitching over a top face: two families of slanted seams, ``n`` each."""
    seams = []
    for k in range(-n, 2 * n):
        u0 = k / n
        for du in (0.5, -0.5):
            lo, hi = 0.0, 1.0
            if du > 0:
                lo, hi = max(lo, -u0 / du), min(hi, (1 - u0) / du)
            else:
                lo, hi = max(lo, (u0 - 1) / -du), min(hi, u0 / -du)
            if hi - lo > 0.05:
                seams.append(
                    f"M{_xy(_on(quad, u0 + du * lo, lo))} L{_xy(_on(quad, u0 + du * hi, hi))}"
                )
    return " ".join(seams)


# --------------------------------------------------------------------------
# Eyeliner
# --------------------------------------------------------------------------

_CARD = "M98,40 L302,40 Q314,40 314,52 L314,342 Q314,354 302,354 L98,354 Q86,354 86,342 L86,52 Q86,40 98,40 Z"
_HANG = "M182,56 L218,56 Q225,56 225,63 Q225,70 218,70 L182,70 Q175,70 175,63 Q175,56 182,56 Z"
_BLISTER = (
    "M84,190 L316,190 Q338,190 338,214 Q338,238 316,238 L84,238 Q62,238 62,214 Q62,190 84,190 Z"
)


def kohl(paint: str, fill: Fill, label: str | None) -> list[str]:
    """An eyeliner pencil as it is sold: under a clear blister on its hanging card, laid across
    it, its cap beside it, and a stroke of its shade printed on the card below."""
    card = _tint(fill.base, 0.86)
    band = _shade(fill.base, 0.1)
    pencil = [
        _path("M88,200 L262,200 L262,228 L88,228 Z", paint, 2.4),
        '<path d="M88,200 L262,200 L262,228 L88,228 Z" fill="url(#kohl-round)"/>',
        _path("M262,200 L304,210 L304,218 L262,228 Z", "#e8c99a", 2.4),
        _path("M296,208 L322,214 L296,220 Z", _shade(fill.base, 0.25), LW_DETAIL),
        _path(
            "M70,199 L96,199 L96,229 L70,229 Q64,229 64,223 L64,205 Q64,199 70,199 Z",
            fill.accent,
            2.4,
        ),
        _path("M96,199 L106,199 L106,229 L96,229 Z", "#cfd5da", LW_DETAIL),
        _highlight("M112,206 L256,206", 3, 0.5),
        _lit(_BLISTER, 0.18),
        _path(_BLISTER, "none", 1.6, ' stroke-opacity=".6"'),
        _highlight("M90,196 L300,196", 3, 0.7),
    ]
    return [
        _light("kohl-light", 0.36, 0.26),
        _round("kohl-round", 0.4, 0.34).replace('x2="1" y2="0"', 'x2="0" y2="1"'),
        _path(_CARD, card, 2.4),
        f'<path d="{_CARD}" fill="url(#kohl-light)"/>',
        _path("M98,40 L302,40 Q314,40 314,52 L314,96 L86,96 L86,52 Q86,40 98,40 Z", band, 2.4),
        '<path d="M98,40 L302,40 Q314,40 314,52 L314,96 L86,96 L86,52 Q86,40 98,40 Z" fill="url(#kohl-light)"/>',
        _path(_HANG, "#fbfaf6", 1.6),
        _line("M110,80 L196,80 M110,88 L160,88", 3, ' stroke-opacity=".45"', "#ffffff"),
        _dim("M300,40 Q314,40 314,52 L314,342 Q314,354 302,354 L298,354 L298,40 Z", 0.12),
        f'<g transform="rotate(-30 200 214)">{"".join(pencil)}</g>',
        _line("M112,320 Q160,298 210,312 T290,298", 9, "", fill.base),
        _highlight("M118,314 Q160,298 206,308", 2, 0.35),
    ]


# --------------------------------------------------------------------------
# Mattress protector and topper
# --------------------------------------------------------------------------

#: The top face of a mattress seen from the front and a little above, A B C D.
_TOP = ((80.0, 0.0), (360.0, 0.0), (320.0, 120.0), (40.0, 120.0))


def _face(y: float) -> tuple[Point, Point, Point, Point]:
    return tuple((x, ty + y) for x, ty in _TOP)  # type: ignore[return-value]


def _slab(y: float, h: float) -> tuple[str, str, str]:
    """The top, front and right side of a block whose top face starts at ``y``, ``h`` deep."""
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = _face(y)
    top = f"M{ax},{ay} L{bx},{by} L{cx},{cy} L{dx},{dy} Z"
    front = f"M{dx},{dy} L{cx},{cy} L{cx},{cy + h} L{dx},{dy + h} Z"
    side = f"M{bx},{by} L{cx},{cy} L{cx},{cy + h} L{bx},{by + h} Z"
    return top, front, side


_DROP = "M0,-24 C8,-10 15,-2 15,8 A15,15 0 0 1 -15,8 C-15,-2 -8,-10 0,-24 Z"


def protector(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A waterproof mattress protector fitted on a deep mattress: a quilted top in diamonds inside
    a stitched border, deep jersey sides gathered by elastic under the mattress, and beads of
    water standing on the top."""
    y, h = 66.0, 136.0
    top, front, side = _slab(y, h)
    face = _face(y)
    skirt = _shade(fill.base, 0.06)
    seam = _shade(fill.base, 0.35)
    (_, _), (bx, by), (cx, cy), (dx, dy) = face
    gathers = (
        " ".join(
            f"M{x:.1f},{cy + h - 2} L{x + 1:.1f},{cy + h - 14}"
            for x in range(int(dx) + 8, int(cx), 12)
        )
        + " "
        + " ".join(
            f"M{_xy(_at((cx, cy + h), (bx, by + h), t))} l1,-12" for t in (0.2, 0.4, 0.6, 0.8)
        )
    )
    border = " ".join(
        f"M{_xy(_on(face, u0, v0))} L{_xy(_on(face, u1, v1))}"
        for (u0, v0), (u1, v1) in (
            ((0.03, 0.06), (0.97, 0.06)),
            ((0.97, 0.06), (0.97, 0.94)),
            ((0.97, 0.94), (0.03, 0.94)),
            ((0.03, 0.94), (0.03, 0.06)),
        )
    )
    drops = "".join(
        f'<g transform="translate({x} {yy}) scale({s})">{_path(_DROP, "#8cc8ee", 2)}'
        f"{_highlight('M-6,-4 Q-8,4 -4,8', 3, 0.8)}</g>"
        for (x, yy), s in (((210, y + 50), 0.9), ((262, y + 70), 0.6), ((156, y + 84), 0.5))
    )
    return [
        _light("quilt-light", 0.34, 0.24),
        _shadow(200, 330, 170),
        *_shaded(side, skirt, "quilt-light"),
        _dim(side, 0.2),
        *_shaded(front, skirt, "quilt-light"),
        _dim(f"M{dx},{dy + h - 26} L{cx},{cy + h - 26} L{cx},{cy + h} L{dx},{dy + h} Z", 0.1),
        _line(gathers, 1.2, ' stroke-opacity=".55"', seam),
        _line(f"M{dx},{dy + h - 26} L{cx},{cy + h - 26} L{bx},{by + h - 26}", 1.4, ' stroke-dasharray="6 4"', seam),
        *_shaded(top, paint, "quilt-light"),
        _line(_diamonds(face, 6), 1.2, ' stroke-dasharray="4 3" stroke-opacity=".6"', seam),
        _line(border, 1.4, ' stroke-dasharray="6 4"', seam),
        _path(f"M{dx},{dy} L{cx},{cy} L{bx},{by}", "none", 3.4, "", _shade(fill.base, 0.2)),
        _highlight(f"M{dx + 12},{dy - 4} L{cx - 10},{cy - 4}", 4, 0.45),
        _highlight("M100,74 L340,74", 3, 0.4),
        drops,
    ]  # fmt: skip


#: The px a centimetre of a topper and its mattress is drawn at.
FOAM_PX_PER_CM = 5.0


def foam(paint: str, fill: Fill, label: str | None, depth: str = "5cm") -> list[str]:
    """A memory foam topper on its mattress: the topper's dimpled cover ``depth`` deep, at the same
    scale as the white mattress under it, held at each corner by an elastic strap."""
    t = _cm(depth) * FOAM_PX_PER_CM
    h = MATTRESS_CM * FOAM_PX_PER_CM
    y = 330 - 120 - t - h
    m_top, m_front, m_side = _slab(y + t, h)
    top, front, side = _slab(y, t)
    face = _face(y)
    (_, _), (bx, by), (cx, cy), (dx, dy) = face
    mattress = "#f3f1ec"
    seam = _shade(fill.base, 0.4)
    dimples = "".join(
        f'<ellipse cx="{p[0]:.1f}" cy="{p[1]:.1f}" rx="5" ry="2.6" fill="#000000" fill-opacity=".16"/>'
        for j in range(1, 6)
        for k in range(1, 10)
        if (p := _on(face, (k - 0.5 * (j % 2)) / 9.5, j / 6))
    )
    straps = " ".join(
        f"M{x},{yy} L{x},{yy + h * 0.7:.1f}" for x, yy in ((dx + 18, dy + t), (cx - 18, cy + t))
    )
    return [
        _light("foam-light", 0.34, 0.26),
        _shadow(200, 334, 170),
        '<g data-part="mattress">',
        *_shaded(m_side, mattress, "foam-light"),
        _dim(m_side, 0.18),
        *_shaded(m_front, mattress, "foam-light"),
        _line(f"M{dx},{dy + t + h / 2:.1f} L{cx},{cy + t + h / 2:.1f}", 1.2, ' stroke-dasharray="5 4" stroke-opacity=".5"'),
        _path(m_top, mattress, 2),
        "</g>",
        f'<g data-part="topper" data-depth-px="{t:g}">',
        *_shaded(side, paint, "foam-light"),
        _dim(side, 0.22),
        *_shaded(front, paint, "foam-light"),
        _dim(front, 0.06),
        *_shaded(top, paint, "foam-light"),
        dimples,
        _line(_diamonds(face, 5), 1.0, ' stroke-opacity=".35"', seam),
        _path(f"M{dx},{dy} L{cx},{cy} L{bx},{by}", "none", 3.2, "", _shade(fill.base, 0.2)),
        _highlight(f"M{dx + 12},{dy - 4} L{cx - 10},{cy - 4}", 4, 0.45),
        _highlight(f"M100,{y + 8} L340,{y + 8}", 3, 0.4),
        "</g>",
        _line(straps, 7, "", "#3b3a38"),
        _line(straps, 2, ' stroke-opacity=".4"', "#ffffff"),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Bath mat
# --------------------------------------------------------------------------

_MAT = "M100,84 L300,84 Q312,84 314,94 L362,312 Q364,326 350,326 L50,326 Q36,326 38,312 L86,94 Q88,84 100,84 Z"
_MAT_RIM = "M38,312 Q36,326 50,326 L350,326 Q364,326 362,312 L362,324 Q364,338 350,338 L50,338 Q36,338 38,324 Z"


def _across(y: float, inset: float = 0.0) -> tuple[float, float]:
    """The mat's left and right edges at height ``y``."""
    run = (y - 84) * 48 / 242
    return 88 - run + inset, 312 + run - inset


def pile(paint: str, fill: Fill, label: str | None, texture: str = "ribbed") -> list[str]:
    """A bath mat lying on the floor in perspective, its thick pile edge in front: ``texture`` is
    ``ribbed`` (raised ribs, each lit along its top), ``tufted`` (a grid of tufts, one
    ``class="tuft"`` each) or ``slatted`` (bamboo slats on two cords)."""
    dark = _shade(fill.base, 0.3)
    t = texture.lower()
    out = [
        _light("pile-light", 0.32, 0.26),
        _shadow(200, 340, 168),
        _path(_MAT_RIM, _shade(fill.base, 0.12), 2.4),
        _dim(_MAT_RIM, 0.14),
        *_shaded(_MAT, paint, "pile-light"),
    ]
    if t == "slatted":
        wood = _tint(fill.base, 0.45)
        for i in range(11):
            y = 98 + i * 21
            x0, x1 = _across(y, 6)
            x2, x3 = _across(y + 14, 6)
            out.append(
                _path(
                    f"M{x0:.1f},{y} L{x1:.1f},{y} L{x3:.1f},{y + 14} L{x2:.1f},{y + 14} Z",
                    wood,
                    1.6,
                )
            )
            out.append(_highlight(f"M{x0 + 6:.1f},{y + 3} L{x1 - 6:.1f},{y + 3}", 2, 0.5))
        out.append(_line("M150,86 L120,324 M250,86 L280,324", 2.4, "", "#8d949c"))
    elif t == "tufted":
        for r in range(4):
            for c in range(7):
                y = 118 + r * 56
                x0, x1 = _across(y, 24)
                x = x0 + (x1 - x0) * (c + 0.5 * (r % 2) + 0.25) / 7.5
                rx, ry = 12 + r * 2, 8 + r
                out.append(
                    f'<ellipse class="tuft" cx="{x:.1f}" cy="{y}" rx="{rx}" ry="{ry}" fill="{_tint(fill.base, 0.25)}" stroke="{INK}" stroke-width="1.8"/>'
                )
                out.append(
                    _highlight(
                        f"M{x - rx / 2:.1f},{y - ry / 3:.1f} L{x + rx / 3:.1f},{y - ry / 2:.1f}",
                        2,
                        0.5,
                    )
                )
    else:
        for i in range(1, 11):
            y = 84 + i * 22
            x0, x1 = _across(y, 10)
            out.append(_line(f"M{x0:.1f},{y} L{x1:.1f},{y}", 3, ' stroke-opacity=".45"', dark))
            out.append(_highlight(f"M{x0 + 4:.1f},{y - 5} L{x1 - 4:.1f},{y - 5}", 2.4, 0.35))
    out.append(
        _line(
            "M96,100 L304,100 L350,316 L50,316 Z",
            1.2,
            ' stroke-dasharray="5 4" stroke-opacity=".5"',
            dark,
        )
    )
    out.append(_highlight("M104,92 L296,92", 4, 0.4))
    return out


# --------------------------------------------------------------------------
# Towels
# --------------------------------------------------------------------------

#: towels in the stack -> the height of each folded towel's face.
_TOWEL_H = {1: 250, 2: 124, 3: 82}


def terry(paint: str, fill: Fill, label: str | None, folded: str = "3") -> list[str]:
    """A stack of folded terry towels, three unless told otherwise: each folded edge rounded at
    the left, rows of loops across the face, a woven border band near the end and a stitched hem;
    each towel shades the one beneath it."""
    n = max(1, min(3, int(folded)))
    h = _TOWEL_H[n]
    loops = _shade(fill.base, 0.25)
    band = _tint(fill.base, 0.35) if fill.pattern == "solid" else "#ffffff"
    out = [_light("terry-light", 0.32, 0.28), _shadow(200, 344, 162)]
    for k in range(n):
        y = 336 - (k + 1) * h
        x0 = 50 + 6 * (k % 2)
        x1 = x0 + 300
        d = f"M{x0 + 34},{y} L{x1},{y} L{x1},{y + h} L{x0 + 34},{y + h} Q{x0},{y + h} {x0},{y + h / 2:g} Q{x0},{y} {x0 + 34},{y} Z"
        rows = " ".join(f"M{x0 + 24},{yy} L{x1 - 64},{yy}" for yy in range(y + 10, y + h - 4, 8))
        out += [
            *_shaded(d, paint, "terry-light"),
            _line(rows, 2, ' stroke-dasharray="1.5 3.5" stroke-opacity=".4"', loops),
            _path(
                f"M{x1 - 58},{y} L{x1 - 30},{y} L{x1 - 30},{y + h} L{x1 - 58},{y + h} Z",
                band,
                LW_DETAIL,
            ),
            _line(
                f"M{x1 - 54},{y + 2} L{x1 - 54},{y + h - 2} M{x1 - 34},{y + 2} L{x1 - 34},{y + h - 2}",
                1.2,
                ' stroke-dasharray="3 2"',
                loops,
            ),
            _line(
                " ".join(f"M{x1},{yy} L{x1 - 8},{yy}" for yy in range(y + 12, y + h - 4, 14)), 1.2
            ),
            _line(
                f"M{x0 + 12},{y + h / 2:g} Q{x0 + 40},{y + h / 2 + 4:g} {x0 + 60},{y + h / 2:g}",
                1.4,
                ' stroke-opacity=".5"',
            ),
            _dim(
                f"M{x0 + 20},{y + h - 10} L{x1},{y + h - 10} L{x1},{y + h} L{x0 + 34},{y + h} Q{x0 + 14},{y + h} {x0 + 6},{y + h - 10} Z",
                0.12,
            ),
            _highlight(f"M{x0 + 30},{y + 6} L{x1 - 70},{y + 6}", 3.5, 0.45),
        ]
    return out


# --------------------------------------------------------------------------
# Bed pillow
# --------------------------------------------------------------------------


def plump(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "down alternative",
    support: str = "medium",
) -> list[str]:
    """A bed pillow from the front: ``kind`` is the fill, which sets the cover's make, and
    ``support`` how far its sides bulge and how deep the gusset below the face stands."""
    out_by, deep = SUPPORT[support]
    bulge, side = out_by * 1.2, deep * 1.5
    x0, x1, y0 = 54, 346, 84
    y1 = 330 - side
    if kind in ("memory foam", "cooling gel"):  # a solid block: straight sides, round corners
        face = f"M{x0 + 22},{y0} L{x1 - 22},{y0} Q{x1},{y0} {x1},{y0 + 22} L{x1},{y1 - 22} Q{x1},{y1} {x1 - 22},{y1} L{x0 + 22},{y1} Q{x0},{y1} {x0},{y1 - 22} L{x0},{y0 + 22} Q{x0},{y0} {x0 + 22},{y0} Z"
    else:
        mid = (y0 + y1) / 2
        face = f"M{x0},{y0} Q200,{y0 - bulge:g} {x1},{y0} Q{x1 + bulge:g},{mid:g} {x1},{y1} Q200,{y1 + bulge:g} {x0},{y1} Q{x0 - bulge:g},{mid:g} {x0},{y0} Z"
    out = [
        _light("plump-light", 0.34, 0.26),
        _shadow(200, 340, 150),
        _path(
            f"M{x0 + 6},{y1 - 8} L{x1 - 6},{y1 - 8} L{x1 - 14},{y1 + side:g} L{x0 + 14},{y1 + side:g} Z",
            _shade(fill.base, 0.12),
            2.4,
        ),
        _dim(
            f"M{x0 + 6},{y1 - 8} L{x1 - 6},{y1 - 8} L{x1 - 14},{y1 + side:g} L{x0 + 14},{y1 + side:g} Z",
            0.12,
        ),
        *_shaded(face, paint, "plump-light"),
        _lit(
            f"M120,{y0 + 40} Q200,{y0 + 14} 280,{y0 + 40} Q300,{(y0 + y1) / 2:g} 270,{y1 - 50} Q200,{y1 - 30} 130,{y1 - 50} Q100,{(y0 + y1) / 2:g} 120,{y0 + 40} Z",
            0.12,
        ),
        _dim(
            f"M{x0 + 10},{y1 - 24} Q200,{y1 + bulge / 2 - 6:g} {x1 - 10},{y1 - 24} Q200,{y1 + bulge / 2 + 4:g} {x0 + 10},{y1 - 24} Z",
            0.12,
        ),
    ]
    if kind == "down alternative":  # a quilted cover
        for x in range(x0 + 34, x1 - 30, 52):
            out.append(
                _line(
                    f"M{x},{y0 + 14} L{x + 36},{y1 - 14} M{x + 36},{y0 + 14} L{x},{y1 - 14}",
                    1.0,
                    ' stroke-opacity=".45" stroke-dasharray="5 4"',
                )
            )
    elif kind == "memory foam":  # air holes in the foam
        for row, y in enumerate(range(y0 + 34, int(y1) - 20, 30)):
            for x in range(x0 + 34 + 15 * (row % 2), x1 - 24, 30):
                out.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#000000" fill-opacity=".14"/>')
    elif kind == "cooling gel":  # a gel layer across the top of the foam
        out.append(
            _path(
                f"M{x0 + 16},{y0 + 12} L{x1 - 16},{y0 + 12} L{x1 - 16},{y0 + 56} Q200,{y0 + 72} {x0 + 16},{y0 + 56} Z",
                GEL,
                1.0,
                ' fill-opacity=".85"',
            )
        )
        out.append(
            _highlight(
                f"M{x0 + 44},{y0 + 30} Q150,{y0 + 22} 200,{y0 + 30} T{x1 - 44},{y0 + 30}", 4, 0.6
            )
        )
    elif kind == "shredded memory foam":  # a zip along the foot, the shredded fill in lumps
        out.append(_line(f"M{x0 + 30},{y1 - 16} L{x1 - 30},{y1 - 16}", 3, "", ZIP))
        out.append(
            _line(
                " ".join(f"M{x},{y1 - 20} L{x},{y1 - 12}" for x in range(x0 + 34, x1 - 30, 8)),
                1.0,
                "",
                ZIP,
            )
        )
        for cx, cy in ((140, y0 + 56), (214, y0 + 80), (268, y0 + 50), (176, y0 + 110)):
            out.append(_line(f"M{cx - 16},{cy} q8,-10 16,0 t16,0", 1.2, ' stroke-opacity=".4"'))
    else:  # feather: a piped edge and pointed corners
        out.append(
            _path(
                face, "none", 1.2, ' transform="translate(200 210) scale(.92) translate(-200 -210)"'
            )
        )
        for (px, py), (dx, dy) in (
            ((x0, y0), (-10, -8)),
            ((x1, y0), (10, -8)),
            ((x0, y1), (-10, 8)),
            ((x1, y1), (10, 8)),
        ):
            out.append(_line(f"M{px},{py} L{px + dx},{py + dy}", 2.0))
    out.append(_highlight(f"M{x0 + 34},{y0 + 28} Q150,{y0 + 10} 200,{y0 + 10}", 6, 0.35))
    return out


# --------------------------------------------------------------------------
# Sheet set
# --------------------------------------------------------------------------

#: (top, height, inset) of each folded layer, bottom first: the flat sheet, the fitted sheet,
#: the pillowcases.
_LAYERS = ((232, 100, 0), (150, 82, 16), (88, 62, 32))


def folded_sheets(
    paint: str, fill: Fill, label: str | None, kind: str = "cotton percale"
) -> list[str]:
    """A sheet set folded in a stack of three (the flat sheet, the fitted sheet and the
    pillowcases), held by a paper band; ``kind`` is the material, which sets the weave."""
    soft = kind in ("microfiber", "bamboo", "flannel")
    r = 30 if soft else 18
    weave = _shade(fill.base, 0.3)
    out = [_light("sheet-light", 0.32, 0.26), _shadow(200, 340, 166)]
    for y, h, inset in _LAYERS:
        x0, x1 = 44 + inset, 356 - inset
        d = f"M{x0 + r},{y} L{x1 - 6},{y} Q{x1},{y} {x1},{y + 6} L{x1},{y + h - 6} Q{x1},{y + h} {x1 - 6},{y + h} L{x0 + r},{y + h} Q{x0},{y + h} {x0},{y + h / 2:g} Q{x0},{y} {x0 + r},{y} Z"
        out += [
            *_shaded(d, paint, "sheet-light"),
            _dim(
                f"M{x0 + 10},{y + h - 12} L{x1},{y + h - 12} L{x1},{y + h} L{x0 + r},{y + h} Q{x0 + 4},{y + h} {x0 + 2},{y + h - 12} Z",
                0.12,
            ),
        ]
        out.append(
            _line(
                f"M{x0 + 14},{y + h / 3:g} Q{x0 + 40},{y + h / 3 + 3:g} {x0 + 70},{y + h / 3:g} M{x0 + 14},{y + 2 * h / 3:g} Q{x0 + 40},{y + 2 * h / 3 + 3:g} {x0 + 70},{y + 2 * h / 3:g}",
                1.2,
                ' stroke-opacity=".45"',
            )
        )
        if kind == "cotton percale":
            out.append(
                _line(
                    " ".join(
                        f"M{x0 + 30},{yy} L{x1 - 10},{yy}" for yy in range(y + 10, y + h - 6, 10)
                    ),
                    0.8,
                    ' stroke-opacity=".25"',
                    weave,
                )
            )
        elif kind == "cotton sateen":
            out.append(
                _highlight(
                    f"M{x0 + 16},{y + 12} Q{(x0 + x1) / 2},{y + 4} {x1 - 12},{y + 12}", 7, 0.55
                )
            )
        elif kind == "flannel":
            out.append(
                _line(
                    " ".join(f"M{x},{y + 4} L{x},{y + h - 4}" for x in range(x0 + 30, x1, 36)),
                    3,
                    ' stroke-opacity=".25"',
                    weave,
                )
            )
            out.append(
                _line(
                    " ".join(f"M{x0 + 20},{yy} L{x1 - 4},{yy}" for yy in range(y + 18, y + h, 30)),
                    3,
                    ' stroke-opacity=".25"',
                    weave,
                )
            )
        elif kind == "linen":
            out.append(
                _line(
                    " ".join(
                        f"M{x0 + 34 + (yy * 7) % 40},{yy} l{40 + (yy * 3) % 30},0"
                        for yy in range(y + 12, y + h - 6, 11)
                    ),
                    1.4,
                    ' stroke-opacity=".35"',
                    weave,
                )
            )
        elif kind == "bamboo":  # a silky drape: a wave of light along the fold
            mid = y + h / 2
            out.append(
                _highlight(
                    f"M{x0 + 30},{mid:g} Q{x0 + 70},{mid - 10:g} {x0 + 110},{mid:g} T{x0 + 190},{mid:g} T{x1 - 20},{mid:g}",
                    6,
                    0.4,
                )
            )
        else:  # microfiber: a brushed, soft sheen and no weave
            out.append(
                _highlight(
                    f"M{x0 + 30},{y + h / 2:g} Q{(x0 + x1) / 2},{y + h / 2 - 10:g} {x1 - 20},{y + h / 2:g}",
                    10,
                    0.25,
                )
            )
        out.append(_highlight(f"M{x0 + r},{y + 5} L{x1 - 12},{y + 5}", 3, 0.45))
    out += [
        _path("M236,84 L282,84 L282,336 L236,336 Z", "#f4f1ea", 2.4, ' class="band"'),
        '<path d="M236,84 L282,84 L282,336 L236,336 Z" fill="url(#sheet-light)"/>',
        _line("M246,190 L272,190 M246,200 L266,200", 3, ' stroke-opacity=".5"', weave),
    ]
    return out


# --------------------------------------------------------------------------
# Throw
# --------------------------------------------------------------------------

_SOFA_BACK = "M150,96 L352,96 Q362,96 362,106 L362,240 L150,240 Z"
_SOFA_SEAT = "M150,226 L362,226 L362,300 L150,300 Z"
_SOFA_BASE = "M150,300 L362,300 L362,330 L150,330 Z"
_THROW = "M38,152 Q38,100 110,100 Q182,100 186,152 L204,330 Q120,338 38,330 Z"
_THROW_END = "M184,214 Q236,202 286,222 L298,296 Q244,310 196,302 Z"


def draped(paint: str, fill: Fill, label: str | None, edge: str = "fringe") -> list[str]:
    """A knitted throw over the arm of a sofa, its end folded onto the seat. ``edge`` is
    ``fringe`` (tassels), ``bound`` (a binding stitched round the hem) or ``pompom`` (a row of
    pom-poms)."""
    dark = _shade(fill.base, 0.3)
    knit = " ".join(
        f"M{x},{108 + abs(x - 110) // 5} Q{x + (x - 110) / 12:.1f},230 {x + (x - 110) / 8:.1f},328"
        for x in range(52, 184, 11)
    )
    out = [
        _light("throw-light", 0.34, 0.28),
        _shadow(200, 338, 172),
        *_shaded(_SOFA_BACK, "#a9a49a", "throw-light"),
        *_shaded(_SOFA_SEAT, "#bdb8ac", "throw-light"),
        _path(_SOFA_BASE, "#8d887e", 2.4),
        _dim(_SOFA_BASE, 0.12),
        _highlight("M160,232 L352,232", 3, 0.35),
        *_shaded(_THROW_END, paint, "throw-light"),
        _line(
            "M196,230 Q240,220 284,236 M198,266 Q244,258 292,270", 1.4, ' stroke-opacity=".5"', dark
        ),
        *_shaded(_THROW, paint, "throw-light"),
        _line(knit, 1.0, ' stroke-opacity=".3"', dark),
        _dim("M120,110 Q160,140 160,330 L136,332 Q140,180 110,112 Z", 0.12),
        _dim("M178,150 L196,330 L184,331 L168,156 Z", 0.16),
        _lit("M60,128 Q72,106 110,104 Q90,120 80,160 L70,320 L54,320 Z", 0.18),
        _line("M96,142 Q94,230 88,326 M150,140 Q154,230 162,326", 1.8, "", dark),
        _highlight("M70,118 Q110,106 164,118", 4, 0.4),
    ]
    xs = [52 + i * 20 for i in range(8)]
    e = edge.lower()
    if e == "fringe":
        out += [
            _line(f"M{x},{331 + i % 2} l0,22", 2.6, ' class="fringe"') for i, x in enumerate(xs)
        ]
    elif e == "pompom":
        out += [
            f'<ellipse class="pompom" cx="{x}" cy="{338}" rx="7" ry="7" fill="{_tint(fill.base, 0.4)}" stroke="{INK}" stroke-width="2.2"/>'
            for x in xs
        ]
    else:
        out.append(
            _path("M38,322 Q120,330 204,322 L205,330 Q120,338 38,330 Z", _shade(fill.base, 0.25), 2)
        )
        out.append(_line("M42,326 Q120,333 202,326", 1.2, ' stroke-dasharray="4 3"', "#ffffff"))
    return out


DRAWINGS = {
    "kohl": kohl,
    "protector": protector,
    "foam": foam,
    "pile": pile,
    "terry": terry,
    "plump": plump,
    "folded_sheets": folded_sheets,
    "draped": draped,
}
