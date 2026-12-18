"""One product, one picture (gen#1023): within a leaf, two products whose hero pictures are the
same count as sharing it, whatever their prices and titles. The rule is between products, never
within one: a product's own SKUs share its picture.
"""

from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import (
    film_emblems,
    image_release,
    orientation,
    picture_products,
    retail_figures,
    scale,
)
from synthetic_ecommerce_data.domains.retail.house_styles import HOUSE_STYLES

#: The share of all products that may share a picture with another of their leaf at the ceiling,
#: the products of the WANDS manifest included. It only goes down, and the target is near 0.
#: Measured 35.0%, 35.0%, 35.0%, 35.0%, 35.0% and 35.0% at seeds 0 to 5, after the styles of one
#: range and picture fold into one product (gen#1023 slice 1); the margin is one point.
CEILING_SHARING = 0.361
#: The share one leaf may reach. A leaf over it is in :data:`LEAVES`, with its own cap (the most
#: its share reached at seeds 0 to 5, plus 3 points), its reason, and the fix that brings it down:
#: ``a`` makes the difference visible, ``b`` folds the products into one.
LEAF_SHARING = 0.25
LEAVES: dict[str, dict[str, Any]] = json.loads(
    Path(__file__).with_name("picture_sharing_leaves.json").read_text("utf-8")
)


@pytest.fixture(scope="module")
def ceiling() -> scale.Scaled:
    return ceiling_build()


@pytest.fixture(scope="module")
def sharing(ceiling) -> dict[str, Any]:
    return scale.picture_sharing(ceiling.records)


# Sample records come from the ceiling build, which these files load anyway: templates() adds
# about 250 MiB a process, and the shuffled pass's seeds at once ran out of memory (gen#1051).
def _product() -> dict[str, Any]:
    """A garment (so drawn at an angle of its own), given a named range."""
    return next(
        dict(r, product_line="Alder")
        for r in ceiling_build().records
        if orientation.of_product(r) == "slight"
        and film_emblems.emblem_of_id(r["product_id"]) is None
    )


def _twin(rec: dict[str, Any], turned: bool, **changed: Any) -> dict[str, Any]:
    """``rec`` under another id whose angle is ``rec``'s own, or with ``turned`` another."""
    here = orientation.drawn_angle(rec)
    twins = (dict(rec, product_id=f"X-{n}") for n in range(500))
    twin = next(t for t in twins if (orientation.drawn_angle(t) != here) == turned)
    return twin | changed


def _render(rec: dict[str, Any]) -> bytes:
    svg = image_release.render(rec, rec["skus"][0])
    return svg.replace(rec["product_id"].encode(), b"ID")


def test_neither_price_nor_title_tells_two_products_apart():
    rec = _product()
    skus = [dict(s, price=s["price"] + 7) for s in rec["skus"]]
    twin = _twin(rec, False, skus=skus, price=rec["price"] + 7, title="Another title")
    assert _render(rec) == _render(twin)
    report = scale.picture_sharing([rec, twin, dict(rec, category_leaf="Elsewhere")])
    assert (report["sharing"], report["largest_group"], report["share"]) == (2, 2, 0.6667)
    assert list(report["leaves"]) == [rec["category_leaf"]]


def test_another_brand_draws_another_picture():
    rec = _product()
    brand = next(b for b in HOUSE_STYLES if b != rec["brand"])
    twin = _twin(rec, False, brand=brand)
    assert _render(rec) != _render(twin)
    assert scale.picture_sharing([rec, twin])["sharing"] == 0


@pytest.mark.parametrize(
    ("turned", "line", "sharing"), [(True, "Birch", 0), (False, "Birch", 2), (True, "Alder", 2)]
)
def test_the_angle_separates_two_ranges_and_never_one_range(turned, line, sharing):
    rec = _product()
    twin = _twin(rec, turned, product_line=line)
    assert (_render(rec) != _render(twin)) == turned
    assert scale.picture_sharing([rec, twin])["sharing"] == sharing


def test_a_color_the_hero_does_not_show_separates_nothing():
    rec = next(
        r
        for r in ceiling_build().records
        if len(r["color_options"]) > 1 and r["skus"][0].get("color")
    )
    drawing = dict(rec["drawing"], accents={"Nowhere": "#123456"})
    twin = _twin(rec, False, drawing=drawing)
    assert _render(rec) == _render(twin)
    assert scale.picture_sharing([rec, twin])["sharing"] == 2


def test_the_skus_of_one_product_never_share_a_picture_with_it():
    rec = next(r for r in ceiling_build().records if r["sku_count"] > 3)
    assert scale.picture_sharing([rec])["sharing"] == 0


def test_the_catalog_shares_few_pictures(sharing):
    """Guard: a change that repeats pictures past the cap fails here. Metric: the catalog's
    picture-sharing share, in the failure message."""
    message = f"{sharing['sharing']} of {sharing['styles']} products ({sharing['share']:.1%})"
    assert sharing["share"] <= CEILING_SHARING, message


def test_no_leaf_shares_more_pictures_than_its_cap(sharing):
    over = {
        leaf: f"{got['sharing']} of {got['styles']} over {cap:.0%}"
        for leaf, got in sharing["leaves"].items()
        if got["share"] > (cap := LEAVES[leaf]["cap"] if leaf in LEAVES else LEAF_SHARING)
    }
    assert over == {}, "make the difference visible, or fold the products into one (gen#1023)"


def test_each_listed_leaf_is_sold_and_says_its_cap_reason_and_fix(ceiling):
    sold = {r["category_leaf"] for r in ceiling.records}
    assert sorted(set(LEAVES) - sold) == []
    for leaf, entry in LEAVES.items():
        assert LEAF_SHARING < entry["cap"] <= 1, leaf
        assert entry["fix"] in ("a", "b") and entry["reason"], leaf


def test_among_counts_only_its_products_against_every_product_of_their_leaf():
    rec = _product()
    twin = _twin(rec, False, title="Another title")
    assert "among" in inspect.signature(scale.picture_sharing).parameters
    report = scale.picture_sharing([rec, twin], among=frozenset({twin["product_id"]}))
    assert (report["styles"], report["sharing"], report["share"]) == (1, 1, 1.0)
    assert scale.picture_sharing([rec], among=frozenset())["styles"] == 0


def test_the_figures_report_the_wands_share_uncapped(retail_figures_measured, ceiling):
    """Item 6: the WANDS-manifest products' share is reported, not capped (gen#1023 slice 3)."""
    assert "wands_picture_sharing" in retail_figures_measured
    got = retail_figures_measured["wands_picture_sharing"]
    want = scale.picture_sharing(ceiling.records, among=picture_products.ids())
    assert got == {key: want[key] for key in ("styles", "sharing", "share")}
    assert got["styles"] > 0
    assert "WANDS-manifest products sharing a picture" in retail_figures.markdown(
        retail_figures_measured
    )
