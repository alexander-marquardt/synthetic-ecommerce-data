"""Baby food."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("BAB", "Apple & Pear"): "apple puree ({50-60}%), pear puree ({25-35}%), water, rice flour, vitamin c",
    ("BAB", "Sweet Potato & Carrot"): "sweet potato ({40-50}%), carrot ({30-40}%), water, sunflower oil, vitamin c",
    ("BAB", "Banana & Mango"): "banana puree, mango puree, water, apple juice, vitamin c",
    ("BAB", "Creamy Porridge"): "oat flour, skimmed milk powder, water, sunflower oil, iron, vitamin d",
}  # fmt: skip

BASE_ROWS = """
pears: pear puree
"""
