"""The retail tree has one root per department, and no document states a ``department`` (gen#281).

The store's department is the top level of ``category_path``, read downstream. The build had
two roots for food (``Food & Drink`` and ``Food``), a ``Baby`` root beside ``Kids`` and an
``Electricals`` root beside ``Home``, and every document also carried a ``department`` attribute
that mixed audience (Clothing) and product kind (Footwear): two departments for one product.

The guard is the closed list of top levels (:data:`DEPARTMENTS`): a root in none of them, or a
listed one no style sits under, fails here, at every layer a document passes through (the build
records, the nested documents, the flat per-SKU documents and the authored export).
"""

from __future__ import annotations

import collections
from typing import Any

import pytest

from synthetic_ecommerce_data.core import departments
from synthetic_ecommerce_data.core.letter_case import sentence_case
from synthetic_ecommerce_data.domains.retail import (
    audience,
    export,
    multi_path,
    scale,
)

#: The store's departments, and the only values the top level of a retail ``category_path``
#: takes: core's closed list (``core/departments.py``, slice 3 of the 2026-10-28 ruling on #125),
#: and the industrial department that safety boots (gen#1519) and leather gardening gloves
#: (gen#1521) are also filed under.
DEPARTMENTS = frozenset(departments.RETAIL) | {"Workshop & safety"}
#: The departments that hold only further paths (``category_paths``): each product there keeps
#: its own department as its primary path (Eyewear, gen#1520, until its own glasses land; the
#: safety boots' and work gloves' Workshop & safety, gen#1519, gen#1521).
FILED_ONLY = frozenset({"Eyewear", "Workshop & safety"})
#: The departments a primary ``category_path`` starts at.
PRIMARY = DEPARTMENTS - FILED_ONLY
#: The roots the build once had -> the first two nodes their subtree now starts with.
FOLDED_ROOTS = {
    "Food": ["Food & drink", "Fruit & vegetables"],
    "Baby": ["Kids", "Baby"],
    "Electricals": ["Home", "Electricals"],
}


@pytest.fixture(scope="module")
def built() -> scale.Scaled:
    """Every template, then a few thousand SKUs of derived styles."""
    return scale.build(sum(t["sku_count"] for t in scale.templates()) + 3000)


@pytest.fixture(scope="module")
def nested(built: scale.Scaled) -> list[dict[str, Any]]:
    return scale.documents(built)


def _top_levels(docs: list[dict[str, Any]]) -> collections.Counter[str]:
    # Records are authored (Title Case); documents are published (gen#499): both count by the
    # published spelling of the department.
    return collections.Counter(sentence_case(d["category_path"][0]) for d in docs)


def _filed_tops(docs: list[dict[str, Any]], *, records: bool = False) -> set[str]:
    """The departments ``docs`` are filed under by any path: a document's ``category_paths``, or
    with ``records`` a build record's path and its :func:`multi_path.other_paths` (gen#602)."""
    return {
        sentence_case(path[0])
        for d in docs
        for path in (
            [d["category_path"], *multi_path.other_paths(d)] if records
            else d.get("category_paths") or [d["category_path"]]
        )
    }  # fmt: skip


def test_the_build_records_sit_under_exactly_the_declared_departments(built: scale.Scaled) -> None:
    assert len(built.records) > len(scale.templates())  # derived styles are in it
    assert set(_top_levels(built.records)) == PRIMARY
    assert _filed_tops(built.records, records=True) == DEPARTMENTS


def test_the_templates_sit_under_exactly_the_declared_departments() -> None:
    assert set(_top_levels(scale.templates())) == PRIMARY
    assert _filed_tops(scale.templates(), records=True) == DEPARTMENTS


def test_the_nested_documents_sit_under_exactly_the_declared_departments(
    nested: list[dict[str, Any]],
) -> None:
    assert set(_top_levels(nested)) == PRIMARY
    assert _filed_tops(nested) == DEPARTMENTS


def test_the_flat_documents_sit_under_exactly_the_declared_departments(
    nested: list[dict[str, Any]],
) -> None:
    flat = scale.flat(nested)
    assert {r["category_path"][0] for r in flat} == PRIMARY
    assert _filed_tops(flat) == DEPARTMENTS


def test_the_authored_export_sits_under_declared_departments() -> None:
    assert set(_top_levels(export.documents())) <= DEPARTMENTS


@pytest.mark.parametrize(("old", "prefix"), sorted(FOLDED_ROOTS.items()), ids=sorted(FOLDED_ROOTS))
def test_a_folded_root_keeps_its_subtree_under_its_new_parent(
    old: str, prefix: list[str], built: scale.Scaled
) -> None:
    paths = [r["category_path"] for r in built.records]
    assert [p for p in paths if p[0] == old] == []
    assert any([sentence_case(node) for node in p[:2]] == prefix for p in paths)


def test_a_baby_style_is_still_sold_to_babies() -> None:
    assert audience.audience_of_path(["Kids", "Baby", "Coats & Jackets"]) == audience.BABY


def test_no_nested_document_carries_a_department_attribute(nested: list[dict[str, Any]]) -> None:
    assert [d["product_id"] for d in nested if _has_department(d)] == []


def test_no_flat_document_carries_a_department_column_or_facet(
    nested: list[dict[str, Any]],
) -> None:
    flat = scale.flat(nested)
    assert flat
    assert [
        r["sku"] for r in flat if "department" in r or "department" in r.get("facets", {})
    ] == []


def test_the_authored_export_carries_no_department_attribute() -> None:
    docs = export.documents()
    assert docs
    assert [d["product_id"] for d in docs if _has_department(d)] == []


def test_the_exported_field_list_has_no_department_entry() -> None:
    assert "department" not in {key for key, _, _ in export.FACTS.values()}


def test_the_measured_ceiling_figures_name_exactly_the_declared_departments() -> None:
    """The 110K export's per-top-level counts (``retail_figures.figures()``, measured by
    ``retail_figures.py``) cover every declared department and no other."""
    from synthetic_ecommerce_data.domains.retail.retail_figures import figures as measured

    figures = measured()["ceiling"]
    assert {sentence_case(name) for name in figures["top_levels"]} == PRIMARY
    assert sum(t["skus"] for t in figures["top_levels"].values()) == figures["skus"]


def _has_department(doc: dict[str, Any]) -> bool:
    entries = doc["attributes"] + [e for v in doc["variants"] for e in v["attributes"]]
    return any(e["key"] == "department" for e in entries)
