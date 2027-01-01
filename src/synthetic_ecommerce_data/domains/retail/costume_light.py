"""The light and the materials the costume pictures are drawn with (gen#1550).

:mod:`kit_costumes`' costumes, masks, headbands and mustaches share them. Each light is a wash of
white and black and each material a small tile of white and black marks, so both fall on any SKU
color, a pattern included, and the color stays the one the SKU names. :func:`with_defs` puts the
gradients and tiles a drawing uses in front of it.
"""

# ruff: noqa: E501 -- a tile's path literals read better whole than wrapped.

from __future__ import annotations

import math
import re

from synthetic_ecommerce_data.domains.retail.bag_light import Point, points
from synthetic_ecommerce_data.domains.retail.kit import INK, LW, LW_DETAIL, _path, _shade, _tint

_W, _K = "#ffffff", "#000000"
GOLD_PAINT = "url(#cos-gold)"
STEEL_PAINT = "url(#cos-steel)"


def _stops(*stops: tuple[float, str, float]) -> str:
    return "".join(
        f'<stop offset="{at:g}" stop-color="{color}" stop-opacity="{alpha:g}"/>'
        for at, color, alpha in stops
    )


def _linear(name: str, x2: float, y2: float, *stops: tuple[float, str, float]) -> str:
    return (
        f'<linearGradient id="cos-{name}" x1="0" y1="0" x2="{x2:g}" y2="{y2:g}">'
        f"{_stops(*stops)}</linearGradient>"
    )


def _radial(name: str, cx: float, cy: float, r: float, *stops: tuple[float, str, float]) -> str:
    return (
        f'<radialGradient id="cos-{name}" cx="{cx:g}" cy="{cy:g}" r="{r:g}">'
        f"{_stops(*stops)}</radialGradient>"
    )


def _tile(name: str, size: int, *marks: tuple[str, str, float, float]) -> str:
    """A tile of marks, each ``(path, color, width, opacity)``."""
    drawn = "".join(
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" '
        f'stroke-opacity="{alpha:g}" stroke-linecap="round"/>'
        for d, color, width, alpha in marks
    )
    return (
        f'<pattern id="cos-{name}" width="{size}" height="{size}" '
        f'patternUnits="userSpaceOnUse">{drawn}</pattern>'
    )


#: What each light and material is, by the name a drawing asks for it by.
DEFS = {
    # a face lit from the top left
    "face": _linear("face", 1, 1, (0, _W, 0.34), (0.4, _W, 0), (0.55, _K, 0), (1, _K, 0.3)),
    # a cloth hanging: darker toward its hem
    "down": _linear("down", 0, 1, (0, _W, 0.12), (0.3, _W, 0), (0.5, _K, 0), (1, _K, 0.2)),
    # a rounded length lying across the sheet: a belt, a roll of trim
    "roll": _linear("roll", 0, 1, (0, _W, 0.1), (0.25, _W, 0.42), (0.5, _K, 0), (1, _K, 0.42)),
    # a domed face, a padded body or a ball
    "dome": _radial("dome", 0.36, 0.3, 0.78,
                    (0, _W, 0.5), (0.4, _W, 0), (0.6, _K, 0), (1, _K, 0.42)),
    # an opening: the thickness of the mask shades its top
    "hole": _linear("hole", 0, 1, (0, _K, 0.5), (0.3, _K, 0.16), (0.6, _K, 0)),
    "gold": _linear("gold", 1, 1, (0, "#a8761a", 1), (0.28, "#fbe9a6", 1), (0.5, "#e3b23c", 1),
                    (0.78, "#b98520", 1), (1, "#f0cd6a", 1)),
    "steel": _linear("steel", 1, 0.3, (0, "#7d8590", 1), (0.3, "#f6f8fa", 1), (0.55, "#b9bec6", 1),
                     (0.85, "#737b86", 1), (1, "#aab1ba", 1)),
    # the diagonal rib of a woven polyester
    "polyester": _tile("polyester", 6, ("M-1,7 L7,-1", _K, 1.1, 0.2), ("M2,7 L7,2", _W, 0.8, 0.2),
                       ("M-1,4 L4,-1", _W, 0.8, 0.2)),
    # the close, even threads of a satin
    "satin": _tile("satin", 4, ("M0,1 L4,1", _W, 0.6, 0.16), ("M0,3 L4,3", _K, 0.6, 0.1)),
    # a velvet's short pile
    "velvet": _tile("velvet", 8, ("M1,1 l.6,3 M5,2 l.6,3 M3,5 l.5,2.4", _K, 1.2, 0.26),
                    ("M3,1 l.5,2.4 M7,4 l.4,2.6", _W, 0.9, 0.16)),
    # pressed fibers, lying every way
    "felt": _tile("felt", 22,
                  ("M2,4 q4,-3 7,1 M13,3 l6,3 M5,11 q-2,4 2,7 M12,12 q4,3 8,0 M15,18 l-5,2", _K,
                   0.9, 0.3),
                  ("M10,7 q3,3 7,2 M2,8 l5,-1 M9,15 l3,4 M17,14 q1,3 3,3 M3,20 l4,-1", _W, 0.9,
                   0.38)),
    # the curls of a fleece
    "fleece": _tile("fleece", 26,
                    ("M3,6 q0,-4 4,-3 q3,2 0,4 M14,4 q3,-3 5,0 q1,3 -3,3 M22,13 q0,-4 3,-3 "
                     "M9,15 q-3,-2 0,-5 q4,-1 4,2 M17,22 q-1,-4 3,-4 q3,1 1,4 M4,23 q-1,-4 3,-3", _K,
                     1.3, 0.26),
                    ("M9,4 q1,-3 4,-2 M19,10 q-3,-1 -4,2 q0,3 3,3 M2,13 q0,-3 3,-3 q2,2 0,4 "
                     "M11,21 q-1,-3 2,-4 q3,1 2,3 M23,21 q-1,-3 2,-3 M23,4 q-1,3 2,3", _W, 1.3, 0.34)),
    # hairs lying downward
    "faux-fur": _tile("faux-fur", 16,
                      ("M2,1 q2,4 0,9 M8,4 q-2,4 1,9 M13,0 q2,4 0,8", _K, 1, 0.3),
                      ("M5,2 q2,4 0,8 M11,6 q2,4 0,8 M15,6 q-1,4 0,8", _W, 1.1, 0.5)),
    # the specks and fibers of a molded paper
    "paper-pulp": _tile("paper-pulp", 37,
                        ("M4,5 l2,1 M25,3 l.1,0 M31,14 l2,-1 M12,17 l.1,0 M5,29 l1,2 M21,26 l2,0 "
                         "M33,33 l.1,0", _K, 1.3, 0.14),
                        ("M13,7 l3,1 M33,6 l.1,0 M21,15 l2,2 M4,19 l.1,0 M29,23 l1,2 M14,32 l2,-1", _W,
                         1.4, 0.36)),
    # the open cells of a foam
    "foam": _tile("foam", 13, ("M2,3 l.1,0 M8,2 l.1,0 M5,8 l.1,0 M11,9 l.1,0", _K, 1.9, 0.26),
                  ("M3,4.4 l.1,0 M9,3.4 l.1,0 M6,9.4 l.1,0 M12,10.4 l.1,0", _W, 1.2, 0.34)),
    # linked rings of steel
    "mail": _tile("mail", 10, ("M1,3 q4,6 8,0 M-4,8 q4,6 8,0 M6,8 q4,6 8,0", "#3f454e", 1.7, 0.85),
                  ("M1,1.6 q4,6 8,0 M-4,6.6 q4,6 8,0 M6,6.6 q4,6 8,0", _W, 0.9, 0.8)),
    # the barbs of a feather
    "barbs": _tile("barbs", 7, ("M-1,3 L4,8 M2,-1 L8,5", _K, 1, 0.3),
                   ("M-1,6 L2,9 M0,0 L8,8", _W, 0.9, 0.4)),
}  # fmt: skip
_USED = re.compile(r"url\(#cos-([^)]+)\)")


def with_defs(parts: list[str]) -> list[str]:
    """``parts`` behind the gradients and tiles they use, each once."""
    used = dict.fromkeys(_USED.findall("".join(parts)))
    return ["".join(DEFS[name] for name in used), *parts]


def wash(d: str, light: str) -> str:
    """The light ``light`` (face, down, roll, dome or hole) over the face ``d``."""
    return f'<path class="lit" d="{d}" fill="url(#cos-{light})" stroke="none"/>'


def nap(d: str, stuff: str) -> str:
    """The surface of the material ``stuff`` over the face ``d``. A plastic is smooth."""
    if stuff == "plastic":
        return ""
    return f'<path class="nap" d="{d}" fill="url(#cos-{stuff.replace(" ", "-")})" stroke="none"/>'


def cast(d: str, reach: float = 4) -> list[str]:
    """The soft shadow the part ``d`` throws on what lies under it, ``reach`` units away."""
    return [
        f'<path class="cast" d="{d}" transform="translate({x:g} {y:g})" fill="{_K}" '
        f'fill-opacity="{alpha:g}" stroke="none"/>'
        for x, y, alpha in ((reach, reach * 1.3, 0.1), (reach / 2, reach * 0.65, 0.14))
    ]


def stroke(d: str, color: str, width: float, opacity: float = 1, extra: str = "") -> str:
    """A thread, a hair or a line of light: its own color, never the brand's ink or dash."""
    return (
        f'<path class="thread" d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" '
        f'stroke-opacity="{opacity:g}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'
    )


def _moved(x: float, y: float) -> str:
    return f' transform="translate({x:g} {y:g})"'


def fold(d: str, width: float = 10) -> list[str]:
    """A fold of cloth along ``d``: a soft valley, and the ridge beside it catching the light."""
    return [
        stroke(d, _K, width, 0.1),
        stroke(d, _K, width * 0.4, 0.2),
        stroke(d, _W, width * 0.4, 0.22, _moved(-width * 0.65, 0)),
    ]


def gleam(d: str, width: float = 12) -> list[str]:
    """The sheen of a satin or a plastic along ``d``: bright at its middle, soft at its edge."""
    return [stroke(d, _W, width, 0.18), stroke(d, _W, width * 0.55, 0.2),
            stroke(d, _W, width * 0.22, 0.6)]  # fmt: skip


def tube(d: str, color: str, width: float, ink: float = 0) -> list[str]:
    """A rounded length along ``d`` (a bone, a strap, a spring): shaded below, lit above."""
    edge = [_path(d, "none", width + ink, stroke=INK)] if ink else []
    return [
        stroke(d, _K, width, 0.22, _moved(2, 3)),
        *edge,
        stroke(d, _shade(color, 0.28), width),
        stroke(d, color, width * 0.72, 1, _moved(-width * 0.08, -width * 0.08)),
        stroke(d, _W, width * 0.22, 0.65, _moved(-width * 0.18, -width * 0.18)),
    ]


def lit(d: str, paint: str, light: str = "face", stuff: str = "plastic",
        width: float = LW) -> list[str]:  # fmt: skip
    """A part in its paint, its material and its light."""
    return [_path(d, paint, width), nap(d, stuff), wash(d, light)]


def raised(d: str, paint: str, light: str = "face", stuff: str = "plastic",
           width: float = LW_DETAIL, reach: float = 3) -> list[str]:  # fmt: skip
    """A part lying on another: :func:`lit`, on its own shadow."""
    return [*cast(d, reach), *lit(d, paint, light, stuff, width)]


def box(x: float, y: float, w: float, h: float, r: float) -> str:
    """A rounded box as a path, so one outline takes its paint, its wash and its shadow."""
    x1, y1 = x + w, y + h
    return (
        f"M{x + r:g},{y:g} L{x1 - r:g},{y:g} Q{x1:g},{y:g} {x1:g},{y + r:g} L{x1:g},{y1 - r:g} "
        f"Q{x1:g},{y1:g} {x1 - r:g},{y1:g} L{x + r:g},{y1:g} Q{x:g},{y1:g} {x:g},{y1 - r:g} "
        f"L{x:g},{y + r:g} Q{x:g},{y:g} {x + r:g},{y:g} Z"
    )


def disc(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as four curves, for the same reason as :func:`box`."""
    a, b = rx * 0.5523, ry * 0.5523
    return (
        f"M{cx:g},{cy - ry:g} C{cx + a:g},{cy - ry:g} {cx + rx:g},{cy - b:g} {cx + rx:g},{cy:g} "
        f"C{cx + rx:g},{cy + b:g} {cx + a:g},{cy + ry:g} {cx:g},{cy + ry:g} "
        f"C{cx - a:g},{cy + ry:g} {cx - rx:g},{cy + b:g} {cx - rx:g},{cy:g} "
        f"C{cx - rx:g},{cy - b:g} {cx - a:g},{cy - ry:g} {cx:g},{cy - ry:g} Z"
    )


def _along(line: list[Point], count: int) -> list[Point]:
    """``count`` points evenly spaced along ``line``, its two ends among them."""
    reach = [0.0]
    for a, b in zip(line, line[1:], strict=False):
        reach.append(reach[-1] + math.dist(a, b))
    out, i = [], 0
    for step in range(count):
        at = reach[-1] * step / (count - 1)
        while i < len(line) - 2 and reach[i + 1] < at:
            i += 1
        t = (at - reach[i]) / ((reach[i + 1] - reach[i]) or 1)
        (x0, y0), (x1, y1) = line[i], line[i + 1]
        out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return out


def tufts(d: str, base: str, length: float = 7, step: float = 5) -> list[str]:
    """The hairs that stand off the edge of a furry part ``d``, drawn under it."""
    poly = points(d)
    edge = [*poly, poly[0]]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(edge, edge[1:], strict=False))
    side = 1 if area > 0 else -1
    around = _along(edge, int(sum(map(math.dist, edge, edge[1:])) / step))
    hairs = []
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(around, around[1:], strict=False)):
        run = math.dist((x0, y0), (x1, y1)) or 1
        out_x, out_y = side * (y1 - y0) / run, -side * (x1 - x0) / run
        far, lean = length * (0.45 + 0.55 * (i * 7 % 5) / 4), (i * 11 % 7 - 3) / 2
        dx = out_x * far + out_y * lean
        dy = out_y * far - out_x * lean + 2  # hairs hang
        hairs.append(f"M{x0 - dx / 2:.1f},{y0 - dy / 2:.1f} l{dx * 1.5:.1f},{dy * 1.5:.1f}")
    fringe = " ".join(hairs)
    return [stroke(fringe, _shade(base, 0.45), 2.6), stroke(fringe, base, 1.4)]


def hair(d: str, tip: Point, base: str, count: int = 15) -> list[str]:
    """The strands of a tuft of hair: they run from the start of the outline ``d`` to its ``tip``,
    spread between the edge that leads there and the edge that comes back."""
    poly = points(d)
    at = min(range(len(poly)), key=lambda i: math.dist(poly[i], tip))
    top, low = _along(poly[: at + 1], 12), _along(poly[at:][::-1], 12)
    tones: dict[tuple[str, float], list[str]] = {}
    colors = ((_shade(base, 0.45), 1.9), (_tint(base, 0.3), 1.5), (_shade(base, 0.2), 1.7),
              (_tint(base, 0.5), 1.1))  # fmt: skip
    for i in range(count):
        t = (i + 0.7) / (count + 0.4)
        first, last = i * 5 % 3, 12 - i * 7 % 3  # no two neighbors start or end together
        run = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
               for a, b in zip(top, low, strict=True)][first:last]  # fmt: skip
        tones.setdefault(colors[i % len(colors)], []).append(
            "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in run)
        )
    return [stroke(" ".join(lines), color, w, 0.9) for (color, w), lines in tones.items()]
