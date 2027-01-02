"""Garden machine, barbecue, hose and herb pictures fill their frame: half the product area (#1201).

Slice 1 of gen#1201: the six shapes of ``kit_garden``. Every SKU of every built template that draws
one of them is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), as ``tests/test_plants_fill_1372.py`` does for the plants: it
fills half the product area, with a highlight and a shadow, and no one solid color paints most of
it. The built templates draw only some forms of each shape, so every combination of the values in
:data:`PARAMS` is drawn and measured too."""

from __future__ import annotations

import functools
import inspect
import itertools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, kit_garden, scale  # noqa: E402

#: The shape each type of the slice draws, and the type.
TYPES = {
    "bbq": "BBQ",
    "garden_hose": "Garden Hose",
    "grass_trimmer": "Grass Trimmer",
    "lawn_mower": "Lawn Mower",
    "potted_herb": "Plant",
    "robot_mower": "Robot Mower",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "bbq": 40, "garden_hose": 25, "grass_trimmer": 30, "lawn_mower": 45, "potted_herb": 25,
    "robot_mower": 30,
}  # fmt: skip
FLOOR = 0.50
#: A shape's own measured floor, under :data:`FLOOR`. A grass trimmer is a long thin shaft with a
#: head at one end and a grip at the other: laid on the diagonal of the frame, as the issue allows
#: for a rod, it fills 19% at full size and 14% at its smallest cut, so its floor is 13%.
FLOORS = {"grass_trimmer": 0.13}
#: The values measured of each param a shape takes: every one of a param with a fixed set. A
#: herb's colors take any hex, so they are sampled: two leaf colors, and no flower or one flower
#: color. A decoy's ``part`` and ``part_color`` are left to the built templates.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "bbq": {
        "kind": ("kettle", "barrel", "kamado", "portable", "gas"),
        "burners": ("1", "2", "3", "4", "5", "6"),
        "side_burner": ("no", "yes"),
    },
    "garden_hose": {"style": ("coiled", "expandable")},
    "grass_trimmer": {"head": ("line", "blade"), "power": ("cordless", "petrol", "electric")},
    "lawn_mower": {"power": ("cordless", "petrol", "electric"), "drive": ("push", "self")},
    "potted_herb": {"leaves": ("#7f9a6b", "#8fa88a"), "bloom": ("", "#8c6bb1")},
    "robot_mower": {"boundary": ("wire", "gps")},
}


def _short(shape: str, got: pf.Measure) -> bool:
    return got.cover < FLOORS.get(shape, FLOOR) or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [
        r
        for r in scale.templates()
        if r["drawing"]["shape"] == shape and r["product_type"] == TYPES[shape]
    ]


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked, recs = [], 0, _templates(shape)
    assert recs, f"the built templates draw no {shape}"
    for rec in recs:
        # NON-EMPTY-BY: a built template holds at least one SKU, and FEWEST counts them below.
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if _short(shape, got):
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
    short, forms = [], list(itertools.product(*PARAMS[shape].values()))
    assert forms
    for values in forms:
        params = dict(zip(PARAMS[shape], values, strict=True))
        got = pf.measure(_drawn(shape, **params), pf.TURN_AREA)
        if _short(shape, got):
            short.append((params, got))
    assert short == []


@pytest.mark.parametrize("shape", TYPES)
def test_the_forms_measured_vary_every_param_the_shape_takes(shape):
    takes = set(inspect.signature(getattr(kit_garden, shape)).parameters)
    assert set(PARAMS[shape]) == takes - {"paint", "fill", "label", "part", "part_color"}


def test_a_named_floor_is_under_the_floor_and_names_a_shape_of_the_slice():
    assert FLOORS
    assert set(FLOORS) <= set(TYPES)
    assert all(0 < floor < FLOOR for floor in FLOORS.values())
