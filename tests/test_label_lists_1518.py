"""Coffee pods, granola and baking state their ingredients (gen#1518, slice 1).

The grocery build lists the ingredients of its own SKUs; a type spec's style and the styles derived
from it had none. ``label_lists`` labels them at the end of ``scale.build``. These tests read the
ceiling build, where every derived style exists. The allergen words are
``test_grocery_ingredients_154``'s own, so a list cannot pass by agreeing with its table.
"""

from __future__ import annotations

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import grocery, label_lists, scale
from synthetic_ecommerce_data.domains.retail import grocery_ingredients as gi
from test_grocery_ingredients_154 import sources, stated

CATEGORIES = {
    ("Food & drink", "Drinks", "Coffee pods"),
    ("Food & drink", "Breakfast", "Granola"),
    ("Food & drink", "Food cupboard", "Baking"),
}


@pytest.fixture(scope="module")
def docs() -> list[dict]:
    kept = [r for r in ceiling_build().records if r["product_type"] in label_lists.LABELS]
    found = [d for d in grocery.documents(kept) if tuple(d["category_path"][:3]) in CATEGORIES]
    assert {tuple(d["category_path"][:3]) for d in found} == CATEGORIES
    return found


@pytest.fixture(scope="module")
def rows(docs: list[dict]) -> list[dict]:
    return grocery.flat(docs)


def test_every_product_type_filed_in_the_three_categories_is_labeled() -> None:
    filed = {
        r["product_type"]
        for r in ceiling_build().records
        if tuple(p.lower() for p in r["category_path"][:3])
        in {tuple(p.lower() for p in c) for c in CATEGORIES}
    }
    assert filed == set(label_lists.LABELS)


def test_no_product_or_sku_of_the_three_categories_lacks_its_ingredients(docs: list[dict]) -> None:
    bare = [d["product_id"] for d in docs if not d.get("ingredients")]
    bare += [v["sku"] for d in docs for v in d["variants"] if not v.get("ingredients")]
    assert bare == []


def test_an_allergen_source_is_listed_iff_the_allergen_is_contained(
    docs: list[dict], rows: list[dict]
) -> None:
    items = [*docs, *(v for d in docs for v in d["variants"]), *rows]
    assert {"Gluten", "Tree Nuts", "Milk", "Soy", "Peanuts"} <= {
        a for i in items for a in stated(i, "contains")
    }
    wrong = [
        (i.get("sku", i.get("product_id")), i["ingredients"])
        for i in items
        if sources(i["ingredients"]) != stated(i, "contains")
    ]
    assert wrong == []


def test_every_label_has_a_base_ingredient_and_a_nut_is_a_nut(rows: list[dict]) -> None:
    assert gi.unmapped({v for r in rows for v in r["facets"]["ingredients"]}) == []
    nutty = [r for r in rows if "tree nuts" in r["facets"].get("contains", ())]
    assert nutty
    assert [r["sku"] for r in nutty if "nuts" not in r["facets"]["ingredient_base"]] == []


def _record(product_type: str, **values: str) -> dict:
    attributes = [{"key": k, "name": k, "value": v} for k, v in values.items()]
    return {"product_id": "T-1", "product_type": product_type, "attributes": attributes,
            "skus": [{"sku": "T-1-A"}, {"sku": "T-1-B"}]}  # fmt: skip


def test_a_coffee_pod_lists_its_one_ingredient() -> None:
    made = label_lists.labeled(_record("Coffee Pods", origin="Kenyan"))
    assert made["ingredients"] == ["100% arabica coffee"]
    assert [s["ingredients"] for s in made["skus"]] == [["100% arabica coffee"]] * 2
    assert not any("contains" in s for s in made["skus"])


@pytest.mark.parametrize(
    ("grain", "flavor", "first", "holds"),
    [
        ("Oat", "Honey & Almond", "rolled oat", {"honey", "almond"}),
        ("Spelt", "Maple & Pecan", "spelt flake", {"maple syrup", "pecan"}),
        ("Buckwheat", "Tropical Fruit", "buckwheat flake", {"dried mango", "dried pineapple"}),
    ],
)
def test_a_granola_lists_its_own_grain_and_flavor(
    grain: str, flavor: str, first: str, holds: set[str]
) -> None:
    made = label_lists.labeled(_record("Granola", grain=grain, flavor=flavor))
    listed = [gi.facet_value(i) for i in made["ingredients"]]
    assert listed[0] == first
    assert holds <= set(listed)


def test_only_a_white_wheat_flour_is_fortified() -> None:
    listed = {k: label_lists.labeled(_record("Flour", flour_type=k))["ingredients"]
              for k in label_lists.FLOURS}  # fmt: skip
    assert {k for k, v in listed.items() if "niacin" in v} == {
        "Plain", "Pizza", "Strong Bread", "Self-Raising"}  # fmt: skip
    assert listed["Rye"] == ["rye flour"]


def test_a_value_with_no_row_stops_the_build() -> None:
    with pytest.raises(KeyError, match="Durian"):
        label_lists.labeled(_record("Granola", grain="Oat", flavor="Durian"))


def test_the_pass_leaves_a_list_that_is_there_and_never_edits_the_record_it_reads() -> None:
    grocery_made = _record("Granola", grain="Oat", flavor="Fruit & Nut") | {"ingredients": ["x"]}
    assert label_lists.labeled(grocery_made) is grocery_made
    bare = _record("Flour", flour_type="Rye")
    label_lists.labeled(bare)
    assert "ingredients" not in bare
    assert bare == _record("Flour", flour_type="Rye")


def test_a_build_that_stops_among_the_templates_is_labeled_too() -> None:
    """The templates' own SKUs fill a small build before any style is derived."""
    at = next(i for i, r in enumerate(scale.templates()) if r["product_type"] == "Granola")
    held = sum(r["sku_count"] for r in scale.templates()[: at + 1])
    made = scale.build(held).records[at]
    assert made["product_type"] == "Granola"
    assert made["ingredients"]
