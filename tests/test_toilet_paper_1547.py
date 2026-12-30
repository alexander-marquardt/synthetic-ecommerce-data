"""Toilet paper is drawn as a soft, lit and shaded roll, not a flat outline (gen#1547, slice 1).

Before gen#1547 ``kit_paper.toilet_roll`` was white line art: a gloss line, no shadow, one solid
white over 95% of the figure, and a mega roll's nine-pack painted 48% of the product area. Every
roll a style may state (its size, plies and finish) is held here at every pack the type sells, so
a style the scaled build derives is held too.
"""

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
    kit,
    kit_paper,
    scale,
)

TYPE = "Toilet Paper"
FLOOR = 0.5
FINISHES = ("ultra soft", "ultra strong", "quilted", "recycled")
#: What the sheet of each finish shows, by the class of its marks.
MARKS = {
    "ultra soft": {"dimples"},
    "ultra strong": {"dimples"},
    "quilted": {"quilting"},
    "recycled": {"dimples", "flecks"},
}


@functools.cache
def _records() -> tuple[dict, ...]:
    return tuple(r for r in scale.templates() if r["product_type"] == TYPE)


def _roll(roll_size: str = "regular", ply: str = "2-ply", finish: str = "ultra soft") -> str:
    fill = kit.Fill("solid", "#ffffff", "#2a2a2e")
    return "".join(
        kit_paper.toilet_roll("#ffffff", fill, None, roll_size=roll_size, ply=ply, finish=finish)
    )


def test_every_product_of_the_type_is_drawn_as_the_toilet_roll() -> None:
    assert len(_records()) >= 4
    assert {r["drawing"]["shape"] for r in _records()} == {"toilet_roll"}


@pytest.mark.parametrize("roll_size", tuple(kit_paper.TOILET_SIZES))
def test_every_pack_fills_half_the_product_area_textured(roll_size: str) -> None:
    rec = _records()[0]
    packs = {sku["pack_size"] for r in _records() for sku in r["skus"]}
    assert packs == {f"{n} pack" for n in (4, 6, 9, 12, 18, 24)}
    assert {sku["pack_size"] for sku in rec["skus"]} == packs
    short = []
    styles = tuple(itertools.product(kit_paper.PLIES, FINISHES))
    assert styles, "PLIES and FINISHES name the styles to draw"
    for ply, finish in styles:
        params = {"finish": finish, "ply": ply, "roll_size": roll_size}
        styled = rec | {"drawing": rec["drawing"] | {"params": params}}
        for sku in rec["skus"]:
            svg = image_release.render(styled, sku, styled=False)
            got = pf.measure(svg.decode() if isinstance(svg, bytes) else svg, pf.TURN_AREA)
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((ply, finish, sku["pack_size"], got))
    assert short == []


@pytest.mark.parametrize("finish", FINISHES)
def test_a_roll_shows_the_paper_its_finish_names(finish: str) -> None:
    svg = _roll(finish=finish)
    drawn = {c for c in ("dimples", "quilting", "flecks") if f'class="{c}"' in svg}
    assert drawn == MARKS[finish]
    assert (kit_paper.LEAF in svg) == (finish == "recycled")


@pytest.mark.parametrize("ply", tuple(kit_paper.PLIES))
def test_the_loose_sheet_parts_into_its_plies(ply: str) -> None:
    assert len(re.findall('class="ply"', _roll(ply=ply))) == kit_paper.PLIES[ply]


def test_a_bigger_roll_is_drawn_wider_and_taller() -> None:
    sizes = [kit_paper.TOILET_SIZES[s] for s in ("regular", "double", "mega")]
    assert sizes == sorted(sizes) and len({h for _, h in sizes}) == 3
    outlines = [re.search(r'class="roll-light" d="([^"]+)"', _roll(roll_size=s))
                for s in ("regular", "double", "mega")]  # fmt: skip
    assert all(outlines) and len({m[1] for m in outlines if m}) == 3
