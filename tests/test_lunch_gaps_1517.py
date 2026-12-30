"""Soups, dips and sandwiches join Food & Drink, and the check against Open Food Facts (gen#1517).

The three were the largest gaps between Open Food Facts and the store. These checks hold the
group's Done-when: each kind fills a results page in a leaf of its own, its pictures are shaded and
show the food, and ``scripts/off_check.py`` finds a real brand or a copied sentence.
"""

from __future__ import annotations

import csv
import gzip
import sys
from pathlib import Path

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import grocery, kit

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))

#: A kind -> its leaf, its shape and the count its design gives it (5 per 1,000 OFF products).
KINDS = {
    "Soup": ("Soups", "soup_pot", 45),
    "Dip": ("Dips", "dip_tub", 44),
    "Sandwich": ("Sandwiches", "sandwich_pack", 42),
}


@pytest.fixture(scope="module")
def ceiling() -> list[dict]:
    return ceiling_build().records


@pytest.mark.parametrize("kind", KINDS)
def test_each_kind_fills_its_leaf_at_the_designed_count(ceiling, kind):
    leaf, shape, count = KINDS[kind]
    mine = [r for r in ceiling if r["product_type"] == kind]
    assert len(mine) == count
    assert {tuple(r["category_path"]) for r in mine} == {("Food & Drink", "Chilled", leaf)}
    assert {r["drawing"]["shape"] for r in mine} == {shape}


@pytest.mark.parametrize("kind", KINDS)
def test_every_sku_states_its_flavor_pack_and_ingredients(ceiling, kind):
    skus = [s for r in ceiling if r["product_type"] == kind for s in r["skus"]]
    assert skus
    for sku in skus:
        assert sku["flavor"] and sku["pack_size"] and sku["net_weight_g"]
        assert 5 <= len(sku["ingredients"]) <= 20


@pytest.mark.parametrize("kind", KINDS)
def test_a_picture_is_shaded_and_changes_with_the_flavor_and_the_pack(kind):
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


def test_a_stated_count_takes_no_budget_from_another_family():
    fams = [f for f in grocery.FAMILIES if f.product_type in KINDS]
    assert len(fams) == len(KINDS)
    for skus in (grocery.TARGET, 50_000):
        budget = grocery.budgets(skus)
        assert [budget[f.code] for f in fams] == [KINDS[f.product_type][2] * 2 for f in fams]
        rest = sum(
            f.weight
            for f in grocery.FAMILIES
            if (skus > grocery.TARGET or not f.depth) and not f.models and f not in fams
        )
        ready = next(f for f in grocery.FAMILIES if f.code == "RDY")
        assert budget["RDY"] == round(skus * ready.weight / rest)


@pytest.mark.parametrize("skus", [grocery.TARGET, 50_000])
def test_each_kind_plants_its_text_match_decoys(skus):
    """A decoy's title holds a word of its query; its flavor, recipe and allergens do not."""
    built = grocery.build(skus)
    fams = [f for f in grocery.FAMILIES if f.product_type in KINDS]
    assert fams, "the lunch families must exist, or no decoy is checked"
    for fam in fams:
        assert len(fam.decoys) >= 2, fam.product_type
        for query, name, flavor in fam.decoys:
            word, noun = query.split()
            assert noun == fam.product_type.lower()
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


def _dump(path: Path) -> Path:
    fields = ("product_name", "generic_name", "brands", "ingredients_text")
    rows = (
        ("Zorbly Bites", "A crunchy corn snack with a hint of lime.", "Zorbly,Quenlo Foods", ""),
        ("Plain Rice", "Long rice", "Rice", "rice, water"),
    )
    with gzip.open(path, "wt", encoding="utf-8", newline="") as out:
        csv.writer(out, delimiter="\t").writerows((fields, *rows))
    return path


@pytest.mark.parametrize(
    ("record", "found"),
    [
        ({"title": "Finest Pea Soup", "brand": "Pantry Mill", "description": "Made fresh."}, []),
        ({"title": "Quenlo Foods Pea Soup", "brand": "Pantry Mill", "description": ""}, ["title"]),
        ({"title": "Pea Soup", "brand": "Zorbly", "description": ""}, ["brand"]),
        ({"title": "Pea Soup", "brand": "Pantry Mill",
          "description": "Good. A crunchy corn snack with a hint of lime."}, ["description"]),
        ({"title": "Rice Soup", "brand": "Pantry Mill", "description": "Long rice"}, []),
    ],
)  # fmt: skip
def test_the_off_check_finds_a_real_brand_and_a_copied_sentence(tmp_path, record, found):
    import off_check

    hits = off_check.findings([record], _dump(tmp_path / "off.csv.gz"))
    assert [where for where, _, _ in hits] == found


def test_the_brand_check_names_each_held_brand_once(tmp_path):
    import off_check

    records = [{"brand": b} for b in ("Zorbly", "Quenlo & Foods", "Zorbly", "Pantry Mill")]
    held = off_check.held_brands(records, _dump(tmp_path / "off.csv.gz"))
    assert held == [("Quenlo & Foods", 1, 1), ("Zorbly", 2, 1)]


def test_the_brand_check_reads_every_grocery_type_by_default(tmp_path, monkeypatch, capsys):
    import off_check

    records = [
        {"brand": "Zorbly", "product_type": "Soup"},
        {"brand": "Quenlo Foods", "product_type": "Tea"},
    ]
    monkeypatch.setattr(grocery, "build", lambda skus: records)
    dump = str(_dump(tmp_path / "off.csv.gz"))
    monkeypatch.setattr(sys, "argv", ["off_check.py", dump, "--brands"])
    assert off_check.main() == 1
    assert "2 brands checked, 2 held by the dump" in capsys.readouterr().out
    monkeypatch.setattr(sys, "argv", ["off_check.py", dump, "--brands", "--types", "Tea"])
    assert off_check.main() == 1
    assert "1 brands checked, 1 held by the dump" in capsys.readouterr().out


def test_the_food_shown_is_the_flavors_own_color():
    from synthetic_ecommerce_data.domains.retail import kit_lunch

    fams = [f for f in grocery.FAMILIES if f.product_type in ("Soup", "Dip")]
    shown = {flavor.name for fam in fams for flavor in fam.flavors}
    assert shown == set(kit_lunch.FOODS)
    for shape, noun in (("soup_pot", "Soup"), ("dip_tub", "Dip")):
        fam = next(f for f in grocery.FAMILIES if f.product_type == noun)
        assert fam.flavors, f"{noun} must have flavors, or no color is checked"
        for flavor in fam.flavors:
            svg = kit.render(
                shape, kit.Fill("solid", "#888888"), label=noun, params={"flavor": flavor.name}
            )
            assert f'fill="{kit_lunch.FOODS[flavor.name][0]}"' in svg, flavor.name
