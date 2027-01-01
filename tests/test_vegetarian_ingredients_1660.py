"""A food marked Vegetarian or Vegan lists nothing from a slaughtered animal (gen#1660).

Honey and beeswax come from a living animal: a food with one is vegetarian and not vegan.
Gelatine, meat and fish are neither. The rule is read over every food template, and over the
rows themselves, so a flavor that no build draws yet is held to it too.
"""

from __future__ import annotations

import re
from collections.abc import Iterator

import pytest

from synthetic_ecommerce_data.domains.retail import (
    grocery_ingredients,
    grocery_rows,
    label_lists,
    scale,
)

#: The words of an ingredient from a slaughtered animal. A plant or a microbe makes the rennet
#: and the suet whose label says "vegetable".
SLAUGHTERED = re.compile(
    r"\b(?:gelatine?|beef|pork|bacon|ham|pepperoni|chicken|turkey|lamb|duck|goose|veal|venison"
    r"|cod|haddock|mackerel|salmon|sardines?|(?:yellowfin |skipjack )?tuna|anchov(?:y|ies)"
    r"|prawns?|squid|lard|tallow|(?:fish|beef|chicken) stock|isinglass"
    r"|(?<!vegetable )suet|(?<!vegetable )rennet)\b",
    re.IGNORECASE,
)
#: The ingredients of a living animal that a vegetarian eats and a vegan does not.
LIVING = re.compile(r"\b(?:honey|honeycomb|beeswax)\b", re.IGNORECASE)


@pytest.fixture(scope="module")
def foods() -> list[dict]:
    """Every food template with its ingredient list, as the last pass of a build writes it."""
    found = [r for r in scale.templates() if r["category_path"][0] == "Food & Drink"]
    return [label_lists.labeled(r) for r in found]


def _marked(foods: list[dict]) -> Iterator[tuple[dict, set[str], list[str]]]:
    """(product, its dietary marks, its ingredients) for each SKU and for the product itself."""
    for r in foods:
        own = {str(e["value"]) for e in r["attributes"] if e["key"] == "dietary"}
        yield r, own, r.get("ingredients") or []
        for sku in r["skus"]:
            yield r, set(sku.get("dietary") or own), sku.get("ingredients") or []


def test_no_vegetarian_or_vegan_food_lists_a_slaughtered_animal(foods: list[dict]) -> None:
    listed = [(r, m, i) for r, m, i in _marked(foods) if i and m & {"Vegetarian", "Vegan"}]
    assert listed
    wrong = {
        (r["product_id"], item) for r, _, items in listed for item in items
        if SLAUGHTERED.search(item)
    }  # fmt: skip
    assert sorted(wrong) == []


def test_a_row_is_flagged_as_meat_or_fish_exactly_when_its_list_names_one() -> None:
    """Both ways, so the words above cannot miss a meat the rows sell."""
    foods = [fam for fam in grocery_rows.FAMILIES if fam.food]
    rows = [(fam.code, flavor) for fam in foods for flavor in fam.flavors]
    assert any("x" in flavor.codes for _, flavor in rows)
    wrong = []
    for code, flavor in rows:
        items = grocery_ingredients.ingredients(code, flavor.name, "any") or []
        if items and ("x" in flavor.codes) != any(SLAUGHTERED.search(i) for i in items):
            wrong.append((code, flavor.name))
    assert wrong == []


def test_a_food_with_honey_or_beeswax_stays_vegetarian_and_is_not_vegan(foods: list[dict]) -> None:
    kept = [
        (r, marks) for r, marks, items in _marked(foods)
        if marks and any(LIVING.search(i) for i in items)
        and not any(SLAUGHTERED.search(i) for i in items)
    ]  # fmt: skip
    assert kept
    assert {r["product_id"] for r, marks in kept if "Vegetarian" not in marks} == set()
    assert {r["product_id"] for r, marks in kept if "Vegan" in marks} == set()
