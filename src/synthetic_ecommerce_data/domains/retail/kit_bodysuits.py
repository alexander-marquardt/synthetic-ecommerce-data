"""The bodysuit of :mod:`kit_more`, laid flat as its own garment (gen#1192).

It belongs to one range with the swimsuits of :mod:`kit_textured_swimwear` and is drawn with their
cloth: one light from the upper left, a weave, a lining seen in the neck and past the legs, and a
fine light line along the edges of a dark one. What the record states is drawn: a boat or a square
neck, its sleeves, its popper fastening, its fabric, and a colored hem, which is the binding of its
legs and its gusset (``part-hem``). Its body keeps its true proportions, so a sleeveless or a
short-sleeved one has a named floor under 50% (``tests/test_bed_watch_fill_1192.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import INK, Fill, _highlight, _line, _mirror, _path
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _light
from synthetic_ecommerce_data.domains.retail.kit_textured_swimwear import (
    _LIGHT,
    _care_label,
    _cloth,
    _dark_cloth,
    _edge,
    _fold,
    _lining,
    _seam,
    _stitched,
)
from synthetic_ecommerce_data.domains.retail.kit_underwear import _g

#: fabric -> (tile width, tile height, the lines of one tile, their width, their opacity)
WEAVES = {
    "ribbed": (7, 8, "M1.5,0 L1.5,8 M4,0 L4,8", 1.1, 0.34),
    "cotton": (5, 7, "M0.5,0 L2.5,3.5 L0.5,7 M3,0 L5,3.5 L3,7", 0.7, 0.2),
    "modal": (4, 9, "M1,0 L1,9", 0.6, 0.16),
    "corset": (6, 6, "M0,6 L6,0", 0.7, 0.24),
    "cami": (5, 5, "M0,5 L5,0", 0.5, 0.16),
    "leather": (22, 18, "M2,5 Q7,2 11,6 T20,5 M5,14 Q9,11 14,15", 0.8, 0.2),
    "suede": (9, 8, "M1,1 L2.5,3 M5,5 L6.5,7 M6,1 L7,2.5 M2,6 L3,7.5", 1.0, 0.4),
    "cashmere": (10, 8, "M0,1 L5,6 L10,1", 1.5, 0.3),
}  # fmt: skip
NECKS = {
    # the front edge from the neck point to the middle, and the far edge of the lined back
    "boat": ("M132,52 Q160,72 200,73", "M132,52 Q166,58 200,58"),
    "square": ("M150,44 L154,104 Q176,108 200,108", "M150,44 Q160,74 200,74"),
    "cami": ("M150,78 Q174,104 200,112", "M150,84 Q174,92 200,92"),
}
#: The side of the body from the underarm to the top of the leg, and the leg opening's curve.
_SIDE = "C98,162 120,184 118,210 C116,232 106,244 101,262"
_LEG = "Q148,286 172,350"
_LEG_BACK = "Q126,318 172,350"
_SLEEVES = {
    # (the sleeve's outline from the shoulder point, its cuff seam, its light)
    "short": ("M104,58 Q80,65 68,92 L38,152 Q64,172 100,172 L106,128 Z", "M43,142 Q68,161 101,161", "M86,80 Q72,106 62,134"),
    "three_quarter": ("M104,58 Q82,66 74,96 L36,226 Q52,240 78,240 L107,130 Z", "M39,216 Q56,229 81,229", "M88,82 Q70,140 54,206"),
    "long": ("M104,58 Q82,66 74,98 L30,292 Q44,304 68,302 L108,130 Z", "M33,278 Q48,290 72,289", "M88,82 Q66,170 48,266"),
}


def _weave(fabric: str, fill: Fill) -> tuple[str, str]:
    """(the pattern to define, the paint that lays it) for ``fabric``."""
    w, h, d, width, opacity = WEAVES[fabric]
    return (
        f'<pattern id="bodysuit-{fabric}" width="{w}" height="{h}" patternUnits="userSpaceOnUse"><path d="{d}" fill="none" '
        f'stroke="{_seam(fill)}" stroke-width="{width}" stroke-opacity="{opacity}"/></pattern>',
        f"url(#bodysuit-{fabric})",
    )


def _up(d: str) -> str:
    """The right-hand half of an outline whose left-hand one is ``d``, walked back to its start."""
    steps: list[list[str]] = []
    for word in d.split():
        if word[0].isalpha():
            steps.append([word[0], word[1:]])
        else:
            steps[-1].append(word)
    ends = [s[-1] for s in steps]
    back = [s[0] + " ".join([*reversed(s[1:-1]), ends[i - 1]]) for i, s in enumerate(steps) if i]
    return _mirror(f"L{ends[-1]} " + " ".join(reversed(back)))


def _whole(half: str) -> str:
    """A closed outline from its left-hand half, drawn from the middle to the middle."""
    return f"{half} {_up(half)} Z"


def _outline(neck: str, sleeveless: bool, leg: str, cami: bool, which: int) -> str:
    """The left half of the front (``which`` 0) or of the lined back (1), from the middle of the
    neck to the gusset."""
    edge = NECKS[neck][which]
    start, rest = edge.split(" ", 1)
    words = rest.split()
    # walk the neck from the middle out to the shoulder
    points = [start[1:], *(w.lstrip("QL") for w in words)]
    if len(points) == 3:
        inward = f"M{points[2]} Q{points[1]} {points[0]}"
    else:
        inward = f"M{points[3]} Q{points[2]} {points[1]} L{points[0]}"
    if cami:
        arm = "Q128,112 106,128"
    elif sleeveless:
        arm = ("L112,56" if neck == "boat" else "L122,46") + " Q124,104 106,128"
    else:
        arm = "L104,58 L106,128"
    return f"{inward} {arm} {_SIDE} {leg} L200,350"


def _sleeve(kind: str, fill: Fill, paint: str, web: str, flip: bool) -> str:
    """A set-in sleeve lying beside the body, with its cuff."""
    d, cuff, light = _SLEEVES[kind]
    turn = _mirror if flip else (lambda p: p)
    return _g("sleeve", [
        *_cloth(turn(d), paint, web),
        _stitched(turn(cuff), fill, 1.5),
        *([_highlight(light, 6, 0.3)] if not flip else [_dim(turn(d), 0.06)]),
        *_edge(turn(d), fill),
    ])  # fmt: skip


def _details(fabric: str, fill: Fill) -> list[str]:
    """What a fabric or a style adds: a corset's boning and lacing, a cami's lace, the shine of a
    leather look, the nap of a suede one."""
    seam = _seam(fill)
    if fabric == "corset":
        bones = ["M128,116 Q134,206 122,272", "M158,96 Q164,206 154,296"]
        lace = " ".join(f"M190,{y} L210,{y + 13} M210,{y} L190,{y + 13}" for y in range(122, 250, 16))
        eyes = "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#d8dade" stroke="{INK}" stroke-width="1"/>' for y in range(122, 264, 16) for x in (189, 211))
        return [_g("boning", [p for d in bones for one in (d, _mirror(d)) for p in (_line(one, 4.5, ' stroke-opacity=".35"', seam), _stitched(one, fill, 1.3))]),
                _path("M186,112 L214,112 L214,266 L186,266 Z", _lining(fill), 1.6), _g("lacing", [_line(lace, 3.4), _line(lace, 1.8, "", "#f4f1ea"), eyes])]  # fmt: skip
    if fabric == "cami":
        scallops = "M150,80 " + " ".join(f"q3,9 {8.2},{s}" for s in (9, 8, 6, 5, 3, 2))
        return [_g("lace", [_line(one, 2.2, "", seam) for one in (scallops, _mirror_rel(scallops))]), _line("M112,140 Q156,164 200,164 Q244,164 288,140", 1.5, ' stroke-opacity=".7"', seam)]
    if fabric == "leather":
        shine = "M126,140 Q120,180 132,206 Q126,232 124,252 Q138,232 142,206 Q134,176 142,138 Z"
        return [_g("shine", [_lit(shine, 0.3), _lit("M232,110 Q262,130 262,168 Q246,140 226,128 Z", 0.22)]), _line("M164,112 Q156,206 160,300 M236,112 Q244,206 240,300", 1.8, "", seam)]
    if fabric == "suede":
        return [_g("nap", [_lit("M130,130 Q170,150 150,200 Q128,180 130,130 Z", 0.1), _dim("M190,180 Q240,190 250,250 Q206,240 190,180 Z", 0.07)]), _stitched("M112,150 Q156,172 200,172 Q244,172 288,150", fill, 1.5)]
    return []


def _mirror_rel(d: str) -> str:
    """:func:`kit._mirror` for a path of one absolute start and relative curves."""
    start, rest = d.split(" ", 1)
    x, y = start[1:].split(",")
    words = []
    for word in rest.split():
        cmd = word[0] if word[0].isalpha() else ""
        dx, dy = word[len(cmd) :].split(",")
        words.append(f"{cmd}{-float(dx):g},{dy}")
    return f"M{400 - float(x):g},{y} {' '.join(words)}"


def bodysuit(paint: str, fill: Fill, neckline: str, sleeve: str, fabric: str) -> list[str]:
    """A bodysuit laid flat: its front over the lined back, its sleeves, its bound legs and the
    poppers of its gusset."""
    cami = fabric == "cami"
    neck = "cami" if cami else neckline if neckline in NECKS else "boat"
    sleeveless = sleeve not in _SLEEVES
    pattern, web = _weave(fabric, fill)
    front = _whole(_outline(neck, sleeveless, _LEG, cami, 0))
    back = _whole(_outline(neck, sleeveless, _LEG_BACK, cami, 1))
    out = [_light(_LIGHT), pattern, _shadow(200, 354, 92)]
    if cami:
        for x in (150, 250):
            out += [*_cloth(f"M{x - 4},30 L{x + 4},30 L{x + 4},96 L{x - 4},96 Z", paint, width=1.8), f'<rect x="{x - 7}" y="50" width="14" height="8" rx="2" fill="#c9ced4" stroke="{INK}" stroke-width="1.3"/>']
    out += [_path(back, _lining(fill), 2.2), *_care_label(200, {"boat": 57, "square": 78, "cami": 94}[neck])]
    if not sleeveless:
        out += [_sleeve(sleeve, fill, paint, web, False), _sleeve(sleeve, fill, paint, web, True)]
    side = f"M106,128 {_SIDE}"
    neck_edge = NECKS[neck][0]
    out += [
        *_cloth(front, paint, web),
        _dim("M294,128 C302,162 280,184 282,210 C284,232 294,244 299,262 Q276,268 262,284 Q266,230 262,200 Q272,160 268,120 Z", 0.09),
        _fold(116, 196, 176, 212, 0, 10), _fold(282, 210, 224, 232, 0, 9), _fold(112, 138, 150, 160, 0, 8),
        _highlight("M116,138 C110,166 130,186 128,210 Q126,230 115,250", 6, 0.34),
        *_edge(side, fill), *_edge(_mirror(side), fill),
        *_details(fabric, fill),
    ]  # fmt: skip
    if not cami:
        below = {"boat": "M130,61 Q160,81 200,82 Q240,81 270,61", "square": "M141,46 L145,113 Q172,117 200,117 Q228,117 255,113 L259,46"}[neck]
        out += [_line(below, 1.5, ' stroke-opacity=".8"', _seam(fill)), *_edge(neck_edge, fill), *_edge(_mirror(neck_edge), fill)]
    # the hem: a binding round each leg opening and over the gusset, with its poppers
    bind = "M101,262 Q148,286 172,350 L200,350 L200,334 L183,334 Q158,276 104,250 Z"
    hem = f"{bind} {_mirror(bind)}"
    gusset = "M183,334 L217,334 L228,350 L172,350 Z"
    out += [
        _path(hem, paint, 1.8, ' class="part-hem"'),
        _path(gusset, paint, 1.8, ' class="part-hem"'),
        f'<path d="{hem}" fill="url(#{_LIGHT})" class="part-hem-over"/>',
        _stitched("M103,255 Q154,280 179,346", fill, 1.3, "hem"), _stitched(_mirror("M103,255 Q154,280 179,346"), fill, 1.3, "hem"),
        *(f'<circle cx="{x}" cy="343" r="3.2" fill="#d8dade" stroke="{INK}" stroke-width="1.1" class="part-hem-over"/>' for x in (187, 200, 213)),
    ]  # fmt: skip
    if _dark_cloth(fill):
        out.append(_highlight("M101,262 Q148,286 172,350 M299,262 Q252,286 228,350", 1.3, 0.5, ' class="part-hem-over"'))
    return out
