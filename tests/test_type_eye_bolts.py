"""Per-type gates for ``eye_bolts``, deepened from breadth (#829).

Copied from the acorn cap nut's gate file; each gate is about this type alone:

* uniqueness: no two SKUs of one (type, brand) are the same product;
* census conformance: every name the type publishes passes the census gate;
* provenance: each record says which chart its dimensions were read from, and
  claims no dimensional standard, because none was read;
* byte-determinism: two builds of the type, in two processes under two hash
  seeds, serialise identically;
* a golden slice: the type's committed records, reviewed in its own file;
* independence: every other type still builds as the committed golden has it.
  That this type builds the same alone as in the whole build, so building it or
  leaving it out moves no other type, is checked once for every type, in
  ``test_type_seam`` (#790).

And this type's own. The chart is restated here, apart from the module, so a
figure that moves in one of the two reds: an inch bolt's shank length, eye
diameters, overall length and working load limit are a row of the maker's inch
chart for its pattern and finish; a metric bolt's are a row of the metric
chart; the chart's own thread is the thread table's; both systems, both
patterns and the three finishes are built, and the breadth row's sizes are all
offered.
"""

from __future__ import annotations

import importlib
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest

import type_gates
from published import authored_attributes
from synthetic_ecommerce_data.core import price, typespec
from synthetic_ecommerce_data.core.dimensions import parse_length, parse_thread
from synthetic_ecommerce_data.domains.industrial import names, taxonomy
from test_attribute_names import CENSUS, OBSERVED
from test_catalog_brands_voice import unexplained_duplicates

KEY = "eye_bolts"

#: The committed slice: this type's flat records at the default build.
SLICE = Path(__file__).parent / "data" / "golden_slices" / f"{KEY}.jsonl"

#: Two thirds of the default build's SKUs, rounded down to a ten
#: (docs/adding-a-type.md "SKU floor"): it catches a collapse back to the
#: breadth row's 2 SKUs, and is not a target.
DEFAULT_SKU_FLOOR = 30

THREAD = "Thread Size"
SHANK = "Shank Length"
EYE_ID = "Inside Dia."
EYE_OD = "Outside Dia."
OVERALL = "Overall Length"
LOAD = "Load Capacity"
DIMENSIONS = (THREAD, SHANK, EYE_ID, EYE_OD, OVERALL)

#: The breadth row's size_values: each must be offered at the default build.
BREADTH_SIZES = ("1/4-20", "5/16-18", "3/8-16", "1/2-13", "M8x1.25", "M10x1.5")

PLAIN = "Plain Pattern"
SHOULDER = "Shoulder Pattern"
SELF_COLORED = "Plain"
FINISHES = {SELF_COLORED, "Zinc Plated", "Hot Dip Galvanized"}

MM = 25.4

_CHART = re.compile(r"Shank Length[^;]*read from the maker's forged eye bolt table")


def _f(text: str) -> float:
    """A chart figure as printed, ``1-21/32`` or ``3/4`` or ``2``, in inches."""
    return float(sum(Fraction(part) for part in text.split("-")))


#: The inch chart, "Standard shank lengths, plain and shoulder pattern": the
#: thread, the standard shank length, the eye's inside and outside diameter,
#: the overall length of the plain and of the shoulder pattern, and the working
#: load limit on a straight pull, lbf.
INCH = {
    "1/4-20": ("1", "3/4", "1-1/4", "2-1/4", "2-3/8", 500),
    "5/16-18": ("1-1/8", "7/8", "1-1/2", "2-5/8", "2-3/4", 900),
    "3/8-16": ("1-1/4", "1", "1-21/32", "2-29/32", "3-1/4", 1400),
    "7/16-14": ("1-3/8", "1-3/32", "1-27/32", "3-7/32", "3-5/8", 2000),
    "1/2-13": ("1-1/2", "1-3/16", "2-1/16", "3-9/16", "4", 2600),
    "9/16-12": ("1-5/8", "1-9/32", "2-9/32", "3-29/32", "4-1/2", 3200),
    "5/8-11": ("1-3/4", "1-3/8", "2-1/2", "4-1/4", "4-7/8", 4000),
    "3/4-10": ("2", "1-1/2", "2-13/16", "4-13/16", "5-1/4", 6000),
    "7/8-9": ("2-1/4", "1-11/16", "3-1/4", "5-1/2", "6", 7000),
    "1-8": ("2-1/2", "1-13/16", "3-9/16", "6-1/16", "7", 9000),
}

#: "Special shank lengths", either pattern, self-colored: the longer shanks
#: each thread is listed in, inches.
SPECIAL = {
    "1/4-20": (2, 3),
    "5/16-18": (2, 3, 4),
    "3/8-16": (2, 3, 4, 4.5),
    "7/16-14": (2, 3, 4, 4.5),
    "1/2-13": (2, 3, 4, 4.5),
    "9/16-12": (2, 3, 4, 4.5),
    "5/8-11": (2, 3, 4, 4.5),
    "3/4-10": (3, 4, 4.5, 5),
    "7/8-9": (3, 4, 4.5, 5),
    "1-8": (3, 4, 4.5, 5),
}

#: The metric chart, shoulder pattern: the thread as the chart writes it, the
#: shank length and the eye's inside diameter, mm, and the working load limit
#: in pounds.
METRIC = {
    "M6x1": (25.4, 19, 462),
    "M8x1.25": (31.7, 25, 992),
    "M10x1.5": (35.0, 28, 1628),
    "M12x1.75": (38.0, 30, 2266),
    "M14x2": (44.5, 35, 3520),
    "M16x2": (44.5, 35, 3520),
    "M18x2.5": (51.0, 38, 4708),
    "M20x2.5": (57.0, 43, 6292),
    "M24x3": (63.5, 46, 8470),
    "M27x3": (70.0, 51, 11440),
    "M30x3.5": (76.0, 55, 14080),
    "M36x4": (89.0, 63, 19734),
}


def _default_docs() -> list[dict]:
    return [json.loads(line) for line in type_gates.default_records(KEY)]


def _module():
    """The type's module, read in the tests that need it: until it exists the
    first two gates red on their assertions, not on an import."""
    return importlib.import_module(
        "synthetic_ecommerce_data.domains.industrial.product_types.fasteners." + KEY
    )


def _values(doc: dict) -> dict[str, str]:
    return {a["name"]: a["value"] for a in authored_attributes(doc)}


def _value(doc: dict, name: str) -> str:
    return _values(doc)[name]


def _inches(doc: dict, name: str) -> float:
    return parse_length(_value(doc, name)).inches


def _load(doc: dict) -> float:
    return float(re.sub(r"[^0-9.]", "", _value(doc, LOAD)))


def _metric(doc: dict) -> bool:
    return _value(doc, THREAD).startswith("M")


def test_the_type_is_modelled_in_its_own_module():
    assert KEY in typespec.modelled(), f"{KEY} is still a breadth row"


def test_the_default_build_is_deep():
    assert len(_default_docs()) >= DEFAULT_SKU_FLOOR


def test_no_two_skus_of_one_brand_are_the_same_product():
    docs = _default_docs()
    assert docs, f"{KEY} built nothing"
    assert unexplained_duplicates(docs, share=0.02) == []


def test_every_published_name_passes_the_census_gate():
    (path,) = taxonomy.LEAVES[KEY]
    emitted = {a["name"] for doc in _default_docs() for a in authored_attributes(doc)}
    assert emitted, f"{KEY} published no attribute"
    assert names.name_problems(emitted, OBSERVED, CENSUS, names.own_nouns(path)) == []


def test_the_provenance_names_the_chart_and_no_record_claims_a_standard():
    """Neither ASME B18.15 nor DIN 580 was read, so no record may claim one."""
    docs = _default_docs()
    problems, _ = type_gates.provenance_problems(docs, set(), DIMENSIONS)
    assert problems == [], problems[:10]
    unnamed = [d["sku"] for d in docs if not _CHART.search(d["dimension_provenance"])]
    assert unnamed == [], unnamed[:5]
    claimed = [d["sku"] for d in docs if "Standards" in _values(d)]
    assert claimed == [], claimed[:5]
    assert _module().SPEC.may_claim == frozenset()


def test_the_charts_own_thread_is_the_thread_tables():
    """The thread is read from ASME B1.1 and ISO 262 (#73); the chart prints
    its own, and the two agree on every row the module keeps."""
    module = _module()
    assert {module.inch_thread(row) for row in module.INCH_ROWS} == set(INCH)
    assert {module.metric_thread(row) for row in module.METRIC_ROWS} == set(METRIC)
    for row in module.INCH_ROWS:
        assert parse_thread(module.inch_thread(row)).tpi == pytest.approx(row.tpi), row
    for row in module.METRIC_ROWS:
        assert parse_thread(module.metric_thread(row)).pitch_in * MM == pytest.approx(row.p), row


def test_every_inch_bolt_is_a_row_of_the_inch_chart():
    stray = []
    for doc in _default_docs():
        if _metric(doc):
            continue
        values = _values(doc)
        thread, pattern = values[THREAD], values["Style"]
        row = INCH.get(thread)
        if row is None or pattern not in (PLAIN, SHOULDER):
            stray.append((doc["sku"], thread, pattern))
            continue
        shank, eye_id, eye_od, plain, shoulder, limit = row
        length = _inches(doc, SHANK)
        standard = abs(length - _f(shank)) < 1e-3
        special = any(abs(length - v) < 1e-3 for v in SPECIAL[thread])
        overall = _f(plain if pattern == PLAIN else shoulder)
        if (
            not (standard or special)
            # The longer shanks are listed self-colored only.
            or (special and values["Finish"] != SELF_COLORED)
            or abs(_inches(doc, EYE_ID) - _f(eye_id)) > 1e-3
            or abs(_inches(doc, EYE_OD) - _f(eye_od)) > 1e-3
            or _load(doc) != limit
            # The chart gives an overall length for the standard shank only.
            or (OVERALL in values) != standard
            or (standard and abs(_inches(doc, OVERALL) - overall) > 1e-3)
        ):
            stray.append((doc["sku"], thread, pattern, values))
    assert not stray, stray[:5]


def test_every_metric_bolt_is_a_row_of_the_metric_chart():
    stray = []
    for doc in _default_docs():
        if not _metric(doc):
            continue
        values = _values(doc)
        row = METRIC.get(values[THREAD])
        if (
            row is None
            or values["Style"] != SHOULDER
            or values["Finish"] not in (SELF_COLORED, "Hot Dip Galvanized")
            # To the chart's own precision: a feed that writes a metric bolt in
            # decimal inches reads back a hair off the millimetre.
            or round(_inches(doc, SHANK) * MM, 1) != row[0]
            or round(_inches(doc, EYE_ID) * MM) != row[1]
            or _load(doc) != row[2]
            # The metric chart prints neither.
            or EYE_OD in values
            or OVERALL in values
        ):
            stray.append((doc["sku"], values))
    assert not stray, stray[:5]


def test_every_breadth_size_is_offered_at_the_default_build():
    built = {_value(d, THREAD) for d in _default_docs()}
    assert set(BREADTH_SIZES) <= built, sorted(set(BREADTH_SIZES) - built)


def test_both_systems_both_patterns_and_every_finish_are_built_at_the_default_build():
    docs = _default_docs()
    assert {_metric(d) for d in docs} == {True, False}
    assert {_value(d, "Style") for d in docs} == {PLAIN, SHOULDER}
    # Finish is sparse (presence 0.85), so a record may leave it out.
    assert {_values(d).get("Finish") for d in docs} - {None} == FINISHES
    # A longer shank is offered too, not only each thread's standard one.
    assert any(not _metric(d) and OVERALL not in _values(d) for d in docs)


def test_the_price_is_scored_on_the_census_row():
    """The census measured 142 eye bolts as a breadth category; the deep type
    keeps that row (``price.DEEPENED_CENSUS``) and its model is measured."""
    assert KEY in price.DEEPENED_CENSUS
    assert KEY not in price.BREADTH_CENSUS
    assert price.model_for(KEY).measured


def test_two_builds_are_byte_identical():
    """In two processes: a set-order draw agrees with itself in one."""
    first, second = type_gates.builds_under_two_hash_seeds(KEY)
    assert first, f"{KEY} built nothing"
    report = type_gates.difference(first, second)
    if report:
        pytest.fail(f"{KEY} builds differently under two hash seeds: {report}")


def test_the_committed_golden_slice_is_a_fresh_build():
    """Regenerate with ``uv run python tests/test_type_eye_bolts.py``."""
    assert SLICE.is_file(), f"no golden slice at {SLICE}"
    committed = SLICE.read_text(encoding="utf-8").splitlines()
    report = type_gates.difference(committed, type_gates.default_records(KEY))
    if report:
        pytest.fail(f"{SLICE.name} is not a fresh build: {report}")


def test_every_other_type_builds_as_the_committed_golden_has_it():
    report = type_gates.others_moved_from_the_golden(KEY)
    if report:
        pytest.fail(report)


if __name__ == "__main__":
    SLICE.parent.mkdir(parents=True, exist_ok=True)
    SLICE.write_text(
        "".join(line + "\n" for line in type_gates.default_records(KEY)), encoding="utf-8"
    )
