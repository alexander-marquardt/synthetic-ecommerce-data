"""Pyjamas, jumpers, mugs, baby beakers, aprons, valances, tea towels and wrapping paper are drawn
textured and fill half the product area (#1193).

Each was a flat line drawing of ``kit_surfaces``, and six of them filled 13% to 46% of the product
area. Every SKU of every built template is rendered on the plain sheet and measured with #1129's
sweep, as ``tests/test_textured_looks_1559.py`` does. A Kitchen Roll shares ``wrapping_paper``
and keeps its pictures until its own redraw."""

from __future__ import annotations

import functools
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import export, image_release, scale  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Pyjamas", "pyjamas"): 350,
    ("Jumper", "sweatshirt"): 290,
    ("Mug", "mug"): 100,
    ("Baby Beakers", "mug"): 4,
    ("Apron", "apron"): 50,
    ("Valances", "sheet"): 5,
    ("Tea Towels", "tea_towel"): 25,
    ("Wrapping Paper", "wrapping_paper"): 20,
}
#: The digest of the Kitchen Roll's pictures, in the build's order: it keeps its drawing.
KITCHEN_ROLL = "e54a5afdaa1107f2004bba4471b6c9dc07f037add10197183b1c3ae36a8db5d9"


@functools.cache
def _templates(category: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    assert found, f"no built template is {category}"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: several SKUs of a template draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


def _svg(category: tuple[str, str], title: str) -> str:
    rec = next(r for r in _templates(category) if r["title"] == title)
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    short, checked = [], 0
    for rec in _templates(category):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST[category], (category, checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


def test_a_baby_beaker_is_not_drawn_as_a_mug():
    beaker = _svg(("Baby Beakers", "mug"), "Weaning Beaker")
    mug = _svg(("Mug", "mug"), "Stoneware Mug")
    assert 'class="spout"' in beaker
    assert 'class="spout"' not in mug


@pytest.mark.parametrize(
    ("title", "collar"),
    [
        ("Crew Neck Knit Jumper", "crew"),
        ("Soft Touch V Neck Jumper", "v_neck"),
        ("Fine Gauge Roll Neck Jumper", "roll_neck"),
    ],
)
def test_a_jumper_is_drawn_with_its_own_neckline(title, collar):
    assert f'data-neckline="{collar}"' in _svg(("Jumper", "sweatshirt"), title)


def test_a_jumpers_contrast_hem_colors_its_rib():
    svg = _svg(("Jumper", "sweatshirt"), "Jumper with Blue Hem")
    part = svg[: svg.index('data-part="hem"')].rpartition("<")[2]
    assert part.startswith("path "), part


def test_a_kitchen_roll_keeps_its_pictures():
    digest = hashlib.sha256()
    recs = _templates(("Kitchen Roll", "wrapping_paper"))
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            assert "look" not in export.drawing_spec(rec, sku).get("params", {})
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest() == KITCHEN_ROLL


@pytest.mark.parametrize(
    ("title", "rolled"),
    [
        ("Crew Neck Knit Jumper", False),
        ("Soft Touch V Neck Jumper", False),
        ("Fine Gauge Roll Neck Jumper", True),
    ],
)
def test_only_a_roll_neck_is_folded_over_and_hides_the_back(title, rolled):
    """A roll neck is folded over and closed; a crew or V neck shows the inside of the back."""
    svg = _svg(("Jumper", "sweatshirt"), title)
    assert ('class="neck-fold"' in svg) is rolled
    assert ('class="neck-inside"' in svg) is not rolled
