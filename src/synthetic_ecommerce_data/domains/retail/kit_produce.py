"""Loose and packed fruit drawn as several fruits, the count from the record (gen#125).

A pack of produce is drawn as a pile of fruits (``loose``), in a net or in a
clear bag. :func:`fruit_count` turns the record's pack count or net weight into
the number drawn, and each fruit's small offset and turn come from a hash of
the product's id (:func:`jitter`), never from a random draw, so a drawing is
the same on every build and two products' piles differ.

The pile fills its picture (gen#1111): each layout in :data:`PILES` gives its
fruits one size, and every fruit is drawn to the same painted area at that
size whatever its own shape's size, so a pile covers more than half the product
area the house style frames. Each fruit carries a gloss (a highlight up-left, a
shade down-right) and the pile stands on a ground shadow, so it reads as round.

Each SKU draws its own pack (:func:`sku_pile`): a Single is one fruit lying loose, a 4 pack is 4
in a net, and a weight is a clear bag of as many as it holds, so a line's packs are three
pictures, not its first pack's pile three times (gen#1111). A line's weights are counted together
(:func:`weight_counts`), so 250 g, 500 g and 1 kg of grapes, each more than 7 grapes, are three
heaps, not one 7-grape bag three times (gen#1111, slice 5).

Three or more long fruits are not laid out in :data:`PILES`, whose grid only a round fruit fills:
bananas hang from one crown as a hand and cherry pairs lie in a heap (:data:`ARRANGE`), each
fitted to the room (gen#1111, slice 3); carrots lie as the product's own bunch of its kind
(:mod:`kit_carrot`, :func:`_bunch`, gen#1387). A potato or onion pile is the product's own body,
skin and lay of its kind (:mod:`kit_pile_look`, :func:`_looked`, gen#1387, slice 2).
"""

# ruff: noqa: E501 -- SVG literals and data rows read better whole (prototype only).

from __future__ import annotations

import dataclasses
import functools
import math
import re
import zlib

from synthetic_ecommerce_data.domains.retail import (
    kit_carrot,
    kit_motifs,  # registers carrot and cherries, drawn in a pile
    kit_pile_look,
    produce_variation,
    sheet_cover,
    sheet_extent,
)
from synthetic_ecommerce_data.domains.retail.house_styles import TURN_AREA
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _draw,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    register,
)
from synthetic_ecommerce_data.domains.retail.produce_variation import (
    SHINE_MARK,
    SPECK_MARK,
    STEM_MARK,
    Variation,
)

#: Fruit -> (the kit shape that draws one, its typical weight in grams).
FRUIT = {
    "orange": ("orange", 200),
    "clementine": ("orange", 85),
    "lemon": ("lemon", 110),
    "apple": ("apple", 170),
    "lime": ("lemon", 70),
    "strawberry": ("strawberry", 20),
    "grapefruit": ("orange", 350),
    "mandarin": ("orange", 80),
    "satsuma": ("orange", 80),
    "raspberry": ("strawberry", 5),
    "blueberry": ("orange", 2),
    "blackberry": ("strawberry", 8),
    "grape": ("orange", 5),
    "tomato": ("tomato", 100),
    "onion": ("onion", 150),
    "potato": ("potato", 180),
    "carrot": ("carrot", 70),
    "banana": ("banana", 120),
    "cherry": ("cherries", 10),
}
MIN_FRUIT, MAX_FRUIT = 3, 7
PACKS = ("loose", "net", "bag")

#: Count -> (the fruits' centers, back row first so nearer fruits overlap farther ones; the
#: size each fruit is drawn at; the widest and tallest one fruit may be). One fruit stands
#: level and fills the product area; a pile overlaps its fruits so it fills it too (gen#1111).
PILES = {
    1: (((200, 196),), 330, (362, 326)),
    2: (((132, 214), (268, 184)), 240, (290, 290)),
    3: (((200, 134), (126, 252), (274, 252)), 204, (240, 240)),
    4: (((134, 138), (266, 138), (134, 258), (266, 258)), 186, (222, 222)),
    5: (((140, 126), (260, 126), (88, 250), (200, 262), (312, 250)), 168, (200, 200)),
    6: (((90, 126), (200, 116), (310, 126), (90, 252), (200, 264), (310, 252)), 158, (190, 190)),
    7: (
        ((140, 104), (260, 104), (82, 200), (200, 194), (318, 200), (140, 286), (260, 286)),
        142,
        (174, 174),
    ),
}
#: Count -> its layout, as :data:`PILES`, for more than 7: only a kind whose one fruit is small
#: (baby potatoes, shallots) draws so many (``kit_pile_look.Kind.most``, gen#1387, slice 2).
SMALL_PILES = {
    8: (
        (
            (90, 112),
            (200, 108),
            (310, 112),
            (145, 200),
            (255, 200),
            (90, 288),
            (200, 292),
            (310, 288),
        ),
        134,
        (164, 164),
    ),
    9: (
        (
            (90, 104),
            (200, 100),
            (310, 104),
            (90, 200),
            (200, 200),
            (310, 200),
            (90, 296),
            (200, 300),
            (310, 296),
        ),
        128,
        (156, 156),
    ),
    10: (
        (
            (100, 106),
            (200, 102),
            (300, 106),
            (62, 200),
            (154, 200),
            (246, 200),
            (338, 200),
            (100, 294),
            (200, 298),
            (300, 294),
        ),
        122,
        (148, 148),
    ),
}
#: A pair of fruits wider than tall (lemons, limes), one above the other.
PAIR_WIDE = (((196, 124), (204, 256)), 300, (330, 240))
#: The painted area each fruit is drawn to, as a share of its size squared: a round fruit's.
AREA = 0.72
#: Shape -> how much wider it is drawn than its own proportions: a carrot in a pile reads as
#: a chunky root and an onion as a round bulb, where at their own width a bunch of thin roots
#: or tall bulbs leaves the picture empty.
STRETCH = {"carrot": 1.8, "onion": 1.3}
#: Shape -> how much farther than a round fruit it may reach: a long or forked fruit (a banana,
#: a carrot, a pair of cherries) paints less of its box, so one or two alone are drawn longer to
#: paint as much; three or more are drawn in their :data:`ARRANGE` layout instead.
REACH = {"banana": 1.6, "carrot": 1.6, "cherries": 1.4}
#: The box the whole pile stays inside: the sheet, less a margin for the outline and the turn.
ROOM = (14.0, 20.0, 386.0, 364.0)
#: The gloss each fruit carries over its body: light up-left, shade down-right, so it reads round.
GLOSS = (
    '<radialGradient id="{0}" cx=".34" cy=".3" r=".78">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".6"/>'
    '<stop offset=".3" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".3"/></radialGradient>'
)
_SVG = '<svg xmlns="http://www.w3.org/2000/svg">{}</svg>'


def tomato(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A tomato (gen#445): a flattened round with a star-shaped green calyx."""
    calyx = (
        "M200,138 L176,112 L194,124 L200,96 L208,124 L228,110 L212,138 L236,148 L200,152 L164,148 Z"
    )
    return [
        _path(
            "M96,216 C96,150 150,136 200,148 C250,136 304,150 304,216 C304,290 250,324 200,324 C150,324 96,290 96,216 Z",
            paint,
        ),
        _path(calyx, "#5aa24a", 2, STEM_MARK),
        _highlight("M122,192 Q130,166 160,154", 9, 0.45, SHINE_MARK),
    ]


def onion(paint: str, fill: Fill, label: str | None) -> list[str]:
    """An onion (gen#445): a bulb drawn up to a dry tip, with a root tuft and papery lines."""
    bulb = "M200,70 Q214,110 252,140 Q316,196 296,264 Q270,330 200,330 Q130,330 104,264 Q84,196 148,140 Q186,110 200,70 Z"
    return [
        _path(bulb, paint),
        _line("M200,86 Q150,200 176,326 M200,86 Q250,200 224,326 M200,86 Q200,200 200,328", 1.6),
        _line("M178,330 L168,350 M200,330 L200,352 M222,330 L234,350", 2),
        _highlight("M130,214 Q136,176 168,150", 8, 0.4, SHINE_MARK),
    ]


def potato(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A potato (gen#445): an uneven oval with a few eyes."""
    body = "M92,226 Q88,170 150,148 Q210,126 270,150 Q322,176 308,238 Q296,302 224,314 Q150,326 106,286 Q94,262 92,226 Z"
    eyes = ((150, 214), (214, 188), (262, 236), (188, 270), (126, 262))
    return [
        _path(body, paint),
        *[
            f'<path d="M{x - 7},{y} Q{x},{y - 5} {x + 7},{y}" fill="none" stroke="{INK}" stroke-width="1.6"{SPECK_MARK}/>'
            for x, y in eyes
        ],
        _highlight("M124,196 Q136,170 172,160", 9, 0.4, SHINE_MARK),
    ]


def banana(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A banana (gen#445): a crescent with a stalk at one end and a dark tip at the other."""
    body = "M92,150 Q112,296 252,326 Q304,334 326,290 Q250,300 190,244 Q146,196 140,124 Z"
    return [
        _path(body, paint),
        _path("M92,150 L100,106 L138,100 L140,124 Z", "#8a8a4a", 2, STEM_MARK),
        _path("M300,320 Q316,316 326,290 Q312,300 300,320 Z", "#3a3a2a", 2),
        _line("M130,150 Q160,270 270,312", 1.6),
        _highlight("M120,170 Q140,250 210,292", 7, 0.4, SHINE_MARK),
    ]


register({"tomato": tomato, "onion": onion, "potato": potato, "banana": banana})


def _layout(count: int) -> tuple[tuple[tuple[float, float], ...], float, tuple[float, float]]:
    """``count``'s layout: :data:`PILES`, or :data:`SMALL_PILES` past 7."""
    return PILES.get(count) or SMALL_PILES[count]  # type: ignore[return-value]


def fruit_count(
    fruit: str, grams: float | None = None, count: int | None = None, kind: str = ""
) -> int:
    """How many fruits a pack shows: its count (a Single is one fruit, gen#1111), else its
    weight over one fruit's, in 3-7; no pack draws more than 7. One fruit of a ``kind`` the
    title names weighs its own (a baby potato less, a Spanish onion more, gen#1387), and a kind
    whose fruit is small draws up to its own most (``kit_pile_look.most``)."""
    if fruit not in FRUIT:
        raise ValueError(f"unknown fruit {fruit!r}; one of {sorted(FRUIT)}")
    top = kit_pile_look.most(fruit, kind, MAX_FRUIT)
    if count is not None:
        return max(1, min(top, count))
    if grams is None:
        raise ValueError("a produce pack states its count or its weight")
    one = kit_pile_look.grams(fruit, kind, FRUIT[fruit][1])
    least = kit_pile_look.fewest(fruit, kind, MIN_FRUIT)
    return max(least, min(top, round(grams / one)))


_COUNT_PACK = re.compile(r"\d+ pack")
_WEIGHT_PACK = re.compile(r"\d+(?:\.\d+)?k?g")


def pack_form(pack_size: str) -> str:
    """The form a pack of fruit is drawn in, from its ``pack_size``: a Single lies loose, a
    count ("4 pack") comes in a net and a weight ("1kg", "500g") in a clear bag (gen#1111)."""
    if pack_size == "Single":
        return "loose"
    if _COUNT_PACK.fullmatch(pack_size):
        return "net"
    if _WEIGHT_PACK.fullmatch(pack_size):
        return "bag"
    raise ValueError(f"no produce form for pack {pack_size!r}")


#: How many fewer fruits a weight draws per halving of its weight, below its line's largest, where
#: its own count reaches :data:`MAX_FRUIT` (gen#1111, slice 5).
FEWER_PER_HALVING = 2


def weight_counts(
    fruit: str, grams: tuple[float, ...] | list[float], kind: str = ""
) -> dict[float, int]:
    """Each of a line's weights -> the count it draws, a larger weight always more (gen#1111).

    A weight draws its own count (:func:`fruit_count`). Where that count reaches
    :data:`MAX_FRUIT` (250 g of grapes is 50), it draws :data:`FEWER_PER_HALVING` fewer per
    halving below the line's largest weight instead; and every weight draws at least one fewer
    than the next size up, in 3-7. A line of one weight draws its own count. One fruit of
    ``kind`` weighs its own (:func:`fruit_count`)."""
    top = max(grams)
    most = fruit_count(fruit, top, kind=kind)
    one = kit_pile_look.grams(fruit, kind, FRUIT[fruit][1])
    least = kit_pile_look.fewest(fruit, kind, MIN_FRUIT)
    most_n = kit_pile_look.most(fruit, kind, MAX_FRUIT)
    out: dict[float, int] = {}
    above = most_n + 1
    for g in sorted(set(grams), reverse=True):
        n = fruit_count(fruit, g, kind=kind)
        if g / one >= most_n:  # its own count reaches its most, or is clamped to it
            n = min(n, round(most - FEWER_PER_HALVING * math.log2(top / g)))
        above = out[g] = max(least, min(n, above - 1))
    return out


def sku_pile(fruit: str, seed: str, pack: dict, weights: tuple | list = (), kind: str = "") -> dict:
    """The pile ``pack`` (a SKU's ``pack_size`` with its ``net_weight_g`` or ``units_per_pack``)
    draws: its own form and count, so each pack of a line is its own picture (gen#1111).
    ``weights`` are the ``net_weight_g`` of every pack of its line: a weight is counted with
    them (:func:`weight_counts`). ``kind`` is the kind its title names (``kit_pile_look.kind_of``)."""
    grams = pack.get("net_weight_g")
    count = None if grams else pack["units_per_pack"]
    if grams and grams in weights:
        count = weight_counts(fruit, weights, kind)[grams]
        grams = None
    return pile_params(fruit, seed, pack_form(pack["pack_size"]), grams, count, kind)


def jitter(seed: str, i: int) -> tuple[float, float, float]:
    """Fruit ``i``'s (dx, dy, turn) for product ``seed``: a hash, never random."""
    h = zlib.crc32(f"{seed}:{i}".encode())
    return (h % 17) - 8, ((h >> 8) % 13) - 6, ((h >> 16) % 41) - 20


def pile_params(
    fruit: str,
    seed: str,
    pack: str = "loose",
    grams: float | None = None,
    count: int | None = None,
    kind: str = "",
) -> dict:
    """A ``produce_pile`` drawing's params, the count derived from the record; a ``kind`` the
    title names (rainbow carrots, gen#1387) only where there is one."""
    if pack not in PACKS:
        raise ValueError(f"unknown pack {pack!r}; one of {PACKS}")
    out = {
        "fruit": fruit,
        "count": fruit_count(fruit, grams, count, kind),
        "seed": seed,
        "pack": pack,
    }
    return out | {"kind": kind} if kind else out


def produce_pile(
    paint: str, fill: Fill, label: str | None, fruit: str = "orange", count: int = 5,
    seed: str = "", pack: str = "loose", kind: str = "",
) -> list[str]:  # fmt: skip
    """``count`` fruits in a pile (loose, netted or bagged); ``label`` goes on the pack's tag.
    Three or more carrots are the product's own bunch of its ``kind`` (``kit_carrot``, gen#1387);
    potatoes and onions the product's own body and lay of its ``kind`` (``kit_pile_look``)."""
    shape = FRUIT[fruit][0]
    centers, size, (widest, tallest) = _layout(count)
    if count == 2 and _is_wide(shape):
        centers, size, (widest, tallest) = PAIR_WIDE
    uid = "".join(c for c in seed if c.isalnum())
    gloss = f"gloss-{uid}"
    out = [
        GLOSS.format(gloss),
        '<ellipse class="ground" cx="200" cy="346" rx="164" ry="12" fill="#000000" fill-opacity=".14"/>',
    ]
    if pack == "bag":
        out.append(_path(BAG, "#eef6f8", LW_DETAIL, ' fill-opacity=".55"'))
    v = produce_variation.of(seed)
    if shape == "carrot" and count >= MIN_FRUIT:
        out += _bunch(kit_carrot.look(seed, kind), count, fill.base, gloss, arranged(v))
    elif fruit in kit_pile_look.FRUITS:
        out += _looked(kit_pile_look.look(seed, fruit, kind), count, seed, fill.base, gloss, v)
    elif shape in ARRANGE and count >= MIN_FRUIT:
        body = fruit_body(shape, fill.base, gloss, arranged(v))
        out += _arranged(shape, count, seed, body)
    else:
        body = fruit_body(shape, fill.base, gloss, v)
        reach = REACH.get(shape, 1.0)
        box, k = _fit(shape, size, widest * reach, tallest * reach)
        fruits = _place(centers, seed, box, k, STRETCH.get(shape, 1.0), body)
        f = _room(sheet_extent.reach(_SVG.format("".join(fruits))))
        if f < 1.0:
            centers = tuple((200 + (x - 200) * f, 200 + (y - 200) * f) for x, y in centers)
            fruits = _place(centers, seed, box, k * f, STRETCH.get(shape, 1.0), body)
        out += fruits
    if pack == "bag":  # the film over the fruit: a sheen and the bag's twisted neck
        out += [
            _path(BAG, "#ffffff", LW_DETAIL, ' fill-opacity=".16"', stroke=_shade("#eef6f8", 0.45)),
            _highlight("M64,120 Q56,220 70,320 M330,112 Q344,170 340,220", 6, 0.55),
            _path("M182,64 L218,64 L210,84 L190,84 Z", "#eef6f8", LW_DETAIL),
        ]
    if pack == "net":
        mesh = " ".join(f"M{x},60 L{x + 300},380" for x in range(-300, 380, 24))
        mesh += " " + " ".join(f"M{x},60 L{x - 300},380" for x in range(20, 700, 24))
        cid = f"net-{uid}"
        net = _shade(fill.base, 0.4)
        out += [
            f'<clipPath id="{cid}"><path d="{NET}"/></clipPath>',
            f'<path d="{mesh}" fill="none" stroke="{net}" stroke-width="2" clip-path="url(#{cid})"/>',
            _path(NET, "none", LW_DETAIL, stroke=net),
            f'<rect x="174" y="48" width="52" height="28" rx="4" fill="{_shade(fill.base, 0.35)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        ]
    if label and pack != "loose":
        out += _panel(120, 318, 160, 42, label, 26)
    return out


#: The clear bag and the net, each round the whole pile.
BAG = "M50,92 Q200,72 350,92 Q368,220 362,336 Q200,364 38,336 Q32,220 50,92 Z"
NET = "M44,108 Q200,52 356,108 Q386,224 350,344 Q200,372 50,344 Q14,224 44,108 Z"


def arranged(v: Variation) -> Variation:
    """``v`` as a hand, a bunch or a heap draws it (gen#1311). The arrangement is fitted whole
    to its room (:func:`_arranged`), which undoes a size and turns a squash, a lean or a leaning
    crown into a smaller heap, and its leaves are part of what fills it: its fruit keep the
    motif's own size, shape and crown and at least one leaf, and vary in shade, leaf and surface."""
    return dataclasses.replace(
        v, size=produce_variation.SIZES[0], squash=1.0, lean=0.0, stem_lean=0.0,
        leaves=max(1, v.leaves),
    )  # fmt: skip


def fruit_body(shape: str, base: str, gloss: str, v: Variation) -> str:
    """One fruit of ``shape`` as a product with variation ``v`` draws it (gen#1311): painted
    ``base`` moved by its shade, its marked parts varied, glossed, and drawn at its size and shape
    about the middle of its box. A pile repeats it, so every fruit of a pack is the product's own."""
    paint = produce_variation.shade(base, v)
    one = Fill("solid", paint, _shade(paint, 0.3))
    parts = produce_variation.vary(_drawn(shape)(paint, one, None), v)
    x0, y0, x1, y1 = _shape_box(shape)[0]
    m = produce_variation.body_matrix(v, (x0 + x1) / 2, (y0 + y1) / 2)
    return f'<g transform="{m}">{"".join(_glossed(parts, paint, gloss))}</g>'


def _drawn(shape: str):
    """What draws one fruit of ``shape`` in a pile: a motif's small fruit (``kit_motifs.PILE_FRUIT``),
    which the pile's layouts are in the units of, never the large motif drawn alone (gen#1111)."""
    return kit_motifs.PILE_FRUIT.get(shape) or _draw(shape)


@functools.cache
def _shape_box(shape: str) -> tuple[tuple[float, float, float, float], float]:
    """The box one fruit of ``shape`` covers on its own sheet, and the share of it it paints."""
    svg = _SVG.format("".join(_drawn(shape)("#888888", Fill("solid", "#888888", "#444444"), None)))
    box = sheet_extent.reach(svg)
    assert box is not None, shape
    return box, sheet_cover.cover(svg, box)


def _is_wide(shape: str) -> bool:
    box = _shape_box(shape)[0]
    return (box[2] - box[0]) * STRETCH.get(shape, 1.0) > 1.24 * (box[3] - box[1])


def _fit(shape: str, size: float, widest: float, tallest: float) -> tuple[tuple[float, ...], float]:
    """The box of ``shape`` and the scale that draws it to :data:`AREA` of ``size`` squared, no
    wider than ``widest`` nor taller than ``tallest`` (a banana is not drawn twice as long)."""
    box, share = _shape_box(shape)
    w, h = (box[2] - box[0]) * STRETCH.get(shape, 1.0), box[3] - box[1]
    k = min(size * math.sqrt(AREA / (share * w * h)), widest / w, tallest / h)
    return box, k


def _room(pile: tuple[float, float, float, float] | None) -> float:
    """How much a pile covering ``pile`` shrinks about the sheet's middle to stay in :data:`ROOM`
    (1 when it already does): a turned fruit at the edge of a layout reaches past it."""
    if pile is None:
        return 1.0
    low = [
        (200 - edge) / (200 - got)
        for edge, got in zip(ROOM[:2], pile[:2], strict=True)
        if got < edge
    ]
    high = [
        (edge - 200) / (got - 200)
        for edge, got in zip(ROOM[2:], pile[2:], strict=True)
        if got > edge
    ]
    return min([1.0, *low, *high])


def _place(
    centers: tuple[tuple[float, float], ...], seed: str, box: tuple[float, ...], k: float,
    sx: float, body: str, turns: list[float] | None = None,
) -> list[str]:  # fmt: skip
    """One ``<g class="fruit">`` per center: ``body`` (drawn in ``box``) scaled by ``k`` (``sx``
    times wider), nudged and turned by the product's :func:`jitter`, or turned by ``turns``.
    One fruit stands level."""
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    out = []
    for i, (x, y) in enumerate(centers):
        dx, dy, turn = jitter(seed, i)
        turn = turn / 2 if len(centers) > 1 else 0
        if turns is not None:
            turn = turns[i]
        out.append(
            f'<g class="fruit" transform="translate({x + dx:.4g} {y + dy:.4g}) rotate({turn:g}) '
            f'scale({k * sx:.4g} {k:.4g}) translate({-cx:g} {-cy:g})">{body}</g>'
        )
    return out


def _fan(shape: str, count: int) -> list[tuple[float, float, float]]:
    """``count`` fruits of a hand or a bunch: turned from ``turn - fan / 2`` to ``turn + fan / 2``
    about their own crown, the crowns ``spread`` apart along the line the middle fruit lies on."""
    turn, fan, spread = FANS[shape]
    out = []
    for i in range(count):
        u = i / (count - 1) - 0.5
        a = math.radians(turn)
        out.append((spread * u * math.cos(a), spread * u * math.sin(a), turn + fan * u))
    if shape in FRONT_MIDDLE:  # the outer fruits first, so the middle one stands in front
        out.sort(key=lambda f: -abs(f[2] - turn))
    return out


def _heap(shape: str, count: int) -> list[tuple[float, float, float]]:
    """A heap of cherry pairs in rows, back row first. The front row's pairs stand stalk up over
    the fruit behind them; every pair behind lies stalk down, its stalk hidden under the front."""
    rows = HEAP_ROWS[count]
    out = []
    for r, n in enumerate(rows):
        y = (r - len(rows) + 1) * HEAP_DY  # the front row at 0, each row behind it higher
        flip = 0.0 if r == len(rows) - 1 else 180.0
        for j in range(n):
            x = (j - (n - 1) / 2) * HEAP_DX
            out.append((x, y, flip + HEAP_TURNS[len(out) % len(HEAP_TURNS)]))
    return out


#: Shape -> (the point of one fruit its arrangement turns it about, in its own units; the
#: layout of ``count`` fruits as (dx, dy, turn) about that point). A banana's is its stalk and a
#: carrot's its top, so a hand hangs from one crown and a bunch is tied at its tops; a cherry
#: pair turns about its fruit (gen#1111, slice 3).
ARRANGE = {
    "banana": ((119.0, 112.0), _fan),
    "carrot": ((200.0, 124.0), _fan),
    "cherries": ((202.0, 287.0), _heap),
}
#: Shape -> (the middle fruit's turn, the angle the fan opens, how far apart the outer crowns are).
FANS = {"banana": (-20.0, 55.0, 20.0), "carrot": (0.0, -20.0, 120.0)}
#: The shapes whose middle fruit stands in front of the rest (a bunch), not the last one (a hand).
FRONT_MIDDLE = {"carrot"}
#: Shape -> how much wider an arranged fruit is drawn than its own proportions.
ARRANGE_STRETCH = {"carrot": 1.3}
#: Count -> the pairs in each row of a heap, back row first.
HEAP_ROWS = {3: (1, 2), 4: (2, 2), 5: (2, 3), 6: (1, 2, 3), 7: (2, 3, 2)}
HEAP_DX, HEAP_DY = 100.0, 100.0
HEAP_TURNS = (-14.0, 12.0, -6.0, 18.0, -18.0, 8.0, -10.0)
#: A carrot's leafy tops, filled under the fronds' midribs: a bunch is green at its tie.
CARROT_TOPS = (
    "M198,128 C176,104 150,84 140,52 C168,62 194,92 206,124 Z "
    "M196,126 C188,96 192,64 206,40 C220,68 216,100 206,126 Z "
    "M204,128 C224,100 246,78 264,58 C262,90 236,112 210,130 Z"
)


def _arranged(shape: str, count: int, seed: str, body: str) -> list[str]:
    """``count`` fruits of ``shape`` in its :data:`ARRANGE` layout, each turned a little by the
    product's :func:`jitter`, the whole scaled to fill :data:`ROOM`."""
    pivot, layout = ARRANGE[shape]
    sx = ARRANGE_STRETCH.get(shape, 1.0)
    if shape == "carrot":
        body = _path(CARROT_TOPS, kit_motifs.LEAF, LW_DETAIL) + body
    placed = []
    for i, (x, y, turn) in enumerate(layout(shape, count)):
        placed.append(((x, y, turn + jitter(seed, i)[2] / 8), body))
    return _fitted(placed, pivot, sx)


def _bunch(lk: kit_carrot.Look, count: int, base: str, gloss: str, v: Variation) -> list[str]:
    """``count`` roots of carrot look ``lk``, fitted to :data:`ROOM` at the first step of
    ``kit_carrot.STEPS`` whose roots paint ``kit_carrot.FILL`` of the product area (gen#1387):
    a bunch keeps its own shape unless its roots, lying apart, would leave the picture bare."""
    for step in kit_carrot.STEPS:
        fruits = _fitted(kit_carrot.bodies(lk, count, base, gloss, v, step), kit_carrot.CROWN, 1.0)
        if sheet_cover.cover(_SVG.format("".join(fruits)), TURN_AREA, step=4.0) >= kit_carrot.FILL:
            break
    return fruits


def _looked(
    lk: kit_pile_look.Look, count: int, seed: str, base: str, gloss: str, v: Variation
) -> list[str]:
    """``count`` potatoes or onions of look ``lk`` (gen#1387, slice 2): each its own body, laid
    on :data:`PILES`' layout mirrored, turned or tumbled as ``lk`` lies, at the first of
    ``kit_pile_look.STEPS`` whose fruit paint ``kit_pile_look.FILL`` of the product area."""
    fruits: list[str] = []
    for step in kit_pile_look.STEPS:
        drawn = kit_pile_look.stepped(lk, step)
        fruits = _lay(drawn, count, seed, _look_body(drawn, base, gloss, v))
        if (
            sheet_cover.cover(_SVG.format("".join(fruits)), TURN_AREA, step=4.0)
            >= kit_pile_look.FILL
        ):
            break
    return fruits


def _look_body(lk: kit_pile_look.Look, base: str, gloss: str, v: Variation) -> str:
    """One fruit of look ``lk``, as :func:`fruit_body` draws a motif's: painted its kind's own
    skin or ``base``, moved by ``v``'s shade, its marked parts varied, glossed, sized and shaped."""
    paint = produce_variation.shade(lk.paint or base, v)
    parts = produce_variation.vary(kit_pile_look.parts(lk, paint), v)
    m = produce_variation.body_matrix(v, *kit_pile_look.CENTER)
    return f'<g{kit_pile_look.attrs(lk)}><g transform="{m}">{"".join(_glossed(parts, paint, gloss))}</g></g>'


@functools.cache
def _look_box(lk: kit_pile_look.Look) -> tuple[tuple[float, float, float, float], float]:
    """The box one fruit of body ``lk`` (``Look.body``) covers on its own sheet, and the share
    of it it paints."""
    svg = _SVG.format("".join(kit_pile_look.parts(lk, "#888888")))
    box = sheet_extent.reach(svg)
    assert box is not None, lk
    return box, sheet_cover.cover(svg, box)


def _lay(lk: kit_pile_look.Look, count: int, seed: str, body: str) -> list[str]:
    """``body`` on :data:`PILES`' layout for ``count`` (a wide pair one above the other), sized
    as :func:`_fit` sizes a motif, the layout mirrored and turned as ``lk`` lies, each fruit
    turned its own way in a tumbled pile, and shrunk to stay in :data:`ROOM`."""
    centers, size, (widest, tallest) = _layout(count)
    box, share = _look_box(lk.body())
    w, h = box[2] - box[0], box[3] - box[1]
    if count == 2 and w > 1.24 * h:
        centers, size, (widest, tallest) = PAIR_WIDE
    reach = kit_pile_look.REACH
    k = min(size * math.sqrt(AREA / (share * w * h)), reach * widest / w, reach * tallest / h)
    a = math.radians(lk.turn)
    centers = tuple(
        (
            200 + (x - 200) * math.cos(a) - (y - 200) * math.sin(a),
            200 + (x - 200) * math.sin(a) + (y - 200) * math.cos(a),
        )
        for x, y in ((400 - x if lk.mirror else x, y) for x, y in centers)
    )
    turns = [
        0.0
        if count == 1
        else kit_pile_look.tumble(seed, i)
        if lk.lay == "tumbled"
        else jitter(seed, i)[2] / 2 + lk.turn
        for i in range(count)
    ]
    fruits = _place(centers, seed, box, k, 1.0, body, turns)
    f = _room(sheet_extent.reach(_SVG.format("".join(fruits))))
    if f < 1.0:
        centers = tuple((200 + (x - 200) * f, 200 + (y - 200) * f) for x, y in centers)
        fruits = _place(centers, seed, box, k * f, 1.0, body, turns)
    return fruits


def _fitted(
    placed: list[tuple[tuple[float, float, float], str]], pivot: tuple[float, float], sx: float,
) -> list[str]:  # fmt: skip
    """Each ``body`` turned about its own ``pivot`` and set at its (dx, dy, turn), ``sx`` times
    wider, the whole scaled to fill :data:`ROOM`: one ``<g class="fruit">`` each."""
    px, py = pivot
    own = [
        f"translate({x:.4g} {y:.4g}) rotate({turn:.4g}) scale({sx:g} 1) translate({-px:g} {-py:g})"
        for (x, y, turn), _ in placed
    ]
    drawn = "".join(
        f'<g transform="{t}">{body}</g>' for t, (_, body) in zip(own, placed, strict=True)
    )
    box = sheet_extent.reach(_SVG.format(drawn))
    assert box is not None, placed[0][1][:60]
    x0, y0, x1, y1 = box
    s = min((ROOM[2] - ROOM[0]) / (x1 - x0), (ROOM[3] - ROOM[1]) / (y1 - y0))
    cx, cy = (ROOM[0] + ROOM[2]) / 2, (ROOM[1] + ROOM[3]) / 2
    fit = f"translate({cx:.4g} {cy:.4g}) scale({s:.4g}) translate({-(x0 + x1) / 2:.4g} {-(y0 + y1) / 2:.4g})"
    return [
        f'<g class="fruit" transform="{fit} {t}">{body}</g>'
        for t, (_, body) in zip(own, placed, strict=True)
    ]


def _glossed(parts: list[str], paint: str, gloss: str) -> list[str]:
    """``parts``, each part painted the fruit's color followed by its gloss: the same outline,
    filled with the gradient and unstroked."""
    out = []
    for part in parts:
        out.append(part)
        if f'fill="{paint}"' in part:
            over = part.replace(f'fill="{paint}"', f'fill="url(#{gloss})"')
            out.append(re.sub(r'stroke="[^"]*"', 'stroke="none"', over, count=1))
    return out


register({"produce_pile": produce_pile})
