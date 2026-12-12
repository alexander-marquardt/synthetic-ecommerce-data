"""One product per picture (gen#1023), slice 1: a derived style that draws the picture an earlier
derived style of its brand and range draws is folded into it. The value the two differ in (a
material, a charm, a feature) becomes an option on the product's SKUs and leaves its title, and
each SKU keeps its own style's price.
"""

from __future__ import annotations

import copy
from typing import Any

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import fold_variants, scale, stable_ids

#: Styles of the ceiling folded into another product as its SKUs. Measured 389 at seed 0 (into
#: 351 products), once a fold whose host text would read as another listing's twin is refused;
#: the floor leaves room for the other seeds.
FOLDED_AT_CEILING = 350


# Sample records come from the ceiling build, which these files load anyway: templates() adds
# about 250 MiB a process, and the shuffled pass's seeds at once ran out of memory (gen#1051).
def _host() -> dict[str, Any]:
    """A kettle of a named range whose title names its plain material."""
    rec = next(
        r
        for r in ceiling_build().records
        if r.get("product_line")
        and r["product_type"] == "Kettle"
        and [a["value"] for a in r["attributes"] if a["key"] == "material"] == ["Plastic"]
        and not any("material" in s for s in r["skus"])
    )
    return dict(copy.deepcopy(rec), title=f"{rec['brand']} Alder Plastic Jug Kettle")


def _drawn(host: dict[str, Any], **values: str) -> dict[str, Any]:
    """Another style of ``host``'s range and picture: ``values`` and its own prices differ."""
    made = copy.deepcopy(host)
    made["product_id"] = "BRD-FOLDED"
    made["title"] = f"{host['brand']} Alder Steel Jug Kettle"
    made["attributes"] = [
        dict(a, value=values.get(a["key"], a["value"])) for a in host["attributes"]
    ]
    made["skus"] = [dict(s, price=s["price"] + 4) for s in host["skus"]]
    for s in made["skus"]:
        s["sku"] = stable_ids.sku_id(made["product_id"], s)
    made["price"] = min(s["price"] for s in made["skus"])
    return made


def _folded(
    host: dict[str, Any], made: dict[str, Any], folded: frozenset[str] = frozenset()
) -> tuple[dict[str, Any], frozenset[str]]:
    """``fold`` of ``host`` and ``made``, which these cases expect to succeed."""
    got = fold_variants.fold(host, made, folded)
    assert got is not None
    return got


def test_two_styles_that_differ_in_an_unseen_value_are_one_product() -> None:
    host = _host()
    made = _drawn(host, material="Stainless Steel")
    out, keys = _folded(host, made)
    assert keys == {"material"}
    assert out["product_id"] == host["product_id"]
    assert out["sku_count"] == len(host["skus"]) + len(made["skus"])
    # The product's own SKUs keep their ids (gen#626); each SKU states its material.
    assert [s["sku"] for s in out["skus"][: len(host["skus"])]] == [s["sku"] for s in host["skus"]]
    assert {s["material"] for s in out["skus"][: len(host["skus"])]} == {"Plastic"}
    assert {s["material"] for s in out["skus"][len(host["skus"]) :]} == {"Stainless Steel"}
    folded = out["skus"][len(host["skus"]) :]
    assert all(s["sku"] == stable_ids.sku_id(out["product_id"], s) for s in folded)
    # The title names no one material; the attributes state both.
    assert "Plastic" not in out["title"] and "Alder Jug Kettle" in out["title"]
    assert [a["value"] for a in out["attributes"] if a["key"] == "material"] == [
        "Plastic",
        "Stainless Steel",
    ]
    # Each SKU keeps its own style's price, and the product is shown from the cheapest.
    assert [s["price"] for s in out["skus"]] == [s["price"] for s in host["skus"] + made["skus"]]
    assert out["price"] == host["price"]
    assert host["sku_count"] == len(host["skus"])  # the host record is not changed


def test_a_folded_product_lists_each_material_on_its_variants() -> None:
    host = _host()
    out, _ = _folded(host, _drawn(host, material="Stainless Steel"))
    doc = scale.standard_document(out)
    stated = [
        a["value"] for v in doc["variants"] for a in v["attributes"] if a["key"] == "material"
    ]
    assert set(stated) == {"Plastic", "Stainless Steel"}
    assert len(stated) == out["sku_count"]


def test_a_third_style_folds_into_the_folded_product() -> None:
    host = _host()
    first, keys = _folded(host, _drawn(host, material="Stainless Steel"))
    third = _drawn(host, material="Glass")
    third["product_id"] = "BRD-THIRD"
    out, again = _folded(first, third, keys)
    assert again == {"material"}
    assert [a["value"] for a in out["attributes"] if a["key"] == "material"] == [
        "Plastic",
        "Stainless Steel",
        "Glass",
    ]
    assert out["skus"][: first["sku_count"]] == first["skus"]


def test_a_folded_product_still_holds_its_own_style() -> None:
    host = _host()
    out, keys = _folded(host, _drawn(host, material="Stainless Steel"))
    own = fold_variants.own_style(out, keys)
    assert own["skus"] == host["skus"]
    assert own["attributes"] == host["attributes"]
    assert own["price"] == host["price"]


@pytest.mark.parametrize(
    "change",
    [
        pytest.param({"product_type": "Toaster"}, id="another-type"),
        pytest.param({}, id="no-difference"),
    ],
)
def test_two_styles_stay_two_products_when_no_unseen_value_tells_them_apart(change) -> None:
    host = _host()
    made = _drawn(host) | change
    assert fold_variants.fold(host, made, frozenset()) is None


def test_a_value_with_a_unit_is_never_an_option() -> None:
    host = _host()
    power = {"key": "power", "name": "Power", "value": "3000", "unit_code": "WTT"}
    host["attributes"] = [*host["attributes"], power | {"value_canonical": 3000.0}]
    made = _drawn(host)
    made["attributes"] = [
        dict(a, value="2200", value_canonical=2200.0) if a["key"] == "power" else a
        for a in made["attributes"]
    ]
    assert fold_variants.fold(host, made, frozenset()) is None


def test_the_title_loses_the_folded_word_and_nothing_else() -> None:
    assert fold_variants._drop("Ribbonvale Gesture Wooden Owl Charm Keyring", "Owl") == (
        "Ribbonvale Gesture Wooden Charm Keyring"
    )
    assert fold_variants._drop("Soapwell Focus Lavender, Rose Beads", "Lavender") == (
        "Soapwell Focus Rose Beads"
    )
    assert fold_variants._drop("Owlet Owl Mug", "Owl") == "Owlet Mug"


def test_a_title_does_not_end_on_the_word_that_led_to_the_folded_value() -> None:
    """The ceiling's Foxstead speaker read "... Bluetooth Speaker with" once its mic was folded."""
    assert fold_variants._drop(
        "Foxstead Compact Bluetooth Speaker with Built-In Mic", "Built-In Mic"
    ) == "Foxstead Compact Bluetooth Speaker"
    assert fold_variants._drop("Calder Mug with Lid and Straw", "Straw") == "Calder Mug with Lid"


@pytest.mark.parametrize(
    ("text", "value", "told"),
    [
        pytest.param(
            "An easy clean folding high chair with a tray.",
            "Easy Clean",
            "A folding high chair with a tray.",
            id="adjective",
        ),
        pytest.param(
            "Beads that last for weeks. Scented with lavender.",
            "Lavender",
            "Beads that last for weeks.",
            id="sentence",
        ),
        pytest.param("Lavender scented beads.", "Lavender", "Scented beads.", id="first-word"),
        pytest.param(
            "A pleated lamp shade in soft cotton with a plain lining. It fits a table lamp.",
            "Cotton",
            "It fits a table lamp.",
            id="noun",
        ),
    ],
)
def test_the_description_loses_the_folded_value(text, value, told) -> None:
    assert fold_variants._untell(text, value) == told


@pytest.fixture(scope="module")
def ceiling() -> scale.Scaled:
    return ceiling_build()


def test_the_ceiling_folds_styles_that_draw_one_picture(ceiling) -> None:
    by_id = {r["product_id"]: r for r in ceiling.records}
    assert len(ceiling.folded_into) >= FOLDED_AT_CEILING
    assert set(ceiling.folded_into.values()) == set(ceiling.options)
    for pid, keys in ceiling.options.items():
        rec = by_id[pid]
        for key in keys:
            stated = [a["value"] for a in rec["attributes"] if a["key"] == key]
            assert stated == list(dict.fromkeys(s[key] for s in rec["skus"])), pid
            assert not any(fold_variants._named(rec["title"], v) for v in stated), pid
        prices = [s["price"] for s in rec["skus"]]
        assert rec["price"] == rec.get("price_min", rec["price"]) == min(prices), pid
        assert rec.get("price_max", max(prices)) == max(prices), pid
        assert rec["sku_count"] == len(rec["skus"])
    assert not set(ceiling.folded_into) & set(by_id)
