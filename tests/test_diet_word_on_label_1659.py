"""A food pack's label keeps the word that makes the product different (gen#1659).

"Alcohol Free Lager" printed "Lager" and "Lactose Free Milk" printed "Milk". Every food whose
title says Gluten Free, Vegan, Lactose Free, Decaf, Unsalted or Alcohol Free now says so on its
pack, in letters a shopper can read.
"""

from __future__ import annotations

import re

import pytest

from synthetic_ecommerce_data.domains.retail import image_release, scale

DIET = re.compile(r"\b(?:Gluten Free|Vegan|Lactose Free|Decaf|Unsalted|Alcohol Free)\b")
#: A printed row and its letters' height, in units of the 400-unit sheet.
ROW = re.compile(r'font-size="([\d.]+)"[^>]*>([^<]*)</text>')


@pytest.fixture(scope="module")
def foods() -> list[dict]:
    """Every food template whose title holds one of the words."""
    return [
        r
        for r in scale.templates()
        if r["category_path"][0] == "Food & Drink" and DIET.search(r["title"])
    ]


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
        for sku in r["skus"]:
            svg = image_release.render(r, sku).decode()
            sizes = [float(size) for size, text in ROW.findall(svg) if word in text]
            if not sizes or max(sizes) < 10:
                small.append((r["title"], sku["sku"], sizes))
    assert small == []
