"""Cotton sells plant milks: oat, almond and soya drinks (#1380, slice 3).

The maintainer (2026-12-14): "we could create a plant milk product called velour or cotton or
something". ``cotton`` is a fabric and material value of clothes and linens, and a one-word brand
of plant milks that never hold the fabric: elastic/prism#18262's case of a brand that is a fabric
and never occurs with it (``cotton oat milk`` the brand, ``cotton dress`` the fabric, ``cotton``
asks).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import baseline_rank, build_preview, real_brands, scale
from synthetic_ecommerce_data.domains.retail import house_styles as hs

COTTON = "Cotton"
#: The drinks the issue's table names.
DRINKS = {"Oat", "Almond", "Soya"}
#: Every plant milk's title before this change, by product id (``scale.templates()`` at 4281a8f7).
BEFORE = Path(__file__).parent / "fixtures" / "plant_milk_ids_1380.json"
#: The attributes that say what a product is made of: a Cotton product holds none.
MADE_OF = {"fabric", "material", "Fabric", "Material"}


@pytest.fixture(scope="module")
def templates() -> list[dict]:
    return scale.templates()


@pytest.fixture(scope="module")
def cotton(templates: list[dict]) -> list[dict]:
    return [d for d in templates if d["brand"] == COTTON]


@pytest.fixture(scope="module")
def ceiling() -> list[dict]:
    return ceiling_build().records


def _drink(d: dict) -> str:
    """The drink a Cotton title names: ``Cotton Fairlea Oat Drink`` -> ``Oat``."""
    drink: str = d["title"].removesuffix(" Drink").split(" ", 2)[2]
    return drink.removeprefix("Organic ")


def test_cotton_sells_oat_almond_and_soya_drinks(cotton: list[dict]) -> None:
    assert cotton, "the catalogue holds a Cotton brand"
    assert {d["product_type"] for d in cotton} == {"Plant Milk"}
    held: dict[str, int] = {}
    for d in cotton:
        held[_drink(d)] = held.get(_drink(d), 0) + 1
    assert set(held) == DRINKS, [d["title"] for d in cotton]
    assert all(n >= 2 for n in held.values()), held


def test_every_cotton_title_leads_with_its_brand(cotton: list[dict]) -> None:
    assert [d["title"] for d in cotton if not d["title"].startswith(f"{COTTON} ")] == []


def test_no_cotton_product_holds_the_fabric(ceiling: list[dict]) -> None:
    """The brand never occurs with the fabric: no Cotton product says what it is made of, and
    every product that does is of another brand."""
    mine = [d for d in ceiling if d["brand"] == COTTON]
    assert mine
    made_of = [
        (d["product_id"], a) for d in mine for a in d.get("attributes", []) if a["key"] in MADE_OF
    ]
    assert made_of == []
    for d in mine:
        listed = [
            *d.get("ingredients", []),
            *(i for s in d["skus"] for i in s.get("ingredients", [])),
        ]
        assert listed and not any("cotton" in item.lower() for item in listed), (
            d["product_id"],
            listed,
        )


def test_no_existing_plant_milk_moves(templates: list[dict]) -> None:
    before = json.loads(BEFORE.read_text())
    now = {d["product_id"]: d["title"] for d in templates if d["product_type"] == "Plant Milk"}
    assert {pid: now.get(pid) for pid in before} == before
    assert {now[pid] for pid in set(now) - set(before)} == {
        d["title"] for d in templates if d["brand"] == COTTON
    }


def test_cotton_draws_a_cotton_boll_no_other_brand_uses(cotton: list[dict]) -> None:
    style = hs.HOUSE_STYLES.get(COTTON)
    assert style is not None, "Cotton has a house style"
    assert style.mark == "cotton_boll"
    assert [b for b, s in hs.HOUSE_STYLES.items() if s.mark == style.mark] == [COTTON]
    brand_layer = build_preview.drawing_svg(cotton[0]).split('<g class="brand">', 1)[1]
    assert 'class="mark"' in brand_layer


def test_real_brands_check_passes_on_the_whole_build(ceiling: list[dict]) -> None:
    assert real_brands.check(ceiling) == []
    assert {COTTON, "Amish Oats", "Silver Chef", "Grape Computer", "Carrot Computer"} <= {
        d["brand"] for d in ceiling
    }


@pytest.fixture(scope="module")
def index(ceiling: list[dict]) -> baseline_rank.Index:
    return baseline_rank.Index(ceiling)


def _top(index: baseline_rank.Index, query: str) -> list[dict]:
    """The baseline's top 12 by text score alone: popularity is drawn from one seeded stream, so
    adding rows moves every later product's draw (#432)."""
    return baseline_rank.rank(index, query, 12, popular=False)


def test_cotton_oat_milk_returns_the_brands_oat_drinks_first(index: baseline_rank.Index) -> None:
    top = _top(index, "cotton oat milk")
    assert len(top) == 12
    assert top[0]["brand"] == COTTON and _drink(top[0]) == "Oat", [d["title"] for d in top]


def test_cotton_dress_returns_dresses_not_the_brand(
    index: baseline_rank.Index,
) -> None:
    top = _top(index, "cotton dress")
    assert len(top) == 12
    assert COTTON not in {d["brand"] for d in top}, [d["title"] for d in top]
    assert top[0]["product_type"] == "Dress", [d["title"] for d in top]
