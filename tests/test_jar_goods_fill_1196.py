"""Coffee, seasoning, baby food, bath salts, candles, diffusers and storage jars (#1196).

Seven product types drew the one ``jar`` of ``kit``, tinted. Every SKU of their built templates is
rendered on the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_pouches_fill_1194.py`` does: it fills half the product area, with a highlight and a
shadow, at every size and pack it is sold in. None needs a floor under half. The other types of the
shape keep the bytes they had until their own slice of #1196 redraws them and takes its line out of
:data:`KEPT`."""

from __future__ import annotations

import collections
import functools
import hashlib
import sys
from pathlib import Path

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
)

FLOOR = 0.50
#: Product type -> the (products, SKUs) its built templates hold at least, so an emptied type
#: cannot pass unseen.
FEWEST = {
    "Air Freshener": (5, 5),
    "Baby Food": (40, 80),
    "Bath Salts": (4, 4),
    "Coffee": (100, 200),
    "Scented Candle": (45, 50),
    "Seasoning": (9, 16),
    "Storage Jar": (1, 3),
}
#: Another type of the shape -> the digest of its pictures, in the build's order.
KEPT = {
    "Butter & Spreads": "6d986d9b8f49b2afafc6afde83d76f79ec87073aeab3ed8038a7b409aca928ba",
    "Chutney": "8b24474d9ab2e832b252f07dff8e95ae4e77e2646657409f159e6bfb1af67f46",
    "Honey": "96f5f253a1bb314c4c00e2b1b979eb1fdfbda404a96c34a8a24f6aa64d95d095",
    "Jam": "9b6b34f5c7a9e0eca79d2be7e93f185966f5ad2420482b8b8c9f7edc28da72a3",
    "Pickle": "804a7669f4fa58dfba362d55f05bb702e80081790a843019975726832420720c",
    "Sauce": "6ac76eee755d59220647e6b127eebb48e4f101431d7189c90224986c1cdbeae5",
    "Spread": "da4ba7ccd9e33c6f30b9384e7500ad58220cf905f653b045421fe57e50be0453",
    "World Food": "408a2a3ad32b03f02e86a2473813b975ab050d9211e611ac1b5fc021e7456ff9",
}


@functools.cache
def _jars() -> dict[str, list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        if rec["drawing"]["shape"] == "jar":
            found[rec["product_type"]].append(rec)
    return found


def _records(ptype: str) -> list[dict]:
    found = _jars()[ptype]
    assert found, f"no built template is a {ptype} drawn as a jar"
    assert all(rec["skus"] for rec in found), f"a {ptype} holds no SKU"
    return found


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype):
    recs = _records(ptype)
    short, checked = [], 0
    for rec in recs:
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    assert len(recs) >= FEWEST[ptype][0] and checked >= FEWEST[ptype][1], (len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


def test_each_product_has_a_look_and_no_two_types_share_one():
    owners = collections.defaultdict(set)
    for ptype in FEWEST:
        for rec in _records(ptype):
            look = export.drawing_spec(rec, rec["skus"][0]).get("params", {}).get("look")
            owners[look].add(ptype)
    assert None not in owners, owners[None]
    assert {look: types for look, types in owners.items() if len(types) > 1} == {}


@pytest.mark.parametrize("ptype", KEPT)
def test_another_type_of_the_shape_keeps_its_pictures(ptype):
    digest = hashlib.sha256()
    for rec in _records(ptype):
        for sku in rec["skus"]:
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest() == KEPT[ptype]


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_picture_stays_on_the_sheet_and_clear_of_its_logo(ptype):
    checked = 0
    for rec in _records(ptype):
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        top, bottom = house_styles.reach(style, rec["brand"])
        for sku in rec["skus"]:
            assert sheet_extent.overrun(_svg(rec, sku)) == 0, rec["title"]
            svg = _svg(rec, sku, styled=True)
            defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
            product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
            box = sheet_extent.reach(
                f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>'
            )
            assert box is not None, rec["title"]
            assert min(box) >= 0 and max(box) <= kit.SIZE, (rec["title"], box)
            if style.mark != house_styles.NO_MARK:
                assert box[1] >= top - 0.06, (rec["title"], box, top)
                assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
            checked += 1
    assert checked >= FEWEST[ptype][1]
