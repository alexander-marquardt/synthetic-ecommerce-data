"""Prescription Glasses (gen#1520, slice 3): Eyewear > Glasses > Prescription Glasses.

Frames sold to take the shopper's own prescription lenses: the first glasses whose primary path
is Eyewear, so the department holds primary paths as well as further ones. A frame is a shape
(``frame_shape``, the drawing's ``frame``) in a material (``frame_material``), and states its
width (``frame_width``) and that it takes prescription lenses. The SKU axis is the frame color.
A breadth type: ``derivable`` True, so the scaled build draws more frames by the shape the title
shows; the material is not in the title, so a derived frame keeps its template's. The ceiling
build holds about 150 SKUs, the unit gen#1520 counts in.

The drawing, ``spectacles``, is shared with the reading glasses (:mod:`reading_glasses`). It draws
the textured style of gen#1559: the pair stands in front of its open hard case, both shaded, so a
picture has a highlight and a shadow and fills over half of the product area, as a pair on a
retailer's page is shown with the case it comes with. Every name here is invented.
"""

# ruff: noqa: E501 -- data rows and SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    register,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Row, TypeSpec, a, cw

PATH = ("Eyewear", "Glasses", "Prescription Glasses")
_C, _B = "Clearholm", "Brightmere"

_K = 0.5523  # a cubic Bezier quarter circle


def _oval(cx: float, cy: float, rx: float, ry: float) -> str:
    k, j = _K * rx, _K * ry
    return (f"M{cx - rx:g},{cy:g} C{cx - rx:g},{cy - j:g} {cx - k:g},{cy - ry:g} {cx:g},{cy - ry:g} "
            f"C{cx + k:g},{cy - ry:g} {cx + rx:g},{cy - j:g} {cx + rx:g},{cy:g} "
            f"C{cx + rx:g},{cy + j:g} {cx + k:g},{cy + ry:g} {cx:g},{cy + ry:g} "
            f"C{cx - k:g},{cy + ry:g} {cx - rx:g},{cy + j:g} {cx - rx:g},{cy:g} Z")  # fmt: skip


def _box(cx: float, cy: float, w: float, h: float, r: float) -> str:
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    return (f"M{x0 + r:g},{y0:g} L{x1 - r:g},{y0:g} Q{x1:g},{y0:g} {x1:g},{y0 + r:g} L{x1:g},{y1 - r:g} "
            f"Q{x1:g},{y1:g} {x1 - r:g},{y1:g} L{x0 + r:g},{y1:g} Q{x0:g},{y1:g} {x0:g},{y1 - r:g} "
            f"L{x0:g},{y0 + r:g} Q{x0:g},{y0:g} {x0 + r:g},{y0:g} Z")  # fmt: skip


def _cat_eye(cx: float, cy: float, s: float) -> str:
    # the left lens: its outer corner (the left) sweeps up
    return (f"M{cx - 62 * s:g},{cy - 34 * s:g} Q{cx:g},{cy - 46 * s:g} {cx + 54 * s:g},{cy - 28 * s:g} "
            f"Q{cx + 60 * s:g},{cy + 30 * s:g} {cx + 10 * s:g},{cy + 40 * s:g} "
            f"Q{cx - 50 * s:g},{cy + 44 * s:g} {cx - 62 * s:g},{cy - 34 * s:g} Z")  # fmt: skip


def _lens_outline(frame: str, cx: float, cy: float, s: float) -> str:
    """The left lens of a ``frame``, centred on (cx, cy), at scale ``s`` (the rim is the lens at
    a larger scale)."""
    if frame == "round":
        return _oval(cx, cy, 52 * s, 52 * s)
    if frame == "oval":
        return _oval(cx, cy, 54 * s, 40 * s)
    if frame == "square":
        return _box(cx, cy, 108 * s, 96 * s, 18 * s)
    if frame == "cat-eye":
        return _cat_eye(cx, cy, s)
    return _box(cx, cy, 108 * s, 72 * s, 14 * s)  # rectangle, browline


#: The left lens's centre: every rim (the lens at 1.16) ends short of the middle, 200.
_CX = 132
_CASE = "spectacles-case"
_LENS = "spectacles-lens"
_LID = "M58,196 Q58,116 116,108 L284,108 Q342,116 342,196 Z"
_LINING = "M80,196 Q82,134 124,128 L276,128 Q318,134 320,196 Z"
_BASE = "M34,236 Q34,192 82,192 L318,192 Q366,192 366,236 L366,300 Q366,354 302,354 L98,354 Q34,354 34,300 Z"


def spectacles(paint: str, fill: Fill, label: str | None, frame: str = "rectangle", rim: str = "full") -> list[str]:
    """A pair of glasses seen from the front, standing in its open hard case. ``frame`` is the
    lens shape: round, oval, square, rectangle, cat-eye (upswept outer corners) or browline (a
    heavy bar along the top of a rectangle lens). ``rim`` ``full`` rings each lens in the frame's
    color; ``half`` is a half-eye reader, a shallow lens with a bar along its top and a thin wire
    below. The frame takes the style's color; the case is the same charcoal for every pair."""
    frame, rim = frame.lower(), rim.lower()
    dark = _shade(fill.base, 0.35)
    cy, s = (262, 0.8) if rim == "half" else (246, 1.0)
    out = [
        f'<defs><linearGradient id="{_CASE}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#5a5f69"/><stop offset="1" stop-color="#2a2d33"/></linearGradient>'
        f'<linearGradient id="{_LENS}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#f4f8fb"/><stop offset="1" stop-color="#cfdde8"/></linearGradient></defs>',
        _path(_LID, f"url(#{_CASE})", LW),
        _path(_LINING, "#c9c2b4", LW_DETAIL),
        _path(_BASE, f"url(#{_CASE})", LW),
        _highlight("M70,214 Q200,200 330,214", 5, 0.35),
        f'<path d="{_oval(200, cy + 58 * s, 150, 14)}" fill="#000000" fill-opacity=".28"/>',
    ]
    side: list[str] = [_line(f"M{_CX - 66 * s:g},{cy - 22 * s:g} L64,{cy - 74 * s:g}", 9, stroke=INK),
                       _line(f"M{_CX - 66 * s:g},{cy - 22 * s:g} L64,{cy - 74 * s:g}", 5.5, stroke=paint)]  # fmt: skip
    lens = _lens_outline(frame, _CX, cy, s * (0.62 if rim == "half" else 1.0))
    if rim == "half":
        side += [
            _path(lens, f"url(#{_LENS})", LW_DETAIL, ' fill-opacity=".9"'),
            _line(lens, 2.2, stroke=dark),
            _path(_box(_CX, cy - 26 * s, 130 * s, 14 * s, 6 * s), paint, LW),
        ]
    else:
        side += [
            _path(_lens_outline(frame, _CX, cy, s * 1.16), paint, LW),
            _path(lens, f"url(#{_LENS})", LW_DETAIL, ' fill-opacity=".92"'),
            _line(lens, 3, stroke=dark),
        ]
        if frame == "browline":
            side += [_path(_box(_CX, cy - 30 * s, 126 * s, 26 * s, 10 * s), dark, LW)]
    side += [
        _highlight(f"M{_CX - 34 * s:g},{cy - 8 * s:g} Q{_CX - 26 * s:g},{cy - 26 * s:g} {_CX - 6 * s:g},{cy - 30 * s:g}", 6, 0.85),
        _line(f"M{_CX + 50 * s:g},{cy + 8 * s:g} Q{_CX + 54 * s:g},{cy + 14 * s:g} {_CX + 50 * s:g},{cy + 20 * s:g}", 3, stroke=dark),
    ]
    out += ["".join(side), f'<g transform="translate(400 0) scale(-1 1)">{"".join(side)}</g>']
    out += [_line(f"M176,{cy - 20 * s:g} Q200,{cy - 34 * s:g} 224,{cy - 20 * s:g}", 9, stroke=INK),
            _line(f"M176,{cy - 20 * s:g} Q200,{cy - 34 * s:g} 224,{cy - 20 * s:g}", 5.5, stroke=paint)]  # fmt: skip
    return out


register({"spectacles": spectacles})

BLACK = cw("Black", "#2d2d33")
NAVY = cw("Navy", "#26406b", "solid", "#ffffff")
SILVER = cw("Silver", "#cfd5da", "solid", "#8f989f")
GREY = cw("Grey", "#9a9ca0", "solid", "#55575c")
RED = cw("Red", "#a8322e")
GREEN = cw("Green", "#3f6b4a")


def _r(code: str, frame: str, material: str, width: str, brand: str, price: float, desc: str, colors: tuple) -> Row:
    attrs = (
        a("frame_shape", "Frame shape", frame), a("frame_material", "Frame material", material),
        a("frame_width", "Frame width", width), a("lens_type", "Lens type", "Prescription"),
        a("audience", "Audience", "Unisex"),
    )  # fmt: skip
    return Row(code, f"{frame} Prescription Glasses", brand, "Health", PATH, "Prescription Glasses", price,
               "spectacles", desc, colors, attrs, params=(("frame", frame.lower()), ("rim", "full")))  # fmt: skip


SPEC = TypeSpec(
    key="prescription_glasses",
    department="Health",
    product_type="Prescription Glasses",
    derivable=True,
    owners=((_C, "own"), (_B, "own")),
    rows=(
        _r("PRGRAC", "Round", "Acetate", "Medium", _C, 79.0,
           "Round acetate frames that take your prescription lenses, with five-barrel hinges and a hard case.",
           (BLACK, NAVY, RED)),
        _r("PRGRCM", "Rectangle", "Metal", "Wide", _B, 69.0,
           "Slim rectangle metal frames with adjustable nose pads, made for your prescription lenses, in a hard case.",
           (SILVER, BLACK, GREY)),
        _r("PRGSQA", "Square", "Acetate", "Wide", _B, 89.0,
           "Bold square acetate frames that take your prescription lenses, sold with a hard case and a cloth.",
           (BLACK, GREEN, NAVY)),
        _r("PRGCET", "Cat-Eye", "Acetate", "Narrow", _C, 95.0,
           "Cat-eye acetate frames with upswept corners, made for your prescription lenses, in a hard case.",
           (RED, BLACK, NAVY)),
        _r("PRGOVT", "Oval", "Titanium", "Narrow", _C, 129.0,
           "Light oval titanium frames with adjustable nose pads that take your prescription lenses, in a hard case.",
           (SILVER, GREY, BLACK)),
        _r("PRGBRM", "Browline", "Metal", "Medium", _B, 99.0,
           "Browline frames with an acetate brow over a metal rim, made for your prescription lenses, in a hard case.",
           (BLACK, NAVY, GREY)),
    ),
)  # fmt: skip
