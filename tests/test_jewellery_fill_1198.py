"""Jewellery and watch pictures fill half the product area, lit and shaded (gen#1198, slice 2).

The hoop, drop and stud earrings, the bangle, the fitness band, the analog and the digital watch
and the cufflinks. Every SKU of every built template that draws one of these shapes is rendered on
the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): it fills half the
product area, with a highlight and a shadow, and no one solid color paints most of it. The built
templates draw only some forms of each shape, so every form a shape draws is measured too, and
each stays inside the product area.

Two forms keep a named floor under half. A hoop is an open ring of wire: drawn as large as the
pair fits, its tube paints 15% (small) to 24% (large) of the area, and the paper shows through the
middle. A bar drop is a slim bar under a stud: 23%."""

from __future__ import annotations

import functools
import itertools
import sys
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    house_styles,
    image_release,
    kit,
    scale,
    sheet_extent,
    size_ladder,
)

#: The shape each type of the slice draws, and its type.
TYPES = {
    "hoop_earrings": "Hoop Earrings",
    "drop_earrings": "Drop Earrings",
    "stud_earrings": "Stud Earrings",
    "bangle": "Bangle",
    "fitness_band": "Fitness Band",
    "analog_watch": "Analog Watch",
    "digital_watch": "Digital Watch",
    "cufflinks": "Cufflinks",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "hoop_earrings": 15,
    "drop_earrings": 15,
    "stud_earrings": 20,
    "bangle": 45,
    "fitness_band": 30,
    "analog_watch": 120,
    "digital_watch": 45,
    "cufflinks": 15,
}
FLOOR = 0.50
#: (shape, form value) -> its named floor: its measured least share less a margin under 0.01.
FLOORS = {
    ("hoop_earrings", "small"): 0.14,
    ("hoop_earrings", "medium"): 0.18,
    ("hoop_earrings", "large"): 0.21,
    ("drop_earrings", "bar"): 0.23,
}
#: Each form a shape draws: its params and the values each takes.
FORMS: dict[str, dict[str, tuple[str, ...]]] = {
    "hoop_earrings": {"size": ("small", "medium", "large"), "band": ("plain", "twisted", "beaded")},
    "drop_earrings": {"drop": ("pearl", "teardrop", "bar")},
    "stud_earrings": {"stud": ("ball", "gem", "pearl", "knot")},
    "bangle": {"style": ("plain", "hammered", "twisted", "stacked")},
    "fitness_band": {"screen": ("heart", "steps", "clock")},
    "analog_watch": {
        "strap": ("leather", "mesh", "fabric", "silicone"), "case": ("steel", "gold", "rose"),
        "dial": ("plain", "chrono", "dive"),
    },
    "digital_watch": {"buttons": ("2", "4")},
    "cufflinks": {"face": ("round", "square", "knot", "stone")},
}  # fmt: skip
#: The defaults a shape draws with when a template leaves a param out.
DEFAULTS = {"hoop_earrings": {"size": "medium"}}


def _floor(shape: str, params: dict[str, str]) -> float:
    values = {**DEFAULTS.get(shape, {}), **params}.values()
    return min([f for (s, v), f in FLOORS.items() if s == shape and v in values], default=FLOOR)


def _short(got: pf.Measure, floor: float) -> bool:
    return got.cover < floor or not got.highlight or not got.shadow or got.flat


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
        floor = _floor(shape, rec["drawing"]["params"])
        assert rec["skus"], f"a {shape} template sells no SKU"
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if _short(got, floor):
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


def _forms(shape: str) -> list[dict[str, str]]:
    names = list(FORMS[shape])
    return [
        dict(zip(names, values, strict=True))
        for values in itertools.product(*(FORMS[shape][n] for n in names))
    ]


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short = []
    forms = _forms(shape)
    assert forms, f"{shape} names no form to draw"
    for params in forms:
        got = pf.measure(_drawn(shape, params), pf.TURN_AREA)
        if _short(got, _floor(shape, params)):
            short.append((params, got))
    assert short == []


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_stays_inside_the_product_area(shape):
    left, top, right, bottom = house_styles.TURN_AREA
    fill = kit.Fill("solid", "#88aacc", "#335577")
    outside = []
    forms = _forms(shape)
    assert forms, f"{shape} names no form to draw"
    for params in forms:
        draw = cast(Callable[..., list[str]], kit.shapes()[shape])
        body = "".join(draw(fill.base, fill, None, **params))
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{body}</svg>')
        assert box is not None, params
        if box[0] < left or box[1] < top or box[2] > right or box[3] > bottom:
            outside.append((params, box))
    assert outside == []


@pytest.mark.parametrize("shape", ["bangle", "fitness_band", "analog_watch", "digital_watch"])
def test_a_smaller_size_is_still_drawn_smaller_than_the_largest(shape):
    scales = {
        export.drawing_spec(rec, sku).get("size_scale")
        for rec in _templates(shape)
        for sku in rec["skus"]
    }
    smaller = {s / size_ladder.TOP for s in scales if s is not None and s < size_ladder.TOP}
    assert smaller, f"no {shape} line sells two sizes"
    assert all(0.9 <= f < 1 for f in smaller), sorted(smaller)[:3]
