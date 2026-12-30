"""Books and spiral notebooks are drawn lit, shaded and in their own materials (gen#1548, slice 1).

Both were flat line drawings: one color, an outline and a gloss line. A book now shows its page
block, a rounded spine with the shadow it throws on the cover, and light across the cover. A
notebook shows its stacked sheets, a cover bent to the light, and a steel coil through punched
holes. The sweep that called them flat (``scripts/picture_fill_1129.py``) holds them here to a
highlight, a shadow and half of the product area, at every format and pack they are sold in.
"""

from __future__ import annotations

import functools
import re
import sys
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import (
    image_release,
    kit,
    kit_books,
    kit_office,
    paper_light,
    scale,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import picture_fill_1129 as pf  # noqa: E402

FLOOR = 0.5
#: The formats and packs each shape is sold in, and the SKU field that names them.
SOLD = {
    "book_cover": ("format", {"Ebook", "Paperback", "Hardback"}),
    "spiral_notebook": ("pack_size", {"Single", "3 pack", "5 pack"}),
}


@functools.cache
def _records(shape: str) -> tuple[dict, ...]:
    return tuple(r for r in scale.templates() if r["drawing"]["shape"] == shape)


def _sample(shape: str) -> list[dict]:
    """Every notebook; of the books, one per look: a color, a layout and a genre or a motif."""
    if shape == "spiral_notebook":
        return list(_records(shape))
    looks: dict[tuple, dict] = {}
    for rec in _records(shape):
        params = rec["drawing"]["params"]
        for key in ("genre", "layout", "motif"):
            looks.setdefault((key, params.get(key)), rec)
        looks.setdefault(("color", rec["drawing"]["base"]), rec)
    return list({r["product_id"]: r for r in looks.values()}.values())


def _svg(rec: dict, sku: dict) -> str:
    out = image_release.render(rec, sku, styled=False)
    return out.decode() if isinstance(out, bytes) else out


@pytest.mark.parametrize("shape", SOLD)
def test_every_format_and_pack_is_lit_shaded_and_fills_half_the_product_area(shape: str) -> None:
    field, sold = SOLD[shape]
    seen, read, short = set(), {}, []
    sample = _sample(shape)
    assert sample, "the catalog has products of each shape"
    for rec in sample:
        assert rec["skus"], "every product is sold as at least one SKU"
        for sku in rec["skus"]:
            seen.add(sku[field])
            svg = _svg(rec, sku)
            if svg not in read:
                read[svg] = pf.measure(svg, pf.TURN_AREA)
            got = read[svg]
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert seen == sold
    assert short == []


def _drawn(shape: str, base: str = "#2f6b45", **params: str) -> str:
    return kit.render(shape, kit.Fill("solid", base), params=params)


def _count(svg: str, cls: str) -> int:
    return len(re.findall(f'class="{cls}"', svg))


@pytest.mark.parametrize("layout", ["0", "1", "2", "3", "4", "5"])
def test_a_book_shows_its_page_edges_and_its_spines_shadow(layout: str) -> None:
    svg = _drawn("book_cover", layout=layout)
    assert _count(svg, "page-edge") >= 6
    assert _count(svg, "spine-light") == _count(svg, "spine-shadow") == 1
    assert _count(svg, "cover-light") == 1


@pytest.mark.parametrize("params", [{"genre": "pets"}, {"motif": "Enchanted Allotment"}])
def test_a_books_emblem_or_badge_stands_on_a_shadow_of_its_own(params: dict) -> None:
    svg = _drawn("book_cover", **params)
    assert _count(svg, "emblem-shadow") == 1


@pytest.mark.parametrize("binding", ["side bound", "top bound"])
def test_a_notebook_shows_its_sheets_and_a_lit_coil_through_punched_holes(binding: str) -> None:
    svg = _drawn("spiral_notebook", binding=binding)
    assert _count(svg, "page-edge") >= 4
    assert _count(svg, "coil") == _count(svg, "coil-light") == _count(svg, "hole") >= 12
    assert _count(svg, "cover-light") == _count(svg, "panel-shadow") == 1


@pytest.mark.parametrize("shape", SOLD)
@pytest.mark.parametrize("base", ["#2f6b45", "#ffffff", "#26262a"])
def test_the_cover_is_still_painted_in_the_products_own_color(shape: str, base: str) -> None:
    cover = re.search(r'<[^>]*class="cover"[^>]*>', _drawn(shape, base))
    assert cover and f'fill="{base}"' in cover[0]


def _box(svg: str, cls: str) -> list[float]:
    found = re.search(rf'<rect class="{cls}"[^>]*>', svg)
    assert found, cls
    sides = dict(re.findall(r' (x|y|width|height)="([^"]+)"', found[0]))
    return [float(sides[key]) for key in ("x", "y", "width", "height")]


def test_a_books_cover_keeps_its_place_and_is_lit_inside_its_outline() -> None:
    """``kit_books`` keeps the cover where it was, so its fill and its emblem do not move."""
    svg = _drawn("book_cover")
    x, y, w, h = kit_books.X, kit_books.Y, kit_books.W, kit_books.H
    assert _box(svg, "cover") == [x, y, w, h] == [122, 54, 176, 292]
    assert _box(svg, "cover-light") == [x + 1, y + 1, w - 2, h - 2]


@pytest.mark.parametrize(
    "binding, cover, panel, loops",
    [
        ("side bound", [104, 48, 222, 302], [150, 108], 18),
        ("top bound", [90, 74, 230, 278], [140, 144], 14),
    ],
)
def test_a_notebooks_coil_runs_along_its_bound_edge(binding, cover, panel, loops) -> None:
    """``kit_office`` keeps the cover and the panel where they were, the shadow under the panel."""
    svg = _drawn("spiral_notebook", binding=binding)
    x, y, w, h = cover
    assert _box(svg, "cover") == cover
    assert _box(svg, "panel-shadow") == [panel[0] + 3, panel[1] + 4, 130, 92]
    at = [
        (float(a), float(b)) for a, b in re.findall(r'class="coil" cx="([^"]+)" cy="([^"]+)"', svg)
    ]
    if binding == "top bound":
        assert at == [(x + 14 + 16 * k, y) for k in range(loops)]
        assert at[-1][0] < x + w - 6
    else:
        assert at == [(x, y + 14 + 16 * k) for k in range(loops)]
        assert at[-1][1] < y + h - 6
    assert svg.count(f'stroke="{kit_office.STEEL}"') == loops


def test_the_light_is_defined_once_in_each_drawing() -> None:
    for shape in SOLD:
        assert _drawn(shape).count(paper_light.LIGHT) == 1


@pytest.mark.parametrize(
    "shape, corners", [("book_cover", {4, 3}), ("spiral_notebook", {6, 5})], ids=list(SOLD)
)
def test_the_light_on_a_cover_follows_its_rounded_corners(shape: str, corners: set[int]) -> None:
    """The light lies one unit inside the cover, so its corner is one unit tighter."""
    svg = _drawn(shape)
    cover, light = (_corner(svg, cls) for cls in ("cover", "cover-light"))
    assert light == cover - 1
    assert {cover, light} == corners


def _corner(svg: str, cls: str) -> float:
    found = re.search(rf'<rect class="{cls}"[^>]*? rx="([^"]+)"', svg)
    assert found, cls
    return float(found[1])


def test_a_badges_shadow_is_the_size_of_the_badge_and_has_no_outline() -> None:
    svg = _drawn("book_cover", motif="Enchanted Allotment")
    shadow = re.search(r'class="emblem-shadow"[^>]*><ellipse ([^>]*)>', svg)
    assert shadow
    assert 'rx="62.0" ry="62.0"' in shadow[1]
    assert 'stroke-width="0"' in shadow[1]
    assert f'<g transform="translate({kit_books.CX:g} {kit_books.CY:g}) scale(62)">' in svg


def test_the_shadow_under_a_notebooks_panel_has_the_panels_corners() -> None:
    assert _corner(_drawn("spiral_notebook"), "panel-shadow") == 4
