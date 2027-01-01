"""Every food a real pack lists ingredients for states them (gen#1518, slices 1 and 2).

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

#: The issue's first table: a real pack lists ingredients.
LISTED = {
    ("Drinks", "Coffee pods"), ("Breakfast", "Granola"), ("Food cupboard", "Baking"),
    ("Food cupboard", "Pasta"), ("Drinks", "Tea"), ("Bakery", "Cakes"), ("Drinks", "Coffee"),
    ("Biscuits & snacks", "Crisps"), ("Food cupboard", "Jam"), ("Food cupboard", "Chutney"),
    ("Frozen food", "Chips & potatoes"), ("Chocolate & sweets", "Sweets"),
    ("Meat & fish", "Meat free"), ("Drinks", "Soft drinks"), ("Beer, wine & spirits", "Beer"),
    ("Chocolate & sweets", "Chocolate"), ("Food cupboard", "Sauces & condiments"),
    ("Drinks", "Juice"), ("Food cupboard", "Vinegar"), ("Food cupboard", "Sugar"),
    ("Hampers & gifts", "Hampers"), ("Hampers & gifts", "Letterbox gifts"),
    ("Biscuits & snacks", "Biscuits"), ("Food cupboard", "Tinned"),
    ("Biscuits & snacks", "Nuts & popcorn"), ("Breakfast", "Porridge & oats"),
    ("Bakery", "Bread"), ("Food cupboard", "Honey"), ("Frozen", "Battered fish"),
    ("Drinks", "Hot chocolate"), ("Food cupboard", "Herbs & spices"), ("Bakery", "Doughnuts"),
    ("Bakery", "Panettone"), ("Biscuits & snacks", "Cookies"), ("Desserts", "Christmas puddings"),
}  # fmt: skip
#: Its second table: fresh produce, a single oil, and drinks over 1.2% alcohol carry no list. Nor do
#: whole eggs (gen#1517), a food of one ingredient.
UNLISTED = {
    ("Fruit & vegetables", "Fresh fruit"), ("Fruit & vegetables", "Fresh vegetables"),
    ("Fruit & vegetables", "Potatoes"), ("Food cupboard", "Olive oil"),
    ("Beer, wine & spirits", "Wine"), ("Beer, wine & spirits", "Spirits"),
    ("Beer, wine & spirits", "Cider"), ("Beer, wine & spirits", "Perry"),
    ("Beer, wine & spirits", "Mead"), ("Dairy & alternatives", "Eggs"),
}  # fmt: skip


@pytest.fixture(scope="module")
def food() -> list[dict]:
    """The nested documents of every Food & drink style."""
    kept = [r for r in ceiling_build().records if r["category_path"][0] == "Food & Drink"]
    return grocery.documents(kept)


@pytest.fixture(scope="module")
def docs(food: list[dict]) -> list[dict]:
    """The styles whose SKUs state a list: a template that states its own on the product only
    (an authored "Rich Fruit Cake") names no allergen, and is not this pass's."""
    return [d for d in food if all(v.get("ingredients") for v in d["variants"])]


@pytest.fixture(scope="module")
def rows(docs: list[dict]) -> list[dict]:
    return grocery.flat(docs)


def test_every_row_of_a_category_a_pack_labels_states_its_ingredients(food: list[dict]) -> None:
    found = grocery.flat([d for d in food if tuple(d["category_path"][1:3]) in LISTED])
    assert {tuple(r["category_path"][1:3]) for r in found} == LISTED
    assert [(r["sku"], r["title"]) for r in found if not r.get("ingredients")] == []


def test_a_category_a_pack_does_not_label_states_none(food: list[dict]) -> None:
    found = [d for d in food if tuple(d["category_path"][1:3]) in UNLISTED]
    assert {tuple(d["category_path"][1:3]) for d in found} == UNLISTED
    assert [r["sku"] for r in grocery.flat(found) if r.get("ingredients")] == []


def test_every_food_category_is_in_one_table_or_has_a_full_list(food: list[dict]) -> None:
    """A category neither table names is one whose rows all state a list."""
    other = [d for d in food if tuple(d["category_path"][1:3]) not in LISTED | UNLISTED]
    assert other
    assert [r["sku"] for r in grocery.flat(other) if not r.get("ingredients")] == []


def test_an_allergen_source_is_listed_iff_the_allergen_is_contained(
    docs: list[dict], rows: list[dict]
) -> None:
    """On a SKU and its row; a product of two flavors lists only what they share."""
    items = [*(v for d in docs for v in d["variants"]), *rows]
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


def _record(product_type: str, title: str = "", description: str = "", **values: str) -> dict:
    attributes = [{"key": k, "name": k, "value": v} for k, v in values.items()]
    return {"product_id": "T-1", "product_type": product_type, "title": title,
            "description": description, "attributes": attributes,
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


def _listed(product_type: str, title: str = "", description: str = "", **values: str) -> list[str]:
    made = label_lists.labeled(_record(product_type, title, description, **values))
    return [gi.facet_value(i) for i in made.get("ingredients", [])]


def test_each_sku_of_a_two_flavor_style_lists_its_own_flavor() -> None:
    rec = _record("Chutney", "Chutney", flavor="Caramelised Onion")
    rec["attributes"].append({"key": "flavor", "name": "flavor", "value": "Apple and Ale"})
    rec["skus"][0]["flavor"] = "Caramelised Onion"
    rec["skus"][1]["flavor"] = "Apple and Ale"
    made = label_lists.labeled(rec)
    onion, ale = ([gi.facet_value(i) for i in s.get("ingredients", [])] for s in made["skus"])
    assert (onion[:1], ale[:1]) == (["onion"], ["apple"])
    assert "contains" not in made["skus"][0]
    assert made["skus"][1]["contains"] == ["Gluten"]
    assert made["ingredients"] == ["sugar", "salt"]
    assert {e["value"] for e in made["attributes"] if e["key"] == "contains"} == {"Gluten"}


def test_two_flavors_with_nothing_in_common_state_no_shared_list() -> None:
    rec = _record("Tea", "Tea", blend="Rooibos")
    rec["skus"][0]["blend"] = "Rooibos"
    rec["skus"][1]["blend"] = "Peppermint"
    made = label_lists.labeled(rec)
    assert [s.get("ingredients") for s in made["skus"]] == [["rooibos"], ["peppermint leaves"]]
    assert "ingredients" not in made


@pytest.mark.parametrize(
    ("title", "caffeine", "listed"),
    [
        ("Ethiopian Coffee Beans, 1kg", {}, "100% arabica coffee"),
        ("Guatemalan Instant Coffee Jar", {}, "freeze-dried arabica coffee"),
        ("Decaf Instant Coffee", {"caffeine": "Decaffeinated"}, "decaffeinated arabica coffee"),
    ],
)
def test_a_coffee_lists_what_its_title_says(title: str, caffeine: dict, listed: str) -> None:
    assert _listed("Coffee", title, origin="Kenyan", **caffeine) == [listed]


def test_a_cake_lists_the_sponge_its_description_names() -> None:
    assert "cocoa powder" in _listed("Cake", "A Cake", "A chocolate sponge cake with icing.")
    assert "cocoa powder" not in _listed("Cake", "A Cake", "A vanilla sponge birthday cake.")
    assert "ground almond" in _listed("Cake", "A Cake", "A rich fruit cake under marzipan.")


def test_a_one_off_with_no_row_stops_the_build() -> None:
    with pytest.raises(KeyError, match="Durian Cake"):
        label_lists.labeled(_record("Cake", "Durian Cake", "A durian cake."))
