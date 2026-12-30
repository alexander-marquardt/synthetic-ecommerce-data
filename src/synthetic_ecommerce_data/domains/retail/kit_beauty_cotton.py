"""The Beauty department's cotton shapes (gen#1112, slice 2).

===============  ============================================  ====================================
shape            draws                                         params
===============  ============================================  ====================================
cotton_pad_pack  a clear bag with a stack of pads seen through  pad_shape (round, oval, square),
                 its front: round, oval or square, quilted     pad_texture (quilted, smooth,
                 with a grid, smooth, or dotted to exfoliate   exfoliating)
cotton_bud_tub   a round tub with buds standing out of it: a   bud_stem (paper, bamboo), bud_tip
                 white paper stem or a ringed bamboo one, a    (standard, precision, safety)
                 rounded, a pointed or a bulb tip
cotton_wool_bag  a soft bag holding balls, a folded pleat or   wool_form (balls, pleat, roll),
                 a rolled sheet; a leaf mark for organic       cotton_grade (pure, organic)
===============  ============================================  ====================================

Each param's values are the lower-cased attribute values of the spec rows (``type_specs/
cotton_pads.py``, ``cotton_buds.py`` and ``cotton_wool.py``), so a derived style that swaps the
shape, the texture, the stem, the tip, the form or the grade draws what it states (gen#512). The
shapes join :data:`kit.SHAPES` when :func:`kit.register_all` imports this module, as every
``kit_*`` module.

The pad and wool bags are lit film with folds, over soft cotton (gen#1547): the light comes from
the upper left, and cotton is outlined in its own grey, not in the kit's ink.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    PAPER,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_bath_shave import _lit_path
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _lit, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: The white of cotton, the tan of a bamboo stem and the green of an organic leaf.
COTTON = "#fbfbf8"
BAMBOO = "#c9a46a"
LEAF = "#6fa86f"
#: Unbleached cotton, and the grey of cotton's edge and of its stitches.
UNBLEACHED = "#f3ead6"
COTTON_EDGE = "#a3a29c"
COTTON_CREASE = "#bab7ad"
#: The light on cotton and on film. Bare, not in a ``<defs>``, as ``kit_household._LIT_DEFS``.
_COTTON_DEFS = (
    _LIT_DEFS + '<radialGradient id="cotton-soft" cx=".38" cy=".32" r=".75">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".85"/>'
    '<stop offset=".5" stop-color="#ffffff" stop-opacity=".1"/>'
    '<stop offset="1" stop-color="#5b6070" stop-opacity=".38"/></radialGradient>'
    '<linearGradient id="cotton-film" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".22"/>'
    '<stop offset=".08" stop-color="#ffffff" stop-opacity=".2"/>'
    '<stop offset=".16" stop-color="#ffffff" stop-opacity=".5"/>'
    '<stop offset=".3" stop-color="#ffffff" stop-opacity=".04"/>'
    '<stop offset=".8" stop-color="#000000" stop-opacity=".05"/>'
    '<stop offset=".92" stop-color="#ffffff" stop-opacity=".2"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".3"/></linearGradient>'
)
#: A filled film bag under its crimped seal: the film pulls in between what it holds.
_BAG = (
    "M62,82 Q200,74 338,82 Q348,140 342,200 Q350,262 346,322 Q344,350 316,352 "
    "Q200,358 84,352 Q56,350 54,322 Q50,262 58,200 Q52,140 62,82 Z"
)
_SEAL = "M60,50 L340,50 L338,84 Q200,76 62,84 Z"


def _film(paint: str) -> list[str]:
    """An empty film bag in ``paint``: its ground shadow, its body and its crimped seal."""
    crimps = " ".join(f"M{x},54 L{x},78" for x in range(70, 336, 10))
    return [
        _COTTON_DEFS,
        _shadow(200, 354, 150),
        _path(_BAG, paint),
        *_lit_path(_SEAL, paint, LW, "hh-tube"),
        _line(crimps, 1.4, ' stroke-opacity=".28"'),
    ]


def _gloss() -> list[str]:
    """The film in front of what a bag holds: its light, its folds and its streaks of gloss."""
    folds = (
        "M96,84 Q102,104 92,126 M150,80 Q148,92 154,104 M262,80 Q266,94 258,106 "
        "M306,84 Q298,106 310,128 M60,318 Q84,326 96,350 M341,318 Q318,326 306,350"
    )
    return [
        _lit(_BAG, "cotton-film"),
        _line(folds, 2, ' stroke-opacity=".3" class="folds"'),
        _highlight("M84,176 Q80,250 86,316", 7, 0.7, ' class="gloss"'),
        _highlight("M326,190 Q330,250 326,300", 3.5, 0.55),
    ]


def _puff(cx: float, cy: float, rx: float, ry: float, tufts: int = 11) -> str:
    """The outline of a tuft of cotton: an ellipse whose soft edge bulges unevenly, by where it
    lies, so no two tufts of a heap are alike."""
    at = []
    for i in range(tufts):
        nudge = math.sin(i * 2.4 + cx * 0.7 + cy * 0.3)
        t, out = 2 * math.pi * (i + 0.3 * nudge) / tufts, 1 + 0.05 * nudge
        at.append((cx + out * rx * math.cos(t), cy + out * ry * math.sin(t)))
    r = 1.7 * math.pi * (rx + ry) / 2 / tufts
    arcs = "".join(f" A{r:.1f},{r:.1f} 0 0 1 {x:.1f},{y:.1f}" for x, y in (*at[1:], at[0]))
    return f"M{at[0][0]:.1f},{at[0][1]:.1f}{arcs} Z"


def _soft(d: str, cotton: str = COTTON, light: str = "cotton-soft") -> list[str]:
    """A piece of cotton: its face, the light over it, and an edge in its own grey."""
    return [_path(d, cotton, LW_DETAIL, "", COTTON_EDGE), _lit(d, light)]


def _cast(d: str, dx: float, dy: float) -> str:
    """The shadow the piece ``d`` casts on what lies behind it."""
    return (
        f'<path class="cast" transform="translate({dx:g} {dy:g})" d="{d}" fill="#2b3040" '
        f'fill-opacity=".2" stroke="none"/>'
    )


#: The half-width and half-height of a pad of each shape.
_PAD_SIZE = {"square": (70.0, 70.0), "oval": (94.0, 62.0), "round": (76.0, 76.0)}


def _pad_outline(cx: float, cy: float, shape: str) -> str:
    rx, ry = _PAD_SIZE[shape]
    if shape != "square":
        return _oval(cx, cy, rx, ry)
    x0, y0, x1, y1, r = cx - rx, cy - ry, cx + rx, cy + ry, 18
    return (
        f"M{x0 + r:g},{y0:g} L{x1 - r:g},{y0:g} Q{x1:g},{y0:g} {x1:g},{y0 + r:g} "
        f"L{x1:g},{y1 - r:g} Q{x1:g},{y1:g} {x1 - r:g},{y1:g} L{x0 + r:g},{y1:g} "
        f"Q{x0:g},{y1:g} {x0:g},{y1 - r:g} L{x0:g},{y0 + r:g} Q{x0:g},{y0:g} {x0 + r:g},{y0:g} Z"
    )


def _on_pad(shape: str) -> Callable[[float, float], bool]:
    """Whether a point, from the pad's middle, is on its face and clear of its sealed rim."""
    rx, ry = (0.86 * half for half in _PAD_SIZE[shape])
    if shape == "square":
        return lambda x, y: abs(x) <= rx and abs(y) <= ry
    return lambda x, y: (x / rx) ** 2 + (y / ry) ** 2 <= 1


def _pad(cx: float, cy: float, shape: str, texture: str) -> list[str]:
    """One cotton pad seen face on, its outline by ``shape`` and its face by ``texture``."""
    d, on = _pad_outline(cx, cy, shape), _on_pad(shape)
    out = [_cast(d, 5, 7), *_soft(d)]
    if texture == "quilted":  # diamonds stitched into the face, each stitch a groove with a lit lip
        step = 20
        nodes = [(i * step, j * step) for i in range(-5, 6) for j in range(-5, 6) if (i + j) % 2]
        stitched = " ".join(
            f"M{cx + x:g},{cy + y:g} L{cx + x + dx:g},{cy + y + step:g}"
            for x, y in nodes
            for dx in (-step, step)
            if on(x, y) and on(x + dx, y + step)
        )
        out += [
            _highlight(stitched, 2.4, 0.95, ' transform="translate(1.4 1.6)"'),
            _line(stitched, 1.8, ' class="quilting"', COTTON_CREASE),
        ]
    elif texture == "exfoliating":  # raised dots, each lit on its upper left
        dots = [
            (cx + x + (8 if y % 32 else 0), cy + y)
            for y in range(-64, 65, 16)
            for x in range(-96, 97, 16)
            if on(x + (8 if y % 32 else 0), y)
        ]
        for color, shift, r in (("#a9a79f", 1.2, 4.2), (COTTON, 0.0, 3.8)):
            d = " ".join(_oval(x + shift, y + shift, r, r) for x, y in dots)
            out.append(f'<path class="dots" d="{d}" fill="{color}" stroke="none"/>')
    else:  # a smooth face: only its sealed rim and a few fibres
        rx, ry = (0.86 * half for half in _PAD_SIZE[shape])
        fibres = " ".join(
            f"M{cx + x * rx:.1f},{cy + y * ry:.1f} q7,-5 15,-1"
            for x, y in ((-0.5, -0.3), (0.15, -0.5), (-0.2, 0.15), (0.35, 0.1), (-0.45, 0.5), (0.1, 0.6))
        )  # fmt: skip
        if shape != "square":
            out.append(_line(_oval(cx, cy, rx, ry), 1.6, "", COTTON_CREASE))
        out.append(_line(fibres, 1.3, "", COTTON_CREASE))
    return out


def cotton_pad_pack(
    paint: str,
    fill: Fill,
    label: str | None,
    pad_shape: str = "round",
    pad_texture: str = "quilted",
) -> list[str]:
    """A clear film bag of cotton pads: a printed band in the pack's color over a stack of pads,
    the front one face on."""
    out = _film(_tint(fill.base, 0.72))
    for i in range(5, 0, -1):  # the stack behind the front pad, each a little further back
        out += _soft(_pad_outline(186 + i * 7, 256 - i * 7, pad_shape), _shade(COTTON, 0.015 * i))
    out += _pad(186, 256, pad_shape, pad_texture)
    band = "M57,100 Q200,92 343,100 Q346,128 344,152 Q200,146 56,152 Q54,128 57,100 Z"
    out += [
        _path(band, paint, LW_DETAIL),
        *_gloss(),
        _rect(140, 106, 120, 32, PAPER, 5, LW_DETAIL),
    ]
    return _label(out, label)


def _bud(x: float, top: float, stem: str, tip: str) -> list[str]:
    """One bud standing up from the tub: its stem from ``top`` down, a tip at its head."""
    color = BAMBOO if stem == "bamboo" else COTTON
    out = _lit_path(
        f"M{x - 5:g},{top:g} L{x + 5:g},{top:g} L{x + 5:g},180 L{x - 5:g},180 Z", color, LW_DETAIL
    )
    if stem == "bamboo":  # the nodes of a bamboo stem
        nodes = range(int(top) + 40, 170, 34)
        out.append(_line(" ".join(f"M{x - 5:g},{y} L{x + 5:g},{y}" for y in nodes), LW_DETAIL))
    if tip == "precision":  # a pointed tip for make-up
        head = f"M{x - 12:g},{top + 14:g} Q{x - 12:g},{top - 4:g} {x:g},{top - 34:g} Q{x + 12:g},{top - 4:g} {x + 12:g},{top + 14:g} Z"
    elif tip == "safety":  # a wide bulb that stops short of a baby's ear
        head = _oval(x, top, 17, 24)
    else:
        head = _oval(x, top, 12.5, 22)
    return out + _lit_path(head, COTTON, LW_DETAIL)


def _oval(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as a closed path, for a face the light is laid over."""
    return (
        f"M{cx - rx:g},{cy:g} A{rx:g},{ry:g} 0 1 0 {cx + rx:g},{cy:g} "
        f"A{rx:g},{ry:g} 0 1 0 {cx - rx:g},{cy:g} Z"
    )


def cotton_bud_tub(
    paint: str,
    fill: Fill,
    label: str | None,
    bud_stem: str = "paper",
    bud_tip: str = "standard",
) -> list[str]:
    """A round tub of cotton buds, two rows of buds standing out of its open top (#1207)."""
    out = [
        _LIT_DEFS,
        _shadow(200, 352, 135),
        *_lit_path(_oval(200, 168, 152, 24), _shade(fill.base, 0.3)),
    ]
    for x in range(88, 320, 32):  # the back row, then the front one between its buds
        out += _bud(x, 66 + abs(x - 200) * 0.08, bud_stem, bud_tip)
    for x in range(72, 336, 32):
        out += _bud(x, 92 + abs(x - 200) * 0.08, bud_stem, bud_tip)
    out += [
        *_lit_path("M48,168 A152,24 0 0 0 352,168 L328,340 A128,18 0 0 1 72,340 Z", paint),
        _rect(128, 228, 144, 72, PAPER, 6, LW_DETAIL),
    ]
    return _label(out, label)


def _balls(cotton: str) -> list[str]:
    """A heap of fluffy balls, the rear ones first."""
    rows = ((186, (134, 178, 222, 266)), (222, (112, 156, 200, 244, 288)),
            (258, (134, 178, 222, 266)), (294, (112, 156, 200, 244, 288)))  # fmt: skip
    out = []
    for y, xs in rows:
        for i, x in enumerate(xs):
            d = _puff(x, y + (i % 2) * 4, 24, 22)
            lean = (x * 7 + y) % 5 - 2
            wisp = f"M{x - 13},{y + 3 + lean} q3,-11 13,-12 M{x + 3},{y + 13} q9,-2 11,{-11 + lean}"
            out += [_cast(d, 2, 4), *_soft(d, cotton), _line(wisp, 1.3, "", COTTON_CREASE)]
    return out


def _pleat(cotton: str) -> list[str]:
    """A long strip folded back and forth: soft layers that turn at alternate ends."""
    out = []
    for i in range(6):
        y, x = 288 - i * 23, 104 + (i % 2) * 8
        d = (
            f"M{x + 14},{y} Q150,{y - 5} 200,{y} T{x + 170},{y} Q{x + 186},{y + 2} {x + 186},{y + 14} "
            f"Q{x + 186},{y + 28} {x + 168},{y + 29} Q200,{y + 33} 150,{y + 28} T{x + 14},{y + 29} "
            f"Q{x - 2},{y + 26} {x - 2},{y + 14} Q{x - 2},{y + 2} {x + 14},{y} Z"
        )
        turn = x + 172 if i % 2 else x + 12
        nap = " ".join(f"M{px},{y + 12 + px % 3} q8,-4 17,0" for px in range(126, 262, 30))
        out += [
            *_soft(d, cotton, "hh-tube"),
            _line(f"M{turn},{y + 8} q{6 if i % 2 else -6},7 0,14", 1.6, "", COTTON_CREASE),
            _line(nap, 1.3, "", COTTON_CREASE),
        ]
    return out


def _wool_roll(cotton: str) -> list[str]:
    """A thick sheet rolled on itself, lying down, the spiral of its end on show."""
    body = "M136,178 L254,178 Q296,184 296,238 Q296,294 254,302 L136,302 Q104,296 104,240 Q104,184 136,178 Z"
    turns = [
        (258 + (0.52 * r) * math.cos(t), 240 + r * math.sin(t))
        for r, t in ((4 + 50 * i / 60, 2 * math.pi * 3.5 * i / 60) for i in range(61))
    ]
    spiral = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in turns)
    nap = " ".join(f"M{x},{y} q9,-4 20,0" for y in (206, 232, 258, 282) for x in (124, 158, 192))
    return [
        _cast(body, 3, 6),
        *_soft(body, cotton, "hh-tube"),
        _line(nap, 1.4, "", COTTON_CREASE),
        *_soft(_puff(258, 240, 32, 60, 17), cotton),
        _line(spiral, 2.4, ' class="spiral"', COTTON_EDGE),
    ]


def cotton_wool_bag(
    paint: str,
    fill: Fill,
    label: str | None,
    wool_form: str = "balls",
    cotton_grade: str = "pure",
) -> list[str]:
    """A soft film bag of cotton wool: balls, a folded pleat or a rolled sheet in its window,
    white, or in unbleached cotton with a leaf for ``organic``."""
    cotton = UNBLEACHED if cotton_grade == "organic" else COTTON
    window = "M100,152 L300,152 Q318,152 318,170 L318,308 Q318,326 300,326 L100,326 Q82,326 82,308 L82,170 Q82,152 100,152 Z"
    held = {"pleat": _pleat, "roll": _wool_roll}.get(wool_form, _balls)
    out = [
        *_film(paint),
        _path(window, _tint(fill.base, 0.6), LW_DETAIL),
        *held(cotton),
        *_gloss(),
        _rect(130, 100, 140, 34, PAPER, 5, LW_DETAIL),
    ]
    if cotton_grade == "organic":  # a leaf beside the panel
        out += [
            *_lit_path("M284,104 Q316,98 318,132 Q286,138 284,104 Z", LEAF, LW_DETAIL),
            _line("M289,109 L312,127", 1.6),
        ]
    return _label(out, label)


SHAPES = {
    "cotton_pad_pack": cotton_pad_pack,
    "cotton_bud_tub": cotton_bud_tub,
    "cotton_wool_bag": cotton_wool_bag,
}
register(SHAPES)
