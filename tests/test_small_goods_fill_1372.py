"""Small-goods pictures fill the product area as far as the product's real shape lets them (#1372).

The seventh and last round of gen#1372: the shower gel, shave gel and razor cartridges of
``kit_bath_shave``, the brownie tin and brownie mix of ``kit_baking``, the grab adhesive of
``kit_cleaning``, the pliers of ``kit_pliers``, and the sewing machine, knitting needles and
crochet hook of ``kit_sewing_tools``. Every SKU of every built template that draws one of these
is rendered on the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``),
as ``tests/test_bags_fill_1372.py`` does for the sixth round: it fills half the product area, or
the floor named for its form, with a highlight and a shadow, and no one solid color paints most
of it.

THE FLOORS. A product that is long and thin, or two thin handles around open space, cannot paint
half of a near-square area at its real outline, as a toothbrush holds 0.13 under #1207 and a
kitchen knife 0.25 under #1208. Each is drawn as large as the area lets it lie and is held at its
measured floor, with its reason beside it.
"""

from __future__ import annotations

import functools
import itertools
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    scale,
    size_ladder,
)

FLOOR = 0.50
#: shape -> the product type it is held for, and the SKUs its built templates hold at least, so
#: an emptied shape cannot pass unseen.
HELD = {
    "body_wash_bottle": ("Shower Gel", 18),
    "shave_gel_can": ("Shave Gel", 18),
    "razor_cartridge_pack": ("Razor Cartridges", 15),
    "brownie_tin": ("Brownie Tin", 22),
    "brownie_mix": ("Brownie Mix", 28),
    "squeeze_bottle": ("Grab Adhesive", 10),
    "pliers": ("Pliers", 15),
    "sewing_machine": ("Sewing Machine", 22),
    "knitting_needles": ("Knitting Needles", 36),
    "crochet_hook": ("Crochet Hook", 36),
}
#: The param whose value names a shape's form, for the shapes held at a floor by form.
FORM = {"pliers": "jaw", "knitting_needles": "needle_type", "crochet_hook": "handle"}
#: (shape, form) -> its floor: the measured least share of any SKU, less a margin under 0.01.
#: ``None`` is every form of the shape.
FLOORS: dict[tuple[str, str | None], float] = {
    # a 1:3 can under its actuator, drawn as tall as the area: #1207's floor for it
    ("shave_gel_can", None): 0.33,
    # the 1:3 bottle Dish Soap draws: #1213's floor for it
    ("squeeze_bottle", None): 0.33,
    # a line's smaller cartons keep #1151's pack scale; its largest fills half (tested below)
    ("brownie_mix", None): 0.33,
    # two handles spread around open space under a jaw: the jaw's width sets the share
    ("pliers", "combination"): 0.30,
    ("pliers", "long_nose"): 0.27,
    ("pliers", "side_cutter"): 0.27,
    ("pliers", "pump"): 0.31,
    ("pliers", "slip_joint"): 0.28,
    ("pliers", "locking"): 0.33,
    # a needle is many times as long as it is thick, laid corner to corner
    ("knitting_needles", "straight"): 0.17,
    ("knitting_needles", "double pointed"): 0.18,
    ("knitting_needles", "circular"): 0.08,
    # a hook is one thin shaft, laid corner to corner; a soft grip handle is thicker
    ("crochet_hook", "inline"): 0.10,
    ("crochet_hook", "soft grip"): 0.14,
}
#: Every value of every param each redrawn shape draws.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "pliers": {
        "jaw": ("combination", "long_nose", "side_cutter", "pump", "slip_joint", "locking"),
        "size": ("short", "standard", "long"),
    },
    "sewing_machine": {"machine_type": ("mechanical", "computerized", "heavy duty", "mini")},
    "knitting_needles": {
        "needle_type": ("straight", "circular", "double pointed"),
        "material": ("aluminum", "plastic"),
    },
    "crochet_hook": {"handle": ("inline", "soft grip"), "material": ("aluminum", "plastic")},
}
#: The shapes sold in more than one size, each size drawn on the ladder.
SIZED = ("knitting_needles", "crochet_hook")


def _floor(shape: str, params: dict[str, str]) -> float:
    form = params.get(FORM[shape]) if shape in FORM else None
    return FLOORS.get((shape, form), FLOOR)


def _short(got: pf.Measure, floor: float) -> bool:
    return got.cover < floor or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    held = HELD[shape][0]
    return [
        r for r in scale.templates() if r["drawing"]["shape"] == shape and r["product_type"] == held
    ]


def _measured(rec: dict, sku: dict) -> pf.Measure:
    return pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)


@pytest.mark.parametrize("shape", HELD)
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    for rec in _templates(shape):
        for sku in rec["skus"]:
            params = image_release.colorway_drawing(rec, sku).get("params", {})
            got = _measured(rec, sku)
            checked += 1
            if _short(got, _floor(shape, params)):
                short.append((sku["sku"], params, got))
    assert checked >= HELD[shape][1], (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _drawn(shape: str, **params: str) -> str:
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template,
    at that template's first (smallest) size."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("shape", PARAMS)
def test_every_form_fills_its_floor_with_a_highlight_and_a_shadow(shape):
    short = []
    for values in itertools.product(*PARAMS[shape].values()):
        params = dict(zip(PARAMS[shape], values, strict=True))
        got = pf.measure(_drawn(shape, **params), pf.TURN_AREA)
        if _short(got, _floor(shape, params)):
            short.append((params, got))
    assert short == []


@pytest.mark.parametrize("shape", PARAMS)
def test_every_form_lies_on_a_shadow(shape: str) -> None:
    [key, *_] = PARAMS[shape]
    bare = [
        form for form in PARAMS[shape][key] if 'class="ground"' not in _drawn(shape, **{key: form})
    ]
    assert bare == []


def _runs(outline: list[tuple[float, float]], inset: float) -> int:
    """How many pieces of ``outline`` a line along its length crosses, ``inset`` of its thickness
    in from an edge: the most over its two edges. A plain bar is one piece at both."""
    (x0, y0), (x1, y1) = max(itertools.combinations(outline, 2), key=lambda ends: math.dist(*ends))
    length = math.dist((x0, y0), (x1, y1))
    across = [((y - y0) * (x1 - x0) - (x - x0) * (y1 - y0)) / length for x, y in outline]
    low, high = min(across), max(across)
    lines = (low + inset * (high - low), high - inset * (high - low))
    return max(
        sum((a < at) != (b < at) for a, b in itertools.pairwise([*across, across[0]])) // 2
        for at in lines
    )


@pytest.mark.parametrize("handle", PARAMS["crochet_hook"]["handle"])
def test_the_hook_is_cut_into_the_shafts_own_outline(handle: str) -> None:
    """A hook's silhouette has a throat behind its barb. A patch of paper laid on a plain bar
    looks like a label, and shows white on any other ground."""
    root = ET.fromstring(_drawn("crochet_hook", handle=handle, material="aluminum"))
    faces = [el for el in root.iter() if el.get("class") == "lit"]
    [outline] = pf._polygons(faces[0], "path")
    assert _runs(outline, 0.35) == 2
    painted = [el.get("d") for el in root.iter() if el.get("class") != "lit"]
    assert faces[0].get("d") in painted


def test_the_largest_carton_of_every_brownie_mix_fills_half_the_product_area() -> None:
    """The floor of a brownie mix is its smaller cartons' pack scale, never the drawing's."""
    recs = _templates("brownie_mix")
    assert len(recs) >= 10
    for rec in recs:
        most = max(_measured(rec, sku).cover for sku in rec["skus"])
        assert most >= FLOOR, (rec["product_type"], rec["drawing"]["params"], most)


@pytest.mark.parametrize("shape", SIZED)
def test_the_smallest_size_of_a_needle_or_hook_is_drawn_a_little_under_the_largest(shape):
    assert size_ladder.BOTTOMS.get(shape) == 0.86


def test_every_named_floor_is_under_half_and_a_form_the_shape_draws() -> None:
    for (shape, form), floor in FLOORS.items():
        assert floor < FLOOR, (shape, form, floor)
        assert shape in HELD, shape
        if form is not None:
            assert form in PARAMS[shape][FORM[shape]], (shape, form)
