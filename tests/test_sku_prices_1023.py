"""One product per picture (gen#1023), slice 2: prices per SKU.

A different price no longer makes two products (slice 1 took it out of the picture key), so price
varies where real ranges vary it: between the SKUs of one product. A derived style whose SKUs
would all share one price gets a seeded price per variant: a colour other than the hero may cost
more, and a premium finish (gold, brass, patent, ...) always does; in the clothing and lingerie
departments the top sizes of a run may cost more. A beauty shade stays at one price, as real
lipstick and foundation lines sell them. The cheapest SKU keeps the price the build drew.
"""

from __future__ import annotations

import copy
from typing import Any

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import retail_figures, sku_prices

#: The issue's measurement before this slice: 15,182 of 36,668 multi-SKU products at one price.
BEFORE = 15_182 / 36_668

#: The ceiling's multi-SKU products whose SKUs share one price, as a share: a ratchet that only goes
#: down. Measured 0.263 at seed 0 (9,558 of 36,377, from 0.408 on main 411b3b86), 0.263 to 0.265
#: at seeds 0 to 5; the margin is 0.015.
ONE_PRICE_CAP = 0.28

#: Derived styles of a one-price template whose own SKUs differ in price: measured 5,414 to 5,487
#: at seeds 0 to 5.
VARIED_FLOOR = 5_000

SIZES = ("S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL")


def _skus(colors: tuple[str, ...], sizes: tuple[str, ...] = (), price: float = 20.0) -> list[dict]:
    if not sizes:
        return [{"color": c, "price": price, "in_stock": True} for c in colors]
    return [
        {"color": c, "size": z, "price": price, "in_stock": True} for c in colors for z in sizes
    ]


def _priced(pid: str, department: str, skus: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = copy.deepcopy(skus)
    sku_prices.vary(pid, department, out)
    return out


def test_a_premium_finish_costs_more_than_the_hero() -> None:
    for n in range(40):
        got = _priced(f"HOM-{n}", "Home", _skus(("Black", "Brushed Brass", "Rose Gold")))
        hero, brass, gold = (s["price"] for s in got)
        assert hero == 20.0, got
        assert brass > hero and gold > hero, got


def test_a_share_of_plain_colours_costs_more_and_never_less() -> None:
    dearer = 0
    for n in range(400):
        got = _priced(f"TOY-{n}", "Toys", _skus(("Red", "Blue")))
        assert got[0]["price"] == 20.0
        assert got[1]["price"] >= 20.0
        dearer += got[1]["price"] > 20.0
    assert 0.2 < dearer / 400 < 0.5, dearer


def test_the_top_sizes_of_a_clothing_run_cost_more_in_a_share_of_styles() -> None:
    charged = 0
    for n in range(400):
        got = _priced(f"CLO-{n}", "Clothing", _skus(("Black",), SIZES))
        by_size = {s["size"]: s["price"] for s in got}
        top = {z for z in SIZES if by_size[z] > 20.0}
        assert top in (set(), {"4XL", "5XL"}), by_size
        assert by_size["S"] == 20.0
        charged += bool(top)
    assert 0.3 < charged / 400 < 0.7, charged


def test_a_numeric_run_is_ranked_by_number() -> None:
    sizes = ("20", "8", "10", "12", "14", "16", "18", "6")
    for n in range(200):
        got = _priced(f"CLO-{n}", "Clothing", _skus(("Black",), sizes))
        by_size = {s["size"]: s["price"] for s in got}
        assert {z for z in sizes if by_size[z] > 20.0} in (set(), {"18", "20"}), by_size


def test_footwear_and_home_sizes_carry_no_size_premium() -> None:
    for n in range(100):
        got = _priced(f"FTW-{n}", "Footwear", _skus(("Black",), SIZES))
        assert {s["price"] for s in got} == {20.0}, got


def test_a_beauty_shade_stays_at_one_price() -> None:
    for n in range(100):
        got = _priced(f"BTY-{n}", "Beauty", _skus(("Pale Pink", "Rose Gold", "Coral")))
        assert {s["price"] for s in got} == {20.0}, got


def test_skus_already_priced_by_variant_keep_their_prices() -> None:
    skus = _skus(("Black", "Gold"), ("Single", "Double", "King", "Super King"))
    for i, s in enumerate(skus):
        s["price"] = 20.0 + i
    assert _priced("HOM-1", "Home", skus) == skus


def test_a_style_prices_the_same_on_every_draw() -> None:
    skus = _skus(("Black", "Red", "Copper"), SIZES)
    assert _priced("CLO-7", "Clothing", skus) == _priced("CLO-7", "Clothing", skus)


def test_a_premium_lands_on_a_price_point_above_the_base() -> None:
    for base in (1.0, 4.95, 9.5, 19.5, 45.0, 99.0, 240.0):
        got = _priced("HOM-3", "Home", _skus(("Black", "Gold"), price=base))
        assert got[1]["price"] > base
        assert got[1]["price"] == sku_prices.price_point(got[1]["price"]), got


@pytest.fixture(scope="module")
def ceiling():
    return ceiling_build()


def test_the_ceiling_has_fewer_products_at_one_price(ceiling) -> None:
    got = sku_prices.one_price(ceiling.records)
    share = got["one_price"] / got["multi_sku"]
    assert share < BEFORE
    assert share < ONE_PRICE_CAP, got


def test_price_min_and_price_max_follow_the_skus(ceiling) -> None:
    for r in ceiling.records:
        if r["product_id"] not in ceiling.template_of or "price_min" not in r:
            continue
        prices = [s["price"] for s in r["skus"]]
        assert (r["price"], r["price_min"], r["price_max"]) == (
            min(prices),
            min(prices),
            max(prices),
        ), r["product_id"]
        if "was_price" in r:
            assert max(prices) < r["was_price"], r["product_id"]


def test_a_derived_style_varies_its_prices(ceiling) -> None:
    """Derived styles whose SKUs differ in price, past those whose template's already did."""
    tpl_prices = {r["product_id"]: len({s["price"] for s in r["skus"]}) for r in ceiling.records}
    varied = sum(
        1
        for r in ceiling.records
        if (t := ceiling.template_of.get(r["product_id"]))
        and tpl_prices.get(t) == 1
        and len({s["price"] for s in r["skus"]}) > 1
    )
    assert varied > VARIED_FLOOR, varied


def test_the_figures_report_the_one_price_share(retail_figures_measured) -> None:
    got = retail_figures_measured["ceiling"]["sku_prices"]
    assert got == sku_prices.one_price(ceiling_build().records)
    assert "one price" in retail_figures.markdown(retail_figures_measured)
