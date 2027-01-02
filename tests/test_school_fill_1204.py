"""Every school garment is drawn textured, over half of the product area (gen#1204, slice 3).

Every SKU of the eight types of ``kit_school``, at every pack it sells, is rendered on the plain
sheet and measured with gen#1129's sweep (``picture_fill_1129.measure``). The drawings themselves
are held by ``tests/test_school_drawings_1204.py``."""

from __future__ import annotations

import collections
import functools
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
    pack_copies,
    scale,
    sheet_extent,
)

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, by the pack they sell, so
#: an emptied type or pack cannot pass unseen.
FEWEST = {
    ("School Trousers", "school_trousers"): {1: 120, 2: 80},
    ("PE Shorts", "pe_shorts"): {1: 90, 2: 90},
    ("School Skirt", "school_skirt"): {1: 190},
    ("School Socks", "school_socks"): {3: 50, 5: 55, 7: 25},
    ("School Pinafore", "school_pinafore"): {1: 190},
    ("School Polo Shirt", "school_polo"): {1: 90, 2: 75, 3: 40},
    ("School Blazer", "school_blazer"): {1: 180},
    ("School Shirt", "school_shirt"): {1: 60, 2: 40, 3: 70},
}


@functools.cache
def _records(ptype: str, shape: str) -> list[dict]:
    found = [
        r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == (ptype, shape)
    ]
    assert found, f"no built template is a {ptype} drawn as {shape}"
    return found


def _all() -> list[dict]:
    return [r for category in FEWEST for r in _records(*category)]


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: many SKUs draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    recs = _records(*category)
    short: list[tuple] = []
    checked: collections.Counter[int] = collections.Counter()
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
            checked[pack_copies.count(rec, sku)] += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    fewest = FEWEST[category]
    assert set(checked) == set(fewest), "a new pack needs a look, and this list"
    assert all(checked[pack] >= n for pack, n in fewest.items()), checked
    assert short == [], f"{len(short)} of {checked.total()} {category} SKUs: {short[:3]}"


def test_no_other_type_is_drawn_in_these_shapes():
    """Each shape is redrawn whole, so a type that joined one would change with it."""
    shapes = {shape for _, shape in FEWEST}
    drawn = {
        (r["product_type"], r["drawing"]["shape"])
        for r in scale.templates()
        if r["drawing"]["shape"] in shapes
    }
    assert drawn == set(FEWEST)


def test_every_pack_shows_its_count():
    checked, records = 0, _all()
    assert records, "the eight types hold no product"
    for rec in records:
        n = pack_copies.count(rec, rec["skus"][0])
        svg = image_release.render(rec, rec["skus"][0]).decode()
        assert svg.count('class="pack-copy"') == (n if n > 1 else 0), rec["title"]
        checked += n > 1
    assert checked >= 40


def test_every_color_is_painted_in_its_own_hex():
    checked, records = 0, _all()
    assert records, "the eight types hold no product"
    for rec in records:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in {s.get("color"): s for s in rec["skus"]}.values():
            swatch = export.drawing_spec(rec, sku)["swatch"]
            assert swatch["pattern"] == "solid", rec["title"]
            svg = image_release.render(rec, sku, styled=False).decode()
            assert svg.count(f'fill="{swatch["hex"]}"') >= 2, (rec["title"], swatch)
            checked += 1
    assert checked >= 180


def test_every_picture_is_clear_of_its_brands_logo_and_stays_on_the_sheet():
    checked, records = 0, _all()
    assert records, "the eight types hold no product"
    for rec in records:
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        largest = max(
            rec["skus"], key=lambda s: export.drawing_spec(rec, s).get("size_scale") or 1.0
        )
        for styled in (True, False):
            svg = image_release.render(rec, largest, styled=styled).decode()
            x0, y0, x1, y1 = sheet_extent.reach(svg) or (-1, -1, -1, -1)
            assert min(x0, y0) >= 0 and max(x1, y1) <= kit.SIZE, (rec["title"], x0, y0, x1, y1)
        if style.mark == house_styles.NO_MARK:
            continue
        svg = image_release.render(rec, largest).decode()
        top, bottom = house_styles.reach(style, rec["brand"])
        head, rest = svg.split('<g class="product"')
        defs = head[head.index("<defs>") :] if "<defs>" in head else ""
        defs = defs[: defs.rfind("</defs>") + 7] if defs else ""
        product = '<g class="product"' + rest[: rest.index('<g class="brand">')]
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>')
        assert box is not None
        assert box[1] >= top - 0.06, (rec["title"], box, top)
        assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
        checked += 1
    assert checked >= 80
