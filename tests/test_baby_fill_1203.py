"""Baby clothes and nursery pictures fill their frame: half the product area (#1203).

Slice 1 of gen#1203: the eight shapes of ``kit_baby``. Every SKU of every built template that
draws one of them is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), as ``tests/test_garden_fill_1201.py`` does for the garden: it
fills half the product area, with a highlight and a shadow, and no one solid color paints most of
it. The built templates draw only some forms of each shape, so every other combination of its
params is drawn and measured too, at the smallest size of the first template."""

from __future__ import annotations

import functools
import itertools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    scale,
    sheet_extent,
    size_ladder,
)

#: The shape each type of the slice draws, and the type.
TYPES = {
    "all_in_one": "All-in-One",
    "baby_blanket": "Baby Blanket",
    "baby_bodysuit": "Baby Bodysuit",
    "nappy_caddy": "Nappy Caddy",
    "nursery_storage": "Nursery Storage",
    "puddlesuit": "Puddlesuit",
    "sleepsuit": "Sleepsuit",
    "snowsuit": "Snowsuit",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "all_in_one": 200, "baby_blanket": 15, "baby_bodysuit": 400, "nappy_caddy": 15,
    "nursery_storage": 15, "puddlesuit": 100, "sleepsuit": 400, "snowsuit": 120,
}  # fmt: skip
FLOOR = 0.50
#: Every value of every param each shape draws.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "all_in_one": {"hood": ("yes", "no"), "fabric": ("fleece", "teddy", "jersey")},
    "baby_blanket": {
        "type": ("cellular", "fleece", "knit", "swaddle"),
        "size": ("pram", "cot"),
    },
    "baby_bodysuit": {"sleeve": ("short", "long"), "neck": ("envelope", "crew")},
    "nappy_caddy": {"compartments": ("2", "3", "4")},
    "nursery_storage": {"kind": ("basket", "cube", "hanging")},
    "puddlesuit": {"hood": ("yes", "no"), "lining": ("none", "fleece")},
    "sleepsuit": {
        "feet": ("footed", "footless"),
        "sleeve": ("long", "short"),
        "fastening": ("poppers", "zip"),
    },
    "snowsuit": {"hood": ("yes", "no"), "mitts": ("yes", "no"), "feet": ("yes", "no")},
}


def _short(got: pf.Measure) -> bool:
    return got.cover < FLOOR or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [
        r
        for r in scale.templates()
        if r["drawing"]["shape"] == shape and r["product_type"] == TYPES[shape]
    ]


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked, recs = [], 0, _templates(shape)
    assert recs, f"the built templates draw no {shape}"
    for rec in recs:
        # NON-EMPTY-BY: a built template holds at least one SKU, and FEWEST counts them below.
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if _short(got):
                short.append((sku["sku"], got))
    assert checked >= FEWEST[shape], (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _drawn(shape: str, **params: str) -> str:
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template,
    at that template's smallest size."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    sku = min(rec["skus"], key=lambda s: size_ladder.size_scale(rec, s) or size_ladder.TOP)
    return image_release.render(rec, sku, styled=False).decode()


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, forms = [], list(itertools.product(*PARAMS[shape].values()))
    assert forms
    for values in forms:
        params = dict(zip(PARAMS[shape], values, strict=True))
        got = pf.measure(_drawn(shape, **params), pf.TURN_AREA)
        if _short(got):
            short.append((params, got))
    assert short == []


def test_a_fitted_drawing_fills_the_frame_and_stands_on_a_ground_shadow_as_wide_as_it_is():
    from synthetic_ecommerce_data.domains.retail import kit_baby

    got = kit_baby._fitted(['<rect x="0" y="0" width="100" height="100"/>'], stretch=1.0)
    assert 'class="ground"' in got[0]
    side = min(kit_baby.FRAME[2] - kit_baby.FRAME[0], kit_baby.FRAME[3] - kit_baby.FRAME[1])
    k = f"{side / 100:.4f}"
    assert f"scale({k} {k})" in got[1]
    assert f'cy="{kit_baby.FRAME[3] + 6:.1f}" rx="{side * 0.42:.1f}"' in got[0]


def test_a_hanging_drawing_is_fitted_without_a_ground_shadow():
    from synthetic_ecommerce_data.domains.retail import kit_baby

    got = kit_baby._fitted(['<rect x="0" y="0" width="100" height="200"/>'], ground=False)
    assert got[0].startswith("<g transform=")
    assert 'class="ground"' not in "".join(got)
    hanging = _drawn("nursery_storage", kind="hanging")
    basket = _drawn("nursery_storage", kind="basket")
    assert 'class="ground"' not in hanging
    assert 'class="ground"' in basket


def test_a_drawing_with_nothing_to_measure_is_left_as_it_is():
    from synthetic_ecommerce_data.domains.retail import kit_baby

    assert kit_baby._fitted([]) == []
    assert kit_baby._fitted(['<g class="empty"></g>']) == ['<g class="empty"></g>']


@pytest.mark.parametrize("shape", ["sleepsuit", "baby_bodysuit"])
def test_a_long_sleeve_reaches_further_than_a_short_one(shape):
    def sleeve_length(sleeve: str) -> float:
        svg = _drawn(shape, sleeve=sleeve)
        group = re.search(r'<g class="sleeve">.*?</g>', svg)
        assert group, (shape, sleeve)
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{group[0]}</svg>')
        assert box is not None
        return max(box[2] - box[0], box[3] - box[1])

    assert sleeve_length("long") > 1.5 * sleeve_length("short")


#: The garments whose title may name a hem ("Baby Bodysuit with Yellow Hem").
HEMMED = ("all_in_one", "baby_bodysuit", "puddlesuit", "sleepsuit", "snowsuit")


def _svg_box(body: str):
    box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{body}</svg>')
    assert box is not None
    return box


@pytest.mark.parametrize("shape", HEMMED)
def test_a_named_hem_is_painted_on_the_bottom_of_the_drawn_torso(shape):
    """``details.overlay`` reads the fitted drawing's own coordinates: the band it paints, and the
    mask that cuts it, lie on the torso as it is drawn, at any stretch (#1203)."""
    from synthetic_ecommerce_data.domains.retail import details, kit, kit_baby

    paint, color = "#abcdef", "#f2c21b"
    fill = kit.Fill(base=paint, detail=("hem", color))
    forms = list(itertools.product(*PARAMS[shape].values()))
    assert forms
    for values in forms:
        drawn = getattr(kit_baby, shape)(
            paint, fill, None, **dict(zip(PARAMS[shape], values, strict=True))
        )
        hem = details.overlay(shape, fill, drawn, paint, "t")
        mask = re.search(r"<mask\b[^>]*>(.*)</mask>", hem, flags=re.S)
        band = re.search(r'<rect [^>]*data-part="hem"[^>]*/>', hem)
        assert mask and band, (shape, values)
        # the torso, as the fitting group places it: read by sheet_extent, not by details
        group = next(p for p in drawn if p.startswith("<g transform="))
        torso = [el for *_, el in details._body(drawn, paint, "torso")]
        x0, y0, x1, y1 = _svg_box(f"{group}{''.join(torso)}</g>")
        cut = _svg_box(mask.group(1))
        assert cut == pytest.approx((x0, y0, x1, y1), abs=0.5), (shape, values)
        # both halves of the torso are in the mask: it is as wide on the left as on the right
        assert (cut[0] + cut[2]) / 2 == pytest.approx(200, abs=0.5), (shape, values, cut)
        bx0, by0, bx1, by1 = _svg_box(band.group(0))
        tall = y1 - y0
        assert by0 == pytest.approx(y0 + 0.89 * tall, abs=0.03 * tall), (shape, values)
        assert by1 == pytest.approx(y1, abs=0.03 * tall), (shape, values)
        assert bx0 <= x0 + 0.05 * (x1 - x0) and bx1 >= x1 - 0.05 * (x1 - x0), (shape, values)


def test_a_part_is_placed_through_both_scales_and_every_translate_of_its_groups():
    from synthetic_ecommerce_data.domains.retail import details

    el = '<path d="M10 10 L20 30" fill="#abcdef"/>'
    fitted = f'<g transform="translate(200 350) scale(1.5 2) translate(-10 -30)">{el}</g>'
    assert details._bbox(details._flat([fitted])) == (200.0, 310.0, 215.0, 350.0)
    # one number scales both ways, groups nest, and a closed group places nothing after it
    nested = f'<g transform="translate(5,6) scale(2)"><g transform="scale(.5 1)">{el}</g></g>{el}'
    inner, outer = details._flat([nested])
    assert details._bbox([inner]) == (15.0, 26.0, 25.0, 66.0)
    assert details._bbox([outer]) == (10.0, 10.0, 20.0, 30.0)
    # a turned group is left where its parent is, as before
    turned = f'<g transform="translate(5 6) rotate(45)">{el}</g>'
    assert details._bbox(details._flat([turned])) == (10.0, 10.0, 20.0, 30.0)
