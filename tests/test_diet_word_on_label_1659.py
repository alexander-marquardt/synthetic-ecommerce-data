"""A food pack's label keeps the word that makes the product different (gen#1659).

"Alcohol Free Lager" printed "Lager" and "Lactose Free Milk" printed "Milk". Every food whose
title says Gluten Free, Vegan, Lactose Free, Decaf, Unsalted or Alcohol Free now says so on its
pack, in letters a shopper can read.
"""

from __future__ import annotations

import re
from dataclasses import replace

import pytest

from synthetic_ecommerce_data.domains.retail import (
    breadth_row,
    grocery,
    image_release,
    kit,
    pack_words,
    scale,
    without_word_rows,
)

DIET = re.compile(r"\b(?:Gluten Free|Vegan|Lactose Free|Decaf|Unsalted|Alcohol Free)\b")
#: A printed row: its foot, its letters' size in units of the 400-unit sheet, and its text.
ROW = re.compile(r'<text x="[^"]+" y="([\d.]+)"[^>]*? font-size="([\d.]+)"[^>]*>([^<]*)</text>')
#: The smallest letters of a label. The neck label of a 2L cider bottle has the least room.
READABLE = 8.5


@pytest.fixture(scope="module")
def foods() -> list[dict]:
    """Every food template whose title holds one of the words."""
    return [
        r
        for r in scale.templates()
        if r["category_path"][0] == "Food & Drink" and DIET.search(r["title"])
    ]


def _labels(svg: str) -> list[tuple[str, float, float]]:
    """(text, size, foot) of each label printed: rows of one size on end are one label."""
    out: list[tuple[str, float, float]] = []
    for foot, size, text in ROW.findall(svg):
        if out and out[-1][1] == float(size):
            out[-1] = (f"{out[-1][0]} {text}", float(size), float(foot))
        else:
            out.append((text, float(size), float(foot)))
    return out


def test_every_label_holds_the_diet_word_of_its_title(foods: list[dict]) -> None:
    assert foods
    dropped = [
        (r["title"], r["drawing"]["label"])
        for r in foods
        if DIET.search(r["title"])[0] not in r["drawing"]["label"]  # type: ignore[index]
    ]
    assert dropped == []


def test_every_pack_prints_the_diet_word_in_readable_letters(foods: list[dict]) -> None:
    assert foods
    small = []
    for r in foods:
        word = DIET.search(r["title"])[0]  # type: ignore[index]
        assert r["skus"], r["title"]
        for sku in r["skus"]:
            printed = _labels(image_release.render(r, sku).decode())
            sizes = [size for text, size, _ in printed if word in text]
            if not sizes or max(sizes) < READABLE:
                small.append((r["title"], sku["sku"], sizes))
    assert small == []


@pytest.mark.parametrize(
    ("phrase", "label", "printed"),
    [
        ("Gluten Free Penne", "Penne", "Gluten Free Penne"),
        ("Vegan Dark Chocolate Selection", "Chocolate Selection", "Vegan Chocolate Selection"),
        ("Decaf Coffee", "Decaf Coffee", "Decaf Coffee"),
        ("Organic Penne", "Penne", "Penne"),
        ("Veganuary Box", "Box", "Box"),
    ],
)
def test_a_label_is_led_by_the_diet_word_it_lacks(phrase: str, label: str, printed: str) -> None:
    assert pack_words.kept(phrase, label) == printed


@pytest.mark.parametrize(
    ("title", "label"),
    [
        ("Cask Alcohol Free Stout 0%", "Alcohol Free Stout"),
        ("Cask Alcohol Free Amber Ale with Hops", "Alcohol Free Amber Ale"),
        ("Cask Amber Ale with Vegan Finings", "Amber Ale"),
    ],
)
def test_a_grocery_label_reads_the_words_of_the_product_alone(title: str, label: str) -> None:
    assert grocery.pack_label(title, "Cask") == label


@pytest.mark.parametrize(
    ("text", "settings"),
    [
        ("Cheddar Style Slices", [["Cheddar Style Slices"]]),
        ("Decaf Espresso", [["Decaf Espresso"]]),  # 14 letters
        ("Unsalted Butter", [["Unsalted Butter"], ["Unsalted", "Butter"]]),  # 15
        ("Finest Organic Vegan", [["Finest Organic Vegan"]]),
        (
            "4 x Alcohol Free Lager",
            [
                ["4 x Alcohol Free Lager"],
                ["4 x Alcohol Free", "Lager"],
                ["4 x Alcohol", "Free", "Lager"],
            ],
        ),
    ],
)
def test_only_a_long_label_with_a_diet_word_may_break(text: str, settings: list) -> None:
    assert pack_words.settings(text) == settings


@pytest.mark.parametrize(
    ("text", "width", "high", "rows"),
    [
        ("Milk", 100, 20, [("Milk", "207.0", "20.0")]),
        ("", 100, 20, [("", "207.0", "20.0")]),
        ("X", 6.2, 20, [("X", "203.5", "10.0")]),
        ("Salt & Pepper", 80.6, 20, [("Salt &amp; Pepper", "203.5", "10.0")]),
        ("Unsalted Butter", 93, 12, [("Unsalted Butter", "203.5", "10.0")]),
        ("Unsalted Butter", 99.2, 40, [("Unsalted", "196.2", "20.0"), ("Butter", "217.8", "20.0")]),
        (
            "Alcohol Free Cider", 43.4, 30,
            [("Alcohol", "192.7", "10.0"), ("Free", "203.5", "10.0"), ("Cider", "214.3", "10.0")],
        ),
    ],
)  # fmt: skip
def test_a_label_is_set_the_way_that_prints_it_largest(
    text: str, width: float, high: float, rows: list
) -> None:
    svg = pack_words.word(text, 50, 200, width, high, "#111111", "Arial")
    assert svg == "".join(
        f'<text x="50" y="{foot}" font-family="Arial" font-weight="700" font-size="{size}" '
        f'text-anchor="middle" fill="#111111">{row}</text>'
        for row, foot, size in rows
    )


@pytest.mark.parametrize("height", [44, 64, 78, 96, 104])
def test_the_rows_of_a_label_stay_between_its_top_and_the_range_name(height: float) -> None:
    marks = {"line": "Plentiful"}
    out = kit._drawn(
        lambda *_: kit._panel(100, 200, 160, height, "Gluten Free Oat Porridge"),
        "#ffffff", kit.Fill(), None, marks,
    )  # fmt: skip
    (first, size, _), (_, _, _), (foot, small, name) = [
        (float(y), float(s), text) for y, s, text in ROW.findall("".join(out))
    ]
    last = float(ROW.findall("".join(out))[1][0])
    assert name == "Plentiful"
    assert first - size * 0.74 > 200  # a capital is 0.74 of the letters' size
    assert last < foot - small * 0.74


def test_a_label_without_a_diet_word_sits_where_it_did() -> None:
    out = kit._drawn(
        lambda *_: kit._panel(100, 200, 160, 100, "Milk", 40),
        "#ffffff", kit.Fill(), None, {"line": "Plentiful"},
    )  # fmt: skip
    assert ROW.findall("".join(out))[0] == ("247.2", "32.0", "Milk")


def test_a_food_rows_label_keeps_the_word_and_another_rows_label_is_its_own() -> None:
    row: breadth_row.Row = next(r for r in without_word_rows.ROWS if r.code == "WWBUZ3")
    assert row.doc()["drawing"]["label"] == "Decaf Instant Coffee"
    bag = replace(row, title="Vegan Leather Bag", label="Bag", path=("Accessories", "Bags"))
    assert bag.doc()["drawing"]["label"] == "Bag"
    plain = replace(row, label=None)
    assert plain.doc()["drawing"]["label"] is None
