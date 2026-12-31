"""Eggs, pastries, cream, prepared salads, burgers, bagels and flatbreads join the store (gen#1517).

The third group of the gaps between Open Food Facts and the store. These checks hold the group's
Done-when: each kind fills a results page in a leaf of its own, every SKU states its facts, its
pictures are shaded and show the food, and its text-match decoys are planted. The check against
Open Food Facts itself (``scripts/off_check.py``) is tested in ``test_lunch_gaps_1517.py``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import picture_fill_1129 as picture_fill  # noqa: E402

from retail_ceiling import ceiling_build  # noqa: E402
from synthetic_ecommerce_data.domains.retail import grocery, kit  # noqa: E402

#: A kind -> its path under Food & Drink, its shape, and the allergens every SKU of it contains.
KINDS = {
    "Eggs": (("Dairy & Alternatives", "Eggs"), "egg_carton", {"Egg"}),
    "Cream": (("Dairy & Alternatives", "Cream"), "cream_pot", {"Milk"}),
    "Pastries": (("Bakery", "Pastries"), "pastry_tray", {"Gluten"}),
    "Bagels": (("Bakery", "Bagels"), "bagel_bag", {"Gluten"}),
    "Flatbreads": (("Bakery", "Flatbreads"), "flatbread_pack", {"Gluten"}),
    "Prepared Salad": (("Chilled", "Prepared Salads"), "salad_bowl", set()),
    "Burgers": (("Chilled", "Burgers"), "burger_pack", set()),
}
#: 5 per 1,000 Open Food Facts products is 21 at most for these kinds, so each takes the floor.
COUNT = 24
#: Whole eggs carry no ingredients list, as fresh produce does not.
NO_LIST = {"Eggs"}


@pytest.fixture(scope="module")
def ceiling() -> list[dict]:
    return ceiling_build().records


def _family(kind: str):
    fam = next((f for f in grocery.FAMILIES if f.product_type == kind), None)
    assert fam is not None, f"no family sells {kind}"
    return fam


def _pictures(kind: str) -> dict[tuple[str, str], str]:
    fam = _family(kind)
    fill = kit.Fill("solid", "#888888")
    return {
        (f.name, pack): kit.render(
            fam.shape, fill, label=kind, params={"flavor": f.name, "pack_size": pack}
        )
        for f in fam.flavors
        for pack in fam.packs
    }


@pytest.mark.parametrize("kind", KINDS)
def test_each_kind_fills_its_leaf_at_the_designed_count(ceiling, kind):
    path, shape, _contains = KINDS[kind]
    mine = [r for r in ceiling if r["product_type"] == kind]
    assert len(mine) == COUNT
    assert {tuple(r["category_path"]) for r in mine} == {("Food & Drink", *path)}
    assert {r["drawing"]["shape"] for r in mine} == {shape}
    assert len({r["title"] for r in mine}) == COUNT


@pytest.mark.parametrize("kind", KINDS)
def test_every_sku_states_its_flavor_pack_and_allergens(ceiling, kind):
    skus = [s for r in ceiling if r["product_type"] == kind for s in r["skus"]]
    assert skus
    codes = {f.name: _family(kind).base + f.codes for f in _family(kind).flavors}
    for sku in skus:
        assert sku["flavor"] and sku["pack_size"]
        held = {name for code, name in grocery.ALLERGENS.items() if code in codes[sku["flavor"]]}
        assert set(sku.get("contains", ())) == held
        assert held >= KINDS[kind][2]
        assert bool(sku.get("ingredients")) == (kind not in NO_LIST)


@pytest.mark.parametrize("kind", KINDS)
def test_a_picture_is_shaded_and_changes_with_the_flavor_and_the_pack(kind):
    drawn = _pictures(kind)
    fam = _family(kind)
    assert len(drawn) == len(fam.flavors) * len(fam.packs)
    assert len(set(drawn.values())) == len(drawn)
    for svg in drawn.values():
        assert 'class="gloss"' in svg and 'class="shade"' in svg and 'class="ground"' in svg


@pytest.mark.parametrize("kind", KINDS)
def test_every_size_fills_half_of_its_picture(kind):
    """``test_fill_floor_1373.py`` measures one size of a kind; this measures each."""
    drawn = _pictures(kind)
    assert drawn, "a kind has flavors and packs"
    for (flavor, pack), svg in drawn.items():
        assert picture_fill.measure(svg, picture_fill.TURN_AREA).cover >= 0.5, (flavor, pack)


@pytest.mark.parametrize("kind", ["Eggs", "Pastries", "Bagels", "Flatbreads", "Burgers"])
def test_a_count_pack_shows_as_many_pieces_as_it_holds(kind):
    drawn = _pictures(kind)
    assert drawn, "a kind has flavors and packs"
    for (flavor, pack), svg in drawn.items():
        units = grocery.parse_pack(pack)["units_per_pack"]
        assert svg.count('class="item"') == units, (flavor, pack)


@pytest.mark.parametrize("kind", KINDS)
def test_every_flavor_names_what_its_picture_shows(kind):
    from synthetic_ecommerce_data.domains.retail import kit_bakery_chilled

    fam = _family(kind)
    assert {f.name for f in fam.flavors} == set(kit_bakery_chilled.LOOKS[fam.shape])


@pytest.mark.parametrize("skus", [grocery.TARGET, 50_000])
def test_a_kind_takes_no_budget_and_plants_its_decoys(skus):
    """A decoy's title holds a word of its query; its flavor, recipe and allergens do not."""
    fams = [_family(kind) for kind in KINDS]
    budget = grocery.budgets(skus)
    assert [budget[f.code] for f in fams] == [COUNT * len(f.packs) for f in fams]
    built = grocery.build(skus)
    for fam in fams:
        assert len(fam.decoys) >= 2, fam.product_type
        for query, name, flavor in fam.decoys:
            word = query.split(" ", 1)[0]
            hits = [
                r for r in built if r["product_type"] == fam.product_type and name in r["title"]
            ]
            assert len(hits) == 1, name
            assert word in hits[0]["title"].lower().split()
            for sku in hits[0]["skus"]:
                assert sku["flavor"] == flavor
                facts = (flavor, *(sku.get("ingredients") or ()), *sku.get("contains", ()))
                assert not [f for f in facts if word in f.lower()], name


@pytest.mark.parametrize("skus", [grocery.TARGET, 50_000])
def test_no_bakery_kind_carries_the_storage_sentence_found_in_open_food_facts(skus):
    """The store's stock cupboard sentence stands in the dump of 2026-12-30 (#1567)."""
    mine = [r for r in grocery.build(skus) if r["product_type"] in KINDS]
    assert len(mine) == COUNT * len(KINDS)
    assert not [r["title"] for r in mine if grocery.STORAGE_TEXT["ambient"] in r["description"]]


@pytest.mark.parametrize("skus", [grocery.TARGET, 50_000])
def test_no_kind_carries_the_words_the_check_found_in_open_food_facts(skus):
    """``scripts/off_check.py`` found a brand, two range words and a traces line."""
    mine = [r for r in grocery.build(skus) if r["product_type"] in KINDS]
    assert len(mine) == COUNT * len(KINDS)
    for r in mine:
        assert not [w for w in ("Crofter's", "Dairy Fresh", "Bakery Style") if w in r["title"]]
        assert "may contain: tree nuts, soy" not in r["description"].lower()
        assert "may contain tree nuts, soy" not in r["description"].lower()


def test_the_50k_tier_adds_its_bread_brand_to_the_bakery_kinds():
    kinds = {"Pastries", "Bagels", "Flatbreads"}
    brands = {r["brand"] for r in grocery.build(50_000) if r["product_type"] in kinds}
    assert "Dunnock Bakehouse" in brands
