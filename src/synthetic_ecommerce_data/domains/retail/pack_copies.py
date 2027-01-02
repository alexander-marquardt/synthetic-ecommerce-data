"""A pack of N is drawn as N items, and a pack above 24 as its outer box (gen#728).

Most packs drew one item, so a six-pack looked like a single can. This is the one layout every
family uses: a new family needs no drawing of its own to show its pack.

- THE COUNT is :func:`count`: the SKU's ``units_per_pack``, its ``pack_size`` (``4 x 125g``,
  ``3 pack``, ``40 bags``), the product's one pack attribute, a sock row's ``pairs``, or the title
  ("Fruit Yogurt, 4 Pack", "Pack of 10", "Set of 2", "Twin Pack", "..., Pair").
- ONE DRAWING, MANY USES. The product's own drawing goes once into a ``<defs>`` and each copy is a
  ``<use>`` of it, so ids (a pattern, a clip, a mask) stay unique, the file stays small and every
  copy is the same product in the same swatch. Rear copies are drawn first, so the front one is on
  top.
- UP TO :data:`FILE_MOST`, a file: each copy behind the last, smaller and offset up and to the
  right. ABOVE IT, rows (:func:`rows`): the front row is full size and each row behind is smaller
  and higher, so a six-pack is two in front with two more rows behind.
- THE STACK FITS. Measured with the front copy full size, a stack past the product's area
  (:data:`AREA`) is scaled down as a whole and centered on it.
- ABOVE :data:`MOST_DRAWN` the outer box stands in for the items (:func:`outer_box`): the count
  large on its front, three loose items before it, and a box that grows a little with the count.
- A DRAWING THAT ALREADY DRAWS ITS COUNT is left as it is (:func:`self_drawn`): a pile of fruit
  (told the SKU's count by :func:`pile_count`), a nest of tables, a stack of hangers (gen#1212),
  a chocolate multipack's stack of bars (gen#1125), a shape with its own ``count``, ``pieces`` or
  ``units`` of that number.
  ``tub`` drew its own pots and moved onto this layout, as did socks and the school shirt.
- A PIECE SET (gen#728, the 11-04 scan) whose piece is one item (:data:`PIECE_COPIES`: a
  screwdriver set, a set of chopping boards, a dinosaur figure set) lays out its title's "N Piece"
  as N copies. One whose drawing shows its parts rather than N items (a dinner set's plate, bowl
  and mug, a tool kit), or more than :data:`MOST_DRAWN`, carries the count printed on its image
  (:func:`printed`, :func:`count_tag`). :func:`shown` is the count a drawing shows by itself.

- PENS, PENCILS AND CUTLERY STAND ON THEIR CARD (:data:`CARDED`, gen#1210, gen#1208): rows of a
  thin thing lying at a slant left most of the area bare, so a pack's items stand side by side
  (two rows above :data:`CARD_ACROSS`) on the hang card they are sold on, its header in the
  product's paint.
- SOCKS AND KNICKERS FAN (:data:`FANS`, gen#734): rows of them read as a heap, so they lie flat in
  one sweep, as a shop's listing shows them, each turned about a point below the pack and each with
  a light edge (:func:`_edge`), so that even black ones on black can be counted.
- LONG GARMENTS LIE SIDE BY SIDE (:func:`abreast`, gen#1204): two pairs of trousers, or three pairs
  of knee socks, lie next to each other at full length. The drawing of one item asks for it.

A pack takes no pack factor (``pack_scale.factor``): its copies show its size. The count goes
through ``export.drawing_spec``, so each count is its own drawing.
"""

from __future__ import annotations

import math
import re
from html import escape
from typing import Any, NamedTuple

from synthetic_ecommerce_data.domains.retail import ground_shadow, kit_produce, sheet_extent
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    _path,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_drills import MOST_BITS

#: The largest pack drawn item by item; above it the outer box stands in.
MOST_DRAWN = 24
#: The largest pack drawn as a file; above it, rows.
FILE_MOST = 3
#: Each copy of a file against the one before it, and how far it steps, as shares of the item.
FILE_SHRINK = 0.95
FILE_STEP_X = 0.2
FILE_STEP_Y = 0.1
#: Each row against the one before it, and the smallest a rear row is drawn.
ROW_SHRINK = 0.9
ROW_FLOOR = 0.6
#: A row's rise as a share of the item's height, and the column pitch as a share of its width.
ROW_RISE = 0.5
#: The shapes low and wide enough that a pack at those steps fills too little: its copies rise until
#: the pack is as tall for its width as :data:`AREA`, or no copy hides another (#1197).
RISING = frozenset({"car"})
MOST_RISE = 0.9
COLUMN_PITCH = 0.94
#: The area a product stands in on the sheet: ``x0, y0, x1, y1`` (see ``house_styles``).
AREA = (24.0, 28.0, 376.0, 362.0)
#: The loose items before an outer box, and the box the first of them fits.
LOOSE = 3
LOOSE_BOX = 116.0
#: The outer box's share of its largest size at the smallest and largest count it has to tell.
BOX_SMALLEST = 0.74
BOX_LARGEST_COUNT = 240

#: The light edge round a fanned item, and how wide it is drawn (half of it shows past the item).
EDGE = "#ffffff"
EDGE_WIDTH = 7.0


class Fan(NamedTuple):
    """A family's fan: the turn between neighbours in degrees, the widest sweep it may take, and
    the point every item turns about, ``across`` the item's width and ``below`` its foot as a
    share of its height. ``crown`` lays the middle item last, so it lies whole on top with the
    rest showing to either side; else each item lies on the one to its left."""

    step: float
    sweep: float
    across: float
    below: float
    crown: bool = False


#: The families that fan rather than stand in rows (gen#734).
FANS = {
    "knickers": Fan(step=9.0, sweep=60.0, across=0.5, below=1.6, crown=True),
    # seven pairs step 10.7 degrees: a wider sweep is fitted to the sheet too small (gen#1559)
    "socks": Fan(step=16.0, sweep=64.0, across=0.5, below=0.15),
    "school_socks": Fan(step=16.0, sweep=64.0, across=0.5, below=0.15),
}

#: The thin families sold on a hang card, their items upright side by side (gen#1210); the most in
#: one row; how far apart, as a share of the item's width; how far a rear row stands above the
#: front one, as a share of its height.
CARDED = frozenset({"cutlery_piece", "highlighter_pen", "marker", "pen", "pencil"})
CARD_ACROSS = 12
CARD_PITCH = 1.1
CARD_RISE = 0.3
#: The card's board, its header and foot as shares of the items' height, and its narrowest width as
#: a share of its height.
CARD = "#eceef2"
CARD_HEADER, CARD_FOOT, CARD_SLIMMEST = 0.2, 0.05, 0.66
CARD_RADIUS = 10.0

#: The params a shape draws its own count from, and the shapes that always draw their own.
OWN_COUNT = ("count", "pieces", "units")
#: A soft drink's multipack draws its own cans, in two rows under a card carrier, and a beer's
#: 4-pack its own cans or bottles (gen#1127). A pack of hangers is its nested stack at full size,
#: its count printed on it: six shrunken lone hangers filled a fifth of the area (gen#1212).
#: A pack of false nails is one tray that holds that many nails (gen#1547). A pack of the ``hanger``
#: shape draws every one, so it prints no count (:func:`shown`, gen#1194).
SELF_DRAWN_SHAPES = frozenset(
    {
        "anti_vibration_mat",
        "beer",
        "chocolate_bar",
        "false_nails",
        "hanger",
        "hangers",
        "produce_pile",
        "protein_bar",
        "side_table",
        "soft_drink",
        "yogurt",
    }
)
#: The shapes whose kind draws a set of a fixed count: four pads, a nest of three tables, a knife
#: block's five knives and the block, four utensils and their holder, a bangle stack of three.
KIND_COUNT = {
    ("anti_vibration_mat", None): 4,
    ("side_table", "nest"): 3,
    ("kitchen_knife", "block"): 6,
    ("kitchen_utensil", "set"): 5,
    ("bangle", "stacked"): 3,
}
#: The shapes whose "N Piece" set is N of the one item drawn (gen#728).
PIECE_COPIES = frozenset({"chopping_board", "dinosaur", "screwdriver"})
#: The shapes whose "N-Piece" names how one item is built, not a count: a 2-piece golf ball is one
#: ball of two layers, sold in packs its pack size counts (gen#959).
PIECE_BUILT = frozenset({"golf_ball"})
#: The printed count's tag: its right and top edge on the sheet, its width and height.
TAG = (376.0, 28.0, 120.0, 80.0)
#: What a shape that draws several in one drawing is told, so that a copy is one item.
ONE_ITEM = {
    "bath_towel": {"folded": "1"},
    "cutlery_piece": {"upright": "1"},
    "espresso_cup": {"cups": "1"},
    "hangers": {"nested": "1"},
    "highlighter_pen": {"upright": "1"},
    "knickers": {"flat": "1"},
    "marker": {"upright": "1"},
    "pen": {"upright": "1"},
    "pencil": {"upright": "1"},
    "school_socks": {"lone": "1"},
    "school_trousers": {"lone": "1"},
    "socks": {"lone": "1"},
    "travel_organizer": {"cubes": "1"},
}

_PACK_SIZE = re.compile(r"(\d+)\s*(?:x|pack|bags)\b", re.IGNORECASE)
_TITLE = (
    re.compile(r"\b(?:pack|set) of (\d+)\b", re.IGNORECASE),
    re.compile(r"\b(\d+)[ -]?(?:pack|pk)\b", re.IGNORECASE),
)
_PIECES = re.compile(r"\b(\d+)[ -]?piece\b", re.IGNORECASE)
#: What a title states beyond what the layout reads: a box, a count in words, its pieces. A set
#: of three rings is drawn by the ring shape itself, so the layout leaves the words alone.
_STATED = (
    re.compile(r"\b(?:pack|set|box) of (\d+|two|three|four|five|six)\b", re.IGNORECASE),
    _TITLE[1],
    _PIECES,
)
_WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
_TWO = re.compile(r"\btwin pack\b|(?<!single )\bpair$", re.IGNORECASE)
_SHEET = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{}</svg>'
_TAG = re.compile(r"<[^>]+>")
_D = re.compile(r' d="[^"]*"')
_TURNED = re.compile(r' transform="[^"]*"')

#: One copy: its center x, its baseline y and its scale, with the front copy at ``(0, 0, 1)``.
Place = tuple[float, float, float]


def _attribute(rec: dict[str, Any]) -> int | None:
    """The count of the product's one pack attribute; ``None`` when it has none, or several."""
    values = {a["value"] for a in rec.get("attributes", ()) if a["key"] == "units_per_pack"}
    sizes = {a["value"] for a in rec.get("attributes", ()) if a["key"] == "pack_size"}
    if len(values) == 1:
        return int(next(iter(values)))
    sized = _PACK_SIZE.match(next(iter(sizes))) if len(sizes) == 1 else None
    return int(sized[1]) if sized else None


def title_count(title: str, patterns: tuple[re.Pattern[str], ...] = _STATED) -> int | None:
    """The count the title states (``Set of 4``, ``Box of 12``, ``Set of Three``, ``6 Pack``,
    ``5pk``, ``16 Piece``, ``Twin Pack``, ``..., Pair``), or ``None`` when it states none."""
    for pattern in patterns:
        named = pattern.search(title)
        if named:
            return _WORDS.get(named[1].lower()) or int(named[1])
    return 2 if _TWO.search(title) else None


def stated(rec: dict[str, Any]) -> int | None:
    """The count the product's title states (:func:`title_count`), its pieces left out where a
    piece is how one item is built (:data:`PIECE_BUILT`)."""
    if rec["drawing"]["shape"] in PIECE_BUILT:
        return title_count(rec["title"], _STATED[:2])
    return title_count(rec["title"])


def _titled(rec: dict[str, Any]) -> int:
    """The count the layout reads off the title, or 1: its pieces only where a piece is one drawn
    item (:data:`PIECE_COPIES`)."""
    pieces = rec["drawing"]["shape"] in PIECE_COPIES
    return title_count(rec["title"], (*_TITLE, _PIECES) if pieces else _TITLE) or 1


def shown(rec: dict[str, Any]) -> int | None:
    """The items the product's own drawing shows, where it shows a count of its own: a kind of a
    fixed count (:data:`KIND_COUNT`), a drill bit case's bits and the case, a shape's ``count``,
    ``pieces`` or ``units``, or the sum of its ``counts`` (a craft kit's paints and brushes)."""
    drawing = rec["drawing"]
    params = drawing.get("params") or {}
    shape = drawing["shape"]
    kind = params.get("kind") or params.get("style")  # a bangle's stack is its style (gen#1113)
    if (shape, kind) in KIND_COUNT:
        return KIND_COUNT[shape, kind]
    if shape == "hanger":
        return title_count(rec["title"])
    if shape == "drill_bit_set":
        return min(int(params["bits"]), MOST_BITS) + 1
    for key in OWN_COUNT:
        if key in params:
            return int(params[key])
    if "counts" in params:
        return sum(int(c) for c in str(params["counts"]).split(","))
    return None


def count(rec: dict[str, Any], sku: dict[str, Any]) -> int:
    """How many items the SKU's pack holds."""
    if "units_per_pack" in sku:
        return int(sku["units_per_pack"])
    sized = _PACK_SIZE.match(str(sku.get("pack_size", "")))
    if sized:
        return int(sized[1])
    attribute = _attribute(rec)
    if attribute is not None:
        return attribute
    pairs = (rec["drawing"].get("params") or {}).get("pairs")
    return int(pairs) if pairs else _titled(rec)


def self_drawn(rec: dict[str, Any], n: int) -> bool:
    """Whether the product's own drawing already shows ``n`` items."""
    drawing = rec["drawing"]
    params = drawing.get("params") or {}
    return drawing["shape"] in SELF_DRAWN_SHAPES or any(
        str(params.get(key)) == str(n) for key in OWN_COUNT
    )


def copies(rec: dict[str, Any], sku: dict[str, Any]) -> int:
    """How many copies of its drawing the SKU's image is laid out from: 1 for a single item and
    for a drawing that shows its own count."""
    n = count(rec, sku)
    return 1 if self_drawn(rec, n) else n


def printed(rec: dict[str, Any], sku: dict[str, Any]) -> int | None:
    """The count printed on the SKU's image: its title's, for a SKU laid out as no copies whose
    drawing does not show that count (a dinner set's plate, bowl and mug), or shows more than
    :data:`MOST_DRAWN` (a 1000 piece puzzle)."""
    n = stated(rec)
    if n is None or n == 1 or copies(rec, sku) > 1:
        return None
    return n if shown(rec) != n or n > MOST_DRAWN else None


def spec(rec: dict[str, Any], sku: dict[str, Any]) -> dict[str, int]:
    """What a pack adds to its SKU's drawing spec (so to its drawing id): the copies it lays out,
    or the count printed on it; nothing for one item."""
    n = copies(rec, sku)
    if n > 1:
        return {"pack_count": n}
    stated = printed(rec, sku)
    return {"printed_count": stated} if stated else {}


def pile_count(rec: dict[str, Any], sku: dict[str, Any]) -> dict[str, int | str]:
    """The ``count`` and ``pack`` a pack of fruit draws where they are not the ones its line's
    drawing was made for. The drawing holds the line's first pack, so in a line of several packs
    each SKU draws its own (:func:`kit_produce.sku_pile`): a Single one loose fruit, a 4 pack 4 in
    a net, 1 kg a bag (gen#1111), each weight counted with the line's others
    (:func:`kit_produce.weight_counts`). A product of one pack keeps its own pile, at the SKU's
    count."""
    drawing = rec["drawing"]
    if drawing["shape"] != "produce_pile":
        return {}
    params = drawing.get("params") or {}
    skus = rec.get("skus", ())
    if "pack_size" in sku and len({s.get("pack_size") for s in skus}) > 1:
        weights = [s["net_weight_g"] for s in skus if "net_weight_g" in s]
        own = kit_produce.sku_pile(
            params["fruit"], str(params.get("seed", "")), sku, weights, str(params.get("kind", ""))
        )
        return {k: own[k] for k in ("count", "pack") if str(params.get(k)) != str(own[k])}
    n = count(rec, sku)
    if n == 1:
        return {}
    return {} if str(params.get("count")) == str(n) else {"count": n}


def one_item(shape: str, params: dict | None) -> dict | None:
    """``params``, told to draw one item where the shape draws several by default."""
    return (params or {}) | ONE_ITEM[shape] if shape in ONE_ITEM else params


def rows(n: int, width: float, height: float) -> list[int]:
    """The copies of each row of a pack of ``n`` items of this size, front row first.

    A wide item takes fewer columns, because its rows stack in less height, but never so few that
    the pack becomes a tower. A tall one takes no more than a square would, so that a six-pack
    keeps its two columns. Copies that do not divide evenly go to the rows nearest the front.
    """
    fewest = max(2, math.ceil(math.sqrt(n)) - 1)
    columns = min(round(math.sqrt(n)), max(fewest, round(math.sqrt(n * ROW_RISE * height / width))))
    depth = math.ceil(n / columns)
    each, extra = divmod(n, depth)
    return [each + 1 if row < extra else each for row in range(depth)]


def _file(n: int, width: float, height: float, rise: float = FILE_STEP_Y) -> list[Place]:
    """A file of ``n`` copies, front first: each behind the last, smaller, up and to the right."""
    return [(i * FILE_STEP_X * width, -i * rise * height, FILE_SHRINK**i) for i in range(n)]


def _rows(n: int, width: float, height: float, rise: float = ROW_RISE) -> list[Place]:
    """``n`` copies in rows, front row first: each row smaller, and raised over the one before."""
    counts = rows(n, width, height)
    deepest = len(counts) - 1
    shrink = max(ROW_SHRINK, ROW_FLOOR ** (1 / deepest)) if deepest else ROW_SHRINK
    out: list[Place] = []
    base = 0.0
    for depth, across in enumerate(counts):
        size = shrink**depth
        pitch = COLUMN_PITCH * width * size
        out += [(pitch * (c - (across - 1) / 2), base, size) for c in range(across)]
        base -= rise * height * size
    return out


def places(n: int, width: float, height: float) -> list[Place]:
    """Where each of ``n`` copies of an item of this size stands, front first, unfitted."""
    return _file(n, width, height) if n <= FILE_MOST else _rows(n, width, height)


def _risen(n: int, width: float, height: float) -> list[Place]:
    """The file or the rows of ``n`` copies of a low, wide item, spread up the sheet: each as far
    above the one before it as makes the whole pack the shape of :data:`AREA`."""
    lay, least = (_file, FILE_STEP_Y) if n <= FILE_MOST else (_rows, ROW_RISE)
    flat, tall = lay(n, width, height, 0.0), lay(n, width, height, 1.0)
    across = max(x + s * width / 2 for x, _, s in flat) - min(x - s * width / 2 for x, _, s in flat)
    x0, y0, x1, y1 = AREA
    free = across * (y1 - y0) / (x1 - x0) - flat[-1][2] * height
    rise = free / -tall[-1][1]  # the flat lay's own rise is 0
    return lay(n, width, height, min(MOST_RISE, max(least, rise)))


def fitted(placed: list[Place], width: float, height: float) -> list[Place]:
    """``placed`` in the sheet's coordinates: scaled down as a whole if it overflows
    :data:`AREA`, and centered on it."""
    left = min(x - s * width / 2 for x, _, s in placed)
    right = max(x + s * width / 2 for x, _, s in placed)
    top = min(y - s * height for _, y, s in placed)
    bottom = max(y for _, y, _ in placed)
    x0, y0, x1, y1 = AREA
    fit = min(1.0, (x1 - x0) / (right - left), (y1 - y0) / (bottom - top))
    return [
        (
            (x0 + x1) / 2 + fit * (x - (left + right) / 2),
            (y0 + y1) / 2 + fit * (y - (top + bottom) / 2),
            fit * s,
        )
        for x, y, s in placed
    ]


def _use(item: str, box: sheet_extent.Box, place: Place) -> str:
    """One copy: the item's bottom center moved onto the place's center and baseline."""
    x, y, size = place
    dx = x - size * (box[0] + box[2]) / 2
    dy = y - size * box[3]
    return (
        f'<use class="pack-copy" href="#{item}" '
        f'transform="translate({dx:.2f} {dy:.2f}) scale({size:.4f})"/>'
    )


def growth(n: int) -> float:
    """The outer box's share of its largest size: it grows with the logarithm of the count, so
    40, 80 and 240 tell apart without a large pack leaving the sheet."""
    span = math.log(n / (MOST_DRAWN + 1)) / math.log(BOX_LARGEST_COUNT / (MOST_DRAWN + 1))
    return min(1.0, BOX_SMALLEST + (1 - BOX_SMALLEST) * span)


def outer_box(n: int, paint: str) -> str:
    """The outer box of a pack of ``n``, in the product's own paint, with the count large on it."""
    grown = growth(n)
    width, height, depth, rise = 250 * grown, 268 * grown, 40 * grown, 30 * grown
    left, bottom = 200 - (width + depth) / 2, 336.0
    top, right = bottom - height, left + width
    panel_x, panel_y = left + width * 0.1, top + height * 0.08
    panel_w, panel_h = width * 0.8, height * 0.52
    middle, word_w = left + width / 2, panel_w - 20
    nw, ne = f"{left:.1f},{top:.1f}", f"{right:.1f},{top:.1f}"
    sw, se = f"{left:.1f},{bottom:.1f}", f"{right:.1f},{bottom:.1f}"
    back_nw = f"{left + depth:.1f},{top - rise:.1f}"
    back_ne = f"{right + depth:.1f},{top - rise:.1f}"
    back_se = f"{right + depth:.1f},{bottom - rise:.1f}"
    return "".join(
        (
            f'<g class="pack-box" data-count="{n}">',
            _path(f"M{nw} L{ne} L{se} L{sw} Z", paint),
            _path(f"M{nw} L{back_nw} L{back_ne} L{ne} Z", paint),
            _path(f"M{ne} L{back_ne} L{back_se} L{se} Z", paint),
            _path(
                f"M{nw} L{back_nw} L{back_ne} L{back_se} L{se} L{ne} Z",
                "#000000",
                1,
                ' fill-opacity=".12"',
            ),
            f'<rect x="{panel_x:.1f}" y="{panel_y:.1f}" width="{panel_w:.1f}" '
            f'height="{panel_h:.1f}" rx="8" fill="#ffffff" stroke="{INK}" '
            f'stroke-width="{LW_DETAIL}"/>',
            _word(escape(str(n)), middle, panel_y + panel_h * 0.42, word_w, panel_h * 0.66),
            _word("pack", middle, panel_y + panel_h * 0.84, word_w, panel_h * 0.17),
            "</g>",
        )
    )


def count_tag(n: int) -> str:
    """The count printed on a piece set's image: a white tag at the top right of the product's
    area, ``n`` large on it over the word "pieces"."""
    right, top, width, height = TAG
    left, middle = right - width, right - width / 2
    return "".join(
        (
            f'<g class="pack-tag" data-count="{n}">',
            f'<rect x="{left:g}" y="{top:g}" width="{width:g}" height="{height:g}" rx="10" '
            f'fill="#ffffff" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
            _word(str(n), middle, top + height * 0.4, width - 16, height * 0.56),
            _word("pieces", middle, top + height * 0.8, width - 20, height * 0.26),
            "</g>",
        )
    )


def _loose(width: float, height: float) -> list[Place]:
    """Where the loose items stand before an outer box, front first."""
    size = min(1.0, LOOSE_BOX / width, LOOSE_BOX / height)
    x0, _, x1, y1 = AREA
    middle, across = (x0 + x1) / 2, (x1 - x0) / 2 - size * width / 2
    return [(middle, y1, size), (middle - across, y1, size), (middle + across, y1, size)]


def turns(n: int, fan: Fan) -> list[float]:
    """Each of ``n`` items' turn in degrees, in the order they are laid, the last on top."""
    step = min(fan.step, fan.sweep / (n - 1))
    swept = [step * (i - (n - 1) / 2) for i in range(n)]
    return sorted(swept, key=abs, reverse=True) if fan.crown else swept


def _edge(body: str, paint: str) -> str:
    """``body``'s silhouette in :data:`EDGE`, keeping its groups' transforms: each path in the
    item's own paint, stroked wide. Laid under the item, only the stroke's outer half shows."""

    def silhouette(tag: re.Match[str]) -> str:
        text = tag[0]
        if text == "</g>":
            return text
        if text.startswith("<g"):
            turned = _TURNED.search(text)
            return f"<g{turned[0] if turned else ''}>"
        if text.startswith("<path") and f'fill="{paint}"' in text:
            d = _D.search(text)
            return (
                f'<path{d[0]} fill="{EDGE}" stroke="{EDGE}" stroke-width="{EDGE_WIDTH:g}" '
                'stroke-linejoin="round"/>'
            )
        return ""

    return _TAG.sub(silhouette, body)


def _fanned(body: str, box: sheet_extent.Box, n: int, paint: str, uid: str, fan: Fan) -> str:
    """``body`` as a fan of ``n``: each item turned about the fan's point, scaled down as a whole
    if it overflows :data:`AREA`, and centered on it."""
    width, height = box[2] - box[0], box[3] - box[1]
    x = box[0] + fan.across * width
    y = box[3] + fan.below * height
    item, edge = f"pack-item-{uid}", f"pack-edge-{uid}"
    defs = f'<defs><g id="{item}">{body}</g><g id="{edge}">{_edge(body, paint)}</g></defs>'
    laid = "".join(
        f'<use class="pack-edge" href="#{edge}" transform="{turn}"/>'
        f'<use class="pack-copy" href="#{item}" transform="{turn}"/>'
        for turn in (f"rotate({a:.2f} {x:.2f} {y:.2f})" for a in turns(n, fan))
    )
    reached = sheet_extent.reach(_SHEET.format(defs + laid))
    x0, y0, x1, y1 = AREA
    fit = min(1.0, (x1 - x0) / (reached[2] - reached[0]), (y1 - y0) / (reached[3] - reached[1]))
    dx = (x0 + x1) / 2 - fit * (reached[0] + reached[2]) / 2
    dy = (y0 + y1) / 2 - fit * (reached[1] + reached[3]) / 2
    return (
        f'<g class="pack" data-count="{n}" '
        f'transform="translate({dx:.2f} {dy:.2f}) scale({fit:.4f})">{defs}{laid}</g>'
    )


def _carded(body: str, box: sheet_extent.Box, n: int, paint: str, uid: str) -> str:
    """``n`` upright copies of ``body`` side by side on their hang card, in two rows above
    :data:`CARD_ACROSS`, scaled as a whole to fit :data:`AREA` and centered on it."""
    from synthetic_ecommerce_data.domains.retail.kit_appliances import _toned  # draws with this kit

    width, height = box[2] - box[0], box[3] - box[1]
    across = n if n <= CARD_ACROSS else math.ceil(n / 2)
    counts = [across] if across == n else [across, n - across]
    rise = CARD_RISE * height
    deep = height + rise * (len(counts) - 1)
    tall = deep + (CARD_HEADER + CARD_FOOT) * height
    pitch = CARD_PITCH * width
    wide = max((across - 1) * pitch + 2 * width, CARD_SLIMMEST * tall)
    x0, y0, x1, y1 = AREA
    fit = min((x1 - x0) / wide, (y1 - y0) / tall)
    middle, foot = (x0 + x1) / 2, (y0 + y1 + fit * tall) / 2
    left, top, w, h = middle - fit * wide / 2, foot - fit * tall, fit * wide, fit * tall
    base = foot - fit * CARD_FOOT * height
    item = f"pack-item-{uid}"
    laid = [
        (middle + fit * pitch * (c - (count - 1) / 2), base - fit * rise * row, fit)
        for row, count in enumerate(counts)
        for c in range(count)
    ]
    uses = "".join(_use(item, box, place) for place in reversed(laid))
    r = CARD_RADIUS
    card = (
        f"M{left + r:.1f},{top:.1f} h{w - 2 * r:.1f} a{r:g},{r:g} 0 0 1 {r:g},{r:g} "
        f"v{h - 2 * r:.1f} a{r:g},{r:g} 0 0 1 {-r:g},{r:g} h{-(w - 2 * r):.1f} "
        f"a{r:g},{r:g} 0 0 1 {-r:g},{-r:g} v{-(h - 2 * r):.1f} a{r:g},{r:g} 0 0 1 {r:g},{-r:g} Z"
    )
    strip = fit * CARD_HEADER * height * 0.8
    header = (
        f"M{left:.1f},{top + strip:.1f} v{-(strip - r):.1f} a{r:g},{r:g} 0 0 1 {r:g},{-r:g} "
        f"h{w - 2 * r:.1f} a{r:g},{r:g} 0 0 1 {r:g},{r:g} v{strip - r:.1f} Z"
    )
    slot = (
        f'<rect x="{middle - 22:.1f}" y="{top + 8:.1f}" width="44" height="10" rx="5" '
        f'fill="#ffffff" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
    )
    parts = [
        ground_shadow.ellipse(middle, foot, w / 2, 8.0),
        _path(card, CARD),
        _path(header, paint, LW_DETAIL),
        *_toned(card),
        slot,
    ]
    return (
        f'<g class="pack" data-count="{n}"><defs><g id="{item}">{body}</g></defs>'
        f"{''.join(parts)}{uses}</g>"
    )


_ABREAST = re.compile(r'<g class="abreast" data-pitch="([\d.]+)">')


def abreast(pitch: float, drawn: list[str]) -> list[str]:
    """``drawn``, one item of a pack, marked to lie beside the next one ``pitch`` of its own width
    away. Under 1 the items overlap, and each lies on the one to its right."""
    return [f'<g class="abreast" data-pitch="{pitch:g}">', *drawn, "</g>"]


def layout(body: str, parts: list[str], n: int, paint: str, uid: str, shape: str) -> str:
    """``body`` (the product's drawing on the sheet) drawn as a pack of ``n``: copies of it, a fan
    of them for a family of :data:`FANS`, a card of them for one of :data:`CARDED`, or the
    outer box and loose items above :data:`MOST_DRAWN`. ``parts`` are the shape's own elements,
    the box a copy is measured by."""
    box = sheet_extent.reach(_SHEET.format("".join(parts)))
    if box is None:
        return body
    if shape in FANS and n <= MOST_DRAWN and not _ABREAST.search(body):
        return _fanned(body, box, n, paint, uid, FANS[shape])
    if shape in CARDED and n <= MOST_DRAWN:
        return _carded(body, box, n, paint, uid)
    width, height = box[2] - box[0], box[3] - box[1]
    item = f"pack-item-{uid}"
    if n > MOST_DRAWN:
        front = _loose(width, height)
        before = outer_box(n, paint)
    else:
        beside = _ABREAST.search(body)
        spread = _risen if shape in RISING else places
        laid = (
            [(i * float(beside[1]) * width, 0.0, 1.0) for i in range(n)]
            if beside
            else spread(n, width, height)
        )
        front = fitted(laid, width, height)
        before = ""
    uses = "".join(_use(item, box, place) for place in reversed(front))
    return (
        f'<g class="pack" data-count="{n}"><defs><g id="{item}">{body}</g></defs>{before}{uses}</g>'
    )
