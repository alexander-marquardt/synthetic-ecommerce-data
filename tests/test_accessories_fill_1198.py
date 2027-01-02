"""Bags, umbrellas and jewellery fill half the product area, lit and shaded (gen#1198, slice 3).

The handbag, the tote bag, the purse, the umbrella, the necklace, the bracelet and the ring. Every
SKU of every built template that draws one of these shapes is rendered on the plain sheet and
measured with #1129's sweep (``picture_fill_1129.measure``): it fills half the product area, with a
highlight and a shadow, and no one solid color paints most of it. The built templates draw only
some forms of each shape, so every form a shape draws is measured too, and each stays inside the
product area.

Some forms keep a named floor under half, each a thin product drawn as large as the frame holds:
a furled umbrella is a slim rod laid diagonally, and a chain, a beaded or a charm bracelet and a
pendant, a chain or a layered necklace are open loops of links or beads, so the paper shows
through the middle."""

from __future__ import annotations

import functools
import itertools
import sys
from collections.abc import Callable
from pathlib import Path
from typing import cast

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
    size_ladder,
)

#: The shape each type of the slice draws, and its type.
TYPES = {
    "handbag": "Handbag",
    "tote_bag": "Tote Bag",
    "purse": "Purse",
    "umbrella": "Umbrella",
    "necklace": "Necklace",
    "bracelet": "Bracelet",
    "ring": "Ring",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "handbag": 50,
    "tote_bag": 30,
    "purse": 20,
    "umbrella": 30,
    "necklace": 30,
    "bracelet": 40,
    "ring": 50,
}
FLOOR = 0.50
#: (shape, form value) -> its named floor: its measured least share less a margin under 0.01.
FLOORS = {
    ("umbrella", "closed"): 0.18,
    ("necklace", "pendant"): 0.14,
    ("necklace", "chain"): 0.12,
    ("necklace", "layered"): 0.15,
    ("bracelet", "chain"): 0.10,
    ("bracelet", "beaded"): 0.30,
    ("bracelet", "charm"): 0.13,
}
#: Each form a shape draws: its params and the values each takes.
FORMS: dict[str, dict[str, tuple[str, ...]]] = {
    "handbag": {
        "style": ("shoulder", "crossbody", "top handle", "clutch", "bucket"),
        "flap": ("flap", "open"), "strap": ("leather", "chain", "adjustable"),
    },
    "tote_bag": {"gusset": ("flat", "standard", "wide"), "pocket": ("no", "yes")},
    "purse": {
        "type": ("coin", "card", "wallet"), "closure": ("zip", "clasp"), "slots": ("0", "3", "6"),
    },
    "umbrella": {
        "state": ("open", "closed"), "handle": ("straight", "curved"), "ribs": ("8", "16"),
    },
    "necklace": {
        "kind": ("pendant", "chain", "choker", "layered"), "layers": ("2", "3"),
        "stone": ("", "ruby"),
    },
    "bracelet": {
        "kind": ("bangle", "cuff", "chain", "beaded", "charm"), "charms": ("1", "4"),
        "stone": ("", "clear crystal"),
    },
    "ring": {
        "kind": ("band", "signet", "stone", "statement", "stacking"), "pieces": ("1", "3"),
        "stone": ("", "emerald"),
    },
}  # fmt: skip
#: The defaults a shape draws with when a template leaves a param out.
DEFAULTS: dict[str, dict[str, str]] = {
    "umbrella": {"state": "open"},
    "necklace": {"kind": "pendant"},
    "bracelet": {"kind": "bangle"},
}


def _floor(shape: str, params: dict[str, str]) -> float:
    values = {**DEFAULTS.get(shape, {}), **params}.values()
    return min([f for (s, v), f in FLOORS.items() if s == shape and v in values], default=FLOOR)


def _short(got: pf.Measure, floor: float) -> bool:
    return got.cover < floor or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [
        r
        for r in scale.templates()
        if r["drawing"]["shape"] == shape and r["product_type"] == TYPES[shape]
    ]


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    templates = _templates(shape)
    assert templates, shape
    for rec in templates:
        floor = _floor(shape, rec["drawing"]["params"])
        assert rec["skus"], f"a {shape} template sells no SKU"
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if _short(got, floor):
                short.append((sku["sku"], got))
    assert checked >= FEWEST[shape], (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _drawn(shape: str, params: dict[str, str]) -> str:
    """``shape`` drawn on the plain sheet with ``params``, over its first built template's
    smallest SKU (the smallest size, where the ladder scales it)."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": rec["drawing"]["params"] | params}}
    sku = min(rec["skus"], key=lambda s: export.drawing_spec(rec, s).get("size_scale") or 1)
    return image_release.render(rec, sku, styled=False).decode()


def _forms(shape: str) -> list[dict[str, str]]:
    names = list(FORMS[shape])
    forms = [
        dict(zip(names, values, strict=True))
        for values in itertools.product(*(FORMS[shape][n] for n in names))
    ]
    assert forms, f"{shape} has no form to draw"
    return forms


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short = []
    for params in _forms(shape):
        got = pf.measure(_drawn(shape, params), pf.TURN_AREA)
        if _short(got, _floor(shape, params)):
            short.append((params, got))
    assert short == []


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_stays_inside_the_product_area(shape):
    left, top, right, bottom = house_styles.TURN_AREA
    fill = kit.Fill("solid", "#88aacc", "#335577")
    outside = []
    for params in _forms(shape):
        draw = cast(Callable[..., list[str]], kit.shapes()[shape])
        body = "".join(draw(fill.base, fill, None, **params))
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{body}</svg>')
        assert box is not None, params
        if box[0] < left or box[1] < top or box[2] > right or box[3] > bottom:
            outside.append((params, box))
    assert outside == []


@pytest.mark.parametrize("shape", ["handbag", "umbrella", "necklace", "bracelet", "ring"])
def test_a_smaller_size_is_still_drawn_smaller_than_the_largest(shape):
    scales = {
        export.drawing_spec(rec, sku).get("size_scale")
        for rec in _templates(shape)
        for sku in rec["skus"]
    }
    smaller = {s / size_ladder.TOP for s in scales if s is not None and s < size_ladder.TOP}
    assert smaller, f"no {shape} line sells two sizes"
    assert all(0.9 <= f < 1 for f in smaller), sorted(smaller)[:3]


#: Where a cuff is open: a patch of its far rim, and one of the far wall's inside below it.
CUFF_OPENING = {"rim": (186, 36, 214, 60), "wall": (186, 80, 214, 140)}


@pytest.mark.parametrize("stone", FORMS["bracelet"]["stone"])
@pytest.mark.parametrize("part", CUFF_OPENING)
def test_a_cuff_is_open_through_its_far_rim_and_wall_and_a_bangle_is_not(part, stone):
    """The opening is cut out of the band, so the sheet shows through it: a patch in the paper's
    color laid over the rim is a shape too, and measures as painted."""
    fill = kit.Fill("solid", "#c9a24b", "#7a5f22")
    draw = cast(Callable[..., list[str]], kit.shapes()["bracelet"])
    painted = {}
    for kind in ("bangle", "cuff"):
        body = "".join(draw(fill.base, fill, None, kind=kind, stone=stone))
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400">{body}</svg>'
        painted[kind] = pf.measure(svg, CUFF_OPENING[part]).cover
    assert painted == {"bangle": 1.0, "cuff": 0.0}
