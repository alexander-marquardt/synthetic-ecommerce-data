"""Drill bit sets, cable ties and fridge magnets are drawn lit, shaded and in their own materials
(gen#1550, slice 3).

Before gen#1550 the three shapes were flat line drawings. Every product of theirs in the built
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
    kit_large_appliances,
    scale,
)

FLOOR = 0.5
SHAPES = {
    ("Drill Bit Set", "drill_bit_set"),
    ("Cable Ties", "cable_ties"),
    ("Fridge Magnets", "fridge_magnet"),
}
TYPES = sorted({ptype for ptype, _ in SHAPES})
BLUE = kit.Fill("solid", "#2d6bb5", "#ffffff")
SHANKS = ("round", "hex", "sds")


@functools.cache
def _records() -> tuple[dict, ...]:
    return tuple(r for r in scale.templates() if r["product_type"] in TYPES)


def _draw(shape: str, **params: str) -> str:
    return kit.render(shape, BLUE, params=params)


def test_the_sweep_reads_the_three_shapes_as_textured() -> None:
    rows, _, _, _ = pf.sweep(list(_records()))
    assert {(r["type"], r["shape"]) for r in rows} == SHAPES
    assert [r for r in rows if r["flat"] or r["area"] < FLOOR] == []


@pytest.mark.parametrize("ptype", TYPES)
def test_every_pack_fills_half_the_area_lit_shaded_and_in_its_color(ptype: str) -> None:
    recs = [r for r in _records() if r["product_type"] == ptype]
    assert len(recs) >= 2
    bad = []
    for rec in recs:
        assert rec["skus"], "a product is sold in at least one pack"
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False).decode()
            got = pf.measure(svg, pf.TURN_AREA)
            spec = export.drawing_spec(rec, sku)
            base = (spec["swatch"] or {"hex": spec["drawing"]["base"]})["hex"]
            lit = got.highlight and got.shadow and not got.flat
            if not lit or got.cover < FLOOR or f'fill="{base}"' not in svg:
                bad.append((rec["title"], sku.get("sku"), base, got))
    assert bad == []


@pytest.mark.parametrize(
    ("shape", "params"),
    [("cable_ties", {}), ("fridge_magnet", {})]
    + [("drill_bit_set", {"shank": s, "bits": "9"}) for s in SHANKS],
)
def test_each_drawing_defines_the_lights_it_uses_once(shape: str, params: dict[str, str]) -> None:
    svg = _draw(shape, **params)
    used = set(re.findall(r"url\(#([^)]+)\)", svg))
    defined = re.findall(r'<(?:linearGradient|radialGradient|pattern) id="([^"]+)"', svg)
    assert used, "a lit drawing paints with a gradient"
    assert used == set(defined)
    assert len(defined) == len(set(defined))
    assert 'class="cast"' in svg


@pytest.mark.parametrize("shank", SHANKS)
@pytest.mark.parametrize("bits", [3, 5, 23])
def test_every_bit_is_fluted_steel_and_the_bits_grow_along_the_case(shank: str, bits: int) -> None:
    svg = _draw("drill_bit_set", shank=shank, bits=str(bits))
    drawn = re.findall(r'<g class="bit" data-width="([\d.]+)">(.*?)</g>', svg)
    assert len(drawn) == bits
    assert all('class="flute"' in body and "url(#hw-steel)" in body for _, body in drawn)
    widths = [float(w) for w, _ in drawn]
    assert widths == sorted(widths)
    assert widths[-1] > 1.5 * widths[0]


def test_each_shank_is_drawn_as_its_own() -> None:
    marks = {
        shank: set(re.findall(r'class="shank-(\w+)"', _draw("drill_bit_set", shank=shank)))
        for shank in SHANKS
    }
    assert marks == {shank: {shank} for shank in SHANKS}


def test_a_cable_tie_has_a_ratchet_head_and_a_toothed_strap() -> None:
    svg = _draw("cable_ties")
    heads = svg.count('class="ratchet"')
    assert heads >= 7
    assert svg.count('class="teeth"') == heads


def test_a_set_of_magnets_shows_as_many_magnets_as_it_holds() -> None:
    assert _draw("fridge_magnet").count('class="magnet"') == 1
    sets = [r for r in _records() if r["product_type"] == "Fridge Magnets"]
    assert len(sets) == 2
    counts = {}
    for rec in sets:
        stated = re.search(r"Set of (\d+)", rec["title"])
        assert stated is not None
        assert len(rec["skus"]) == 1
        svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
        counts[int(stated.group(1))] = svg.count('class="pack-copy"')
    assert counts == {6: 6, 8: 8}


def test_a_magnet_takes_the_skus_paint_and_holds_up_a_note() -> None:
    parts = kit_large_appliances.fridge_magnet("#c8322b", BLUE, None)
    assert parts, "the shape hands back its drawing"
    svg = "".join(parts)
    assert svg.index('fill="#fffdf4"') < svg.index('fill="#c8322b"'), "the magnet is on the note"
