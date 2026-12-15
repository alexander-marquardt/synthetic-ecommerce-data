"""Amish Oats sells porridge oats, oat bars, granola and oat drinks (#1380, slice 1).

The maintainer (2026-12-14): "Please add made-up equivalents .. Amish Oats, Silver Chef, we already
have carrot and grape phones". ``oats`` is an ingredient of every product the brand sells, so a
query for the brand (``amish oats``) and one that leaves out the ingredient (``granola without
oats``) meet the same word: elastic/prism#18262's case of a brand name that contains an ingredient.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import baseline_rank, build_preview, real_brands, scale
from synthetic_ecommerce_data.domains.retail import house_styles as hs
from synthetic_ecommerce_data.domains.retail.grocery_families import FAMILIES

AMISH = "Amish Oats"
#: The product types the issue's table names: porridge oats, oat bars, granola, oat drinks.
TYPES = {"Porridge", "Cereal Bar", "Granola", "Plant Milk"}
#: Every porridge's, cereal bar's, granola's and plant milk's title before this change, by product
#: id (``scale.templates()`` at 94c3039f).
BEFORE = Path(__file__).parent / "fixtures" / "oat_type_ids_1380.json"


@pytest.fixture(scope="module")
def templates() -> list[dict]:
    return scale.templates()


@pytest.fixture(scope="module")
def amish(templates: list[dict]) -> list[dict]:
    return [d for d in templates if d["brand"] == AMISH]


@pytest.fixture(scope="module")
def ceiling() -> list[dict]:
    return ceiling_build().records


def _lists(d: dict) -> list[list[str]]:
    return [d.get("ingredients", []), *(s.get("ingredients", []) for s in d["skus"])]


def test_amish_oats_sells_porridge_oat_bars_granola_and_oat_drinks(amish: list[dict]) -> None:
    held: dict[str, int] = {}
    for d in amish:
        held[d["product_type"]] = held.get(d["product_type"], 0) + 1
    assert set(held) == TYPES
    assert all(n >= 2 for n in held.values()), held
    drinks = [d for d in amish if d["product_type"] == "Plant Milk"]
    assert all(" Oat " in f" {d['title']} " for d in drinks), [d["title"] for d in drinks]


def test_every_declared_amish_oats_flavor_is_built(amish: list[dict]) -> None:
    """Each flavor a family declares names at least one built style: a flavor the budget never
    reaches leaves its ingredient row dead (the Chocolate Oat drink, #1381's review)."""
    missing = []
    for fam in (f for f in FAMILIES if AMISH in f.brands):
        tails = set()
        for d in amish:
            if d["product_id"].startswith(f"GRC-{fam.code}-"):
                tail = d["title"].removeprefix(f"{AMISH} ").split(" ", 1)[1]
                tails.add(tail.removeprefix("Organic "))
        for flavor in fam.flavors:
            if fam.title.format(line="", flavor=flavor.name).strip() not in tails:
                missing.append((fam.code, flavor.name))
    assert missing == [], missing


def test_every_amish_oats_product_lists_oats_in_its_ingredients(amish: list[dict]) -> None:
    for d in amish:
        assert d.get("ingredients"), d["product_id"]
        for listed in _lists(d):
            if listed:
                assert any("oat" in item for item in listed), (d["product_id"], listed)


def test_every_amish_oats_title_leads_with_its_brand(amish: list[dict]) -> None:
    assert [d["title"] for d in amish if not d["title"].startswith(f"{AMISH} ")] == []


def test_no_existing_oat_type_product_moves(templates: list[dict]) -> None:
    before = json.loads(BEFORE.read_text())
    # Cotton's plant milks (#1380, slice 3) are new ids of another brand: its own test holds them.
    now = {
        d["product_id"]: d["title"]
        for d in templates
        if d["product_type"] in TYPES and d["brand"] != "Cotton"
    }
    assert {pid: now.get(pid) for pid in before} == before
    assert {now[pid] for pid in set(now) - set(before)} == {
        d["title"] for d in templates if d["brand"] == AMISH
    }


def test_real_brands_check_passes_on_the_whole_build(ceiling: list[dict]) -> None:
    assert real_brands.check(ceiling) == []
    assert {AMISH, "Grape Computer", "Carrot Computer"} <= {d["brand"] for d in ceiling}


def test_amish_oats_draws_an_oat_spray_no_other_brand_uses(amish: list[dict]) -> None:
    style = hs.HOUSE_STYLES.get(AMISH)
    assert style is not None, "Amish Oats has a house style"
    assert style.mark == "oat_spray"
    assert [b for b, s in hs.HOUSE_STYLES.items() if s.mark == style.mark] == [AMISH]
    for ptype in TYPES:
        doc = next(d for d in amish if d["product_type"] == ptype)
        brand_layer = build_preview.drawing_svg(doc).split('<g class="brand">', 1)[1]
        assert 'class="mark"' in brand_layer, ptype


@pytest.fixture(scope="module")
def index(ceiling: list[dict]) -> baseline_rank.Index:
    return baseline_rank.Index(ceiling)


def _top(index: baseline_rank.Index, query: str) -> list[dict]:
    """The baseline's top 12 by text score alone: popularity is drawn from one seeded stream, so
    adding rows moves every later product's draw (#432)."""
    return baseline_rank.rank(index, query, 12, popular=False)


def test_amish_oats_returns_the_brand(index: baseline_rank.Index) -> None:
    top = _top(index, "amish oats")
    assert len(top) == 12
    assert {d["brand"] for d in top} == {AMISH}, [d["title"] for d in top]


def test_amish_oats_granola_returns_the_brands_granola_first(index: baseline_rank.Index) -> None:
    top = _top(index, "amish oats granola")
    assert len(top) == 12
    granola = [d for d in top if (d["brand"], d["product_type"]) == (AMISH, "Granola")]
    assert granola and top[: len(granola)] == granola, [d["title"] for d in top]
