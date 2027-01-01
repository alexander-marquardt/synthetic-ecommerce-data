"""Beds, mattresses, bodysuits, watches, keyrings, key clips, wireless chargers and trophies are
drawn textured and fill half of the product area (gen#1192).

Each was a small flat line drawing that filled 11% to 56% of the product area. Every SKU of every
built template is rendered on the plain sheet and measured with #1129's sweep. None of the eight is
sold in packs; the beds, mattresses and bodysuits are sold in sizes."""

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
    scale,
    sheet_extent,
)

#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Bed", "bed_frame"): 55,
    ("Mattress", "mattress"): 36,
    ("Bodysuit", "bodysuit"): 152,
    ("Watch", "watch"): 5,
    ("Keyring", "keyring"): 15,
    ("Key Clips", "keyring"): 4,
    ("Wireless Charger", "charging_pad"): 7,
    ("Trophy", "trophy"): 1,
}
FLOOR = 0.50
#: A bodysuit with no sleeves is one and a half times as long as it is wide, with bare shoulders
#: and legs: stretched to half of the square area it reads as a tank top. One on thin straps has a
#: barer neck still. The swimsuits (#1200) have the same floor for the same reason.
SLEEVELESS_FLOOR = 0.40
CAMI_FLOOR = 0.36
#: The brand's tag on the plain sheet (``kit._brand_tag``), under the product area on purpose.
TAG = re.compile(rb'<rect x="16" y="364"[^>]*/>')


@functools.cache
def _pictures(category: tuple[str, str]) -> tuple[tuple[dict, dict, bytes], ...]:
    recs = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    return tuple((r, s, image_release.render(r, s, styled=False)) for r in recs for s in r["skus"])


@functools.cache
def _measured(svg: bytes, box: pf.Box) -> pf.Measure:
    return pf.measure(svg, box)


def _floor(rec: dict) -> float:
    if rec["product_type"] != "Bodysuit":
        return FLOOR
    if "Cami" in rec["title"]:
        return CAMI_FLOOR
    bare = rec["drawing"]["params"]["sleeve"] == "sleeveless"
    return SLEEVELESS_FLOOR if bare else FLOOR


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_its_floor(category: tuple[str, str]) -> None:
    pictures = _pictures(category)
    assert len(pictures) >= FEWEST[category], (category, len(pictures))
    short = []
    for rec, sku, svg in pictures:
        got = _measured(svg, pf.TURN_AREA)
        if got.cover < _floor(rec) or not got.highlight or not got.shadow or got.flat:
            short.append((rec["title"], sku["sku"], got))
    assert short == [], f"{len(short)} of {len(pictures)} {category} SKUs: {short[:3]}"


def _painted(svg: bytes, box: pf.Box) -> float:
    return _measured(svg, box).cover * (box[2] - box[0]) * (box[3] - box[1])


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_no_picture_paints_past_the_product_area(category: tuple[str, str]) -> None:
    pictures = _pictures(category)
    assert len(pictures) >= FEWEST[category], (category, len(pictures))
    past = []
    for rec, _, svg in pictures:
        figure = TAG.sub(b"", svg)
        over = _painted(figure, pf.IMAGE) - _painted(figure, pf.TURN_AREA)
        if over > 2 * pf.STEP**2:
            past.append((rec["title"], round(over)))
    assert past == [], f"{category}: px painted past the product area: {past[:3]}"


def _box(svg: bytes) -> tuple[float, float, float, float]:
    """What the product covers, without the sheet, its tag and its ground shadow."""
    bare = re.sub(
        r'<rect width="400".*?/>|<rect x="6".*?/>|<rect x="16" y="364".*?</text>'
        r'|<ellipse class="ground".*?/>',
        "",
        svg.decode(),
    )
    box = sheet_extent.reach(bare)
    assert box
    return box


@pytest.mark.parametrize(
    "category", [("Bed", "bed_frame"), ("Mattress", "mattress")], ids=lambda c: c[0]
)
def test_a_wider_bed_size_is_drawn_wider(category: tuple[str, str]) -> None:
    """Each size is at least 10 px wider than the one under it, and no two share a picture."""
    by: dict[str, list[bytes]] = {}
    for rec, _, svg in _pictures(category):  # a product's sizes are listed smallest first
        by.setdefault(rec["product_id"], []).append(svg)
    assert len(by) >= 9
    for pid, sizes in by.items():
        widths = [_box(svg)[2] - _box(svg)[0] for svg in sizes]
        assert len(widths) >= 2, pid
        assert all(b - a >= 10 for a, b in zip(widths, widths[1:], strict=False)), (pid, widths)
        assert len(set(sizes)) == len(sizes), pid


def test_only_the_eight_types_draw_with_these_shapes_and_looks() -> None:
    """No other type is drawn with the redrawn shapes, and none gets a param from their words."""
    from synthetic_ecommerce_data.domains.retail import bed_watch_looks

    shapes = {shape for _, shape in FEWEST}
    others = [r for r in scale.templates() if r["product_type"] not in {t for t, _ in FEWEST}]
    assert len(others) > 1000
    assert [r["title"] for r in others if r["drawing"]["shape"] in shapes] == []
    assert [r["title"] for r in others if bed_watch_looks.params(r, r["skus"][0])] == []


def _params(title: str) -> dict[str, str]:
    """The drawing params of the first SKU of the one built template with this title."""
    found = [r for r in scale.templates() if r["title"] == title]
    assert found, title
    return export.colorway_drawing(found[0], found[0]["skus"][0])["params"]


def _svg(title: str) -> str:
    found = [
        svg
        for category in FEWEST
        for rec, _, svg in _pictures(category)
        if rec["title"] == title
    ]  # fmt: skip
    assert found, title
    return found[0].decode()
