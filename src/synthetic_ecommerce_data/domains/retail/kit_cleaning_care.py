"""Sponges, cloths, dishwasher tablets and laundry pods for the retail drawing kit (gen#962).

=================  ===========================================  ================================
shape              draws                                        params
=================  ===========================================  ================================
sponge_cloth       a sponge block or a folded cloth in the      kind (scrub sponge: a dark green
                   SKU's color                                  scourer on top, non-scratch
                                                                sponge: a pale blue one,
                                                                cellulose sponge: its pores,
                                                                microfiber cloth: a fine weave,
                                                                dish cloth: a waffle grid and a
                                                                hanging loop)
tablet_box         a box of dishwasher tablets with one         formula (the tablet's layers and
                   tablet stood before it                       its ball), scent (the band on the
                                                                box), tablet_count (the box's
                                                                width)
pod_tub            a tub of laundry pods with one pod before    formula (deep clean: three
                   it                                           chambers, sensitive skin: one,
                                                                oxi boost: three and bubbles),
                                                                scent (the pod's liquid and the
                                                                tub's lid), loads (the tub's
                                                                height)
=================  ===========================================  ================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a sponge's ``kind`` or a box's ``formula`` draws what it states (gen#512). A sponge
or a cloth is painted in the SKU's color. A box of tablets and a tub of pods are sold without a
color: their own colors are the scent's and the formula's.

THE FILL (gen#1213, slice 2). Each is drawn large, as it is sold, a little from its left so its
top and side show. The light falls across its front (``kit_cleaning._lit``, the gradient slice 1
lays over a cleaning pack), a white gloss stroke runs down its lit edge, and it stands on a ground
shadow (``class="ground"``), which the fill measure does not count. A sponge is a block seen from
above, its scourer the top layer; a cloth lies folded flat. At every params value each paints over
half the product area (``tests/test_fill_cleaning_1213.py``): over every built SKU the least a
sponge or cloth paints is 54%, a box of tablets 57% and a tub of pods 56%. The sponge's top is lit
too, so the scourers of a six-pack's rear rows are not one solid color.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_cleaning import BASE, _ground, _lit, _side
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _rect

#: Each sponge or cloth ``kind``: the color of a sponge's scourer layer, or None for no layer.
SPONGE_KINDS = {
    "scrub sponge": "#2f6b3a",
    "non-scratch sponge": "#9cc3e0",
    "cellulose sponge": None,
    "microfiber cloth": None,
    "dish cloth": None,
}
#: Each ``scent``'s color: the band on a box of tablets, a pod's liquid and a tub's lid.
SCENTS = {"spring rain": "#6fa8d6", "clean breeze": "#7fc9a4", "unscented": "#d9d9d9"}
#: Each tablet ``formula``: the colors of its layers, top to bottom, and whether it has a ball.
TABLET_LAYERS = {
    "classic": (("#f4f4f4",), False),
    "all in one": (("#3f74c4", "#f4f4f4"), True),
    "max clean": (("#3f74c4", "#f4f4f4", "#4caf6e"), True),
    "quick wash": (("#f4f4f4", "#f2b134"), False),
}
#: The red ball pressed into a tablet's top.
BALL = "#d6403a"
#: A box's front width by ``tablet_count``: a box of more tablets is wider.
BOX_WIDTHS = {"30 count": 206, "50 count": 236, "80 count": 266}
#: Each pod ``formula``: how many chambers its pod has, and whether bubbles rise from it.
POD_FORMULAS = {"deep clean": (3, False), "sensitive skin": (1, False), "oxi boost": (3, True)}
#: A tub's height by ``loads``: a tub of more pods is taller.
TUB_HEIGHTS = {"24 loads": 214, "42 loads": 244, "64 loads": 274}
#: The second and third chambers of a pod: a white and a deep blue swirl.
POD_SWIRLS = ("#ffffff", "#2d4f9e")


def _tag(out: list[str], label: str | None, x: float, y: float, w: float, h: float) -> list[str]:
    """The product word on a panel laid on the pack's front, when it carries one."""
    if label:
        out += _panel(x, y, w, h, label, h * 0.6)
    return out


def _sponge(paint: str, fill: Fill, layer: str | None, cellulose: bool) -> list[str]:
    """A sponge block in its color, seen a little from above and its left: its top, its front
    and its right side, the scourer (when it has one) the top layer of the block."""
    x0, x1, y0, dx, dy = 44, 314, 210, 50, 100
    front = f"M{x0},{y0} L{x1},{y0} L{x1},{BASE:g} L{x0},{BASE:g} Z"
    top = f"M{x0},{y0} L{x0 + dx},{y0 - dy} L{x1 + dx},{y0 - dy} L{x1},{y0} Z"
    side = f"M{x1},{y0} L{x1 + dx},{y0 - dy} L{x1 + dx},{BASE - dy:g} L{x1},{BASE:g} Z"
    out = [
        _ground(x0, x1 + dx - 20),
        _side(side, fill),
        _path(top, layer or _tint(fill.base, 0.2) if fill.pattern == "solid" else layer or paint),
        _path(front, paint),
    ]
    if layer:
        out += [
            _path(f"M{x0},{y0} L{x1},{y0} L{x1},{y0 + 34} L{x0},{y0 + 34} Z", layer, LW_DETAIL),
            _path(f"M{x1},{y0} L{x1 + dx},{y0 - dy} L{x1 + dx},{y0 - dy + 34} L{x1},{y0 + 34} Z",
                  _shade(layer, 0.28), LW_DETAIL),  # fmt: skip
        ]
        # the scourer's fibres, short strokes over its top
        grain = _shade(layer, 0.35) if layer != "#9cc3e0" else _tint(layer, 0.6)
        out.append(_line(" ".join(
            f"M{x0 + 40 + 22 * i + 0.5 * j * dx / 4:g},{y0 - 14 - j * 18} l10,-4"
            for j in range(5) for i in range(11)), 1.4, "", grain))  # fmt: skip
    out += _lit(front, top)
    if cellulose:
        pore = _shade(fill.base, 0.32)
        out += [_ell(x0 + 26 + 40 * (i % 7), y0 + 22 + 26 * (i // 7) + 6 * (i % 2), 7 + (i % 3) * 3,
                     5 + (i % 2) * 2, pore, 0.6) for i in range(28)]  # fmt: skip
        out += [_ell(x0 + 40 + 44 * (i % 6) + 10 * (i // 6), y0 - 18 - 22 * (i // 6), 6, 3, pore,
                     0.6) for i in range(24)]  # fmt: skip
    out.append(_highlight(f"M{x0 + 8},{BASE - 12:g} L{x0 + 8},{y0 + 10}", 6, 0.55))
    out.append(_highlight(f"M{x0 + 18},{y0 - 8} L{x1 - 30},{y0 - 8}", 4, 0.4))
    return out


def _cloth(paint: str, fill: Fill, waffle: bool) -> list[str]:
    """A cloth folded in four, lying flat, seen from above and before it: its top fold in its
    color with a corner turned back, the folded layers along its front edge, and a microfiber
    cloth's fine weave or a dish cloth's waffle grid and the loop it hangs by."""
    back, front, edge = 64, 322, 348
    bl, br, fl, fr = 84, 316, 48, 352

    def at(y: float) -> tuple[float, float]:  # the cloth's left and right edge at height y
        t = (y - back) / (front - back)
        return bl + (fl - bl) * t, br + (fr - br) * t

    face = f"M{bl},{back} L{br},{back} L{fr},{front} L{fl},{front} Z"
    out = [
        _ground(fl, fr - 6),
        _path(f"M{fl},{front} L{fr},{front} L{fr - 2},{edge} L{fl + 2},{edge} Z",
              _shade(fill.base, 0.22) if fill.pattern == "solid" else paint),  # fmt: skip
        _line(f"M{fl + 4},{front + 9} L{fr - 4},{front + 9} M{fl + 4},{front + 18} "
              f"L{fr - 4},{front + 18}", 1.0),  # fmt: skip
        _path(face, paint),
    ]
    if waffle:
        rows = range(back + 22, front - 8, 20)
        out.append(_line(" ".join(f"M{at(y)[0] + 8:.1f},{y} L{at(y)[1] - 8:.1f},{y}" for y in rows),
                         0.9))  # fmt: skip
        cols = [i / 12 for i in range(1, 12)]
        out.append(_line(" ".join(
            f"M{bl + (br - bl) * c:.1f},{back + 8} L{fl + (fr - fl) * c:.1f},{front - 8}"
            for c in cols), 0.9))  # fmt: skip
        out.append(_path(f"M{bl + 14},{back} Q{bl + 28},{back - 40} {bl + 44},{back}", "none",
                         2.4))  # fmt: skip
    else:
        out.append(_line(" ".join(
            f"M{at(y)[0] + 10:.1f},{y} L{at(y)[1] - 10:.1f},{y}"
            for y in range(back + 14, front - 6, 8)), 0.5, ' stroke-opacity=".5"'))  # fmt: skip
    out += _lit(face)
    # a hem stitched round the top fold
    out.append(_line(f"M{bl + 12},{back + 10} L{br - 12},{back + 10} L{fr - 14},{front - 10} "
                     f"L{fl + 14},{front - 10} Z", 1.0, ' stroke-dasharray="5 4"'))  # fmt: skip
    # the front right corner turned back, its underside showing
    out.append(_path(f"M{fr},{front} L{fr - 92},{front} L{fr - 16},{front - 96} Z",
                     _tint(fill.base, 0.3) if fill.pattern == "solid" else paint))  # fmt: skip
    out.append(_highlight(f"M{bl + 6},{back + 16} L{fl + 10},{front - 16}", 6, 0.55))
    return out


def sponge_cloth(paint: str, fill: Fill, label: str | None,
                 kind: str = "scrub sponge") -> list[str]:  # fmt: skip
    """A sponge or a cloth in its color, drawn as ``kind`` is made."""
    if kind.endswith("cloth"):
        return _tag(_cloth(paint, fill, kind == "dish cloth"), label, 110, 200, 150, 40)
    out = _sponge(paint, fill, SPONGE_KINDS[kind], kind == "cellulose sponge")
    return _tag(out, label, 104, 284, 150, 40)


def _tablet(cx: float, bottom: float, formula: str) -> list[str]:
    """One tablet standing before the box: its top face, then its layers top to bottom, and its
    ball when it has one."""
    layers, ball = TABLET_LAYERS[formula]
    w, h, d = 96, 66, 14
    top = bottom - h
    out = [_path(f"M{cx - w / 2},{top} L{cx - w / 2 + d},{top - d} L{cx + w / 2 + d},{top - d} "
                 f"L{cx + w / 2},{top} Z", _tint(layers[0], 0.4), LW_DETAIL)]  # fmt: skip
    step = h / len(layers)
    out += [_rect(cx - w / 2, top + step * i, w, step, color, 3, LW_DETAIL)
            for i, color in enumerate(layers)]  # fmt: skip
    if ball:
        out.append(_ell(cx + d / 2, top - d / 2, 16, 6, BALL, LW_DETAIL))
    if formula == "classic":
        out += [_ell(cx - 30 + 18 * i, top + 20 + 14 * (i % 2), 4, 4, "#3f74c4", 0.6)
                for i in range(4)]  # fmt: skip
    out.append(_highlight(f"M{cx - w / 2 + 6},{top + 8} L{cx - w / 2 + 6},{bottom - 8}", 3, 0.6))
    return out


def tablet_box(paint: str, fill: Fill, label: str | None, formula: str = "classic",
               scent: str = "spring rain",
               tablet_count: str = "50 count") -> list[str]:  # fmt: skip
    """A box of dishwasher tablets: a band in the scent's color, one tablet stood before it."""
    w, h, dx, dy = BOX_WIDTHS[tablet_count], 236, 40, 36
    x0, y0 = 44, BASE - h
    front = f"M{x0},{y0:g} L{x0 + w},{y0:g} L{x0 + w},{BASE:g} L{x0},{BASE:g} Z"
    out = [
        _ground(x0, x0 + w + dx - 10),
        _side(f"M{x0 + w},{y0:g} L{x0 + w + dx},{y0 - dy:g} L{x0 + w + dx},{BASE - dy:g} "
              f"L{x0 + w},{BASE:g} Z", fill),  # fmt: skip
        _path(f"M{x0},{y0:g} L{x0 + dx},{y0 - dy:g} L{x0 + w + dx},{y0 - dy:g} L{x0 + w},{y0:g} Z",
              _tint(fill.base, 0.12) if fill.pattern == "solid" else paint),  # fmt: skip
        _path(front, paint),
        _line(f"M{x0 + 30},{y0 - dy / 2:g} L{x0 + w - 10},{y0 - dy / 2:g}", 1.0,
              ' stroke-dasharray="6 4"'),  # fmt: skip
        *_lit(front),
        _rect(x0, y0 + 30, w, 48, SCENTS[scent], 0, LW_DETAIL),
    ]
    out = _tag(out, label, x0 + 18, y0 + 96, w * 0.55, 40)
    out += _tablet(x0 + w - 28, BASE, formula)
    out.append(_highlight(f"M{x0 + 10},{BASE - 12:g} L{x0 + 10},{y0 + 12:g}", 6, 0.55))
    return out


def _pod(cx: float, cy: float, formula: str, liquid: str) -> list[str]:
    """One pod: a soft pillow of its scent's liquid, split into its chambers."""
    chambers, bubbles = POD_FORMULAS[formula]
    out = [_ell(cx, cy, 46, 34, liquid, LW_DETAIL)]
    if chambers == 3:
        out += [
            _path(f"M{cx},{cy - 2} Q{cx - 26},{cy + 6} {cx - 30},{cy + 26} Q{cx - 4},{cy + 34} "
                  f"{cx},{cy - 2} Z", POD_SWIRLS[0], LW_DETAIL),  # fmt: skip
            _path(f"M{cx},{cy - 2} Q{cx + 26},{cy + 6} {cx + 30},{cy + 26} Q{cx + 4},{cy + 34} "
                  f"{cx},{cy - 2} Z", POD_SWIRLS[1], LW_DETAIL),  # fmt: skip
        ]
    out.append(_highlight(f"M{cx - 26},{cy - 16} Q{cx - 10},{cy - 28} {cx + 12},{cy - 24}",
                          4, 0.6))  # fmt: skip
    if bubbles:
        out += [_ell(cx + dx, cy - 46 - dy, r, r, "#ffffff", 0.8)
                for dx, dy, r in ((-18, 0, 6), (4, 12, 8), (24, 2, 5))]  # fmt: skip
    return out


def pod_tub(paint: str, fill: Fill, label: str | None, formula: str = "deep clean",
            scent: str = "spring rain", loads: str = "42 loads") -> list[str]:  # fmt: skip
    """A tub of laundry pods, its hinged lid in the scent's color, one pod before it."""
    h = TUB_HEIGHTS[loads]
    liquid = SCENTS[scent]
    x0, x1, inset = 46, 314, 7
    top = BASE - h
    body = f"M{x0},{top:g} L{x1},{top:g} L{x1 - inset},{BASE:g} L{x0 + inset},{BASE:g} Z"
    out = [
        _ground(x0, x1 + 34),
        _path(body, paint),
        *_lit(body),
        _rect(x0 - 8, top - 34, x1 - x0 + 16, 38, liquid, 8),
        _line(f"M{x0 + 4},{top - 8:g} L{x1 - 4},{top - 8:g}", 1.2),
        _path(f"M{x0 + 100},{top - 34:g} L{x0 + 100},{top - 44:g} L{x1 - 100},{top - 44:g} "
              f"L{x1 - 100},{top - 34:g} Z", _shade(liquid, 0.2), LW_DETAIL),  # fmt: skip
        _rect(x0 + 34, top + h * 0.3, x1 - x0 - 68, h * 0.34, _tint(liquid, 0.55), 6, LW_DETAIL),
    ]
    out = _tag(out, label, x0 + 54, top + h * 0.38, x1 - x0 - 108, 40)
    out += _pod(x1, BASE - 34, formula, liquid)
    out.append(_highlight(f"M{x0 + 12},{top + 12:g} L{x0 + 18},{BASE - 14:g}", 6, 0.55))
    out.append(_highlight(f"M{x0 + 4},{top - 26:g} L{x1 - 30},{top - 26:g}", 4, 0.5))
    return out


SHAPES = {
    "sponge_cloth": sponge_cloth,
    "tablet_box": tablet_box,
    "pod_tub": pod_tub,
}
register(SHAPES)
