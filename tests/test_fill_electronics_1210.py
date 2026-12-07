"""Electronics and office products fill their picture: each SKU covers half its area (#1210).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow, and whether
one solid color paints most of it (flat). Slice 1 holds ``kit_audio``, ``kit_gaming`` and
``kit_gadgets``: docs/retail-prototype/electronics-fill-1210.md."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

#: Each (product type, shape) of the issue's list this test holds, and the fewest SKUs the
#: built templates hold of it, so an emptied type cannot pass unseen.
TYPES = {
    ("Portable Speaker", "portable_speaker"): 100,
    ("Headphones", "headphones"): 50,
    ("Soundbar", "soundbar"): 50,
    ("Gaming Headset", "gaming_headset"): 50,
    ("Game Console", "game_console"): 32,
    ("Game Controller", "game_controller"): 50,
    ("Webcam", "webcam"): 50,
    ("Smartwatch", "smartwatch"): 50,
    ("Power Bank", "power_bank"): 50,
}
FLOOR = 0.50
#: The named exceptions, each at its measured floor (none yet).
FLOORS: dict[tuple[str, str], float] = {}


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    floor = FLOORS.get(pair, FLOOR)
    short, checked = [], 0
    for rec in scale.templates():
        if rec["product_type"] != kind or rec["drawing"]["shape"] != shape:
            continue
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], floor, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_an_exception_names_a_type_the_catalogue_sells():
    sold = {(rec["product_type"], rec["drawing"]["shape"]) for rec in scale.templates()}
    assert set(FLOORS) <= sold
