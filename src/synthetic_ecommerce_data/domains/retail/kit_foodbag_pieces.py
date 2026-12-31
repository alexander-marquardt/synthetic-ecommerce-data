"""One piece of each food a bag shows (gen#1195): a shell of pasta, a pea, a sweet, a cluster.

Each function draws one piece about the origin, ``r`` its half length, in ``color``; a pile sets
it down turned (:func:`kit_foodbag_parts.pile`). :data:`SWEETS`, :data:`VEGETABLES` and
:data:`CLUSTERS` name the pieces of each kind of :data:`bag_looks.KINDS`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
import random
from itertools import pairwise

from synthetic_ecommerce_data.domains.retail.kit import _line, _mix, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_chocolate import _disc, _star
from synthetic_ecommerce_data.domains.retail.kit_foodbag_parts import Piece, lit, smooth

Kinds = tuple[tuple[Piece, str], ...]


def _poly(points: list[tuple[float, float]]) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z"


def _soft(w: float, h: float, q: float) -> str:
    """A rectangle ``2w`` by ``2h`` about the origin, its corners rounded by ``q``."""
    return (
        f"M{-w + q:.1f},{-h:.1f} L{w - q:.1f},{-h:.1f} Q{w:.1f},{-h:.1f} {w:.1f},{-h + q:.1f} L{w:.1f},{h - q:.1f} "
        f"Q{w:.1f},{h:.1f} {w - q:.1f},{h:.1f} L{-w + q:.1f},{h:.1f} Q{-w:.1f},{h:.1f} {-w:.1f},{h - q:.1f} "
        f"L{-w:.1f},{-h + q:.1f} Q{-w:.1f},{-h:.1f} {-w + q:.1f},{-h:.1f} Z"
    )


def _dust(r: float, rng: random.Random, n: int = 9) -> str:
    """Sugar crystals over a piece."""
    dots = "".join(
        f"M{x:.1f},{y:.1f} l1.7,.6 l-.7,1.5 l-1.6,-.7 Z "
        for x, y in ((rng.uniform(-0.62, 0.62) * r, rng.uniform(-0.5, 0.5) * r) for _ in range(n))
    )
    return f'<path class="sugar" d="{dots.strip()}" fill="#ffffff" fill-opacity=".85"/>'


# --- pasta ---------------------------------------------------------------------------------


def penne(r: float, color: str, rng: random.Random) -> list[str]:
    """A ridged tube cut on the slant at both ends, its near end open."""
    w, s = r * 0.36, r * 0.34
    tube = f"M{-r + s:.1f},{-w:.1f} L{r:.1f},{-w:.1f} Q{r * 0.98:.1f},{w * 0.3:.1f} {r - s:.1f},{w:.1f} L{-r:.1f},{w:.1f} Q{-r * 1.02:.1f},{-w * 0.3:.1f} {-r + s:.1f},{-w:.1f} Z"
    mouth = f"M{r:.1f},{-w:.1f} Q{r * 0.98:.1f},{w * 0.3:.1f} {r - s:.1f},{w:.1f} Q{r * 0.7:.1f},{-w * 0.2:.1f} {r:.1f},{-w:.1f} Z"
    ridges = " ".join(
        f"M{-r + s * (0.75 - t):.1f},{w * t:.1f} L{r * 0.76 - s * t * 0.5:.1f},{w * t:.1f}"
        for t in (-0.55, -0.12, 0.32, 0.7)
    )
    return [
        *lit(tube, color, _line(ridges, 1.3, ' stroke-opacity=".6"', _shade(color, 0.3))),
        _line(
            f"M{-r * 0.6:.1f},{-w * 0.72:.1f} L{r * 0.6:.1f},{-w * 0.72:.1f}",
            2.2,
            ' stroke-opacity=".6"',
            "#ffffff",
        ),
        _path(mouth, _shade(color, 0.42), 1.0, stroke=_shade(color, 0.5)),
    ]


def fusilli(r: float, color: str, rng: random.Random) -> list[str]:
    """A corkscrew: a scalloped twist, a deep groove winding across it between each two blades,
    each blade lit along its upper edge."""
    n, h = 4, r * 0.4
    pitch = 2 * r / (n + 0.5)
    tops = [-r + pitch * (i + 0.5) for i in range(n + 1)]
    feet = [-r + pitch * i for i in range(n + 1)]
    over = " ".join(
        f"Q{(a + b) / 2:.1f},{-h * 1.75:.1f} {b:.1f},{-h * 0.62:.1f}" for a, b in pairwise(tops)
    )
    under = " ".join(
        f"Q{(a + b) / 2:.1f},{h * 1.75:.1f} {b:.1f},{h * 0.62:.1f}" for a, b in pairwise(feet[::-1])
    )
    twist = f"M{feet[0]:.1f},{h * 0.62:.1f} L{tops[0]:.1f},{-h * 0.62:.1f} {over} L{feet[-1]:.1f},{h * 0.62:.1f} {under} Z"
    winds = list(zip(feet[1:-1], tops[1:-1], strict=True))
    groove = " ".join(
        f"M{f:.1f},{h * 0.7:.1f} C{f + pitch * 0.6:.1f},{h * 0.5:.1f} {t - pitch * 0.6:.1f},{-h * 0.5:.1f} {t:.1f},{-h * 0.7:.1f}"
        for f, t in winds
    )
    shine = " ".join(
        f"M{f + pitch * 0.42:.1f},{h * 0.52:.1f} C{f + pitch * 0.72:.1f},{h * 0.2:.1f} {f + pitch * 0.6:.1f},{-h * 0.4:.1f} {f + pitch * 0.92:.1f},{-h * 0.74:.1f}"
        for f in feet[:-1]
    )
    return [
        _path(twist, color, 1.3, stroke=_shade(color, 0.5)),
        _line(groove, r * 0.1, "", _shade(color, 0.42)),
        _line(shine, r * 0.1, ' stroke-opacity=".7"', "#ffffff"),
    ]


def nest(r: float, color: str, rng: random.Random) -> list[str]:
    """A nest of tagliatelle: one flat ribbon wound round and round."""
    out = lit(_disc(0, 0, r, r * 0.9), _shade(color, 0.22))
    for i in range(7):
        a, b = r * rng.uniform(0.34, 0.9), r * rng.uniform(0.3, 0.8)
        x, y = rng.uniform(-0.1, 0.1) * r, rng.uniform(-0.1, 0.1) * r
        a, b = min(a, r * 0.92 - abs(x)), min(b, r * 0.82 - abs(y))
        ring = f"M{x - a:.1f},{y:.1f} C{x - a:.1f},{y - b * 1.3:.1f} {x + a:.1f},{y - b * 1.3:.1f} {x + a:.1f},{y:.1f} C{x + a:.1f},{y + b * 1.3:.1f} {x - a * 0.7:.1f},{y + b * 1.3:.1f} {x - a * 0.8:.1f},{y + b * 0.3:.1f}"
        own = _mix(color, "#fff6dc", 0.1 + 0.05 * (i % 4))
        out += [
            _line(ring, r * 0.21, "", _shade(color, 0.45)),
            _line(ring, r * 0.17, "", own),
            _line(ring, r * 0.04, ' stroke-opacity=".5"', "#ffffff"),
        ]
    return out


# --- frozen vegetables -----------------------------------------------------------------------


def pea(r: float, color: str, rng: random.Random) -> list[str]:
    return [*lit(_disc(0, 0, r, r * 0.97), color), sheen_dot(r)]


def sheen_dot(r: float) -> str:
    return f'<ellipse cx="{-r * 0.34:.1f}" cy="{-r * 0.38:.1f}" rx="{r * 0.2:.1f}" ry="{r * 0.13:.1f}" fill="#ffffff" fill-opacity=".8"/>'


def kernel(r: float, color: str, rng: random.Random) -> list[str]:
    """A kernel of corn: a plump wedge, pale at the tip it grew from."""
    d = f"M{-r * 0.42:.1f},{r * 0.8:.1f} C{-r:.1f},{r * 0.1:.1f} {-r * 0.98:.1f},{-r * 0.92:.1f} 0,{-r * 0.92:.1f} C{r * 0.98:.1f},{-r * 0.92:.1f} {r:.1f},{r * 0.1:.1f} {r * 0.42:.1f},{r * 0.8:.1f} Q0,{r:.1f} {-r * 0.42:.1f},{r * 0.8:.1f} Z"
    tip = f"M{-r * 0.42:.1f},{r * 0.8:.1f} Q0,{r * 0.3:.1f} {r * 0.42:.1f},{r * 0.8:.1f} Q0,{r:.1f} {-r * 0.42:.1f},{r * 0.8:.1f} Z"
    return [*lit(d, color, _path(tip, "#fff3c4", 0.7, stroke=_shade(color, 0.3))), sheen_dot(r)]


def bean(r: float, color: str, rng: random.Random) -> list[str]:
    """A shelled soya bean, the seam along its side."""
    seam = _line(
        f"M{-r * 0.45:.1f},{r * 0.3:.1f} Q0,{r * 0.5:.1f} {r * 0.45:.1f},{r * 0.3:.1f}",
        1.4,
        stroke=_shade(color, 0.4),
    )
    return [*lit(_disc(0, 0, r, r * 0.68), _tint(color, 0.18), seam), sheen_dot(r * 0.8)]


def floret(r: float, color: str, rng: random.Random) -> list[str]:
    """A floret of broccoli: a pale branching stalk under a crown of tight buds."""
    stalk = f"M{-r * 0.24:.1f},{r:.1f} L{-r * 0.3:.1f},{r * 0.3:.1f} L{-r * 0.7:.1f},{-r * 0.1:.1f} L{r * 0.7:.1f},{-r * 0.1:.1f} L{r * 0.3:.1f},{r * 0.3:.1f} L{r * 0.24:.1f},{r:.1f} Z"
    out = lit(stalk, _mix(color, "#d8e8a8", 0.62))
    for x, y, q in (
        (-0.62, 0.02, 0.38),
        (0.62, 0.02, 0.38),
        (-0.36, -0.42, 0.42),
        (0.38, -0.44, 0.42),
        (0, -0.08, 0.44),
        (0, -0.66, 0.36),
    ):
        out += lit(_disc(x * r, y * r, q * r, q * r * 0.92), color)
        buds = " ".join(
            f"M{(x + rng.uniform(-0.7, 0.7) * q) * r:.1f},{(y + rng.uniform(-0.7, 0.6) * q) * r:.1f} l.1,.1"
            for _ in range(6)
        )
        out.append(_line(buds, r * 0.09, ' stroke-opacity=".6"', _tint(color, 0.45)))
    return out


def dice(r: float, color: str, rng: random.Random) -> list[str]:
    """A cube of carrot."""
    q = r * 0.78
    top = _poly([(-q, -q * 0.5), (-q * 0.4, -q), (q, -q), (q * 0.45, -q * 0.5)])
    side = _poly([(q * 0.45, -q * 0.5), (q, -q), (q, q * 0.4), (q * 0.45, q * 0.9)])
    front = _poly([(-q, -q * 0.5), (q * 0.45, -q * 0.5), (q * 0.45, q * 0.9), (-q, q * 0.9)])
    ink = _shade(color, 0.45)
    return [
        _path(top, _tint(color, 0.35), 1, stroke=ink),
        _path(side, _shade(color, 0.2), 1, stroke=ink),
        *lit(front, color),
    ]


def green_bean(r: float, color: str, rng: random.Random) -> list[str]:
    """A cut length of green bean, its pale seeds at the cut."""
    w = r * 0.34
    cut = _path(_disc(r * 1.05, 0, w * 0.45, w), "#cfe39a", 0.9, stroke=_shade(color, 0.4))
    return [*lit(_soft(r * 1.1, w, w * 0.8), color), cut]


def fry(r: float, color: str, rng: random.Random) -> list[str]:
    """A frozen chip: a long square baton."""
    w = r * 0.17
    top = _poly([(-r, -w), (-r + w, -w * 1.9), (r + w, -w * 1.9), (r, -w)])
    end = _poly([(r, -w), (r + w, -w * 1.9), (r + w, w * 0.2), (r, w)])
    ink = _shade(color, 0.45)
    return [
        _path(top, _tint(color, 0.5), 1, stroke=ink),
        _path(end, _tint(color, 0.7), 1, stroke=ink),
        *lit(_soft(r, w, 1.5), _tint(color, 0.2)),
    ]


def roastie(r: float, color: str, rng: random.Random) -> list[str]:
    """A roast potato: a rough-cut chunk, its flat face pale gold and its edges browned crisp."""
    turns = [
        (math.tau * i / 7 + rng.uniform(-0.16, 0.16), rng.uniform(0.9, 1.16)) for i in range(7)
    ]
    pts = [(math.cos(a) * r * k, math.sin(a) * r * 0.78 * k) for a, k in turns]
    face = [(x * 0.66 - r * 0.07, y * 0.62 - r * 0.09) for x, y in pts]
    brown = _mix(color, "#a8561a", 0.5)
    specks = " ".join(
        f"M{rng.uniform(-0.45, 0.4) * r:.1f},{rng.uniform(-0.4, 0.3) * r:.1f} l1.5,.7"
        for _ in range(7)
    )
    return lit(
        smooth(pts),
        brown,
        _path(smooth(face), _tint(color, 0.3), 2.6, stroke=_mix(color, "#c0702a", 0.6)),
        _line(specks, 1.8, ' stroke-opacity=".7"', "#9a5a20"),
    )


VEGETABLES: dict[str, tuple[tuple[tuple[Piece, str | None], ...], float]] = {
    "peas": (((pea, None),), 15),
    "sweetcorn": (((kernel, None),), 15),
    "edamame": (((bean, None),), 19),
    "broccoli": (((floret, None),), 33),
    "roast potatoes": (((roastie, None),), 34),
    "fries": (((fry, None),), 46),
    "mixed": (
        ((pea, "#5a9a3a"), (kernel, "#f2c14b"), (dice, "#e8792b"), (green_bean, "#4f8a34")),
        17,
    ),
}


# --- granola ---------------------------------------------------------------------------------


def cluster(r: float, color: str, rng: random.Random) -> list[str]:
    """A baked cluster: rolled oats stuck together in every direction."""
    out: list[str] = []
    for i in range(7):
        a = math.tau * i / 6
        q = 0.0 if i == 6 else r * 0.55
        own = _mix(color, rng.choice(("#f3deb0", "#8a5426")), rng.uniform(0.05, 0.4))
        t = rng.uniform(0, 3)
        x, y = q * math.cos(a), q * math.sin(a) * 0.85
        d = _disc(x, y, r * 0.42, r * 0.3)
        crease = _line(
            f"M{x - r * 0.24 * math.cos(t):.1f},{y - r * 0.16 * math.sin(t):.1f} L{x + r * 0.24 * math.cos(t):.1f},{y + r * 0.16 * math.sin(t):.1f}",
            1.1,
            stroke=_shade(own, 0.35),
        )
        out += lit(d, own, crease)
    return out


def raisin(r: float, color: str, rng: random.Random) -> list[str]:
    folds = _line(
        f"M{-r * 0.4:.1f},{-r * 0.1:.1f} Q0,{-r * 0.3:.1f} {r * 0.4:.1f},0 M{-r * 0.3:.1f},{r * 0.18:.1f} Q0,{r * 0.05:.1f} {r * 0.35:.1f},{r * 0.2:.1f}",
        1.4,
        ' stroke-opacity=".5"',
        "#b48aa0",
    )
    return lit(_disc(0, 0, r * 0.62, r * 0.44), color, folds)


def chunk(r: float, color: str, rng: random.Random) -> list[str]:
    """A cube of dried fruit, one side with its peel."""
    q = r * 0.52
    return lit(
        _soft(q, q * 0.8, 4),
        color,
        _line(
            f"M{-q * 0.8:.1f},{q * 0.62:.1f} L{q * 0.8:.1f},{q * 0.62:.1f}",
            3,
            ' stroke-opacity=".7"',
            "#b3402c",
        ),
    )


def pecan(r: float, color: str, rng: random.Random) -> list[str]:
    """A pecan half: a long nut with a groove down its middle and ribs to its edge."""
    ribs = " ".join(
        f"M{x * r:.1f},{-0.1 * r:.1f} l{r * 0.1:.1f},{-r * 0.24:.1f} M{x * r:.1f},{0.1 * r:.1f} l{r * 0.1:.1f},{r * 0.24:.1f}"
        for x in (-0.6, -0.3, 0, 0.3, 0.55)
    )
    return lit(
        _disc(0, 0, r * 0.95, r * 0.46),
        color,
        _line(f"M{-r * 0.85:.1f},0 L{r * 0.85:.1f},0", 2.4, stroke=_shade(color, 0.5)),
        _line(ribs, 1.2, stroke=_shade(color, 0.4)),
    )


def seed(r: float, color: str, rng: random.Random) -> list[str]:
    """A pumpkin or sunflower seed: a flat drop."""
    d = f"M{r * 0.62:.1f},0 Q{r * 0.1:.1f},{-r * 0.42:.1f} {-r * 0.5:.1f},{-r * 0.2:.1f} Q{-r * 0.68:.1f},0 {-r * 0.5:.1f},{r * 0.2:.1f} Q{r * 0.1:.1f},{r * 0.42:.1f} {r * 0.62:.1f},0 Z"
    return lit(d, color)


# --- sweets ----------------------------------------------------------------------------------


def drop(r: float, color: str, rng: random.Random) -> list[str]:
    """A boiled sweet in the shape of a lemon, clear at its rim, its powder center showing."""
    d = f"M{-r:.1f},0 Q{-r * 0.8:.1f},{-r * 0.2:.1f} {-r * 0.62:.1f},{-r * 0.42:.1f} Q0,{-r * 0.92:.1f} {r * 0.62:.1f},{-r * 0.42:.1f} Q{r * 0.8:.1f},{-r * 0.2:.1f} {r:.1f},0 Q{r * 0.8:.1f},{r * 0.2:.1f} {r * 0.62:.1f},{r * 0.42:.1f} Q0,{r * 0.92:.1f} {-r * 0.62:.1f},{r * 0.42:.1f} Q{-r * 0.8:.1f},{r * 0.2:.1f} {-r:.1f},0 Z"
    return [
        *lit(d, color, _path(_disc(0, 0, r * 0.52, r * 0.34), _tint(color, 0.45), 0)),
        sheen_dot(r),
    ]


def mint(r: float, color: str, rng: random.Random) -> list[str]:
    """A mint imperial: a thick white disc with a rounded edge."""
    q = r * 0.86
    rim = _line(
        _disc(0, -q * 0.1, q * 0.66, q * 0.54), 1.2, ' stroke-opacity=".5"', _shade(color, 0.3)
    )
    return [*lit(_disc(0, 0, q, q * 0.84), color, rim), sheen_dot(q)]


def cola_bottle(r: float, color: str, rng: random.Random) -> list[str]:
    """A cola bottle jelly, amber at the neck and brown below, dusted with sour sugar."""
    d = f"M{-r:.1f},{-r * 0.16:.1f} L{-r * 0.62:.1f},{-r * 0.16:.1f} Q{-r * 0.3:.1f},{-r * 0.2:.1f} {-r * 0.12:.1f},{-r * 0.42:.1f} L{r * 0.86:.1f},{-r * 0.42:.1f} Q{r:.1f},{-r * 0.42:.1f} {r:.1f},{-r * 0.26:.1f} L{r:.1f},{r * 0.26:.1f} Q{r:.1f},{r * 0.42:.1f} {r * 0.86:.1f},{r * 0.42:.1f} L{-r * 0.12:.1f},{r * 0.42:.1f} Q{-r * 0.3:.1f},{r * 0.2:.1f} {-r * 0.62:.1f},{r * 0.16:.1f} L{-r:.1f},{r * 0.16:.1f} Z"
    neck = f"M{-r * 0.97:.1f},{-r * 0.13:.1f} L{-r * 0.6:.1f},{-r * 0.13:.1f} Q{-r * 0.32:.1f},{-r * 0.16:.1f} {-r * 0.12:.1f},{-r * 0.38:.1f} L{r * 0.1:.1f},{-r * 0.38:.1f} L{r * 0.1:.1f},{r * 0.38:.1f} L{-r * 0.12:.1f},{r * 0.38:.1f} Q{-r * 0.32:.1f},{r * 0.16:.1f} {-r * 0.6:.1f},{r * 0.13:.1f} L{-r * 0.97:.1f},{r * 0.13:.1f} Z"
    return lit(d, color, _path(neck, "#d99a4a", 0, ' fill-opacity=".85"'), _dust(r, rng, 10))


def wrapped(r: float, color: str, rng: random.Random) -> list[str]:
    """A chewy sweet in a twist of waxed paper."""
    w, h = r * 0.52, r * 0.44
    fan = "M{0:.1f},{1:.1f} L{2:.1f},{3:.1f} L{4:.1f},0 L{2:.1f},{5:.1f} L{0:.1f},{6:.1f} Z"
    ears = [
        fan.format(s * w * 0.8, -h * 0.24, s * r * 1.02, -h * 0.9, s * r * 0.9, h * 0.9, h * 0.24)
        for s in (-1, 1)
    ]
    pleats = " ".join(
        f"M{s * w:.1f},0 L{s * r * 0.96:.1f},{t * h:.1f}" for s in (-1, 1) for t in (-0.55, 0, 0.55)
    )
    paper = _tint(color, 0.42)
    band = _path(_soft(w * 0.42, h * 0.98, 1), color, 0)
    return [
        *(p for e in ears for p in lit(e, paper)),
        _line(pleats, 1, stroke=_shade(color, 0.25)),
        *lit(_soft(w, h, r * 0.16), paper, band),
    ]


def gum(r: float, color: str, rng: random.Random) -> list[str]:
    """A pressed gum, clear and glossy: a round, a bar or a diamond, with a raised rim."""
    q = r * 0.8
    d, inner = rng.choice((
        (_disc(0, 0, q, q * 0.82), _disc(0, 0, q * 0.66, q * 0.5)),
        (_soft(q * 1.08, q * 0.62, q * 0.26), _soft(q * 0.78, q * 0.34, q * 0.14)),
        (_poly([(-q * 1.15, 0), (0, -q * 0.84), (q * 1.15, 0), (0, q * 0.84)]), _poly([(-q * 0.7, 0), (0, -q * 0.5), (q * 0.7, 0), (0, q * 0.5)])),
    ))  # fmt: skip
    return [
        *lit(d, color, _line(inner, 1.5, ' stroke-opacity=".55"', _tint(color, 0.5))),
        sheen_dot(r),
    ]


def sour_gum(r: float, color: str, rng: random.Random) -> list[str]:
    return [*gum(r, _tint(color, 0.2), rng), _dust(r, rng, 14)]


def dome(r: float, color: str, rng: random.Random) -> list[str]:
    """A sugared fruit jelly: a soft dome."""
    q = r * 0.86
    d = f"M{-q:.1f},{q * 0.5:.1f} Q{-q:.1f},{-q * 0.8:.1f} 0,{-q * 0.82:.1f} Q{q:.1f},{-q * 0.8:.1f} {q:.1f},{q * 0.5:.1f} Q0,{q * 0.86:.1f} {-q:.1f},{q * 0.5:.1f} Z"
    return lit(d, color, _dust(q, rng, 13))


def grape(r: float, color: str, rng: random.Random) -> list[str]:
    """A jelly in the shape of a bunch of grapes."""
    out = [_line(f"M0,{-r * 0.6:.1f} L{r * 0.14:.1f},{-r * 0.98:.1f}", r * 0.16, "", "#5a8a3a")]
    for x, y in ((-0.5, -0.4), (0, -0.46), (0.5, -0.4), (-0.27, 0.04), (0.27, 0.04), (0, 0.48)):
        out += lit(_disc(x * r, y * r, r * 0.33, r * 0.33), color)
    return [*out, _dust(r * 0.8, rng, 6)]


def tablet(r: float, color: str, rng: random.Random) -> list[str]:
    """A square of tablet, broken from the tray: a crumbly fudge."""
    own = _mix(color, "#c98f4a", 0.42)
    crumbs = " ".join(
        f"M{rng.uniform(-0.6, 0.3) * r:.1f},{rng.uniform(-0.3, 0.6) * r:.1f} l1.6,.8"
        for _ in range(9)
    )
    return [
        *dice(r * 1.15, own, rng),
        _line(crumbs, 1.8, ' stroke-opacity=".6"', _shade(own, 0.35)),
    ]


def banana(r: float, color: str, rng: random.Random) -> list[str]:
    """A little gummy banana."""
    d = f"M{-r:.1f},{-r * 0.36:.1f} Q{-r * 0.5:.1f},{r * 0.3:.1f} {r * 0.2:.1f},{r * 0.2:.1f} Q{r * 0.7:.1f},{r * 0.1:.1f} {r * 0.94:.1f},{-r * 0.42:.1f} L{r * 1.06:.1f},{-r * 0.34:.1f} Q{r * 0.9:.1f},{r * 0.5:.1f} {r * 0.24:.1f},{r * 0.66:.1f} Q{-r * 0.7:.1f},{r * 0.8:.1f} {-r * 1.08:.1f},{-r * 0.26:.1f} Z"
    return lit(
        d,
        color,
        _line(
            f"M{-r * 0.84:.1f},{-r * 0.06:.1f} Q{-r * 0.3:.1f},{r * 0.52:.1f} {r * 0.3:.1f},{r * 0.42:.1f} Q{r * 0.74:.1f},{r * 0.3:.1f} {r * 0.94:.1f},{-r * 0.16:.1f}",
            1.5,
            stroke=_shade(color, 0.25),
        ),
    )


def sour_banana(r: float, color: str, rng: random.Random) -> list[str]:
    return [
        *banana(r, color, rng),
        f'<g transform="translate(0 {r * 0.34:.1f})">{_dust(r * 0.7, rng, 9)}</g>',
    ]


def star(r: float, color: str, rng: random.Random) -> list[str]:
    return lit(_star(0, 0, r), color, _dust(r * 0.7, rng, 9))


def owl(r: float, color: str, rng: random.Random) -> list[str]:
    """A chew in the shape of an owl: ear tufts, two round eyes, a beak and folded wings."""
    q = r * 0.92
    d = f"M{-q * 0.66:.1f},{-q:.1f} Q0,{-q * 0.62:.1f} {q * 0.66:.1f},{-q:.1f} Q{q * 0.96:.1f},{q * 0.1:.1f} {q * 0.5:.1f},{q * 0.86:.1f} Q0,{q * 1.1:.1f} {-q * 0.5:.1f},{q * 0.86:.1f} Q{-q * 0.96:.1f},{q * 0.1:.1f} {-q * 0.66:.1f},{-q:.1f} Z"
    eyes = [
        p
        for s in (-1, 1)
        for p in (
            _path(_disc(s * q * 0.3, -q * 0.34, q * 0.25, q * 0.25), "#ffffff", 1),
            _path(_disc(s * q * 0.3, -q * 0.34, q * 0.1, q * 0.1), "#2a2a2a", 0),
        )
    ]
    beak = _path(
        _poly([(-q * 0.1, -q * 0.16), (q * 0.1, -q * 0.16), (0, q * 0.08)]), "#e8a03a", 0.8
    )
    wings = _line(
        f"M{-q * 0.62:.1f},0 Q{-q * 0.3:.1f},{q * 0.3:.1f} {-q * 0.42:.1f},{q * 0.7:.1f} M{q * 0.62:.1f},0 Q{q * 0.3:.1f},{q * 0.3:.1f} {q * 0.42:.1f},{q * 0.7:.1f}",
        1.8,
        stroke=_shade(color, 0.35),
    )
    return [*lit(d, color, wings), *eyes, beak]


def rose(r: float, color: str, rng: random.Random) -> list[str]:
    """A jelly rose: petals round a wound heart."""
    out: list[str] = []
    for i in range(6):
        a = math.tau * i / 6
        out += lit(_disc(math.cos(a) * r * 0.52, math.sin(a) * r * 0.52, r * 0.42, r * 0.42), color)
    curl = f"M{-r * 0.3:.1f},{r * 0.06:.1f} C{-r * 0.3:.1f},{-r * 0.4:.1f} {r * 0.34:.1f},{-r * 0.36:.1f} {r * 0.3:.1f},{r * 0.06:.1f} C{r * 0.24:.1f},{r * 0.34:.1f} {-r * 0.12:.1f},{r * 0.3:.1f} {-r * 0.1:.1f},{r * 0.02:.1f}"
    return [
        *out,
        *lit(
            _disc(0, 0, r * 0.46, r * 0.46),
            _tint(color, 0.12),
            _line(curl, 1.8, stroke=_shade(color, 0.4)),
        ),
    ]


def duck(r: float, color: str, rng: random.Random) -> list[str]:
    """A gummy duck, side on."""
    body = f"M{-r * 0.95:.1f},{-r * 0.05:.1f} Q{-r * 0.5:.1f},{r * 0.12:.1f} {-r * 0.1:.1f},0 L{r * 0.5:.1f},0 Q{r * 0.85:.1f},{r * 0.3:.1f} {r * 0.56:.1f},{r * 0.62:.1f} Q0,{r * 0.98:.1f} {-r * 0.6:.1f},{r * 0.6:.1f} Q{-r * 0.94:.1f},{r * 0.4:.1f} {-r * 0.95:.1f},{-r * 0.05:.1f} Z"
    bill = _path(
        f"M{r * 0.66:.1f},{-r * 0.42:.1f} L{r * 1.08:.1f},{-r * 0.3:.1f} L{r * 0.68:.1f},{-r * 0.14:.1f} Z",
        "#e8792b",
        1,
        stroke="#8a3f10",
    )
    wing = _line(
        f"M{-r * 0.4:.1f},{r * 0.26:.1f} Q0,{r * 0.7:.1f} {r * 0.3:.1f},{r * 0.24:.1f}",
        1.8,
        stroke=_shade(color, 0.3),
    )
    eye = _path(_disc(r * 0.46, -r * 0.42, r * 0.07, r * 0.07), "#2a2a2a", 0)
    return [
        bill,
        *lit(body, color, wing),
        *lit(_disc(r * 0.34, -r * 0.34, r * 0.4, r * 0.4), color),
        eye,
    ]


def jewel(r: float, color: str, rng: random.Random) -> list[str]:
    """A cut-stone jelly: a table, a girdle and its facets."""
    out = [
        (math.cos(math.tau * (i + 0.5) / 8) * r * 0.9, math.sin(math.tau * (i + 0.5) / 8) * r * 0.9)
        for i in range(8)
    ]
    table = [(x * 0.55, y * 0.55) for x, y in out]
    facets = " ".join(
        f"M{a:.1f},{b:.1f} L{c:.1f},{d:.1f}" for (a, b), (c, d) in zip(out, table, strict=True)
    )
    return [
        *lit(
            _poly(out),
            color,
            _line(facets, 1.4, stroke=_tint(color, 0.5)),
            _path(_poly(table), _tint(color, 0.35), 1.2, stroke=_tint(color, 0.6)),
        ),
        sheen_dot(r),
    ]


def robot(r: float, color: str, rng: random.Random) -> list[str]:
    """A jelly robot: a square head with an aerial, a body and stub arms and legs."""
    q = r * 0.95
    limbs = (
        (-0.7, 0.24, 0.16, 0.26),
        (0.7, 0.24, 0.16, 0.26),
        (-0.28, 0.86, 0.17, 0.2),
        (0.28, 0.86, 0.17, 0.2),
    )
    face = [_path(_disc(s * q * 0.2, -q * 0.5, q * 0.1, q * 0.1), "#ffffff", 1) for s in (-1, 1)]
    dial = _line(
        f"M{-q * 0.24:.1f},{q * 0.2:.1f} L{q * 0.24:.1f},{q * 0.2:.1f} M{-q * 0.24:.1f},{q * 0.42:.1f} L{q * 0.1:.1f},{q * 0.42:.1f}",
        2,
        stroke=_tint(color, 0.6),
    )
    return [
        _line(f"M0,{-q * 0.8:.1f} L0,{-q:.1f}", 2.6, "", _shade(color, 0.3)),
        *(p for x, y, w, h in limbs for p in _block(x * q, y * q, w * q, h * q, color)),
        *_block(0, q * 0.26, q * 0.52, q * 0.44, color),
        dial,
        *_block(0, -q * 0.5, q * 0.42, q * 0.3, color),
        *face,
    ]


def _block(x: float, y: float, w: float, h: float, color: str) -> list[str]:
    return [
        f'<g transform="translate({x:.1f} {y:.1f})">',
        *lit(_soft(w, h, min(w, h) * 0.35), color),
        "</g>",
    ]


def ring(r: float, color: str, rng: random.Random) -> list[str]:
    """A fizzy fruit ring, its hole showing the bag's shade, dusted with sour sugar."""
    q = r * 0.86
    hole = _path(_disc(0, 0, q * 0.36, q * 0.32), _shade(color, 0.55), 1, stroke=_shade(color, 0.5))
    return [*lit(_disc(0, 0, q, q * 0.9), color), hole, _dust(q, rng, 12)]


_FRUIT = ("#d8322e", "#f2a02b", "#f2d14b", "#5fa83c")
#: Kind -> its pieces, each with its colors (None: the record's own), and the half length drawn.
SWEETS: dict[str, tuple[tuple[tuple[Piece, str | None], ...], float]] = {
    "toffee": (((wrapped, None),), 27),
    "cola": (((cola_bottle, None),), 27),
    "mint": (((mint, None),), 21),
    "sherbet": (((drop, None),), 23),
    "citrus": (((drop, None), (drop, "#f2d14b")), 23),
    "gums": (((mint, "#d8322e"), (mint, "#f2a02b"), (mint, "#f2d14b"), (mint, "#5fa83c"), (mint, "#6e2a5c")), 20),
    "wine gums": (((gum, None), (gum, "#d8322e"), (gum, "#e8902b"), (gum, "#f0cf4a"), (gum, "#4f8f3a")), 23),
    "sour gums": (((sour_gum, None), (sour_gum, "#e8902b"), (sour_gum, "#f0cf4a"), (sour_gum, "#4f8f3a")), 23),
    "jellies": (((dome, None), *((dome, c) for c in _FRUIT)), 21),
    "grape": (((grape, None),), 24),
    "chews": (((wrapped, None),), 27),
    "tablet": (((tablet, None),), 23),
    "banana": (((banana, None),), 26),
    "sour banana": (((sour_banana, None), (sour_banana, "#f2d14b")), 26),
    "owl": (((owl, None), (owl, "#f2c14b"), (owl, "#8ab8e0")), 25),
    "star": (((star, "#f2c14b"), (star, "#5a8fd0"), (star, "#e0607a")), 25),
    "rose": (((rose, "#d2405a"), (rose, "#f08aa0")), 25),
    "duck": (((duck, "#f2cf3a"),), 26),
    "jewel": (((jewel, "#c8283c"), (jewel, "#2f6db5"), (jewel, "#2f9a5a"), (jewel, "#8a4ab0")), 23),
    "bubblegum": (((pea, "#f08ab4"), (pea, "#6ab0e0"), (pea, "#ffffff")), 20),
    "robot": (((robot, "#d8322e"), (robot, "#3f8fd0"), (robot, "#f2a02b"), (robot, "#5fa83c")), 27),
    "fizzy": (((ring, "#5ab0d8"), (ring, "#e0607a"), (ring, "#f2c14b")), 22),
    "treats": (((wrapped, None), (wrapped, "#7a4a9a"), (ring, "#7ab648"), (star, "#e07a1f")), 26),
}  # fmt: skip


def colored(rows: tuple[tuple[Piece, str | None], ...], base: str) -> Kinds:
    """``rows`` with the record's own color where a piece names none."""
    return tuple((draw, color or base) for draw, color in rows)
