"""Gifts, party goods and stickers are drawn textured and fill half the product area (gen#1194).

Every SKU of every built template of each category, at every pack and length it sells, is rendered
on the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_textured_looks_1559.py`` does. No other category draws with these eight shapes."""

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
    film_emblems,
    house_styles,
    image_release,
    scale,
    sheet_extent,
)

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Balloon", "balloon"): 78,
    ("Bunting", "bunting"): 78,
    ("Gift Hamper", "gift_hamper"): 24,
    ("Greeting Card", "greeting_card"): 49,
    ("Money Box", "money_box"): 36,
    ("Mug", "gift_mug"): 132,
    ("Notebook", "notebook"): 79,
    ("Stickers", "sticker_sheet"): 26,
}


@functools.cache
def _templates(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


def _svg(rec: dict, sku: dict) -> str:
    return image_release.render(rec, sku, styled=False).decode()


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    short, checked = [], 0
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or got.flat:  # flat: no highlight, no shadow, or one solid color
                short.append((sku["sku"], got))
    assert checked >= FEWEST[category], (category, checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_no_picture_leaves_its_sheet_or_crosses_its_logo(category):
    """The plain drawing stays on the sheet, and the styled one in the rows its brand's logo and
    a licensed product's licence line leave free (as ``test_product_clear_of_logo_932.py``)."""
    wrong, checked = [], 0
    for rec in _templates(category):
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        head, foot = house_styles.reach(style, rec["brand"])
        if film_emblems.emblem_of_id(rec["product_id"]):
            _, more = film_emblems.licence_band(head, foot)
            head, foot = head + more[0], foot + more[1]
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            past = sheet_extent.overrun(_svg(rec, sku))
            styled = image_release.render(rec, sku).decode()
            defs = "".join(re.findall(r"<defs>.*?</defs>", styled.split('<g class="product"')[0]))
            product = styled[styled.index('<g class="product"') : styled.index('<g class="brand">')]
            box = sheet_extent.reach(
                f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>'
            )
            checked += 1
            assert box is not None, sku["sku"]
            clear = box[1] >= head - 0.06 and box[3] <= house_styles.SIZE - foot + 0.06
            if past or (style.mark != house_styles.NO_MARK and not clear):
                wrong.append((sku["sku"], past, box, head, foot))
    assert checked >= FEWEST[category], (category, checked)
    assert wrong == [], f"{len(wrong)} of {checked}: {wrong[:3]}"


def test_the_shortest_bunting_is_drawn_a_little_smaller_than_the_longest():
    rec = _templates(("Bunting", "bunting"))[0]
    scales = {s["length_m"]: export.drawing_spec(rec, s)["size_scale"] for s in rec["skus"]}
    assert scales == {"3": 0.86, "5": 0.88, "10": 0.9}


@pytest.mark.parametrize("category", [("Notebook", "notebook"), ("Stickers", "sticker_sheet")])
def test_a_licensed_product_prints_its_emblem(category):
    x, y, r = film_emblems.PLACES[category[1]]
    drawn = [rec for rec in _templates(category) if film_emblems.emblem_of_id(rec["product_id"])]
    assert len(drawn) >= 10, category
    for rec in drawn:
        assert f"translate({x:g} {y:g}) scale({r:g})" in _svg(rec, rec["skus"][0]), rec["title"]
