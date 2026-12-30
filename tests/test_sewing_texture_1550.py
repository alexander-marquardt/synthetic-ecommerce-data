"""Pins, needles, embroidery kits and fabric are drawn lit, shaded and in their own materials
(gen#1550, slice 1).

Before gen#1550 the four were flat line drawings. Every product of theirs in the built templates is
held here at every pack it sells, so a product added later is too.
"""

from __future__ import annotations

import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import export, image_release, kit, scale  # noqa: E402

FLOOR = 0.5
#: Each product type and the shape that draws it.
SHAPES = {
    "Sewing Pins": "sewing_pins",
    "Sewing Needles": "sewing_needles",
    "Embroidery Kit": "embroidery_kit",
    "Fabric": "fabric",
}
BLUE = kit.Fill("solid", "#2d6bb5", "#ffffff")
STYLES = ("poplin", "canvas", "jersey", "crepe")
STEEL = 'fill="url(#sew-steel)"'


@functools.cache
def _records() -> tuple[dict, ...]:
    return tuple(r for r in scale.templates() if r["product_type"] in SHAPES)


def _draw(shape: str, fill: kit.Fill = BLUE, **params: str) -> str:
    return kit.render(shape, fill, params=params)


def _threads(svg: str) -> list[str]:
    return re.findall(r'<path class="thread" d="([^"]+)"', svg)


def test_the_sweep_reads_the_four_categories_as_textured() -> None:
    rows, _, _, _ = pf.sweep(list(_records()))
    assert {(r["type"], r["shape"]) for r in rows} == set(SHAPES.items())
    assert [r for r in rows if r["flat"] or r["area"] < FLOOR] == []


@pytest.mark.parametrize("ptype", SHAPES)
def test_every_pack_fills_half_the_area_lit_shaded_and_in_its_color(ptype: str) -> None:
    recs = [r for r in _records() if r["product_type"] == ptype]
    assert len(recs) >= 4
    bad, colors = [], set()
    for rec in recs:
        assert rec["skus"], "a product is sold in at least one pack"
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False).decode()
            got = pf.measure(svg, pf.TURN_AREA)
            base = export.drawing_spec(rec, sku)["swatch"]["hex"]
            colors.add(base)
            lit = got.highlight and got.shadow and not got.flat
            if got.cover < FLOOR or not lit or f'"{base}"' not in svg:
                bad.append((sku["sku"], got))
    assert len(colors) >= 6
    assert bad == []


@pytest.mark.parametrize("head", ["ball head", "glass head", "flat head"])
def test_a_pin_is_steel_and_throws_a_shadow_and_its_head_is_lit(head: str) -> None:
    svg = _draw("sewing_pins", head=head)
    assert svg.count(STEEL) == 12
    assert svg.count('class="cast"') >= 24  # each pin's shaft and its head
    assert svg.count('fill="url(#sew-ball)"') == 12
    assert (svg.count('fill="#ffffff"/>') >= 12) == (head == "glass head")


@pytest.mark.parametrize(
    ("kind", "count"), [("sharps", 5), ("embroidery", 5), ("tapestry", 4), ("quilting", 7)]
)
def test_a_needle_is_steel_and_lies_on_felt(kind: str, count: int) -> None:
    svg = _draw("sewing_needles", needle_kind=kind)
    assert svg.count(STEEL) == count + 1  # and the book's snap
    assert max(d.count("M") for d in _threads(svg)) >= 100  # the felt's fibers


@pytest.mark.parametrize("kit_type", ["cross stitch", "stamped"])
@pytest.mark.parametrize("design", ["floral", "heart"])
def test_a_kit_shows_its_linen_its_wood_grain_and_its_floss(kit_type: str, design: str) -> None:
    from synthetic_ecommerce_data.domains.retail import kit_sewing_notions as notions

    svg = _draw("embroidery_kit", kit_type=kit_type, design=design)
    strokes = set(re.findall(r'class="thread"[^>]* stroke="([^"]+)"', svg))
    assert kit._shade(notions.WOOD, 0.35) in strokes
    assert kit._shade(notions.LINEN, 0.2) in strokes
    assert {kit._shade(BLUE.base, 0.35), kit._tint(BLUE.base, 0.45)} <= strokes
    assert 'fill="url(#sew-dome)"' in svg


def test_a_satin_stitched_heart_keeps_its_stitches_inside_its_outline() -> None:
    from synthetic_ecommerce_data.domains.retail import kit_sewing_notions as notions

    chords = notions._heart_chords(3.7)
    assert len(chords) >= 30
    for x, top, bottom in chords:
        assert 98 <= top < bottom <= 250, (x, top, bottom)
    assert {round(400 - x, 3) for x, _, _ in chords} == {round(x, 3) for x, _, _ in chords}


def test_each_weave_is_drawn_thread_by_thread_and_differs() -> None:
    weaves = {}
    for style in STYLES:
        drawn = _threads(_draw("fabric", style=style, material="cotton"))
        assert len(drawn) >= 6, style
        weaves[style] = drawn[0]
    assert len(set(weaves.values())) == len(STYLES)


def test_a_polyester_shines_more_than_a_cotton_and_a_linen_shows_slubs() -> None:
    cotton, polyester, linen = (
        _draw("fabric", style="poplin", material=m) for m in ("cotton", "polyester", "linen")
    )
    assert polyester.count("<path") == cotton.count("<path") + 6  # a gleam on each ply
    assert linen.count("<path") == cotton.count("<path") + 3  # slubs on each layer


def test_a_canvas_is_a_coarser_grid_than_a_poplin() -> None:
    canvas, poplin = (
        sum(d.count("M") for d in _threads(_draw("fabric", style=s, material="cotton")))
        for s in ("canvas", "poplin")
    )
    assert 0 < canvas < poplin


def test_a_layer_of_fabric_is_shaded_only_under_another() -> None:
    svg = _draw("fabric", style="poplin", material="cotton")
    pressed = re.findall(r'<path class="thread" d="([^"]+)"[^>]* stroke="#000000"', svg)
    assert len(pressed) == 2
    # the top layer, drawn last, is lit to its edge
    last = max(svg.index(d) for d in pressed)
    assert svg.count('fill="url(#sew-fold)"', last) == 1
