"""Every value the catalog claims to offer reaches at least one document.

The defect class this exists to catch is a **silent hole**: the generator
offers a list of sizes, draws from it once per line, and a value that never
happens to be drawn simply is not in the catalog. Nothing fails, nothing is
logged, and the only way anyone finds out is a shopper asking for it.

Measured before the rotations in
:meth:`~synthetic_ecommerce_data.domains.industrial.generate.Generator._rotate` went
in, on the committed catalog, over ``facets_num.milling_dia`` at +/- 0.02 mm::

    11 mm ->  0 documents        control   2.5 mm ->  5
    15 mm ->  0 documents                  4 mm   -> 33
    25 mm ->  0 documents                  20 mm  -> 31

Three of the reference distributor's twelve end-mill patterns therefore had no correct
answer available, one of them -- ``25mm end mill`` -- the demo's own headline
case. The thread size ``7/16-14`` was absent for the same reason on the other
side of the catalog, blocking the one query the reference distributor singled out as hard.

So the assertions here are stated over the WHOLE catalog and derived from the
offered lists rather than from a copy of them: the series in
:mod:`~synthetic_ecommerce_data.domains.industrial.series` and the extracted tables
in :mod:`~synthetic_ecommerce_data.domains.industrial.standards` are the same lists
the generator draws from, so a value added to either is checked the day it
appears and not the day somebody remembers to add it here.

Every one of them runs twice, against the committed files and against a fresh
build -- see ``SOURCES`` below for why neither alone is enough.
"""

from __future__ import annotations

import functools
import json
import re
from pathlib import Path

import pytest

from published import authored_name
from synthetic_ecommerce_data.core import typespec
from synthetic_ecommerce_data.core.letter_case import sentence_case
from synthetic_ecommerce_data.domains.industrial import compat, series, standards
from type_key import type_key_of

GOLDEN_DIR = Path(__file__).resolve().parents[1] / "golden-catalog"
REBUILD = "uv run ecom-generate build --out golden-catalog"

MM_PER_INCH = 25.4

#: The tolerance the issue measured at: a published 11.00 mm and a published
#: 7/16" (11.1125 mm) are different sizes and must not answer for each other.
MM_TOLERANCE = 0.02

#: The three sizes the reference distributor's own patterns name. Pinned BESIDE the derived
#: sweep rather than instead of it: the sweep proves every offered size
#: reaches a document, and these three prove the offered list is the one the
#: reference distributor asks for. A sweep alone stays green if all three are deleted from
#: the series.
REFERENCE_METRIC_DIAS = (11.0, 15.0, 25.0)

#: And the thread size, on the product type the reference distributor's query names.
REFERENCE_THREAD = "7/16-14"
HEX_BOLT_TYPE = "bolt_hex"


#: Every property here is asserted against TWO sources, and both are needed.
#:
#: ``committed`` is ``golden-catalog/``, the artifact anyone can read without
#: running a build. Asserting against it is what stops a careless
#: ``ecom-generate build && git commit -a`` from a broken generator sailing
#: through, and it is why ``test_catalog_golden`` states its headline numbers
#: that way too.
#:
#: ``generated`` is a fresh build in memory. Without it every property here
#: would be unprovable by mutation: a defect planted in the generator does not
#: move the committed bytes, so a test reading only those stays green while the
#: generator is broken -- which is exactly the shape of the failure this
#: repository keeps finding.
SOURCES = ("committed", "generated")


@functools.cache
def _generated_catalog() -> tuple[list[dict], list[dict]]:
    """One fresh build per process: a shuffled order rebuilds a module fixture on every switch."""
    from synthetic_ecommerce_data.core import emit
    from synthetic_ecommerce_data.core.config import GeneratorConfig
    from synthetic_ecommerce_data.domains.industrial.generate import generate

    built = generate(GeneratorConfig())
    return list(emit.iter_flat(built)), list(emit.iter_nested(built))


@pytest.fixture(scope="module", params=SOURCES)
def catalog(request) -> tuple[list[dict], list[dict]]:
    if request.param == "committed":

        def read(name: str) -> list[dict]:
            with (GOLDEN_DIR / name).open(encoding="utf-8") as handle:
                return [json.loads(line) for line in handle]

        return read("flat.jsonl"), read("nested.jsonl")

    return _generated_catalog()


@pytest.fixture(scope="module")
def flat_docs(catalog: tuple[list[dict], list[dict]]) -> list[dict]:
    return catalog[0]


def _milling_dias_mm(docs: list[dict]) -> list[tuple[float, str]]:
    """Every published cutting diameter, in millimetres, with its product type.

    Read out of ``facets_num``, which the emitter parses back out of the
    published STRING -- so this is the magnitude a range facet would actually
    filter on, not the magnitude the generator started from.
    """
    return [
        (doc["facets_num"]["milling_dia"] * MM_PER_INCH, type_key_of(doc))
        for doc in docs
        if "milling_dia" in doc.get("facets_num", {})
    ]


def test_every_offered_metric_cutting_diameter_reaches_a_document(flat_docs: list[dict]) -> None:
    published = _milling_dias_mm(flat_docs)
    assert published, "no document publishes a cutting diameter at all"
    missing = [
        dia
        for dia in series.METRIC_CUTTING_DIAS
        if not any(abs(value - dia) < MM_TOLERANCE for value, _ in published)
    ]
    assert missing == [], (
        f"{len(missing)} metric cutting diameter(s) the series offers reach no "
        f"document: {missing}. A size in the series and not in the catalog is a "
        f"query with no correct answer, and nothing else in this suite notices. "
        f"Regenerate with `{REBUILD}`."
    )


def test_every_offered_imperial_cutting_diameter_reaches_a_document(flat_docs: list[dict]) -> None:
    published = [value for value, _ in _milling_dias_mm(flat_docs)]
    missing = [
        str(dia)
        for dia in series.IMPERIAL_CUTTING_DIAS
        if not any(abs(value - float(dia) * MM_PER_INCH) < MM_TOLERANCE for value in published)
    ]
    assert missing == [], (
        f"{len(missing)} inch cutting diameter(s) the series offers reach no document: {missing}"
    )


@pytest.mark.parametrize("dia", REFERENCE_METRIC_DIAS)
@pytest.mark.parametrize("type_key", ["end_mill_square", "end_mill_ball"])
def test_the_sizes_the_reference_distributor_asks_for_exist_in_both_end_mill_styles(
    flat_docs: list[dict], dia: float, type_key: str
) -> None:
    """Both styles, because two of the three patterns name one.

    ``15 mm ball end mills`` is a style and a size together, and a catalog
    that carries the size only as a square end mill answers it with the wrong
    product rather than with nothing -- which is worse, because it looks like
    an answer.
    """
    count = sum(
        1
        for value, published_type in _milling_dias_mm(flat_docs)
        if published_type == type_key and abs(value - dia) < MM_TOLERANCE
    )
    assert count > 0, (
        f"no {type_key} document publishes a {dia:g} mm cutting diameter. "
        f"The reference distributor's pattern for this size has no correct answer."
    )


def test_a_25_mm_cutting_diameter_has_exactly_one_spelling(
    flat_docs: list[dict],
) -> None:
    """``25mm``, and nothing else -- the shopper's own spelling.

    This test used to assert the OPPOSITE: that the catalog spelled this
    diameter ``25.00mm`` while a shopper typed ``25mm``, on the reasoning that
    the mismatch was the defect the rewrite policy demonstrated bridging. The
    ruling on elastic/prism#9284 removed that premise. The spelling variation
    was never the reference distributor's -- their facet values carry one spelling per
    value -- so it was a defect we invented and then built a bridge over.

    What replaces it is stronger than the old assertion, because it counts
    rather than looks up: **one** spelling, not "``25mm`` is among them". A
    catalog that published both would satisfy an ``in`` check and still split
    this size across two facet buckets.
    """
    spellings = {
        value
        for doc in flat_docs
        if "milling_dia" in doc.get("facets_num", {})
        and abs(doc["facets_num"]["milling_dia"] * MM_PER_INCH - 25.0) < MM_TOLERANCE
        for value in doc["facets"].get("milling_dia", [])
        # Unit mixing (a separate measured defect class) restates a dimension in the
        # OTHER system's one canonical spelling (``0.9843"``): a second system, not
        # a second spelling of the metric value. Whether a 25 mm row is hit is a
        # draw, so it moves with any change to the generator's random stream (#404).
        if value.endswith("mm")
    }
    assert spellings == {"25mm"}, (
        f"a 25 mm cutting diameter is published as {sorted(spellings)}. Exactly "
        f"one spelling is the property: every extra spelling is an extra facet "
        f"bucket for one size."
    )


#: Every type's declaration, for the two fields the size sweep reads.
SPECS = typespec.discover()


def _line_standard(doc: dict) -> str:
    """The standard ``doc``'s line was built to.

    A type whose provenance is a sentence declares how to read the standard
    from the record's own attributes. No document field carries it: the
    ``Standards`` attribute is drawn at a presence of 0.40, so keying on
    it would leave most lines out of the sweep.
    """
    spec = SPECS.get(type_key_of(doc))
    if spec is not None and spec.sizes and spec.line_standard is None:
        # Its provenance is a sentence naming the one table each dimension was
        # read from (``... read from the ISO 7040 table``); two thin series
        # share every attribute but that table, so the sentence is the source.
        named = TABLE_NAMED.findall(doc["dimension_provenance"])
        if len(set(named)) == 1:
            return named[0]
    if spec is None or spec.line_standard is None:
        return doc["dimension_provenance"]
    return spec.line_standard(
        {authored_name(type_key_of(doc), a["name"]): a["value"] for a in doc["attributes"]}
    )


#: The table a provenance sentence names: ``read from the ISO 7040 table``.
TABLE_NAMED = re.compile(r"read from the (.+?) table")


@functools.cache
def _offered_sizes(standard: str) -> tuple[str, ...] | None:
    """What ``standard`` offers: its extraction, else a type's declaration."""
    if standards.has_extraction(standard):
        return standards.available_sizes(standard)
    declared = [spec.sizes[standard] for spec in SPECS.values() if standard in spec.sizes]
    return declared[0] if declared else None


def _coverage_problems(docs: list[dict]) -> list[str]:
    """Every standard whose offered sizes some line was never built to.

    Fails closed: a standard with neither an extraction nor a declared table
    is a problem, not a skip, because a mistyped standard is exactly what a
    skip would hide. A declared standard no document reached at all is swept
    too, so dropping a whole table cannot pass by leaving no key behind.
    """
    published = _sizes_by_standard(docs)
    declared = {standard for spec in SPECS.values() for standard in spec.sizes}
    problems: list[str] = []
    for standard in sorted(published.keys() | declared):
        offered = _offered_sizes(standard)
        if offered is None:
            problems.append(f"{standard}: no extraction and no declared sizes")
            continue
        missing = sorted(set(offered) - published.get(standard, set()))
        if missing:
            problems.append(f"{standard}: {missing}")
    return problems


def test_a_standard_with_no_table_is_a_problem_not_a_skip(flat_docs: list[dict]) -> None:
    """The plant is a mistyped standard on a real record: it must red."""
    doc = next(d for d in flat_docs if d["dimension_provenance"] == "ISO 4762")
    planted = {**doc, "dimension_provenance": "ISO 4762X"}
    problems = _coverage_problems([*flat_docs, planted])
    assert problems == ["ISO 4762X: no extraction and no declared sizes"]


def test_a_declared_size_no_line_reaches_is_a_problem(flat_docs: list[dict]) -> None:
    """The review's plant on #59: drop M24 and 1" from the set screw tables.

    Dropping the rows leaves no line built to either size, which is what
    leaving out their documents reproduces here.
    """
    dropped = [
        doc
        for doc in flat_docs
        if not (
            type_key_of(doc) == "set_screws_hex_socket"
            and doc["facets"]["thread_designation"][0].split("x")[0].rsplit("-", 1)[0]
            in ("M24", "1")
        )
    ]
    assert _coverage_problems(dropped) == [
        "ASME B18.3.5A: ['1']",
        "ASME B18.3.5B: ['1']",
        "ASME B18.3.5C: ['1']",
        "ASME B18.3.5D: ['1']",
        "ISO 4026: ['M24']",
        "ISO 4027: ['M24']",
        "ISO 4028: ['M24']",
        "ISO 4029: ['M24']",
    ]


def test_a_declared_standard_no_line_was_built_to_is_swept_whole(flat_docs: list[dict]) -> None:
    """Dropping a whole point style leaves no key behind; the declaration still reds it."""
    dropped = [
        doc
        for doc in flat_docs
        if not (
            type_key_of(doc) == "set_screws_hex_socket"
            and (sentence_case("Point Type"), "Dog Point")
            in [(a["name"], a["value"]) for a in doc["attributes"]]
        )
    ]
    assert _coverage_problems(dropped) == [
        "ASME B18.3.5C: ['#0', '#1', '#10', '#2', '#3', '#4', '#5', '#6', '#8', '1', "
        "'1/2', '1/4', '3/4', '3/8', '5/16', '5/8', '7/16', '7/8']",
        "ISO 4028: ['M1.6', 'M10', 'M12', 'M16', 'M2', 'M2.5', 'M20', 'M24', 'M3', "
        "'M4', 'M5', 'M6', 'M8']",
    ]


LOCK_NUT = "lock_nuts_nylon_insert"


def _lock_nuts(docs: list[dict], *, built_to: str = "", sizes: tuple[str, ...] = ()) -> list[dict]:
    """The lock nut lines, optionally those built to ``built_to`` or of ``sizes``.

    ``sizes`` are whole designations (``M24x3``), as ``thread_designation`` publishes them.
    """
    return [
        doc
        for doc in docs
        if type_key_of(doc) == LOCK_NUT
        and built_to in doc["dimension_provenance"]
        and (not sizes or any(v in sizes for v in doc["facets"]["thread_designation"]))
    ]


def test_a_type_that_publishes_thread_size_declares_the_sizes_it_builds_to() -> None:
    """The lock nut's lines claim these five tables; each is declared apart from its rows."""
    assert set(SPECS[LOCK_NUT].sizes) == {
        "ASME B18.2.2",
        "DIN 985",
        "ISO 10511",
        "ISO 10512",
        "ISO 7040",
    }


def test_a_lock_nut_size_no_line_reaches_is_a_problem(flat_docs: list[dict]) -> None:
    """The plant is a size dropped from one table: ISO 7040 loses M24 only.

    DIN 985 also has an M24 row and must not answer for it.
    """
    gone = {id(doc) for doc in _lock_nuts(flat_docs, built_to="ISO 7040", sizes=("M24x3",))}
    assert gone, "the plant found no ISO 7040 M24 lock nut"
    dropped = [doc for doc in flat_docs if id(doc) not in gone]
    assert _coverage_problems(dropped) == ["ISO 7040: ['M24']"]


def test_a_fine_pitch_lock_nut_row_no_line_reaches_is_a_problem(flat_docs: list[dict]) -> None:
    """A fine row is its own size: ISO 10512 M10x1 is not answered by M10x1.25."""
    gone = {id(doc) for doc in _lock_nuts(flat_docs, built_to="ISO 10512", sizes=("M10x1",))}
    assert gone, "the plant found no ISO 10512 M10x1 lock nut"
    dropped = [doc for doc in flat_docs if id(doc) not in gone]
    assert _coverage_problems(dropped) == ["ISO 10512: ['M10x1']"]


def test_an_inch_lock_nut_size_no_line_reaches_is_a_problem(flat_docs: list[dict]) -> None:
    """The inch lines are built to the ASME B18.2.2 hex nut's flats: drop the 1" rows."""
    gone = {id(doc) for doc in _lock_nuts(flat_docs, sizes=("1-8", "1-12"))}
    assert gone, "the plant found no 1 inch lock nut"
    dropped = [doc for doc in flat_docs if id(doc) not in gone]
    assert _coverage_problems(dropped) == ["ASME B18.2.2: ['1', '1-12']"]


def test_a_lock_nut_standard_no_line_was_built_to_is_swept_whole(flat_docs: list[dict]) -> None:
    gone = {id(doc) for doc in _lock_nuts(flat_docs, built_to="ISO 10511")}
    assert gone, "the plant found no ISO 10511 lock nut"
    dropped = [doc for doc in flat_docs if id(doc) not in gone]
    assert [p.split(":")[0] for p in _coverage_problems(dropped)] == ["ISO 10511"]


def _thread_sizes(doc: dict) -> list[str]:
    """The thread designations ``doc`` publishes for the sweep to read.

    Every designation is published as ``thread_designation`` (#1408), so the name its type
    authored tells them apart. A ``Dia./Thread Size`` is read from every line. A ``Thread Size``
    is read only from a type that declares the sizes it builds to (``TypeSpec.sizes``): the
    breadth rows and the conventional-series types author it too, built to no
    standard, and the sweep fails closed on a standard it cannot look up.
    """
    type_key = type_key_of(doc)
    authored = authored_name(type_key, "Thread designation")
    spec = SPECS.get(type_key)
    if authored == "Dia./Thread Size" or (spec is not None and spec.sizes):
        return list(doc["facets"].get("thread_designation", []))
    return []


def _sizes_by_standard(docs: list[dict]) -> dict[str, set[str]]:
    """Which thread sizes each standard's lines actually published.

    The published designation is ``M6x1`` or ``7/16-14``; the standard's own
    size is ``M6`` or ``7/16``, so the designation is cut back to it rather
    than compared against a second table of designations.
    """
    seen: dict[str, set[str]] = {}
    for doc in docs:
        standard = _line_standard(doc)
        offered = _offered_sizes(standard) or ()
        for value in _thread_sizes(doc):
            # A standard that offers a fine-pitch row declares its whole
            # designation (``M10x1``, ``1/4-28``): the row is its own size, and
            # the coarse row of the same diameter must not answer for it.
            if value in offered:
                seen.setdefault(standard, set()).add(value)
                continue
            size = value.split("x")[0] if value.startswith("M") else value.rsplit("-", 1)[0]
            # Otherwise a fine-pitch line is the near-miss sibling of a standard's
            # size, not one of the sizes the (coarse-thread) standard offers; its
            # provenance names the fine-pitch standard or says it claims none.
            if value in compat.fine_threads(size, value.startswith("M")):
                continue
            seen.setdefault(standard, set()).add(size)
    return seen


def test_every_size_every_fastener_standard_offers_reaches_a_document(
    flat_docs: list[dict],
) -> None:
    """Derived from the extraction, so a size added upstream is swept at once.

    ``available_sizes`` already excludes what the source does not carry -- the
    ``M20`` button head is recorded ``present_in_source: false`` and is not
    expected here -- so this asserts exactly the set the catalog claims.
    """
    assert _sizes_by_standard(flat_docs), "no document carries a thread size"
    problems = _coverage_problems(flat_docs)
    assert problems == [], (
        "a standard offers sizes no line was ever built to: "
        + "; ".join(problems)
        + f". Regenerate with `{REBUILD}`."
    )


def test_the_thread_size_the_reference_parametric_query_names_exists(
    flat_docs: list[dict],
) -> None:
    rows = [
        doc for doc in flat_docs if REFERENCE_THREAD in doc["facets"].get("thread_designation", [])
    ]
    assert rows, f"no document publishes {REFERENCE_THREAD}"
    hex_rows = [doc for doc in rows if type_key_of(doc) == HEX_BOLT_TYPE]
    assert hex_rows, (
        f"{len(rows)} document(s) publish {REFERENCE_THREAD} and none of them is a "
        f"hex head bolt, which is the product the reference distributor's query names"
    )


def test_the_lengths_published_for_that_size_are_the_standards_own(
    flat_docs: list[dict],
) -> None:
    """Not an arithmetic series invented to fill the gap.

    Every ``Length`` a 7/16 hex bolt publishes has to be one of the lengths
    ``ASME B18.2.1`` offers at that size -- the nominal list filtered to the
    per-size range, exactly as the upstream workbench computes it.
    """
    from synthetic_ecommerce_data.core.dimensions import DimensionParseError, parse_length

    offered = standards.offered_lengths_in("ASME B18.2.1", "7/16")
    assert offered, "the extraction carries no offered lengths for a 7/16 hex bolt"
    stray: list[tuple[str, str]] = []
    checked = 0
    for doc in flat_docs:
        if type_key_of(doc) != HEX_BOLT_TYPE:
            continue
        if REFERENCE_THREAD not in doc["facets"].get("thread_designation", []):
            continue
        for value in doc["facets"].get("length", []):
            try:
                inches = parse_length(value).inches
            except DimensionParseError:
                continue  # a deliberately malformed value; another SKU will do
            checked += 1
            if not any(abs(inches - length) < 0.002 for length in offered):
                stray.append((doc["sku"], value))
    assert checked > 0, "no 7/16 hex bolt publishes a parseable length"
    assert stray == [], (
        f"{len(stray)} 7/16 hex bolt length(s) are not lengths the standard offers: {stray[:5]}"
    )


def test_the_reference_parametric_query_has_an_answer(flat_docs: list[dict]) -> None:
    """All four attribute-value pairs on ONE record, not four counts.

        hex head cap screw: 7/16-14, 1-3/4" length,
        grade 8 steel, zinc finish

    A parametric query ANDs its terms, so a catalog carrying 116 Grade 8
    records and 547 Zinc Plated ones answers nothing unless some record
    carries both -- beside the thread size, beside a length, on a
    hex head (``Length under Head`` is not published: it repeated ``Length``, #497).
    The length is asserted as "publishes one at all" rather than as
    1-3/4" exactly, because which lengths a line stocks is a property of the
    line; that the four attributes CO-OCCUR is the property this checks.
    """
    answers = [
        doc
        for doc in flat_docs
        if type_key_of(doc) == HEX_BOLT_TYPE
        and REFERENCE_THREAD in doc["facets"].get("thread_designation", [])
        and "Grade 8" in doc["facets"].get("grade", [])
        and "Zinc Plated" in doc["facets"].get("finish", [])
        and doc["facets"].get("length")
        and "Hex" in doc["facets"].get("head_type", [])
    ]
    assert answers, (
        "no record carries 7/16-14, Grade 8, Zinc Plated and a length "
        "together on a hex head, so the reference distributor's parametric example resolves to "
        "an empty set however good the rewriting is"
    )


@pytest.mark.parametrize("facet", ["grade", "finish"])
def test_one_thread_size_is_not_locked_to_one_grading_or_one_finish(
    flat_docs: list[dict], facet: str
) -> None:
    """The aliasing the hex bolt rotation's phase offsets exist to prevent.

    A hex bolt line's size, grading and finish all turn on one line counter.
    When those wheels stay in step their periods -- six or nine sizes, two
    gradings, three finishes -- divide each other, and every line at one size
    comes out with the SAME grading and the SAME finish::

        M6x1     ['Class 10.9']  ['Zinc Plated']
        M8x1.25  ['Class 8.8']   ['Plain']

    one value each, on every line of that size. The catalog-wide counts stay
    healthy -- all four gradings and all three finishes keep their documents --
    so nothing a global sweep asks would notice. What a shopper meets is two
    facets that cannot narrow anything: filter to one thread size and the
    Grade control offers a single value.

    **Grouped by PUBLISHED SIZE, not by (standard, size).** The first version
    of this grouped by both and measured nothing worth measuring: each of the
    three metric standards offers nine sizes and gets nine lines, so every
    (standard, size) group held exactly one line and was skipped, and the
    check ran on the six inch sizes -- the half that was not broken -- while
    9 of 9 metric sizes were locked on both facets. A shopper filters by
    thread size; ``dimension_provenance`` is faceted too, but narrowing by
    size alone is the natural action and the one this is about.
    """
    lines: dict[str, dict[str, set[str]]] = {}
    for doc in flat_docs:
        if type_key_of(doc) != HEX_BOLT_TYPE:
            continue
        sizes = doc["facets"].get("thread_designation", [])
        if not sizes:
            continue
        lines.setdefault(sizes[0], {}).setdefault(doc["product_id"], set()).update(
            doc["facets"].get(facet, [])
        )

    checked = 0
    locked: list[tuple[str, list[str]]] = []
    for size, by_line in sorted(lines.items()):
        publishing = [values for values in by_line.values() if values]
        if len(publishing) < 2:
            continue
        checked += 1
        values = sorted({value for published in publishing for value in published})
        if len(values) < 2:
            locked.append((size, values))
    assert checked >= 15, (
        f"only {checked} thread size(s) are carried by two hex bolt lines that "
        f"both publish {facet}; the catalog offers fifteen and this proves "
        f"little about the ones it skipped"
    )
    assert locked == [], (
        f"{len(locked)} of {checked} thread size(s) publish exactly one {facet} "
        f"across every line that carries them: {locked[:5]}"
    )


#: An ISO 898-1 property class as a shopper reads it: ``Class 10.9``, ``Grade
#: 12.9 Alloy Steel``. Anchored on the word, so a 12.9 mm length is not one.
ISO_PROPERTY_CLASS = re.compile(r"\b(?:Class|Grade)\s+(?:8\.8|10\.9|12\.9)(?![\d])")

#: An SAE J429 grade: ``Grade 5``, ``Grade 8``. ``(?!\.\d)`` keeps ``Grade 8.8``
#: out, which is the ISO class and not this.
SAE_GRADE = re.compile(r"\bGrade\s+(?:2|5|8)(?![\d]|\.\d)")

#: A thread designation: ``M8x1.25`` is metric, ``5/16-18`` and ``#10-32`` are not.
#: Read off the facet every fastener family publishes it under, so the families
#: are found by their data and a new one is covered the day it is added.
THREAD_SIZE_FACETS = ("thread_size", "thread_designation")


def _published_strings(value: object) -> list[str]:
    """Every string a document publishes, whatever field it sits in."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for item in value.values() for text in _published_strings(item)]
    if isinstance(value, list):
        return [text for item in value for text in _published_strings(item)]
    return []


def _thread_system(doc: dict) -> str | None:
    """``"metric"`` or ``"inch"`` from the thread designations the document publishes.

    ``None`` when it publishes none or both (an assortment kit lists sizes of
    each system and belongs to neither).
    """
    systems = {
        "metric" if size.startswith("M") else "inch"
        for facet in THREAD_SIZE_FACETS
        for size in doc["facets"].get(facet, [])
    }
    return systems.pop() if len(systems) == 1 else None


def test_no_document_carries_a_grading_from_the_other_measurement_system(
    flat_docs: list[dict],
) -> None:
    """``Class 10.9`` and ``Grade 12.9`` are metric property classes, ``Grade 8`` an SAE one.

    A ``7/16-14`` bolt graded ``Class 10.9`` is a designation that does not
    exist, and the catalog published them: the grade was drawn from one pool
    of four regardless of which standard the line was built to. The reference distributor's
    own query lands on exactly this pair of fields, which is how it surfaced.

    The same mistake survived that fix in a neighbouring family, in a different
    field: the inch socket, flat, button and low head cap screws published
    ``Grade 12.9 Alloy Steel`` as their ``Material`` (#17). So the check is over
    the WHOLE catalog and EVERY published string, and which documents are inch
    and which metric is read from their own thread designation, not from a list
    of the families that happen to have a grading.
    """
    inch = metric = own_iso = own_sae = 0
    iso_on_inch: list[tuple[str, str]] = []
    sae_on_metric: list[tuple[str, str]] = []
    for doc in flat_docs:
        system = _thread_system(doc)
        if system is None:
            continue
        inch += system == "inch"
        metric += system == "metric"
        texts = _published_strings(doc)
        has_iso = any(ISO_PROPERTY_CLASS.search(text) for text in texts)
        has_sae = any(SAE_GRADE.search(text) for text in texts)
        own_iso += system == "metric" and has_iso
        own_sae += system == "inch" and has_sae
        if system == "inch" and has_iso:
            iso_on_inch.append((type_key_of(doc), doc["sku"]))
        if system == "metric" and has_sae:
            sae_on_metric.append((type_key_of(doc), doc["sku"]))
    assert inch > 1000 and metric > 1000, (
        f"only {inch} inch and {metric} metric documents were classified by thread size; "
        f"the check is proving little"
    )
    # Each grading must be published on its OWN system somewhere, or a typo in
    # either pattern would pass the two checks below on every catalog.
    assert own_iso > 0, "no metric document publishes an ISO property class"
    assert own_sae > 0, "no inch document publishes an SAE grade"
    assert iso_on_inch == [], (
        f"{len(iso_on_inch)} inch-thread document(s) publish an ISO 898-1 property class, "
        f"which cannot apply to them: {sorted(set(t for t, _ in iso_on_inch))}, "
        f"first {iso_on_inch[:3]}"
    )
    assert sae_on_metric == [], (
        f"{len(sae_on_metric)} metric-thread document(s) publish an SAE grade: "
        f"{sorted(set(t for t, _ in sae_on_metric))}, first {sae_on_metric[:3]}"
    )
