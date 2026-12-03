"""Eye bolts, deepened from a breadth row into a modelled type (#829).

The breadth row offered six threads, two materials and two finishes on 2 SKUs.
A distributor's eye bolt space is a maker's size chart, and the one read here
is one a reviewer can open:

**Source.** A maker's catalog pages for forged machinery eye bolts,
https://www.chicagohardware.com/catalog/18_22_eyebolts.pdf (read 2026-12-03).
The pages cite ASME B30.26, which fixes no dimension; ASME B18.15 and DIN 580
were not read. So every figure below is that chart's, no record claims a
standard (``may_claim`` is empty), and the provenance names the maker's table.
FreeCAD_FastenersWB at ``fddd07af``, the commit the earlier #829 types pin,
has no eye bolt table.

* The inch chart, standard shank lengths, plain and shoulder pattern, 1/4" to
  1": the standard shank length, the eye's inside and outside diameter, the
  overall length of each pattern and the working load limit on a straight
  pull. Each pattern is listed self-colored, zinc plated and hot dip
  galvanized. The 1-1/8" to 1-1/2" rows are left out: the library's ASME B1.1
  table, which the thread is read from, stops at 1".
* The inch chart's special (longer) shank lengths, either pattern,
  self-colored only. The chart gives no overall length for them, so those
  SKUs publish none.
* The metric chart, shoulder pattern, M6 to M36, self-colored or hot dip
  galvanized: the shank length, the eye's inside diameter and the working load
  limit, which the chart prints in pounds. It prints neither an outside
  diameter nor an overall length, so a metric SKU publishes neither. The M7
  row is left out: ISO 262's table has no M7.

The thread is read from the library's ASME B1.1 (UNC) and ISO 262 (metric
coarse) tables (#73); the chart's own threads agree with them on every row
kept (the type's gate file checks). The working load limit is published as
``Load Capacity``, in pounds-force, the census name and the spelling the
turnbuckle uses. A line is one of three kinds, in rotation: an inch pattern
over a run of threads at each thread's standard shank, the metric shoulder
pattern over a run of threads, and one inch thread over its longer shanks.

Left out on purpose: stainless steel (the breadth row's second material; the
chart is forged carbon steel), the angular-pull limits (the census has one
load name), and a pack quantity: the census sold 77.5% of its eye bolts each.
"""

from __future__ import annotations

import contextlib
from collections.abc import Mapping
from typing import Any, NamedTuple

from synthetic_ecommerce_data.core import standards_library as library
from synthetic_ecommerce_data.core.dimensions import (
    DimensionParseError,
    parse_length,
    parse_thread,
)
from synthetic_ecommerce_data.core.drawing.model import Figure
from synthetic_ecommerce_data.core.price import PriceModel
from synthetic_ecommerce_data.core.typespec import TypeSpec
from synthetic_ecommerce_data.domains.industrial.drafts import retired
from synthetic_ecommerce_data.domains.industrial.drawing import primitives as P  # noqa: N812
from synthetic_ecommerce_data.domains.industrial.drawing.figures import Drawn
from synthetic_ecommerce_data.domains.industrial.newtypes import MM_PER_INCH, table_provenance
from synthetic_ecommerce_data.domains.industrial.vocab import AttrSpec

KEY = "eye_bolts"
ITEM = "Eye Bolt"
THREAD = "Thread Size"
SHANK = "Shank Length"
EYE_ID = "Inside Dia."
EYE_OD = "Outside Dia."
OVERALL = "Overall Length"
LOAD = "Load Capacity"

#: What the provenance calls the chart: no standard's table was read.
CHART = "maker's forged eye bolt"
INCH_THREADS = "ASME B1.1"
METRIC_THREADS = "ISO 262"

PLAIN = "Plain Pattern"
SHOULDER = "Shoulder Pattern"
SELF_COLORED = "Plain"
ZINC = "Zinc Plated"
GALVANIZED = "Hot Dip Galvanized"


class InchRow(NamedTuple):
    """One inch thread of the chart: its nominal diameter and threads per
    inch, the standard shank length, the eye's inside and outside diameter,
    the overall length of the plain and of the shoulder pattern (inches), the
    working load limit (lbf) and the longer shanks it is listed in (inches)."""

    size: str
    tpi: int
    shank: float
    eye_id: float
    eye_od: float
    plain: float
    shoulder: float
    limit: int
    special: tuple[float, ...]


#: The maker's inch chart, as printed (fractions written out in decimals).
INCH_ROWS = (
    InchRow("1/4", 20, 1.0, 0.75, 1.25, 2.25, 2.375, 500, (2.0, 3.0)),
    InchRow("5/16", 18, 1.125, 0.875, 1.5, 2.625, 2.75, 900, (2.0, 3.0, 4.0)),
    InchRow("3/8", 16, 1.25, 1.0, 1.65625, 2.90625, 3.25, 1400, (2.0, 3.0, 4.0, 4.5)),
    InchRow("7/16", 14, 1.375, 1.09375, 1.84375, 3.21875, 3.625, 2000, (2.0, 3.0, 4.0, 4.5)),
    InchRow("1/2", 13, 1.5, 1.1875, 2.0625, 3.5625, 4.0, 2600, (2.0, 3.0, 4.0, 4.5)),
    InchRow("9/16", 12, 1.625, 1.28125, 2.28125, 3.90625, 4.5, 3200, (2.0, 3.0, 4.0, 4.5)),
    InchRow("5/8", 11, 1.75, 1.375, 2.5, 4.25, 4.875, 4000, (2.0, 3.0, 4.0, 4.5)),
    InchRow("3/4", 10, 2.0, 1.5, 2.8125, 4.8125, 5.25, 6000, (3.0, 4.0, 4.5, 5.0)),
    InchRow("7/8", 9, 2.25, 1.6875, 3.25, 5.5, 6.0, 7000, (3.0, 4.0, 4.5, 5.0)),
    InchRow("1", 8, 2.5, 1.8125, 3.5625, 6.0625, 7.0, 9000, (3.0, 4.0, 4.5, 5.0)),
)


class MetricRow(NamedTuple):
    """One metric thread of the chart: d and its pitch, the shank length and
    the eye's inside diameter (mm), and the working load limit (lbf)."""

    d: int
    p: float
    shank: float
    eye_id: float
    limit: int


#: The maker's metric chart, shoulder pattern, as printed.
METRIC_ROWS = (
    MetricRow(6, 1.0, 25.4, 19.0, 462),
    MetricRow(8, 1.25, 31.7, 25.0, 992),
    MetricRow(10, 1.5, 35.0, 28.0, 1628),
    MetricRow(12, 1.75, 38.0, 30.0, 2266),
    MetricRow(14, 2.0, 44.5, 35.0, 3520),
    MetricRow(16, 2.0, 44.5, 35.0, 3520),
    MetricRow(18, 2.5, 51.0, 38.0, 4708),
    MetricRow(20, 2.5, 57.0, 43.0, 6292),
    MetricRow(24, 3.0, 63.5, 46.0, 8470),
    MetricRow(27, 3.0, 70.0, 51.0, 11440),
    MetricRow(30, 3.5, 76.0, 55.0, 14080),
    MetricRow(36, 4.0, 89.0, 63.0, 19734),
)

_UNIFIED = {row["size"]: row for row in library.table("asme_b1_1_unified_threads").rows}
_ISO = {row["size"]: row for row in library.table("iso_262_metric_threads").rows}


def inch_thread(row: InchRow) -> str:
    """The row's UNC designation, from ASME B1.1."""
    return f"{row.size}-{_UNIFIED[row.size]['unc_tpi']}"


def metric_thread(row: MetricRow) -> str:
    """The row's metric coarse designation, from ISO 262."""
    return f"M{row.d}x{_ISO[f'M{row.d}']['coarse_pitch_mm']:g}"


#: The three kinds of line, in rotation: an inch pattern over a run of
#: threads, the metric shoulder pattern over a run of threads, and one inch
#: thread over its longer shanks.
INCH, METRIC, LONG = "inch", "metric", "long"
KINDS = (INCH, METRIC, INCH, LONG)
#: (Style, Finish): what the inch chart lists at the standard shank.
INCH_COMBOS = tuple(
    (pattern, finish)
    for finish in (ZINC, SELF_COLORED, GALVANIZED)
    for pattern in (PLAIN, SHOULDER)
)
#: The metric chart's finishes; its one pattern is the shoulder.
METRIC_FINISHES = (SELF_COLORED, GALVANIZED)
#: The longer shanks are listed in either pattern, self-colored only.
PATTERNS = (PLAIN, SHOULDER)
#: How far along its chart each next line of a kind steps: prime to the inch
#: chart's ten rows and to the metric chart's twelve, so every thread comes
#: up. The metric lines start at M10 and step down, to M8, M6 and then round
#: to M36: the breadth row's two metric threads come first.
INCH_STRIDE = 3
METRIC_FIRST = 2
METRIC_STRIDE = 11


def _spec(name: str, scope: str, presence: float = 1.0, kind: str = "keyword") -> AttrSpec:
    return AttrSpec(name=name, scope=scope, presence=presence, kind=kind)


VOCAB = (
    _spec("Style", "line"),
    _spec("Material", "line"),
    # Always published: the chart lists a longer shank in one finish only.
    _spec("Finish", "line"),
    _spec("Thread Type", "line", 0.8),
    _spec(THREAD, "sku"),
    _spec(SHANK, "sku", kind="length"),
    _spec(EYE_ID, "sku", kind="length"),
    _spec(EYE_OD, "sku", kind="length"),
    _spec(OVERALL, "sku", kind="length"),
    _spec(LOAD, "sku", kind="count"),
)


def _run(rows: tuple[Any, ...], at: int, count: int) -> tuple[Any, ...]:
    """``count`` neighboring ``rows``, in their order. ``at`` is a row of
    ``rows``; the run starts as far along the starts that fit as ``at`` is
    along the rows, so the first row opens a run and the last one closes one."""
    if count >= len(rows):
        return rows
    last = len(rows) - 1
    start = (at * (len(rows) - count) + last // 2) // last
    return rows[start : start + count]


def provenance(kind: str) -> str:
    """Where each dimension a line of ``kind`` publishes came from: the
    maker's chart and the thread table."""
    dims = {
        INCH: (SHANK, EYE_ID, EYE_OD, OVERALL),
        LONG: (SHANK, EYE_ID, EYE_OD),
        METRIC: (SHANK, EYE_ID),
    }[kind]
    threads = METRIC_THREADS if kind == METRIC else INCH_THREADS
    return table_provenance(*((name, CHART) for name in dims), (THREAD, threads))


def _make(gen: Any, type_key: str, category: tuple[str, ...]) -> Any:
    # Imported here: generate.py imports the type tables, which discover this module.
    from synthetic_ecommerce_data.core import brands
    from synthetic_ecommerce_data.core.model import keyword_attribute, numeric_attribute
    from synthetic_ecommerce_data.domains.industrial.generate import ChildDraft, LineDraft

    rng = gen.rng
    kind = KINDS[gen._rotate(f"kind:{type_key}", len(KINDS))]
    # One counter per kind picks the row the line's run sits at and its
    # variant. The row steps along the chart by a stride prime to its length,
    # so a small build's few lines are spread over the chart, not all at its
    # small end; the variant moves on one more each time the rows come round,
    # so every pattern and finish meets every thread.
    if kind == INCH:
        turn = gen._rotate(f"inch:{type_key}", len(INCH_COMBOS) * len(INCH_ROWS))
        at = turn * INCH_STRIDE % len(INCH_ROWS)
        pattern, finish = INCH_COMBOS[(turn + turn // len(INCH_ROWS)) % len(INCH_COMBOS)]
    elif kind == METRIC:
        turn = gen._rotate(f"metric:{type_key}", len(METRIC_FINISHES) * len(METRIC_ROWS))
        at = (METRIC_FIRST + turn * METRIC_STRIDE) % len(METRIC_ROWS)
        pattern = SHOULDER
        finish = METRIC_FINISHES[(turn + turn // len(METRIC_ROWS)) % len(METRIC_FINISHES)]
    else:
        turn = gen._rotate(f"long:{type_key}", len(PATTERNS) * len(INCH_ROWS))
        at = turn * INCH_STRIDE % len(INCH_ROWS)
        pattern = PATTERNS[(turn + turn // len(INCH_ROWS)) % len(PATTERNS)]
        finish = SELF_COLORED
    brand = brands.pick_brand(rng, type_key, gen._exhausted)

    draft = LineDraft(
        item=ITEM,
        brand=brand,
        series=f"EB{rng.randint(100, 999)}",
        category=category,
        provenance=provenance(kind),
        standard="",
    )
    draft.line_attrs = [
        retired(keyword_attribute("Item", ITEM)),  # keeps the stream stable
        keyword_attribute("Style", pattern),
        keyword_attribute("Material", "Steel"),
        keyword_attribute("Finish", finish),
        keyword_attribute("Thread Type", "Metric Coarse" if kind == METRIC else "UNC"),
    ]
    draft.descriptors = [("Style", pattern)]

    system = "mm" if kind == METRIC else "in"
    style = gen._style(system)

    def child(thread: str, dims: list[tuple[str, float]], limit: int) -> None:
        made = ChildDraft(system=system)
        made.primary = keyword_attribute(THREAD, thread)
        made.attrs = [
            made.primary,
            *(gen._length(name, inches, style) for name, inches in dims),
            numeric_attribute(LOAD, f"{limit:,} lbf", float(limit)),
        ]
        draft.children.append(made)

    count = gen._variant_count()
    if kind == INCH:
        for row in _run(INCH_ROWS, at, count):
            overall = row.plain if pattern == PLAIN else row.shoulder
            dims = [(SHANK, row.shank), (EYE_ID, row.eye_id), (EYE_OD, row.eye_od)]
            child(inch_thread(row), [*dims, (OVERALL, overall)], row.limit)
    elif kind == METRIC:
        for metric in _run(METRIC_ROWS, at, count):
            dims = [(SHANK, metric.shank / MM_PER_INCH), (EYE_ID, metric.eye_id / MM_PER_INCH)]
            child(metric_thread(metric), dims, metric.limit)
    else:
        row = INCH_ROWS[at]
        for shank in _run(row.special, turn % len(row.special), count):
            dims = [(SHANK, shank), (EYE_ID, row.eye_id), (EYE_OD, row.eye_od)]
            child(inch_thread(row), dims, row.limit)
    return draft


# --- the drawing ------------------------------------------------------------------

# The chart gives none of the proportions below: they are nominal.
#: The eye's stock, in thread diameters, where the record publishes no
#: outside diameter (the metric chart). The inch chart's runs 0.86 to 1.0.
STOCK = 0.9
#: The shoulder's height and diameter, in thread diameters, where the record
#: publishes no overall length to read the height from.
SHOULDER_HEIGHT = 0.5
SHOULDER_DIA = 1.9
#: The share of the shank, from the tip, that is threaded.
THREAD_SHARE = 0.7
#: The drawing's extent (docs/adding-a-type.md "Figure and extent"), measured
#: over every row the charts admit, so any build fits it: the largest drawn is
#: the M36, 5.03 in wide across its eye and 9.24 in tall (a 1" shoulder
#: pattern on its 5" shank is 9.06 in).
EXTENT = (5.15, 9.35)


def _value(record: Mapping[str, str], name: str) -> float | None:
    try:
        return parse_length(record[name]).inches
    except (KeyError, DimensionParseError):
        return None


def figure(record: dict[str, str]) -> Drawn:
    """The bolt from the side, eye up: the forged eye, the shoulder of a
    shoulder pattern, and the shank, threaded to its tip."""
    thread = None
    with contextlib.suppress(KeyError, DimensionParseError):
        thread = parse_thread(record[THREAD])
    d = thread.major.inches if thread else 0.375
    shank = _value(record, SHANK)
    inside = _value(record, EYE_ID)
    read = thread is not None and shank is not None and inside is not None
    shank = shank or 3.5 * d
    inside = inside if inside and inside > d else 2.8 * d
    outside = _value(record, EYE_OD)
    if not outside or outside <= inside:
        outside = inside + 2 * STOCK * d
    collar = 0.0
    if record.get("Style") == SHOULDER:
        overall = _value(record, OVERALL)
        collar = overall - outside - shank if overall else 0.0
        if collar <= 0:
            collar = SHOULDER_HEIGHT * d
    r = d / 2
    fig = Figure(size_in=outside)
    P.ring(fig, (0.0, outside / 2), outside / 2, inside / 2)
    # The neck runs up into the eye's stock, so the two read as one forging.
    neck = outside - (outside - inside) / 4
    if collar:
        P.shank(fig, r, neck, outside)
        P.round_body(fig, SHOULDER_DIA * d, outside, outside + collar)
    top = outside + collar
    tip = top + shank
    thread_top = tip - THREAD_SHARE * shank
    P.shank(fig, r, neck if not collar else top, thread_top)
    pitch = max(thread.pitch_in if thread else d / 8, (tip - thread_top) / 24)
    P.thread(fig, r, thread_top, tip, pitch, chamfer_length=min(pitch, r / 2))
    source = "record" if read else ("partial" if thread else "nominal")
    return Drawn(fig, source)


# --- price ------------------------------------------------------------------------

#: The census's eye-bolt endings (``breadth_categories.eye_bolts.endings``).
ENDINGS = {
    "other": 0.5775,
    "other .x5": 0.1972,
    ".00": 0.1197,
    "other .x9": 0.0423,
    ".49": 0.0211,
    ".99": 0.0141,
    ".50": 0.0141,
    ".95": 0.007,
    ".97": 0.007,
}

#: Fitted by hand to the census's 142 eye-bolt prices (p10 3.469, p50 14.735,
#: p90 62.405 USD; ``price.DEEPENED_CENSUS``): the anchor and the two noises,
#: scored by the p50 and p90/p10 rows at both sizes (default 14.72 USD and
#: 19.59, --lines 39000 14.73 USD and 16.24, against 14.735 USD and 17.99).
#: The slope is the census's on the thread (1.703, twelve cells and 99 SKUs).
#: The noise is loud because the census's is: one spec's dearest brand is 7.2
#: times its cheapest at the median (``brand_spread_same_spec``). It is split
#: between the group and the SKU because the default build has few groups:
#: with the group carrying most of it (0.65 and 0.4) the default p90/p10
#: lands at 27.0, above the band's 23.9. A deepened breadth row has no order
#: row, so the SKU noise is not scored against the census's share of larger
#: threads that cost more (0.943), which a noise of 0.6 is too loud for. The
#: census sold 77.5% of them each, so a SKU is one bolt and the model has no
#: pack term. It measures no price on length for eye bolts, so a longer shank
#: does not move the price.
PRICE = PriceModel(
    # @fit-begin
    8.5, 0.375, 1.703, 0.5, 0.6,
    # @fit-end
    endings=ENDINGS,
)  # fmt: skip


SPEC = TypeSpec(
    KEY,
    category=("Fasteners", "Specialty Bolts", "Eye Bolts"),
    standards_family="fastener",
    vocab=VOCAB,
    figure=figure,
    extent=EXTENT,
    make=_make,
    share=0.012,
    price=PRICE,
    may_claim=frozenset(),
    key_attributes=(THREAD,),
    unit_primary=THREAD,
    compat=False,
    use_lines=(
        "Its forged eye gives a sling hook, shackle or cable a point to lift or tie down from.",
        "A shoulder pattern seats against the load, which a plain pattern's bare shank does not.",
    ),
)
