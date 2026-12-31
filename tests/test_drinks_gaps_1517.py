"""Bottled water, iced tea, energy drinks, kombucha and flavored milk join Drinks (gen#1517).

The second group of the gaps between Open Food Facts and the store. These checks hold the group's
Done-when: each kind fills a results page in a leaf of its own, every SKU states its facts, its
pictures are shaded and show the drink, and its text-match decoys are planted. The check against
Open Food Facts itself (``scripts/off_check.py``) is tested in ``test_lunch_gaps_1517.py``.
"""

from __future__ import annotations

import re

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import grocery, kit

#: A kind -> its path under Drinks, its shape and the count its design gives it (5 per 1,000 OFF
#: products, 24 at least).
KINDS = {
    "Bottled Water": (("Water",), "still_water", 41),
    "Iced Tea": (("Tea", "Iced Tea"), "iced_tea", 24),
    "Energy Drink": (("Energy Drinks",), "slim_can", 24),
    "Kombucha": (("Kombucha",), "kombucha", 24),
    "Flavored Milk": (("Flavored Milk",), "flavored_milk", 24),
}


@pytest.fixture(scope="module")
def ceiling() -> list[dict]:
    return ceiling_build().records


@pytest.mark.parametrize("kind", KINDS)
def test_each_drink_fills_its_leaf_at_the_designed_count(ceiling, kind):
    path, shape, count = KINDS[kind]
    mine = [r for r in ceiling if r["product_type"] == kind]
    assert len(mine) == count
    assert {tuple(r["category_path"]) for r in mine} == {("Food & Drink", "Drinks", *path)}
    assert {r["drawing"]["shape"] for r in mine} == {shape}
    assert len({r["title"] for r in mine}) == count


@pytest.mark.parametrize("kind", KINDS)
def test_every_drink_sku_states_its_flavor_pack_and_ingredients(ceiling, kind):
    skus = [s for r in ceiling if r["product_type"] == kind for s in r["skus"]]
    assert skus
    for sku in skus:
        assert sku["flavor"] and sku["pack_size"] and sku["net_volume_ml"]
        assert "water" in sku["ingredients"][0] or "milk" in sku["ingredients"][0]
        assert ("Milk" in sku.get("contains", ())) == (kind == "Flavored Milk")


@pytest.mark.parametrize("kind", KINDS)
def test_a_drink_picture_is_shaded_and_changes_with_the_flavor_and_the_pack(kind):
    shape = KINDS[kind][1]
    assert shape in kit.shapes()
    fam = next(f for f in grocery.FAMILIES if f.product_type == kind)
    fill = kit.Fill("solid", "#888888")
    drawn = {
        (f.name, pack): kit.render(
            shape, fill, label=kind, params={"flavor": f.name, "pack_size": pack}
        )
        for f in fam.flavors
        for pack in fam.packs
    }
    assert len(drawn) == len(fam.flavors) * len(fam.packs)
    assert len(set(drawn.values())) == len(drawn)
    for svg in drawn.values():
        assert 'class="gloss"' in svg and 'class="shade"' in svg and 'class="ground"' in svg


@pytest.mark.parametrize("skus", [grocery.TARGET, 50_000])
def test_a_drink_kind_takes_no_budget_and_plants_its_decoys(skus):
    """A decoy's title holds a word of its query; its flavor, recipe and allergens do not."""
    fams = [f for f in grocery.FAMILIES if f.product_type in KINDS]
    assert len(fams) == len(KINDS)
    budget = grocery.budgets(skus)
    assert [budget[f.code] for f in fams] == [KINDS[f.product_type][2] * 3 for f in fams]
    built = grocery.build(skus)
    for fam in fams:
        assert len(fam.decoys) >= 2, fam.product_type
        for query, name, flavor in fam.decoys:
            word, noun = query.split(" ", 1)
            assert set(noun.split()) <= set(fam.product_type.lower().split())
            hits = [
                r for r in built if r["product_type"] == fam.product_type and name in r["title"]
            ]
            assert len(hits) == 1, name
            assert word in hits[0]["title"].lower().split()
            assert hits[0]["title"].startswith(f"{hits[0]['brand']} {name} ")
            for sku in hits[0]["skus"]:
                assert sku["flavor"] == flavor
                facts = (flavor, *sku["ingredients"], *sku.get("contains", ()))
                assert not [f for f in facts if word in f.lower()], name


@pytest.mark.parametrize("kind", KINDS)
def test_the_drink_shown_is_the_flavors_own_color(kind):
    fam = next((f for f in grocery.FAMILIES if f.product_type == kind), None)
    assert fam is not None, f"no family sells {kind}"
    from synthetic_ecommerce_data.domains.retail import kit_cold_drinks

    assert {f.name for f in fam.flavors} == set(kit_cold_drinks.DRINKS[fam.shape])
    for flavor in fam.flavors:
        svg = kit.render(
            fam.shape, kit.Fill("solid", "#888888"), label=kind, params={"flavor": flavor.name}
        )
        liquid = kit_cold_drinks.DRINKS[fam.shape][flavor.name][0]
        assert 'class="drink"' in svg and f'fill="{liquid}"' in svg, flavor.name


@pytest.mark.parametrize("skus", [grocery.TARGET, 50_000])
def test_no_drink_carries_a_brand_or_a_sentence_found_in_open_food_facts(skus):
    """What ``scripts/off_check.py`` found on the dump of 2026-12-30: a real brand, "Vine &
    Valley", and the store's stock storage sentence."""
    mine = [r for r in grocery.build(skus) if r["product_type"] in KINDS]
    assert len(mine) == sum(count for _leaf, _shape, count in KINDS.values())
    assert "Vine & Valley" not in {r["brand"] for r in mine}
    assert not [r["title"] for r in mine if grocery.STORAGE_TEXT["ambient"] in r["description"]]


@pytest.mark.parametrize("kind", KINDS)
def test_a_drinks_shade_stays_inside_its_container(kind):
    from synthetic_ecommerce_data.domains.retail import kit_cold_drinks as cold

    pack = cold.PACKS[KINDS[kind][1]]
    svg = cold._wall_shade(pack, 0.0, 0.0, 100.0, pack.outline[1][0])
    points = [tuple(map(float, p.split(","))) for p in re.findall(r"-?[\d.]+,-?[\d.]+", svg)]
    assert len(points) == 50
    for x, y in points:
        assert x <= 100 * cold._half_at(pack, y / cold.BASE) + 0.5, (x, y)
