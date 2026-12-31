"""Household cleaners, air fresheners and car care fill half the product area, textured (#1196).

Ten product types share the ``bottle`` shape and are different products, some of them within one
type (an air freshener is a plug-in, an aerosol or a room spray), so ``household_car_looks`` names
a drawing for each. Every SKU of every built template is rendered on the plain sheet and measured
with #1129's sweep (``picture_fill_1129.measure``), as ``tests/test_textured_looks_1559.py`` does.
The other types of the shape take none of these drawings; Foundation, which no open slice of #1196
redraws, is held to the bytes it had."""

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
    household_car_looks,
    image_release,
    kit,
    kit_car_care,
    kit_home_cleaning,
    kit_plastic_bottle,
    pack_scale,
    scale,
    sheet_extent,
)
from test_product_clear_of_logo_932 import SLACK, _free_rows, _product_rows  # noqa: E402

FLOOR = 0.50
#: Product type -> the SKUs its built templates hold at least: an emptied type cannot pass unseen.
FEWEST = {
    "Air Freshener": 3,
    "Bathroom Cleaner": 85,
    "Dish Soap": 2,
    "Floor Cleaner": 140,
    "Glass Cleaner": 3,
    "Kitchen Cleaner": 34,
    "Surface Spray": 1,
    "Car Polish": 40,
    "Car Shampoo": 50,
    "Car Wax": 14,
}
#: A built product -> the look it is drawn with: every look once, and the titles that name another
#: product's words.
DRAWN_AS = {
    "Cherry Blossom Plug-In Diffuser Kit": "wall plug-in",
    "Orange Blossom Air Freshener Aerosol 300ml": "aerosol",
    "Bergamot Room Spray 500ml": "room mist",
    "Citrus Limescale Remover Gel 750ml": "limescale gel",
    "Freshfold Optima Lime Bathroom Cleaner": "bath spray",
    "Dishwasher Rinse Aid": "rinse aid",
    "Pomegranate Dish Soap Pump 400ml": "soap pump",
    "Lemon Floor Cleaner 1L": "floor cleaner",
    "Mint Glass Cleaner Refill 1L": "glass refill",
    "Red Wine Stain Remover": "stain spray",
    "Lemon Window Cleaner Concentrate": "window concentrate",
    "Soapwell Fusion Mint Multi-Surface Cleaner": "kitchen spray",
    "Kitchen Surface Spray": "worktop spray",
    "Glossmere Scratch Remover": "scratch kit",
    "Headlight Line Scratch Remover": "scratch kit",
    "Glossmere Headlight Restorer": "headlight polish",
    "Polishing Compound for Glossmere Pads": "cutting compound",
    "Snow Foam Car Shampoo for Kestrova Foam Lances": "snow foam",
    "Ceramic Coast pH Neutral Car Shampoo": "neutral shampoo",
    "Glossmere Wash and Wax Car Shampoo": "wash and wax",
    "Glossmere Ceramic Car Shampoo": "ceramic shampoo",
    "Liquid Car Wax with Paste-Hard Finish": "liquid wax",
}
FOUNDATION = "ada0b98e872a00aebb3ec2fac6f83a403d4840cb98892674178a2281394a3324"


@functools.cache
def _templates() -> tuple[dict, ...]:
    return tuple(scale.templates())


@functools.cache
def _bottles() -> tuple[dict, ...]:
    """The products of the ten types that are sold in the shape."""
    return tuple(
        r for r in _templates() if r["drawing"]["shape"] == "bottle" and r["product_type"] in FEWEST
    )


def _skus(kind: str) -> list[tuple[dict, dict]]:
    return [(r, s) for r in _bottles() if r["product_type"] == kind for s in r["skus"]]


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


def _look(rec: dict) -> str | None:
    look: str | None = export.drawing_spec(rec, rec["skus"][0]).get("params", {}).get("look")
    return look


@pytest.mark.parametrize("kind", FEWEST, ids=lambda k: k.replace(" ", "_"))
def test_every_sku_is_textured_and_fills_half_the_product_area(kind):
    checked = len(_skus(kind))
    assert checked >= FEWEST[kind], (kind, checked)
    short = []
    for rec, sku in _skus(kind):
        got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((sku["sku"], got))
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_each_product_is_drawn_as_itself():
    drawn = {r["title"]: _look(r) for r in _bottles() if r["title"] in DRAWN_AS}
    assert drawn == DRAWN_AS
    looks = {own for rows in household_car_looks.LOOKS.values() for _, own in rows}
    assert set(DRAWN_AS.values()) == looks == set(household_car_looks.drawings())
    car_care = {
        own for kind in FEWEST if "Car " in kind for _, own in household_car_looks.LOOKS[kind]
    }
    assert set(kit_car_care.DRAWINGS) == car_care
    assert set(kit_home_cleaning.DRAWINGS) == looks - car_care


def test_no_two_looks_share_a_picture_and_no_two_types_a_bottle():
    pictures: dict[str, tuple[str, ...]] = {}
    bottles: dict[str, set[str]] = {}
    for title, look in DRAWN_AS.items():
        rec = next(r for r in _bottles() if r["title"] == title)
        drawn = _svg(rec, rec["skus"][-1])
        pictures[look] = tuple(re.findall(r' d="([^"]+)"', drawn))
        found = re.search(r'<path d="([^"]+)"[^>]*class="bottle"', drawn)
        assert found, f"{look} marks no bottle"
        bottles.setdefault(found[1], set()).add(rec["product_type"])
    assert len(set(pictures.values())) == len(pictures) >= 21
    assert [kinds for kinds in bottles.values() if len(kinds) > 1] == []


@pytest.mark.parametrize("kind", FEWEST, ids=lambda k: k.replace(" ", "_"))
def test_the_records_colors_and_words_show(kind):
    assert _skus(kind)
    for rec, sku in _skus(kind):
        drawing, svg = rec["drawing"], _svg(rec, sku)
        bottle = re.search(r'fill="([^"]+)"[^>]*class="bottle"', svg)
        assert bottle and bottle[1] == drawing["base"], rec["title"]
        assert f'fill="{drawing["accent"]}"' in svg, rec["title"]
        for word in (drawing.get("label"), (drawing.get("params") or {}).get("line")):
            assert not word or f">{word}</text>" in svg, (rec["title"], word)


@pytest.mark.parametrize("kind", FEWEST, ids=lambda k: k.replace(" ", "_"))
def test_every_picture_stays_on_its_sheet_and_clear_of_its_logo(kind):
    assert _skus(kind)
    for rec, sku in _skus(kind):
        assert sheet_extent.overrun(_svg(rec, sku)) == 0, sku["sku"]
        styled = _svg(rec, sku, styled=True)
        assert sheet_extent.overrun(styled) == 0, sku["sku"]
        if house_styles.HOUSE_STYLES[rec["brand"]].mark == house_styles.NO_MARK:
            continue
        top, bottom = _product_rows(styled)
        low, high = _free_rows(rec)
        assert low - SLACK <= top and bottom <= high + SLACK, sku["sku"]


def test_a_bottles_outline_is_its_right_side_and_the_mirror_of_it():
    side = (((30, 20),), ((50, 40), (60, 80)), ((60, 90), (55, 95), (40, 100)))
    assert kit_plastic_bottle.outline(200, (30, 10), side) == (
        "M230,10 L230,20 Q250,40 260,80 C260,90 255,95 240,100 "
        "L160,100 C145,95 140,90 140,80 Q150,40 170,20 L170,10 Z"
    )


def test_a_pale_product_prints_in_a_darker_ink_and_a_near_white_one_has_a_tinted_label():
    deep, pale, white = (
        kit.Fill(base=c, accent="#2f62a8") for c in ("#1d3f6e", "#f3e5ab", "#fcfcfc")
    )
    assert kit_plastic_bottle.printed(deep) == "#1d3f6e"
    assert kit_plastic_bottle.luma(kit_plastic_bottle.printed(pale)) < 190
    box = kit_plastic_bottle.box(0, 0, 10, 10)
    assert 'fill="#ffffff"' in kit_plastic_bottle.sticker(box, pale)[0]
    assert 'fill="#ffffff"' not in kit_plastic_bottle.sticker(box, white)[0]
    assert 'fill="#23272d"' in kit_plastic_bottle.sticker(box, white, "#23272d")[0]


def test_a_trigger_heads_nozzle_stands_off_its_shroud_and_only_a_foam_one_has_a_mesh():
    for color in ("#ffffff", "#2a2a2e"):
        head = kit_plastic_bottle.trigger(color)
        lever = head[0]
        assert f'fill="{color}"' in "".join(head) and f'fill="{color}"' not in lever
        found = re.search(r'fill="(#\w+)"', lever)
        assert found
        tip = kit_plastic_bottle.luma(found[1])
        assert abs(tip - kit_plastic_bottle.luma(color)) > 40
        assert kit_plastic_bottle.STEEL not in "".join(head)
        assert kit_plastic_bottle.STEEL in "".join(kit_plastic_bottle.trigger(color, foam=True))


def test_a_bathroom_spray_has_a_foam_nozzle_and_a_kitchen_one_has_not():
    plain, foam = (kit_plastic_bottle.trigger("#ffffff", foam=f) for f in (False, True))
    mesh = "".join(part for part in foam if part not in plain)
    assert mesh
    drawn = {}
    for kind in ("Bathroom Cleaner", "Kitchen Cleaner"):
        rec = next(r for r in _bottles() if r["product_type"] == kind and "Gel" not in r["title"])
        drawn[kind] = mesh in _svg(rec, rec["skus"][-1])
    assert drawn == {"Bathroom Cleaner": True, "Kitchen Cleaner": False}


def test_the_palm_leaf_of_a_wash_and_wax_is_lit_on_its_left_and_shaded_on_its_right():
    rec = next(r for r in _bottles() if r["title"] == "Glossmere Wash and Wax Car Shampoo")
    fronds = re.findall(
        r'<path d="M222,336 Q[^ ]+ ([\d.]+),[^"]+" fill="([^"]+)"', _svg(rec, rec["skus"][-1])
    )
    assert len(fronds) == 8
    left = {paint for tip, paint in fronds if float(tip) < 222}
    assert left == {kit_plastic_bottle.LEAF}
    assert left.isdisjoint(paint for tip, paint in fronds if float(tip) > 222)


def test_each_size_of_a_line_has_a_scale_of_its_own():
    lines = {}
    for rec in _bottles():
        sized = {
            float(s["net_volume_ml"]): pack_scale.factor(rec, s) or 1.0
            for s in rec["skus"]
            if "net_volume_ml" in s
        }
        if len(sized) > 1:
            lines[rec["product_id"]] = [sized[v] for v in sorted(sized)]
    assert len(lines) >= 150
    for product, drawn in lines.items():
        assert drawn == sorted(set(drawn)), (product, drawn)
        assert drawn[0] >= 0.95 and drawn[-1] == 1.0, (product, drawn)


def test_no_other_product_takes_one_of_these_drawings():
    ours = set(household_car_looks.drawings())
    others = [r for r in _templates() if r["skus"] and r not in _bottles()]
    shared = {r["product_type"] for r in others if r["drawing"]["shape"] == "bottle"}
    assert {"Foundation", "Body Lotion", "Hand Wash", "Shower Gel", "Gin", "Sauce"} <= shared
    assert {r["product_type"] for r in others} >= {"Air Freshener", "Car Wax", "Glass Cleaner"}
    for rec in others:
        assert _look(rec) not in ours, rec["title"]


def test_foundation_keeps_its_pictures():
    recs = [r for r in _templates() if r["product_type"] == "Foundation"]
    assert sum(len(r["skus"]) for r in recs) >= 110
    digest = hashlib.sha256()
    for rec in recs:
        assert rec["skus"], rec["title"]
        for sku in rec["skus"]:
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest() == FOUNDATION
