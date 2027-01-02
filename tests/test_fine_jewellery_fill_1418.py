"""The anklet, pendant, jewelry set, watch strap, charm, kids' watch and brooch fill half the
product area, lit and shaded (gen#1418, slice A).

Every SKU of every built template is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``). The built templates draw only some forms of each shape, so every
form is drawn too, at the smallest size of its line.
"""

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
    image_release,
    kit,
    kit_jewellery,
    scale,
    sheet_extent,
    size_ladder,
)

#: The shape of each type of the slice, and the SKUs its built templates hold at least.
TYPES = {
    "anklet": ("Anklet", 40),
    "pendant": ("Pendant", 168),
    "jewellery_set": ("Jewellery Set", 38),
    "watch_strap": ("Watch Strap", 108),
    "charm": ("Charm", 44),
    "kids_watch": ("Kids Watch", 26),
    "brooch": ("Brooch", 32),
}
FLOOR = 0.50
STONED = ("garnet", "sapphire", "pearl", "onyx", "clear crystal")
#: Each form a shape draws.
FORMS: dict[str, tuple[dict[str, str], ...]] = {
    "anklet": tuple({"style": s} for s in ("chain", "beaded", "charm", "double")),
    "pendant": (
        *({"charm": c} for c in ("heart", "star", "moon", "cross", "disc", "pearl")),
        *({"charm": "stone", "stone": s} for s in STONED),
    ),
    "jewellery_set": (
        *({"pieces": n, "motif": m} for n in "23" for m in ("plain", "heart", "pearl")),
        *({"pieces": n, "motif": "stone", "stone": s} for n in "23" for s in STONED),
    ),
    "watch_strap": tuple({"material": m} for m in ("leather", "silicone", "fabric", "mesh")),
    "charm": (
        *({"motif": m} for m in ("heart", "star", "moon", "cross", "clover", "paw", "bead")),
        *({"motif": "stone", "stone": s} for s in STONED),
    ),
    "kids_watch": ({"face": "teacher"}, {"face": "digital"}),
    "brooch": (
        *({"motif": m} for m in ("flower", "bee", "bow", "leaf", "pearl")),
        *({"motif": "stone", "stone": s} for s in STONED),
    ),
}
GROUND = re.compile(r'<ellipse class="ground"[^>]*/>')
SHEET = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{}</svg>'


def _short(got: pf.Measure) -> bool:
    return got.cover < FLOOR or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [
        r
        for r in scale.templates()
        if r["drawing"]["shape"] == shape and r["product_type"] == TYPES[shape][0]
    ]


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    skus = [(rec, sku) for rec in _templates(shape) for sku in rec["skus"]]
    assert len(skus) >= TYPES[shape][1], (shape, len(skus))
    short = []
    for rec, sku in skus:
        got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
        if _short(got):
            short.append((sku["sku"], got))
    assert short == [], f"{len(short)} of {len(skus)} {shape} SKUs: {short[:3]}"


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_at_its_smallest_size(shape):
    rec = _templates(shape)[0]
    sku = min(rec["skus"], key=lambda s: export.drawing_spec(rec, s).get("size_scale") or 1)
    assert FORMS[shape], shape
    short = []
    for params in FORMS[shape]:
        own = rec | {"drawing": rec["drawing"] | {"params": params}}
        got = pf.measure(image_release.render(own, sku, styled=False), pf.TURN_AREA)
        if _short(got):
            short.append((params, got))
    assert short == []


@pytest.mark.parametrize("shape", TYPES)
def test_no_form_draws_past_the_product_area(shape):
    fill = kit.Fill("solid", "#d4af37")
    x0, y0, x1, y1 = pf.TURN_AREA
    assert FORMS[shape], shape
    for params in FORMS[shape]:
        parts = GROUND.sub(
            "", "".join(getattr(kit_jewellery, shape)(fill.base, fill, None, **params))
        )
        box = sheet_extent.reach(SHEET.format(parts))
        assert box is not None
        assert box[0] >= x0 and box[1] >= y0 and box[2] <= x1 and box[3] <= y1, (params, box)


@pytest.mark.parametrize("shape", ["anklet", "pendant", "watch_strap"])
def test_a_smaller_size_is_still_drawn_smaller_than_the_largest(shape):
    scales = {
        export.drawing_spec(rec, sku).get("size_scale")
        for rec in _templates(shape)
        for sku in rec["skus"]
    }
    smaller = {s / size_ladder.TOP for s in scales if s is not None and s < size_ladder.TOP}
    assert smaller, f"no {shape} line sells two sizes"
    assert all(0.9 <= f < 1 for f in smaller), sorted(smaller)


def test_a_record_that_says_more_than_its_style_shows_it():
    from synthetic_ecommerce_data.domains.retail import jewellery_looks

    told: dict[str, set[str]] = {}
    for shape in TYPES:
        templates = _templates(shape)
        assert templates, shape
        for rec in templates:
            own = jewellery_looks.params(rec)
            if not own:
                continue
            told.setdefault(rec["product_type"], set()).update(own)
            sku = rec["skus"][0]
            spec = export.drawing_spec(rec, sku)
            assert own.items() <= spec["params"].items(), rec["title"]
            plain = rec | {"title": "", "description": ""}
            assert image_release.render(rec, sku) != image_release.render(plain, sku), rec["title"]
    said = {
        kind: {k for _, own in rows for k in own} for kind, rows in jewellery_looks.SAID.items()
    }
    assert told == said, "each row is said by a product the store sells"
    other = {"product_type": "Necklace", "title": "Necklace with a thin gold tone edge"}
    assert jewellery_looks.params(other) == {}
