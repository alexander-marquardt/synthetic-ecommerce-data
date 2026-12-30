"""Large appliances are drawn as lit, shaded products, not flat outlines (gen#1549, slice 1).

Every SKU of every built template that draws a fridge, a freezer or a dishwasher is rendered on
the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): it is textured,
with a highlight and a shadow, and fills half the product area. The sweep reads a drawing as a
whole, so the parts that make it look real are held by their own class in the drawing.
"""

from __future__ import annotations

import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, kit, scale  # noqa: E402

#: The shape each type of the slice draws, and the type.
TYPES = {"fridge": "Fridge & Freezer", "dishwasher": "Dishwasher"}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = 200
FLOOR = 0.50
#: (shape, kind) -> the doors, lids and drawer fronts it opens by.
FRONTS = {
    ("fridge", "fridge_freezer_7030"): 2,
    ("fridge", "fridge_freezer_5050"): 2,
    ("fridge", "side_by_side"): 2,
    ("fridge", "under_counter"): 1,
    ("fridge", "larder"): 1,
    ("fridge", "chest"): 1,
    ("fridge", "upright_freezer"): 5,
    ("fridge", "integrated"): 1,
    ("dishwasher", "full"): 1,
    ("dishwasher", "slim"): 1,
    ("dishwasher", "integrated"): 1,
    ("dishwasher", "tabletop"): 1,
}
STEEL, WHITE, BLACK, RED = "#c3c8cc", "#f4f1ea", "#2d2d33", "#c0392b"


@functools.cache
def _templates() -> list[dict]:
    return list(scale.templates())


def _drawn(shape: str, kind: str, color: str = WHITE) -> str:
    fill = kit.Fill("solid", color, color)
    return "".join(kit.shapes()[shape](color, fill, None, kind=kind))


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_is_textured_and_fills_half_the_product_area(shape: str) -> None:
    short, kinds, checked = [], set(), 0
    for rec in _templates():
        if rec["drawing"]["shape"] != shape or rec["product_type"] != TYPES[shape]:
            continue
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            kinds.add(image_release.colorway_drawing(rec, sku)["params"]["kind"])
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST, (shape, checked)
    assert kinds == {k for s, k in FRONTS if s == shape}
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


@pytest.mark.parametrize(("shape", "kind"), FRONTS)
def test_each_form_shows_its_own_doors_or_drawers(shape: str, kind: str) -> None:
    assert _drawn(shape, kind).count('class="front"') == FRONTS[shape, kind]


@pytest.mark.parametrize(("shape", "kind"), FRONTS)
def test_only_a_steel_finish_is_brushed(shape: str, kind: str) -> None:
    brushed = {c for c in (STEEL, WHITE, BLACK, RED) if 'class="brushed"' in _drawn(shape, kind, c)}
    assert brushed == {STEEL}


@pytest.mark.parametrize(("shape", "kind"), FRONTS)
def test_every_gradient_a_drawing_paints_with_is_defined_in_it(shape: str, kind: str) -> None:
    svg = _drawn(shape, kind)
    used = set(re.findall(r"url\(#([^)]+)\)", svg))
    assert used
    assert used <= set(re.findall(r'<linearGradient id="([^"]+)"', svg))


def test_a_slimline_dishwasher_is_narrower_than_a_full_size_one() -> None:
    def width(kind: str) -> float:
        return float(
            re.findall(r'class="front"[^>]* width="([\d.]+)"', _drawn("dishwasher", kind))[0]
        )

    assert width("slim") < 0.85 * width("full")
