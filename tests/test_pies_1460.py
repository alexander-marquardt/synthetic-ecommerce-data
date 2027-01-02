"""Pies join the Bakery beside Cakes, apple pies among them (gen#1460).

``apple pie`` names two categories, Apples and Pies; the last of the two words names the product.
These checks hold the issue's Done-when on the generator's side: a Pies leaf with apple pies in it,
sweet and savoury pies so ``pie`` alone is a real category, and no other family moved.
"""

from __future__ import annotations

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import grocery, kit

PIES = ("Food & Drink", "Bakery", "Pies")
APPLES = ("Food & Drink", "Fruit & Vegetables", "Fresh Fruit", "Apples & Pears", "Apples")
#: The pie families' codes -> the product count each states (``Family.styles``).
COUNTS = {"PIE": 28, "SVP": 24}


@pytest.fixture(scope="module")
def ceiling() -> list[dict]:
    return ceiling_build().records


def _pies(records: list[dict]) -> list[dict]:
    return [r for r in records if r["product_type"] == "Pie"]


def test_pies_fill_their_own_bakery_leaf_at_the_stated_count(ceiling):
    pies = _pies(ceiling)
    assert len(pies) == sum(COUNTS.values())
    assert {tuple(r["category_path"]) for r in pies} == {PIES}
    assert {r["drawing"]["shape"] for r in pies} == {"pie"}


def test_apple_pies_are_pies_and_hold_apples(ceiling):
    """Every product titled an apple pie sits in Pies and lists apples; no Apple is a pie."""
    apple_pies = [r for r in ceiling if "apple pie" in r["title"].lower()]
    assert len(apple_pies) >= 6
    for rec in apple_pies:
        assert tuple(rec["category_path"]) == PIES, rec["title"]
        for sku in rec["skus"]:
            assert any("apple" in item.lower() for item in sku["ingredients"]), rec["title"]
    apples = [r for r in ceiling if tuple(r["category_path"]) == APPLES]
    assert apples
    assert not [r for r in apples if "pie" in r["title"].lower()]


def test_pie_alone_names_sweet_and_savoury_pies(ceiling):
    flavors = {sku["flavor"] for r in _pies(ceiling) for sku in r["skus"]}
    assert flavors, "the pies must exist, or no flavor is checked"
    for wanted in ("Cherry Pie", "Mince Pie", "Steak Pie", "Chicken & Mushroom Pie"):
        assert wanted in flavors
    storage = {a["value"] for r in _pies(ceiling) for a in r["attributes"] if a["key"] == "storage"}
    assert storage == {"ambient", "chilled"}


def test_every_pie_flavor_is_on_the_shelf(ceiling):
    """The flavors are dealt in turn, so no flavor depends on the families built before the pies."""
    held = {sku["flavor"] for r in _pies(ceiling) for sku in r["skus"]}
    stated = {f.name for fam in grocery.FAMILIES if fam.code in COUNTS for f in fam.flavors}
    assert stated
    assert held == stated


def test_every_pie_sku_states_its_flavor_pack_and_ingredients(ceiling):
    skus = [s for r in _pies(ceiling) for s in r["skus"]]
    assert skus
    for sku in skus:
        assert sku["flavor"] and sku["pack_size"]
        assert sku.get("net_weight_g") or sku.get("units_per_pack", 1) > 1, sku["sku"]
        assert 5 <= len(sku["ingredients"]) <= 20


def test_the_pies_take_no_budget_from_another_family(monkeypatch):
    """The pies state their count: every other family's budget is what it is without them."""
    for skus in (grocery.TARGET, 50_000):
        with_pies = grocery.budgets(skus)
        assert set(COUNTS) <= set(with_pies), "the pie families must exist, or nothing is checked"
        assert [with_pies[code] for code in COUNTS] == [
            n * len(next(f for f in grocery.FAMILIES if f.code == code).packs)
            for code, n in COUNTS.items()
        ]
        with monkeypatch.context() as m:
            others = tuple(f for f in grocery.FAMILIES if f.code not in COUNTS)
            m.setattr(grocery, "FAMILIES", others)
            without = grocery.budgets(skus)
        assert without
        assert {code: with_pies[code] for code in without} == without


def test_a_pie_shows_its_filling_in_the_record_fill():
    """The pie is drawn as a pie, its filling in the record's fill: two fills draw two pictures."""
    assert "pie" in kit.shapes()
    apple = kit.render("pie", kit.Fill("solid", "#7ab648"), label="Pie")
    steak = kit.render("pie", kit.Fill("solid", "#7a3a2a"), label="Pie")
    assert apple != steak
    assert 'fill="#7ab648"' in apple and 'class="filling"' in apple


def test_no_pie_title_holds_a_cake_word():
    """A pie takes its own title words: none that only reads true of a cake, sweet or savoury."""
    titles = [r["title"] for r in _pies(grocery.build())]
    assert len(titles) == sum(COUNTS.values())
    cake_words = ("Light & Fluffy", "Extra Moist", "Celebration", "Layered", "Tray Baked")
    assert not [t for t in titles if any(word in t for word in cake_words)]
