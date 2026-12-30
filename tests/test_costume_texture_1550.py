"""Costumes, masks, headbands and mustaches are drawn lit, shaded and in their own materials
(gen#1550, slice 2).

Before gen#1550 the four shapes were flat line drawings. Every product of theirs in the built
templates is held here at every pack it sells, so a product added later is too.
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
    kit_costumes,
    scale,
    type_registry,
)

FLOOR = 0.5
SHAPES = {
    ("Costume", "costume"),
    ("Costume Mask", "costume_mask"),
    ("Costume Accessory", "novelty_headband"),
    ("Costume Accessory", "fake_mustache"),
}
TYPES = sorted({ptype for ptype, _ in SHAPES})
BLUE = kit.Fill("solid", "#2d6bb5", "#ffffff")
#: Each shape's drawn param and the values it takes.
STYLES = {
    "costume": ("theme", tuple(kit_costumes.THEMES)),
    "costume_mask": ("style", tuple(kit_costumes.MASKS)),
    "novelty_headband": ("style", tuple(kit_costumes.HEADBANDS)),
    "fake_mustache": ("style", kit_costumes.MUSTACHES),
}
DRAWN = [(shape, param, value) for shape, (param, values) in STYLES.items() for value in values]


@functools.cache
def _records() -> tuple[dict, ...]:
    return tuple(r for r in scale.templates() if r["product_type"] in TYPES)


def _draw(shape: str, param: str, value: str) -> str:
    return kit.render(shape, BLUE, params={param: value})


def test_the_sweep_reads_the_four_shapes_as_textured() -> None:
    rows, _, _, _ = pf.sweep(list(_records()))
    assert {(r["type"], r["shape"]) for r in rows} == SHAPES
    assert [r for r in rows if r["flat"] or r["area"] < FLOOR] == []


@pytest.mark.parametrize("ptype", TYPES)
def test_every_pack_fills_half_the_area_lit_shaded_and_in_its_color(ptype: str) -> None:
    recs = [r for r in _records() if r["product_type"] == ptype]
    assert len(recs) >= 6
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


def test_each_style_is_drawn_in_the_material_its_row_states() -> None:
    """A mustache is hair by hair, so its material is no tile (its own test holds it)."""
    stated = {}
    for spec in type_registry.specs().values():
        if spec.product_type in TYPES:
            for row in spec.rows:
                at = {a[0]: a[2].lower() for a in row.attrs}
                if at["material"] != "synthetic hair":
                    stated[at.get("theme") or at["style"]] = at["material"]
    assert len(stated) == 27
    assert stated == kit_costumes.STUFF


@pytest.mark.parametrize(("shape", "param", "value"), DRAWN)
def test_each_drawing_shows_its_material_and_defines_what_it_uses(
    shape: str, param: str, value: str
) -> None:
    svg = _draw(shape, param, value)
    used = set(re.findall(r"url\(#(cos-[^)]+)\)", svg))
    defined = re.findall(r'id="(cos-[^"]+)"', svg)
    assert used == set(defined)
    assert len(defined) == len(set(defined)), "each light is defined once"
    stuff = kit_costumes.STUFF.get(value, "plastic").replace(" ", "-")
    # the smooth plastics carry a gleam in place of a tile
    assert f"cos-{stuff}" in used or stuff == "plastic"
    assert 'class="cast"' in svg
    assert 'class="lit"' in svg


@pytest.mark.parametrize("style", kit_costumes.MUSTACHES)
def test_a_mustache_is_drawn_hair_by_hair_in_shades_of_its_color(style: str) -> None:
    svg = _draw("fake_mustache", "style", style)
    strands = re.findall(r'<path class="thread" d="([^"]+)" fill="none" stroke="([^"]+)"', svg)
    hairs = {c: sum(d.count("M") for d, color in strands if color == c) for _, c in strands}
    tones = [kit._shade(BLUE.base, 0.2), kit._shade(BLUE.base, 0.45),
             kit._tint(BLUE.base, 0.3), kit._tint(BLUE.base, 0.5)]  # fmt: skip
    assert all(hairs.get(tone, 0) >= 6 for tone in tones), hairs


@pytest.mark.parametrize("style", ["bunny ears", "reindeer antlers"])
def test_a_fur_ear_has_hairs_standing_off_its_edge(style: str) -> None:
    def fringe(value: str) -> int:
        svg = _draw("novelty_headband", "style", value)
        threads = re.findall(r'<path class="thread" d="([^"]+)"', svg)
        return max((d.count("M") for d in threads), default=0)

    assert fringe(style) >= 40
    assert fringe("devil horns") < 10


def test_a_knight_wears_mail_and_steel_and_a_princess_a_gold_crown() -> None:
    knight = _draw("costume", "theme", "knight")
    assert 'fill="url(#cos-mail)"' in knight
    assert 'fill="url(#cos-steel)"' in knight
    assert 'fill="url(#cos-gold)"' in _draw("costume", "theme", "princess")


#: A detail whose color turns on the SKU's: its shape and value, a piece of its outline, then the
#: SKU's color and the detail's, twice.
DETAILS = [
    ("costume", "theme", "witch", "M186,112 L214,132",
     (("#2d2d33", "#ece6d8"), ("#f7f3e8", kit_costumes.DARK))),
    ("costume", "theme", "skeleton", "M200,98 L200,214",
     (("#2d2d33", kit_costumes.BONE), ("#f7f3e8", "#4a4a52"))),
    ("costume", "theme", "vampire", "M150,96 L250,96 L300,346",
     (("#2d2d33", kit_costumes.RED), (kit_costumes.RED, kit_costumes.DARK))),
    ("costume", "theme", "satin cape", "M200.0,166.0 L214.3,204.3",
     (("#2d2d33", kit_costumes.GOLD_PAINT), ("#f7f3e8", kit_costumes.RED))),
    ("costume_mask", "style", "cat", "M150,260 L82,244",
     (("#2d2d33", "#f4f1ea"), ("#f7f3e8", kit_costumes.DARK))),
    ("costume_mask", "style", "venetian", kit_costumes.disc(200, 180, 9, 11),
     (("#2d2d33", kit_costumes.RED), (kit_costumes.RED, "#3f6fb5"))),
]  # fmt: skip


@pytest.mark.parametrize(("shape", "param", "value", "outline", "colors"), DETAILS)
def test_a_detail_takes_a_color_that_shows_on_the_skus(
    shape: str,
    param: str,
    value: str,
    outline: str,
    colors: tuple[tuple[str, str], tuple[str, str]],
) -> None:
    ours = {detail for _, detail in colors}
    assert colors, "each row of DETAILS names the SKU colors to draw in"
    for base, detail in colors:
        svg = kit.render(shape, kit.Fill("solid", base, "#ffffff"), params={param: value})
        elements = re.findall(r"<path [^>]*>", svg)
        drawn = [e for e in elements if f'd="{outline}' in e]
        shown = {c for e in drawn for c in ours if f'"{c}"' in e}
        assert shown == {detail}, (value, base)
