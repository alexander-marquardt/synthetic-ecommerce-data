"""Appliance and kitchen island pictures fill their frame: half the product area each (#1372).

The fourth round of gen#1372: the cooker hood of ``kit_cooking``, the steam iron, vacuum cleaner
and microwave of ``kit_household_appliances``, and the kitchen island of ``kit_home_furniture``.
Every SKU of every built template that draws one of these shapes is rendered on the plain sheet
and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_bath_decor_fill_1372.py`` does for the second round: it fills half the product area,
with a highlight and a shadow, and no one solid color paints most of it. The built templates draw
only some forms of each shape, so every other combination of its params is drawn and measured
too.

THE FLOOR. A cordless stick vacuum stands about four times as tall as its floor head is wide, so
drawn as tall as the product area it covers about a third of it, as the drinks round holds a wine
bottle at its measured floor; it is held at its measured share less a margin.

A microwave's smaller capacity is drawn smaller (#1127's size rule), so its smallest rung
draws at 0.86 / 0.90 of its largest, as a kettle's does (#1211)."""

from __future__ import annotations

import functools
import itertools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit_home_furniture,
    scale,
    size_ladder,
)

#: The shape each type of the slice draws, and the type.
TYPES = {
    "cooker_hood": "Cooker Hood",
    "steam_iron": "Steam Iron",
    "vacuum_cleaner": "Vacuum Cleaner",
    "microwave": "Microwave",
    "kitchen_island": "Kitchen Island",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = 40
FLOOR = 0.50
#: (shape, kind) -> its named floor, its measured least share less a margin under 0.01.
FLOORS = {("vacuum_cleaner", "cordless stick"): 0.33}
#: Every value of every param each shape draws.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "cooker_hood": {"kind": ("chimney", "integrated"), "width": ("50", "60", "70", "90", "100")},
    "steam_iron": {"kind": ("standard", "cordless", "steam generator", "travel")},
    "vacuum_cleaner": {"kind": ("upright", "cylinder", "cordless stick", "handheld", "robot")},
    "microwave": {"kind": ("solo", "grill", "combination")},
    "kitchen_island": kit_home_furniture.PARAMS["kitchen_island"],
}


def _short(got: pf.Measure, shape: str, kind: str) -> bool:
    floor = FLOORS.get((shape, kind), FLOOR)
    return got.cover < floor or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates() -> list[dict]:
    return list(scale.templates())


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    for rec in _templates():
        if rec["drawing"]["shape"] != shape or rec["product_type"] != TYPES[shape]:
            continue
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            kind = image_release.colorway_drawing(rec, sku)["params"].get("kind", "")
            if _short(got, shape, kind):
                short.append((sku["sku"], got))
    assert checked >= FEWEST, (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _drawn(shape: str, **params: str) -> str:
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template."""
    rec = next(
        r
        for r in _templates()
        if r["drawing"]["shape"] == shape and r["product_type"] == TYPES[shape]
    )
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short = []
    for values in itertools.product(*PARAMS[shape].values()):
        params = dict(zip(PARAMS[shape], values, strict=True))
        got = pf.measure(_drawn(shape, **params), pf.TURN_AREA)
        if _short(got, shape, params.get("kind", "")):
            short.append((params, got))
    assert short == []


def test_a_microwaves_smallest_capacity_draws_near_its_largest():
    assert size_ladder.BOTTOMS["microwave"] == 0.86


def test_a_travel_iron_has_no_cord_and_a_standard_iron_has_one():
    cord = "M30,290 Q6,300 10,346"
    assert cord not in _drawn("steam_iron", kind="travel")
    assert cord in _drawn("steam_iron", kind="standard")
