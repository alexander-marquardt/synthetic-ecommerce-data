"""Crackers, tortilla chips, dried fruit, jerky, protein bars and protein powder (gen#1517).

The snack half of the last group of the gaps between Open Food Facts and the store. These checks
hold the group's Done-when: each kind fills a results page in a leaf of its own, every SKU states
its facts, its dietary marks agree with its ingredients, its pictures are shaded and show the food,
and its text-match decoys are planted. The check against Open Food Facts itself
(``scripts/off_check.py``) is tested in ``test_lunch_gaps_1517.py``.
"""

from __future__ import annotations

import importlib
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import picture_fill_1129 as picture_fill  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    grocery,
    image_release,
    kit,
    kit_snack_gaps,
    pack_copies,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Home  # noqa: E402

#: A kind, the name of its leaf -> its shape.
KINDS = {
    "Crackers": "cracker_box",
    "Tortilla Chips": "tortilla_bag",
    "Dried Fruit": "fruit_pouch",
    "Jerky": "jerky_pouch",
    "Protein Bars": "protein_bar",
    "Protein Powder": "protein_tub",
}
#: 5 per 1,000 Open Food Facts products is 19 at most for these kinds, so each takes the floor.
COUNT = 24
#: This module's own word lists, so a wrong mark cannot pass by agreeing with the generator.
MEAT = re.compile(r"\b(?:beef|turkey|pork|bacon|salmon|chicken|gelatine|collagen)\b")
DAIRY_EGG_HONEY = re.compile(
    r"\b(?:whey|milk|casein|cheese|cheddar|cream|butter|lactose|egg|honey|beeswax)\b"
)
GLUTEN = re.compile(r"\b(?:wheat|barley|rye|oats?|malt)\b")
NOT_DAIRY = re.compile(r"cocoa butter|coconut milk")


@pytest.fixture(scope="module")
def grocery_10k() -> list[dict]:
    """The grocery records alone, no shared catalogue: the changed-line mutants gate leaves a file
    that reads one out, and this file judges ``kit_snack_gaps.py`` and
    ``grocery_snack_gap_families.py``. ``test_snack_gaps_catalog_1517.py`` reads the catalogue."""
    return grocery.build(grocery.TARGET)


@pytest.fixture(scope="module", params=[grocery.TARGET, 50_000])
def built(request) -> list[dict]:
    """The six kinds' products in each of the two grocery builds."""
    mine = [r for r in grocery.build(request.param) if r["product_type"] in KINDS]
    assert len(mine) == COUNT * len(KINDS)
    return mine


def _family(kind: str):
    fam = next((f for f in grocery.FAMILIES if f.product_type == kind), None)
    assert fam is not None, f"no family sells {kind}"
    return fam


def _pictures(kind: str) -> dict[tuple[str, str], str]:
    fam = _family(kind)
    drawn = {
        (f.name, pack): kit.render(
            fam.shape,
            kit.Fill("solid", f.hex),
            label=f.name,
            params={"flavor": f.name, "pack_size": pack},
        )
        for f in fam.flavors
        for pack in fam.packs
    }
    assert len(drawn) == len(fam.flavors) * len(fam.packs) >= 24
    return drawn


@pytest.mark.parametrize("kind", KINDS)
def test_each_snack_fills_its_leaf_at_the_designed_count(grocery_10k, kind):
    mine = [r for r in grocery_10k if r["product_type"] == kind]
    assert len(mine) == COUNT
    aisle = "Sports Nutrition" if kind.startswith("Protein") else "Biscuits & Snacks"
    leaf = ("Food & Drink", aisle, kind)
    assert {tuple(r["category_path"]) for r in mine} == {leaf}
    assert {r["drawing"]["shape"] for r in mine} == {KINDS[kind]}
    assert len({r["title"] for r in mine}) == COUNT


@pytest.mark.parametrize("kind", KINDS)
def test_every_snack_sku_states_its_flavor_pack_allergens_and_ingredients(grocery_10k, kind):
    skus = [s for r in grocery_10k if r["product_type"] == kind for s in r["skus"]]
    assert len(skus) == COUNT * 3
    codes = {f.name: _family(kind).base + f.codes for f in _family(kind).flavors}
    for sku in skus:
        assert sku["flavor"] and sku["pack_size"] and len(sku["ingredients"]) >= 5
        held = {name for code, name in grocery.ALLERGENS.items() if code in codes[sku["flavor"]]}
        assert set(sku.get("contains", ())) == held


def test_the_dietary_marks_agree_with_the_ingredients(built):
    """Jerky is never vegetarian, whey, egg and honey never vegan, a gluten grain never gluten
    free (#1660 is sweets marked Vegetarian that list gelatine)."""
    seen = set()
    assert all(rec["skus"] for rec in built)
    for rec in built:
        for sku in rec["skus"]:
            text = NOT_DAIRY.sub(" ", " ".join(sku["ingredients"]).lower())
            marks = set(sku.get("dietary", ()))
            meat, animal = bool(MEAT.search(text)), bool(DAIRY_EGG_HONEY.search(text))
            assert ("Vegetarian" in marks) == (not meat), rec["title"]
            assert ("Vegan" in marks) == (not meat and not animal), rec["title"]
            assert not ("Gluten Free" in marks and GLUTEN.search(text)), rec["title"]
            assert meat == (rec["product_type"] == "Jerky"), rec["title"]
            if re.search(r"\b(?:Vegan|Gluten Free)\b", rec["title"]):
                word = "Vegan" if "Vegan" in rec["title"] else "Gluten Free"
                assert word in marks, rec["title"]
                seen.add(word)
    assert seen == {"Vegan", "Gluten Free"}


def test_the_pack_label_keeps_the_whole_flavor(built):
    """The word that makes a product different stays on its pack (#1659)."""
    for rec in built:
        assert rec["drawing"]["label"] == rec["skus"][0]["flavor"], rec["title"]
        assert rec["drawing"]["label"] in rec["title"]


@pytest.mark.parametrize("kind", KINDS)
def test_a_snack_picture_is_shaded_and_changes_with_the_flavor_and_the_pack(kind):
    drawn = _pictures(kind)
    assert len(set(drawn.values())) == len(drawn)
    for svg in drawn.values():
        assert 'class="gloss"' in svg and 'class="shade"' in svg and 'class="ground"' in svg


@pytest.mark.parametrize("kind", KINDS)
def test_a_snack_picture_shows_its_own_flavors_food(kind, monkeypatch):
    """The label and the layout of a heap differ by flavor too, so a picture that differs does not
    prove its food does: giving one flavor another's look must change its picture."""
    fam = _family(kind)
    looks = kit_snack_gaps.LOOKS[fam.shape]
    before = _pictures(kind)
    assert len(looks) == len(fam.flavors) == 8
    for flavor, other in zip(list(looks), [*list(looks)[1:], next(iter(looks))], strict=True):
        with monkeypatch.context() as patch:
            patch.setitem(looks, flavor, looks[other])
            params = {"flavor": flavor, "pack_size": fam.packs[0]}
            fill = kit.Fill("solid", next(f.hex for f in fam.flavors if f.name == flavor))
            swapped = kit.render(fam.shape, fill, label=flavor, params=params)
        assert swapped != before[flavor, fam.packs[0]], flavor


@pytest.mark.parametrize("kind", KINDS)
def test_every_snack_size_fills_half_of_its_picture(kind):
    """``test_fill_floor_1373.py`` measures one size of a kind; this measures each."""
    for (flavor, pack), svg in _pictures(kind).items():
        got = picture_fill.measure(svg, picture_fill.TURN_AREA)
        assert got.cover >= 0.5 and got.highlight and got.shadow, (flavor, pack, got)


def test_a_box_of_bars_shows_as_many_bars_as_it_holds():
    for (flavor, pack), svg in _pictures("Protein Bars").items():
        units = grocery.parse_pack(pack)["units_per_pack"]
        assert svg.count('class="item"') == units, (flavor, pack)


def test_the_served_picture_of_a_pack_of_bars_repeats_no_bar(built):
    """The shape draws its own count, so the store's pack copies leave it alone: a pack of four
    was served as three piles, twelve bars."""
    recs = [r for r in built if r["product_type"] == "Protein Bars"]
    assert len(recs) == COUNT and all(rec["skus"] for rec in recs)
    for rec in recs:
        for sku in rec["skus"]:
            assert pack_copies.copies(rec, sku) == 1, (rec["title"], sku["pack_size"])
    served = image_release.render(recs[0], recs[0]["skus"][1], styled=False)
    assert served.count(b'class="item"') == 4 and b"<use" not in served


@pytest.mark.parametrize("kind", KINDS)
def test_a_snack_pack_prints_every_word_of_its_flavor_and_its_size(kind):
    for (flavor, pack), svg in _pictures(kind).items():
        printed = " ".join(re.findall(r"<text[^>]*>([^<]*)</text>", svg)).replace("&amp;", "&")
        assert flavor in printed, (flavor, pack)
        assert pack in printed or pack == "4 x 60g", (flavor, pack)


def test_a_label_breaks_where_it_prints_largest_and_never_after_an_ampersand():
    lines_of = kit_snack_gaps.lines_of
    assert lines_of("Jerky", 200, 60)[0] == ["Jerky"]
    assert lines_of("Sea Salt Crackers", 200, 60)[0] == ["Sea Salt", "Crackers"]
    tall = lines_of("White Chocolate & Raspberry Protein Bars", 120, 120)[0]
    assert tall == ["White Chocolate", "& Raspberry", "Protein Bars"]
    rows, size = lines_of("Sweet & Spicy", 60, 200)
    assert rows == ["Sweet", "& Spicy"]
    assert size == pytest.approx(60 / (0.66 * 7))
    assert lines_of("Jerky", 400, 33)[1] == pytest.approx(30)


@pytest.mark.parametrize("kind", KINDS)
def test_every_snack_flavor_names_what_its_picture_shows(kind):
    fam = _family(kind)
    assert {f.name for f in fam.flavors} == set(kit_snack_gaps.LOOKS[fam.shape])


@pytest.mark.parametrize("skus", [grocery.TARGET, 50_000])
def test_a_snack_kind_takes_no_budget_from_another_family(skus, monkeypatch):
    fams = [_family(kind) for kind in KINDS]
    budget = grocery.budgets(skus)
    assert len(fams) == 6 and all(f.depth for f in fams)  # built last, from a stream of their own
    assert [budget[f.code] for f in fams] == [COUNT * len(f.packs) for f in fams]
    codes = {f.code for f in fams}
    monkeypatch.setattr(
        grocery, "FAMILIES", tuple(f for f in grocery.FAMILIES if f.code not in codes)
    )
    without = grocery.budgets(skus)
    assert without == {code: n for code, n in budget.items() if code not in codes}


def test_each_snack_plants_its_text_match_decoys(built):
    """A decoy's title holds a word of its query; its flavor, recipe and allergens do not."""
    for kind in KINDS:
        fam = _family(kind)
        assert len(fam.decoys) >= 2, kind
        for query, name, flavor in fam.decoys:
            word = query.split(" ", 1)[0]
            hits = [r for r in built if r["product_type"] == kind and name in r["title"]]
            assert len(hits) == 1, name
            assert word in hits[0]["title"].lower().split()
            for sku in hits[0]["skus"]:
                assert sku["flavor"] == flavor
                facts = (flavor, *sku["ingredients"], *sku.get("contains", ()))
                assert not [f for f in facts if word in f.lower()], name


def test_no_snack_carries_a_brand_or_a_sentence_found_in_open_food_facts(built):
    """Earlier runs of ``scripts/off_check.py`` found this brand (#1598) and sentence (#1567)."""
    for rec in built:
        assert "Crofter's" not in rec["title"] and rec["brand"] != "Crofter's Bakehouse"
        assert grocery.STORAGE_TEXT["ambient"] not in rec["description"]


def test_the_50k_tier_adds_its_snack_brand_to_the_six_kinds():
    brands = {r["brand"] for r in grocery.build(50_000) if r["product_type"] in KINDS}
    assert "Thistlemoor Snacks" in brands


@pytest.mark.parametrize("kind", KINDS)
def test_half_a_snacks_products_are_drawn_with_no_trace_line(kind):
    weights = {codes: weight for weight, codes in _family(kind).may}
    assert weights[""] * 2 == sum(weights.values())
    assert weights == {"": 3, "S": 2, "T": 1}  # soy twice as often as nuts


@pytest.mark.parametrize("kind", KINDS)
def test_a_snacks_rows_are_the_grocery_builds_and_no_style_is_derived_from_them(kind):
    name = kind.lower().replace(" ", "_")
    spec = importlib.import_module(
        f"synthetic_ecommerce_data.domains.retail.type_specs.{name}"
    ).SPEC
    assert spec.product_type == kind and spec.rows == ()
    assert spec.homes == (Home("grocery", False),)
