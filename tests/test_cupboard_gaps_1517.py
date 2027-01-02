"""Syrup, noodles, baking decorations, creamer, barbecue sauce, ready-made pastry, olives and filled
pasta join the store (gen#1517, slice 4, the cupboard half).

The last group of the gaps between Open Food Facts and the store. These checks hold the group's
Done-when: each kind fills a results page in a leaf of its own, every SKU states its facts, its
dietary marks agree with its ingredients, its pack names its flavor, its pictures are shaded and
show the food, and its text-match decoys are planted. The check against Open Food Facts itself
(``scripts/off_check.py``) is tested in ``test_lunch_gaps_1517.py``.
"""

from __future__ import annotations

import re
import sys
from html import unescape
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import picture_fill_1129 as picture_fill  # noqa: E402

from retail_ceiling import ceiling_build  # noqa: E402
from synthetic_ecommerce_data.domains.retail import grocery, kit, kit_cupboard_chilled  # noqa: E402

#: A kind -> its path under Food & Drink and its shape.
KINDS = {
    "Syrup": (("Food Cupboard", "Syrups"), "syrup_bottle"),
    "Noodles": (("Food Cupboard", "Noodles"), "noodle_pack"),
    "Baking Decorations": (("Food Cupboard", "Baking Decorations"), "sprinkle_jar"),
    "Creamer": (("Dairy & Alternatives", "Creamer"), "creamer_bottle"),
    "Barbecue Sauce": (
        ("Food Cupboard", "Sauces & Condiments", "Barbecue Sauce"),
        "barbecue_bottle",
    ),
    "Ready-Made Pastry": (("Chilled", "Ready-Made Pastry"), "pastry_roll"),
    "Olives": (("Food Cupboard", "Olives"), "olive_jar"),
    "Filled Pasta": (("Chilled", "Filled Pasta"), "filled_pasta_tray"),
}
#: 5 per 1,000 Open Food Facts products is 15 at most for these kinds, so each takes the floor.
COUNT = 24
#: What no vegan product lists, and what no vegetarian one does (this test's own words).
NOT_VEGETARIAN = re.compile(r"\b(?:gelatine|beef|chicken|salmon|anchovy|pork|ham|bacon)\b")
NOT_VEGAN = re.compile(
    NOT_VEGETARIAN.pattern + r"|\b(?:honey|egg|cream|butter|cheese|beeswax|shellac)\b"
    r"|(?<!coconut )\bmilk\b"
)
#: The white panel of a label, and a printed row: its foot, its letters' size and its text.
PANEL = re.compile(
    r'<rect class="label" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"'
)
ROW = re.compile(r'<text x="[^"]+" y="([\d.]+)"[^>]*? font-size="([\d.]+)"[^>]*>([^<]*)</text>')
#: The smallest letters of a label, in units of the 400-unit sheet; the height of a capital and the
#: width of an average letter, as shares of their size.
READABLE, CAPITAL, LETTER = 14.0, 0.74, 0.66


#: The two brands of Open Food Facts that a title of these kinds once held.
FOUND = re.compile(r"Homestyle Bake\b|Finest Bakery\b")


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
    path, shape = KINDS[kind]
    mine = [r for r in ceiling if r["product_type"] == kind]
    assert len(mine) == COUNT
    assert {tuple(r["category_path"]) for r in mine} == {("Food & Drink", *path)}
    assert {r["drawing"]["shape"] for r in mine} == {shape}
    assert len({r["title"] for r in mine}) == COUNT


@pytest.mark.parametrize("kind", KINDS)
def test_every_sku_states_its_flavor_pack_allergens_and_ingredients(ceiling, kind):
    skus = [s for r in ceiling if r["product_type"] == kind for s in r["skus"]]
    assert skus
    codes = {f.name: _family(kind).base + f.codes for f in _family(kind).flavors}
    for sku in skus:
        assert sku["pack_size"] and (sku.get("net_weight_g") or sku.get("net_volume_ml"))
        assert len(sku["ingredients"]) >= 5
        held = {name for code, name in grocery.ALLERGENS.items() if code in codes[sku["flavor"]]}
        assert set(sku.get("contains", ())) == held


@pytest.mark.parametrize("skus", [grocery.TARGET, 50_000])
def test_a_dietary_mark_agrees_with_the_ingredients(skus):
    """A sweet marked Vegetarian that lists gelatine (gen#1660) is what these kinds must not do."""
    mine = [s for r in grocery.build(skus) if r["product_type"] in KINDS for s in r["skus"]]
    assert mine, "the kinds are built"
    for sku in mine:
        listed, marks = ", ".join(sku["ingredients"]), set(sku.get("dietary", ()))
        assert ("Vegetarian" in marks) == (not NOT_VEGETARIAN.search(listed)), sku["flavor"]
        assert ("Vegan" in marks) == (not NOT_VEGAN.search(listed)), sku["flavor"]


@pytest.mark.parametrize("kind", KINDS)
def test_a_pack_prints_what_sets_its_flavor_apart(ceiling, kind):
    """A label of the title's last words alone reads "Syrup" on every syrup (gen#1659)."""
    mine = [r for r in ceiling if r["product_type"] == kind]
    assert mine, f"no product is a {kind}"
    printed: dict[str, set[str]] = {}
    for r in mine:
        printed.setdefault(r["skus"][0]["flavor"], set()).add(r["drawing"]["label"])
    assert printed, f"no {kind} has a flavor"
    assert all(len(labels) == 1 for labels in printed.values())
    assert len({label for labels in printed.values() for label in labels}) == len(printed)


@pytest.mark.parametrize("kind", KINDS)
def test_a_pack_label_names_the_flavor_and_the_product(kind):
    """ "Vanilla" on a creamer is half a name. A label takes its words from the flavor, in order,
    and ends on the flavor's noun; no two flavors of a kind print the same one."""
    fam = _family(kind)
    labels = {f.name: grocery.LABELS.get((fam.code, f.name), f.name) for f in fam.flavors}
    assert len(set(labels.values())) == len(labels) == 8
    for flavor, label in labels.items():
        assert label.split(), f"{flavor} has an empty label"
        words = iter(flavor.split())
        assert all(word in words for word in label.split()), (flavor, label)
        assert label.split()[-1] == flavor.split()[-1], (flavor, label)
        assert len(label.split()) > 1 and ("Gluten Free" in label) == ("Gluten Free" in flavor)


@pytest.mark.parametrize("kind", KINDS)
def test_a_label_is_printed_whole_in_readable_rows_inside_its_panel(kind):
    fam = _family(kind)
    fill = kit.Fill("solid", "#888888")
    assert fam.flavors and fam.packs
    for f in fam.flavors:
        label = grocery.LABELS.get((fam.code, f.name), f.name)
        for pack in fam.packs:
            params = {"flavor": f.name, "pack_size": pack, "line": "Plentiful", "chips": "#123456"}
            svg = kit.render(fam.shape, fill, label=label, params=params)
            panel = PANEL.search(svg)
            assert panel, "no label panel"
            x, y, w, h = map(float, panel.groups())
            printed = [(float(b), float(s), unescape(t)) for b, s, t in ROW.findall(svg)]
            assert printed[-1][2] == "Plentiful"
            rows, (name_foot, name_size, _) = printed[:-1], printed[-1]
            assert " ".join(text for _, _, text in rows) == label
            assert rows[0][0] - rows[0][1] * CAPITAL > y
            assert rows[-1][0] < name_foot - name_size * CAPITAL
            assert name_foot < y + h
            for _, size, text in rows:
                assert size >= READABLE, (label, pack, size)
                assert len(text) * size * LETTER <= w, (label, pack)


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


@pytest.mark.parametrize("kind", KINDS)
def test_a_tall_pack_leaves_the_brands_corner_free(kind):
    """A house style sets its mark in an upper corner; these packs stand level, so none slants
    away from it."""
    drawn = _pictures(kind)
    assert drawn, "a kind has flavors and packs"
    for (flavor, pack), svg in drawn.items():
        for corner in ((0, 0, 54, 66), (346, 0, 400, 66)):
            assert picture_fill.measure(svg, corner).cover == 0, (flavor, pack)


@pytest.mark.parametrize("kind", KINDS)
def test_every_flavor_has_a_look_of_its_own(kind):
    fam = _family(kind)
    from synthetic_ecommerce_data.domains.retail import kit_cupboard

    looks = kit_cupboard.LOOKS[fam.shape]
    assert {f.name for f in fam.flavors} == set(looks)
    assert len({str(look) for look in looks.values()}) == len(looks)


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
                facts = (flavor, *sku["ingredients"], *sku.get("contains", ()))
                assert not [f for f in facts if word in f.lower()], name


@pytest.mark.parametrize("skus", [grocery.TARGET, 50_000])
def test_no_kind_carries_the_storage_sentence_found_in_open_food_facts(skus):
    """The store's stock cupboard sentence stands in the dump of 2026-12-30 (#1567)."""
    mine = [r for r in grocery.build(skus) if r["product_type"] in KINDS]
    assert len(mine) == COUNT * len(KINDS)
    assert not [r["title"] for r in mine if grocery.STORAGE_TEXT["ambient"] in r["description"]]


@pytest.mark.parametrize("skus", [grocery.TARGET, 50_000])
def test_no_kind_carries_the_range_words_found_in_open_food_facts(skus):
    """``scripts/off_check.py`` found "Homestyle Bake" and "Finest Bakery", each a lead word run
    into a style word."""
    mine = [r for r in grocery.build(skus) if r["product_type"] in KINDS]
    assert len(mine) == COUNT * len(KINDS)
    assert not [r["title"] for r in mine if FOUND.search(r["title"])]


def test_a_label_breaks_where_it_prints_largest_and_keeps_its_flavor_together():
    rows = kit_cupboard_chilled.label_rows
    assert rows("Puff Pastry", 200, 30)[0] == ["Puff Pastry"]
    assert rows("Medium Egg Noodles", 168, 37)[0] == ["Medium Egg", "Noodles"]
    assert rows("Salmon & Dill Ravioli", 222, 43)[0] == ["Salmon & Dill", "Ravioli"]
    assert rows("Maple Barbecue Sauce", 110, 78)[0] == ["Maple", "Barbecue", "Sauce"]
    assert rows("Maple & Vanilla Syrup", 110, 78)[0] == ["Maple", "& Vanilla", "Syrup"]
    assert rows("Marshmallows", 84, 40) == (["Marshmallows"], pytest.approx(10))
