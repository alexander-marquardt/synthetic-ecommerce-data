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


def waistband(x0: float, x1: float, y: float, deep: float, dip: float, fill: Fill, paint: str, ribbed: bool = True, lean: float = 0.0) -> list[str]:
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
    return " ".join(
        f"{t[: len(t) - len(t.lstrip('MLCQ'))]}{float(t.lstrip('MLCQ').split(',')[0]) + by:g},{t.split(',')[1]}" if "," in t else t
        for t in d.split()
    )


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
    half, foot = (150, 154) if crop else (134, 150 if v else 142)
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
#: half-width). A mini is short for its width, so it is drawn wider on the sheet.
SLIP_CUTS = {
    "mini": (334, 130, 180, 124, 171),
    "midi": (346, 118, 174, 112, 165),
    "full": (358, 110, 164, 104, 160),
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
        a, b = (104, 296) if plunge else (124, 276)
        body = (
            f"M{a},70 {neck} Q312,102 344,116 Q340,180 324,210 Q334,248 350,282 Q276,298 240,348 Q200,354 160,348 "
            f"Q124,298 50,282 Q66,248 76,210 Q60,180 56,116 Q88,102 {a},70 Z"
        )
        back = "M64,116 Q200,56 336,116 L330,158 L70,158 Z" if not plunge else "M64,116 Q200,80 336,116 L322,214 L78,214 Z"
        out += [
            *(strap(x0, 32, x1, 78, 15, fill, paint) for x0, x1 in ((a + 10, a + 5), (b - 10, b - 5))),
            _path("M350,282 Q294,314 244,348 L156,348 Q106,314 50,282 Z", inside(fill), 2.2),
            _path(back, inside(fill), 2.0),
            *care_label(200, 90 if not plunge else 104),
            *cloth(body, paint),
            _highlight("M74,132 Q80,186 92,210 Q82,244 74,266", 7, 0.36),
            _dim("M344,116 Q340,180 324,210 Q334,248 350,282 L308,292 Q298,248 292,210 Q306,180 308,102 Z", 0.09),
            stitched("M57,276 Q130,292 166,344 M343,276 Q270,292 234,344", fill, 1.5),
            *edge(f"M{a},70 {neck} M50,282 Q124,298 160,348 M350,282 Q276,298 240,348", fill),
            # the popper gusset
            _line("M166,328 Q200,336 234,328", 1.8, "", seam(fill)),
            *(f'<circle cx="{x}" cy="{y}" r="3.2" fill="#d8dade" stroke="{INK}" stroke-width="1.1"/>' for x, y in ((184, 339), (200, 341), (216, 339))),
        ]  # fmt: skip
        panel, y0, y1, reach = "M108,100 Q138,210 88,288", 150 if not plunge else 216, 314, 106
    elif kind == "shorts":
        body = "M66,40 Q200,54 334,40 Q352,110 364,190 L368,338 Q290,350 222,342 Q216,262 200,238 Q184,262 178,342 Q110,350 32,338 L36,190 Q48,110 66,40 Z"
        out += [
            _path("M68,42 Q200,24 332,42 L332,64 L68,64 Z", inside(fill), 2.2),
            *care_label(200, 37),
            *cloth(body, paint),
            _highlight("M74,96 Q56,150 54,222 L52,296", 7, 0.36),
            _dim("M222,342 Q216,262 200,238 Q232,250 252,345 Z", 0.12),
            _dim("M334,60 Q352,120 364,190 L368,338 L336,344 Q338,190 308,60 Z", 0.08),
            *edge("M178,342 Q184,262 200,238 Q216,262 222,342", fill),
            stitched("M34,324 Q110,336 178,328 M222,328 Q290,336 366,324", fill),
            *waistband(66, 334, 40, 36, 7, fill, paint, True, 7),
        ]  # fmt: skip
        panel, y0, y1, reach = "M112,88 Q92,190 104,344", 80, 238, 128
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
#: The left leg, laid flat from the waist to a foot turned out to the side.
_LEG = "M66,82 L200,90 L200,150 Q196,232 184,300 Q187,332 178,350 Q172,356 158,355 L56,355 Q28,354 28,335 Q30,316 58,311 Q94,304 98,282 Q90,204 62,138 Q58,106 66,82 Z"


def tights(
    paint: str, fill: Fill, label: str | None, denier: str = "20", finish: str = "sheer", control: str = "no"
) -> list[str]:
    """Tights laid flat, both legs down to their reinforced toes and heels: a deep waistband, and
    the light through a low denier. A control top is a denser panel, and a fleece lining shows at
    the turned waist."""
    knit, web = weave("jersey", fill)
    both = (_LEG, _mirror(_LEG))
    legs = [_g("leg", cloth(d, paint, web, width=2.6)) for d in both]
    toe = "M72,307 Q66,332 74,355 L56,355 Q28,354 28,335 Q30,316 58,311 Z"
    heel = "M185,310 Q186,334 178,350 Q172,356 158,355 L142,355 Q148,326 185,310 Z"
    folds = "M98,286 Q138,300 184,284 Q142,312 94,298 Z M86,214 Q126,228 162,218 Q124,240 89,224 Z"
    out = [
        _light(_LIGHT, 0.4, 0.3), *knit, _shadow(200, 356, 150),
        # the paper seen through the knit
        *(_path(d, "#f6f3ee", 0) for d in both),
        f'<g opacity="{DENIER_OPACITY.get(str(denier), 0.6):g}">{"".join(legs)}</g>',
        *(_line(d, 2.4) for d in both),
        *(_dim(x, 0.13) for d in (toe, heel) for x in (d, _mirror(d))),
        *(_dim(x, 0.08) for x in (folds, _mirror(folds))),
        _dim("M200,150 Q204,232 216,300 L234,300 Q238,240 232,190 Q222,164 200,150 Z", 0.1),
        _highlight("M86,122 Q108,200 116,280", 8, 0.34),
        _highlight("M302,130 Q288,200 282,280", 6, 0.24),
        _highlight("M96,326 Q116,320 138,324", 5, 0.26),
        _line("M200,96 L200,150", 1.8, "", seam(fill)),
        stitched("M195,96 L195,148 M205,96 L205,148", fill, 1.0),
        *(x for d in both for x in edge(d, fill, 1.1)),
        *(_line(x, 1.5, "", seam(fill)) for d in ("M72,307 Q66,332 74,355", "M185,310 Q148,326 142,355") for x in (d, _mirror(d))),
    ]  # fmt: skip
    if control == "yes":
        panel = "M66,80 Q200,98 334,80 Q342,106 339,134 Q270,152 200,150 Q130,152 61,134 Q58,106 66,80 Z"
        ribs, ribbed = weave("rib", fill)
        out += [*ribs, _g("control-panel", [_dim(panel, 0.2), _over(panel, ribbed), _line("M61,134 Q130,152 200,150 Q270,152 339,134", 1.8, "", seam(fill))])]
    if finish == "fleece":
        pile, fleecy = weave("fleece", fill)
        lining = "M72,46 Q200,24 328,46 L326,60 Q200,78 74,60 Z"
        out += [*pile, _path(lining, _tint(fill.base, 0.45), 2.0), _over(lining, fleecy), *(_over(d, fleecy) for d in both)]
    else:
        out.append(_path("M73,48 Q200,30 327,48 L327,62 L73,62 Z", inside(fill), 2.0))
    out += care_label(200, 41)
    return [*out, *waistband(70, 330, 48, 34, 8, fill, paint, True, 4)]


# --------------------------------------------------------------------------
# Dressing gowns
# --------------------------------------------------------------------------

#: length -> (the hem's y, the body's half-width, the hem's half-width)
GOWN_CUTS = {"short": (316, 104, 122), "knee": (338, 98, 116), "full": (358, 90, 106)}


def dressing_gown(
    paint: str, fill: Fill, label: str | None, length: str = "knee", hood: str = "no", belt: str = "yes", fabric: str = ""
) -> list[str]:
    """A dressing gown laid flat, wrapped right over left: wide sleeves with turned cuffs, a shawl
    collar, two patch pockets, a tie belt, and a hood where the record has one."""
    hem, half, foot = GOWN_CUTS.get(_word(length), GOWN_CUTS["knee"])
    defs, web = weave(_word(fabric), fill)
    top = 74 if hood == "yes" else 44
    tie = top + (hem - top) * 0.46
    satin = _word(fabric) == "satin"
    sleeve = f"M{202 - half * 0.72:g},{top + 2} Q{200 - half - 12},{top + 10} {200 - half - 26},{top + 48} L32,{top + 168} Q52,{top + 188} 92,{top + 190} L{204 - half},{top + 96} Z"
    cuff = f"M32,{top + 168} Q52,{top + 188} 92,{top + 190} L98,{top + 166} Q62,{top + 162} 43,{top + 146} Z"
    body = f"M{200 - half * 0.74:g},{top} L{200 + half * 0.74:g},{top} Q{200 + half},{top + 14} {200 + half},{top + 70} Q{200 + half - 4},{tie:g} {200 + half + 2},{tie + 30:g} L{200 + foot},{hem - 6} Q200,{hem + 8} {200 - foot},{hem - 6} L{198 - half},{tie + 30:g} Q{204 - half},{tie:g} {200 - half},{top + 70} Q{200 - half},{top + 14} {200 - half * 0.74:g},{top} Z"
    v = tie - 8
    out = [_light(_LIGHT, 0.44 if satin else 0.32, 0.34 if satin else 0.28), *defs, _shadow(200, hem + 4, 130)]
    for d, c in ((sleeve, cuff), (_mirror(sleeve), _mirror(cuff))):
        out.append(_g("sleeve", [*cloth(d, paint, web), *cloth(c, paint, web, width=2.2), _dim(c, 0.06)]))
    out += [
        _dim(f"M{200 - half - 26},{top + 48} L{200 - half - 34},{top + 150} L{206 - half},{top + 98} Z", 0.08),
        _highlight(f"M{196 - half - 14},{top + 46} L58,{top + 136} M{200 + half + 16},{top + 52} L330,{top + 130}", 6, 0.34),
    ]
    if hood == "yes":
        shell = f"M128,{top + 6} Q118,34 200,32 Q282,34 272,{top + 6} Q262,{top + 40} 200,{top + 56} Q138,{top + 40} 128,{top + 6} Z"
        lining = f"M146,{top + 4} Q142,50 200,48 Q258,50 254,{top + 4} Q240,{top + 34} 200,{top + 42} Q160,{top + 34} 146,{top + 4} Z"
    out += [
        *cloth(body, paint, web),
        *_folds(200 - half, 200 + half, tie + 26, hem),
        # the front edge of the wrap, from the belt to the hem
        _dim(f"M178,{tie:g} L166,{hem + 1} L186,{hem + 2} L196,{tie:g} Z", 0.12),
        _line(f"M178,{tie:g} L166,{hem + 1}", 2.4),
        *edge(f"M179,{tie:g} L167,{hem}", fill),
        # the back of the neck, inside the collar
        _path(f"M{200 - half * 0.42:g},{top} L{200 + half * 0.42:g},{top} L186,{v:g} L180,{v:g} Z", inside(fill), 2.0),
        *([] if hood == "yes" else care_label(200, top + 6)),
    ]
    collar = f"M{200 - half * 0.42:g},{top - 6} Q{200 - half * 0.76:g},{top} {200 - half * 0.72:g},{top + 26} Q{200 - half * 0.5:g},{(top + v) / 2 + 10:g} 180,{v + 10:g} L198,{v - 10:g} Q{200 - half * 0.16:g},{(top + v) / 2:g} {200 - half * 0.42:g},{top - 6} Z"
    over = f"M{200 + half * 0.42:g},{top - 6} Q{200 + half * 0.76:g},{top} {200 + half * 0.72:g},{top + 26} Q{200 + half * 0.5:g},{(top + v) / 2 + 14:g} 196,{v + 10:g} L172,{v + 10:g} Q{200 + half * 0.1:g},{(top + v) / 2:g} {200 + half * 0.42:g},{top - 6} Z"
    if hood == "yes":
        out.append(_g("hood", [*cloth(shell, paint, web), _path(lining, inside(fill), 2.0), _dim(lining, 0.1), *care_label(200, top - 6), *edge(shell, fill)]))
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
