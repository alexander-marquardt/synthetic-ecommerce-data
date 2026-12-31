"""The textured drawings of bras (gen#1200).

A bra is drawn alone, laid flat and seen from the front: two cups on a cradle and an elastic
underband, the back with its hooks and eyes seen between the straps, and the straps with their
sliders. Every bra used to be one picture. :mod:`underwear_looks` reads its kind, its cloth and its
wiring from the record, and :data:`KINDS` says what each kind changes: the cut of the cups, how deep
the band is, where the straps run, and what closes it.

Outlines are in the kit's ink, so a house style draws them in its brand's color and hand. The
straps, the band, the cups and the bow are marked ``part-<part>``, so :mod:`details` colors the part
a title names under its own light and stitching.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from typing import NamedTuple

from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _mirror,
    _path,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_textured import _light
from synthetic_ecommerce_data.domains.retail.kit_textured_underwear import (
    _LIGHT,
    along,
    bow,
    care_label,
    cloth,
    edge,
    inside,
    scallops,
    seam,
    stitched,
    weave,
)

#: The metal of a slider, a hook or a clip.
METAL = "#d8dade"
Point = tuple[float, float]


class Kind(NamedTuple):
    """How one kind of bra is cut. The left cup's top edge runs from its inner point at the gore up
    to its apex, where the strap starts, and down to its side: ``gore`` is that inner point's y,
    ``apex`` the strap's point, ``neck`` the pull of the edge between them."""

    gore: float
    apex: Point
    neck: Point
    band: float = 326  #: the y of the underband's top
    straps: str = "straight"
    wide: float = 15
    extras: tuple[str, ...] = ()


KINDS = {
    "t_shirt": Kind(196, (116, 112), (176, 142)),
    "full_cup": Kind(164, (120, 100), (176, 116), wide=20),
    "full_support": Kind(160, (118, 96), (174, 108), wide=30, extras=("side panel",)),
    "comfort": Kind(156, (118, 96), (170, 110), band=316, wide=30, extras=("pocket",)),
    "balcony": Kind(188, (84, 118), (140, 158), wide=13),
    "plunge": Kind(248, (112, 106), (172, 156), wide=15),
    "triangle": Kind(236, (128, 92), (172, 160), wide=9, extras=("soft",)),
    "bralette": Kind(222, (122, 100), (168, 150), band=310, wide=9, extras=("soft",)),
    "sleep": Kind(184, (118, 98), (172, 130), band=316, wide=22, extras=("soft",)),
    "longline": Kind(190, (108, 98), (160, 134), band=286, extras=("bones",)),
    "strapless": Kind(150, (108, 84), (162, 98), band=306, straps="none", extras=("grip",)),
    "bandeau": Kind(110, (112, 84), (150, 92), band=306, straps="none", extras=("soft", "gather")),
    "halterneck": Kind(222, (120, 118), (170, 158), straps="halter", wide=13),
    "racerback": Kind(204, (118, 112), (174, 144), straps="racer", wide=17),
    "cross_back": Kind(200, (118, 114), (174, 144), straps="cross", wide=13),
    "multiway": Kind(200, (112, 114), (170, 146), wide=12, extras=("loops",)),
    "low_back": Kind(214, (114, 112), (172, 150), straps="low", wide=12),
    "strappy": Kind(222, (118, 110), (172, 150), wide=11, extras=("cage",)),
    "nursing": Kind(178, (118, 106), (174, 126), wide=20, extras=("clip",)),
    "front_fastening": Kind(214, (114, 108), (174, 146), wide=17, extras=("clasp",)),
}  # fmt: skip
#: The cups' foot, where the wire or the seam lies, and their widest side.
FOOT, SIDE = 330.0, 30.0


def _cup(kind: Kind) -> tuple[str, str]:
    """(the left cup, its top edge) as paths, from the gore round to the gore again."""
    (ax, ay), (nx, ny) = kind.apex, kind.neck
    foot = min(FOOT, kind.band + 6)
    flat = 34 if kind.straps == "none" else 9  # a strapless cup is cut straight across
    top = f"M192,{kind.gore:g} Q{nx:g},{ny:g} {ax + flat:g},{ay:g} L{ax - flat:g},{ay:g} Q{(ax + SIDE) / 2 - 8:g},{ay + 34:g} {SIDE:g},{ay + 78:g}"
    side = (ay + 78 + foot) / 2
    cup = f"{top} Q{SIDE:g},{side + 34:g} {SIDE + 34:g},{foot - 14:g} Q{SIDE + 84:g},{foot + 12:g} {SIDE + 124:g},{foot - 10:g} Q190,{foot - 36:g} 192,{kind.gore:g} Z"
    return cup, top


def _back(kind: Kind, fill: Fill) -> list[str]:
    """The back of the band, seen inside out between the straps, with its hooks and eyes."""
    y = kind.apex[1] + 56
    d = f"M{SIDE + 4:g},{y + 24:g} Q110,{y - 12:g} 200,{y - 14:g} Q290,{y - 12:g} {396 - SIDE:g},{y + 24:g} L{396 - SIDE:g},{kind.band - 10:g} L{SIDE + 4:g},{kind.band - 10:g} Z"
    out = [_path(d, inside(fill), 2.2), stitched(f"M{SIDE + 16:g},{y + 25:g} Q110,{y - 4:g} 200,{y - 6:g} Q290,{y - 4:g} {384 - SIDE:g},{y + 25:g}", fill, 1.0)]
    if "clasp" in kind.extras or kind.straps == "none" and "soft" in kind.extras:
        return out
    tab = f"M184,{y - 13:g} L216,{y - 13:g} L216,{y + 46:g} L184,{y + 46:g} Z"
    eyes = " ".join(f"M{x},{y + v:g} l7,0" for x in (190, 203) for v in (0, 15, 30))
    return [*out, _path(tab, _tint(fill.base, 0.1), 1.5), _line(eyes, 2.6, "", METAL)]


def _strap(points: tuple[Point, Point], wide: float, paint: str, fill: Fill, slide: float = 0.42) -> list[str]:
    """One strap from its top to the cup's apex, with its slider."""
    (x0, y0), (x1, y1) = points
    run = max(1.0, ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)
    nx, ny = (y1 - y0) / run * wide / 2, -(x1 - x0) / run * wide / 2
    d = f"M{x0 - nx:.1f},{y0 - ny:.1f} L{x0 + nx:.1f},{y0 + ny:.1f} L{x1 + nx:.1f},{y1 + ny:.1f} L{x1 - nx:.1f},{y1 - ny:.1f} Z"
    out = [*cloth(d, paint, part="straps", width=2.0), *edge(f"M{x0 - nx:.1f},{y0 - ny:.1f} L{x1 - nx:.1f},{y1 - ny:.1f}", fill, 1.0)]
    if slide:
        x, y = x0 + (x1 - x0) * slide, y0 + (y1 - y0) * slide
        tx, ty, gx, gy = (x1 - x0) / run * 5, (y1 - y0) / run * 5, nx * (1 + 6 / wide), ny * (1 + 6 / wide)
        bar = f"M{x - gx - tx:.1f},{y - gy - ty:.1f} L{x + gx - tx:.1f},{y + gy - ty:.1f} L{x + gx + tx:.1f},{y + gy + ty:.1f} L{x - gx + tx:.1f},{y - gy + ty:.1f} Z"
        out.append(_path(bar, METAL, 1.3, ' class="part-straps-over"'))
    return out


def _straps(kind: Kind, paint: str, fill: Fill, web: str) -> list[str]:
    """The straps, up to where they pass over the shoulder and down the back."""
    ax, ay = kind.apex
    out: list[str] = []
    if kind.straps == "none":
        return out
    if kind.straps == "racer":
        yoke = f"M126,34 L274,34 Q262,64 226,86 L222,{ay + 58:g} L178,{ay + 58:g} L174,86 Q138,64 126,34 Z"
        out += [*cloth(yoke, paint, web, "straps", 2.2), stitched("M136,42 Q150,66 182,84 M264,42 Q250,66 218,84", fill, 1.1, "straps")]
    if kind.straps == "low":
        out += [x for s in (-1, 1) for x in _strap(((200 + s * 74, 40), (200 + s * 24, ay + 46)), kind.wide, paint, fill, 0)]
    tops = {"halter": (186.0, 214.0), "cross": (238.0, 162.0), "racer": (138.0, 262.0)}.get(kind.straps, (ax + 14, 386 - ax))
    lows = (ax, 400 - ax)
    for x0, x1 in zip(tops, lows, strict=True):
        out += _strap(((x0, 32), (x1, ay + 3)), kind.wide, paint, fill)
    return out


def _sports(paint: str, fill: Fill, web: str, zipped: bool) -> list[str]:
    """A pull-on sports bra: one piece with a scooped neck, wide straps, a racer back seen in the
    neck, and a deep elastic band; one with a zip front opens down the middle."""
    body = "M96,34 L146,34 Q150,146 200,150 Q250,146 254,34 L304,34 Q302,122 356,168 L364,300 L36,300 L44,168 Q98,122 96,34 Z"
    back = "M140,40 Q160,72 186,82 L184,170 L216,170 L214,82 Q240,72 260,40 L252,34 Q200,58 148,34 Z"
    strap = "M96,34 L146,34 Q146,66 153,92 L93,92 Q97,64 96,34 Z"
    band = "M36,298 Q200,312 364,298 L366,350 Q200,364 34,350 Z"
    cups = "M200,152 L200,304 Q90,312 48,292 Q60,216 104,170 Q134,140 158,132 Q172,148 200,152 Z"
    out = [
        _path("M142,36 L258,36 L252,160 L148,160 Z", inside(fill), 1.8),
        *cloth(back, paint, width=1.8), _dim(back, 0.16),
        *cloth(body, paint, web),
        *(x for d in (strap, _mirror(strap)) for x in cloth(d, paint, web, "straps", 2.2)),
    ]  # fmt: skip
    for d in (cups, _mirror(cups)):
        out += cloth(d, paint, web, "cups", 1.9)
    out += [
        stitched("M54,286 Q66,222 108,178 Q136,150 160,140 M346,286 Q334,222 292,178 Q264,150 240,140", fill, 1.2, "cups"),
        _dim("M356,168 L364,300 L322,304 Q334,230 306,170 Z", 0.1),
        _highlight("M108,46 Q108,112 82,152", 6, 0.32),
        _highlight("M84,214 Q70,244 66,276 M232,184 Q222,220 224,268", 7, 0.26, ' class="part-cups-over"'),
        *edge("M146,34 Q150,146 200,150 Q250,146 254,34 M96,34 Q98,122 44,168 M304,34 Q302,122 356,168", fill),
        *cloth(band, paint, part="band", width=2.6),
        _line("M36,312 Q200,326 364,312 M35,324 Q200,338 365,324 M35,336 Q200,350 365,336", 1.3, ' stroke-opacity=".55" class="part-band-over"', seam(fill)),
        *care_label(200, 56),
    ]
    if zipped:
        teeth = " ".join(f"M196,{y} L204,{y}" for y in range(156, 350, 6))
        out += [
            _path("M190,150 L210,150 L210,354 L190,354 Z", _tint(fill.base, 0.2), 1.5), _line(teeth, 2.4, "", METAL),
            _path("M194,158 L206,158 L204,186 L196,186 Z", METAL, 1.4),
        ]  # fmt: skip
    return out


def bra(
    paint: str, fill: Fill, label: str | None, kind: str = "t_shirt", fabric: str = "smooth", wired: str = "no", zip: str = "no"  # noqa: A002
) -> list[str]:
    """A bra of one of :data:`KINDS`, or a sports bra, in its own cloth, wired or not."""
    defs, web = weave({"cotton": "jersey"}.get(fabric, fabric), fill)
    out = [_light(_LIGHT, 0.46 if fabric == "satin" else 0.34, 0.3), *defs, _shadow(200, 358, 132)]
    named = fill.detail[0] if fill.detail else ""
    if kind == "sports":
        out += _sports(paint, fill, web, zip == "yes")
        return [*out, *bow(200, 166, fill)] if named == "bow" else out
    cut = KINDS[kind]
    if cut.straps == "none" and named == "straps":  # the title gives this one straps
        cut = cut._replace(straps="straight")
    cup, top = _cup(cut)
    foot = min(FOOT, cut.band + 6)
    ax, ay = cut.apex
    wing = f"M{SIDE + 2:g},{ay + 74:g} Q{SIDE - 4:g},{foot - 50:g} 29,{cut.band + 4:g} L60,{cut.band + 4:g} L70,{foot - 60:g} Z"
    cradle = f"M150,{foot - 40:g} L192,{cut.gore + 2:g} L208,{cut.gore + 2:g} L250,{foot - 40:g} L{400 - SIDE:g},{foot - 60:g} L372,{cut.band + 6:g} Q200,{cut.band + 14:g} 28,{cut.band + 6:g} L{SIDE:g},{foot - 60:g} Z"
    band = f"M29,{cut.band:g} Q200,{cut.band + 12:g} 371,{cut.band:g} L372,352 Q200,364 28,352 Z"
    out += [*_back(cut, fill), *_straps(cut, paint, fill, web)]
    for d in (wing, _mirror(wing), cradle):
        out += cloth(d, paint, web, width=2.4)
    out += [_dim(cradle, 0.05), *cloth(band, paint, part="band", width=2.4)]
    deep = 352 - cut.band
    if "bones" in cut.extras:
        rods = " ".join(f"M{x},{cut.band + 12 - abs(x - 200) / 24:.1f} L{x},{356 - abs(x - 200) / 30:.1f}" for x in (62, 108, 154, 246, 292, 338))
        out += [_line(rods, 4.0, ' stroke-opacity=".6" class="part-band-over"', seam(fill))]
    ribs = " ".join(f"M31,{cut.band + deep * f:.1f} Q200,{cut.band + deep * f + 12:.1f} 369,{cut.band + deep * f:.1f}" for f in (0.36, 0.7))
    out.append(_line(ribs, 1.2, ' stroke-opacity=".5" class="part-band-over"', seam(fill)))
    out += _cups(cut, cup, top, paint, fill, web, fabric, wired == "yes")
    if "clasp" in cut.extras:
        y = (cut.gore + foot) / 2 - 6
        out += [
            _path(f"M190,{y - 22:g} L210,{y - 22:g} L212,{y + 22:g} L188,{y + 22:g} Z", METAL, 1.6),
            _line(f"M200,{y - 22:g} L200,{y + 22:g} M192,{y:g} L208,{y:g}", 1.6),
        ]
    elif named == "bow" or fabric == "lace" and kind not in ("bralette", "triangle"):
        out += bow(200, cut.gore + 8, fill, 1.5 if named == "bow" else 1.0)
    return out


def _cups(cut: Kind, cup: str, top: str, paint: str, fill: Fill, web: str, fabric: str, wired: bool) -> list[str]:
    """Both cups, with the wire's casing, their seams, the light on them and their trims."""
    foot = min(FOOT, cut.band + 6)
    (ax, ay), (nx, ny) = cut.apex, cut.neck
    over = ' class="part-cups-over"'
    out = []
    under = f"M{SIDE + 7:g},{ay + 92:g} Q{SIDE + 8:g},{(ay + 78 + foot) / 2 + 30:g} {SIDE + 38:g},{foot - 21:g} Q{SIDE + 84:g},{foot + 3:g} {SIDE + 120:g},{foot - 17:g} Q182,{foot - 44:g} 185,{cut.gore + 14:g}"
    for d in (cup, _mirror(cup)):
        out += cloth(d, paint, web, "cups", 2.8)
    for flip in (False, True):
        side = _mirror if flip else str
        if wired:  # the casing the wire runs in
            out += [_line(side(under), 5.5, ' stroke-opacity=".34"' + over, seam(fill)), stitched(side(under), fill, 1.2, "cups")]
        else:
            out.append(stitched(side(under), fill, 1.2, "cups"))
        shade = f"M{SIDE + 6:g},{ay + 110:g} Q{SIDE + 24:g},{foot - 34:g} {SIDE + 84:g},{foot - 26:g} Q156,{foot - 30:g} 184,{cut.gore + 30:g} Q186,{foot - 40:g} {SIDE + 122:g},{foot - 14:g} Q{SIDE + 84:g},{foot + 6:g} {SIDE + 36:g},{foot - 18:g} Q{SIDE + 6:g},{foot - 50:g} {SIDE + 6:g},{ay + 110:g} Z"
        out.append(_dim(side(shade), 0.1).replace("/>", over + "/>"))
        if "gather" in cut.extras:
            gathers = " ".join(f"M{x},{ay + 60 + abs(x - 112) / 3:.0f} Q{x + 6},{(ay + foot) / 2 + 20:.0f} {x},{foot - 30}" for x in range(60, 180, 18))
            out.append(_line(side(gathers), 1.5, ' stroke-opacity=".6"' + over, seam(fill)))
        elif "soft" in cut.extras:
            dart = f"M{ax:g},{foot - 4:g} Q{ax + 6:g},{foot - 40:g} {ax + 2:g},{foot - 76:g}"
            out.append(_line(side(dart), 1.7, over, seam(fill)))
        elif fabric != "smooth":  # a cut and sewn cup has a seam across it; a molded one has none
            out.append(_line(side(f"M{SIDE + 4:g},{ay + 104:g} Q{ax:g},{(ay + foot) / 2 + 8:g} 188,{cut.gore + 40:g}"), 1.8, over, seam(fill)))
        if "side panel" in cut.extras:
            panel = f"M{ax - 14:g},{ay + 24:g} Q{ax - 34:g},{(ay + foot) / 2:g} {ax - 18:g},{foot - 8:g}"
            out += [_line(side(panel), 1.9, over, seam(fill))]
        if "pocket" in cut.extras:
            slit = f"M{SIDE + 16:g},{ay + 104:g} Q{SIDE + 30:g},{(ay + foot) / 2 + 14:g} {SIDE + 22:g},{foot - 54:g}"
            out += [_line(side(slit), 2.6, over, seam(fill))]
        x = 400 - ax if flip else ax
        if "clip" in cut.extras:
            out += [_path(f"M{x - 13:g},{ay - 10:g} L{x + 13:g},{ay - 10:g} L{x + 13:g},{ay + 14:g} L{x - 13:g},{ay + 14:g} Z", METAL, 1.7, over), _line(f"M{x - 7:g},{ay + 6:g} L{x + 7:g},{ay + 6:g} M{x:g},{ay - 4:g} L{x:g},{ay + 6:g}", 2.0, over)]
        if "loops" in cut.extras:
            out.append(_path(f"M{x - 10:g},{ay - 6:g} L{x + 10:g},{ay - 6:g} L{x + 10:g},{ay + 6:g} L{x - 10:g},{ay + 6:g} Z", METAL, 1.5, over))
        if "cage" in cut.extras:
            low = f"M{ax + 6:g},{ay + 6:g} Q160,{cut.gore - 46:g} 200,{cut.gore - 34:g}"
            high = f"M{ax + 8:g},{ay - 16:g} Q160,{cut.gore - 84:g} 200,{cut.gore - 74:g}"
            out += [x for d in (low, high) for x in (_line(side(d), 8.5), _line(side(d), 5.5, "", _tint(fill.base, 0.16)))]
        # the light on the full of the cup
        out.append(_highlight(f"M{x - 34:g},{ay + 96:g} Q{x - 26:g},{ay + 62:g} {x + 2:g},{ay + 46:g}", 8, 0.42 if fabric == "satin" else 0.3, over))
        if fabric == "lace":
            # a scalloped edge on the neck, run so the scallops hang outward
            run = along((192, cut.gore), (nx, ny), (ax + 9, ay), 8)
            pts = [(400 - a, b) for a, b in run][::-1] if flip else run
            out += scallops(pts, fill, 5)
        else:
            bound = f"M188,{cut.gore + 9:g} Q{nx - 4:g},{ny + 8:g} {ax + 6:g},{ay + 9:g} M{ax - 7:g},{ay + 9:g} Q{(ax + SIDE) / 2 - 2:g},{ay + 42:g} {SIDE + 6:g},{ay + 82:g}"
            out.append(stitched(side(bound), fill, 1.2, "cups"))
        out += edge(side(top), fill)
    if "grip" in cut.extras:  # the silicone strip that holds a strapless bra up
        out.append(_highlight(f"M186,{cut.gore + 12:g} Q{nx - 4:g},{ny + 12:g} {ax + 28:g},{ay + 10:g} L{ax - 28:g},{ay + 10:g} M214,{cut.gore + 12:g} Q{404 - nx:g},{ny + 12:g} {372 - ax:g},{ay + 10:g} L{428 - ax:g},{ay + 10:g}", 4, 0.5))
    return out


register({"bra": bra})
