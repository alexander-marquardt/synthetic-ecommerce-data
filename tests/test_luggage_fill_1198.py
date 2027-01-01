"""Luggage pictures fill half the product area, lit and shaded (gen#1198, slice 1).

The suitcase, the cabin case, the holdall, the weekend bag, the luggage set, the travel organizer
and the neck pillow. Every SKU of every built template that draws one of these shapes is rendered
on the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): it fills half
the product area, with a highlight and a shadow, and no one solid color paints most of it. The
built templates draw only some forms of each shape, so every form a shape draws is measured too."""

from __future__ import annotations

import functools
import itertools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    scale,
    size_ladder,
)

#: The shape each type of the slice draws, and its type.
TYPES = {
    "suitcase": "Suitcase",
    "cabin_case": "Cabin Case",
    "holdall": "Holdall",
    "weekend_bag": "Weekend Bag",
    "luggage_set": "Luggage Set",
    "travel_organizer": "Travel Organizer",
    "neck_pillow": "Neck Pillow",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "suitcase": 150,
    "cabin_case": 30,
    "holdall": 50,
    "weekend_bag": 20,
    "luggage_set": 30,
    "travel_organizer": 25,
    "neck_pillow": 20,
}
FLOOR = 0.50
#: Each form a shape draws: its params and the values each takes.
FORMS: dict[str, dict[str, tuple[str, ...]]] = {
    "suitcase": {
        "size": ("cabin", "medium", "large"), "shell": ("hard", "soft"), "wheels": ("4", "2"),
    },
    "cabin_case": {
        "kind": ("carry-on", "under-seat"), "wheels": ("yes", "no"), "shell": ("hard", "soft"),
    },
    "holdall": {"wheels": ("no", "yes"), "strap": ("yes", "no")},
    "weekend_bag": {"compartments": ("1", "2", "3"), "sleeve": ("no", "yes")},
    "luggage_set": {"pieces": ("2", "3")},
    "travel_organizer": {
        "kind": ("packing cubes", "passport holder", "toiletry roll", "adapter case"),
        "cubes": ("1", "2", "3"),
    },
    "neck_pillow": {"hood": ("no", "yes")},
}  # fmt: skip


def _short(got: pf.Measure) -> bool:
    return got.cover < FLOOR or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [
        r
        for r in scale.templates()
        if r["drawing"]["shape"] == shape and r["product_type"] == TYPES[shape]
    ]


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    templates = _templates(shape)
    assert templates, shape
    for rec in templates:
        assert rec["skus"], f"a {shape} template sells no SKU"
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if _short(got):
                short.append((sku["sku"], got))
    assert checked >= FEWEST[shape], (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _drawn(shape: str, params: dict[str, str]) -> str:
    """``shape`` drawn on the plain sheet with ``params``, over its first built template's
    smallest SKU (the smallest size, where the ladder scales it)."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": rec["drawing"]["params"] | params}}
    sku = min(rec["skus"], key=lambda s: export.drawing_spec(rec, s).get("size_scale") or 1)
    return image_release.render(rec, sku, styled=False).decode()


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    names = list(FORMS[shape])
    forms = list(itertools.product(*(FORMS[shape][n] for n in names)))
    assert forms, f"{shape} has no form to draw"
    short = []
    for values in forms:
        params = dict(zip(names, values, strict=True))
        got = pf.measure(_drawn(shape, params), pf.TURN_AREA)
        if _short(got):
            short.append((params, got))
    assert short == []


@pytest.mark.parametrize("shape", ["suitcase", "holdall"])
def test_a_smaller_size_is_still_drawn_smaller_than_the_largest(shape):
    scales = {
        export.drawing_spec(rec, sku).get("size_scale")
        for rec in _templates(shape)
        for sku in rec["skus"]
    }
    smaller = {s / size_ladder.TOP for s in scales if s is not None and s < size_ladder.TOP}
    assert smaller, f"no {shape} line sells two sizes"
    assert all(0.9 <= f < 1 for f in smaller), sorted(smaller)[:3]
