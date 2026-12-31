"""Every coat is drawn textured, as the garment its record describes, over half the area (#1204).

Coat, Jacket and Denim Jacket share the ``coat`` shape, and Peacoat, Raincoat, Trench Coat and
Parka have one each. Every SKU of every built template is rendered on the plain sheet and measured
with #1129's sweep (``picture_fill_1129.measure``), as ``tests/test_textured_looks_1559.py`` does.
None of the seven sells a pack of more than one, so a SKU is a color and a size of a product. The
drawings themselves are held by ``tests/test_coat_drawings_1204.py``."""

from __future__ import annotations

import functools
import re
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
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Coat", "coat"): (160, 2000),
    ("Jacket", "coat"): (16, 130),
    ("Denim Jacket", "coat"): (17, 50),
    ("Peacoat", "peacoat"): (19, 130),
    ("Raincoat", "raincoat"): (21, 170),
    ("Trench Coat", "trench_coat"): (19, 130),
    ("Parka", "parka"): (21, 180),
}


@functools.cache
def _records(ptype: str, shape: str) -> list[dict]:
    found = [
        r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == (ptype, shape)
    ]
    assert found, f"no built template is a {ptype} drawn as {shape}"
    return found


def _all() -> list[dict]:
    found = [r for category in FEWEST for r in _records(*category)]
    assert found, "no built template is a coat"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: many SKUs draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


def _svg(rec: dict, sku: dict | None = None) -> str:
    return image_release.render(rec, sku or rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    recs = _records(*category)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    products, skus = FEWEST[category]
    assert len(recs) >= products and checked >= skus, (category, len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


def test_no_other_type_is_drawn_in_these_shapes():
    """Each of the shapes is redrawn whole, so a type that joined one would change with it."""
    shapes = {shape for _, shape in FEWEST}
    drawn = {
        (r["product_type"], r["drawing"]["shape"])
        for r in scale.templates()
        if r["drawing"]["shape"] in shapes
    }
    assert drawn == set(FEWEST)


def test_the_three_types_of_the_shared_shape_are_three_drawings():
    looks = {}
    for ptype in ("Coat", "Jacket", "Denim Jacket"):
        looks[ptype] = {
            export.drawing_spec(r, r["skus"][0]).get("params", {}).get("look")
            for r in _records(ptype, "coat")
        }
        assert None not in looks[ptype], ptype
    assert len(looks["Coat"]) >= 7, "a trench is no pea coat, and neither is a rain mac"
    assert not looks["Jacket"] & looks["Denim Jacket"]
    assert not looks["Coat"] & (looks["Jacket"] | looks["Denim Jacket"])


@pytest.mark.parametrize(
    ("word", "mark", "fewest"),
    [("Hooded", 'class="hood"', 20), ("Belted", 'class="belt"', 7)],
)
def test_a_hood_or_a_belt_a_title_names_is_drawn(word, mark, fewest):
    named = [r for r in _all() if word in r["title"]]
    assert len(named) >= fewest
    missing = [r["title"] for r in named if mark not in _svg(r)]
    assert missing == []


def test_the_breasting_a_title_names_is_the_columns_of_buttons_drawn():
    seen = {1: 0, 2: 0}
    for rec in _all():
        title = rec["title"].replace("-", " ")
        for words, columns in (("Single Breasted", 1), ("Double Breasted", 2)):
            if words in title:
                xs = set(re.findall(r'<circle class="button" cx="([\d.]+)"', _svg(rec)))
                assert len(xs) == columns, (rec["title"], xs)
                seen[columns] += 1
    assert min(seen.values()) >= 5, seen


def test_a_contrast_hem_is_the_coats_own_hem():
    checked = 0
    for rec in _all():
        detail = rec["drawing"].get("detail") or {}
        if detail.get("part") != "hem":
            continue
        svg = _svg(rec)
        part = svg[: svg.index('data-part="hem"')].rpartition("<")[2]
        assert part.startswith("path ") and f'fill="{detail["color"]}"' in part, rec["title"]
        assert " Q" in part, "the hem's own curve, not a straight band"
        checked += 1
    assert checked >= 20


def test_every_color_is_painted_in_its_own_hex():
    checked = 0
    for rec in _all():
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in {s.get("color"): s for s in rec["skus"]}.values():
            swatch = export.drawing_spec(rec, sku)["swatch"]
            if swatch["pattern"] == "solid":
                assert _svg(rec, sku).count(f'fill="{swatch["hex"]}"') >= 4, (rec["title"], swatch)
                checked += 1
    assert checked >= 400


def test_every_picture_is_clear_of_its_brands_logo_and_stays_on_the_sheet():
    checked = 0
    for rec in _all():
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        largest = max(
            rec["skus"], key=lambda s: export.drawing_spec(rec, s).get("size_scale") or 1.0
        )
        svg = image_release.render(rec, largest).decode()
        x0, y0, x1, y1 = sheet_extent.reach(svg) or (-1, -1, -1, -1)
        assert min(x0, y0) >= 0 and max(x1, y1) <= kit.SIZE, (rec["title"], x0, y0, x1, y1)
        if style.mark == house_styles.NO_MARK:
            continue
        top, bottom = house_styles.reach(style, rec["brand"])
        defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
        product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>')
        assert box is not None
        assert box[1] >= top - 0.06, (rec["title"], box, top)
        assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
        checked += 1
    assert checked >= 200
