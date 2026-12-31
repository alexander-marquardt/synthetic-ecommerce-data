"""Every jacket is drawn textured, as the garment its record describes, over half the area (#1204).

Every SKU of every built template of the eleven (product type, shape) pairs is rendered on the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``). None of them sells a
pack of more than one, so a SKU is a color and a size of a product. The drawings themselves are
held by ``tests/test_jacket_drawings_1204.py``."""

from __future__ import annotations

import functools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    film_emblems,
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
    ("Puffer Jacket", "puffer"): (28, 160),
    ("Coat", "puffer"): (12, 130),
    ("Jacket", "puffer"): (13, 120),
    ("Gilet", "gilet"): (21, 175),
    ("Bolero", "bolero"): (19, 135),
    ("Utility Jacket", "utility_jacket"): (21, 180),
    ("Windbreaker", "windbreaker"): (21, 180),
    ("Hoodie", "hoodie"): (51, 315),
    ("Shacket", "shacket"): (19, 140),
    ("Jacket", "bomber_jacket"): (11, 95),
    ("Bomber Jacket", "bomber_jacket"): (37, 150),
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
    assert found, "no built template is a jacket"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: many SKUs draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: f"{c[0]}-{c[1]}".replace(" ", "_"))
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


def test_every_color_is_painted_in_its_own_hex():
    checked = 0
    for rec in _all():
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in {s.get("color"): s for s in rec["skus"]}.values():
            swatch = export.drawing_spec(rec, sku)["swatch"]
            if swatch["pattern"] == "solid":
                svg = image_release.render(rec, sku, styled=False).decode()
                assert svg.count(f'fill="{swatch["hex"]}"') >= 3, (rec["title"], swatch)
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
        if film_emblems.emblem_of_id(rec["product_id"]):
            _, (more_top, more_bottom) = film_emblems.licence_band(top, bottom)
            top, bottom = top + more_top, bottom + more_bottom
        defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
        product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>')
        assert box is not None
        assert box[1] >= top - 0.06, (rec["title"], box, top)
        assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
        checked += 1
    assert checked >= 180
