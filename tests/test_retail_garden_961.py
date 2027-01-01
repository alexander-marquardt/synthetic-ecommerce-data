"""Garden, slices 1 to 3 (gen#961): planters, outdoor lights, garden chairs, hand tools, watering
cans, bird feeders, garden tables, grill accessories and garden storage.

The Garden department held 827 SKUs at the ceiling build, against the 9,000 the 500K mix plans
(``docs/catalogue-mix-837.md``), so a shopper's search for a planter or a solar path light found
nothing. Slice 1 adds three derivable types, each a spec of its own (``type_specs/planter.py``,
``outdoor_light.py``, ``garden_chair.py``) drawn by :mod:`kit_patio`. These checks hold the
slice's Done-when: the ceiling build has at least 3,400 SKUs under ``Garden``; each type's styles
have unique ids, titles, twin keys and SKU ids; the rows and their drawings are the same on every
call; and a golden slice pins each type's first derived styles, so a change that moves them shows
here. Slice 2 adds hand tools, watering cans and bird feeders (``type_specs/hand_tool.py``,
``watering_can.py``, ``bird_feeder.py``, drawn by :mod:`kit_garden_care`) and raises the floor to
6,000. Slice 3 adds garden tables, grill accessories and garden storage
(``type_specs/garden_table.py``, ``grill_accessory.py``, ``garden_storage.py``, drawn by
:mod:`kit_garden_yard`) and raises the floor to the issue's own: 8,550, 95% of the 9,000 target.
The decoy census of the department (three of each of five classes) is
``tests/test_retail_garden_203.py``, which reads these types from the registry.
"""

from __future__ import annotations

import collections

import pytest

from retail_ceiling import ceiling_build
from retail_golden import check_golden
from synthetic_ecommerce_data.domains.retail import kit, main_colors, scale, type_registry

TYPES = (
    "Planter",
    "Outdoor Light",
    "Garden Chair",
    "Hand Tool",
    "Watering Can",
    "Bird Feeder",
    "Garden Table",
    "Grill Accessory",
    "Garden Storage",
)
KEYS = {
    "Planter": "planter",
    "Outdoor Light": "outdoor_light",
    "Garden Chair": "garden_chair",
    "Hand Tool": "hand_tool",
    "Watering Can": "watering_can",
    "Bird Feeder": "bird_feeder",
    "Garden Table": "garden_table",
    "Grill Accessory": "grill_accessory",
    "Garden Storage": "garden_storage",
}
#: The floor at the ceiling build: the issue's Done-when, 95% of the 9,000 target (slice 1's was
#: 3,400 and slice 2's 6,000, from the gate comments of gen#961).
FLOOR = 8_550


@pytest.fixture(scope="module")
def garden() -> list[dict]:
    return [r for r in ceiling_build().records if r["category_path"][0] == "Garden"]


def test_the_ceiling_build_holds_the_slice_floor_of_garden_skus(garden) -> None:
    skus = sum(r["sku_count"] for r in garden)
    assert skus >= FLOOR, skus


def test_every_type_of_the_slice_is_derived_in_the_ceiling_build(garden) -> None:
    derived = set(ceiling_build().template_of)
    kinds = {r["product_type"] for r in garden if r["product_id"] in derived}
    assert set(TYPES) <= kinds


def _golden(garden: list[dict], ptype: str) -> list[tuple]:
    derived = set(ceiling_build().template_of)
    mine = sorted((r for r in garden if r["product_type"] == ptype and r["product_id"] in derived),
                  key=lambda r: r["product_id"])  # fmt: skip
    return [(r["product_id"], r["title"], r["sku_count"], r["price"]) for r in mine[:3]]


#: Each type's first three derived styles by product id (seed 0, ceiling build).
GOLDEN: dict[str, list[tuple]] = {
    "Planter": [
        ("BRD-01D3D51BC153", "Rookery Garden Co. Wildflower Round Concrete Planter", 12, 33.0),
        ("BRD-048027E684AD", "Fenwold Nursery Paddock Trough Ceramic Planter", 6, 51.0),
        ("BRD-06041DA4CDD7", "Harbour & Pine Copse Square Galvanized Steel Planter", 18, 53.0),
    ],
    "Outdoor Light": [
        ("BRD-012D10F91282", "Larkmoor Sprout Hardwired Cube Wall Light", 12, 15.0),
        ("BRD-02A965807B4F", "Rookery Garden Co. Wildflower Solar Bulkhead Wall Light", 18, 27.0),
        ("BRD-046E72E409C4", "Larkmoor Sunlit Battery-Powered Lantern Path Light", 6, 13.0),
    ],
    "Garden Chair": [
        ("BRD-00224F280A77", "Fenwold Nursery Paddock Reclining Aluminum Garden Chair", 18, 70.0),
        ("BRD-07968A557327", "Thistle & Wren Trellis Reclining Acacia Garden Chair", 12, 27.0),
        ("BRD-0ADE7569A567", "Larkmoor Sprout Stacking Plastic Garden Chair", 6, 27.0),
    ],
    "Hand Tool": [
        ("BRD-00382772E317", "Harbour & Pine Seedling Stainless Steel Pruner", 2, 13.5),
        ("BRD-0264F29EE94B", "Larkmoor Sprout Carbon Steel Cultivator", 2, 10.5),
        ("BRD-045D374AB40F", "Harbour & Pine Seedling Stainless Steel Cultivator", 3, 10.5),
    ],
    "Watering Can": [
        (
            "BRD-023B1301C5CA",
            "Thistle & Wren Trellis Slimline Galvanized Steel Watering Can",
            18,
            33.0,
        ),
        (
            "BRD-03760D4621F8",
            "Larkmoor Sunlit Long Reach Powder-Coated Steel Watering Can",
            12,
            28.0,
        ),
        ("BRD-043D7764161C", "Wrenfield Plot Classic Powder-Coated Steel Watering Can", 18, 9.5),
    ],
    "Bird Feeder": [
        ("BRD-018763BB0040", "Larkmoor Sprout Metal Tube Bird Feeder", 12, 15.5),
        ("BRD-042267D46A49", "Harbour & Pine Copse Plastic Window Bird Feeder", 12, 17.5),
        ("BRD-0BFBE7AF7415", "Rookery Garden Co. Cottage Plastic Platform Bird Feeder", 9, 4.7),
    ],
    "Garden Table": [
        ("BRD-0196A12A28C4", "Larkmoor Sunlit Side Steel Garden Table", 18, 55.0),
        ("BRD-0B9EA02BA2EB", "Rookery Garden Co. Cottage Dining Steel Garden Table", 18, 175.0),
        ("BRD-10FE61035F5F", "Larkmoor Sunlit Dining Steel Garden Table", 6, 52.0),
    ],
    "Grill Accessory": [
        ("BRD-0C88BE889DD6", "Harbour & Pine Seedling Polyester Kettle Grill Cover", 5, 35.0),
        ("BRD-0FBD90213767", "Rookery Garden Co. Wildflower Bamboo Grill Tool Set", 6, 16.5),
        ("BRD-1B45ADEEA116", "Rookery Garden Co. Cottage Polyester Kettle Grill Cover", 6, 40.0),
    ],
    "Garden Storage": [
        ("BRD-052F23343099", "Harbour & Pine Seedling Wood Tall Cabinet", 12, 110.0),
        ("BRD-05A16B606626", "Fenwold Nursery Paddock Resin Deck Box", 18, 150.0),
        ("BRD-0650BEC561C4", "Thistle & Wren Trellis Wood Tall Cabinet", 18, 125.0),
    ],
}


@pytest.mark.parametrize("ptype", TYPES)
def test_each_type_golden_slice(garden, ptype) -> None:
    check_golden(_golden(garden, ptype), GOLDEN[ptype])


@pytest.mark.parametrize("ptype", TYPES)
def test_each_type_has_unique_ids_titles_and_twin_keys(garden, ptype) -> None:
    mine = [r for r in garden if r["product_type"] == ptype]
    assert mine
    for field in ("product_id", "title"):
        repeats = [v for v, n in collections.Counter(r[field] for r in mine).items() if n > 1]
        assert repeats == [], field
    twins = [k for k, n in collections.Counter(scale.twin_key(r) for r in mine).items() if n > 1]
    assert twins == []
    skus = [s["sku"] for r in mine for s in r["skus"]]
    assert len(skus) == len(set(skus))


@pytest.mark.parametrize("ptype", TYPES)
def test_each_type_rows_and_drawings_are_deterministic(ptype) -> None:
    spec = type_registry.specs()[KEYS[ptype]]
    assert spec.derivable and spec.department == "Garden"
    assert [r.doc() for r in spec.rows] == [r.doc() for r in spec.rows]
    fill = kit.Fill("solid", "#123456", "#654321")
    for row in spec.rows:
        params = dict(row.params)
        first = kit.render(row.shape, fill, params=params)
        assert first == kit.render(row.shape, fill, params=params)


@pytest.mark.parametrize("ptype", TYPES)
def test_each_type_offers_the_six_main_colors_on_every_template(ptype) -> None:
    assert ptype not in main_colors.EXCEPTIONS
    for row in type_registry.specs()[KEYS[ptype]].rows:
        assert {c[0] for c in row.colors} >= set(main_colors.MAIN_COLORS), row.code


#: (shape, one reading, another): each param of the slice's shapes changes the drawing.
VARIANTS = [
    ("planter", {"form": "round"}, {"form": "trough"}),
    ("planter", {"material": "ceramic"}, {"material": "galvanized steel"}),
    ("outdoor_light", {"style": "lantern"}, {"style": "bollard"}),
    ("outdoor_light", {"power_source": "solar"}, {"power_source": "plug-in"}),
    ("garden_chair", {"style": "folding"}, {"style": "reclining"}),
    ("garden_chair", {"material": "acacia"}, {"material": "steel"}),
    ("hand_tool", {"kind": "trowel"}, {"kind": "pruner"}),
    ("hand_tool", {"head": "stainless steel"}, {"head": "carbon steel"}),
    ("watering_can", {"style": "classic"}, {"style": "long reach"}),
    ("watering_can", {"material": "plastic"}, {"material": "galvanized steel"}),
    ("bird_feeder", {"style": "tube"}, {"style": "window"}),
    ("bird_feeder", {"material": "metal"}, {"material": "wood"}),
    ("garden_table", {"style": "bistro"}, {"style": "dining"}),
    ("garden_table", {"material": "acacia"}, {"material": "steel"}),
    ("grill_accessory", {"kind": "tool set"}, {"kind": "kettle"}),
    ("grill_accessory", {"material": "stainless steel"}, {"material": "bamboo"}),
    ("garden_storage", {"style": "deck box"}, {"style": "apex"}),
    ("garden_storage", {"material": "resin"}, {"material": "steel"}),
]


@pytest.mark.parametrize(("shape", "one", "other"), VARIANTS, ids=str)
def test_a_param_changes_the_drawing(shape: str, one: dict, other: dict) -> None:
    fill = kit.Fill("solid", "#123456", "#654321")
    assert kit.render(shape, fill, params=one) != kit.render(shape, fill, params=other)
    assert kit.render(shape, fill, params={}) == kit.render(shape, fill, params=one)


@pytest.mark.parametrize("ptype", TYPES)
def test_each_value_of_a_param_draws_apart_from_the_others(ptype) -> None:
    """A pair in ``VARIANTS`` misses a value drawn as another non-default one (wood as plastic)."""
    fill = kit.Fill("solid", "#123456", "#654321")
    rows = type_registry.specs()[KEYS[ptype]].rows
    values: dict[str, set[str]] = collections.defaultdict(set)
    for row in rows:
        for key, value in row.params:
            values[key].add(value)
    shape = rows[0].shape
    for key, seen in values.items():
        drawings = {v: kit.render(shape, fill, params={key: v}) for v in sorted(seen)}
        assert len(set(drawings.values())) == len(drawings), (key, sorted(seen))
