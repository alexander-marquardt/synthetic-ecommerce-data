"""Names that hold a without word: two brands and three product lines (gen#1293).

elastic/prism-retail-and-industrial-old#2285's name policy steps aside for a product whose own name
holds ``without`` or ``no``; these are the products it steps aside for. The expected names are
written out here, not read from the rows module, so dropping a brand, a line or a department fails
this file. The counts are taken over :func:`scale.templates`.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import export, house_styles, scale
from synthetic_ecommerce_data.domains.retail import without_word_rows as ww

ROOT = Path(__file__).resolve().parents[1]

#: brand -> the department its products are in (the name is the ``brand`` field).
BRANDS = {"Without the Pig": "Food & Drink", "Without You": "Clothing"}
#: line -> the department its products are in (the name is the title and ``product_line``).
LINES = {
    "No Hammer Needed": "Home",
    "Without a Crease": "Clothing",
    "Without the Buzz": "Food & Drink",
}
#: Several products each, so a ranking among them shows.
AT_LEAST = 3


@pytest.fixture(scope="module")
def named() -> list[dict]:
    """The templates whose brand or product line is one of the names."""
    return [r for r in scale.templates() if r["brand"] in BRANDS or r.get("product_line") in LINES]


def test_the_five_names_are_the_ones_pinned():
    assert (set(ww.BRANDS), set(ww.LINES)) == (set(BRANDS), set(LINES))


@pytest.mark.parametrize("brand", sorted(BRANDS))
def test_each_brand_sells_several_products_of_several_skus(named, brand):
    """Claim: each without brand sells >= 3 products in its department, each in >= 2 SKUs, under
    the ``brand`` field R&I's BRAND vocabulary is built from."""
    mine = [r for r in named if r["brand"] == brand]
    assert len(mine) >= AT_LEAST, [r["title"] for r in mine]
    assert {r["department"][0] for r in mine} == {BRANDS[brand]}
    assert all(len(r["skus"]) >= 2 for r in mine), [(r["title"], len(r["skus"])) for r in mine]
    assert all(r["title"].startswith(brand) for r in mine)


@pytest.mark.parametrize("line", sorted(LINES))
def test_each_line_is_in_the_title_and_its_own_field(named, line):
    """Claim: each without or no line names >= 3 products of >= 2 SKUs whose title holds it right
    after the brand (so the line does not read as a second brand, gen#664) and whose
    ``product_line`` (exported as ``series``) is it."""
    mine = [r for r in named if r.get("product_line") == line]
    assert len(mine) >= AT_LEAST, [r["title"] for r in mine]
    assert {r["department"][0] for r in mine} == {LINES[line]}
    assert all(r["title"].startswith(f"{r['brand']} {line} ") for r in mine)
    assert all(len(r["skus"]) >= 2 for r in mine)
    assert {export.standard_document(r)["series"] for r in mine} == {line}


def test_each_brand_draws_its_own_house_style():
    for brand in BRANDS:
        assert brand in house_styles.HOUSE_STYLES, brand


def test_the_docs_table_is_the_rows():
    text = (ROOT / "docs" / "retail-without-word-names.md").read_text()
    body = text.split(ww.DOCS_BEGIN, 1)[1].split(ww.DOCS_END, 1)[0].strip()
    assert body == ww.table()


#: The net volumes (ml) each No Hammer Needed adhesive is sold in: a small tube, a tube and a
#: cartridge, so the Grab Adhesive type's "Net volume" facet has three options (gen#347).
HAMMER_VOLUMES = {40.0, 75.0, 290.0}


def test_each_hammer_adhesive_comes_in_three_net_volumes(named):
    """Claim: every No Hammer Needed adhesive offers the small tube, the tube and the cartridge,
    so its type clears the catalogue's three-volume guard (tests/test_retail_net_volume_347.py)."""
    mine = [r for r in named if r.get("product_line") == "No Hammer Needed"]
    assert mine
    for r in mine:
        doc = export.standard_document(r)
        entries = (e for v in doc["variants"] for e in v["attributes"])
        held = {float(e["value"]) for e in entries if e["key"] == "net_volume"}
        assert held == HAMMER_VOLUMES, (r["title"], sorted(held))
