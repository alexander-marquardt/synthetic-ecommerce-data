"""Tablets are drawn as lit, shaded products, not flat outlines (gen#1549, slice 3).

Every SKU of every built template that draws a tablet is rendered on the plain sheet and measured
with #1129's sweep (``picture_fill_1129.measure``). The sweep reads a drawing as a whole, so the
parts that make a tablet look real are held by their own class in the drawing (``kit_tablet``).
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
    image_release,
    kit,
    kit_electronics,
    scale,
    sheet_extent,
)

#: The SKUs and products the built templates hold at least, so an emptied type cannot pass unseen.
FEWEST_SKUS, FEWEST_PRODUCTS = 137, 14
FLOOR = 0.50
FORMS = ("standard", "pro", "kids")
COLORS = ("#c4c7cc", "#3f6fb5", "#2d2d33", "#f2c230")
#: The lenses on the back of each form; a foam case hides the back.
BACK_LENSES = {"standard": 1, "pro": 2, "kids": 0}


@functools.cache
def _tablets() -> list[dict]:
    return [r for r in scale.templates() if r["drawing"]["shape"] == "tablet"]


def _drawn(form: str, color: str = "#3f6fb5", label: str | None = None) -> str:
    fill = kit.Fill("solid", color, color)
    return "".join(kit._drawn(kit_electronics.tablet, color, fill, label, {"form": form}))


def _boxes(svg: str, part: str) -> list[tuple[float, float, float, float]]:
    """The (x, y, width, height) of each rectangle of class ``part``."""
    size = rf'<rect class="{part}" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"'
    return [(float(x), float(y), float(w), float(h)) for x, y, w, h in re.findall(size, svg)]


def test_every_sku_is_textured_and_fills_half_the_product_area() -> None:
    short, forms, checked = [], set(), 0
    assert len(_tablets()) >= FEWEST_PRODUCTS
    for rec in _tablets():
        assert rec["skus"], rec["title"]
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            forms.add(image_release.colorway_drawing(rec, sku)["params"]["form"])
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST_SKUS
    assert forms == set(FORMS)
    assert short == [], f"{len(short)} of {checked} tablet SKUs: {short[:3]}"


def test_no_sku_leaves_its_picture() -> None:
    """The plain sheet and the served picture, which turns the tablet in its house style."""
    over, drawn = [], 0
    assert len(_tablets()) >= FEWEST_PRODUCTS
    for rec in _tablets():
        assert rec["skus"], rec["title"]
        for sku in rec["skus"]:
            for styled in (False, True):
                svg = image_release.render(rec, sku, styled=styled)
                text = svg.decode() if isinstance(svg, bytes) else svg
                drawn += 'class="reflection"' in text
                if sheet_extent.overrun(svg):
                    over.append((sku["sku"], styled))
    assert drawn >= 2 * FEWEST_SKUS
    assert over == []


@pytest.mark.parametrize("form", FORMS)
def test_a_tablet_has_a_lit_screen_a_camera_buttons_and_a_reflection(form: str) -> None:
    svg = _drawn(form)
    parts = {p: svg.count(f'class="{p}"') for p in ("glass", "screen", "camera", "reflection")}
    assert parts == {"glass": 1, "screen": 1, "camera": 1, "reflection": 2}
    assert svg.count('class="button"') == (2 if form == "kids" else 3)
    assert svg.count('class="ground"') == 1


@pytest.mark.parametrize("form", FORMS)
def test_the_front_camera_is_on_the_long_edge_of_the_glass(form: str) -> None:
    svg = _drawn(form)
    glass = _boxes(svg, "glass")
    assert len(glass) == 1
    x, y, w, h = glass[0]
    at = re.search(r'class="camera" cx="([\d.]+)" cy="([\d.]+)"', svg)
    assert at is not None
    assert h > 1.2 * w
    assert x + 0.9 * w < float(at[1]) < x + w
    assert float(at[2]) == pytest.approx(y + h / 2, abs=0.1)


@pytest.mark.parametrize("form", FORMS)
def test_the_bodys_color_is_the_records(form: str) -> None:
    """The color a shopper picks is on the body, and on the whole back where the back shows."""
    for color in COLORS:
        svg = _drawn(form, color)
        filled = re.findall(r'<(?:rect|path) class="(body|back|handle)"[^>]*fill="([^"]+)"', svg)
        filled += re.findall(r'<path [^>]*fill="([^"]+)"[^>]* class="(body|back|handle)"', svg)
        named = {(a, b) if a in {"body", "back", "handle"} else (b, a) for a, b in filled}
        shown = {"body", "handle"} if form == "kids" else {"body", "back"}
        assert named == {(part, color) for part in shown}


@pytest.mark.parametrize("form", FORMS)
def test_only_a_bare_tablet_shows_its_back_and_a_pro_has_two_lenses(form: str) -> None:
    svg = _drawn(form)
    assert svg.count('class="back"') == (form != "kids")
    assert svg.count('class="back-lens"') == BACK_LENSES[form]
    assert svg.count('class="handle"') == (form == "kids")


def test_a_foam_case_has_a_fat_corner_past_each_side() -> None:
    corners = _boxes(_drawn("kids"), "corner")
    assert len(corners) == 4
    assert {c for form in ("standard", "pro") for c in _boxes(_drawn(form), "corner")} == set()
    outline = r'<path d="M([\d.]+),[\d.]+ L([\d.]+),[^"]*" [^>]*class="body"'
    body = re.search(outline, _drawn("kids"))
    assert body is not None
    # the body's outline starts and turns a corner radius (32) in from its two sides
    left, right = float(body[1]) - 32, float(body[2]) + 32
    assert sorted(x < left for x, _, _, _ in corners) == [False, False, True, True]
    assert sorted(x + w > right for x, _, w, _ in corners) == [False, False, True, True]


def test_a_pro_has_a_larger_screen_in_the_same_glass() -> None:
    def border(form: str) -> float:
        svg = _drawn(form)
        glass = _boxes(svg, "glass")
        first = re.search(r'class="screen"><rect x="([\d.]+)"', svg)
        assert len(glass) == 1 and first is not None
        return float(first[1]) - glass[0][0]

    assert _boxes(_drawn("pro"), "glass") == _boxes(_drawn("standard"), "glass")
    assert border("pro") < 0.75 * border("standard")


@pytest.mark.parametrize("form", FORMS)
def test_a_screen_shows_a_picture_and_no_words(form: str) -> None:
    svg = _drawn(form)
    assert "<text" not in svg
    found = re.search(r'<g class="screen">(.*?)</g>', svg)
    assert found is not None
    assert len(set(re.findall(r'fill="(#[0-9a-f]{6})"', found[1]))) >= 6


def test_each_form_shows_its_own_screen() -> None:
    shown = [p for form in FORMS for p in re.findall(r'<g class="screen">(.*?)</g>', _drawn(form))]
    assert len(shown) == len(set(shown)) == len(FORMS)


@pytest.mark.parametrize("form", FORMS)
def test_every_gradient_a_tablet_paints_with_is_defined_in_it(form: str) -> None:
    svg = _drawn(form)
    used = set(re.findall(r"url\(#([^)]+)\)", svg))
    assert used
    assert used <= set(re.findall(r'<linearGradient id="([^"]+)"', svg))


@pytest.mark.parametrize("form", FORMS)
def test_a_label_is_still_printed_on_a_tablet(form: str) -> None:
    assert "Slate" in _drawn(form, label="Slate")
    assert "Slate" not in _drawn(form)


def test_a_tablet_is_the_only_type_that_draws_this_shape() -> None:
    assert {r["product_type"] for r in _tablets()} == {"Tablet"}
