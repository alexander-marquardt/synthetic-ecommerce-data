"""Plant pictures fill their frame: half the product area each (#1372).

The fifth round of gen#1372: the house plant, the bouquet and the plant food of ``kit_flowers``.
Every SKU of every built template that draws one of these shapes is rendered on the plain sheet
and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_appliances_fill_1372.py`` does for the fourth round: it fills half the product area,
with a highlight and a shadow, and no one solid color paints most of it. The built templates draw
only some forms of each shape, so every other combination of its params is drawn and measured
too."""

from __future__ import annotations

import functools
import itertools
import math
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit_flowers,
    scale,
    size_ladder,
)

#: The shape each type of the slice draws, and the type.
TYPES = {"house_plant": "House Plant", "cut_flowers": "Bouquet", "plant_food": "Plant Food"}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {"house_plant": 100, "cut_flowers": 70, "plant_food": 15}
FLOOR = 0.50
#: Every value of every param each shape draws.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "house_plant": {"kind": kit_flowers.KINDS, "pot": kit_flowers.POTS},
    "cut_flowers": {"flower": kit_flowers.FLOWERS, "pack": kit_flowers.PACKS},
    "plant_food": {"form": kit_flowers.FORMS, "plant": kit_flowers.PLANTS},
}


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
    for rec in _templates(shape):
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if _short(got):
                short.append((sku["sku"], got))
    assert checked >= FEWEST[shape], (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _drawn(shape: str, **params: str) -> str:
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short = []
    for values in itertools.product(*PARAMS[shape].values()):
        params = dict(zip(PARAMS[shape], values, strict=True))
        got = pf.measure(_drawn(shape, **params), pf.TURN_AREA)
        if _short(got):
            short.append((params, got))
    assert short == []


@pytest.mark.parametrize("angle", [0, -45, -135, 180, 120])
@pytest.mark.parametrize("name", ["_leaf", "_heart", "_split_leaf"])
def test_a_leaf_is_lit_on_the_half_that_faces_the_upper_left(name: str, angle: float) -> None:
    size = (100, 40) if name == "_leaf" else (40,)
    leaf = getattr(kit_flowers, name)(0, 0, *size, angle, "#5a8f4a")
    faces = {}
    for color in ("#ffffff", "#000000"):  # the light and the shade, each one half of the leaf
        [area] = re.findall(rf'<path d="M0,0 [CL]([^"]*)"[^>]*fill="{color}"', leaf)
        side = math.copysign(1, float(re.split("[ ,]", area)[1]))
        turn = math.radians(angle)  # the leaf's own side, turned onto the sheet
        faces[color] = side * (math.sin(turn) * 0.5 - math.cos(turn))
    assert faces["#ffffff"] > 0 > faces["#000000"], f"{name} at {angle} is lit from below"


@pytest.mark.parametrize("flower", kit_flowers.FLOWERS)
def test_a_bouquet_holds_twelve_heads_on_a_shadow_and_a_letterbox_ten_in_its_box(
    flower: str,
) -> None:
    bouquet = _drawn("cut_flowers", flower=flower, pack="bouquet")
    letterbox = _drawn("cut_flowers", flower=flower, pack="letterbox")
    assert (bouquet.count('class="bloom"'), letterbox.count('class="bloom"')) == (12, 10)
    assert 'class="ground"' in bouquet
    assert 'class="ground"' not in letterbox, "a letterbox is seen from above"


def test_the_smallest_pot_and_bouquet_are_drawn_a_little_under_the_largest() -> None:
    assert size_ladder.BOTTOMS["house_plant"] == size_ladder.BOTTOMS["cut_flowers"] == 0.86


def test_a_monstera_leaf_is_cut_four_times_a_side() -> None:
    leaf = kit_flowers._split_leaf(0, 0, 50, 0, "#3a7a34")
    sides = re.findall(r'<path d="(M0,0 L[^"]*Z)" fill="#3a7a34"', leaf)
    assert [side.count("L") for side in sides] == [1 + 2 * 4] * 2, "the edge, then two lines a cut"


def test_only_a_pothos_and_a_spider_plant_hang_over_the_pot() -> None:
    hangs = {kind for kind in kit_flowers.KINDS if kit_flowers._trail(kind)}
    assert hangs == {"pothos", "spider plant"}
