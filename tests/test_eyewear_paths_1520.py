"""The Eyewear section: eyewear already in the catalogue is filed there too (gen#1520, slice 1).

A shopper who browses for glasses found them in three unrelated corners: sunglasses under
``Womens > Accessories``, ski and swimming goggles under their sports, protective glasses under
``Workshop & safety``. A new ``Eyewear`` department holds each of them as a further path
(``category_paths``, the mugs' mechanism of gen#602), and each keeps the place it had: the primary
path leads. The industrial protective glasses are the first industrial lines filed twice, so the
industrial documents, nested and flat, carry ``category_paths`` as the retail ones do. Every other
product keeps its one path.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import type_gates
from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.core import departments, standard
from synthetic_ecommerce_data.domains.retail import real_classes, scale
from synthetic_ecommerce_data.prism import index

GOLDEN = Path(__file__).resolve().parents[1] / "golden-catalog"

#: Each retail path whose products are also filed under Eyewear -> that Eyewear path.
RETAIL_EYEWEAR = {
    ("Womens", "Accessories", "Sunglasses"): ("Eyewear", "Sunglasses", "Womens sunglasses"),
    ("Sports & outdoors", "Winter sports", "Ski goggles"): (
        "Eyewear", "Sports eyewear", "Ski goggles",
    ),
    ("Sports & outdoors", "Swimming", "Swimming goggles"): (
        "Eyewear", "Sports eyewear", "Swimming goggles",
    ),
}  # fmt: skip
PROTECTIVE = ("Workshop & safety", "Safety", "Eye protection", "Protective glasses")
PROTECTIVE_EYEWEAR = ("Eyewear", "Protective glasses")
#: The industrial gloves filed twice (gen#1521), pinned by ``test_industrial_glove_paths_1521.py``.
GLOVES = {
    ("Workshop & safety", "Safety", "Hand protection", "Cut-resistant gloves"),
    ("Workshop & safety", "Safety", "Hand protection", "Insulated work gloves"),
}
#: The other retail paths filed twice (gen#602, 606, 808, 1519, 1521), by primary path.
EARLIER_PAIRS = {
    ("Gifts", "Mugs"),
    ("Womens", "Shoes", "Heels", "Court shoes"),
    ("Womens", "Shoes", "Formal shoes", "Court shoes"),
    ("Home", "Furniture", "Sofas"),
    ("Mens", "Shoes", "Boots", "Safety boots"),
    ("Womens", "Shoes", "Boots", "Safety boots"),
    ("Garden", "Garden tools", "Gardening gloves"),
}
#: The racket sports glasses of slice 2, filed at their own place and under Eyewear
#: (``tests/test_racket_sports_eyewear_1520.py``).
RACKET = ("Sports & outdoors", "Team & racket sports", "Racket sports eyewear")


def _paths(doc: dict) -> list[tuple[str, ...]]:
    return [tuple(p) for p in doc.get("category_paths", [doc["category_path"]])]


@pytest.fixture(scope="module")
def documents() -> list[dict]:
    return scale.documents(ceiling_build())


@pytest.fixture(scope="module")
def eyewear(documents: list[dict]) -> list[dict]:
    return [d for d in documents if tuple(d["category_path"]) in RETAIL_EYEWEAR]


@pytest.fixture(scope="module")
def protective_flat() -> list[dict]:
    return [json.loads(line) for line in type_gates.default_records("safety_glasses")]


def test_eyewear_is_a_retail_department() -> None:
    assert "Eyewear" in departments.RETAIL


def test_every_retail_eyewear_product_is_filed_under_eyewear_too(eyewear: list[dict]) -> None:
    assert {tuple(d["category_path"]) for d in eyewear} == set(RETAIL_EYEWEAR)
    bad = {
        d["product_id"]: _paths(d)
        for d in eyewear
        if _paths(d) != [tuple(d["category_path"]), RETAIL_EYEWEAR[tuple(d["category_path"])]]
    }
    assert bad == {}, f"{len(bad)} of {len(eyewear)}, e.g. {sorted(bad.items())[:3]}"


def test_the_retail_eyewear_documents_pass_the_standard_and_the_tree_rules(
    eyewear: list[dict],
) -> None:
    assert eyewear
    assert [e for d in eyewear for e in standard.check_document(d)] == []
    assert real_classes.check_category_paths(eyewear) == []


def test_every_other_retail_product_keeps_its_one_path(documents: list[dict]) -> None:
    twice = {tuple(d["category_path"]) for d in documents if "category_paths" in d}
    assert twice
    assert twice <= EARLIER_PAIRS | set(RETAIL_EYEWEAR) | {RACKET}, sorted(twice - EARLIER_PAIRS)


def test_every_protective_glasses_sku_is_filed_under_eyewear_too(
    protective_flat: list[dict],
) -> None:
    assert protective_flat
    bad = [r["sku"] for r in protective_flat if _paths(r) != [PROTECTIVE, PROTECTIVE_EYEWEAR]]
    assert bad == [], f"{len(bad)} of {len(protective_flat)}, e.g. {bad[:3]}"


def test_a_protective_glasses_sku_is_found_by_the_word_eyewear(protective_flat: list[dict]) -> None:
    assert protective_flat
    assert all(" Eyewear " in f" {r['text']} " for r in protective_flat)
    # the node both paths end in is said once, not once per path
    assert all(r["text"].count("Protective glasses") == 1 for r in protective_flat)


def test_the_joined_path_holds_both_trees_once(protective_flat: list[dict]) -> None:
    assert protective_flat
    want = {index.PATH_SEPARATOR.join(PROTECTIVE), index.PATH_SEPARATOR.join(PROTECTIVE_EYEWEAR)}
    for row in protective_flat:
        joined = index.project(row)[index.CATEGORY_PATH_FIELD]
        assert len(joined) == len(set(joined)), row["sku"]
        assert want <= set(joined), row["sku"]


@pytest.mark.parametrize("name", ["flat.jsonl", "nested.jsonl"])
def test_in_the_golden_catalog_only_glasses_and_gloves_are_filed_twice(name: str) -> None:
    with (GOLDEN / name).open(encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle]
    twice = [r for r in rows if "category_paths" in r]
    assert twice
    assert {tuple(r["category_path"]) for r in twice} == {PROTECTIVE, *GLOVES}
    assert all(
        _paths(r) == [PROTECTIVE, PROTECTIVE_EYEWEAR]
        for r in twice
        if tuple(r["category_path"]) == PROTECTIVE
    )
    once = [r for r in rows if r["category_path"] == list(PROTECTIVE) and "category_paths" not in r]
    assert once == []
