"""Sewing and knitting for the retail drawing kit (gen#1118): thread, yarn and fabric.

=============  ==============================================  ===============================
shape          draws                                           params
=============  ==============================================  ===============================
sewing_thread  a spool between two flanges, or a cone from      spool_length (meters), style
               1000 m up: the thread wound on it in the         (all purpose, quilting,
               thread's color, its windings spaced by the       topstitch, embroidery),
               style, a sheen by the material and a loose end   material (polyester, cotton,
                                                                rayon)
yarn           a ball of yarn wound across itself under a       yarn_weight (4 ply, dk, aran,
               paper ball band: the strand's thickness by the   chunky), material (merino wool,
               weight, a fuzzy halo for a wool and a sheen for  cotton, acrylic, alpaca)
               an acrylic
fabric         three folded layers of a fabric, stacked, the    style (poplin, canvas, jersey,
               weave on each face by the style and a slub or a  crepe), material (cotton, linen,
               sheen by the material                            polyester, viscose)
=============  ==============================================  ===============================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a thread's style or a yarn's weight draws what it states (gen#512). A spool's
length has a unit, so the scaled build never changes it, and the figure it draws stays true.
"""

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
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
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_goods import _circle, _crescent
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect
from synthetic_ecommerce_data.domains.retail.sewing_light import LIGHT, threads, wash

#: The pale plastic of a spool's flanges and a cone's base.
FLANGE = "#efe9dc"
#: The gap between two windings of a thread, by its style: a topstitch thread is the thickest.
THREAD_GAP = {"all purpose": 8, "quilting": 10, "topstitch": 14, "embroidery": 6}
#: The sheen a thread's fiber gives its windings: a rayon shines, a cotton is matte.
SHEEN = {"rayon": 0.7, "polyester": 0.45, "cotton": 0.0, "acrylic": 0.45, "viscose": 0.5}
#: A yarn's strand width and the gap between its wraps, by its weight.
STRAND = {"4 ply": (1.4, 9), "dk": (2.4, 13), "aran": (3.4, 17), "chunky": (5.2, 24)}
#: The length of the fuzz a wool shows round its ball; a cotton and an acrylic show none.
FUZZ = {"merino wool": 6, "alpaca": 11}


def _spool_height(meters: int) -> float:
    """The wound height of a spool: a 100 m spool is short, a 500 m one tall."""
    return 224 + 70 * min(meters, 500) / 500


def sewing_thread(
    paint: str,
    fill: Fill,
    label: str | None,
    spool_length: str = "500",
    style: str = "all purpose",
    material: str = "polyester",
) -> list[str]:
    """A spool of sewing thread between its flanges (a cone from 1000 m), drawn large on a ground
    shadow: the thread wound in its color, lit down its left and shaded down its right, the
    windings spaced by ``style``, a sheen by ``material`` and a loose end."""
    meters = int(float(spool_length))
    gap = THREAD_GAP.get(style, 8)
    wind = _shade(fill.base, 0.28)
    out: list[str] = [ground_shadow.ellipse(204, 350, 150, 8)]
    if meters >= 1000:
        top, bottom = 62, 318
        out += [
            _path(f"M64,{bottom} L336,{bottom} L284,{top} L116,{top} Z", paint),
            _dim(f"M240,{top} L284,{top} L336,{bottom} L254,{bottom} Z", 0.22),
            _lit(f"M124,{top + 4} L148,{top + 4} L114,{bottom - 4} L82,{bottom - 4} Z", 0.3),
            _rect(48, bottom - 4, 304, 32, FLANGE, 6),
            _dim(f"M300,{bottom} L348,{bottom} L348,{bottom + 24} L300,{bottom + 24} Z", 0.14),
            _rect(176, top - 26, 48, 30, FLANGE, 4),
        ]
        for y in range(top + gap, bottom - 4, gap):
            half = 84 + 52 * (y - top) / (bottom - top)
            out.append(_line(f"M{200 - half:.1f},{y} L{200 + half:.1f},{y}", 1.0, stroke=wind))
        shine_x0, shine_y = 150, (top + 20, bottom - 20)
        end = f"M318,{bottom - 60} C346,{bottom - 40} 342,{bottom + 6} 364,{bottom + 14}"
    else:
        height = _spool_height(meters)
        bottom = 322
        top = bottom - height
        out += [
            _rect(82, top, 236, height, paint, 3),
            _dim(f"M238,{top:.1f} L318,{top:.1f} L318,{bottom:.1f} L238,{bottom:.1f} Z", 0.22),
            _lit(f"M90,{top:.1f} L130,{top:.1f} L130,{bottom:.1f} L90,{bottom:.1f} Z", 0.3),
            _rect(62, top - 24, 276, 26, FLANGE, 8),
            _rect(62, bottom - 2, 276, 26, FLANGE, 8),
            _dim(f"M300,{bottom:.1f} L336,{bottom:.1f} L336,{bottom + 22:.1f} "
                 f"L300,{bottom + 22:.1f} Z", 0.14),
            _ell(200, top - 11, 20, 6, "#5a5a60", LW_DETAIL),
        ]  # fmt: skip
        for y in range(int(top + gap), int(bottom - 2), gap):
            out.append(_line(f"M84,{y} L316,{y}", 1.0, stroke=wind))
        shine_x0, shine_y = 108, (top + 12, bottom - 12)
        end = f"M318,{bottom - 40:.1f} C346,{bottom - 20:.1f} 340,{bottom + 10:.1f} 366,{bottom + 16:.1f}"  # noqa: E501
    out.append(_line(end, 2.4, stroke=fill.base))
    sheen = SHEEN.get(material, 0.0)
    if sheen:
        out.append(
            _highlight(f"M{shine_x0},{shine_y[0]:.1f} L{shine_x0},{shine_y[1]:.1f}", 8, sheen)
        )
    return _label(out, label)


def _chord(r: float, d: float, angle: float, cx: float, cy: float, bow: float) -> str:
    """One wrap of a ball's yarn: the chord ``d`` from the center at ``angle``, bowed outward."""
    ux, uy = math.cos(angle), math.sin(angle)
    nx, ny = -uy, ux
    half = math.sqrt(max(r * r - d * d, 0.0))
    x0, y0 = cx + nx * d - ux * half, cy + ny * d - uy * half
    x1, y1 = cx + nx * d + ux * half, cy + ny * d + uy * half
    qx, qy = cx + nx * d * bow, cy + ny * d * bow
    return f"M{x0:.1f},{y0:.1f} Q{qx:.1f},{qy:.1f} {x1:.1f},{y1:.1f}"


def yarn(
    paint: str,
    fill: Fill,
    label: str | None,
    yarn_weight: str = "dk",
    material: str = "merino wool",
) -> list[str]:
    """A ball of yarn: the ball in the yarn's color, wound across itself in two directions with a
    strand as thick as ``yarn_weight``, a paper ball band round its middle, a fuzzy halo for a
    wool, a sheen for an acrylic and a loose end trailing off, drawn large on a ground shadow and
    shaded on its lower right."""
    cx, cy, r = 196, 192, 154
    width, gap = STRAND.get(yarn_weight, STRAND["dk"])
    wrap = _shade(fill.base, 0.3)
    out: list[str] = [ground_shadow.ellipse(cx + 8, 352, 140, 8)]
    fuzz = FUZZ.get(material, 0)
    for i in range(48 if fuzz else 0):
        a = 2 * math.pi * i / 48
        x0, y0 = cx + r * math.cos(a), cy + r * math.sin(a)
        x1, y1 = cx + (r + fuzz) * math.cos(a + 0.05), cy + (r + fuzz) * math.sin(a + 0.05)
        out.append(_line(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}", 1.2, stroke=wrap))
    out.append(_ell(cx, cy, r, r, paint))
    d = -r + gap
    while d < r - 4:
        out.append(_line(_chord(r - 3, d, -0.5, cx, cy, 1.12), width, stroke=wrap))
        d += gap
    d = -r * 0.55
    while d < r * 0.2:
        out.append(_line(_chord(r - 3, d, 0.9, cx, cy, 1.1), width, stroke=wrap))
        d += gap
    out.append(_dim(_crescent(cx, cy, r), 0.2))
    out.append(_lit(_circle(cx - 0.42 * r, cy - 0.42 * r, 0.3 * r), 0.25))
    out.append(_rect(cx - 60, cy - r + 22, 120, 2 * r - 44, PAPER, 10, LW_DETAIL))
    out.append(
        _dim(
            f"M{cx + 36},{cy - r + 26} L{cx + 58},{cy - r + 26} L{cx + 58},{cy + r - 26} "
            f"L{cx + 36},{cy + r - 26} Z",
            0.1,
        )
    )
    out.append(_rect(cx - 42, cy - 34, 84, 68, _shade(fill.base, 0.05), 6, LW_DETAIL))
    out.append(_line(f"M{cx + 104},{cy + 108} C{cx + 140},{cy + 128} {cx + 140},{cy + 150} {cx + 168},{cy + 156}",  # noqa: E501
                     width + 0.6, stroke=fill.base))  # fmt: skip
    if material == "acrylic":
        out.append(
            _highlight(f"M{cx - 96},{cy - 40} Q{cx - 90},{cy - 96} {cx - 40},{cy - 108}", 9, 0.5)
        )
    return _label(out, label)


def _weave(style: str, x0: float, y0: float, x1: float, y1: float, fill: Fill) -> list[str]:
    """The cloth of one folded layer's face, in the box ``(x0, y0)`` to ``(x1, y1)``, each thread
    a dark line with its lit side beside it: a canvas's coarse grid, a jersey's columns of knit
    loops, a crepe's crinkle, or the close, fine threads of a poplin and any other style."""
    w, h = x1 - x0, y1 - y0
    dark, light, width = [], [], 1.0
    if style == "jersey":
        rows = int(h // 8)
        for x in range(int(x0), int(x1) - 9, 10):
            dark.append(f"M{x},{y0:g}" + " l5,5 l5,-5 m-10,8" * rows)
            light.append(f"M{x},{y0 + 2:g}" + " l5,5 m-5,3" * rows)
    elif style == "crepe":
        for k, y in enumerate(range(int(y0) + 4, int(y1) - 2, 7)):
            waves = " q5,-5 10,0 q5,4 10,0" * int((w - 10) // 20)
            dark.append(f"M{x0 + (k * 7) % 11:g},{y}{waves}")
            light.append(f"M{x0 + (k * 7) % 11:g},{y + 2}{waves}")
    else:
        step, width = (8, 1.5) if style == "canvas" else (4, 0.6)
        for x in range(int(x0) + step, int(x1), step):
            dark.append(f"M{x},{y0:g} v{h:g}")
            light.append(f"M{x + width:g},{y0:g} v{h:g}")
        for y in range(int(y0) + step, int(y1), step):
            dark.append(f"M{x0:g},{y} h{w:g}")
            light.append(f"M{x0:g},{y + width:g} h{w:g}")
    return [
        threads(" ".join(dark), _shade(fill.base, 0.32), width, 0.6),
        threads(" ".join(light), _tint(fill.base, 0.4), width, 0.5),
    ]


#: Where the three folded layers lie, bottom first: each one's top edge, left and right.
LAYERS = ((250, 60, 322), (170, 66, 330), (90, 58, 326))


def _cloth_layer(y: float, x0: float, x1: float) -> str:
    """The outline of one folded layer: cut straight at the left, round where it folds, its long
    edges sagging a little."""
    return (
        f"M{x0},{y + 4} C{x0 + 80},{y} {x1 - 90},{y + 6} {x1 - 6},{y + 2} "
        f"C{x1 + 24},{y + 2} {x1 + 24},{y + 80} {x1 - 6},{y + 80} "
        f"C{x1 - 90},{y + 84} {x0 + 80},{y + 78} {x0},{y + 82} "
        f"L{x0 + 2},{y + 45} L{x0 - 2},{y + 41} Z"
    )


def _plies(y: float, x0: float, x1: float) -> list[str]:
    """The two plies a layer is folded into, upper and lower, as they meet along its front."""
    meet = f"C{x1 - 90},{y + 45} {x0 + 80},{y + 39} {x0 - 2},{y + 42}"
    return [
        f"M{x0},{y + 4} C{x0 + 80},{y} {x1 - 90},{y + 6} {x1 - 6},{y + 2} "
        f"Q{x1 + 14},{y + 8} {x1 + 16},{y + 41} L{x1 - 8},{y + 41} {meet} Z",
        f"M{x0 + 2},{y + 42} C{x0 + 80},{y + 39} {x1 - 90},{y + 45} {x1 - 8},{y + 41} "
        f"L{x1 + 16},{y + 41} Q{x1 + 14},{y + 76} {x1 - 6},{y + 80} "
        f"C{x1 - 90},{y + 84} {x0 + 80},{y + 78} {x0},{y + 82} Z",
    ]


def fabric(
    paint: str, fill: Fill, label: str | None, style: str = "poplin", material: str = "cotton"
) -> list[str]:
    """Three folded layers of a fabric, stacked, each two plies that turn at the right: in the
    fabric's color, its weave thread by thread (a canvas a coarse grid, a jersey a knit, a crepe a
    crinkle, a poplin fine and close), each ply lit along its length and each layer shading the
    one under it. A linen shows its slubs, and a polyester or a viscose shines."""
    out = [LIGHT, ground_shadow.ellipse(200, 333, 146, 9)]
    for i, (y, x0, x1) in enumerate(LAYERS):
        d = _cloth_layer(y, x0, x1)
        out.append(_path(d, paint))
        out += _weave(style, x0 + 3, y + 7, x1 + 3, y + 77, fill)
        if material == "linen":
            slubs = " ".join(f"M{x},{y + 16 + (x * 7) % 50} l14,0" for x in range(x0 + 14, x1, 34))
            out.append(threads(slubs, _shade(fill.base, 0.35), 2.2, 0.8))
        out += [wash(ply, "roll") for ply in _plies(y, x0, x1)] + [wash(d, "fold")]
        meet = f"M{x0 - 1},{y + 42} C{x0 + 80},{y + 39} {x1 - 90},{y + 45} {x1 - 8},{y + 41}"
        out.append(threads(meet, _shade(fill.base, 0.55), 2, 0.85))
        if material in ("polyester", "viscose"):
            for top in (y + 13, y + 52):
                gleam = f"M{x0 + 18},{top} Q{x0 + 100},{top - 3} {x1 - 40},{top + 2}"
                out.append(_highlight(gleam, 5, 0.42))
        if i < 2:  # the layer above presses on this one
            out.append(threads(f"M{x0 + 8},{y + 6} L{x1 - 4},{y + 6}", "#000000", 8, 0.16))
    return _label(out, label)


SHAPES = {"sewing_thread": sewing_thread, "yarn": yarn, "fabric": fabric}
register(SHAPES)
