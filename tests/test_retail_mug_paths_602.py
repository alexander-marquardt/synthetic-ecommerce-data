"""A retail mug that is an everyday mug and a gift is one document filed at two paths (gen#602).

A mug sat at ``Home > Kitchen & dining > Drinkware > Mugs`` or at ``Gifts > Mugs``, never both, so
a shopper who browsed one tree missed the mugs of the other. A product now carries
``category_paths``: its primary ``category_path`` first, then each further path it is also filed at.
Since gen#1522 only the everyday mugs that are good gifts too (``gift_mug.EVERYDAY``) are filed
twice; a gift mug sits at Gifts only and an everyday mug at Home only
(``tests/test_gift_mugs_1522.py``).
The mugs are the worked example (``docs/retail-prototype.md``, "A product at several category
paths"). The prism projection (``category_path_joined``) is the union of the cumulative paths, so
both facets count a mug once and a filter on either path finds all of them.

The decoy mugs of ``decor_rows`` (a cat ornament, a thank-you card) keep their one path: they are
there to be the wrong answer to "mug".
"""

from __future__ import annotations

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.core import emit, standard
from synthetic_ecommerce_data.domains.retail import (
    decor_rows,
    export,
    scale,
)
from synthetic_ecommerce_data.domains.retail.type_specs import gift_mug
from synthetic_ecommerce_data.prism import index

HOME = ("Home", "Kitchen & dining", "Drinkware", "Mugs")
GIFTS = ("Gifts", "Mugs")
SEP = index.PATH_SEPARATOR
HOME_JOINED, GIFTS_JOINED = SEP.join(HOME), SEP.join(GIFTS)


@pytest.fixture(scope="module")
def documents() -> list[dict]:
    return scale.documents(ceiling_build())


@pytest.fixture(scope="module")
def mugs(documents: list[dict]) -> list[dict]:
    """Every shipped document at either mug path, the decoys apart."""
    decoys = decor_rows.decoy_ids()
    return [
        d for d in documents
        if tuple(d["category_path"]) in (HOME, GIFTS) and d["product_id"] not in decoys
    ]  # fmt: skip


@pytest.fixture(scope="module")
def filed_twice(mugs: list[dict]) -> list[dict]:
    """The everyday mugs that are good gifts too: the mugs filed at both paths (gen#1522)."""
    return [d for d in mugs if d["product_id"] in gift_mug.everyday_ids()]


@pytest.fixture(scope="module")
def decoy_mugs(documents: list[dict]) -> list[dict]:
    return [
        d for d in documents
        if tuple(d["category_path"]) == HOME and d["product_id"] in decor_rows.decoy_ids()
    ]  # fmt: skip


def _paths(doc: dict) -> list[tuple[str, ...]]:
    return [tuple(p) for p in doc.get("category_paths", [])]


def test_the_build_holds_mugs_at_both_paths(mugs: list[dict]) -> None:
    roots = {tuple(d["category_path"]) for d in mugs}
    assert roots == {HOME, GIFTS}
    assert len(mugs) >= 22


def test_an_everyday_gift_mug_is_one_document_carrying_both_paths(filed_twice: list[dict]) -> None:
    assert filed_twice
    bad = {d["product_id"]: _paths(d) for d in filed_twice if set(_paths(d)) != {HOME, GIFTS}}
    assert bad == {}, f"mugs that do not carry both paths: {sorted(bad)[:5]}"
    for d in filed_twice:
        assert _paths(d)[0] == tuple(d["category_path"]), d["product_id"]  # the primary leads
        assert len(_paths(d)) == 2, d["product_id"]


def test_a_mug_is_listed_once(mugs: list[dict]) -> None:
    ids = [d["product_id"] for d in mugs]
    assert len(ids) == len(set(ids))


def test_the_decoy_mugs_keep_their_one_path(decoy_mugs: list[dict]) -> None:
    assert len(decoy_mugs) == 2
    assert all("category_paths" not in d for d in decoy_mugs)


def test_a_mug_document_passes_the_standard(mugs: list[dict]) -> None:
    assert [p for d in mugs[:40] for p in standard.check_document(d)] == []


def _rows(docs: list[dict]) -> list[dict]:
    return [
        index.project(r)
        for d in docs
        for r in standard.flat_documents(d, export.NUMERIC_FACTS)
    ]


def test_both_category_facets_count_each_mug_once_and_a_filter_finds_all(
    filed_twice: list[dict],
) -> None:
    rows = _rows(filed_twice)
    assert rows
    for row in rows:
        joined = row[index.CATEGORY_PATH_FIELD]
        assert len(joined) == len(set(joined)), row["sku"]
        assert HOME_JOINED in joined and GIFTS_JOINED in joined, row["sku"]
    want = {d["product_id"] for d in filed_twice}
    for value in (HOME_JOINED, GIFTS_JOINED):
        found = {r["product_id"] for r in rows if value in r[index.CATEGORY_PATH_FIELD]}
        assert found == want, value


def test_a_single_path_row_projects_as_before() -> None:
    row = {"category_path": ["Home", "Bedding", "Duvets"]}
    assert index.project(row)[index.CATEGORY_PATH_FIELD] == [
        "Home", "Home/Bedding", "Home/Bedding/Duvets",
    ]  # fmt: skip


def test_the_projection_is_the_union_of_the_cumulative_paths() -> None:
    a, b = ["Home", "Kitchen", "Mugs"], ["Home", "Kitchen", "Cups"]
    row = {"category_path": a, "category_paths": [a, b, ["Gifts", "Mugs"]]}
    assert index.project(row)[index.CATEGORY_PATH_FIELD] == [
        "Home", "Home/Kitchen", "Home/Kitchen/Mugs", "Home/Kitchen/Cups", "Gifts", "Gifts/Mugs",
    ]  # fmt: skip


def test_both_mappings_know_the_field() -> None:
    assert "category_paths" in emit.NESTED_MAPPING["mappings"]["properties"]
    assert "category_paths" in emit.FLAT_MAPPING["mappings"]["properties"]


# --- the searchable text reads every path, each node once ------------------------------------


def _style(**paths: list) -> dict:
    """The least nested document ``standard.flat_documents`` reads, at ``paths``."""
    variant = {"sku": "S", "title": "Title", "attributes": []}
    return {
        "product_id": "P", "product_type": "T", "product_type_label": "T", "title": "Title",
        "brand": "Brand", "attributes": [], "variants": [variant], **paths,
    }  # fmt: skip


def test_the_text_adds_only_the_nodes_a_further_path_brings() -> None:
    a, b, c = ["Home", "Kitchen", "Mugs"], ["Home", "Kitchen", "Cups"], ["Gifts", "Cups"]
    doc = _style(category_path=a, category_paths=[a, b, c])
    assert standard.flat_documents(doc)[0]["text"] == "Title Brand Home Kitchen Mugs Cups Gifts"


def test_the_text_of_a_product_with_one_path_is_that_path() -> None:
    doc = _style(category_path=["Home", "Kitchen", "Mugs"])
    assert standard.flat_documents(doc)[0]["text"] == "Title Brand Home Kitchen Mugs"


def test_a_filed_mug_is_searchable_at_both_paths(filed_twice: list[dict]) -> None:
    rows = [row for d in filed_twice for row in standard.flat_documents(d, export.NUMERIC_FACTS)]
    assert rows
    both = {"Gifts", "Kitchen"}
    assert [row["sku"] for row in rows if not both <= set(row["text"].split())] == []


# --- the standard accepts a two-path product and refuses a malformed second path -------------


def _real_problems(doc: dict) -> list[str]:
    """The findings about ``category_paths`` itself: not "is not a field of the standard", which
    refuses every shape alike and would pass a check that looks at nothing."""
    return [p for p in standard.check_document(doc) if "is not a field" not in p]


@pytest.fixture(scope="module")
def two_path(mugs: list[dict]) -> dict:
    return mugs[0]


def test_a_two_path_product_passes_the_standard(two_path: dict) -> None:
    doc = {**two_path, "category_paths": [list(HOME), list(GIFTS)]}
    assert standard.check_document(doc) == []


@pytest.mark.parametrize(
    "second",
    [[], ["Gifts", ""], ["Gifts", 7], "Gifts/Mugs", list(HOME)],
    ids=["empty", "empty-node", "non-string-node", "not-a-list", "repeats-the-primary"],
)
def test_a_malformed_second_path_fails_the_standard(two_path: dict, second: object) -> None:
    doc = {**two_path, "category_paths": [list(HOME), second]}
    assert len(_real_problems(doc)) >= 1


def test_the_primary_path_must_lead(two_path: dict) -> None:
    doc = {**two_path, "category_paths": [list(GIFTS), list(HOME)]}
    assert len(_real_problems(doc)) >= 1
