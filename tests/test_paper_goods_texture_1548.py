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

from synthetic_ecommerce_data.domains.retail import image_release, kit, scale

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
    for rec in _sample(shape):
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
