"""The trigger sprays and dish soap are drawn textured and fill half the product area (#1194).

Every SKU of every built template of each category is rendered on the plain sheet and measured with
#1129's sweep (``picture_fill_1129.measure``), as ``tests/test_textured_looks_1559.py`` does. Nine
product types share the ``trigger_spray`` shape and are different products, so each has a bottle of
its own (``kit_textured_sprays``). Grab Adhesive shares dish soap's ``squeeze_bottle`` and keeps
its picture."""

from __future__ import annotations

import functools
import hashlib
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    house_styles,
    image_release,
    kit,
    kit_textured_sprays,
    pack_scale,
    scale,
    sheet_extent,
)
from test_product_clear_of_logo_932 import SLACK, _free_rows, _product_rows  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Air Freshener", "trigger_spray"): 2,
    ("Bathroom Cleaner", "trigger_spray"): 4,
    ("Car Interior Cleaner", "trigger_spray"): 50,
    ("Car Shampoo", "trigger_spray"): 12,
    ("Car Wax", "trigger_spray"): 25,
    ("Glass Cleaner", "trigger_spray"): 85,
    ("Limescale Remover", "trigger_spray"): 3,
    ("Oven Cleaner", "trigger_spray"): 3,
    ("Surface Cleaner", "trigger_spray"): 1,
    ("Dish Soap", "squeeze_bottle"): 90,
}
SPRAYS = [c for c in FEWEST if c[1] == "trigger_spray"]
#: The digest of the pictures of the one type that shares a shape and is not redrawn here.
KEPT = {
    (
        "Grab Adhesive",
        "squeeze_bottle",
    ): "c98d5fc347bea2624f55a3b97a62650c6a7efa3e19c9e7d7c4070e892e1e5a92"
}


@functools.cache
def _templates() -> tuple[dict, ...]:
    return tuple(scale.templates())


@functools.cache
def _skus(category: tuple[str, str]) -> list[tuple[dict, dict]]:
    return [
        (rec, sku)
        for rec in _templates()
        if (rec["product_type"], rec["drawing"]["shape"]) == category
        for sku in rec["skus"]
    ]


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0].replace(" ", "_"))
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    checked = len(_skus(category))
    assert checked >= FEWEST[category], (category, checked)
    short = []
    for rec, sku in _skus(category):
        got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((sku["sku"], got))
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


@pytest.mark.parametrize("category", KEPT, ids=lambda c: c[0].replace(" ", "_"))
def test_a_type_that_shares_the_shape_keeps_its_pictures(category):
    assert len(_skus(category)) >= 10
    digest = hashlib.sha256()
    for rec, sku in _skus(category):
        assert "look" not in export.drawing_spec(rec, sku).get("params", {})
        digest.update(_svg(rec, sku).encode())
    assert digest.hexdigest() == KEPT[category]


def test_each_spray_has_a_bottle_and_a_label_of_its_own():
    assert len(SPRAYS) == 9
    bottles, labels = {}, {}
    for category in SPRAYS:
        drawn = _svg(*_skus(category)[0])
        found = re.search(r'<path d="([^"]+)"[^>]*class="bottle"', drawn)
        assert found, f"{category} marks no bottle"
        bottles[category] = found[1]
        # everything drawn on the bottle, its colors left out
        labels[category] = tuple(re.findall(r' d="([^"]+)"', drawn[found.end() :]))
    assert len(set(bottles.values())) == len(set(labels.values())) == len(SPRAYS)


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0].replace(" ", "_"))
def test_the_records_colors_and_label_show(category):
    assert _skus(category)
    for rec, sku in _skus(category):
        drawing, svg = rec["drawing"], _svg(rec, sku)
        bottle = re.search(r'fill="([^"]+)"[^>]*class="bottle"', svg)
        assert bottle and bottle[1] == drawing["base"], rec["title"]
        assert f'fill="{drawing["accent"]}"' in svg, rec["title"]
        for word in (drawing.get("label"), (drawing.get("params") or {}).get("line")):
            assert not word or f">{word}</text>" in svg, (rec["title"], word)


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0].replace(" ", "_"))
def test_every_picture_stays_on_its_sheet_and_clear_of_its_logo(category):
    assert _skus(category)
    for rec, sku in _skus(category):
        assert sheet_extent.overrun(_svg(rec, sku)) == 0, sku["sku"]
        styled = _svg(rec, sku, styled=True)
        assert sheet_extent.overrun(styled) == 0, sku["sku"]
        if house_styles.HOUSE_STYLES[rec["brand"]].mark == house_styles.NO_MARK:
            continue
        top, bottom = _product_rows(styled)
        low, high = _free_rows(rec)
        assert low - SLACK <= top and bottom <= high + SLACK, sku["sku"]


def test_each_size_of_a_spray_has_a_scale_of_its_own():
    lines = {}
    for rec in _templates():
        if rec["drawing"]["shape"] == "trigger_spray":
            sized = {
                float(s["net_volume_ml"]): pack_scale.factor(rec, s) or 1.0
                for s in rec["skus"]
                if "net_volume_ml" in s
            }
            if len(sized) > 1:
                lines[rec["title"]] = [sized[v] for v in sorted(sized)]
    assert len(lines) >= 60
    for title, drawn in lines.items():
        assert drawn == sorted(set(drawn)), (title, drawn)
        assert drawn[0] >= 0.95 and drawn[-1] == 1.0, (title, drawn)


def test_each_spray_has_the_head_and_nozzle_it_is_sold_with():
    heads = {
        look: (
            kit_textured_sprays._SQUARE_HEAD in "".join(drawn),
            "M338,32 L358,32 L358,90 L338,90 Z" in "".join(drawn),  # a foam nozzle's mesh box
        )
        for look, draw in kit_textured_sprays.DRAWINGS.items()
        if (drawn := draw("#3f6fb5", kit.Fill("solid", "#3f6fb5", "#333333"), None))
    }
    assert heads == {
        "window": (False, False),
        "shower": (False, True),
        "oven": (True, True),
        "tap": (False, False),
        "wipe": (False, False),
        "bloom": (False, False),
        "cockpit": (True, False),
        "suds": (True, False),
        "gleam": (False, False),
        "dishes": (False, False),
    }


def test_a_pale_bottle_prints_its_label_in_the_color_of_its_head():
    ink = {
        (base, accent): kit_textured_sprays._print(kit.Fill("solid", base, accent))
        for base, accent in (
            ("#1c7c7d", "#2a2a2e"),
            ("#ffffff", "#4f7a3a"),
            ("#f3e5ab", "#ffffff"),
        )
    }
    assert list(ink.values()) == ["#1c7c7d", "#4f7a3a", kit._shade("#f3e5ab", 0.45)]


def test_a_label_is_white_but_on_a_white_bottle_or_where_its_product_prints_a_dark_one():
    d = "M0,0 L1,1 Z"
    teal, white = kit.Fill("solid", "#1c7c7d", "#4f7a3a"), kit.Fill("solid", "#ffffff", "#4f7a3a")
    grounds = [
        kit_textured_sprays._label(d, teal)[0],
        kit_textured_sprays._label(d, white)[0],
        kit_textured_sprays._label(d, teal, "#23272d")[0],
    ]
    want = ["#ffffff", kit._tint("#4f7a3a", 0.82), "#23272d"]
    assert [re.findall(r' fill="([^"]+)"', g) for g in grounds] == [[w] for w in want]


def test_the_lever_stands_out_from_a_dark_head_and_from_a_light_one():
    lever = {
        color: re.findall(r' fill="([^"]+)"', kit_textured_sprays._head(color, False, False)[0])
        for color in ("#2a2a2e", "#ffffff")
    }
    assert lever == {
        "#2a2a2e": [kit._tint("#2a2a2e", 0.3)],
        "#ffffff": [kit._shade("#ffffff", 0.28)],
    }
