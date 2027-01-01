"""Car air fresheners, microfiber towels, wash mitts, washer fluid, phone mounts, seat covers,
steering wheel covers and sun shades are drawn textured and fill half the product area (#1206).

Every SKU of their built templates is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), at every size and pack it is sold in. None needs a floor under
half. Motor Oil and Coolant share the washer fluid's ``fluid_jug`` and keep the bytes they had."""

from __future__ import annotations

import collections
import functools
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Car Air Freshener", "air_freshener"): (65, 108),
    ("Microfiber Towel", "microfiber_towel"): (11, 122),
    ("Wash Mitt", "wash_mitt"): (8, 28),
    ("Windshield Washer Fluid", "fluid_jug"): (18, 54),
    ("Phone Mount", "phone_mount"): (32, 64),
    ("Seat Cover", "seat_cover"): (23, 225),
    ("Steering Wheel Cover", "steering_wheel_cover"): (14, 148),
    ("Sun Shade", "sun_shade"): (17, 45),
}


@functools.cache
def _products() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        found[rec["product_type"], rec["drawing"]["shape"]].append(rec)
    return found


def _records(ptype: str, shape: str) -> list[dict]:
    found = _products()[ptype, shape]
    assert found, f"no built template is a {ptype} drawn as a {shape}"
    assert all(rec["skus"] for rec in found), f"a {ptype} holds no SKU"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: several SKUs of a product draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype, shape):
    recs = _records(ptype, shape)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    fewest = FEWEST[ptype, shape]
    assert len(recs) >= fewest[0] and checked >= fewest[1], (len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


#: The other types of the shape -> the first 40 digits of the digest of their pictures.
KEPT = {
    "Motor Oil": "cc2f6db5811c882b72bf69e558f82c4f1f3725e0",
    "Coolant": "3900e9bebe4b5a308e76e5e912ee1d590e0519e3",
}


@pytest.mark.parametrize("ptype", KEPT)
def test_another_fluid_sold_in_the_jug_keeps_its_pictures(ptype):
    digest = hashlib.sha256()
    for rec in _records(ptype, "fluid_jug"):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest()[:40] == KEPT[ptype]
