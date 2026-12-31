"""The brand book, each brand's voice, and the rule that every SKU is different.

Maintainer rulings for the 100K catalog (elastic/prism-industrial-products,
2026-09-28):

* **Each SKU has something different from every other SKU.** No two SKUs may
  be identical on (product_type, brand, every attribute), ignoring the
  identifier fields (sku, product_id, List Number, image ids and urls) and
  the commercial fields (price, stock). Brand counts as a difference.
* **A brand's catalog section reads uniformly**: every product of one brand
  follows that brand's title and description template; a different brand
  reads slightly differently. Titles keep the census structure as the core.
* **No text states a fact the record cannot back.** Every number in a title
  or description traces to a value the record publishes.
* **Brands look different in the drawings**, and the same within a brand.

The checks here read the EMITTED documents with their own string logic --
they do not call the generator's spec key or voice functions to decide what
a document should say, so a defect in that machinery cannot hide itself.
"""

from __future__ import annotations

import collections
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest

from compat_text import NOISE, without_compatibility
from published import authored_attributes
from shared_builds import hundred_k_flat, realistic_only
from synthetic_ecommerce_data.core.brands import (
    BRAND_BOOK,
    BRANDS,
    FRAMES,
    INKS,
    PRODUCT_WORDS,
)
from synthetic_ecommerce_data.core.dimensions import parse_length
from synthetic_ecommerce_data.domains.industrial import tabletype
from synthetic_ecommerce_data.domains.industrial.hammers import is_incidental_decoy_title
from synthetic_ecommerce_data.domains.industrial.muststock import MUST_STOCK
from type_key import type_key_of

GOLDEN = Path(__file__).resolve().parents[1] / "golden-catalog"

#: The fields that identify or price a SKU rather than describe it -- and the
#: METADATA that does not make one part different from another: the
#: measurement-system attribute, and the standards claimed (the review of the
#: 100K catalog: two washers differing only by their unit-system word are one
#: product; #497 made that attribute one name, ``Measurement System``).
IDENTIFIER_ATTRIBUTES = {"List Number", "Standards", "Measurement System"}


def _read(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text("utf-8").splitlines()]


#: This whole file is about brand VARIETY within a type: several brands, each
#: reading differently, over many products. Every breadth category
#: (:mod:`.catalog.breadth`, alexander-marquardt/synthetic-ecommerce-data#34)
#: is ONE product line -- one brand, by construction, at any catalog size --
#: so there is no variety for these checks to find, and none to fail to find.
#: Exempt, the same ruling as the realism truth tables
#: (``tests/test_catalog_facts.py``).
@pytest.fixture(scope="module")
def golden() -> list[dict]:
    return realistic_only(_read(GOLDEN / "flat.jsonl"))


@pytest.fixture(scope="module")
def hundred_k() -> list[dict]:
    """The full 100K build's realistic documents, read from the file every worker shares
    (#140): the build is made once, by one process."""
    return hundred_k_flat()


# --- every SKU is different ---------------------------------------------------


def _spec(doc: dict) -> frozenset:
    """A SKU's published spec; a repeated name (Standards) is one joined value."""
    values: dict[str, list[str]] = collections.defaultdict(list)
    for a in authored_attributes(doc):
        if a["name"] not in IDENTIFIER_ATTRIBUTES:
            values[a["name"]].append(a["value"])
    return frozenset((name, "|".join(v)) for name, v in values.items())


#: What a SKU of each type IS, for bucketing the subset search: two SKUs can
#: only differ by a dropped attribute if they agree on these (every one is
#: published on every SKU of its type).
_BUCKET = (
    "Size",
    "Thread Size",
    "Dia./Thread Size",
    "Bearing Number",
    "Milling Dia.",
    "Diameter",
    "Head Weight",
    "Grit",
)


def same_product_duplicates(docs: list[dict]) -> list[tuple[str, str]]:
    """SKU pairs of one (type, brand) that are NOT different.

    Identical on every non-identifier attribute, OR differing only in that one
    lacks an attribute the other carries (a sparsity drop is not a difference
    a shopper can see as one). Checked pairwise within buckets, independently
    of the generator's own index.
    """
    buckets: dict[tuple, list[tuple[frozenset, str]]] = collections.defaultdict(list)
    for doc in docs:
        spec = _spec(doc)
        core = frozenset(pair for pair in spec if pair[0] in _BUCKET)
        buckets[(type_key_of(doc), doc["brand"], core)].append((spec, doc["sku"]))
    duplicates = []
    for members in buckets.values():
        for i, (a, sku_a) in enumerate(members):
            for b, sku_b in members[i + 1 :]:
                if a <= b or b <= a:
                    duplicates.append((sku_a, sku_b))
    return duplicates


#: The types where two SKUs can differ only by an attribute #497 retired. The generator keeps
#: a retired attribute's draw so the random stream, and every SKU number and price, stays what
#: it was (``drafts.RetiredAttribute``), and its "already made" check still counts it. For
#: these three the retired attribute (``Item``, ``End Mill Style``, ``Insert Material``) was
#: the only thing telling two SKUs apart, so a pair of them reads as one product once it is
#: gone: 2 pairs among the 11,765 committed SKUs and 515 among the 165,893 of the 100K build
#: (126 among 124,677 before an end-mill run line sold each diameter at several lengths, #850).
RETIRED_TWIN_TYPES = frozenset({"lock_nuts_nylon_insert", "end_mill_square", "end_mill_ball"})
#: Twins are a rounding error, not a leak: measured 0.31% of the 100K build's SKUs (515 pairs).
RETIRED_TWIN_SHARE = 0.004


def unexplained_duplicates(
    docs: list[dict], share: float = RETIRED_TWIN_SHARE
) -> list[tuple[str, str]]:
    """The duplicates that retiring an attribute does not account for.

    Pairs of a ``RETIRED_TWIN_TYPES`` type are left out while they stay under
    ``share`` of the SKUs (the whole catalog's ``RETIRED_TWIN_SHARE`` unless the caller holds
    one type, whose own share is larger); past it they all count.
    """
    type_of = {doc["sku"]: type_key_of(doc) for doc in docs}
    found = same_product_duplicates(docs)
    twins = [pair for pair in found if type_of[pair[0]] in RETIRED_TWIN_TYPES]
    if len(twins) > share * len(docs):
        return found
    return [pair for pair in found if pair not in twins]


def test_no_two_committed_skus_are_the_same_product(golden):
    assert unexplained_duplicates(golden) == []


def test_no_two_skus_of_the_100k_catalog_are_the_same_product(hundred_k):
    assert unexplained_duplicates(hundred_k) == []


def test_the_retired_attribute_twins_stay_few(golden):
    """The allowance above is the known two pairs, not room for more."""
    twins = [
        pair
        for pair in same_product_duplicates(golden)
        if pair not in unexplained_duplicates(golden)
    ]
    assert len(twins) <= 2, twins


def test_a_planted_duplicate_is_caught(golden):
    """The control: the check above fires on a real duplicate."""
    first = next(doc for doc in golden if type_key_of(doc) not in RETIRED_TWIN_TYPES)
    twin = dict(first, sku="ZZ0000", product_id="ZZZ-0000", price=1.0, stock=0)
    assert unexplained_duplicates([*golden, twin]) == [(first["sku"], "ZZ0000")]


def test_too_many_retired_attribute_twins_are_not_excused(golden):
    """The control for the allowance: past the share, the twins count again."""
    lock = next(d for d in golden if type_key_of(d) == "lock_nuts_nylon_insert")
    docs = [*golden, *(dict(lock, sku=f"ZY{i:04d}", product_id=f"ZYZ-{i:04d}") for i in range(60))]
    assert unexplained_duplicates(docs) != []


def test_a_planted_sparsity_drop_is_caught(golden):
    """A copy that only LACKS one attribute is not a different product."""
    doc = next(d for d in golden if len(d["attributes"]) > 3)
    dropped = dict(doc, sku="ZZ0002", attributes=doc["attributes"][:-1])
    assert same_product_duplicates([doc, dropped]) == [(doc["sku"], "ZZ0002")]


def test_the_same_part_from_two_brands_is_two_products(golden):
    """Brand IS a difference: re-branding a copy is not a duplicate."""
    other = next(b for b in BRANDS if b != golden[0]["brand"])
    rebranded = dict(golden[0], sku="ZZ0001", brand=other)
    assert same_product_duplicates([golden[0], rebranded]) == []


#: The per-type floor on DISTINCT specs over SKUs, across brands, at 100K.
#: Identical specs ACROSS brands are realistic (one standard part, many
#: makers) -- the rule is per (type, brand), and that is held to zero above --
#: so this is a floor that catches a collapse, not a target. Measured on the
#: 100K build once metadata (standards claimed, the measurement-system
#: spelling) stopped counting as a difference, rounded down to 0.05: a flat
#: washer is ISO 7089's nine sizes in a handful of materials, so most makers
#: sell the same one (0.15); hammers 0.72, bolts 0.76, flap discs 0.79, kits
#: 0.84, hex keys 0.88, nuts 0.90, every other type 0.93 or more -- but dowel
#: pins, 0.82: each standard fixes its sizes and lengths, so makers overlap.
#: A roller chain is B29.1's 13 sizes in fourteen stocked offers, 94
#: size-and-offer pairs (the sum of each ``roller_chain.OFFERS`` row's chain
#: numbers); its 609 SKUs at ``--lines 39000`` hold 439 distinct specs (0.72,
#: rounded down to 0.70). #98 widened it from nine offers and 63 pairs (509 SKUs,
#: 334 distinct, 0.66 once each brand spells a dimension in its own feed's style)
#: by the heavy series, the four-strand chart and zinc plating the distributor's
#: chart prints; the remaining overlap is makers selling the same standard part.
#: Key stock is 14 sections in two fits, three material and finish
#: pairs and two lengths, 168 bars in all, and every maker sells the same
#: ones: its 965 SKUs hold 184 distinct specs (0.19; the 16 over 168 are
#: unit-defect spellings of a size).
#: A table type (#101) has no row here: see ``TABLE_TYPES``.
DISTINCT_SPEC_FLOOR = {
    "key_stock": 0.15,
    # #830: a round bar is a diameter, an alloy, a finish and a cut length, and every maker
    # of the material family sells the same ones. Measured at 100K, 1038 distinct specs over
    # 1223 SKUs (0.849), rounded down to 0.05.
    "bar_stock_round": 0.80,
    # #830: a hex bar is a size, an alloy and a cut length, 1,080 specs a maker, half the
    # round bar's, so two makers share more of them. Measured at 100K, 796 distinct specs
    # over 1141 SKUs (0.698), rounded down to 0.05.
    "bar_stock_hex": 0.65,
    # #830: a square bar is a width, an alloy and a cut length, 1,044 specs a maker, so two
    # makers share more of them than of the round bar. Measured at 100K, 793 distinct specs
    # over 1168 SKUs (0.679), rounded down to 0.05.
    "bar_stock_square": 0.65,
    "washer_flat": 0.15,
    "roller_chain": 0.70,
    "hammer_ball_pein": 0.70,
    # The six kinds added by #305, measured at 100K: claw 0.81, framing 0.78, ball pein 0.74,
    # dead blow 0.74, sledge 0.73, rubber mallet 0.70, club 0.69. A hammer is a handle, a
    # grip, a face and a few weights, so makers overlap more than for a fastener.
    "hammer_claw": 0.65,
    "hammer_framing": 0.65,
    "hammer_club": 0.65,
    "hammer_sledge": 0.65,
    "hammer_rubber_mallet": 0.65,
    "hammer_dead_blow": 0.65,
    "bolt_hex": 0.75,
    # 0.90 at 100K with the run lines of #766: a run shares lengths with a maker's other line.
    "screw_flat_head": 0.85,
    "abrasive_flap_disc": 0.75,
    "kit_assortment": 0.80,
    # #770: a run line of a spec-bound type states its whole line, where a dropped attribute
    # used to tell one maker's flat SKU from another's. The parts are the same, so makers
    # overlap as they do on key stock. Measured at 100K, hex key 5040 of 6790 (0.742), hex nut
    # 7262 of 12602 (0.576), tap 3102 of 3709 (0.836), rounded down to 0.05.
    "hex_key": 0.70,
    "nut_hex": 0.55,
    "tap_spiral_point": 0.80,
    "dowel_pins": 0.80,
    # #836: a hand file is a shape, a cut grade and a conventional length, and every maker
    # sells the same ones. Measured at 100K, 264 distinct specs over 761 SKUs (0.347),
    # rounded down to 0.05.
    "hand_files": 0.30,
    # #836: a combination wrench is a hex width across flats in six kinds, and every maker
    # sells the same ones, as with key stock. Measured at 100K, 195 distinct specs over 698
    # SKUs (0.279), rounded down to 0.05.
    "combination_wrenches": 0.25,
    # #836: a hex bit socket is a hex key size on a drive, in three kinds, and every maker sells
    # the same ones, as with key stock. Measured at 100K, 306 distinct specs over 705 SKUs
    # (0.434), rounded down to 0.05.
    "hex_bit_sockets": 0.40,
    # #497 stopped publishing the attributes that repeated the type (and the length under
    # the head), which had told some SKUs apart: measured on the 100K build after it, a
    # nylon-insert lock nut 0.82 and a socket head screw 0.89, rounded down to 0.05.
    "lock_nuts_nylon_insert": 0.80,
    "screw_socket_head": 0.85,
    # #750: a drywall or deck screw is one head on a short table of gauges and lengths, so makers
    # overlap by construction. Measured at 100K, drywall 0.505, deck 0.629, sheet metal 0.867,
    # rounded down to 0.05.
    "screw_drywall": 0.50,
    "screw_deck": 0.60,
    "screw_sheet_metal": 0.85,
    # #835: a rigid caster is the maker's plate charts, 93 chart rows per brand, so the brands
    # overlap on the same wheel. Measured at 100K, 366 distinct specs of 644 SKUs (0.568),
    # rounded down to 0.05.
    "rigid_casters": 0.55,
    # #831: an ER collet is a row of the maker's bore ladder in one of three classes, and every
    # maker sells the same bores. Measured at 100K, 894 distinct specs over 1015 SKUs (0.881),
    # rounded down to 0.05.
    "er_collets": 0.85,
    # #834: a cut-resistant glove is one of 29 model lines in one of 6 hand sizes, 174 specs
    # before a dropped gauge, so makers overlap by construction. Measured at 100K, 252 of 759
    # (0.332), rounded down to 0.05.
    "cut_resistant_gloves": 0.30,
    # #1521: a work glove is one of 8 kinds in up to 6 colors and 6 hand sizes, 252 specs, and an
    # insulated one of 6 kinds, 162 specs, and every maker sells the same ones. Measured at 100K,
    # 244 distinct specs of 773 SKUs (0.316) and 149 of 343 (0.434), rounded down to 0.05 and 0.10.
    "work_gloves": 0.30,
    "insulated_work_gloves": 0.40,
    # #834: a pair of safety glasses is a frame style, lens coating and frame color in one of
    # six lens colors, 58 specs in the maker's feed, so makers overlap by construction.
    # Measured at 100K, 58 distinct specs of 414 SKUs (0.140), rounded down to 0.05.
    "safety_glasses": 0.10,
    # #833: a bronze bushing is a stock table's row, and every maker stocks the same tables.
    # Measured at 100K, 843 distinct specs of 1009 SKUs (0.835), rounded down to 0.05.
    "bronze_sleeve_bushings": 0.80,
    # #829: a lag screw is a DIN 571 or ASME B18.2.1 row on a run of stocked lengths, and every
    # maker sells the same rows. Measured at 100K, 731 distinct specs of 848 SKUs (0.862),
    # rounded down to 0.05.
    "lag_screws": 0.85,
    # #829: a flange nut is an ISO 4161 or ASME B18.2.2 row in a serrated or a plain flange and
    # five stocked combinations, 180 specs before a dropped height or finish, and every maker
    # sells the same rows. Measured at 100K, 421 distinct specs of 722 SKUs (0.583), rounded
    # down to 0.05.
    "flange_nuts": 0.55,
    # #829: an acorn cap nut is a DIN 1587 row or an SAE J483 row of a low or a high crown, in
    # five stocked combinations, 175 specs before a dropped head diameter or finish, and every
    # maker sells the same rows. Measured at 100K, 415 distinct specs of 746 SKUs (0.556),
    # rounded down to 0.05.
    "cap_nuts_acorn": 0.55,
    # #829: a coupling nut is a DIN 6334 or ASME B18.2.2 row (19 threads, one length each) in
    # five stocked combinations, 95 specs before a dropped grade or finish, and every maker
    # sells the same rows. Measured at 100K, 244 distinct specs of 636 SKUs (0.384), rounded
    # down to 0.05.
    "coupling_nuts": 0.35,
    # #958: a picture hanger is a style, a metal and a color on a stocked rating, and makers
    # sell the same ones. Measured at 100K, 260 distinct specs of 395 SKUs (0.658), rounded
    # down to 0.05.
    "picture_hangers": 0.65,
    # #958: a cabinet hinge is a style, a metal and a color on a stocked length, and makers
    # sell the same ones. Measured at 100K, 328 distinct specs of 377 SKUs (0.870), rounded
    # down to 0.05.
    "cabinet_hinges": 0.85,
    # #971: a stud finder is a style, an indicator and a scan-mode tier (13 lines), a body
    # color and the tier's two scan depths, 156 specs, and every maker sells the same ones.
    # Measured at 100K, 156 distinct specs of 345 SKUs (0.452), rounded down to 0.05.
    "stud_finders": 0.40,
    # #971: a tape measure is a case material, a lock and a color on a stocked blade length,
    # 540 specs, and makers sell the same ones. Measured at 100K, 308 distinct specs of 384
    # SKUs (0.802), rounded down to 0.05.
    "tape_measures": 0.80,
    # #971: a utility knife is a style on its blade width, a handle material, a color and a
    # blade count, 432 specs, and makers sell the same ones. Measured at 100K, 306 distinct
    # specs of 388 SKUs (0.789), rounded down to 0.05.
    "utility_knives": 0.75,
    # #971: a household tool set is a container, a tool steel and a color on a stocked piece
    # count, 648 specs, and makers sell the same ones. Measured at 100K, 310 distinct specs of
    # 394 SKUs (0.787), rounded down to 0.05.
    "household_tool_sets": 0.75,
}
DEFAULT_DISTINCT_SPEC_FLOOR = 0.90
#: A table type is a dozen sizes in a few materials and packs, so its makers
#: overlap by construction and a share of distinct specs says nothing of it
#: (cotter pins 0.24 and retaining rings 0.21 at this build). What the large
#: build owes instead is the whole table: at least as many distinct specs as
#: the table has cells (108 and 72; the build shows 189 and 148, since a line
#: may or may not state its finish).
TABLE_TYPES = tabletype.tables()


@pytest.mark.default_seed_band
def test_each_type_keeps_its_distinct_spec_floor_at_100k(hundred_k):
    specs: dict[str, set] = collections.defaultdict(set)
    skus: collections.Counter = collections.Counter()
    for doc in hundred_k:
        specs[type_key_of(doc)].add(
            tuple(
                sorted(
                    (a["name"], a["value"])
                    for a in authored_attributes(doc)
                    if a["name"] not in IDENTIFIER_ATTRIBUTES
                )
            )
        )
        skus[type_key_of(doc)] += 1
    assert set(TABLE_TYPES) & set(DISTINCT_SPEC_FLOOR) == set()
    assert set(TABLE_TYPES) <= set(skus)
    for type_key, count in skus.items():
        if type_key in TABLE_TYPES:
            assert len(specs[type_key]) >= TABLE_TYPES[type_key].cells, type_key
            continue
        floor = DISTINCT_SPEC_FLOOR.get(type_key, DEFAULT_DISTINCT_SPEC_FLOOR)
        assert len(specs[type_key]) / count >= floor, (type_key, len(specs[type_key]), count)


def test_every_must_stock_example_is_stocked_at_100k(hundred_k):
    # Each document's attributes once, not once per entry (#1035): the scan was 39 s of CI.
    held = [
        (type_key_of(doc), {a["name"]: a["value"] for a in authored_attributes(doc)})
        for doc in hundred_k
    ]
    for entry in MUST_STOCK:
        assert any(entry.matches(kind, attrs) for kind, attrs in held), entry.example


@pytest.mark.parametrize("which", ["golden", "hundred_k"])
def test_no_two_products_share_a_product_name_catalog_wide(which, request):
    products = {d["product_id"]: d["parent_title"] for d in request.getfixturevalue(which)}
    names = collections.Counter(products.values())
    assert [n for n, c in names.items() if c > 1] == []


@pytest.mark.parametrize("which", ["golden", "hundred_k"])
def test_every_bearing_is_a_real_table_entry_with_its_own_dimensions(which, request):
    """A bearing number names a bore, OD and width. The first version of the
    uniqueness walk renumbered 11,784 bearings to numbers that are not
    bearings, keeping another number's sizes."""
    from synthetic_ecommerce_data.domains.industrial.newtypes import (
        _BEARINGS_INCH,
        _BEARINGS_METRIC,
    )

    table = {n: (b / 25.4, o / 25.4, w / 25.4) for n, b, o, w in _BEARINGS_METRIC}
    table |= {n: (b, o, w) for n, b, o, w in _BEARINGS_INCH}
    checked = 0
    for doc in request.getfixturevalue(which):
        if type_key_of(doc) != "bearing_radial_ball":
            continue
        a = {x["name"]: x["value"] for x in authored_attributes(doc)}
        assert a.get("Bearing Number") in table, (doc["sku"], a.get("Bearing Number"))
        for name, expected in zip(
            ("Bore Dia.", "Outside Dia.", "Width"), table[a["Bearing Number"]], strict=True
        ):
            if name in a:
                assert abs(parse_length(a[name]).inches - expected) < 0.002, (doc["sku"], name)
        checked += 1
    assert checked > 1000


def test_the_series_walk_changes_no_attribute_but_an_identifier():
    """The walk renumbers the series and List Number; a value that merely
    EQUALS the series -- here a planted 'Bearing Number' -- never moves."""
    from synthetic_ecommerce_data.core.config import SMALL
    from synthetic_ecommerce_data.core.model import Attribute
    from synthetic_ecommerce_data.domains.industrial.generate import Generator, LineDraft

    gen = Generator(SMALL, "screw_socket_head")
    first = LineDraft(item="x", brand=BRANDS[0], series="K100", category=("a",))
    gen._unique_series(first, [])
    fact = Attribute("Bearing Number", "K100")
    ident = Attribute("List Number", "K100")
    second = LineDraft(item="x", brand=BRANDS[0], series="K100", category=("a",))
    second.line_attrs = [fact, ident]
    published = [fact, ident]
    gen._unique_series(second, published)
    assert second.series == "K101"
    assert published == [fact, Attribute("List Number", "K101")]
    assert second.line_attrs == [fact, Attribute("List Number", "K101")]


# --- the brand book -----------------------------------------------------------


def test_every_brand_has_a_unique_name_and_id_code():
    assert len(set(BRANDS)) == len(BRANDS)
    assert len({b.code for b in BRAND_BOOK}) == len(BRAND_BOOK)


@pytest.mark.default_seed_band
def test_no_brand_holds_a_tenth_of_100k_or_under_three_in_a_thousand(hundred_k):
    """A few broad houses, many small makers; no brand near a tenth of 100K. A floor on one
    draw: seed 20260918 leaves its smallest maker at 0.0028 (#50). The smallest at the default
    seed sells abrasives only, so its share falls as each #829 fastener type deepens: 530 of
    176,871 (0.0030) once the flange nut did, so the floor is 0.0025."""
    share = collections.Counter(doc["brand"] for doc in hundred_k)
    total = sum(share.values())
    assert max(share.values()) / total <= 0.10
    assert min(share.values()) / total >= 0.0025


def test_the_brand_pool_is_a_long_tail_and_a_few_names_are_ordinary_words(hundred_k):
    share = collections.Counter(doc["brand"] for doc in hundred_k)
    assert set(share) == set(BRANDS), set(BRANDS) - set(share)
    ordinary = {
        "Iron Heron",
        "Lantern Rock",
        "Stone Wicket",
        "Tin Kestrel",
        "Lark & Lathe",
        "Tall Mast",
        "Salt Meadow Works",
        "Wendlow Tool",
    }
    assert ordinary <= set(BRANDS)


def test_not_every_brand_makes_every_type():
    families = [b.families for b in BRAND_BOOK]
    assert sum(len(f) == 1 for f in families) >= len(BRAND_BOOK) // 2


# --- house styles -------------------------------------------------------------


def _contrast(ink: str, paper: str) -> float:
    def lum(color: str) -> float:
        channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    hi, lo = sorted((lum(ink), lum(paper)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_every_brand_has_exactly_one_house_style_and_no_two_share_it():
    from synthetic_ecommerce_data.core.drawing.product_look import PAPER
    from synthetic_ecommerce_data.core.drawing.style import brand_for_house_style, house_style

    styles = {brand: house_style(brand) for brand in BRANDS}
    pairs = {(s.ink, s.frame) for s in styles.values()}
    assert len(pairs) == len(BRANDS)
    # No brand tints the paper (#849): every brand draws on the one.
    assert {s.paper for s in styles.values()} == {PAPER}
    worst = min((_contrast(s.ink, s.paper), b) for b, s in styles.items())
    assert worst[0] >= 3.0, worst
    for brand, style in styles.items():
        assert brand_for_house_style(style.ink, style.frame) == brand
    assert {s.frame for s in styles.values()} == set(FRAMES)
    assert {s.ink for s in styles.values()} == set(INKS)


#: How each frame shows in the SVG: the sheet border sits 6 units in.
_FRAME_MARK = {
    "rule": re.compile(r'<rect x="6" y="6" width="\d+" height="\d+" fill="none"'),
    "rounded": re.compile(r'<rect x="6" y="6" [^>]*rx="14"'),
    "corners": re.compile(r'<path d="M6 24L6 6M6 6L24 6'),
}


def _frames_in(svg: str) -> set[str]:
    return {name for name, mark in _FRAME_MARK.items() if mark.search(svg)}


def test_every_sampled_drawing_is_in_its_own_brands_house_style():
    """One SKU per (brand, type) of the committed catalog, drawn and read back."""
    from synthetic_ecommerce_data.core import bundle
    from synthetic_ecommerce_data.core.drawing import draw_sku
    from synthetic_ecommerce_data.core.drawing.style import house_style

    seen = set()
    facets = bundle.flat_facets(GOLDEN)
    for line in (GOLDEN / "nested.jsonl").read_text("utf-8").splitlines():
        parent = json.loads(line)
        key = (parent["brand"], type_key_of(parent))
        if key in seen:
            continue
        seen.add(key)
        variant = parent["variants"][0]
        record = bundle._record(
            parent, variant, facets[variant["sku"]], facets.authored.get(type_key_of(parent))
        )
        data, _ = draw_sku(type_key_of(parent), parent["brand"], record)
        svg = data.decode()
        style = house_style(parent["brand"])
        assert style.ink in svg and f'fill="{style.paper}"' in svg, key
        frames = _frames_in(svg)
        expected = set() if style.frame == "none" else {style.frame}
        assert frames == expected, (key, frames)
    assert len(seen) > 100


# --- each brand's voice -------------------------------------------------------


def _opening(doc: dict) -> str:
    """What a title says before its item and qualifier: the brand, or nothing."""
    # ``Item`` is no longer published (#497); the line's title still names it: its parent title is
    # ``<brand> <series> -- <qualifier> <item>``, so what follows the dashes is what the
    # variant's title says after its brand.
    item = doc["parent_title"].split(" -- ", 1)[-1]
    # A pack's count leads the brand's own opening (gen#14).
    title = re.sub(r"^\d+PCS ", "", doc["title"])
    return title[: title.index(item)] if item in title else "<no item>"


def _about(sentence: str, facts: str) -> bool:
    """Whether a sentence names something the record publishes.

    A word of the record's values (``TiN``), a five-letter stem of one
    (``galvanizing`` for ``Galvanized``), or one of its numbers.
    """
    fact_words = {w.lower() for w in re.findall(r"[A-Za-z]{3,}", facts)} - {"the", "and", "for"}
    stems = {w[:5] for w in fact_words if len(w) >= 5}
    numbers = set(re.findall(r"\d+", facts))
    words = re.findall(r"[A-Za-z]{3,}|\d+", sentence)
    return any(
        w in numbers or w.lower() in fact_words or (len(w) >= 5 and w[:5].lower() in stems)
        for w in words
    )


def _template(doc: dict) -> str:
    """The brand's template sentences. Since #937 the description ends with the part number
    and the template is in the searchable ``text``, after ``<part number>. `` and before the
    cross-reference and noise sentences, which are removed here."""
    marker = f"{doc['mfr_part_number']}. "
    text = NOISE.sub("", without_compatibility(doc["text"]))
    return " ".join(text.split(marker, 1)[1].split()) if marker in text else ""


def voice_deviations(docs: list[dict]) -> list[tuple]:
    """(brand, type) groups whose titles or descriptions break one template.

    Machinery-free: a brand's titles of one type must all open the same way,
    and its descriptions of one type must share their use line and the
    series-masked family line, in one order.
    """
    openings = collections.defaultdict(set)
    tails = collections.defaultdict(list)
    for doc in docs:
        key = (doc["brand"], type_key_of(doc))
        # A text-match decoy's title is the item and its misleading word alone, in no
        # brand's voice (gen#320); its description still follows the template.
        if not is_incidental_decoy_title(doc["title"]):
            openings[key].add(_opening(doc))
        tail = _template(doc)
        sentences = [s.replace(doc["series"], "{S}") for s in re.split(r"(?<=\.) ", tail) if s]
        facts = " ".join(a["value"] for a in authored_attributes(doc))
        tails[key].append((sentences, facts))
    bad = [(key, "title", sorted(o)) for key, o in openings.items() if len(o) != 1]
    for key, groups in tails.items():
        # The template is what EVERY description of the group says: the use
        # line and the series-masked family line, in one order. A sentence
        # beyond it must be about a fact of that record (a benefit names the
        # material or finish; a pack line carries the quantity).
        common = set.intersection(*(set(sentences) for sentences, _ in groups))
        orders = {tuple(x for x in sentences if x in common) for sentences, _ in groups}
        family = any("{S}" in x for x in common)
        if len(common) < 2 or not family or len(orders) != 1:
            bad.append((key, "description", sorted(common)))
            continue
        for sentences, facts in groups:
            stray = [x for x in sentences if x not in common and not _about(x, facts)]
            if stray:
                bad.append((key, "description", stray))
                break
    return bad


@pytest.mark.parametrize("which", ["golden", "hundred_k"])
def test_every_brand_follows_one_template_per_type(which, request):
    """On the committed file AND on a fresh build, so a generator change reds
    here before a regeneration hides it in the golden."""
    assert voice_deviations(request.getfixturevalue(which)) == []


def test_a_planted_off_template_title_and_description_are_caught(golden):
    doc = next(d for d in golden if not d["title"].startswith(d["brand"]))
    off_title = dict(doc, title=f"{doc['brand']} {doc['title']}")
    assert any(v[1] == "title" for v in voice_deviations([*golden, off_title]))
    marker = f"{doc['mfr_part_number']}. "
    head, tail = doc["text"].split(marker, 1)
    off_description = dict(doc, text=head + marker + "Great value. " + tail[tail.index(" ") :])
    assert any(v[1] == "description" for v in voice_deviations([*golden, off_description]))


def test_two_brands_of_a_type_do_not_all_read_alike(golden):
    """Between brands the template differs: more than one opening per type."""
    openings = collections.defaultdict(set)
    for doc in golden:
        openings[type_key_of(doc)].add(_opening(doc).replace(doc["brand"], "<brand>"))
    assert all(len(o) >= 2 for o in openings.values()), openings


def test_every_qualifier_is_non_factual(golden):
    """No qualifier carries a digit, a material, a finish, a grade or 'heavy',
    and none is a VALUE any attribute of its family publishes -- a title word
    that is also a value could contradict the record that carries another."""
    banned = re.compile(r"\d|steel|carbide|cobalt|brass|nylon|zinc|grade|heavy|iso|ansi|din", re.I)
    assert not [w for words in PRODUCT_WORDS.values() for w in words if banned.search(w)]
    from synthetic_ecommerce_data.domains.industrial.vocab import STANDARDS_FAMILY

    values = collections.defaultdict(set)
    for doc in golden:
        family = STANDARDS_FAMILY[type_key_of(doc)]
        values[family].update(a["value"].lower() for a in authored_attributes(doc))
    clashes = [
        (family, word)
        for family, words in PRODUCT_WORDS.items()
        for word in words
        if any(word.lower() in value for value in values[family])
    ]
    assert clashes == []


# --- no text states what the record does not publish ------------------------

_NUMBER = re.compile(r"\d+(?:[./]\d+)*")


def _defect_signature(attributes: dict[str, str]) -> bool:
    """A record the generator's MODELLED defect rewrote after its title.

    A record mixing inch and metric units (2.22%). Its title carries the value
    before the defect -- the realistic variant this catalog exists to exhibit --
    so a title token need not equal the rewritten attribute.
    """
    units = " ".join(attributes.values())
    inch = '"' in units or " in" in units
    metric = "mm" in units
    return inch and metric


def _lengths_in(values) -> list[float]:
    """Every published length, in inches and in millimetres."""
    out: list[float] = []
    for value in values:
        try:
            inches = parse_length(value).inches
        except Exception:  # noqa: BLE001 -- not a length
            continue
        out.extend((inches, inches * 25.4))
    return out


def _same_quantity(token: str, lengths: list[float]) -> bool:
    try:
        number = float(Fraction(token)) if "/" in token else float(token)
    except (ValueError, ZeroDivisionError):
        return False
    return any(abs(number - m) <= 0.002 * m for m in lengths if m > 0)


def untraced_numbers(docs: list[dict]) -> tuple[list, int]:
    """(docs with a number no field backs, count excused as modelled defects)."""
    bad, excused = [], 0
    for doc in docs:
        attributes = {a["name"]: a["value"] for a in authored_attributes(doc)}
        # Every value of every attribute: a multi-valued one (a kit's ``Sizes
        # Included``) is several entries under one name.
        every_value = [a["value"] for a in authored_attributes(doc)]
        # The part number (#937) is a field of its own.
        own = [*every_value, doc["series"], doc["brand"], doc.get("mfr_part_number", "")]
        backed = set(_NUMBER.findall(" ".join(own)))
        # The cross-reference sentence's numbers are the OTHER product's (the
        # M12 a key drives) and trace to a standard's table instead;
        # ``test_compatibility_text`` checks every one of them there.
        # The brand's template sentences are in ``text`` since #937 (:func:`_template`).
        description = f"{without_compatibility(doc['description'])} {_template(doc)}"
        stated = set(_NUMBER.findall(doc["title"])) | set(_NUMBER.findall(description))
        # A title composed before the unit-mixing defect names a length in
        # the system it was built in (``4.20mm``) beside the value republished
        # in the other (``0.1654"``). The same quantity is not an invented fact.
        lengths = _lengths_in(attributes.values())
        stated = {n for n in stated - backed if not _same_quantity(n, lengths)} | (stated & backed)
        if stated - backed:
            if _defect_signature(attributes):
                excused += 1
            else:
                bad.append((doc["sku"], sorted(stated - backed)))
    return bad, excused


@pytest.mark.parametrize("which", ["golden", "hundred_k"])
def test_every_number_in_the_text_traces_to_a_field(which, request):
    docs = request.getfixturevalue(which)
    bad, excused = untraced_numbers(docs)
    assert bad == [], bad[:10]
    # Excused only on records carrying a modelled defect, and bounded by the
    # defect rates: measured 0.6% of SKUs on both builds.
    assert excused <= 0.02 * len(docs), excused


def test_a_planted_unbacked_number_is_caught(golden):
    doc = next(
        d
        for d in golden
        if not _defect_signature({a["name"]: a["value"] for a in authored_attributes(d)})
    )
    planted = dict(doc, description=doc["description"] + " Rated to 9999 hours.")
    assert untraced_numbers([planted])[0] == [(doc["sku"], ["9999"])]


def test_a_pack_quantity_is_only_ever_the_records_own(golden):
    pack = re.compile(
        r"(\d+) (?:per Pack|Pk|Pack)\b|[Pp]ack of (\d+)|packs of (\d+)|(\d+) per pack"
    )
    for doc in golden:
        quantity = next(
            (a["value"] for a in authored_attributes(doc) if a["name"] == "Units per Pack"), None
        )
        for match in pack.finditer(doc["title"] + " " + doc["description"]):
            assert quantity is not None and quantity in match.groups(), (doc["sku"], match.group(0))


def test_every_drawing_declares_its_intrinsic_size():
    """``width="200" height="300"`` on the root, beside the viewBox.

    A viewBox-only SVG in an <img> sized only by max-width/max-height inside a
    non-growing flex item renders at 0 x 0. Checked on one drawing per
    (brand, type) of the committed catalog and on the root of every one.
    """
    from synthetic_ecommerce_data.core import bundle

    files = bundle.rebuild(GOLDEN)
    root = re.compile(
        rb'^<svg xmlns="http://www.w3.org/2000/svg" width="200" height="300" viewBox="0 0 200 300">'
    )
    bad = [path for path, data in files if not root.match(data)]
    assert files and bad == [], bad[:5]
