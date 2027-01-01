"""Bouquets, Christmas puddings, panettones, earrings, face powder, highlighter and gel socks are
drawn textured and fill half of the product area (gen#1192).

Each was a flat line drawing that filled 30% to 44% of the product area. Every SKU of every built
template is rendered on the plain sheet and measured with #1129's sweep. None of them is sold in
packs or in sizes."""

from __future__ import annotations

import functools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Bouquet", "bouquet"): 5,
    ("Christmas Pudding", "pudding"): 1,
    ("Earrings", "earrings"): 4,
    ("Face Powder", "compact"): 1,
    ("Foot Cream", "socks"): 1,
    ("Highlighter", "compact"): 1,
    ("Panettone", "panettone"): 1,
}
FLOOR = 0.50


@functools.cache
def _pictures(category: tuple[str, str]) -> tuple[tuple[dict, dict, bytes], ...]:
    recs = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    return tuple((r, s, image_release.render(r, s, styled=False)) for r in recs for s in r["skus"])


@functools.cache
def _measured(svg: bytes, box: pf.Box) -> pf.Measure:
    return pf.measure(svg, box)


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category: tuple[str, str]) -> None:
    pictures = _pictures(category)
    assert len(pictures) >= FEWEST[category], (category, len(pictures))
    short = []
    for rec, sku, svg in pictures:
        got = _measured(svg, pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((rec["title"], sku["sku"], got))
    assert short == [], f"{len(short)} of {len(pictures)} {category} SKUs: {short[:3]}"
