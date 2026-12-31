"""The notions of the sewing and knitting range for the retail drawing kit (gen#1118, cut 3).

==============  =============================================  =============================
shape           draws                                          params
==============  =============================================  =============================
sewing_needles  a needle book in the SKU's color, its felt     needle_kind (sharps,
                page holding a row of steel needles: medium    embroidery, tapestry,
                needles with a round eye (sharps), the same    quilting)
                with a long eye (embroidery), fewer thick
                ones with a large eye (tapestry), or more
                short ones (quilting)
sewing_pins     a pin card with two rows of steel pins, the    head (ball head, glass head,
                heads in the SKU's color: small round heads,   flat head)
                larger round heads that shine (glass), or
                flat discs
embroidery_kit  a wooden hoop holding the fabric, its motif    kit_type (cross stitch,
                worked in the SKU's floss color: a grid of     stamped), design (floral,
                crosses (cross stitch) or a filled satin       heart)
                stitch shape (stamped); a flower or a heart,
                and two skeins of the floss below
==============  =============================================  =============================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a needle's kind, a pin's head or a kit's motif draws what it states (gen#512).
"""

from __future__ import annotations

import itertools
import math

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    PAPER,
    Fill,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_sewing_tools import _needle_d
from synthetic_ecommerce_data.domains.retail.kit_sports import _label
from synthetic_ecommerce_data.domains.retail.sewing_light import (
    LIGHT,
    STEEL_EDGE,
    box,
    cast,
    disc,
    lit,
    steel,
    threads,
    wash,
)

#: The light wood of an embroidery hoop.
WOOD = "#d9b382"
#: The linen an embroidery kit's motif is worked on.
LINEN = "#f4efe3"
#: The undyed felt of a needle book's page.
FELT = "#efe6d2"

#: A needle kind's look: how many needles the page holds, their length, thickness and eye length.
KINDS = {
    "sharps": (5, 180, 8.0, 4.0),
    "embroidery": (5, 180, 8.0, 11.0),
    "tapestry": (4, 194, 13.0, 13.0),
    "quilting": (7, 116, 7.0, 3.5),
}


def _felt(x0: float, y0: float, x1: float, y1: float) -> list[str]:
    """A felt page: its pinked edge, and the short fibers that lie every way on its face."""
    tooth, d = 8.0, f"M{x0:g},{y0:g}"
    across, down = round((x1 - x0) / tooth), round((y1 - y0) / tooth)
    d += "".join(f" l{tooth / 2:g},-4 l{tooth / 2:g},4" for _ in range(across))
    d += "".join(f" l4,{tooth / 2:g} l-4,{tooth / 2:g}" for _ in range(down))
    d += "".join(f" l{-tooth / 2:g},4 l{-tooth / 2:g},-4" for _ in range(across))
    d += "".join(f" l-4,{-tooth / 2:g} l4,{-tooth / 2:g}" for _ in range(down)) + " Z"
    fibers = " ".join(
        f"M{x0 + 6 + (i * 37) % (x1 - x0 - 16):g},{y0 + 6 + (i * 61) % (y1 - y0 - 14):g} "
        f"q{3 - i % 7},{i % 5 - 4} {6 - i % 11},{i % 9 - 4}"
        for i in range(150)
    )
    return [cast(d), *lit(d, FELT, "face", 1.0), threads(fibers, _shade(FELT, 0.3), 0.9, 0.6)]


def sewing_needles(
    paint: str, fill: Fill, label: str | None, needle_kind: str = "sharps"
) -> list[str]:
    """A needle book in the SKU's color, stitched round its edge and closed by a steel snap, open
    on its felt page: a row of polished steel needles, point down, tucked under a felt strap.
    ``needle_kind`` sets the row: five medium needles with a round eye (sharps), the same with a
    long eye (embroidery), four thick, long ones with a large eye (tapestry) or seven short ones
    (quilting)."""
    count, length, width, eye = KINDS.get(needle_kind, KINDS["sharps"])
    cover, flap = box(60, 40, 280, 320, 14), box(60, 40, 280, 56, 14)
    seam = threads(box(70, 50, 260, 300, 8), _tint(fill.base, 0.55), 2.2).replace(
        "/>", ' stroke-dasharray="8 6"/>'
    )
    out = [
        LIGHT,
        ground_shadow.ellipse(200, 362, 146, 9),
        *lit(cover, paint, "face", 3.0),
        seam,
        *_felt(92, 116, 308, 332),
    ]
    step = 172 / max(count - 1, 1)
    top = 126 if length > 150 else 164
    strap = box(92, top + length * 0.52, 216, 22, 4)
    for i in range(count):
        x = 114 + step * i
        shaft = _needle_d(x, top, x, top + length, width)
        out += [cast(shaft, 5, 3, 0.26), steel(shaft)]
        out.append(_path(disc(x, top + 5 + eye, width * 0.24, eye), "#2b2f36", 0))
    out += [cast(strap, 0, 4), *lit(strap, FELT, "roll", 1.0)]
    out += [cast(flap, 0, 6, 0.28), *lit(flap, _shade(fill.base, 0.2), "roll")]
    snap = disc(200, 74, 12, 12)
    out += [cast(snap, 2, 3), steel(snap), wash(snap, "ball")]
    return _label(out, label)


def _head(kind: str, x: float, y: float, paint: str, fill: Fill) -> list[str]:
    """A pin's head in the SKU's color, lit as what it is made of, over the shadow it throws."""
    if kind == "flat head":
        rim = f"M{x - 15:g},{y:g} v4 a15,6 0 0 0 30,0 v-4 Z"
        return [cast(disc(x, y + 3, 15, 6), 4, 4), _path(rim, _shade(fill.base, 0.35), 1.0),
                *lit(disc(x, y, 15, 6), paint, "ball", 1.0)]  # fmt: skip
    r = 14 if kind == "glass head" else 10
    ball = disc(x, y, r, r)
    out = [cast(ball), *lit(ball, paint, "ball", 1.0)]
    if kind == "glass head":  # glass mirrors the window, and lets light through to its far side
        out.append(f'<ellipse cx="{x - 4.5:g}" cy="{y - 5:g}" rx="4" ry="2.8" fill="#ffffff"/>')
        out.append(threads(f"M{x - 5:g},{y + 9:g} Q{x + 6:g},{y + 11:g} {x + 9:g},{y + 2:g}",
                           _tint(fill.base, 0.6), 2, 0.8))  # fmt: skip
    return out


def sewing_pins(paint: str, fill: Fill, label: str | None, head: str = "ball head") -> list[str]:
    """A pin card holding two rows of polished steel pins, each run under a raised paper ridge
    and throwing its shadow on the card. Their heads are in the SKU's color: a small round head
    (ball head), a larger round head that shines (glass head) or a flat disc (flat head). The
    ridges and the band at the card's foot are printed in the same color."""
    card, band = box(56, 48, 288, 304, 10), box(56, 296, 288, 56, 10)
    out = [LIGHT, ground_shadow.ellipse(200, 354, 150, 9), *lit(card, PAPER, "face", 3.0)]
    for row_top in (80, 188):
        ridge = box(58, row_top + 62, 284, 22, 3)
        xs = [92 + 43.2 * i for i in range(6)]
        for x in xs:
            shaft = _needle_d(x, row_top, x, row_top + 92, 4.4)
            out += [cast(shaft, 5, 3, 0.24), steel(shaft)]
        out += [cast(ridge, 0, 4), *lit(ridge, _tint(fill.base, 0.7), "roll")]
        for x in xs:
            out += _head(head, x, row_top, paint, fill)
    out += lit(band, paint, "roll")
    return _label(out, label)


#: A motif as rows of a cross stitch chart, ``X`` a stitch.
CHARTS = {
    "heart": (
        ".XX...XX.",
        "XXXX.XXXX",
        "XXXXXXXXX",
        "XXXXXXXXX",
        ".XXXXXXX.",
        "..XXXXX..",
        "...XXX...",
        "....X....",
    ),  # fmt: skip
    "floral": (
        "...XXX...",
        "..XXXXX..",
        "XX.XXX.XX",
        "XXXX.XXXX",
        "XX.XXX.XX",
        "..XXXXX..",
        "...XXX...",
        "....X....",
        "....X....",
    ),  # fmt: skip
}


def _cross_stitch(paint: str, fill: Fill, motif: str) -> list[str]:
    """The motif in crosses of floss: each lies on its shadow, its upper strand over its lower."""
    chart = CHARTS.get(motif, CHARTS["floral"])
    cell, x0, y0 = 18, 119, 172 - 9 * len(chart)
    under, over, shine = [], [], []
    for r, line in enumerate(chart):
        for c, ch in enumerate(line):
            if ch == "X":
                x, y = x0 + c * cell, y0 + r * cell
                under.append(f"M{x + 3},{y + 3} l12,12")
                over.append(f"M{x + 15},{y + 3} l-12,12")
                shine.append(f"M{x + 12},{y + 4.5} l-7,7")
    return [
        threads(" ".join(under + over), "#000000", 5.4, 0.22).replace(
            "/>", ' transform="translate(1.6 2.4)"/>'
        ),
        threads(" ".join(under), _shade(fill.base, 0.3), 5),
        threads(" ".join(over), paint, 5),
        threads(" ".join(shine), _tint(fill.base, 0.55), 1.3, 0.85),
    ]


#: The outline of the stamped heart.
HEART = (
    "M200,250 C120,196 104,148 132,120 C156,98 190,108 200,136 C210,108 244,98 268,120 "
    "C296,148 280,196 200,250 Z"
)


def _heart_chords(step: float) -> list[tuple[float, float, float]]:
    """``(x, top, bottom)`` of the heart at each upright a satin stitch runs down."""
    curves = [((200, 250), (120, 196), (104, 148), (132, 120)),
              ((132, 120), (156, 98), (190, 108), (200, 136))]  # fmt: skip
    pts = []
    for p in curves:
        for k in range(41):
            t = k / 40
            w = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3)
            at = [sum(a * q[i] for a, q in zip(w, p, strict=True)) for i in (0, 1)]
            pts.append((at[0], at[1]))
    out, x = [], 126.0
    while x < 200:
        ys = [
            y0 + (x - x0) / (x1 - x0) * (y1 - y0)
            for (x0, y0), (x1, y1) in itertools.pairwise(pts)
            if min(x0, x1) <= x < max(x0, x1)
        ]
        out += [(x, min(ys), max(ys)), (400 - x, min(ys), max(ys))]
        x += step
    return out


def _satin(lines: list[str], fill: Fill) -> list[str]:
    """Satin stitches laid side by side: every other one catches the light."""
    return [
        threads(" ".join(lines[::2]), _shade(fill.base, 0.35), 1.4, 0.7),
        threads(" ".join(lines[1::2]), _tint(fill.base, 0.45), 1.4, 0.7),
    ]


def _stamped(paint: str, fill: Fill, motif: str) -> list[str]:
    """The motif filled with satin stitch, raised off the linen: a heart, or a flower whose
    petals are stitched outward from its center."""
    if motif == "heart":
        lines = [f"M{x:.1f},{y0 + 3:.1f} L{x:.1f},{y1 - 3:.1f}"
                 for x, y0, y1 in sorted(_heart_chords(3.7))]  # fmt: skip
        return [cast(HEART), _path(HEART, paint, 2.0), *_satin(lines, fill), wash(HEART, "ball")]
    stem = "M200,190 C196,224 204,250 200,280"
    out = [
        threads(stem, "#000000", 6, 0.2).replace("/>", ' transform="translate(3 3)"/>'),
        threads(stem, _shade(fill.base, 0.35), 6),
        threads(stem, _tint(fill.base, 0.4), 1.4, 0.7),
    ]
    for cx, cy in ((200, 118), (240, 150), (226, 196), (174, 196), (160, 150)):
        petal = disc(cx, cy, 30, 30)
        toward = math.atan2(cy - 160, cx - 200)
        sx, sy = cx - 27 * math.cos(toward), cy - 27 * math.sin(toward)
        ends = [toward + math.radians(a) for a in range(-105, 106, 14)]
        lines = [f"M{sx:.1f},{sy:.1f} L{cx + 27 * math.cos(a):.1f},{cy + 27 * math.sin(a):.1f}"
                 for a in ends]  # fmt: skip
        out += [cast(petal, 3, 4), _path(petal, paint), *_satin(lines, fill), wash(petal, "ball")]
    eye = disc(200, 160, 18, 18)
    return out + [cast(eye, 2, 3), *lit(eye, _shade(fill.base, 0.3), "ball")]


def _skein(x: float, y: float, paint: str, fill: Fill) -> list[str]:
    """A skein of the floss: its strands side by side, held by a paper band."""
    body, band = box(x, y, 84, 30, 13), box(x + 30, y - 2, 24, 34, 3)
    strands = [f"M{x + 4 + abs(k - 2.5) * 1.6:.1f},{y + 4 + k * 4.4:.1f} "
               f"q38,{3 - k} {76 - abs(k - 2.5) * 3.2:.1f},0" for k in range(6)]  # fmt: skip
    return [_path(body, paint, 2.0), *_satin(strands, fill), wash(body, "roll"),
            cast(band, 3, 0), *lit(band, PAPER, "roll")]  # fmt: skip


def _grain_line(r: float, a: float) -> str:
    """One streak of grain round the hoop from angle ``a``, as two curves: an arc command
    reads to :func:`motifs.drawn_box` as its whole circle, far outside the sheet."""

    def at(turn: float, radius: float = r) -> str:
        return f"{200 + radius * math.cos(a + turn):.1f},{180 + radius * math.sin(a + turn):.1f}"

    control = r / math.cos(0.155)
    return f"M{at(0)} Q{at(0.155, control)} {at(0.31)} Q{at(0.465, control)} {at(0.62)}"


def _hoop() -> list[str]:
    """The wooden hoop, its grain running round it, and the linen stretched in it, thread by
    thread, under the hoop's own shadow."""
    ring, cloth = disc(200, 180, 156, 156), disc(200, 180, 140, 140)
    grain = " ".join(
        _grain_line(r, 0.4 * k + 0.9 * j)
        for k, r in enumerate((144, 147, 150, 153))
        for j in range(7)
    )
    weave = []
    for off in range(-133, 134, 7):
        half = math.sqrt(138**2 - off**2)
        weave.append(f"M{200 + off},{180 - half:.1f} v{2 * half:.1f}")
        weave.append(f"M{200 - half:.1f},{180 + off} h{2 * half:.1f}")
    return [
        *lit(ring, WOOD, "face", 3.0),
        threads(grain, _shade(WOOD, 0.35), 1.1, 0.7),
        _path(cloth, LINEN, LW_DETAIL),
        threads(" ".join(weave), _shade(LINEN, 0.2), 1.0, 0.6),
        wash(cloth, "dome"),
        threads("M66,166 A135,135 0 0 1 300,90", "#000000", 7, 0.13),
    ]


def embroidery_kit(
    paint: str,
    fill: Fill,
    label: str | None,
    kit_type: str = "cross stitch",
    design: str = "floral",
) -> list[str]:
    """An embroidery kit: a wooden hoop with its steel screw holding the woven linen, and the
    motif worked on it in the SKU's floss color, a grid of crosses (``cross stitch``) or a satin
    stitched shape (``stamped``); ``design`` is a flower or a heart. Two skeins of the floss lie
    below the hoop."""
    screw = box(186, 12, 28, 30, 3)
    out = [
        LIGHT,
        ground_shadow.ellipse(200, 362, 120, 8),
        steel(screw),
        threads("M188,18 h24 M188,23 h24 M188,28 h24", STEEL_EDGE, 1.2, 0.8),
        *_hoop(),
    ]
    if kit_type == "cross stitch":
        out += _cross_stitch(paint, fill, design)
    else:
        out += _stamped(paint, fill, design)
    for x in (96, 220):
        out += _skein(x, 330, paint, fill)
    return _label(out, label)


SHAPES = {
    "sewing_needles": sewing_needles,
    "sewing_pins": sewing_pins,
    "embroidery_kit": embroidery_kit,
}
register(SHAPES)
