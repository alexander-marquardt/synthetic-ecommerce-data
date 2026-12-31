"""Christmas decorations and trees, ornaments, bulbs, seeds and a bedding plant (#1197).

Nine categories drew a flat motif of :mod:`kit_motifs` or :mod:`kit_decor`: a snowflake in strokes,
a seed packet as a carrot. Every SKU of their built templates is rendered on the plain sheet and
measured with #1129's sweep (``picture_fill_1129.measure``): it fills half the product area, with a
highlight and a shadow, at every size and pack it is sold in. None needs a floor under half.
"""

from __future__ import annotations

import collections
import functools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Bedding Plant", "daisy"): 1,
    ("Bulbs", "tulip"): 8,
    ("Christmas Decoration", "snowflake"): 7,
    ("Christmas Decoration", "star"): 7,
    ("Christmas Tree", "christmas_tree"): 9,
    ("Ornament", "ornament"): 13,
    ("Ornament", "pumpkin"): 1,
    ("Seeds", "carrot"): 1,
    ("Seeds", "pumpkin"): 1,
}


@functools.cache
def _by_category() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        found[rec["product_type"], rec["drawing"]["shape"]].append(rec)
    return found


def _skus(category: tuple[str, str]) -> list[tuple[dict, dict]]:
    found = [(rec, sku) for rec in _by_category()[category] for sku in rec["skus"]]
    assert len(found) >= FEWEST.get(category, 1), (category, len(found))
    return found


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


@pytest.mark.parametrize("category", FEWEST, ids=" ".join)
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    skus = _skus(category)
    short = []
    for rec, sku in skus:
        got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((rec["title"], sku["sku"], got))
    assert short == [], f"{len(short)} of {len(skus)} {category} SKUs: {short[:3]}"
