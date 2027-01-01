"""Small kitchen appliances, slice 1 of gen#963: coffee makers, air fryers and blenders.

``Home > Small Appliances`` held only kettles and toasters, so a search for ``air fryer`` or
``coffee maker`` found nothing. Slice 1 adds three derivable types, each a spec of its own
(``type_specs/coffee_maker.py``, ``air_fryer.py``, ``blender.py``) drawn by
:mod:`kit_kitchen_appliances`. These checks hold the slice's Done-when (the gate comment of
gen#963): the ceiling build has at least 24,000 SKUs under ``Home``; each type's styles have
unique ids, titles, twin keys and SKU ids; the rows and their drawings are the same on every
call; and a golden slice pins each type's first derived styles, so a change that moves them
shows here.
"""

from __future__ import annotations

import collections

import pytest

from retail_ceiling import ceiling_build
from retail_golden import check_golden
from synthetic_ecommerce_data.domains.retail import kit, scale, type_registry

#: The department, the top level of every path the slice adds to.
ROOT = "Home"
CATEGORY = "Small Appliances"
TYPES = ("Coffee Maker", "Air Fryer", "Blender")
KEYS = {"Coffee Maker": "coffee_maker", "Air Fryer": "air_fryer", "Blender": "blender"}
#: The slice's floor at the ceiling build: main held 20,650 with slice 2 (gen#995), and the
#: three types add 3,471.
FLOOR = 24_000


@pytest.fixture(scope="module")
def home() -> list[dict]:
    return [r for r in ceiling_build().records if r["category_path"][0] == ROOT]


def test_the_ceiling_build_holds_the_slice_floor_of_home_skus(home) -> None:
    skus = sum(r["sku_count"] for r in home)
    assert skus >= FLOOR, skus


def test_every_type_of_the_slice_is_derived_under_small_appliances(home) -> None:
    derived = set(ceiling_build().template_of)
    mine = [r for r in home if r["product_type"] in TYPES]
    assert {r["product_type"] for r in mine if r["product_id"] in derived} == set(TYPES)
    assert {r["category_path"][1] for r in mine} == {CATEGORY}


@pytest.mark.parametrize("ptype", TYPES)
def test_each_type_has_unique_ids_titles_and_twin_keys(home, ptype) -> None:
    mine = [r for r in home if r["product_type"] == ptype]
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
    specs = type_registry.specs()
    assert KEYS[ptype] in specs, sorted(specs)
    spec = specs[KEYS[ptype]]
    assert spec.derivable
    assert [r.doc() for r in spec.rows] == [r.doc() for r in spec.rows]
    fill = kit.Fill("solid", "#123456", "#654321")
    for row in spec.rows:
        params = dict(row.params)
        first = kit.render(row.shape, fill, params=params)
        assert first == kit.render(row.shape, fill, params=params)


def _golden(home: list[dict], ptype: str) -> list[tuple]:
    derived = set(ceiling_build().template_of)
    mine = sorted((r for r in home if r["product_type"] == ptype and r["product_id"] in derived),
                  key=lambda r: r["product_id"])  # fmt: skip
    return [(r["product_id"], r["title"], r["sku_count"], r["price"]) for r in mine[:3]]


#: Each type's first three derived styles by product id (seed 0, ceiling build).
GOLDEN: dict[str, list[tuple]] = {
    "Coffee Maker": [
        ("BRD-021CA5CD9C3B", "Brackenmere Home Pinch Programmable Espresso Coffee Maker", 2, 66.0),
        ("BRD-023C5545161D", "Lanternby Saute Stainless Cold Brew Coffee Maker", 6, 46.0),
        ("BRD-029816BF77F5", "Calderby & Lune Whip Digital Bean to Cup Coffee Maker", 6, 410.0),
    ],
    "Air Fryer": [
        ("BRD-00349F1B278D", "Hearth & Table Braise Push Button Single Basket Air Fryer", 8, 110.0),
        ("BRD-06B2596205A5", "Brackenmere Home Pinch Smart Viewing Window Air Fryer", 8, 53.0),
        ("BRD-07EB88345FAC", "Emberly Home Sift Push Button Compact Air Fryer", 10, 125.0),
    ],
    "Blender": [
        ("BRD-0742DE016BBF", "Calderby & Lune Sizzle Glass Jar Hand Blender", 6, 46.0),
        ("BRD-08B42FFC2605", "Hearth & Table Braise Compact Personal Blender", 6, 32.0),
        ("BRD-0921F8305C2C", "Hearth & Table Braise High Speed Hand Blender", 6, 28.0),
    ],
}  # fmt: skip


@pytest.mark.parametrize("ptype", TYPES)
def test_each_type_golden_slice(home, ptype) -> None:
    check_golden(_golden(home, ptype), GOLDEN[ptype])
