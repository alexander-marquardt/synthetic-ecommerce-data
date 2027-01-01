"""Learning toys and craft kits are drawn lit, shaded and large (gen#1548, slice 3).

The learning toy (an activity cube, a shape sorter, a learning tablet and a counting abacus), the
craft tub (beads, mosaic tiles, gems and pom-poms) and the craft kit (painting, beads, slime,
knitting and coloring) were flat line drawings, and four of their kinds filled under half of the
product area. Every SKU of the built templates is drawn here and read with the sweep that called
them flat (``picture_fill_1129.measure``): a highlight, a shadow and at least half of the product
area, and nothing painted past it. A kit sells at one pack, and its piece counts share one picture,
so each SKU is each pack sold.
"""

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
    image_release,
    scale,
)

FLOOR = 0.50
#: The kinds each shape is sold in. A floor: a kind the catalog adds later is measured all the same.
SOLD = {
    "learning_toy": {"activity cube", "shape sorter", "learning tablet", "counting abacus"},
    "craft_tub": {"bead kit", "mosaic kit", "gem art kit", "pom-pom kit"},
    "craft_kit": {"painting", "bead", "slime", "knitting", "coloring"},
}
KINDS = [(shape, kind) for shape in SOLD for kind in sorted(SOLD[shape])]


@functools.cache
def _pictures() -> dict[tuple[str, str], dict[str, str]]:
    """Each picture of each (shape, kind) on the plain sheet, and one SKU that is sold with it."""
    out: dict[tuple[str, str], dict[str, str]] = collections.defaultdict(dict)
    for rec in scale.templates():
        if rec["drawing"]["shape"] not in SOLD:
            continue
        for sku in rec["skus"]:
            drawing = export.drawing_spec(rec, sku)["drawing"]
            svg = image_release.render(rec, sku, styled=False)
            kind = (drawing.get("params") or {}).get("kind", "")
            out[drawing["shape"], kind][svg] = sku["sku"]
    return out


def test_every_kind_sold_is_held() -> None:
    assert set(KINDS) <= set(_pictures())


@pytest.mark.parametrize("shape, kind", KINDS)
def test_every_sku_is_lit_shaded_and_fills_half_the_product_area(shape: str, kind: str) -> None:
    pictures = _pictures()[shape, kind]
    assert pictures, f"the catalog sells no {kind} drawn by {shape}"
    short = []
    for svg, sku in pictures.items():
        got = pf.measure(svg, pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((sku, got))
    assert short == []
