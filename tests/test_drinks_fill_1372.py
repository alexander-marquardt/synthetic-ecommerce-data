"""Drink pictures fill the product area as far as the container's real shape lets them (#1372).

The third round of gen#1372: the wine bottles of ``kit_drinks`` (Champagne, Fortified Wine,
Wine), the beers of ``kit_beer`` (Cider, Perry, Beer) and the soft drinks of ``kit_soft_drinks``
(Ginger Beer, Root Beer, and Soft Drink, which draws the same shape). Every SKU of every built
template is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), as ``tests/test_bath_decor_fill_1372.py`` does for the second
round: it fills half the product area, or the floor named for its container, with a highlight
and a shadow, and no one solid color paints most of it.

THE FLOORS. A single bottle or tall can is drawn as tall as the product area and at its real
proportions, so its width, not its size, sets what it covers: a wine bottle stands about four
times as tall as it is wide and covers under a quarter of the area, as Dish Soap's 1:3 bottle
holds 0.33 under #1213. Each is held at its measured floor, keyed by the shape, the container
and its content in ml; a smaller size of a line keeps the step down of #1127's size rule. A
330ml can and every multipack are held at half the area."""

from __future__ import annotations

import functools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit_beer,
    kit_drinks,
    kit_soft_drinks,
    scale,
)

#: The types of the slice, by the shape each draws.
TYPES = {
    "wine_bottle": ("Champagne", "Fortified Wine", "Wine"),
    "beer": ("Cider", "Perry", "Beer"),
    "soft_drink": ("Ginger Beer", "Root Beer", "Soft Drink"),
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = 300
FLOOR = 0.50
#: (shape, container, ml) -> its floor, each its measured least share less a margin under 0.01.
#: The reason for each: the container's real width over its height, drawn as tall as the area.
FLOORS = {
    # a wine bottle is about 1:4 and its neck a third of its height; a smaller size steps down
    ("wine_bottle", "bordeaux", 375.0): 0.14,
    ("wine_bottle", "bordeaux", 500.0): 0.15,
    ("wine_bottle", "bordeaux", 750.0): 0.17,
    ("wine_bottle", "bordeaux", 1000.0): 0.20,
    ("wine_bottle", "bordeaux", 1500.0): 0.22,
    ("wine_bottle", "burgundy", 375.0): 0.16,
    ("wine_bottle", "burgundy", 750.0): 0.18,
    ("wine_bottle", "burgundy", 1500.0): 0.23,
    ("wine_bottle", "sparkling", 200.0): 0.19,
    ("wine_bottle", "sparkling", 375.0): 0.15,
    ("wine_bottle", "sparkling", 750.0): 0.17,
    ("wine_bottle", "sparkling", 1500.0): 0.20,
    # a long-necked beer bottle is about 1:3.2
    ("beer", "bottle", 330.0): 0.18,
    ("beer", "bottle", 500.0): 0.18,
    ("beer", "bottle", 750.0): 0.22,
    # a cider's 2L PET bottle is about 1:3.2
    ("beer", "pet", 2000.0): 0.24,
    # a 440ml can is 148 by 66 mm, 1:2.2
    ("beer", "can", 440.0): 0.39,
    # a small glass bottle of ginger beer is about 1:3.6
    ("soft_drink", "glass", 200.0): 0.15,
    ("soft_drink", "glass", 330.0): 0.16,
    # a PET bottle is about 1:3.4; a 500ml beside a 1.5L steps down, and both step down once
    # more beside the 2L of a cola brand (#1462)
    ("soft_drink", "pet", 500.0): 0.17,
    ("soft_drink", "pet", 1000.0): 0.21,
    ("soft_drink", "pet", 1500.0): 0.21,
    ("soft_drink", "pet", 2000.0): 0.24,
}


def _container(shape: str, params: dict[str, str]) -> tuple[str, int, float]:
    """``(container, count, ml)`` of one SKU's drawing params, as the shape's code reads them."""
    if shape == "wine_bottle":
        style = kit_drinks.STYLES[params.get("wine", "red")]
        return style.form, 1, kit_drinks.millilitres(params.get("pack_size", "750ml"))
    pack = kit_drinks.pack_of(params.get("pack_size", ""), params.get("net_volume_ml", ""))
    if shape == "beer":
        return kit_beer.container(pack or "330ml", params.get("sold_in", "can"))
    return kit_soft_drinks.container(pack or "500ml", params.get("small", "can"))


def _floor(shape: str, params: dict[str, str]) -> float:
    form, n, ml = _container(shape, params)
    return FLOOR if n > 1 else FLOORS.get((shape, form, ml), FLOOR)


@functools.cache
def _templates() -> list[dict]:
    return list(scale.templates())


def _skus(shape: str):
    for rec in _templates():
        if rec["drawing"]["shape"] == shape and rec["product_type"] in TYPES[shape]:
            for sku in rec["skus"]:
                yield rec, sku


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    for rec, sku in _skus(shape):
        params = image_release.colorway_drawing(rec, sku)["params"]
        got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
        checked += 1
        if got.cover < _floor(shape, params) or not got.highlight or not got.shadow or got.flat:
            short.append((sku["sku"], _container(shape, params), got))
    assert checked >= FEWEST, (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def test_every_named_floor_is_under_half_and_a_container_the_templates_draw():
    drawn = {
        (shape, *_container(shape, image_release.colorway_drawing(rec, sku)["params"])[::2])
        for shape in TYPES
        for rec, sku in _skus(shape)
    }
    for key, floor in FLOORS.items():
        assert floor < FLOOR, (key, floor)
        assert key in drawn, key
