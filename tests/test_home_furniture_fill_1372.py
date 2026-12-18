"""Home and storage furniture fills its picture: each SKU covers half the product area (#1372).

Slice 1 of gen#1372: the bar stool, office chair and TV unit of ``kit_home_furniture`` and the
shoe storage, wall shelf and storage cabinet of ``kit_storage_furniture``. Every SKU of every
built template that draws one of these shapes is rendered as the plain sheet and measured with
#1129's sweep (``picture_fill_1129.measure``): the share of the product area
(``house_styles.TURN_AREA``) it paints, its highlight and its shadow, as
``tests/test_furniture_fill_1214.py`` does for the furniture #1214 redrew."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

#: The shape each type of slice 1 draws, and the type.
TYPES = {
    "bar_stool": "Bar Stool",
    "office_chair": "Office Chair",
    "tv_stand": "TV Unit",
    "shoe_storage": "Shoe Storage",
    "wall_shelf": "Wall Shelf",
    "storage_cabinet": "Storage Cabinet",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = 200
FLOOR = 0.50
#: A piece that stands on the floor stands on a ground shadow; a wall shelf hangs on the wall.
STANDING = [shape for shape in TYPES if shape != "wall_shelf"]


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    for rec in scale.templates():
        if rec["drawing"]["shape"] != shape or rec["product_type"] != TYPES[shape]:
            continue
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False)
            got = pf.measure(svg, pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST, (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _forms(shape: str) -> list[dict]:
    """One built template of ``shape`` per params it draws."""
    seen: dict[str, dict] = {}
    for rec in scale.templates():
        if rec["drawing"]["shape"] == shape and rec["product_type"] == TYPES[shape]:
            seen.setdefault(repr(sorted((rec["drawing"].get("params") or {}).items())), rec)
    return list(seen.values())


def _id(rec: dict) -> str:
    params = rec["drawing"].get("params") or {}
    return str(rec["drawing"]["shape"]) + "-" + "-".join(params[k] for k in sorted(params))


@pytest.mark.parametrize("rec", [r for shape in STANDING for r in _forms(shape)], ids=_id)
def test_a_standing_piece_stands_on_a_ground_shadow_the_fill_does_not_count(rec):
    svg = image_release.render(rec, rec["skus"][0], styled=False)
    assert b'class="ground"' in svg
    counted = pf.measure(svg, pf.TURN_AREA, skip=()).cover
    assert pf.measure(svg, pf.TURN_AREA).cover < counted, "the shadow shows past the piece"


@pytest.mark.parametrize("rec", _forms("wall_shelf"), ids=_id)
def test_a_wall_shelf_hangs_with_no_ground_shadow(rec):
    """A wall shelf is fixed to a wall: nothing of it stands on the floor."""
    assert b'class="ground"' not in image_release.render(rec, rec["skus"][0], styled=False)
