"""The textured drawings of knickers, pants, boxers, vests, slips, shapewear, tights and dressing
gowns (gen#1200).

Each garment is drawn alone, laid flat, as a shop photographs it: the cloth in the record's fill
under one light from the upper left, with its own weave, its seams, elastic, trims and closures.
What a record states is drawn and marked as :mod:`kit_underwear` lists it: a knicker's cut, a vest's
style, the denier of tights, the hood and belt of a gown. The fabric of a type whose fabric is only
an attribute is told to its drawing by :mod:`underwear_looks`.

Pants share the ``knickers`` shape with Knickers and have a drawing of their own
(:data:`DRAWINGS`, :mod:`textured_looks`). Knickers have a bow and picot elastic at the leg; pants
are the plain everyday pair: a deep covered waistband, a paneled front and bound legs.

Outlines are in the kit's ink, so a house style draws them in its brand's color and hand. A named
part is marked ``part-<part>`` and the light and stitching on it ``part-<part>-over``, so
:mod:`details` colors the part under them.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import re
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    Fill,
    _highlight,
    _line,
    _mirror,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _light
from synthetic_ecommerce_data.domains.retail.kit_underwear import _g, _hi

_LIGHT = "underwear-light"
_STITCH = ' stroke-dasharray="4 3"'

# --------------------------------------------------------------------------
# Cloth, elastic and trims
# --------------------------------------------------------------------------


def is_dark(fill: Fill) -> bool:
    """Whether the ink outline would be lost on the cloth."""
    return _hi(fill) != INK


def seam(fill: Fill) -> str:
    """The thread of a seam: darker than a light cloth, lighter than a dark one."""
    return _tint(fill.base, 0.42) if is_dark(fill) else _shade(fill.base, 0.42)


def inside(fill: Fill) -> str:
    """The wrong side of the cloth, seen in a neck or a waist."""
    return _tint(fill.base, 0.2) if is_dark(fill) else _shade(fill.base, 0.24)


#: fabric -> (tile width, tile height, the lines of one tile, their width, their opacity)
WEAVES = {
    "jersey": (5, 6, "M0.5,1 L2.5,4 L4.5,1", 0.8, 0.2),
    "rib": (8, 8, "M2,0 L2,8", 1.6, 0.26),
    "mesh": (7, 7, "M0,0 L7,7 M7,0 L0,7", 0.8, 0.34),
    "woven": (6, 6, "M0,3 L6,3 M3,0 L3,6", 0.6, 0.18),
    "lace": (
        30, 30,
        "M15,15 Q9,4 15,2 Q21,4 15,15 Q26,9 28,15 Q26,21 15,15 Q21,26 15,28 Q9,26 15,15 Q4,21 2,15 Q4,9 15,15 "
        "M0,0 L6,6 M30,0 L24,6 M0,30 L6,24 M30,30 L24,24 M0,8 L4,4 M26,4 L30,8 M0,22 L4,26 M26,26 L30,22",
        1.3, 0.62,
    ),
    "embroidered": (
        44, 44,
        "M22,22 Q14,10 22,6 Q30,10 22,22 Q34,14 38,22 Q34,30 22,22 Q30,34 22,38 Q14,34 22,22 Q10,30 6,22 Q10,14 22,22 "
        "M0,40 Q8,32 14,36 M30,6 Q38,0 42,8",
        1.5, 0.6,
    ),
    "waffle": (14, 14, "M0,0 L14,0 M0,0 L0,14", 1.8, 0.24),
    "towelling": (12, 10, "M1,4 Q3,-1 5,4 M7,9 Q9,4 11,9", 1.1, 0.32),
    "fleece": (26, 22, "M3,5 Q6,2 9,5 M16,3 Q18,6 21,4 M8,14 Q11,17 14,14 M20,13 Q22,10 25,13 M1,19 Q4,21 6,18", 1.1, 0.26),
}  # fmt: skip


def weave(fabric: str, fill: Fill) -> tuple[list[str], str]:
    """(the pattern to define, the paint that lays it) for ``fabric``; a smooth one has neither."""
    if fabric not in WEAVES:
        return [], ""
    w, h, d, width, opacity = WEAVES[fabric]
    thread = "#ffffff" if is_dark(fill) else _shade(fill.base, 0.45)
    pid = f"{fabric}-{thread[1:]}"
    lines = f'<path d="{d}" fill="none" stroke="{thread}" stroke-width="{width}" stroke-opacity="{opacity}"/>'
    return [
        f'<pattern id="{pid}" width="{w}" height="{h}" patternUnits="userSpaceOnUse">{lines}</pattern>'
    ], f"url(#{pid})"


def _over(d: str, paint: str, part: str = "") -> str:
    """``d`` laid over the cloth in ``paint`` (a weave, a light), over the named ``part``."""
    over = f' class="part-{part}-over"' if part else ""
    return f'<path d="{d}" fill="{paint}" stroke="none"{over}/>'


def cloth(d: str, paint: str, web: str = "", part: str = "", width: float = 3.0) -> list[str]:
    """A piece of cloth: its fill and ink outline, its weave ``web`` and the light on it."""
    mark = f' class="part-{part}"' if part else ""
    return [
        _path(d, paint, width, mark),
        *([_over(d, web, part)] if web else []),
        _over(d, f"url(#{_LIGHT})", part),
    ]


def edge(d: str, fill: Fill, width: float = 1.3) -> list[str]:
    """A light line on the edges of a dark garment, which its ink outline does not show."""
    return [_highlight(d, width, 0.5)] if is_dark(fill) else []


def stitched(d: str, fill: Fill, width: float = 1.3, part: str = "") -> str:
    """A row of stitches."""
    return _line(d, width, _STITCH + (f' class="part-{part}-over"' if part else ""), seam(fill))


def bow(x: float, y: float, fill: Fill, size: float = 1.0, part: str = "bow") -> list[str]:
    """A small ribbon bow, its loops and tails marked as the ``part``."""
    tone, mark = _tint(fill.base, 0.25), f' class="part-{part}"'

    def at(dx: float, dy: float) -> str:
        return f"{x + size * dx:.1f},{y + size * dy:.1f}"

    out = []
    for s in (1, -1):
        tail = f"M{at(s, 2)} L{at(s * 13, 20)} L{at(s * 7, 21)} L{at(s * 5, 25)} L{at(0, 6)} Z"
        loop = f"M{at(0, 0)} C{at(s * 6, -12)} {at(s * 18, -14)} {at(s * 20, -7)} C{at(s * 22, 0)} {at(s * 20, 8)} {at(s * 17, 8)} Q{at(s * 8, 8)} {at(0, 0)} Z"
        out += [_path(tail, tone, 1.3, mark), _path(loop, tone, 1.4, mark)]
    knot = f"M{at(-4, -4)} L{at(4, -4)} L{at(4, 5)} L{at(-4, 5)} Z"
    return [*out, _path(knot, tone, 1.3, mark)]


def scallops(points: list[tuple[float, float]], fill: Fill, deep: float = 9.0) -> list[str]:
    """A lace edge along ``points``: a scallop between each two, hanging to the right of the way
    they run, each with its eyelet."""
    tone = _tint(fill.base, 0.35)
    out = []
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        run = max(1.0, ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)
        nx, ny = -(y1 - y0) / run, (x1 - x0) / run
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        out.append(_path(f"M{x0:.1f},{y0:.1f} Q{mx + 2 * deep * nx:.1f},{my + 2 * deep * ny:.1f} {x1:.1f},{y1:.1f} Z", tone, 1.3))
        out.append(f'<circle cx="{mx + 0.45 * deep * nx:.1f}" cy="{my + 0.45 * deep * ny:.1f}" r="1.7" fill="{seam(fill)}"/>')
    return out


def along(p0: tuple[float, float], q: tuple[float, float], p1: tuple[float, float], n: int) -> list[tuple[float, float]]:
    """``n`` + 1 points along the curve from ``p0`` to ``p1`` pulled toward ``q``."""
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c = (1 - t) ** 2, 2 * t * (1 - t), t * t
        out.append((a * p0[0] + b * q[0] + c * p1[0], a * p0[1] + b * q[1] + c * p1[1]))
    return out


def care_label(x: float, y: float) -> list[str]:
    """The woven label sewn inside a waist or a neck, with no words on it."""
    return [
        f'<rect x="{x - 13:g}" y="{y:g}" width="26" height="13" rx="1.5" fill="#fbfaf6" stroke="{INK}" stroke-width="1"/>',
        _line(f"M{x - 8:g},{y + 5:g} L{x + 8:g},{y + 5:g} M{x - 8:g},{y + 9:g} L{x + 4:g},{y + 9:g}", 1.0, "", "#9aa0a6"),
    ]


def waistband(x0: float, x1: float, y: float, deep: float, dip: float, fill: Fill, paint: str, ribbed: bool, lean: float = 0.0) -> list[str]:
    """An elastic waistband whose front edge sags by ``dip``: its ribs, its stitching and its light,
    marked as one ``waistband``. ``lean`` is how far each end moves out over its depth."""
    d = f"M{x0:g},{y:g} Q200,{y + 2 * dip:g} {x1:g},{y:g} L{x1 + lean:g},{y + deep:g} Q200,{y + deep + 2 * dip:g} {x0 - lean:g},{y + deep:g} Z"
    out = cloth(d, paint, part="waistband", width=2.4)
    out.append(_dim(d, 0.07).replace("/>", ' class="part-waistband-over"/>'))
    if ribbed:
        lines = " ".join(
            f"M{x0 + 5:g},{y + deep * f:.1f} Q200,{y + deep * f + 2 * dip:.1f} {x1 - 5:g},{y + deep * f:.1f}" for f in (0.28, 0.5, 0.72)
        )
        out.append(_line(lines, 1.2, ' stroke-opacity=".5" class="part-waistband-over"', seam(fill)))
    out.append(stitched(f"M{x0 - lean + 4:g},{y + deep - 3:g} Q200,{y + deep - 3 + 2 * dip:g} {x1 + lean - 4:g},{y + deep - 3:g}", fill, part="waistband"))
    return [_g("waistband", out)]


# --------------------------------------------------------------------------
# Knickers and pants
# --------------------------------------------------------------------------

#: cut -> (waist y, waist half-width, hip y, hip half-width, gusset y, gusset half-width, the leg
#: curve's pull x and y, the back's pull x and y, band depth, how far the front dips)
BRIEFS = {
    "brief": (52, 156, 206, 171, 350, 48, 84, 222, 122, 250, 24, 11),
    "high_waisted": (36, 134, 206, 162, 350, 46, 82, 226, 116, 254, 32, 8),
    "high_leg": (62, 162, 122, 171, 350, 42, 62, 150, 112, 214, 20, 13),
    "bikini": (76, 164, 166, 171, 342, 42, 76, 196, 122, 238, 17, 13),
    # the high-waisted brief a title gives straps, set lower to leave them room
    "strapped_brief": (68, 150, 206, 171, 350, 48, 84, 240, 116, 262, 30, 6),
    "shape_brief": (34, 128, 206, 156, 350, 42, 78, 236, 112, 262, 34, 6),
}


def _brief(cut: str, fill: Fill, paint: str, web: str, ribbed: bool) -> tuple[list[str], tuple[float, ...]]:
    """A brief laid flat: the back seen in the waist and past the leg, the front on it, its bound
    legs, its gusset and its waistband."""
    wy, ww, hy, hw, gy, gw, qx, qy, bx, by, deep, dip = BRIEFS[cut]
    side = f"Q{200 + (ww + hw) / 2 + 3:g},{(wy + hy) / 2:g} {200 + hw},{hy}"
    front = f"M{200 - ww},{wy} Q200,{wy + 2 * dip} {200 + ww},{wy} {side} Q{200 + qx},{qy} {200 + gw},{gy} Q200,{gy + 5} {200 - gw},{gy} Q{200 - qx},{qy} {200 - hw},{hy} Q{200 - (ww + hw) / 2 - 3:g},{(wy + hy) / 2:g} {200 - ww},{wy} Z"
    back = f"M{200 - ww + 2},{wy + 2} Q200,{wy - 10} {200 + ww - 2},{wy + 2} {side} Q{200 + bx},{by} {200 + gw},{gy} L{200 - gw},{gy} Q{200 - bx},{by} {200 - hw},{hy} Q{200 - (ww + hw) / 2 - 3:g},{(wy + hy) / 2:g} {200 - ww + 2},{wy + 2} Z"
    leg = f"M{200 + hw},{hy} Q{200 + qx},{qy} {200 + gw},{gy}"
    bind = f"M{200 + hw - 8},{hy - 7} Q{200 + qx - 9},{qy - 9} {200 + gw - 8},{gy - 3}"
    out = [
        _path(back, inside(fill), 2.4),
        *edge(_mirror(leg.replace(f"{200 + qx},{qy}", f"{200 + bx},{by}")), fill),
        _line(f"M{200 - ww + 8},{wy + 1} Q200,{wy - 1} {200 + ww - 8},{wy + 1}", 1.2, _STITCH, seam(fill)),
        *cloth(front, paint, web),
        _dim(f"M{200 + hw},{hy} Q{200 + qx},{qy} {200 + gw},{gy} L{200 + gw - 30},{gy} Q{200 + qx - 44},{qy - 4} {200 + hw - 44},{hy - 40} Z", 0.09),
        _dim(f"M{200 - ww * 0.55:g},{wy + deep + 14} Q{200 - ww * 0.35:g},{(wy + gy) / 2} {200 - 18},{gy - 66} Q{200 - ww * 0.55:g},{(wy + gy) / 2 + 10} {200 - ww * 0.72:g},{wy + deep + 16} Z", 0.08),
        _highlight(f"M{200 - ww * 0.8:g},{wy + deep + 22} Q{200 - ww * 0.84:g},{(wy + deep + hy) / 2 + 8:g} {200 - ww * 0.72:g},{hy - 2}", 7, 0.32),
    ]
    for d in (leg, _mirror(leg)):
        out += edge(d, fill)
    for d in (bind, _mirror(bind)):
        out.append(_g("leg-opening", [stitched(d, fill, 1.5)]))
    out.append(stitched(f"M{200 - gw - 3},{gy - 52} Q200,{gy - 40} {200 + gw + 3},{gy - 52}", fill))
    out += waistband(200 - ww, 200 + ww, wy, deep, dip, fill, paint, ribbed, (hw - ww) * deep / (hy - wy) * 0.8)
    return out, (wy, ww, hy, hw, gy, gw, qx, qy, deep, dip)


def _thong(fill: Fill, paint: str, web: str) -> list[str]:
    """A thong laid flat: a deep front on narrow sides, the back's waist and strip behind it."""
    front = "M30,46 Q200,80 370,46 L371,96 Q276,176 230,346 Q200,356 170,346 Q124,176 29,96 Z"
    back = "M32,48 Q200,18 368,48 L368,64 Q240,80 212,180 L188,180 Q160,80 32,64 Z"
    leg = "M371,96 Q276,176 230,346"
    return [
        _path(back, inside(fill), 2.4),
        *care_label(200, 40),
        *cloth(front, paint, web),
        _dim("M371,96 Q276,176 230,346 L206,350 Q230,190 306,110 Z", 0.09),
        _highlight("M62,78 Q126,140 158,240", 6, 0.3),
        *edge(leg, fill), *edge(_mirror(leg), fill),
        _g("leg-opening", [stitched("M360,94 Q268,176 222,342", fill)]),
        _g("leg-opening", [stitched("M40,94 Q132,176 178,342", fill)]),
        stitched("M172,292 Q200,304 228,292", fill),
        *waistband(30, 370, 46, 20, 17, fill, paint, False, 0.4),
    ]  # fmt: skip


def _boy_shorts(fill: Fill, paint: str, web: str) -> list[str]:
    """Boy shorts laid flat: short straight legs with a stitched hem and a seam at the front."""
    body = "M46,70 Q200,92 354,70 Q366,130 370,190 L372,306 Q300,322 226,316 Q216,278 200,262 Q184,278 174,316 Q100,322 28,306 L30,190 Q34,130 46,70 Z"
    back = "M48,72 Q200,48 352,72 L352,96 L48,96 Z"
    return [
        _path(back, inside(fill), 2.4),
        *care_label(200, 68),
        *cloth(body, paint, web),
        _dim("M226,316 Q216,278 200,262 Q214,236 200,180 Q240,240 256,317 Z", 0.1),
        _dim("M84,112 Q96,210 74,310 Q124,214 108,114 Z", 0.07),
        _highlight("M62,120 Q50,180 50,262", 7, 0.32),
        _line("M200,96 L200,262", 1.6, "", seam(fill)),
        *edge("M174,316 Q184,278 200,262 Q216,278 226,316", fill),
        _g("leg-opening", [stitched("M30,292 Q100,308 176,302 M30,297 Q100,313 175,307", fill)]),
        _g("leg-opening", [stitched("M224,302 Q300,308 370,292 M225,307 Q300,313 370,297", fill)]),
        *waistband(46, 354, 70, 24, 11, fill, paint, True, 3),
    ]  # fmt: skip


#: The fabric an attribute names, as the weave it is drawn in; any other is drawn smooth.
CLOTHS = {
    "cotton": "jersey", "cotton_blend": "rib", "lace": "lace", "modal": "rib", "seamless": "",
    "microfiber": "", "satin": "",
}  # fmt: skip


def _word(value: str) -> str:
    return value.lower().replace("-", "_").replace(" ", "_")


def knickers(
    paint: str, fill: Fill, label: str | None, cut: str = "brief", trim: str = "plain", flat: str = "", fabric: str = "cotton"
) -> list[str]:
    """Knickers in one of the cuts, with a ribbon bow; lace ones have a scalloped waist.
    ``flat`` lays them on the sheet with no shadow, for a pack's fan (gen#734)."""
    cut = _word(cut)
    defs, web = weave("lace" if trim == "lace" else CLOTHS.get(_word(fabric), ""), fill)
    wy: float
    ww: float
    deep: float
    dip: float
    if cut == "shorts":
        body, (wy, ww, deep, dip) = _boy_shorts(fill, paint, web), (70, 154, 24, 11)
    elif cut == "thong":
        body, (wy, ww, deep, dip) = _thong(fill, paint, web), (46, 170, 20, 17)
    else:
        body, at = _brief(cut if cut in BRIEFS else "brief", fill, paint, web, True)
        wy, ww, deep, dip = at[0], at[1], at[8], at[9]
    out = [_light(_LIGHT), *defs, *([] if flat else [_shadow(200, 352, 120)]), *body]
    if trim == "lace":
        foot = along((200 + ww, wy + deep), (200, wy + deep + 2 * dip), (200 - ww, wy + deep), 18)
        out.append(_g("lace-trim", scallops(foot[::-1], fill, 6)))
    if _word(fabric) != "seamless":
        out += bow(200, wy + deep + dip - 1, fill, 0.9)
    return out


def pants(
    paint: str, fill: Fill, label: str | None, cut: str = "brief", trim: str = "plain", flat: str = "", fabric: str = "cotton"
) -> list[str]:
    """Everyday pants laid flat: a covered waistband, a front panel between two seams, a double
    gusset and bound legs, with a care label in the back and no bow."""
    defs, web = weave(CLOTHS.get(_word(fabric), ""), fill)
    body, at = _brief(_word(cut) if _word(cut) in BRIEFS else "brief", fill, paint, web, False)
    wy, ww, hy, hw, gy, gw, qx, qy, deep, dip = at
    top = wy + deep
    # the leg binding, a strip of the cloth folded over the edge
    outer = f"M{200 + hw:g},{hy:g} Q{200 + qx:g},{qy:g} {200 + gw:g},{gy:g}"
    strip = f"{outer} L{200 + gw - 11:g},{gy - 2:g} Q{200 + qx - 13:g},{qy - 12:g} {200 + hw - 3:g},{hy - 15:g} Z"
    out = [_light(_LIGHT), *defs, *([] if flat else [_shadow(200, 352, 120)]), *body]
    for d in (strip, _mirror(strip)):
        out += [*cloth(d, paint, width=1.6), _dim(d, 0.05)]
    if _word(fabric) != "seamless":
        panel = f"M{200 - ww * 0.5:g},{top + dip * 1.4:g} Q{200 - ww * 0.42:g},{(top + gy) / 2:g} {200 - gw + 4:g},{gy - 50:g}"
        for d in (panel, _mirror(panel)):
            out += [_line(d, 1.8, "", seam(fill)), stitched(_shifted(d, 5), fill, 1.1)]
    gusset = f"M{200 - gw + 2:g},{gy - 50:g} Q200,{gy - 38:g} {200 + gw - 2:g},{gy - 50:g} L{200 + gw - 11:g},{gy - 4:g} L{200 - gw + 11:g},{gy - 4:g} Z"
    out += [_lit(gusset, 0.12), _line(f"M{200 - gw + 2:g},{gy - 50:g} Q200,{gy - 38:g} {200 + gw - 2:g},{gy - 50:g}", 1.8, "", seam(fill))]
    return [*out, *care_label(200, wy - 2)]


def _shifted(d: str, by: float) -> str:
    """``d`` moved ``by`` to the right."""
    return _across(d, lambda x: x + by)


def _slim(d: str, share: float) -> str:
    """``d`` at ``share`` of its width, about the sheet's middle line."""
    return _across(d, lambda x: round(200 + (x - 200) * share, 1))


def _across(d: str, move: Callable[[float], float]) -> str:
    """``d`` with each point's x moved."""
    return re.sub(r"(-?[\d.]+),", lambda m: f"{move(float(m[1])):g},", d)


# --------------------------------------------------------------------------
# Boxers
# --------------------------------------------------------------------------


def _button(x: float, y: float) -> str:
    return (
        f'<circle cx="{x:g}" cy="{y:g}" r="5" fill="#fbfaf6" stroke="{INK}" stroke-width="1.3"/>'
        f'<circle cx="{x - 1.4:g}" cy="{y:g}" r="0.8" fill="{INK}"/><circle cx="{x + 1.4:g}" cy="{y:g}" r="0.8" fill="{INK}"/>'
    )


def boxers(paint: str, fill: Fill, label: str | None, fit: str = "boxer") -> list[str]:
    """Trunks with a contoured front, boxer shorts with a button fly, or Y-front briefs, laid flat
    under a deep elastic waistband."""
    defs, web = weave("woven" if fit == "boxer" else "jersey", fill)
    out = [_light(_LIGHT), *defs, _shadow(200, 352, 130)]
    if fit == "brief":
        body = "M44,60 Q200,76 356,60 Q368,110 371,176 Q270,204 250,344 Q200,356 150,344 Q130,204 29,176 Q32,110 44,60 Z"
        leg = "M371,176 Q270,204 250,344"
        y_front = "M150,96 Q152,190 200,240 M250,96 Q248,190 200,240 M200,240 L200,346"
        return [
            *out,
            _path("M46,62 Q200,40 354,62 L354,84 L46,84 Z", inside(fill), 2.4),
            *care_label(200, 56),
            *cloth(body, paint, web),
            _dim("M371,176 Q270,204 250,344 L222,350 Q236,210 330,150 Z", 0.08),
            _highlight("M62,112 Q52,136 52,160", 7, 0.32),
            *edge(leg, fill), *edge(_mirror(leg), fill),
            _g("leg", [stitched("M362,172 Q260,198 241,342", fill, 1.5)]),
            _g("leg", [stitched("M38,172 Q140,198 159,342", fill, 1.5)]),
            _g("fly", [
                _dim("M168,96 Q168,184 200,222 Q214,238 214,346 L200,348 L200,240 Q152,190 150,96 Z", 0.09),
                _line(y_front, 3.2, "", seam(fill)),
                stitched("M157,96 Q160,186 206,232 M243,96 Q240,186 206,232 M207,240 L207,344", fill, 1.1),
            ]),
            *waistband(44, 356, 60, 30, 8, fill, paint, True, 4),
        ]  # fmt: skip
    trunks = fit == "trunks"
    foot = 312 if trunks else 344
    top = 52 if trunks else 40
    crotch = 246 if trunks else 232
    ww, hw = (152, 171) if trunks else (136, 171)
    body = (
        f"M{200 - ww},{top} Q200,{top + 16} {200 + ww},{top} Q{200 + hw - 4},{top + 90} {200 + hw - 1},{foot - 90} L{200 + hw},{foot - 8} "
        f"Q290,{foot + 8} 216,{foot} Q212,{crotch + 26} 200,{crotch} Q188,{crotch + 26} 184,{foot} Q110,{foot + 8} {200 - hw},{foot - 8} "
        f"L{200 - hw + 1},{foot - 90} Q{200 - hw + 4},{top + 90} {200 - ww},{top} Z"
    )
    deep = 34 if trunks else 28
    out += [
        _path(f"M{202 - ww},{top + 2} Q200,{top - 20} {198 + ww},{top + 2} L{198 + ww},{top + 24} L{202 - ww},{top + 24} Z", inside(fill), 2.4),
        *care_label(200, top - 5),
        *cloth(body, paint, web),
        _dim(f"M216,{foot} Q212,{crotch + 26} 200,{crotch} Q240,{crotch + 20} 262,{foot + 3} Z", 0.12),
        _dim(f"M{210 - hw * 0.7:g},{top + 60} Q{212 - hw * 0.66:g},{foot - 110} {200 - hw * 0.72:g},{foot} Q{226 - hw * 0.62:g},{foot - 120} {226 - hw * 0.66:g},{top + 60} Z", 0.08),
        _highlight(f"M{214 - hw:g},{top + 84} Q{211 - hw:g},{foot - 110} {212 - hw:g},{foot - 40}", 7, 0.34),
        *edge(f"M184,{foot} Q188,{crotch + 26} 200,{crotch} Q212,{crotch + 26} 216,{foot}", fill),
    ]
    for d in (f"M{203 - hw},{foot - 21} Q110,{foot - 5} 185,{foot - 12} M{203 - hw},{foot - 16} Q110,{foot} 185,{foot - 7}",):
        out += [_g("leg", [stitched(d, fill)]), _g("leg", [stitched(_mirror(d), fill)])]
    if trunks:
        pouch = f"M158,{top + deep} Q138,{crotch - 60} 200,{crotch}"
        out.append(_g("fly", [
            _line(f"{pouch} {_mirror(pouch)}", 1.9, "", seam(fill)),
            stitched(f"M152,{top + deep} Q130,{crotch - 58} 196,{crotch + 3} M248,{top + deep} Q270,{crotch - 58} 204,{crotch + 3}", fill, 1.1),
            _line(f"M186,{top + deep + 6} Q184,{crotch - 74} 214,{crotch - 50} M200,{crotch - 40} L200,{crotch}", 1.8, "", seam(fill)),
        ]))  # fmt: skip
    else:
        placket = f"M184,{top + deep} L184,{crotch - 34} Q186,{crotch - 20} 200,{crotch - 18} L216,{crotch - 18} L216,{top + deep} Z"
        out.append(_g("fly", [
            *cloth(placket, paint, web, width=1.8),
            stitched(f"M189,{top + deep} L189,{crotch - 36} Q191,{crotch - 25} 202,{crotch - 23} L216,{crotch - 23}", fill),
            _button(201, top + deep + 36), _button(201, top + deep + 84),
            _line(f"M200,{crotch - 18} L200,{crotch}", 1.8, "", seam(fill)),
        ]))  # fmt: skip
    return [*out, *waistband(200 - ww, 200 + ww, top, deep, 8, fill, paint, True, 3)]


# --------------------------------------------------------------------------
# Vests
# --------------------------------------------------------------------------


def strap(x0: float, y0: float, x1: float, y1: float, wide: float, fill: Fill, paint: str, slider: bool = True) -> str:
    """One strap from (x0, y0) down to (x1, y1), with its slider, marked ``strap``."""
    h = wide / 2
    d = f"M{x0 - h:g},{y0:g} L{x0 + h:g},{y0:g} L{x1 + h:g},{y1:g} L{x1 - h:g},{y1:g} Z"
    out = [*cloth(d, paint, part="straps", width=2.0), *edge(f"M{x0 - h:g},{y0:g} L{x1 - h:g},{y1:g}", fill, 1.0)]
    if slider:
        t = 0.42
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        out.append(_path(f"M{x - h - 3:g},{y - 5:g} L{x + h + 3:g},{y - 5:g} L{x + h + 3:g},{y + 5:g} L{x - h - 3:g},{y + 5:g} Z", "#d8dade", 1.3, ' class="part-straps-over"'))
    return _g("strap", out)


def vest(
    paint: str, fill: Fill, label: str | None, style: str = "strappy", trim: str = "plain", fabric: str = "cotton"
) -> list[str]:
    """A vest laid flat: strappy, a camisole with a V neck, a crop, sleeveless on wide shoulders, or
    a ribbed thermal with short sleeves."""
    style = _word(style)
    kind = CLOTHS.get(_word(fabric), "jersey")
    defs, web = weave("rib" if style in ("thermal", "crop") else kind, fill)
    out = [_light(_LIGHT), *defs, _shadow(200, 354, 112)]
    if style == "thermal":
        body = "M148,40 Q200,72 252,40 L292,54 Q302,120 300,190 L304,346 Q200,356 96,346 L100,190 Q98,120 108,54 Z"
        sleeve = "M109,53 Q74,62 58,96 Q42,132 30,176 Q58,198 98,198 Q100,120 109,53 Z"
        neck = "M148,40 Q156,88 200,90 Q244,88 252,40 L241,37 Q236,76 200,78 Q164,76 159,37 Z"
        cuff = "M30,176 Q58,198 98,198 L99,184 Q62,184 34,163 Z"
        out += [
            *(_g("sleeve", [*cloth(d, paint, web), *cloth(c, paint, width=1.8), stitched(s, fill)])
              for d, c, s in ((sleeve, cuff, "M36,158 Q64,178 99,179"), (_mirror(sleeve), _mirror(cuff), "M364,158 Q336,178 301,179"))),
            _path("M159,37 Q200,50 241,37 Q236,76 200,78 Q164,76 159,37 Z", inside(fill), 1.8),
            *care_label(200, 47),
            *cloth(body.replace("M148,40 Q200,72 252,40", "M148,40 Q156,88 200,90 Q244,88 252,40"), paint, web),
            *cloth(neck, paint, width=2.0),
            *_folds(100, 300, 196, 346),
            _highlight("M118,78 Q110,130 113,176", 6, 0.34),
            *edge("M108,60 Q98,120 100,198 M292,60 Q302,120 300,198", fill),
            stitched("M97,331 Q200,341 303,331 M97,336 Q200,346 303,336", fill),
        ]  # fmt: skip
        return out
    if style == "sleeveless":
        body = "M112,34 L158,34 Q160,122 200,126 Q240,122 242,34 L288,34 Q284,112 316,146 L322,344 Q200,356 78,344 L84,146 Q116,112 112,34 Z"
        shoulder = "M112,34 L158,34 Q158,58 162,78 L112,78 Q114,58 112,34 Z"
        out += [
            _path("M150,36 Q160,56 200,58 Q240,56 250,36 L250,134 L150,134 Z", inside(fill), 1.8),
            stitched("M160,54 Q180,64 200,64 Q220,64 240,54", fill, 1.0),
            *care_label(200, 68),
            *cloth(body, paint, web),
            *_folds(82, 318, 170, 346),
            _highlight("M124,48 Q124,110 104,150 Q98,190 99,226", 6, 0.34),
            *(_g("strap", cloth(d, paint, part="straps", width=2.0)) for d in (shoulder, _mirror(shoulder))),
            # the binding of the neck and the arms
            stitched("M150,38 Q152,132 200,136 Q248,132 250,38", fill),
            stitched("M121,38 Q125,116 93,150 M279,38 Q275,116 307,150", fill),
            *edge("M158,34 Q160,122 200,126 Q240,122 242,34 M112,34 Q116,112 84,146 M288,34 Q284,112 316,146", fill),
            stitched("M79,329 Q200,341 321,329 M79,334 Q200,346 321,334", fill),
        ]  # fmt: skip
        return out
    v = style == "camisole"
    crop = style == "crop"
    top, hem = (118, 336) if crop else (92, 348)
    low = 170 if v else 148 if not crop else 160
    half, foot = (150, 154) if crop else (124, 138 if v else 130)
    front = f"L200,{low}" if v else f"Q200,{low + 30}"
    neck_l = f"M{200 - half * 0.62:g},{top:g} "
    body = (
        f"{neck_l}{front} {200 + half * 0.62:g},{top:g} Q{200 + half * 0.8:g},{top + 34:g} {200 + half:g},{top + 46:g} "
        f"Q{200 + half - 2:g},{top + 130:g} {200 + foot:g},{hem - 4:g} Q200,{hem + 8:g} {200 - foot:g},{hem - 4:g} "
        f"Q{200 - half + 2:g},{top + 130:g} {200 - half:g},{top + 46:g} Q{200 - half * 0.8:g},{top + 34:g} {200 - half * 0.62:g},{top:g} Z"
    ).replace(f"L200,{low} {200 + half * 0.62:g}", f"L200,{low} L{200 + half * 0.62:g}")
    back = f"M{200 - half * 0.9:g},{top + 40:g} Q{200 - half * 0.5:g},{top + 14:g} 200,{top + 10:g} Q{200 + half * 0.5:g},{top + 14:g} {200 + half * 0.9:g},{top + 40:g} L{200 + half * 0.9:g},{top + 80:g} L{200 - half * 0.9:g},{top + 80:g} Z"
    wide = 26 if crop else 11
    out += [
        *(strap(200 + s * half * 0.56, 36, 200 + s * half * 0.6, top + 8, wide, fill, paint, not crop) for s in (-1, 1)),
        _path(back, inside(fill), 1.8),
        *care_label(200, top + 16),
        *cloth(body, paint, web),
        *_folds(200 - half, 200 + half, top + 70, hem),
        _highlight(f"M{216 - half:g},{top + 62:g} Q{217 - half:g},{top + 120:g} {210 - half:g},{hem - 60:g}", 7, 0.5 if v else 0.34),
        *edge(f"{neck_l}{front} {'L' if v else ''}{200 + half * 0.62:g},{top:g}", fill),
        *([_highlight(f"M{250:g},{top + 80} Q264,{top + 140} 256,{hem - 26}", 9, 0.28)] if v else []),
        stitched(f"M{204 - foot:g},{hem - 17:g} Q200,{hem - 5:g} {196 + foot:g},{hem - 17:g} M{203 - foot:g},{hem - 12:g} Q200,{hem:g} {197 + foot:g},{hem - 12:g}", fill),
    ]
    if crop:
        band = f"M{200 - foot + 2},{hem - 32} Q200,{hem - 20} {200 + foot - 2},{hem - 32} L{200 + foot},{hem - 4} Q200,{hem + 8} {200 - foot},{hem - 4} Z"
        out += [*cloth(band, paint, width=2.0), stitched(f"M{204 - foot},{hem - 26} Q200,{hem - 14} {196 + foot},{hem - 26}", fill)]
    if trim == "lace":
        x = half * 0.62
        run = along((200 - x, top), (200 - x / 2, (top + low) / 2), (200, low), 7)[:-1] + along((200, low), (200 + x / 2, (top + low) / 2), (200 + x, top), 7)
        out.append(_g("lace-trim", scallops(run, fill, 6)))
    elif not crop:
        out.append(stitched(f"M{204 - half * 0.62:g},{top + 7:g} Q200,{low + 40:g} {196 + half * 0.62:g},{top + 7:g}", fill))
        out += bow(200, (top + low + 30) / 2 + 10, fill, 0.7)
    return out


def _folds(x0: float, x1: float, y0: float, y1: float) -> list[str]:
    """The soft folds of a body lying flat between x0 and x1: shaded hollows, a lit ridge by each."""
    w, h = x1 - x0, y1 - y0
    at = lambda u, v: f"{x0 + u * w:.1f},{y0 + v * h:.1f}"  # noqa: E731
    return [
        _dim(f"M{at(0.12, 1)} Q{at(0.24, 0.55)} {at(0.14, 0.1)} Q{at(0.34, 0.55)} {at(0.22, 1.01)} Z", 0.09),
        _dim(f"M{at(0.46, 1.02)} Q{at(0.54, 0.62)} {at(0.42, 0.24)} Q{at(0.64, 0.62)} {at(0.56, 1.02)} Z", 0.08),
        _dim(f"M{at(0.99, 0.02)} Q{at(0.8, 0.22)} {at(0.76, 0.56)} Q{at(0.9, 0.34)} {at(0.99, 0.24)} Z", 0.1),
        _highlight(f"M{at(0.28, 0.96)} Q{at(0.37, 0.55)} {at(0.24, 0.2)} M{at(0.62, 0.96)} Q{at(0.67, 0.62)} {at(0.52, 0.32)}", 3.5, 0.24),
    ]


# --------------------------------------------------------------------------
# Slips
# --------------------------------------------------------------------------

#: length -> (the hem's y, the bodice's half-width, the waist's y and half-width, the hem's
#: half-width). Each fills the sheet's height, so a longer one is drawn slimmer. A slip keeps the
#: proportions of a dress, and so covers less than half the sheet (its named floor, gen#1200).
SLIP_CUTS = {
    "mini": (344, 96, 172, 90, 136),
    "midi": (351, 80, 156, 73, 116),
    "full": (358, 68, 142, 61, 102),
}


def slip(
    paint: str, fill: Fill, label: str | None, length: str = "midi", trim: str = "plain", fabric: str = "satin"
) -> list[str]:
    """A slip dress laid flat on thin adjustable straps: a V neck with darted cups, a bias skirt in
    long folds, and a plain or a lace hem."""
    hem, half, wy, waist, flare = SLIP_CUTS.get(_word(length), SLIP_CUTS["midi"])
    top, low = 70, 112
    x = half * 0.6
    foot = hem - 12 if trim == "lace" else hem - 6
    side = f"Q{200 + half * 0.82:g},{top + 32} {200 + half},{top + 42} Q{200 + half - 2},{wy - 24} {200 + waist},{wy} Q{200 + waist + 14},{(wy + hem) / 2 - 10:g} {200 + flare},{foot}"
    back_side = f"Q{200 - waist - 14},{(wy + hem) / 2 - 10:g} {200 - waist},{wy} Q{200 - half + 2},{wy - 24} {200 - half},{top + 42} Q{200 - half * 0.82:g},{top + 32} {200 - x:g},{top}"
    body = f"M{200 - x:g},{top} Q{200 - x * 0.4:g},{low - 6} 200,{low} Q{200 + x * 0.4:g},{low - 6} {200 + x:g},{top} {side} Q200,{foot + 14} {200 - flare},{foot} {back_side} Z"
    back = f"M{200 - half + 6},{top + 40} Q200,{top + 6} {200 + half - 6},{top + 40} L{200 + half - 6},{top + 70} L{200 - half + 6},{top + 70} Z"
    folds = []
    for u in (-0.62, -0.2, 0.22, 0.6):
        a, b = 200 + waist * u, 200 + flare * u * 1.12
        folds.append(_dim(f"M{a:.1f},{wy + 20} Q{(a + b) / 2 - 7:.1f},{(wy + foot) / 2:.1f} {b - 9:.1f},{foot + 5} L{b + 13:.1f},{foot + 5} Q{(a + b) / 2 + 8:.1f},{(wy + foot) / 2:.1f} {a:.1f},{wy + 20} Z", 0.09))
        folds.append(_highlight(f"M{a + 12:.1f},{wy + 34} Q{(a + b) / 2 + 18:.1f},{(wy + foot) / 2:.1f} {b + 24 if u < 0.5 else b + 18:.1f},{foot - 8}", 5, 0.3))
    out = [
        _light(_LIGHT, 0.42, 0.34),
        _shadow(200, hem + 4, 130),
        *(strap(200 + s * (x - 6), 32, 200 + s * x, top + 6, 9, fill, paint) for s in (-1, 1)),
        _path(back, inside(fill), 1.8),
        *care_label(200, top + 24),
        *cloth(body, paint),
        *folds,
        # the darts that shape the bodice, and the seam under it
        _line(f"M{200 - half + 1},{top + 66} Q{200 - half * 0.7:g},{top + 62} {200 - half * 0.5:g},{top + 56} M{199 + half},{top + 66} Q{200 + half * 0.7:g},{top + 62} {200 + half * 0.5:g},{top + 56}", 1.6, "", seam(fill)),
        _line(f"M{200 - half * 0.99:g},{wy - 30} Q200,{wy - 14} {200 + half * 0.99:g},{wy - 30}", 1.5, "", seam(fill)),
        stitched(f"M{203 - x:g},{top + 6} Q{200 - x * 0.4:g},{low} 200,{low + 6} Q{200 + x * 0.4:g},{low} {197 + x:g},{top + 6}", fill),
        *edge(f"M{200 - x:g},{top} Q{200 - x * 0.4:g},{low - 6} 200,{low} Q{200 + x * 0.4:g},{low - 6} {200 + x:g},{top}", fill),
    ]  # fmt: skip
    if trim == "lace":
        defs, web = weave("lace", fill)
        band = f"M{213 - flare},{foot - 30} Q200,{foot - 16} {187 + flare},{foot - 30} L{200 + flare},{foot} Q200,{foot + 14} {200 - flare},{foot} Z"
        run = along((200 - flare, foot), (200, foot + 14), (200 + flare, foot), 16)
        out += [*defs, _g("lace-trim", [*scallops(run, fill, 6), *cloth(band, _tint(fill.base, 0.35), web, width=1.8)])]
    else:
        out.append(stitched(f"M{204 - flare},{foot - 9} Q200,{foot + 5} {196 + flare},{foot - 9}", fill))
    return out


# --------------------------------------------------------------------------
# Shapewear
# --------------------------------------------------------------------------


def shapewear(
    paint: str, fill: Fill, label: str | None, type: str = "bodysuit", seamless: str = "yes", control: str = "medium"  # noqa: A002
) -> list[str]:
    """Shapewear laid flat: a bodysuit, a bra-friendly one with a plunge front, thigh shorts or a
    high-waisted brief. A seamed one shows its side panels, and each level of control one more knit
    band across the front."""
    kind = _word(type)
    defs, web = weave("rib", fill)
    out = [_light(_LIGHT), *defs, _shadow(200, 354, 118)]
    if kind in ("bodysuit", "bra_friendly"):
        plunge = kind == "bra_friendly"
        neck = "Q132,140 200,206 Q268,140 296,70" if plunge else "Q142,120 200,122 Q258,120 276,70"
        k = 0.7  # a bodysuit is half as wide as it is long
        a, b = (104, 296) if plunge else (124, 276)
        body = (
            f"M{a},70 {neck} Q312,102 344,116 Q340,180 324,210 Q334,248 350,282 Q276,298 240,348 Q200,354 160,348 "
            f"Q124,298 50,282 Q66,248 76,210 Q60,180 56,116 Q88,102 {a},70 Z"
        )
        back = "M64,116 Q200,56 336,116 L330,158 L70,158 Z" if not plunge else "M64,116 Q200,80 336,116 L322,214 L78,214 Z"
        body, back = _slim(body, k), _slim(back, k)
        out += [
            *(strap(200 + (x - 200) * k + d, 32, 200 + (x - 200) * k + d / 2, 78, 12, fill, paint) for x, d in ((a + 8, 3), (b - 8, -3))),
            _path(_slim("M350,282 Q294,314 244,348 L156,348 Q106,314 50,282 Z", k), inside(fill), 2.2),
            _path(back, inside(fill), 2.0),
            *care_label(200, 90 if not plunge else 104),
            *cloth(body, paint),
            _highlight(_slim("M74,132 Q80,186 92,210 Q82,244 74,266", k), 7, 0.36),
            _dim(_slim("M344,116 Q340,180 324,210 Q334,248 350,282 L308,292 Q298,248 292,210 Q306,180 308,102 Z", k), 0.09),
            stitched(_slim("M57,276 Q130,292 166,344 M343,276 Q270,292 234,344", k), fill, 1.5),
            *edge(_slim(f"M{a},70 {neck} M50,282 Q124,298 160,348 M350,282 Q276,298 240,348", k), fill),
            # the popper gusset
            _line(_slim("M166,328 Q200,336 234,328", k), 1.8, "", seam(fill)),
            *(f'<circle cx="{x}" cy="{y}" r="3.2" fill="#d8dade" stroke="{INK}" stroke-width="1.1"/>' for x, y in ((189, 339), (200, 341), (211, 339))),
        ]  # fmt: skip
        panel, y0, y1, reach = _slim("M108,100 Q138,210 88,288", k), 150 if not plunge else 216, 314, 106 * k
    elif kind == "shorts":
        k = 0.88
        body = _slim("M66,40 Q200,54 334,40 Q352,110 364,190 L368,338 Q290,350 222,342 Q216,262 200,238 Q184,262 178,342 Q110,350 32,338 L36,190 Q48,110 66,40 Z", k)
        out += [
            _path(_slim("M68,42 Q200,24 332,42 L332,64 L68,64 Z", k), inside(fill), 2.2),
            *care_label(200, 37),
            *cloth(body, paint),
            _highlight(_slim("M74,96 Q56,150 54,222 L52,296", k), 7, 0.36),
            _dim(_slim("M222,342 Q216,262 200,238 Q232,250 252,345 Z", k), 0.12),
            _dim(_slim("M334,60 Q352,120 364,190 L368,338 L336,344 Q338,190 308,60 Z", k), 0.08),
            *edge(_slim("M178,342 Q184,262 200,238 Q216,262 222,342", k), fill),
            stitched(_slim("M34,324 Q110,336 178,328 M222,328 Q290,336 366,324", k), fill),
            *waistband(82, 318, 40, 36, 7, fill, paint, True, 6),
        ]  # fmt: skip
        panel, y0, y1, reach = _slim("M112,88 Q92,190 104,344", k), 80, 238, 128 * k
    else:
        strapped = fill.detail is not None and fill.detail[0] == "straps"
        brief, _ = _brief("strapped_brief" if strapped else "shape_brief", fill, paint, "", True)
        if strapped:
            out += [strap(x, 32, x, 74, 15, fill, paint) for x in (120, 280)]
        out += brief
        panel, y0, y1, reach = "M126,82 Q104,170 136,254", 104 if strapped else 70, 270, 112
    # the knit bands that hold the tummy, one for each level over light
    for i in range({"light": 0, "medium": 1, "firm": 2}.get(_word(control), 1)):
        mid = y0 + (y1 - y0) * (0.3 + 0.36 * i)
        half = reach * (0.8 if i == 0 or kind == "shorts" else 0.72)
        band = f"M{200 - half:g},{mid - 17:g} Q200,{mid - 3:g} {200 + half:g},{mid - 17:g} L{200 + half:g},{mid + 17:g} Q200,{mid + 31:g} {200 - half:g},{mid + 17:g} Z"
        out.append(_g("control-band", [_over(band, web), _dim(band, 0.07), _line(band, 1.4, ' stroke-opacity=".7"', seam(fill))]))
    if _word(seamless) != "yes":
        out += [_g("seam-panel", [_line(d, 1.9, "", seam(fill)), stitched(_shifted(d, s), fill, 1.1)]) for d, s in ((panel, 5), (_mirror(panel), -5))]
    return out


# --------------------------------------------------------------------------
# Tights
# --------------------------------------------------------------------------

#: The share of the cloth's own color that tights show, by denier: a low one is near sheer.
DENIER_OPACITY = {"10": 0.42, "15": 0.5, "20": 0.6, "40": 0.78, "60": 0.9, "100": 1.0}
#: The left leg of the tights in a pack, long and slim as they lie before they are worn: from the
#: hip to an ankle a third as wide, and a foot turned out. The pair is over three waists long.
_LEG = "M155,84 L200,87 L200,142 Q196,200 188,240 Q183,276 181,306 Q182,322 178,333 Q175,340 166,340 L132,340 Q117,340 117,330 Q117,322 131,319 Q152,315 155,300 Q155,268 152,236 Q147,186 149,136 Q149,104 155,84 Z"


def _pack_card(fill: Fill) -> list[str]:
    """The flat pack tights are sold in: a card with a slot to hang it by, in a tone the cloth
    stands out from."""
    card = "#efe8dc" if is_dark(fill) else "#66758a"
    front = "M90,28 L310,28 Q322,28 322,40 L322,346 Q322,358 310,358 L90,358 Q78,358 78,346 L78,40 Q78,28 90,28 Z"
    return [
        _path(front, card, 3.0),
        _over(front, f"url(#{_LIGHT})"),
        _path("M178,37 L222,37 Q227,37 227,41 Q227,45 222,45 L178,45 Q173,45 173,41 Q173,37 178,37 Z", "#fbfaf6", 1.6),
    ]


def _pack_film() -> list[str]:
    """The clear film over the pack: its sealed edge and its gloss."""
    return [
        _line("M88,52 L312,52 M88,350 L312,350", 1.2, ' stroke-opacity=".45" stroke-dasharray="2 3"'),
        '<path d="M92,56 L136,56 L92,178 Z" fill="#ffffff" fill-opacity=".34" stroke="none"/>',
        '<path d="M308,212 L308,300 L272,346 L256,346 Z" fill="#ffffff" fill-opacity=".22" stroke="none"/>',
        _highlight("M313,62 L313,150", 4, 0.5),
    ]


def tights(
    paint: str, fill: Fill, label: str | None, denier: str = "20", finish: str = "sheer", control: str = "no"
) -> list[str]:
    """Tights in the flat, clear-fronted pack they are sold in, which shows them whole: long slim
    legs from an elastic waistband to reinforced heels and toes, the tissue seen through a low denier.
    A control top is a denser panel over the hips, and a fleece lining shows at the turned waist.
    Out of a pack their outline would cover about a quarter of the sheet."""
    knit, web = weave("jersey", fill)
    both = (_LEG, _mirror(_LEG))
    legs = [_g("leg", cloth(d, paint, web, width=2.2)) for d in both]
    toe = "M139,317 Q134,328 140,340 L132,340 Q117,340 117,330 Q117,322 131,319 Z"
    heel = "M181,312 Q182,322 178,333 Q175,340 166,340 L160,340 Q164,320 181,312 Z"
    out = [
        _light(_LIGHT, 0.4, 0.3), *knit, _shadow(200, 358, 120), *_pack_card(fill),
        # the white tissue inside, so a sheer pair keeps its own color on any card
        *(_path(d, "#f6f3ee", 0) for d in both),
        f'<g opacity="{DENIER_OPACITY.get(str(denier), 0.6):g}">{"".join(legs)}</g>',
        *(_line(d, 2.2) for d in both),
        *(_dim(x, 0.18) for d in (toe, heel) for x in (d, _mirror(d))),
        _dim("M200,142 Q196,200 188,240 Q183,276 181,306 L174,306 Q176,250 184,190 Z", 0.12),
        _dim("M251,136 Q253,186 248,236 Q245,268 245,300 L235,300 Q236,240 238,150 Z", 0.12),
        _highlight("M161,116 Q159,190 164,290", 5, 0.34),
        _highlight("M216,150 Q221,220 227,290", 4, 0.26),
        _line("M200,90 L200,142", 1.5, "", seam(fill)),
        stitched("M196,92 L196,140 M204,92 L204,140", fill, 0.9),
        *(x for d in both for x in edge(d, fill, 1.1)),
    ]  # fmt: skip
    if control == "yes":
        panel = "M154,84 L246,84 Q251,106 251,140 Q226,148 200,146 Q174,148 149,140 Q149,106 154,84 Z"
        ribs, ribbed = weave("rib", fill)
        out += [*ribs, _g("control-panel", [_dim(panel, 0.2), _over(panel, ribbed), _line("M149,140 Q174,148 200,146 Q226,148 251,140", 1.6, "", seam(fill))])]
    lining = "M158,63 Q200,52 242,63 L241,72 Q200,82 159,72 Z"
    if finish == "fleece":
        pile, fleecy = weave("fleece", fill)
        out += [*pile, _path(lining, _tint(fill.base, 0.45), 1.8), _over(lining, fleecy), *(_over(d, fleecy) for d in both)]
    else:
        out.append(_path(lining, inside(fill), 1.8))
    return [*out, *waistband(157, 243, 63, 23, 4, fill, paint, True, 2), *_pack_film()]


# --------------------------------------------------------------------------
# Dressing gowns
# --------------------------------------------------------------------------

#: length -> (the hem's y, the body's half-width, the hem's half-width)
GOWN_CUTS = {"short": (316, 104, 122), "knee": (342, 92, 110), "full": (358, 82, 98)}


def _hood(top: float, v: float, fill: Fill, paint: str, web: str) -> list[str]:
    """A hood, up, above shoulders at ``top``: its crown in two halves on a center seam, and the
    hollow of it in the opening, whose bound edge runs on down the front to ``v``."""
    shell = f"M126,{top + 10} Q104,{top - 52} 142,46 Q168,26 200,26 Q232,26 258,46 Q296,{top - 52} 274,{top + 10} Q240,{top + 36} 200,{top + 40} Q160,{top + 36} 126,{top + 10} Z"
    rim = f"M200,42 Q142,44 143,{top - 20} Q144,{top + 8} 162,{top + 30} L180,{v + 14:g} L204,{v + 14:g} L238,{top + 30} Q256,{top + 8} 257,{top - 20} Q258,44 200,42 Z"
    hollow = f"M200,56 Q157,58 157,{top - 20} Q158,{top + 4} 174,{top + 24} L189,{v:g} L195,{v:g} L226,{top + 24} Q242,{top + 4} 243,{top - 20} Q243,58 200,56 Z"
    deep = f"M200,56 Q157,58 157,{top - 20} Q158,{top + 4} 174,{top + 24} L180,{top + 36} Q170,{top - 8} 176,{top - 26} Q182,78 214,74 Q236,74 242,{top - 34} Q236,58 200,56 Z"
    return [_g("hood", [
        *cloth(shell, paint, web),
        _dim(f"M258,46 Q296,{top - 52} 274,{top + 10} Q258,{top + 24} 240,{top + 30} Q268,{top - 40} 236,34 Z", 0.12),
        _highlight(f"M130,{top - 8} Q120,{top - 48} 146,58", 6, 0.36),
        *edge(shell, fill),
        # the seam over the crown, and on down the back inside
        _line("M200,27 L200,42", 2.0, "", seam(fill)),
        *cloth(rim, paint, web, width=2.4),
        _path(hollow, inside(fill), 2.2),
        _dim(hollow, 0.12), _dim(deep, 0.2),
        _line(f"M200,57 Q203,{top - 20} 200,{top + 14}", 2.0, "", seam(fill)),
        stitched(f"M195,59 Q198,{top - 20} 195,{top + 12} M205,59 Q208,{top - 20} 205,{top + 12}", fill, 1.0),
        stitched(f"M200,49 Q149,51 150,{top - 20} Q151,{top + 6} 168,{top + 27} L184,{v + 4:g} M200,49 Q250,51 250,{top - 20} Q249,{top + 6} 232,{top + 27} L200,{v + 4:g}", fill, 1.2),
        *care_label(200, top + 18),
        *edge(rim, fill, 1.1),
    ])]  # fmt: skip


def _poncho(paint: str, fill: Fill, fabric: str) -> list[str]:
    """A hooded towel poncho laid flat: one wide square of cloth to pull on, with no sleeves, no
    front opening and no belt, its sides open for the arms above two short seams."""
    defs, web = weave(fabric, fill)
    body = "M134,112 Q92,122 42,132 Q32,134 31,146 L28,338 Q200,356 372,338 L369,146 Q368,134 358,132 Q308,122 266,112 Z"
    arm = "M42,132 Q32,134 31,146 L29,244 Q42,196 46,133 Z"
    border = "M29,306 Q200,324 371,306 L372,338 Q200,356 28,338 Z"
    out = [
        _light(_LIGHT, 0.32, 0.28), *defs, _shadow(200, 354, 150),
        *cloth(body, paint, web),
        *_folds(48, 352, 170, 306),
        _highlight("M62,150 Q56,210 58,282", 7, 0.34),
        *edge("M31,146 L28,338 M369,146 L372,338", fill),
    ]  # fmt: skip
    for d in (arm, _mirror(arm)):  # the open side an arm goes through
        out += [_path(d, inside(fill), 2.0), _dim(d, 0.12)]
    out += [
        *(stitched(d, fill) for d in ("M53,134 Q49,200 35,252 L34,304", "M347,134 Q351,200 365,252 L366,304")),
        *cloth(border, paint, web, width=2.0),
        _dim(border, 0.07),
        stitched("M31,314 Q200,332 369,314", fill),
    ]
    return [*out, *_hood(112, 172, fill, paint, web)]


def dressing_gown(
    paint: str, fill: Fill, label: str | None, length: str = "knee", hood: str = "no", belt: str = "yes", fabric: str = "", style: str = ""
) -> list[str]:
    """A dressing gown laid flat, wrapped right over left: wide sleeves with turned cuffs, a shawl
    collar, two patch pockets and a tie belt. One with a hood has it up, over a plain wrap front, in
    place of the collar; a poncho (:func:`_poncho`) is pulled on."""
    if style == "poncho":
        return _poncho(paint, fill, _word(fabric))
    hooded = hood == "yes"
    hem, half, foot = GOWN_CUTS.get(_word(length), GOWN_CUTS["knee"])
    defs, web = weave(_word(fabric), fill)
    top = 112 if hooded else 44
    arm = 0.86 if hooded else 1.0  # the share of a sleeve left below a hood
    tie = top + (hem - top) * 0.46
    satin = _word(fabric) == "satin"
    sleeve = f"M{202 - half * 0.72:g},{top + 2} Q{200 - half - 12},{top + 10} {200 - half - 26},{top + 48 * arm:g} L30,{top + 168 * arm:g} Q50,{top + 188 * arm:g} 92,{top + 190 * arm:g} L{204 - half},{top + 100 * arm:g} Z"
    cuff = f"M30,{top + 168 * arm:g} Q50,{top + 188 * arm:g} 92,{top + 190 * arm:g} L98,{top + 166 * arm:g} Q62,{top + 162 * arm:g} 42,{top + 146 * arm:g} Z"
    body = f"M{200 - half * 0.74:g},{top} L{200 + half * 0.74:g},{top} Q{200 + half},{top + 14} {200 + half},{top + 70} Q{200 + half - 4},{tie:g} {200 + half + 2},{tie + 30:g} L{200 + foot},{hem - 6} Q200,{hem + 8} {200 - foot},{hem - 6} L{198 - half},{tie + 30:g} Q{204 - half},{tie:g} {200 - half},{top + 70} Q{200 - half},{top + 14} {200 - half * 0.74:g},{top} Z"
    v = tie - 8
    out = [_light(_LIGHT, 0.44 if satin else 0.32, 0.34 if satin else 0.28), *defs, _shadow(200, hem + 4, 130)]
    for d, c in ((sleeve, cuff), (_mirror(sleeve), _mirror(cuff))):
        out.append(_g("sleeve", [*cloth(d, paint, web), *cloth(c, paint, web, width=2.2), _dim(c, 0.06)]))
    out += [
        _dim(f"M{200 - half - 26},{top + 48} L{200 - half - 34},{top + 150 * arm:g} L{206 - half},{top + 98} Z", 0.08),
        _highlight(f"M{196 - half - 14},{top + 46} L58,{top + 136 * arm:g} M{200 + half + 16},{top + 52} L330,{top + 130 * arm:g}", 6, 0.34),
    ]
    out += [
        *cloth(body, paint, web),
        *_folds(200 - half, 200 + half, tie + 26, hem),
        # the front edge of the wrap, from the belt to the hem
        _dim(f"M178,{tie:g} L166,{hem + 1} L186,{hem + 2} L196,{tie:g} Z", 0.12),
        _line(f"M178,{tie:g} L166,{hem + 1}", 2.4),
        *edge(f"M179,{tie:g} L167,{hem}", fill),
        # the back of the neck, inside the collar
        _path(f"M{200 - half * 0.42:g},{top} L{200 + half * 0.42:g},{top} L186,{v:g} L180,{v:g} Z", inside(fill), 2.0),
        *([] if hooded else care_label(200, top + 6)),
    ]
    if hooded:
        out += _hood(top, v, fill, paint, web)
    else:
        collar = f"M{200 - half * 0.42:g},{top - 6} Q{200 - half * 0.76:g},{top} {200 - half * 0.72:g},{top + 26} Q{200 - half * 0.5:g},{(top + v) / 2 + 10:g} 180,{v + 10:g} L198,{v - 10:g} Q{200 - half * 0.16:g},{(top + v) / 2:g} {200 - half * 0.42:g},{top - 6} Z"
        over = f"M{200 + half * 0.42:g},{top - 6} Q{200 + half * 0.76:g},{top} {200 + half * 0.72:g},{top + 26} Q{200 + half * 0.5:g},{(top + v) / 2 + 14:g} 196,{v + 10:g} L172,{v + 10:g} Q{200 + half * 0.1:g},{(top + v) / 2:g} {200 + half * 0.42:g},{top - 6} Z"
        for d in (collar, over):
            out += [*cloth(d, paint, web, width=2.4), _dim(d, 0.06), *edge(d, fill)]
    y = tie + (hem - tie) * 0.34
    deep = min(54.0, (hem - y) * 0.62)
    for x0 in (200 - half * 0.86, 200 + half * 0.36):
        pocket = f"M{x0:g},{y:g} L{x0 + 48:g},{y:g} L{x0 + 48:g},{y + deep - 6:g} Q{x0 + 46:g},{y + deep:g} {x0 + 40:g},{y + deep:g} L{x0 + 8:g},{y + deep:g} Q{x0 + 2:g},{y + deep:g} {x0:g},{y + deep - 6:g} Z"
        out += [*cloth(pocket, paint, web, width=2.0), stitched(f"M{x0 + 3:g},{y + 9:g} L{x0 + 45:g},{y + 9:g}", fill), *edge(f"M{x0:g},{y:g} L{x0 + 48:g},{y:g}", fill)]
    band = f"M{204 - foot},{hem - 32} Q200,{hem - 18} {196 + foot},{hem - 32} L{200 + foot},{hem - 6} Q200,{hem + 8} {200 - foot},{hem - 6} Z"
    if fill.detail and fill.detail[0] == "hem":
        out += cloth(band, paint, web, "hem", 2.0)
    out.append(stitched(f"M{204 - foot},{hem - 18} Q200,{hem - 4} {196 + foot},{hem - 18}", fill, part="hem"))
    if satin:
        out.append(_highlight(f"M{216 - half},{tie + 30:g} Q{210 - half},{(tie + hem) / 2:g} {208 - foot},{hem - 40} M{262},{tie + 26:g} Q272,{(tie + hem) / 2:g} 268,{hem - 34}", 8, 0.36))
    if _word(belt) == "yes":
        sash = f"M{202 - half},{tie - 11:g} Q200,{tie + 1:g} {198 + half},{tie - 11:g} L{199 + half},{tie + 11:g} Q200,{tie + 23:g} {201 - half},{tie + 11:g} Z"
        tail = f"M184,{tie + 8:g} L198,{tie + 12:g} L188,{tie + 84:g} L168,{tie + 80:g} Z"
        tail2 = f"M192,{tie + 10:g} L206,{tie + 8:g} L224,{tie + 70:g} L204,{tie + 76:g} Z"
        knot = f"M178,{tie - 8:g} Q194,{tie - 14:g} 208,{tie - 6:g} Q212,{tie + 8:g} 204,{tie + 18:g} Q190,{tie + 22:g} 178,{tie + 16:g} Q172,{tie + 4:g} 178,{tie - 8:g} Z"
        out.append(_g("belt", [
            x for d in (sash, tail2, tail, knot) for x in (*cloth(d, paint, web, width=2.2), _dim(d, 0.1), *edge(d, fill, 1.0))
        ]))  # fmt: skip
    return out


#: look -> its drawing, called as a shape's own is (:mod:`textured_looks`).
DRAWINGS = {"everyday pants": pants}

register(
    {
        "knickers": knickers, "boxers": boxers, "vest": vest, "slip": slip,
        "shapewear": shapewear, "tights": tights, "dressing_gown": dressing_gown,
    }
)  # fmt: skip
