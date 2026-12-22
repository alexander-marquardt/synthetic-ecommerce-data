"""Bag pictures fill their frame: half the product area each (#1372).

The sixth round of gen#1372: the crossbody, shoulder and clutch bags of ``kit_bags``, the messenger,
laptop and belt bags of ``kit_bags_carry``, and the card holder. Every SKU of every built template
that draws one of these shapes is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), as ``tests/test_plants_fill_1372.py`` does for the fifth round: it
fills half the product area, with a highlight and a shadow, and no one solid color paints most of
it. A derived style may swap its material, so every form is drawn and measured in every material
too."""

from __future__ import annotations

import functools
import itertools
import math
import re
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    bag_light,
    details,
    image_release,
    kit,
    kit_bags,
    kit_bags_carry,
    scale,
    size_ladder,
)

FLOOR = 0.50
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "crossbody_bag": 35,
    "shoulder_bag": 35,
    "clutch_bag": 15,
    "messenger_bag": 35,
    "laptop_bag": 50,
    "belt_bag": 15,
    "card_holder": 20,
}
_CARRY = ("leather", "faux leather", "canvas", "nylon")
#: Every value of every param each shape draws.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "crossbody_bag": {"bag_shape": ("saddle", "camera", "satchel"), "material": _CARRY},
    "shoulder_bag": {
        "bag_shape": ("hobo", "baguette", "crescent"),
        "material": ("leather", "faux leather", "suede"),
    },
    "clutch_bag": {
        "bag_shape": ("envelope", "foldover", "frame"),
        "material": ("satin", "velvet", "faux leather"),
    },
    "messenger_bag": {"bag_shape": ("courier", "satchel", "utility"), "material": _CARRY},
    "laptop_bag": {"bag_shape": ("briefcase", "top load", "folio"), "material": _CARRY},
    "belt_bag": {"bag_shape": ("crescent", "box", "pouch"), "material": _CARRY},
    "card_holder": {
        "holder_style": ("slim", "zip", "bifold"),
        "material": ("leather", "faux leather", "suede", "canvas"),
    },
}
#: The shapes sold in more than one size, each size drawn on the ladder.
SIZED = ("crossbody_bag", "shoulder_bag", "messenger_bag", "laptop_bag")


def _short(got: pf.Measure) -> bool:
    return got.cover < FLOOR or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [r for r in scale.templates() if r["drawing"]["shape"] == shape]


@pytest.mark.parametrize("shape", FEWEST)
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
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template,
    at that template's first (smallest) size."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("shape", PARAMS)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short = []
    for values in itertools.product(*PARAMS[shape].values()):
        params = dict(zip(PARAMS[shape], values, strict=True))
        got = pf.measure(_drawn(shape, **params), pf.TURN_AREA)
        if _short(got):
            short.append((params, got))
    assert short == []


@pytest.mark.parametrize("shape", SIZED)
def test_the_smallest_size_of_a_bag_is_drawn_a_little_under_the_largest(shape: str) -> None:
    assert size_ladder.BOTTOMS.get(shape) == 0.86


@pytest.mark.parametrize("shape", PARAMS)
def test_every_form_stands_on_a_shadow(shape: str) -> None:
    [key, *_] = PARAMS[shape]
    bare = [
        form for form in PARAMS[shape][key] if 'class="ground"' not in _drawn(shape, **{key: form})
    ]
    assert bare == []


@pytest.mark.parametrize("draw", [kit_bags.crossbody_bag, kit_bags_carry.messenger_bag])
def test_a_named_strap_is_the_path_every_form_draws(draw: Callable[..., list[str]]) -> None:
    """A "with Red Strap" title colors the strap the picture shows, not one beside it."""
    shape = draw.__name__
    [(path, width)] = details.PARTS[shape]["strap"]["strokes"]
    fill = kit.Fill("solid", "#1f1f22")
    for form in PARAMS[shape]["bag_shape"]:
        drawn = draw(fill.base, fill, None, bag_shape=form)
        assert [el for el in drawn if f'd="{path}"' in el and f'stroke-width="{width:g}"' in el]


def test_a_named_belt_lies_on_the_belt_either_side_of_its_buckle() -> None:
    pairs = re.findall(r"([-\d.]+),([-\d.]+)", kit_bags_carry._BELT)
    hull = [(float(x), float(y)) for x, y in pairs]
    belt = [bag_light._on_curve(hull, i / 400) for i in range(401)]
    left, right = (bag_light.points(d) for d, _ in details.PARTS["belt_bag"]["strap"]["strokes"])
    assert left[0] == belt[0] and right[0] == belt[-1]
    assert left[-1][0] < 200 < right[-1][0], "each half stops at the buckle"
    for x, y in left + right:
        off = min(math.dist((x, y), p) for p in belt)
        assert off < 1.5, (x, y, off)


def test_an_outline_is_read_as_its_corners_and_the_points_along_its_curves() -> None:
    assert bag_light.points("M0,0 L10,0 L10,-5.5 Z") == [(0, 0), (10, 0), (10, -5.5)]
    quad = bag_light.points("M0,0 Q10,0 10,10 Z")
    assert len(quad) == 1 + bag_light.STEPS and quad[-1] == (10, 10)
    assert quad[bag_light.STEPS // 2] == pytest.approx((7.5, 2.5))
    cubic = bag_light.points("M0,0 C0,8 8,8 8,0 Z")
    assert len(cubic) == 1 + bag_light.STEPS and cubic[-1] == (8, 0)
    assert cubic[bag_light.STEPS // 2] == pytest.approx((4, 6))


def test_an_outline_with_half_a_point_is_refused() -> None:
    with pytest.raises(ValueError, match="zip"):
        bag_light.points("M0,0 L10,0 L10 Z")


@pytest.mark.parametrize(
    ("axis", "low", "high", "box"),
    [
        (0, 0.0, 0.25, (0, 0, 25, 40)),
        (0, 0.75, 1.0, (75, 0, 100, 40)),
        (1, 0.5, 1.0, (0, 20, 100, 40)),
    ],
)
def test_a_band_of_light_is_the_share_of_the_outline_it_names(axis, low, high, box) -> None:
    band = bag_light.points(bag_light.cut([(0, 0), (100, 0), (100, 40), (0, 40)], axis, low, high))
    xs, ys = zip(*band, strict=True)
    assert (min(xs), min(ys), max(xs), max(ys)) == box


def test_a_band_of_light_ends_at_a_slanted_bags_own_edge() -> None:
    band = bag_light.points(bag_light.cut([(0, 0), (100, 0), (50, 100)], 1, 0.5, 1.0))
    assert sorted(band) == [(25, 50), (50, 100), (75, 50)]
