"""Silver Chef sells cookware and kitchen utensils, most stainless steel, a few silver-plated
(#1380, slice 2).

The maintainer (2026-12-14): "Please add made-up equivalents .. Amish Oats, Silver Chef". ``silver``
is a brand word and a material word at once, and on the silver-plated pieces both meanings sit on
the same product: elastic/prism#18262's case where ``silver`` alone must ask "did you mean", not
filter to both.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import baseline_rank, build_preview, real_brands, scale
from synthetic_ecommerce_data.domains.retail import house_styles as hs
from synthetic_ecommerce_data.domains.retail.type_specs import cutlery, kitchen_utensil

SILVER_CHEF = "Silver Chef"
COOKWARE = {"Frying Pan", "Saucepan"}
UTENSILS = {"Kitchen Utensil", "Cutlery"}
#: Every frying pan's, saucepan's, cutlery piece's and kitchen utensil's title before this change,
#: by product id (``scale.templates()`` at 7b848eee).
BEFORE = Path(__file__).parent / "fixtures" / "cookware_ids_1380.json"


@pytest.fixture(scope="module")
def templates() -> list[dict]:
    return scale.templates()


@pytest.fixture(scope="module")
def silver_chef(templates: list[dict]) -> list[dict]:
    return [d for d in templates if d["brand"] == SILVER_CHEF]


@pytest.fixture(scope="module")
def ceiling() -> list[dict]:
    return ceiling_build().records


def _values(d: dict, key: str) -> set[str]:
    return {str(a["value"]) for a in d.get("attributes", []) if a["key"] == key}


def _plated(d: dict) -> bool:
    return "silver" in _values(d, "finish")


def test_silver_chef_sells_cookware_and_kitchen_utensils(silver_chef: list[dict]) -> None:
    held = {d["product_type"] for d in silver_chef}
    assert held == COOKWARE | UTENSILS, held


def test_most_silver_chef_pieces_are_stainless_steel_and_a_few_silver_plated(
    silver_chef: list[dict],
) -> None:
    steel = [d for d in silver_chef if "Stainless Steel" in _values(d, "material")]
    plated = [d for d in silver_chef if _plated(d)]
    assert not {d["product_id"] for d in steel} & {d["product_id"] for d in plated}
    assert len(steel) + len(plated) == len(silver_chef), [d["title"] for d in silver_chef]
    assert 2 <= len(plated) < len(steel), ([d["title"] for d in plated], len(steel))
    assert all("Silver-Plated" in d["title"] for d in plated), [d["title"] for d in plated]
    assert {d["product_type"] for d in plated} == UTENSILS


def test_every_silver_chef_title_leads_with_its_brand(silver_chef: list[dict]) -> None:
    assert [d["title"] for d in silver_chef if not d["title"].startswith(f"{SILVER_CHEF} ")] == []


def test_silver_chef_is_never_derived(silver_chef: list[dict]) -> None:
    """The rows stay templates, so the seeded derivation that draws every other style is what it
    was and no existing product moves. The cutlery and kitchen utensil specs name the household
    source as a templates-only home, which is what leaves those two types' pieces out."""
    for spec in (cutlery.SPEC, kitchen_utensil.SPEC):
        assert [h.derivable for h in spec.homes if h.source == "household_rows"] == [False]
    assert {d["product_id"] for d in silver_chef} <= scale.left_out()


def test_no_existing_cookware_or_utensil_product_moves(templates: list[dict]) -> None:
    before = json.loads(BEFORE.read_text())
    types = COOKWARE | UTENSILS
    now = {d["product_id"]: d["title"] for d in templates if d["product_type"] in types}
    assert {pid: now.get(pid) for pid in before} == before
    assert {now[pid] for pid in set(now) - set(before)} == {
        d["title"] for d in templates if d["brand"] == SILVER_CHEF
    }


def test_real_brands_check_passes_on_the_whole_build(ceiling: list[dict]) -> None:
    assert real_brands.check(ceiling) == []
    brands = {d["brand"] for d in ceiling}
    assert {SILVER_CHEF, "Amish Oats", "Grape Computer", "Carrot Computer"} <= brands


def test_silver_chef_draws_a_mark_no_other_brand_uses(silver_chef: list[dict]) -> None:
    style = hs.HOUSE_STYLES.get(SILVER_CHEF)
    assert style is not None, "Silver Chef has a house style"
    assert [b for b, s in hs.HOUSE_STYLES.items() if s.mark == style.mark] == [SILVER_CHEF]
    for ptype in COOKWARE | UTENSILS:
        doc = next(d for d in silver_chef if d["product_type"] == ptype)
        brand_layer = build_preview.drawing_svg(doc).split('<g class="brand">', 1)[1]
        assert 'class="mark"' in brand_layer, ptype


@pytest.fixture(scope="module")
def index(ceiling: list[dict]) -> baseline_rank.Index:
    return baseline_rank.Index(ceiling)


def _top(index: baseline_rank.Index, query: str) -> list[dict]:
    """The baseline's top 12 by text score alone: popularity is drawn from one seeded stream, so
    adding rows moves every later product's draw (#432)."""
    return baseline_rank.rank(index, query, 12, popular=False)


def test_silver_chef_returns_the_brand_first(index: baseline_rank.Index) -> None:
    top = _top(index, "silver chef")
    assert len(top) == 12
    brand = [d for d in top if d["brand"] == SILVER_CHEF]
    assert len(brand) >= 6 and top[: len(brand)] == brand, [d["title"] for d in top]


def test_silver_chef_frying_pan_returns_the_brands_frying_pan_first(
    index: baseline_rank.Index,
) -> None:
    top = _top(index, "silver chef frying pan")
    assert (top[0]["brand"], top[0]["product_type"]) == (SILVER_CHEF, "Frying Pan"), [
        d["title"] for d in top
    ]


def test_silver_meets_the_brand_and_the_material_on_one_product(ceiling: list[dict]) -> None:
    both = [d for d in ceiling if d["brand"] == SILVER_CHEF and _plated(d)]
    assert both, "a Silver Chef piece whose finish is silver"
