"""Gloves sit in a retail gloves section of each people root and in the garden (gen#1521).

Gloves were one Womens leaf, a golf and a baseball leaf: no men's or kids' gloves, no winter
gloves and no gardening gloves. The one ``Gloves`` type (``type_specs/gloves.py``) now has rows
at ``Womens``, ``Mens`` and ``Kids > Accessories > Gloves`` and at ``Garden > Garden tools >
Gardening gloves``. A leather gardening glove is a work glove too, so it is also filed at
``Workshop & safety > Safety > Hand protection > Work gloves`` (``multi_path.py``, the mug
mechanism of gen#602): one document, both paths, the Garden one first. Every other glove keeps
its one path, the golf and baseball gloves among them.
"""

from __future__ import annotations

import collections

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.core import standard
from synthetic_ecommerce_data.domains.retail import export, kit, scale
from synthetic_ecommerce_data.domains.retail.type_specs import gloves as gloves_spec
from synthetic_ecommerce_data.prism import index

WOMENS = ("Womens", "Accessories", "Gloves")
MENS = ("Mens", "Accessories", "Gloves")
KIDS = ("Kids", "Accessories", "Gloves")
GARDEN = ("Garden", "Garden tools", "Gardening gloves")
WORK = ("Workshop & safety", "Safety", "Hand protection", "Work gloves")
GOLF = ("Sports & outdoors", "Golf", "Golf gloves")
BASEBALL = ("Sports & outdoors", "Baseball", "Baseball gloves")
SECTIONS = (WOMENS, MENS, KIDS, GARDEN)
LEATHER = {"Leather", "Gauntlet"}
SEP = index.PATH_SEPARATOR
OLD_KINDS = ("Knitted", "Leather", "Touchscreen", "Mittens")


def _style(doc: dict) -> str:
    return str(next(e["value"] for e in doc["attributes"] if e["key"] == "glove_style"))


def _paths(doc: dict) -> list[tuple[str, ...]]:
    return [tuple(p) for p in doc.get("category_paths", [])]


@pytest.fixture(scope="module")
def documents() -> list[dict]:
    return scale.documents(ceiling_build())


@pytest.fixture(scope="module")
def gloves(documents: list[dict]) -> dict[tuple[str, ...], list[dict]]:
    """Every glove document, by its primary path."""
    out: dict[tuple[str, ...], list[dict]] = collections.defaultdict(list)
    for d in documents:
        if tuple(d["category_path"]) in (*SECTIONS, GOLF, BASEBALL):
            out[tuple(d["category_path"])].append(d)
    return out


def _skus(docs: list[dict]) -> int:
    return sum(len(d["variants"]) for d in docs)


def test_each_people_root_and_the_garden_has_a_gloves_section(gloves: dict) -> None:
    assert {p: len(gloves[p]) >= 3 for p in SECTIONS} == {p: True for p in SECTIONS}
    assert {d["product_type"] for p in SECTIONS for d in gloves[p]} == {"Gloves"}


def test_the_new_sections_hold_about_the_asked_for_skus(gloves: dict) -> None:
    assert _skus(gloves[MENS]) + _skus(gloves[KIDS]) >= 130
    assert _skus(gloves[GARDEN]) >= 100


def test_mens_and_kids_gloves_include_winter_gloves(gloves: dict) -> None:
    for path in (MENS, KIDS):
        winter = [d for d in gloves[path] if "winter" in d["title"].lower()]
        assert len(winter) >= 2, path
        assert {_style(d) for d in winter} & {"Insulated", "Mittens"}, path


def test_mens_gloves_are_for_men_and_kids_gloves_for_kids(gloves: dict) -> None:
    for path, want in ((MENS, {"Mens"}), (KIDS, {"Unisex"})):
        got = {e["value"] for d in gloves[path] for e in d["attributes"] if e["key"] == "audience"}
        assert got == want, path


def test_a_kids_pair_is_sized_s_to_l_and_an_adult_pair_s_to_xl(gloves: dict) -> None:
    adult = {"S", "M", "L", "XL"}
    for path, want in ((KIDS, {"S", "M", "L"}), (MENS, adult), (GARDEN, adult)):
        got = {
            e["value"] for d in gloves[path] for v in d["variants"] for e in v["attributes"]
            if e["key"] == "glove_size_letter"
        }  # fmt: skip
        assert got == want, path


def test_every_leather_gardening_glove_is_also_a_work_glove(gloves: dict) -> None:
    leather = [d for d in gloves[GARDEN] if _style(d) in LEATHER]
    assert len(leather) >= 2
    assert {d["product_id"]: _paths(d) for d in leather if _paths(d) != [GARDEN, WORK]} == {}


def test_every_other_glove_keeps_its_one_path(gloves: dict) -> None:
    rest = [
        d for p, docs in gloves.items() for d in docs
        if not (p == GARDEN and _style(d) in LEATHER)
    ]  # fmt: skip
    assert len(rest) >= 40
    assert [d["product_id"] for d in rest if "category_paths" in d] == []
    assert {_style(d) for d in gloves[GARDEN]} - LEATHER, "a gardening glove that is not leather"


def test_a_work_glove_is_found_by_a_filter_on_either_path(gloves: dict) -> None:
    leather = [d for d in gloves[GARDEN] if _style(d) in LEATHER]
    rows = [
        index.project(r) for d in leather for r in standard.flat_documents(d, export.NUMERIC_FACTS)
    ]  # fmt: skip
    assert rows
    for row in rows:
        joined = row[index.CATEGORY_PATH_FIELD]
        assert SEP.join(GARDEN) in joined and SEP.join(WORK) in joined, row["sku"]
        assert SEP.join(WORK[:3]) in joined, row["sku"]
        assert len(joined) == len(set(joined)), row["sku"]


def test_a_two_path_glove_passes_the_standard(gloves: dict) -> None:
    leather = [d for d in gloves[GARDEN] if _style(d) in LEATHER]
    assert leather
    assert [p for d in leather for p in standard.check_document(d)] == []


@pytest.mark.parametrize("kind", ["Insulated", "Coated", "Gauntlet"])
def test_each_new_glove_kind_changes_the_drawing(kind: str) -> None:
    assert gloves_spec.SPEC.rows
    fill = kit.Fill("solid", "#c8312e")
    old = {k: kit.render("gloves", fill, params={"kind": k}) for k in OLD_KINDS}
    assert len(set(old.values())) == len(OLD_KINDS)
    assert kit.render("gloves", fill, params={"kind": kind}) not in old.values()
