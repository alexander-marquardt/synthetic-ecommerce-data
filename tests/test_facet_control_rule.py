"""Which CONTROL an attribute is offered under -- range or discrete list.

The rule under test (elastic/prism#9285): an attribute is offered as a range
only when its values are CONTINUOUS, measured as saturation -- distinct values
per distinct (product, value) pair publishing it (#28) -- and not merely because they happen to be
numbers. A range control over a discrete standard set implies a continuity the
domain does not have and lets a shopper select an interval containing no
manufactured size.

Two things make this worth its own module rather than a line in the drift
test:

* the assertions are on the RENDERED FIELD MAP, which is the artifact the
  sidebar is built from. A boolean on a dataclass can be right while the YAML
  says something else, and it is the YAML that is deployed.
* the rule has to serve a SECOND catalog whose answer is different. Grocery
  migrates onto this machinery and has genuinely continuous attributes, so
  half of these tests exercise a continuum this catalog does not contain --
  constructed on purpose, and labelled where it happens.
"""

from __future__ import annotations

import functools
import json
from pathlib import Path

import pytest

from synthetic_ecommerce_data.core import emit
from synthetic_ecommerce_data.core.config import GeneratorConfig
from synthetic_ecommerce_data.core.letter_case import sentence_case
from synthetic_ecommerce_data.domains.industrial.breadth import SPEC_QUALITY
from synthetic_ecommerce_data.domains.industrial.generate import generate
from synthetic_ecommerce_data.prism.derive import (
    IDENTIFIER_DISPERSION,
    MIN_PRESENCE,
    RANGE_DISPERSION,
    RANGE_MIN_DOCS,
    AttributeStats,
    decide,
    declared_sources,
    measure,
    quantity_sources,
)
from synthetic_ecommerce_data.prism.field_map import render

#: The rule's figures on the default build, as ``ecom-generate build`` wrote
#: them (#103). The tests below re-derive each one from a fresh build; the
#: golden test holds the committed file to a rebuild, so a figure that moves
#: reds there, naming the command that rewrites it.
MEASURED_DISPERSION: dict = json.loads(
    (Path(__file__).resolve().parents[1] / "golden-catalog" / "stats.json").read_text("utf-8")
)["figures"]["dispersion"]


@functools.cache
def _default_flat_rows() -> list[dict]:
    """One default build per process: a shuffled order rebuilds a module fixture on every switch."""
    from default_build import default_build

    return default_build()[0]


@pytest.fixture(scope="module")
def flat_rows() -> list[dict]:
    return _default_flat_rows()


@pytest.fixture(scope="module")
def rendered(flat_rows: list[dict]) -> str:
    return render(flat_rows)


def _entries(yaml_text: str) -> dict[str, dict[str, str]]:
    """Every ``- name:`` entry of the rendered map, as its own key/value block.

    Parsed off the rendered TEXT rather than re-derived from the decisions,
    because re-deriving would assert the renderer against itself.
    """
    entries: dict[str, dict[str, str]] = {}
    current: str | None = None
    for raw in yaml_text.splitlines():
        line = raw.strip()
        if line.startswith("- name:"):
            current = line.split(":", 1)[1].strip()
            entries[current] = {}
        elif current and line and not line.startswith("#") and ":" in line:
            key, _, value = line.partition(":")
            if not raw.startswith("    "):
                current = None
                continue
            entries[current][key.strip()] = value.strip()
    return entries


# --------------------------------------------------------------------------
# This catalog: every dimensional attribute is a standard set.
# --------------------------------------------------------------------------


def test_the_one_attribute_offered_as_a_range_is_the_pack_quantity(
    flat_rows: list[dict], rendered: str
) -> None:
    """The measured outcome of the rule on the industrial catalog, with its one named exception:
    ``quantity > 10`` is a threshold, so ``Units per pack`` is a range over its ladder (gen#14).

    Asserted as an exact set rather than a count. A count of zero is also what
    an empty parse produces, so the entry total is asserted first -- a
    ``_entries`` that returned nothing would otherwise read as a clean pass.
    """
    entries = _entries(rendered)
    assert len(entries) > 50, f"only {len(entries)} entries parsed; the parse is wrong"

    stats = measure(flat_rows)
    attribute_entries = {k: v for k, v in entries.items() if k in stats}
    assert attribute_entries, "no attribute entries were found in the rendered map"

    ranged = {k for k, v in attribute_entries.items() if v.get("type") == "numeric"}
    offered_as_range = {k for k in ranged if entries[k].get("facet") != "false"}
    assert offered_as_range == {"units_per_pack"}, (
        f"{sorted(offered_as_range)} are offered to a shopper as range controls. "
        f"Every dimensional attribute in this catalog is a discrete standard "
        f"set: their dispersion runs "
        f"{min(s.dispersion for s in stats.values() if s.is_numeric):.3f} to "
        f"{max(s.dispersion for s in stats.values() if s.is_numeric):.3f}, all "
        f"below the {RANGE_DISPERSION} continuity threshold."
    )


def test_drive_size_specifically_is_a_list_and_keeps_its_number(
    flat_rows: list[dict], rendered: str
) -> None:
    """The issue's own example, end to end.

    ``Drive Size`` is hex key sizes -- a standardised discrete set. A shopper
    filtering it owns a 3/8" key and wants to pick it, not bracket it. The
    second half of the assertion is the ruling's other half: the number stays
    in the data. It is declared once on the attribute set rather than per
    entry, so what this checks is that the entry did not opt out of it.
    """
    entries = _entries(rendered)
    assert entries["drive_size"]["type"] == "terms", entries["drive_size"]
    assert "interval" not in entries["drive_size"], (
        "a terms entry carrying 'interval' is REFUSED at field-map load by the "
        "Engine -- 'interval' is only valid for type='numeric'"
    )
    stats = measure(flat_rows)
    assert stats["drive_size"].is_numeric, (
        "Drive Size must stay QUANTITATIVE -- that is what puts value_canonical "
        "and unit_code on the nested child. Only the CONTROL changed."
    )


def test_every_attribute_that_is_quantitative_still_says_so(flat_rows: list[dict]) -> None:
    """Storage and control are separate, and the split is asserted, not assumed.

    The failure this guards is the tempting one: making an attribute a terms
    facet by making it stop being numeric, which would drop the canonical
    number out of the index.
    """
    stats = measure(flat_rows)
    quantitative = [s for s in stats.values() if s.is_numeric]
    assert len(quantitative) >= 25, len(quantitative)
    # No quantity on this catalog is a continuum since Neck Length became a
    # standard reach (#859); it was the one whose values never repeated.
    # ``units_per_pack`` is the named exception of the rule, a threshold (RANGE_QUANTITIES).
    assert [s.key for s in quantitative if s.is_continuous] == ["units_per_pack"]


# --------------------------------------------------------------------------
# The rule itself, including the catalog this repository does not contain.
# --------------------------------------------------------------------------


def _stats(
    *,
    cardinality: int,
    present: int,
    numeric: int | None = None,
    product_values: int | None = None,
    products: int | None = None,
    name: str = "Probe",
) -> AttributeStats:
    """A constructed measurement, for cases the industrial catalog lacks.

    ``product_values`` and ``products`` default to ``present``: one SKU per
    product and one value per SKU, so the per-document, per-pair and
    per-product counts agree unless a test separates them.
    """
    return AttributeStats(
        key="probe",
        name=name,
        present=present,
        numeric=present if numeric is None else numeric,
        cardinality=cardinality,
        product_types=("probe_type",),
        type_denominator=present,
        product_values=present if product_values is None else product_values,
        products=present if products is None else products,
    )


def test_continuity_admits_a_continuum() -> None:
    """The grocery case, constructed.

    ``Salt (g/100g)`` is published as ``0.0260417 g`` -- very nearly every
    product carries a value no other product carries. The same rule that calls
    53 drive sizes discrete must call this continuous, or the rule has
    silently become "industrial uses keyword" and breaks when OFF migrates
    (elastic/prism#9290).
    """
    salt = _stats(cardinality=6_800, present=7_173)
    assert salt.dispersion > 0.9
    assert salt.is_continuous
    assert decide(salt).facet
    assert "a range" in decide(salt).reason


def test_continuity_refuses_a_saturated_ladder() -> None:
    """The industrial case, constructed to the catalog's own figures.

    51 distinct drive sizes over 1,556 documents -- each value carried by about
    30 products, which is what makes a list of them something a shopper picks
    from. Those two numbers are asserted against the real derivation by
    ``test_drive_size_is_the_saturated_ladder_the_rule_names`` below, which is
    what makes this construction an example rather than an invention; they read
    53 / 1,309, one generation stale, until that test existed.
    """
    drive = _stats(cardinality=51, present=1_556)
    assert drive.dispersion < 0.05
    assert not drive.is_continuous
    assert drive.is_numeric, "still a quantity; only the control changed"
    assert "discrete standard set" in decide(drive).reason


def test_the_threshold_is_the_midpoint_and_both_sides_of_it_are_reachable() -> None:
    """Astride the boundary, so the comparison cannot be vacuous.

    A test that only ever probes 0.04 and 0.95 would pass against a threshold
    anywhere between them. These two differ by one value.
    """
    below = _stats(cardinality=RANGE_MIN_DOCS - 1, present=2 * RANGE_MIN_DOCS)
    at = _stats(cardinality=RANGE_MIN_DOCS, present=2 * RANGE_MIN_DOCS)
    assert below.dispersion < RANGE_DISPERSION <= at.dispersion
    assert not below.is_continuous
    assert at.is_continuous


def test_a_small_sample_falls_back_to_discrete() -> None:
    """Nine distinct values over ten documents is not evidence of a continuum.

    Dispersion cannot tell a ten-rung ladder from a ten-thousand-rung one at
    that size, so the answer is the conservative control. Asserted with a pair
    that differs ONLY in the document count, so it is the floor being tested
    and not the dispersion.
    """
    tiny = _stats(cardinality=RANGE_MIN_DOCS - 1, present=RANGE_MIN_DOCS - 1)
    big = _stats(cardinality=RANGE_MIN_DOCS * 2, present=RANGE_MIN_DOCS * 2)
    assert tiny.dispersion == big.dispersion == 1.0
    assert not tiny.is_continuous, "below the floor, dispersion is not evidence"
    assert big.is_continuous
    # The reason names the floor, not a threshold the ratio did not fall under.
    reason = decide(tiny).reason
    assert f"fewer than the {RANGE_MIN_DOCS}" in reason, reason
    assert "below the" not in reason, reason


def test_values_that_are_not_numbers_are_never_a_range() -> None:
    """A keyword attribute cannot become a range by being various."""
    wordy = _stats(cardinality=900, present=1_000, numeric=0)
    assert wordy.dispersion > RANGE_DISPERSION
    assert not wordy.is_numeric
    assert not wordy.is_continuous


def test_a_quantity_is_exempt_from_the_identifier_rule_at_any_dispersion() -> None:
    """The identifier rule separates a facet from a part number, not a list from a slider.

    The reference distributor offers ``Length of Cut (Decimal Inch)`` as a discrete list of
    819 values. A quantity whose values never repeat is a continuum, not a
    part number, so it is offered (as a range) where a terms attribute with
    the same figures is withheld.
    """
    big_quantity = _stats(cardinality=819, present=10_000)
    assert decide(big_quantity).facet, decide(big_quantity).reason

    unrepeated = _stats(cardinality=819, present=820)
    assert unrepeated.dispersion >= IDENTIFIER_DISPERSION
    assert not unrepeated.is_identifier
    assert decide(unrepeated).facet, decide(unrepeated).reason

    # List Number's shape: a series code, about one value per product.
    part_number = _stats(cardinality=110, present=919, numeric=0, product_values=113)
    assert part_number.is_identifier
    assert not decide(part_number).facet
    assert "identifier" in decide(part_number).reason


def test_changing_the_control_rule_changed_no_attributes_facet_status(
    flat_rows: list[dict],
) -> None:
    """The conversion moved the CONTROL and nothing else.

    Reconstructs the pre-#9285 rule -- where being numeric decided both
    questions -- and compares the set of attributes offered at all. If these
    sets ever differ, the conversion is silently adding or removing sidebar
    controls rather than changing their kind, and the before/after bucket
    counts published for the change would be comparing different sidebars.
    """
    stats = measure(flat_rows)
    new_faceted = {k for k, s in stats.items() if decide(s).facet}
    old_faceted = {
        k
        for k, s in stats.items()
        if s.cardinality >= 2
        and s.presence >= MIN_PRESENCE
        and (s.is_numeric or not s.is_identifier)
    }
    assert new_faceted == old_faceted, {
        "newly faceted": sorted(new_faceted - old_faceted),
        "no longer faceted": sorted(old_faceted - new_faceted),
    }


# ---------------------------------------------------------------------------
# The rule's PROSE, held to the catalog it describes
# ---------------------------------------------------------------------------
# ``derive.py`` argues for its thresholds from measured figures, and until this
# block nothing compared those figures to a catalog. Across one regeneration
# four of them drifted at once behind a fully green suite:
#
#     band over the dimensional attributes   0.003 - 0.144   0.0028 - 0.1401
#     Drive Size                             53 / 1,309      51 / 1,556
#     smallest faceted (Handle Length)       95              104
#
# and a fifth was wrong in a way no update would have fixed: the band was
# quoted over "every dimensional attribute" when it is a band over the FACETED
# ones. The widest quantitative dispersion in this catalog is 1.0000
# (``Neck Length``, 39 distinct values over 39 documents -- a perfect
# continuum), and what keeps THAT off a slider is ``RANGE_MIN_DOCS``, not
# ``RANGE_DISPERSION``. A single band credits the wrong threshold.
#
# So the figures moved into ``MEASURED_DISPERSION`` and these tests re-derive
# every one from the committed catalog.


@pytest.fixture(scope="module")
def decided(flat_rows: list[dict]) -> dict[str, tuple[AttributeStats, object]]:
    # The modelled types' documents only: ``MEASURED_DISPERSION`` describes
    # them, so a breadth type that publishes a shared attribute (Drive Size,
    # say) moves no pin here and two breadth PRs do not conflict on one. What
    # a breadth row does to a facet decision still reaches the committed
    # field map, which the drift test rebuilds.
    stats = measure([row for row in flat_rows if row.get("spec_quality") != SPEC_QUALITY])
    return {key: (value, decide(value)) for key, value in stats.items()}


def test_the_measured_figures_describe_a_catalog_that_exists(decided) -> None:
    """Non-vacuity control for the four tests below.

    Every one of them looks a name up in the derivation, and an EMPTY
    derivation would make the band tests raise rather than assert. Pinned
    explicitly so a broken catalog reads as broken rather than as agreement.
    """
    quantitative = [s for s, _ in decided.values() if s.is_numeric]
    faceted = [s for s, d in decided.values() if s.is_numeric and d.facet]
    # Exact counts from the build's figures, so a type that adds a quantity
    # moves them in its regenerated stats.json, not on these lines (#103).
    # The golden test reds when either count moves; the last line keeps the
    # derivation non-empty and keeps a quantity off a facet (Neck Length,
    # which the test below names).
    assert len(quantitative) == MEASURED_DISPERSION["quantitative_attributes"]
    assert len(faceted) == MEASURED_DISPERSION["faceted_attributes"]
    assert 0 < len(faceted) < len(quantitative)


#: Quantities whose ratio is over the continuity threshold but whose product
#: count is under the floor, so the floor alone keeps them faceted. A dowel pin
#: diameter was pooled with every other ``Diameter`` (and under the floor's
#: reach never); on its own key (the 2026-10-07 label ruling) it has 60 products.
#: #497 merged its inch and metric labels into one ``Dowel Dia.``, which is over
#: the threshold.
NUMERIC_HELD_BY_FLOOR = ("Dowel dia.",)


def test_the_faceted_dispersion_band_is_what_the_rule_states(decided) -> None:
    """The band, over the attributes it is actually a band over."""
    faceted = [s for s, d in decided.values() if s.is_numeric and d.facet]
    low = min(s.dispersion for s in faceted)
    high = max(s.dispersion for s in faceted)
    assert round(low, 4) == MEASURED_DISPERSION["faceted_low"]
    assert round(high, 4) == MEASURED_DISPERSION["faceted_high"]
    densest = max(faceted, key=lambda s: s.dispersion)
    assert densest.name == MEASURED_DISPERSION["densest_faceted"]
    over = sorted(s.name for s in faceted if s.dispersion >= RANGE_DISPERSION)
    assert over == sorted(NUMERIC_HELD_BY_FLOOR), "the band must sit below the threshold"


def test_the_widest_dispersion_is_a_ladder_and_the_neck_is_kept_off_by_min_presence(
    decided,
) -> None:
    """The arm the band does NOT cover, and which threshold decides the neck.

    ``Neck Length`` was this catalog's one continuum, over ``RANGE_DISPERSION``
    with room to spare, so ``MIN_PRESENCE`` was the floor that kept it off a
    slider. It is a standard reach since #859, a few dozen values, so no
    quantity with the evidence ``RANGE_MIN_DOCS`` asks for reads as a continuum
    any more: the widest is a ladder under the threshold. The neck is still not
    offered: a reduced neck is rare even among end mills, the only product
    types that carry it, so ``MIN_PRESENCE`` keeps it off. If a regeneration
    lifts either over its threshold, this reds rather than quietly changing the
    control.
    """
    # Over attributes with the evidence RANGE_MIN_DOCS asks for: a unit's own
    # key can hold a handful of defect values (``diameter_mm``: 2 documents),
    # whose dispersion says nothing and which a floor decides by itself.
    quantitative = [s for s, _ in decided.values() if s.is_numeric and s.products >= RANGE_MIN_DOCS]
    widest = max(quantitative, key=lambda s: s.dispersion)
    assert widest.name == MEASURED_DISPERSION["min_presence_arm"]
    assert round(widest.dispersion, 4) == MEASURED_DISPERSION["min_presence_arm_dispersion"]
    assert widest.present == MEASURED_DISPERSION["min_presence_arm_present"]
    assert widest.type_denominator == MEASURED_DISPERSION["min_presence_arm_type_denominator"]
    presence_share = widest.present / widest.type_denominator
    assert round(presence_share, 2) == MEASURED_DISPERSION["min_presence_arm_share"]
    assert widest.dispersion < RANGE_DISPERSION
    assert not widest.is_continuous
    neck, decision = decided["neck_length"]
    assert not neck.is_continuous
    assert neck.present / neck.type_denominator < MIN_PRESENCE, (
        "MIN_PRESENCE is the floor that keeps the neck off; it has to actually apply"
    )
    assert not decision.facet
    assert "floor 50%" in decision.reason, decision.reason


def test_drive_size_is_the_saturated_ladder_the_rule_names(decided) -> None:
    """The example the rule argues from, read off the catalog.

    ``test_continuity_refuses_a_saturated_ladder`` above CONSTRUCTS these
    numbers to probe the threshold. This one asserts the catalog really
    publishes them, which is what makes that construction an example rather
    than an invention.
    """
    stats, decision = decided["drive_size"]
    assert stats.cardinality == MEASURED_DISPERSION["drive_size_cardinality"]
    assert stats.present == MEASURED_DISPERSION["drive_size_present"]
    assert not stats.is_continuous
    assert stats.is_numeric, "still a quantity; only the control changed"
    assert decision.facet


def test_the_product_floor_decides_only_the_attributes_it_names(decided) -> None:
    """``RANGE_MIN_DOCS`` decides only the attributes ``MEASURED_DISPERSION`` names.

    Many faceted quantities sit under the floor (the smallest is the shaft a
    retaining ring fits), but every one of them has a ratio under the continuity
    threshold, so the floor and the ratio agree. On the terms side the
    pinned list is every facet the floor keeps offered against the ratio.
    """
    faceted = [s for s, d in decided.values() if s.is_numeric and d.facet]
    smallest = min(faceted, key=lambda s: s.products)
    assert smallest.name == MEASURED_DISPERSION["smallest_faceted"]
    assert smallest.products == MEASURED_DISPERSION["smallest_faceted_products"]
    assert smallest.products < RANGE_MIN_DOCS
    assert sorted(s.name for s in faceted if s.dispersion >= RANGE_DISPERSION) == sorted(
        NUMERIC_HELD_BY_FLOOR
    )
    assert all(s.products < RANGE_MIN_DOCS for s in faceted if s.name in NUMERIC_HELD_BY_FLOOR)

    held = [
        s
        for s, d in decided.values()
        if d.facet and not s.is_numeric and s.dispersion >= IDENTIFIER_DISPERSION
    ]
    assert sorted(s.name for s in held) == MEASURED_DISPERSION["held_by_floor"]
    assert [s.name for s in held if s.products >= RANGE_MIN_DOCS] == []


# ---------------------------------------------------------------------------
# A facet or an identifier: a property of the values, not of the catalog's size
# (alexander-marquardt/synthetic-ecommerce-data#31, #28)
# ---------------------------------------------------------------------------
# The retired rule withheld a terms attribute with more than 25 distinct values.
# 25 is a count, and a count does not grow with the catalog: Thread Size, a
# standards body's ladder, passed it at 19 values and failed it at 55, while
# nothing about it had become an identifier.

#: The retired absolute cap, kept here only to reconstruct the old rule.
RETIRED_TERMS_CAP = 25

#: What the default build gains under the relative rule: every one is a terms
#: attribute the retired cap withheld for its count alone. Measured on the
#: default build and on ``--lines 39000``: these ten at both, and the
#: large build gains two more, an O-ring's Inside Dia. Tolerance and a drill
#: bushing's Drill Size.
#: The O-rings (#53) brought the ninth and tenth: their Dash Number (41 values)
#: and Material, which their four compounds took from 23 values to 27.
#: A roller chain's ANSI Number is the eighth: 27 values (the ``-2`` and ``-3``
#: strand suffixes included) that repeat across its lines. The ``Item``
#: attribute, once the tenth, is not published any more (#497). An ER collet's
#: Grip Range (#831) is one more: 26 clamping ranges over 53 product-value
#: pairs on the default build (0.49), each repeated across the makers' lines.
#: Style is one more (#971): the stud finders' Edge Finding, Center Finding and
#: Magnetic repeat across the makers' lines, so the relative rule offers it. The
#: acorn cap nuts' two crowns (#829), Low Crown and High Crown, took it from 25
#: values to 27, and the utility knives (#971) add their four styles to the others'.
#: The cabinet knobs (#958) add their four styles (round, mushroom, square,
#: drop ring), which repeat across the makers' lines too.
#: A thread's whole designation (#1408) took the place of ``dia_thread_size``. Thread Size left
#: the list: it holds diameters now, which are numbers, and the retired cap never held those.
NEWLY_OFFERED = frozenset(
    {
        "ansi_number",
        "bearing_number",
        "dash_number",
        "grip_range",
        "material",
        "sizes_included",
        "standards",
        "style",
        "thread_designation",
        "type",
    }
)


def test_the_identifier_figures_are_what_the_rule_states(decided) -> None:
    """The terms side of the band, read off the catalog like the quantitative one.

    Exactly one terms attribute is withheld as an identifier, and the densest
    terms facet sits well under the line, so the threshold is not deciding
    anything by a hair.
    """
    identifiers = [s for s, _ in decided.values() if s.is_identifier]
    assert [s.name for s in identifiers] == [MEASURED_DISPERSION["identifier"]]
    assert round(identifiers[0].dispersion, 4) == MEASURED_DISPERSION["identifier_dispersion"]
    _, decision = decided[identifiers[0].key]
    assert not decision.facet

    terms_facets = [
        s
        for s, d in decided.values()
        if not s.is_numeric and d.facet and s.products >= RANGE_MIN_DOCS
    ]
    densest = max(terms_facets, key=lambda s: s.dispersion)
    assert densest.name == MEASURED_DISPERSION["densest_terms_facet"]
    assert round(densest.dispersion, 4) == MEASURED_DISPERSION["densest_terms_facet_dispersion"]
    assert densest.dispersion < IDENTIFIER_DISPERSION


@pytest.mark.parametrize("scale", [1, 10, 100])
def test_a_ladder_stays_a_facet_and_an_identifier_stays_withheld_at_any_size(
    scale: int,
) -> None:
    """The same two attributes, measured on catalogs 1x, 10x and 100x as large.

    A ladder keeps its rungs while products accumulate, so its cardinality is
    fixed (55, Thread Size's count on the default build). An identifier gains
    a value with nearly every product. The decision for each must not move
    with the scale.
    """
    products = 2 * RANGE_MIN_DOCS * scale
    ladder = _stats(cardinality=55, present=products, numeric=0)
    assert decide(ladder).facet, decide(ladder).reason

    identifier = _stats(cardinality=products * 97 // 100, present=products, numeric=0)
    assert not decide(identifier).facet
    assert "identifier" in decide(identifier).reason


def test_the_identifier_threshold_is_the_midpoint_and_both_sides_are_reachable() -> None:
    """Astride the boundary: one value apart, so the comparison is not vacuous.

    Both sides carry far more than 25 values, so the retired cap would have
    withheld both.
    """
    below = _stats(cardinality=RANGE_MIN_DOCS - 1, present=2 * RANGE_MIN_DOCS, numeric=0)
    at = _stats(cardinality=RANGE_MIN_DOCS, present=2 * RANGE_MIN_DOCS, numeric=0)
    assert decide(below).facet, decide(below).reason
    assert not decide(at).facet
    assert "identifier" in decide(at).reason


def test_a_small_terms_attribute_is_not_called_an_identifier() -> None:
    """Below ``RANGE_MIN_DOCS`` observations dispersion is not evidence.

    ``Style`` publishes 11 values over 13 products on the default build, a
    dispersion of 0.85, and it is a facet there today. A list under the floor
    holds fewer than ``RANGE_MIN_DOCS`` values, so offering it costs little;
    withholding it would drop a facet the default build offers.
    """
    style = _stats(cardinality=11, present=13, numeric=0)
    assert decide(style).facet, decide(style).reason
    floor = _stats(cardinality=RANGE_MIN_DOCS, present=RANGE_MIN_DOCS, numeric=0)
    assert not decide(floor).facet


def test_standards_and_thread_size_are_offered_and_list_number_is_not(rendered: str) -> None:
    """The issue's acceptance, on the rendered field map."""
    entries = _entries(rendered)
    for name in ("standards", "thread_size"):
        assert entries[name].get("facet") != "false", (name, entries[name])
    assert entries["list_number"].get("facet") == "false", entries["list_number"]


def test_no_facet_the_default_build_offers_is_lost(flat_rows: list[dict]) -> None:
    """The relative rule only ADDS facets, and exactly the named ones.

    Reconstructs the retired rule beside the current one over the default
    build. Every attribute it offered is still offered; what is new is the
    set of terms attributes it withheld for their count alone.
    """
    stats = measure(flat_rows)
    new_faceted = {k for k, s in stats.items() if decide(s).facet}
    old_faceted = {
        k
        for k, s in stats.items()
        if s.cardinality >= 2
        and s.presence >= MIN_PRESENCE
        and (s.is_numeric or s.cardinality <= RETIRED_TERMS_CAP)
    }
    assert old_faceted - new_faceted == set()
    assert new_faceted - old_faceted == NEWLY_OFFERED


def _rows_of(products: int, variants: int, value_of) -> list[dict]:
    """Constructed flat rows: ``products`` products of ``variants`` SKUs each."""
    rows = []
    for p in range(products):
        for v in range(variants):
            value = value_of(p, v)
            rows.append(
                {
                    "product_id": f"P{p}",
                    "product_type": "probe_type",
                    "image_id": f"nut_hex/P{p}/{v}",  # the type key a figure counts by (gen#125)
                    "facets": {"load": [str(value)]},
                    "facets_num": {"load": float(value)},
                    "attributes": [{"name": "Load", "value": str(value)}],
                }
            )
    return rows


def test_dispersion_counts_products_not_sku_variants() -> None:
    """A product-scope value repeated on its siblings is one observation.

    300 products, each with its own rating, published on all 4 of its SKUs.
    Per document that reads as 300 values over 1,200 documents (0.25), a
    ladder; per product it is 300 over 300, a continuum. The answer must not
    depend on how many variants a product happens to have (#28).
    """
    for variants in (1, 4, 9):
        stats = measure(_rows_of(300, variants, lambda p, v: 1000 + 7 * p))["load"]
        assert stats.present == 300 * variants
        assert stats.product_values == 300
        assert stats.dispersion == 1.0
        assert stats.is_continuous, variants


def test_a_sku_scope_ladder_is_still_a_ladder() -> None:
    """Values that vary across a product's SKUs are each an observation.

    60 products, 4 SKUs each, every SKU on one of 8 rungs: 240 distinct
    (product, value) pairs and 8 values, so the ladder stays a list.
    """
    stats = measure(_rows_of(60, 4, lambda p, v: (p + v) % 8))["load"]
    assert stats.product_values == 240
    assert stats.cardinality == 8
    assert not stats.is_continuous


# ---------------------------------------------------------------------------
# Both rules ask whether values repeat ACROSS PRODUCTS, so the evidence floor
# has to count products. A kit lists a dozen sizes, so five kits made 52
# (product, value) pairs at ``--lines 200`` and cleared a floor counted in
# pairs: Sizes Included was withheld at 200, 400 and 600 lines and offered
# from 900 up (#31 review).

#: The sizes the decisions are compared across. 260 is where Overall Length,
#: a ladder at every larger size, reads exactly 0.5 on 202 products: the
#: largest product count at which any ladder in this catalog still looks like
#: a continuum. ``--lines 39000`` makes the same decisions as the default
#: build (measured by hand for #31; too slow to build here).
STABILITY_SIZES = (200, 260, 400, 600, 900)


def _controls(rows: list[dict]) -> dict[str, str]:
    """The control each attribute gets, for those past the presence gates.

    Presence (``MIN_PRESENCE``) and cardinality are left out on purpose: a
    category-scoped attribute sampled on a few products can fall either side
    of 50% presence, and that is not what the dispersion rules decide.
    """
    out = {}
    for key, stats in measure(rows).items():
        if stats.cardinality < 2 or stats.presence < MIN_PRESENCE:
            continue
        decision = decide(stats)
        if not decision.facet:
            out[key] = "withheld"
        else:
            out[key] = "range" if stats.is_continuous else "list"
    return out


@pytest.fixture(scope="module")
def controls_by_size(flat_rows: list[dict]) -> dict[int, dict[str, str]]:
    by_size = {
        lines: _controls(list(emit.iter_flat(generate(GeneratorConfig(lines=lines)))))
        for lines in STABILITY_SIZES
    }
    by_size[GeneratorConfig().lines] = _controls(flat_rows)
    return by_size


def test_every_decision_is_the_same_at_every_catalog_size(controls_by_size) -> None:
    """No attribute changes between withheld, range and list with ``--lines``.

    The rules are ratios so that the answer does not move with catalog size;
    this is the test that varies the size. The three the review measured
    moving are named, so a regression on them reads by name.
    """
    seen: dict[str, dict[int, str]] = {}
    for lines, controls in controls_by_size.items():
        for key, control in controls.items():
            seen.setdefault(key, {})[lines] = control
    moved = {key: by for key, by in seen.items() if len(set(by.values())) > 1}
    assert moved == {}
    sizes = sorted(controls_by_size)
    for key in ("sizes_included", "bore_dia", "overall_length"):
        assert [controls_by_size[lines][key] for lines in sizes] == ["list"] * len(sizes), key
    # Under the presence gate at the smallest sizes, so not offered there either.
    assert {controls_by_size[lines].get("list_number", "withheld") for lines in sizes} == {
        "withheld"
    }


def _terms_rows(name: str, values_of: dict[str, list[str]]) -> list[dict]:
    """One SKU per product, publishing a terms attribute with the given values."""
    return [
        {
            "product_id": product,
            "product_type": "probe_type",
            "image_id": f"nut_hex/{product}/x",  # the type key a figure counts by (gen#125)
            "facets": {emit.sanitize(name): list(values)},
            "facets_num": {},
            "attributes": [{"name": name, "value": value} for value in values],
        }
        for product, values in values_of.items()
    ]


def test_a_multi_valued_attribute_on_few_products_is_not_an_identifier() -> None:
    """Twenty kits of thirteen sizes each: 260 pairs, but twenty products.

    Dispersion over twenty products is not evidence that values never repeat
    across products, however many pairs the kits list, so the attribute is
    offered, as Sizes Included is at every size. The pairs clear the floor
    and the products do not, so it is the floor's unit under test.
    """
    kits = {f"K{k}": [f"{13 * k + i}/64 in." for i in range(13)] for k in range(20)}
    stats = measure(_terms_rows("Sizes included", kits))["sizes_included"]
    assert (stats.cardinality, stats.product_values, stats.products) == (260, 260, 20)
    assert stats.products < RANGE_MIN_DOCS <= stats.product_values
    decision = decide(stats)
    assert decision.facet, decision.reason


def test_a_declared_identifier_is_withheld_whatever_its_dispersion() -> None:
    """The generator says List Number is a part code; derive reads that.

    600 products sharing ten codes is a dispersion of 0.017, a ladder by the
    ratio, which is what a finite code pool becomes once the catalog outgrows
    it (List Number reads 0.62 at ``--lines 39000`` and crosses 0.5 near 62K
    lines). The same rows under an undeclared name are a facet, so it is the
    declaration that withholds it.
    """
    codes = {f"P{p}": [f"L{p % 10:03d}"] for p in range(600)}
    declared = measure(_terms_rows("List number", codes))["list_number"]
    assert declared.dispersion < IDENTIFIER_DISPERSION
    decision = decide(declared)
    assert not decision.facet
    assert "declares" in decision.reason, decision.reason

    undeclared = measure(_terms_rows("Series Code", codes))["series_code"]
    assert decide(undeclared).facet, decide(undeclared).reason


def test_derive_reads_the_generators_identifier_declaration() -> None:
    """One source for which attributes are identifiers: the generator's own set."""
    from synthetic_ecommerce_data.domains.industrial.generate import Generator
    from synthetic_ecommerce_data.prism import derive

    # The generator authors "List Number"; the sidebar reads the published "List number" (gen#499).
    assert {
        sentence_case(name) for name in Generator.IDENTIFIER_ATTRIBUTES
    } == derive.IDENTIFIER_ATTRIBUTES


# --------------------------------------------------------------------------
# The generator's declaration of how a quantity's values come to be (#95).
# --------------------------------------------------------------------------


def test_derive_reads_the_generators_quantity_declaration() -> None:
    """One source for tabled-or-drawn: the vocabulary's own ``source``.

    Every quantity this catalog publishes lands on a table row. Neck Length was
    the one drawn from a range (``length of cut * uniform(1.05, 1.4)``) until
    it became a standard reach (#859). The sidebar reads the published
    (sentence case) name.
    """
    from synthetic_ecommerce_data.domains.industrial.vocab import VOCAB

    assert {spec.source for spec in VOCAB["end_mill_square"] if spec.name == "Neck Length"} == {
        "tabled"
    }
    sources = quantity_sources()
    assert sources == declared_sources(VOCAB)
    assert sources["Neck length"] == "tabled"
    assert sources["Drive size"] == "tabled"
    assert {name for name, source in sources.items() if source == "drawn"} == set()


def test_a_name_two_types_declare_differently_is_left_to_the_ratio() -> None:
    """The generator cannot say how a mixed name is made, so it says nothing.

    A keyword spec is not a quantity and declares nothing; the published name
    is the sentence-case one.
    """
    from synthetic_ecommerce_data.domains.industrial.vocab import AttrSpec

    table = {
        "a": (
            AttrSpec("Span", "sku", kind="length", source="drawn"),
            AttrSpec("Thread Length", "sku", kind="length", source="drawn"),
            AttrSpec("Tag", "line", source="drawn"),
        ),
        "b": (
            AttrSpec("Span", "sku", kind="length"),
            AttrSpec("Thread Length", "sku", kind="length", source="drawn"),
            AttrSpec("Tag", "line", source="drawn"),
        ),
    }
    assert declared_sources(table) == {"Thread length": "drawn"}


def test_a_source_other_than_tabled_or_drawn_is_refused() -> None:
    from synthetic_ecommerce_data.domains.industrial.vocab import AttrSpec

    message = ""
    try:
        AttrSpec("Span", "sku", kind="length", source="measured")
    except ValueError as exc:
        message = str(exc)
    assert "tabled" in message and "drawn" in message, message


def test_a_declared_drawn_quantity_is_a_range_whatever_the_ratio_and_the_floor(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Forty products with 40 values is under the floor; three values on 400 repeat.

    Neither would be a range by the ratio. The declaration says the values are
    drawn from a range, so the control is a range in both. No quantity here is
    drawn since #859, so the declaration is a constructed one.
    """
    from synthetic_ecommerce_data.prism import derive

    monkeypatch.setattr(derive, "quantity_sources", lambda: {"Reach": "drawn"})
    few = _stats(cardinality=40, present=40, name="Reach")
    assert few.products < RANGE_MIN_DOCS
    repeating = _stats(cardinality=3, present=400, name="Reach")
    assert repeating.dispersion < RANGE_DISPERSION
    for reach in (few, repeating):
        assert reach.is_continuous
        decision = decide(reach)
        assert decision.facet
        assert "a range" in decision.reason and "declares" in decision.reason, decision.reason


def test_a_declared_tabled_quantity_is_a_list_whatever_the_ratio_and_the_floor() -> None:
    """A ladder is a list on 36 products and on 5,200, with a value on each.

    ``Dowel dia.`` reads 0.69 on 36 products, and a long ladder on a big
    catalog reads 0.96 on 5,200: both are over the continuity threshold, and
    both are standard sizes, because the generator says so.
    """
    for name, cardinality, present in (("Dowel dia.", 25, 36), ("Drive size", 5_000, 5_200)):
        ladder = _stats(cardinality=cardinality, present=present, name=name)
        assert ladder.dispersion >= RANGE_DISPERSION
        assert not ladder.is_continuous, name
        decision = decide(ladder)
        assert decision.facet
        assert "a discrete list" in decision.reason and "declares" in decision.reason, (
            decision.reason
        )


def test_an_undeclared_quantity_is_still_read_by_the_ratio() -> None:
    """A second catalog's quantity, which no vocabulary here names."""
    assert "Probe" not in quantity_sources()
    assert _stats(cardinality=6_800, present=7_173).is_continuous
    assert not _stats(cardinality=40, present=40).is_continuous


def test_every_quantity_this_catalog_publishes_is_declared(flat_rows: list[dict]) -> None:
    """So the ratio decides nothing for it, and a new type's ladder needs no floor."""
    sources = quantity_sources()
    quantities = {s.name for s in measure(flat_rows).values() if s.is_numeric}
    assert len(quantities) > 40
    assert sorted(quantities - set(sources)) == []


def test_every_declaration_agrees_with_the_data_it_describes(flat_rows: list[dict]) -> None:
    """The guard on the declaration: where the data is evidence, the ratio agrees.

    Over the floor a ladder reads under the continuity threshold and a drawn
    quantity over it. A type that declares a continuous quantity tabled, or a
    ladder drawn, reds here by name. This catalog draws none since Neck Length
    became a standard reach (#859), and the neck is held as a ladder here.
    """
    sources = quantity_sources()
    evidenced = [
        s
        for s in measure(flat_rows).values()
        if s.is_numeric and s.name in sources and s.products >= RANGE_MIN_DOCS
    ]
    drawn = {s.name for s in evidenced if sources[s.name] == "drawn"}
    tabled = {s.name for s in evidenced if sources[s.name] == "tabled"}
    assert drawn == set()
    assert "Neck length" in tabled
    assert len(tabled) > 20
    for s in evidenced:
        assert (s.dispersion >= RANGE_DISPERSION) == (sources[s.name] == "drawn"), (
            s.name,
            s.dispersion,
        )


@pytest.mark.parametrize("floor", [1, 10**6])
def test_a_declared_quantity_does_not_move_with_the_floor(
    flat_rows: list[dict], monkeypatch: pytest.MonkeyPatch, floor: int
) -> None:
    from synthetic_ecommerce_data.prism import derive

    sources = quantity_sources()

    def controls() -> dict[str, bool]:
        return {
            key: s.is_continuous
            for key, s in measure(flat_rows).items()
            if s.is_numeric and s.name in sources
        }

    before = controls()
    assert {"neck_length", "drive_size"} <= set(before)
    assert not before["neck_length"] and not before["drive_size"]
    monkeypatch.setattr(derive, "RANGE_MIN_DOCS", floor)
    assert controls() == before
