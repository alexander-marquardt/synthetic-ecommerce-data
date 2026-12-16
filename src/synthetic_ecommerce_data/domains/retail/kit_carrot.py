"""A carrot product's own bunch: its roots, its tops and how they lie (gen#1387, slice 1).

Every carrot pack is three or more carrots, drawn as a bunch fitted whole to its room
(``kit_produce._fitted``). That fit undid #1311's size and shape levers, the carrot had no
leaf to vary and the fan took no seed, so every carrot product drew the same bunch in a hue
a few degrees apart. A carrot product now draws its own :class:`Look`, each field a hash of
its product id and never a random draw, so every SKU of a product shares it and adding a
product moves no other:

- the root: its girth (slim to stout), its length, how blunt its tip is and how far it bends;
- the top: a long feathery fern, a short trimmed tuft, a few stalks, or cut off, with its
  own height and spread;
- the arrangement: a fan tied at its tops, a row lying side by side, or a crossed pile, with
  its own opening and its turn on the sheet.

The bunch is spaced to the room's shape (:func:`spaced`), so a slim root's bunch still fills
#1111's floor: its roots lie closer, never farther apart than a root's width. A bunch that still
falls short is drawn at the first of :data:`STEPS` (wider roots, then a shorter top) that holds it
(``kit_produce._bunch``).

A kind the title names wins over the id (:data:`KIND_WORDS`): it sets the ranges the id picks
from, so two Chantenay products are still two different short, broad carrots. Rainbow carrots
are purple, yellow, white and orange roots, and baby carrots lie in a heap two to a tier, so
each is half as long on the sheet. The kind is read from the title's words, never named per
product.
"""

# ruff: noqa: E501 -- data rows read better whole (prototype only).

from __future__ import annotations

import dataclasses
import math
import re
import zlib
from typing import TypeVar

from synthetic_ecommerce_data.domains.retail import produce_variation, sheet_extent
from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    _highlight,
    _line,
    _path,
    _shade,
)
from synthetic_ecommerce_data.domains.retail.produce_variation import (
    SHINE_MARK,
    SPECK_MARK,
    Variation,
)

#: Where a root meets its top, in a carrot's own units: the point a bunch is tied and turned at.
CROWN = (200.0, 124.0)
LEAF = "#5aa24a"
#: The stub a cut-off top leaves on the root.
CUT = "#9cbf5c"
#: Rainbow carrots' roots: purple, yellow, white and orange, taken in turn from a product's first.
RAINBOW = ("#6a2c63", "#f0c234", "#efe3c2", "#e57a2a")

#: Fruit -> (title word, kind) in the order a title's words are tried: the first found wins.
KIND_WORDS = {
    "carrot": (
        ("rainbow", "rainbow"),
        ("chantenay", "chantenay"),
        ("baby", "baby"),
        ("large", "large"),
    ),
}
TOPS = ("fern", "tuft", "stalks", "none")
ARRANGEMENTS = ("fan", "row", "crossed")


@dataclasses.dataclass(frozen=True)
class Kind:
    """The ranges a kind's look is picked from. A girth is the root's width over the width that
    fills the room at the pack's count (:func:`width`); a length is in a carrot's own units; a
    tip is the tip's width over the root's."""

    girths: tuple[float, ...]
    lengths: tuple[float, ...]
    tips: tuple[float, ...]
    tops: tuple[str, ...]
    arrangements: tuple[str, ...]


#: A plain carrot runs from slim to stout; a kind keeps its own share of that range.
KINDS = {
    "": Kind(
        (1.0, 1.1, 1.2, 1.3, 1.4),
        (200.0, 220.0, 240.0, 260.0),
        (0.12, 0.22, 0.32),
        TOPS,
        ARRANGEMENTS,
    ),
    "rainbow": Kind(
        (1.0, 1.1, 1.2, 1.3), (200.0, 220.0, 240.0), (0.12, 0.22, 0.32), TOPS, ARRANGEMENTS
    ),
    "chantenay": Kind(
        (1.7, 1.85, 2.0),
        (120.0, 135.0, 150.0),
        (0.4, 0.5, 0.6),
        ("tuft", "stalks", "none", "fern"),
        ARRANGEMENTS,
    ),
    "baby": Kind(
        (1.05, 1.15, 1.25), (110.0, 125.0, 140.0), (0.35, 0.45, 0.55), ("none", "tuft"), ("heap",)
    ),
    "large": Kind(
        (1.5, 1.6, 1.7),
        (280.0, 300.0, 320.0),
        (0.1, 0.18),
        ("tuft", "stalks", "none"),
        ("fan", "row"),
    ),
}
#: A top's heights as a share of the root's length; a cut-off top has none.
TOP_HEIGHTS = {
    "fern": (0.4, 0.5, 0.6),
    "tuft": (0.12, 0.16, 0.2),
    "stalks": (0.2, 0.24, 0.28),
    "none": (0.0,),
}
#: How wide a top opens, in degrees, its outer stalks this far either side of upright.
TOP_SPREADS = (22.0, 34.0, 46.0)
#: How far a root's tip bends sideways, as a share of its length.
BENDS = (-0.08, -0.04, 0.0, 0.04, 0.08)
#: Arrangement -> its openings in degrees: how far a fan's outer roots splay, a row's roots
#: fan from parallel, a crossed pile's roots cross, a heap's tiers lie askew.
OPENINGS = {
    "fan": (12.0, 20.0, 28.0, 36.0),
    "row": (0.0, 6.0, 12.0),
    "crossed": (4.0, 8.0, 12.0),
    "heap": (0.0, 6.0, 12.0),
}
#: Arrangement -> how much stouter its roots are: a fan's hang tip down side by side and a
#: crossed pile's point either way, so their tapers leave more of the room empty than a row's;
#: a row's lie apart at their tips.
STOUT = {"fan": 1.3, "crossed": 1.1, "row": 1.05}
#: The (widening, share of its tops' height) steps a bunch is tried at, in order, until its roots
#: paint :data:`FILL` of the product area (``kit_produce``): most bunches hold it as drawn; a few
#: slender roots lying apart are widened, and a tall sparse top (stalks) is cut back last, as
#: widening alone stops helping once the bunch's own shape no longer fits the room.
STEPS = ((1.0, 1.0), (1.1, 1.0), (1.2, 1.0), (1.2, 0.8), (1.2, 0.65))
#: The share of the product area a bunch's roots are drawn to paint: the gen#1111 floor (0.5)
#: with a margin for the sampling grid.
FILL = 0.51
#: Kind -> the least a root is long for its width: a few roots fill the room by lying apart, not
#: by swelling into turnips.
SLENDER = {"": 2.4, "rainbow": 2.4, "large": 2.2, "chantenay": 1.6, "baby": 1.4}
#: How far a crossed pile's roots lie shifted toward their tips' ends, as a share of a length.
CROSS_SHIFT = 0.25
#: Arrangement -> the fewest roots it is laid of; fewer lie in a row. Three or four slender
#: roots in a fan leave the room's sides empty, and a heap of them is a pair and one alone.
FEWEST = {"fan": 5, "heap": 5}
#: The whole bunch's turn on the sheet, in degrees.
TILTS = (-14.0, -8.0, -3.0, 3.0, 8.0, 14.0)
#: The room's width over its height (``kit_produce.ROOM``), which a bunch is spaced to match.
ASPECT = 372.0 / 344.0
#: The crowns' spacing, as a share of a root's width: overlapping at the closest, never a gap.
SPACING = (0.5, 1.0)
#: The share of its stack's spacing a root's width is at a girth of 1.
OVERLAP = 0.8


@dataclasses.dataclass(frozen=True)
class Look:
    """One carrot product's bunch."""

    kind: str
    girth: float
    length: float
    tip: float
    bend: float
    top: str
    top_height: float
    top_spread: float
    arrangement: str
    opening: float
    tilt: float
    first: int  # the rainbow color its first root takes

    @property
    def thickness(self) -> tuple[float, float]:
        return self.girth, self.length

    @property
    def tops(self) -> tuple[str, float, float]:
        return self.top, self.top_height, self.top_spread if self.top != "none" else 0.0

    @property
    def lay(self) -> tuple[str, float, float]:
        return self.arrangement, self.opening, self.tilt


def kind_of(fruit: str, title: str) -> str:
    """The kind ``title`` names for ``fruit`` (``"rainbow"`` for "Crunchy Rainbow Carrots"), or
    ``""``: the first of the fruit's :data:`KIND_WORDS` that is a word of the title."""
    words = set(re.findall(r"[a-z]+", title.lower()))
    return next((kind for word, kind in KIND_WORDS.get(fruit, ()) if word in words), "")


_T = TypeVar("_T")


def _pick(seed: str, field: str, levels: tuple[_T, ...]) -> _T:
    return levels[zlib.crc32(f"{seed}:carrot:{field}".encode()) % len(levels)]


def look(seed: str, kind: str = "") -> Look:
    """Product ``seed``'s bunch, within ``kind``'s ranges: each field one hash of the id."""
    k = KINDS[kind]
    top = _pick(seed, "top", k.tops)
    lay = _pick(seed, "arrangement", k.arrangements)
    return Look(
        kind=kind,
        girth=_pick(seed, "girth", k.girths),
        length=_pick(seed, "length", k.lengths),
        tip=_pick(seed, "tip", k.tips),
        bend=_pick(seed, "bend", BENDS),
        top=top,
        top_height=_pick(seed, "top_height", TOP_HEIGHTS[top]),
        top_spread=_pick(seed, "top_spread", TOP_SPREADS),
        arrangement=lay,
        opening=_pick(seed, "opening", OPENINGS[lay]),
        tilt=_pick(seed, "tilt", TILTS),
        first=zlib.crc32(f"{seed}:carrot:first".encode()) % len(RAINBOW),
    )


def _tiers(lk: Look, count: int) -> int:
    """How many roots a bunch stacks across: every root, or a heap's tiers of two."""
    return (count + 1) // 2 if lk.arrangement == "heap" else count


def width(lk: Look, count: int) -> float:
    """A root's width in its own units: ``lk.girth`` times the width whose stack of ``count``,
    each :data:`OVERLAP` of its spacing, is as wide as the room's shape makes the bunch long."""
    along = lk.length * (1.0 + lk.top_height)
    if lk.arrangement == "heap":
        along *= 2  # two roots lie end to end in each tier
    elif lk.arrangement == "crossed":
        along += 2 * CROSS_SHIFT * lk.length  # each root lies shifted toward its tip's end
    across = along * ASPECT if lk.arrangement == "fan" else along / ASPECT
    w = (
        STOUT.get(lk.arrangement, 1.0)
        * lk.girth
        * across
        / (1 + (_tiers(lk, count) - 1) / OVERLAP)
        / OVERLAP
    )
    return min(w, lk.length / SLENDER[lk.kind])


def _pt(x: float, y: float) -> str:
    return f"{x:.4g},{y:.4g}"


def root(lk: Look, w: float, flip: float = 1.0) -> str:
    """The root's outline hanging from :data:`CROWN`: round shoulders ``w`` across, tapering over
    ``lk.length`` to a tip ``lk.tip`` of that across, bent ``flip`` times its bend."""
    cx, cy = CROWN
    h, t, n = w / 2, w * lk.tip / 2, lk.length
    b = lk.bend * n * flip
    top, sh = cy - h * 0.3, cy + h * 0.35
    return (
        f"M{_pt(cx - h, sh)} Q{_pt(cx - h, top)} {_pt(cx, top)} Q{_pt(cx + h, top)} {_pt(cx + h, sh)} "
        f"C{_pt(cx + h, cy + n * 0.45)} {_pt(cx + b * 0.6 + t + (h - t) * 0.7, cy + n * 0.8)} {_pt(cx + b + t, cy + n)} "
        f"Q{_pt(cx + b, cy + n + t * 1.6)} {_pt(cx + b - t, cy + n)} "
        f"C{_pt(cx + b * 0.6 - t - (h - t) * 0.7, cy + n * 0.8)} {_pt(cx - h, cy + n * 0.45)} {_pt(cx - h, sh)} Z"
    )


def _rings(lk: Look, w: float, flip: float) -> str:
    """The short lines across a root, on alternate sides, where its fine roots grew."""
    cx, cy = CROWN
    h, n = w / 2, lk.length
    out = []
    for i, s in enumerate((0.22, 0.38, 0.54, 0.7)):
        half = h * (1 - (1 - lk.tip) * s * s)  # about the root's half-width there
        x = cx + lk.bend * n * flip * s * s
        side = 1 if i % 2 else -1
        a, b = x + side * half * 0.9, x + side * half * 0.3
        out.append(f"M{_pt(a, cy + n * s)} L{_pt(b, cy + n * s + 2)}")
    return " ".join(out)


def _lobe(bx: float, by: float, angle: float, length: float, wide: float, teeth: int) -> str:
    """A leaf from (``bx``, ``by``) ``angle`` degrees off upright, ``length`` long and ``wide``
    across at its widest; ``teeth`` notches each side make it feathery, none a smooth blade."""
    a = math.radians(angle)
    ux, uy = math.sin(a), -math.cos(a)
    nx, ny = -uy, ux
    steps = max(4, 2 * teeth + 2)
    left, right = [], []
    for i in range(1, steps):
        s = i / steps
        half = wide / 2 * math.sin(math.pi * s) ** 0.8
        if teeth and i % 2:
            half *= 0.45
        px, py = bx + ux * length * s, by + uy * length * s
        left.append(_pt(px + nx * half, py + ny * half))
        right.append(_pt(px - nx * half, py - ny * half))
    tip = _pt(bx + ux * length, by + uy * length)
    return f"M{_pt(bx, by)} L{' L'.join(left)} L{tip} L{' L'.join(reversed(right))} Z"


def tops(lk: Look, w: float) -> list[str]:
    """The root's top above :data:`CROWN`: a fern, a tuft, a few stalks or a cut stub."""
    cx, cy = CROWN
    by = cy - w * 0.22
    h, sp = lk.top_height * lk.length, lk.top_spread
    if lk.top == "none":
        stub = (
            f"M{_pt(cx - w * 0.3, by + 4)} Q{_pt(cx, by - w * 0.2)} {_pt(cx + w * 0.3, by + 4)} Z"
        )
        return [_path(stub, CUT, LW_DETAIL)]
    if lk.top == "stalks":
        out = []
        for a in (-sp, -sp / 2, 0.0, sp / 2, sp):
            r = math.radians(a)
            tx, ty = cx + math.sin(r) * h, by - math.cos(r) * h
            out.append(
                _line(
                    f"M{_pt(cx, by)} Q{_pt(cx + math.sin(r) * h * 0.4, by - h * 0.6)} {_pt(tx, ty)}",
                    max(5.0, w * 0.16),
                    stroke=LEAF,
                )
            )
            for at, size in ((0.55, 0.7), (1.0, 1.0)):  # a leaflet half way up and one at the tip
                lx, ly = cx + math.sin(r) * h * at, by - h * at * math.cos(r)
                out.append(
                    _path(_lobe(lx, ly, a, h * 0.7 * size, h * 0.55 * size, 3), LEAF, LW_DETAIL)
                )
        return out
    count, wide, teeth = (5, h * 0.24, 5) if lk.top == "fern" else (5, max(h * 0.45, w * 0.2), 0)
    out = []
    ribs = []
    for i in range(count):
        a = -sp + 2 * sp * i / (count - 1)
        reach = h * (1.0 - 0.12 * abs(i - (count - 1) / 2))
        out.append(_path(_lobe(cx + a * w / 200, by, a, reach, wide, teeth), LEAF, LW_DETAIL))
        r = math.radians(a)
        ribs.append(
            f"M{_pt(cx, by)} L{_pt(cx + math.sin(r) * reach * 0.9, by - math.cos(r) * reach * 0.9)}"
        )
    if lk.top == "fern":
        out.append(_line(" ".join(ribs), 2.4, stroke=_shade(LEAF, 0.3)))
    return out


def paints(lk: Look, base: str, v: Variation, count: int) -> list[str]:
    """Each drawn root's paint, in drawing order: the product's shade of ``base``, or for
    rainbow carrots the rainbow's colors in turn from the product's first, each in its shade,
    so the first root drawn is the same color in every pack of the product."""
    if lk.kind != "rainbow":
        return [produce_variation.shade(base, v)] * count
    return [
        produce_variation.shade(RAINBOW[(lk.first + j) % len(RAINBOW)], v) for j in range(count)
    ]


def layout(lk: Look, count: int, gap: float) -> list[tuple[float, float, float]]:
    """``count`` roots as (dx, dy, turn) about :data:`CROWN`, back first, their crowns ``gap``
    apart and the whole turned by ``lk.tilt``: a fan hanging from its tops, a row lying side by
    side, a crossed pile pointing either way, or a heap two to a tier, crowns to the middle."""
    out: list[tuple[float, float, float]] = []
    mid = (count - 1) / 2
    op, n = lk.opening, lk.length
    if lk.arrangement == "fan":
        for i in range(count):
            u = i / (count - 1) - 0.5
            out.append(((i - mid) * gap, abs(u) * n * 0.08, -op * u))
        out.sort(key=lambda f: -abs(f[2]))  # the outer roots first, the middle one in front
    elif lk.arrangement == "row":
        for i in range(count):
            u = i / (count - 1) - 0.5
            out.append(((i % 2) * n * 0.08, (i - mid) * gap, 90.0 + op * u))
    elif lk.arrangement == "crossed":
        for i in range(count):
            side = 1.0 if i % 2 else -1.0  # each root lies across the next, crown at either end
            out.append(
                (side * n * CROSS_SHIFT, (i - mid) * gap, side * (90.0 - op * (0.5 + (i % 3) / 4)))
            )
    else:
        tiers = (count + 1) // 2
        for i in range(count):
            tier, side = i // 2, 1.0 if i % 2 else -1.0
            alone = i == count - 1 and count % 2  # the last of an odd heap lies in the middle
            x = 0.0 if alone else side * n * 0.12
            turn = (90.0 if alone else -90.0 * side) + (op if tier % 2 else -op)
            out.append((x + (tier % 2) * n * 0.1, (tier - (tiers - 1) / 2) * gap, turn))
    t = math.radians(lk.tilt)
    c, s = math.cos(t), math.sin(t)
    return [(x * c - y * s, x * s + y * c, turn + lk.tilt) for x, y, turn in out]


def _place(lay: list[tuple[float, float, float]], bodies: list[str]) -> str:
    px, py = CROWN
    return "".join(
        f'<g transform="translate({x:.4g} {y:.4g}) rotate({turn:.4g}) translate({-px:g} {-py:g})">{b}</g>'
        for (x, y, turn), b in zip(lay, bodies, strict=True)
    )


def spaced(lk: Look, count: int, w: float, bodies: list[str]) -> list[tuple[float, float, float]]:
    """The layout whose crowns' spacing, within :data:`SPACING` of ``w``, makes the bunch the
    room's shape: measured at the two ends of the range, the spacing between them that meets it."""
    lo, hi = SPACING[0] * w, SPACING[1] * w

    def off(gap: float) -> float:
        box = sheet_extent.reach(
            f'<svg xmlns="http://www.w3.org/2000/svg">{_place(layout(lk, count, gap), bodies)}</svg>'
        )
        assert box is not None
        return (box[2] - box[0]) - ASPECT * (box[3] - box[1])

    a, b = off(lo), off(hi)
    gap = hi if a == b else lo - a * (hi - lo) / (b - a)
    return layout(lk, count, min(hi, max(lo, gap)))


def bodies(
    lk: Look,
    count: int,
    base: str,
    gloss: str,
    v: Variation,
    step: tuple[float, float] = (1.0, 1.0),
) -> list[tuple[tuple[float, float, float], str]]:
    """Each root of the bunch, back first: its (dx, dy, turn) about :data:`CROWN` and its
    drawing, a top over a glossed root (#1311's shade, ring and highlight levers act on it).
    ``step``, one of :data:`STEPS`, widens every root past :func:`width` (and its
    :data:`SLENDER` cap) and cuts its tops' height: a bunch short of the fill floor is drawn so."""
    stout, top = step
    if count < FEWEST.get(lk.arrangement, 0):
        lk = dataclasses.replace(lk, arrangement="row")
    if top != 1.0:
        lk = dataclasses.replace(lk, top_height=round(lk.top_height * top, 3))
    w = width(lk, count) * stout
    colors = paints(lk, base, v, count)
    m = produce_variation.body_matrix(v, *CROWN)
    attrs = (
        f' data-root="{lk.girth:g} {lk.length:g} {w:.4g}" data-top="{lk.top} {lk.tops[1]:g} {lk.tops[2]:g}"'
        f' data-lay="{lk.arrangement} {lk.opening:g} {lk.tilt:g}"'
    )
    out = []
    for j in range(count):
        flip = -1.0 if j % 2 else 1.0
        outline = root(lk, w, flip)
        parts = produce_variation.vary(
            [
                _path(outline, colors[j], LW),
                _line(_rings(lk, w, flip), 1.6, SPECK_MARK),
                _highlight(
                    f"M{_pt(CROWN[0] - w * 0.28, CROWN[1] + w * 0.4)} Q{_pt(CROWN[0] - w * 0.3, CROWN[1] + lk.length * 0.3)} "
                    f"{_pt(CROWN[0] - w * 0.12, CROWN[1] + lk.length * 0.55)}",
                    max(3.0, w * 0.14),
                    0.4,
                    SHINE_MARK,
                ),
            ],
            v,
        )
        glossed = [
            parts[0],
            f'<path d="{outline}" fill="url(#{gloss})" stroke="none"/>',
            *parts[1:],
        ]
        out.append(f'<g{attrs}>{"".join(tops(lk, w))}<g transform="{m}">{"".join(glossed)}</g></g>')
    return list(zip(spaced(lk, count, w, out), out, strict=True))
