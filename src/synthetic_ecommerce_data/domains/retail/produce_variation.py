"""A fresh-produce product's own fruit: a natural variation seeded from its id (gen#1311, slice 2).

Every product of one fruit drew one fixed figure, so a grocery search for "orange" showed a grid of
the same orange in a few frames. Each product's fruit now moves within the fruit's natural range on
five levers (:data:`LEVERS`), each a hash of the product id and never a random draw. Every SKU of a
product shares its variation, and adding a product moves no other product's drawing:

- shade: the body color turned along its hue by up to :data:`HUES` degrees (an orange runs from
  yellow-orange to deep red-orange) and lightened or darkened by up to :data:`LIGHTS`. The dimples
  and the gloss are drawn from that color, so they follow it.
- size: :data:`SIZES`, up to 8% either way of the middle size. A pile already fills its product
  area to #1111's floor, so the smallest size is the figure as drawn and the rest are larger.
- shape: one axis over the other :data:`SQUASHES` (0.92 to 1.0), the other drawn longer so a
  squashed fruit fills as much, and a small lean (:data:`LEANS`). A hand, a bunch or a heap is
  fitted whole to its room (gen#1111, slice 3), which undoes a size and where a squash would only
  shrink it, so its fruit keep the motif's own size and shape (``kit_produce.arranged``).
- leaf and stem: none, one or two leaves (:data:`LEAVES`), their turn and size, and the stem's lean.
  This is what shows an angle on a round fruit, which a pack draws level (#884).
- surface: the dimples, seeds or eyes, each moved per product, and the highlight's place.

The levers are written once over the motifs, never per fruit. A motif marks its parts with a class
(``leaf``, ``stem``, ``speck``, ``shine``), and :func:`vary` acts on whichever marks it has. A
part's turning point is the first point of its path, where a leaf or a stem joins the fruit. A
motif with no leaf (a potato) varies on the other levers.
"""

from __future__ import annotations

import colorsys
import dataclasses
import math
import re
import zlib

#: The levels each lever takes. A level is one hash of the product id per lever, so two products
#: share a lever's level only by chance, and every step between levels is one the eye can see.
HUES = (-10.0, -7.0, -3.5, 0.0, 3.5, 7.0, 10.0)
LIGHTS = (-0.06, -0.03, 0.0, 0.03, 0.06)
SIZES = (0.92, 0.94, 0.96, 0.98, 1.0, 1.02, 1.04, 1.06, 1.08)
SQUASHES = (0.92, 0.94, 0.96, 0.98, 1.0)
AXES = ("x", "y")
LEANS = (-4.0, 0.0, 4.0)
LEAVES = (0, 1, 2)
#: A leaf droops toward the fruit by up to 24 degrees and is never larger than the motif's own,
#: so it never reaches past the fruit's room and shrinks the pile (gen#1111).
LEAF_TURNS = (0.0, 6.0, 12.0, 18.0, 24.0)
LEAF_SIZES = (0.7, 0.8, 0.9, 1.0)
STEM_LEANS = (-15.0, -10.0, -5.0, 0.0, 5.0, 10.0, 15.0)
#: The farthest a speck (a dimple, a seed, an eye) moves, and the highlight's places, in the
#: units of a fruit drawn on the 400-unit sheet; a smaller drawing passes its ``unit``.
SPECK_SHIFT = 9.0
SHINES = tuple((dx, dy) for dx in (-12.0, -4.0, 4.0, 12.0) for dy in (-10.0, -3.0, 3.0, 10.0))
#: The second of two leaves grows the other way from the same point, this much smaller.
SECOND_SIZE = 0.85

#: The marks a motif puts on its parts, as the ``extra`` attribute of a kit path.
LEAF_MARK, STEM_MARK = ' class="leaf"', ' class="stem"'
SPECK_MARK, SHINE_MARK = ' class="speck"', ' class="shine"'

#: Lever -> the fields of :class:`Variation` it sets.
LEVERS = {
    "shade": ("hue", "light"),
    "size": ("size",),
    "shape": ("squash", "axis", "lean"),
    "leaf": ("leaves", "leaf_turn", "leaf_size", "stem_lean"),
    "surface": ("speck", "shine"),
}


@dataclasses.dataclass(frozen=True)
class Variation:
    """One product's fruit: a level of every lever (:data:`LEVERS`)."""

    hue: float = 0.0
    light: float = 0.0
    size: float = 1.0
    squash: float = 1.0
    axis: str = "y"
    lean: float = 0.0
    leaves: int = 1
    leaf_turn: float = 0.0
    leaf_size: float = 1.0
    stem_lean: float = 0.0
    speck: int = 0
    shine: tuple[float, float] = (0.0, 0.0)


#: The figure as each motif draws it: no lever moved.
PLAIN = Variation()


def _pick(seed: str, field: str, levels: tuple):
    return levels[zlib.crc32(f"{seed}:{field}".encode()) % len(levels)]


def of(seed: str) -> Variation:
    """Product ``seed``'s variation: each field one hash of the id, never a random draw."""
    return Variation(
        hue=_pick(seed, "hue", HUES),
        light=_pick(seed, "light", LIGHTS),
        size=_pick(seed, "size", SIZES),
        squash=_pick(seed, "squash", SQUASHES),
        axis=_pick(seed, "axis", AXES),
        lean=_pick(seed, "lean", LEANS),
        leaves=_pick(seed, "leaves", LEAVES),
        leaf_turn=_pick(seed, "leaf_turn", LEAF_TURNS),
        leaf_size=_pick(seed, "leaf_size", LEAF_SIZES),
        stem_lean=_pick(seed, "stem_lean", STEM_LEANS),
        speck=zlib.crc32(f"{seed}:speck".encode()),
        shine=_pick(seed, "shine", SHINES),
    )


def shade(color: str, v: Variation) -> str:
    """``color`` turned ``v.hue`` degrees along its hue and lightened by ``v.light``."""
    r, g, b = (int(color[i : i + 2], 16) / 255 for i in (1, 3, 5))
    h, lum, s = colorsys.rgb_to_hls(r, g, b)
    h = (h + v.hue / 360) % 1.0
    lum = min(0.92, max(0.08, lum + v.light))
    return "#" + "".join(f"{round(c * 255):02x}" for c in colorsys.hls_to_rgb(h, lum, s))


_MARK = re.compile(r'class="(leaf|stem|speck|shine)"')
_FIRST = re.compile(r'd="M\s*(-?[\d.]+)[ ,](-?[\d.]+)')


def _base(part: str) -> tuple[float, float]:
    """Where a leaf or a stem joins the fruit: the first point of its path."""
    m = _FIRST.search(part)
    assert m, part
    return float(m[1]), float(m[2])


def _g(transform: str, part: str) -> str:
    return f'<g transform="{transform}">{part}</g>'


def vary(parts: list[str], v: Variation, unit: float = 1.0) -> list[str]:
    """``parts`` of one fruit with ``v``'s leaf, stem and surface levers applied to the parts a
    motif marks (``leaf``, ``stem``, ``speck``, ``shine``). ``unit`` scales the surface's moves
    for a fruit drawn smaller than the 400-unit sheet (a punnet's item)."""
    out: list[str] = []
    specks = 0
    for part in parts:
        mark = _MARK.search(part)
        kind = mark[1] if mark else None
        if kind == "leaf":
            bx, by = _base(part)
            for n in range(v.leaves):  # the second leaf grows the other way, drooping too
                turn = -v.leaf_turn if n else v.leaf_turn
                k = v.leaf_size * (SECOND_SIZE if n else 1.0)
                sx = -k if n else k
                out.append(
                    _g(f"rotate({turn:g} {bx:g} {by:g}) translate({bx:g} {by:g}) "
                       f"scale({sx:g} {k:g}) translate({-bx:g} {-by:g})", part)  # fmt: skip
                )
        elif kind == "stem":
            bx, by = _base(part)
            out.append(_g(f"rotate({v.stem_lean:g} {bx:g} {by:g})", part))
        elif kind == "speck":
            h = zlib.crc32(f"{v.speck}:{specks}".encode())
            specks += 1
            dx = ((h % 1000) / 999 * 2 - 1) * SPECK_SHIFT * unit
            dy = (((h >> 10) % 1000) / 999 * 2 - 1) * SPECK_SHIFT * unit
            out.append(_g(f"translate({dx:.3g} {dy:.3g})", part))
        elif kind == "shine":
            dx, dy = v.shine
            out.append(_g(f"translate({dx * unit:.3g} {dy * unit:.3g})", part))
        else:
            out.append(part)
    return out


def body_matrix(v: Variation, cx: float, cy: float) -> str:
    """The ``matrix`` that draws a fruit centered on (``cx``, ``cy``) at ``v``'s size and shape,
    about its center: ``v.size`` over the smallest size, so the smallest product's fruit is the
    figure as the motif draws it and still fills its product area (gen#1111); its width over its
    height (or its height over its width, by ``v.axis``) ``v.squash``, the other axis drawn longer
    so no axis is drawn shorter than the figure; and leaned ``v.lean`` degrees."""
    k = v.size / SIZES[0]
    sx, sy = (k, k / v.squash) if v.axis == "x" else (k / v.squash, k)
    a, c, d = sx, sx * math.tan(math.radians(v.lean)), sy
    e, f = cx - (a * cx + c * cy), cy - d * cy
    return f"matrix({a:.4g} 0 {c:.4g} {d:.4g} {e:.4g} {f:.4g})"
