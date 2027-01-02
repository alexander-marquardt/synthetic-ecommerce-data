"""Tops, tees, shirts, blouses, polos and knitwear are drawn textured and fill half the product
area (gen#1189, slice 3).

Every SKU of every built template of the nine (product type, shape) pairs is rendered on the plain
sheet and measured with #1129's sweep (``picture_fill_1129.measure``). None of them sells a pack of
more than one, so a SKU is a color and a size of a product. The drawings themselves are held by
``tests/test_tops_drawings_1189.py``."""

from __future__ import annotations

import functools
import hashlib
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    build_preview,
    export,
    film_emblems,
    house_styles,
    image_release,
    kit,
    pack_copies,
    scale,
    sheet_extent,
)

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied type cannot
#: pass unseen.
FEWEST = {
    ("Blouse", "blouse"): 450,
    ("Shirt", "blouse"): 1900,
    ("Tee", "tshirt"): 600,
    ("Cardigan", "top"): 1400,
    ("Jumper", "top"): 2800,
    ("Knitted Top", "top"): 900,
    ("Polo Shirt", "top"): 430,
    ("T-Shirt", "top"): 35,
    ("Top", "top"): 4400,
}
#: The T-Shirt's own pictures, as #1561 drew them: the Tee is drawn on the same garment, and must
#: leave them alone.
T_SHIRT = "9b198f2c925316c54c85d85fe59ca2d1ce39e0c3d95f58336be2f885a94b3f67"


@functools.cache
def _records(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


def _all() -> list[dict]:
    found = [r for category in FEWEST for r in _records(category)]
    assert found, "no built template is a top"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: many SKUs draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: f"{c[0]}-{c[1]}".replace(" ", "_"))
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    short, checked = [], 0
    for rec in _records(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            assert pack_copies.count(rec, sku) == 1, "a pack needs its own look at its fill"
            got = _measured(image_release.render(rec, sku, styled=False))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    assert checked >= FEWEST[category], (category, checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


def test_the_t_shirt_keeps_its_pictures():
    digest = hashlib.sha256()
    for rec in _records(("T-Shirt", "tshirt")):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest() == T_SHIRT


def test_every_solid_color_is_painted_in_its_own_hex():
    checked = 0
    for rec in _all():
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in {s.get("color"): s for s in rec["skus"]}.values():
            swatch = export.drawing_spec(rec, sku)["swatch"]
            if swatch and swatch["pattern"] == "solid":
                svg = image_release.render(rec, sku, styled=False).decode()
                assert svg.count(f'fill="{swatch["hex"]}"') >= 3, (rec["title"], swatch)
                checked += 1
    assert checked >= 2000


def test_two_colors_of_a_product_are_two_pictures_of_one_cut():
    """Each color has a picture of its own, and its pieces' outlines are those of the others."""
    checked = 0
    for rec in _all():
        colors = {s.get("color"): s for s in rec["skus"]}
        assert colors, f"{rec['title']} holds no SKU"
        svgs = {_bare(rec, sku) for sku in colors.values()}
        assert len(svgs) == len(colors), rec["title"]
        cuts = {tuple(sorted(set(_OUTLINE.findall(svg)))) for svg in svgs}
        assert len(cuts) == 1 and next(iter(cuts)), rec["title"]
        checked += len(colors) > 1
    assert checked >= 500


#: The outline of a piece of the garment: a path in the kit's heavy ink line.
_OUTLINE = re.compile(rf'<path d="([^"]*)" fill="[^"]*" stroke="{kit.INK}" stroke-width="[23]')


def _bare(rec: dict, sku: dict) -> str:
    """The SKU's drawing at full size, so only its color tells it from another."""
    drawing = {k: v for k, v in export.colorway_drawing(rec, sku).items() if k != "size_scale"}
    return build_preview.drawing_svg(rec | {"drawing": drawing}, styled=False)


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
    assert checked >= 900
