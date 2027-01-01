"""The drinks brand is invented: no product sells under "Vine & Valley" (#1566).

``scripts/off_check.py`` found that name among the brands of Open Food Facts, on 662 products of
the two grocery build sizes. The drinks now sell under "Verrow & Vale", which the dump of
2026-12-30 does not hold, and ``real_brands`` refuses the old name in any field.
"""

from __future__ import annotations

from collections.abc import Callable

import pytest

from synthetic_ecommerce_data.domains.retail import (
    brand_owners,
    color_word_brand_rows,
    decoy_rows,
    grocery,
    real_brands,
    samples,
)

REAL, INVENTED = "Vine & Valley", "Verrow & Vale"
SOURCES: dict[str, Callable[[], list[dict]]] = {
    "grocery": grocery.build,
    "samples": lambda: samples.FOOD,
    "decoys": decoy_rows.docs,
    "color words": color_word_brand_rows.docs,
}


@pytest.mark.parametrize("source", SOURCES)
def test_the_drinks_sell_under_the_invented_brand(source):
    docs = SOURCES[source]()
    brands = {d["brand"] for d in docs}
    assert INVENTED in brands
    assert REAL not in brands
    assert [d["title"] for d in docs if REAL in f"{d['title']} {d.get('description')}"] == []


def test_the_invented_brand_has_an_owner_and_the_real_one_none():
    table = brand_owners.table()
    assert table.get(INVENTED) == "third_party"
    assert REAL not in table


@pytest.mark.parametrize("field", ["brand", "title", "description"])
def test_the_guard_refuses_the_real_brand_and_passes_the_invented_one(field):
    assert len(real_brands.check([{"product_id": "p1", field: f"{REAL} Merlot 75cl"}])) == 1
    assert real_brands.check([{"product_id": "p1", field: f"{INVENTED} Merlot 75cl"}]) == []
