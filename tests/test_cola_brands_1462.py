"""Two invented cola brands, Goga Cola and Schlepsi Cola, sell a range of soft drinks (#1462).

The maintainer (2026-12-26) asked for colas a synonym can point ``coke`` and ``pepsi`` at. Each
brand sells five flavors in six packs, and no field of any product holds the two real names.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from itertools import pairwise

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import (
    build_preview,
    export,
    grocery,
    kit_soft_drinks,
    real_brands,
    sheet_cover,
)
from synthetic_ecommerce_data.domains.retail import house_styles as hs
from synthetic_ecommerce_data.domains.retail.kit import Fill

GOGA, SCHLEPSI = "Goga Cola", "Schlepsi Cola"
BRANDS = (GOGA, SCHLEPSI)
FLAVORS = ["Original", "Zero Sugar", "Diet", "Cherry", "Vanilla"]
PACKS = ["330ml", "500ml", "1.5L", "2L", "6 x 330ml", "12 x 330ml"]
PATH = ["Food & Drink", "Drinks", "Soft Drinks"]
#: The real names (and the part of one) no product may hold: a synonym maps them instead.
REAL = ("coke", "coca", "pepsi")
#: A can and a multipack of cans paint at least this share of the product area (gen#1127).
CAN_FLOOR = 0.50


@pytest.fixture(scope="module")
def ceiling() -> list[dict]:
    return ceiling_build().records


@pytest.fixture(scope="module")
def colas() -> list[dict]:
    recs = [r for r in grocery.build() if r["brand"] in BRANDS]
    assert len(recs) == len(BRANDS) * len(FLAVORS), [r["title"] for r in recs]
    return recs


def _range(recs: list[dict], brand: str) -> dict[str, list[str]]:
    """The packs each of ``brand``'s products sells, by title."""
    return {r["title"]: [s["pack_size"] for s in r["skus"]] for r in recs if r["brand"] == brand}


def _svg(rec: dict, sku: dict) -> str:
    """The SKU's image in its brand's house style, as the release renders it."""
    spec = export.drawing_spec(rec, sku)
    params = {**(rec["drawing"].get("params") or {}), **(spec.get("params") or {})}
    return build_preview.drawing_svg(rec | {"drawing": rec["drawing"] | {"params": params}})


def _held(svg: str, cls: str) -> list[ET.Element]:
    return [el for el in ET.fromstring(svg).iter() if el.get("class") == cls]


@pytest.mark.parametrize("brand", BRANDS)
@pytest.mark.parametrize("skus", [2000, grocery.TARGET, grocery.TARGET + 5000])
def test_each_brand_sells_five_flavors_in_six_packs_at_every_build_size(
    brand: str, skus: int
) -> None:
    held = _range(grocery.build(skus), brand)
    assert held == {f"{brand} {f}": PACKS for f in FLAVORS}


@pytest.mark.parametrize("brand", BRANDS)
def test_the_full_catalogue_holds_the_range_in_soft_drinks(ceiling: list[dict], brand: str) -> None:
    mine = [r for r in ceiling if r["brand"] == brand]
    assert sorted(r["title"] for r in mine) == sorted(f"{brand} {f}" for f in FLAVORS)
    assert [r["category_path"] for r in mine] == [PATH] * len(FLAVORS)
    assert sum(len(r["skus"]) for r in mine) == len(FLAVORS) * len(PACKS)


def test_no_product_field_holds_a_real_cola_name(ceiling: list[dict]) -> None:
    assert {r["brand"] for r in ceiling} >= set(BRANDS)
    held = [
        (r["product_id"], name)
        for r in ceiling
        for text in [json.dumps(r, ensure_ascii=False, default=str).casefold()]
        for name in REAL
        if name in text
    ]
    assert held == []
    assert real_brands.check(ceiling) == []


def test_the_two_sugar_free_colas_list_a_sweetener_and_no_sugar(colas: list[dict]) -> None:
    free = [r for r in colas if r["title"].endswith((" Zero Sugar", " Diet"))]
    assert len(free) == 4
    for r in free:
        assert "sugar" not in r["skus"][0]["ingredients"], r["title"]
        assert any("sweeteners" in i for i in r["skus"][0]["ingredients"]), r["title"]
    for r in colas:
        if r not in free:
            assert "sugar" in r["skus"][0]["ingredients"], r["title"]


def test_a_larger_bottle_or_pack_costs_more(colas: list[dict]) -> None:
    for r in colas:
        price = {s["pack_size"]: s["price"] for s in r["skus"]}
        for group in (PACKS[:4], ["330ml", *PACKS[4:]]):
            steps = list(pairwise(group))
            assert steps, "a group holds two packs or more"
            assert all(price[a] < price[b] for a, b in steps), (r["title"], price)


def test_every_sku_draws_its_own_picture_with_its_brands_label(colas: list[dict]) -> None:
    pictures: dict[str, str] = {}
    for r in colas:
        look = kit_soft_drinks.LIVERIES[r["brand"]]
        assert r["skus"], r["title"]
        for sku in r["skus"]:
            svg = _svg(r, sku)
            name = f"{r['title']} {sku['pack_size']}"
            assert _held(svg, f"wordmark-{look.mark}"), name
            printed = {el.get("fill") for c in ("livery", "wrap") for el in _held(svg, c)}
            assert printed == {look.label}, name
            assert svg not in pictures, (name, pictures.get(svg))
            pictures[svg] = name
            assert len(_held(svg, "can") or _held(svg, "bottle")) == sku["units_per_pack"], name
    assert len(pictures) == 60


@pytest.mark.parametrize("brand", BRANDS)
def test_a_twelve_pack_of_cans_fills_half_the_picture(brand: str) -> None:
    """The cans alone, on no sheet and in no frame: either would count as cover."""
    fill = Fill("solid", "#f4e3c1", "#ffffff", "#ffffff")
    parts = kit_soft_drinks.soft_drink(
        fill.base, fill, "Original", flavor="Original", pack_size="12 x 330ml", livery=brand
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{"".join(parts[1:])}</svg>'
    )
    assert 'class="ground"' in parts[0] and 'class="ground"' not in svg
    assert sheet_cover.cover(svg, hs.TURN_AREA, step=2.0) >= CAN_FLOOR


def test_the_two_brands_are_a_red_and_a_blue_label_with_marks_of_their_own() -> None:
    goga, schlepsi = (kit_soft_drinks.LIVERIES[b] for b in BRANDS)

    def rgb(color: str) -> list[int]:
        return [int(color[i : i + 2], 16) for i in (1, 3, 5)]

    assert max(rgb(goga.label)) == rgb(goga.label)[0]
    assert max(rgb(schlepsi.label)) == rgb(schlepsi.label)[2]
    for brand in BRANDS:
        mark = hs.HOUSE_STYLES[brand].mark
        assert [b for b, s in hs.HOUSE_STYLES.items() if s.mark == mark] == [brand]
