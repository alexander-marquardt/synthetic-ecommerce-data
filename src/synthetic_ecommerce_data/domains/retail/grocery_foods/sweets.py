"""Sweets: the mixed sweets, wine gums and grape chews."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "SWT": "natural flavoring, color (anthocyanins)",
}

HEAD = {
    ("SWT", "Fruit Gums"): "glucose syrup, sugar, modified maize starch, fruit juice from concentrate ({1-3}%), glazing agent (beeswax)",
    ("SWT", "Lemon Sherbets"): "sugar, glucose syrup, dextrose, lemon oil, sodium bicarbonate",
    ("SWT", "Mint Imperials"): "sugar, glucose syrup, peppermint oil, maize starch, citric acid",
    ("SWT", "Fizzy Cola"): "glucose syrup, sugar, modified maize starch, cola flavoring, glazing agent (beeswax)",
    ("SWT", "Toffee"): "sugar, glucose syrup, condensed skimmed milk, butter ({4-8}%), salt",
    ("SWT", "Vegan Jellies"): "glucose syrup, sugar, modified maize starch, fruit juice from concentrate, citric acid",
    ("GCH", "Grape Fruit Chews"): "glucose syrup, sugar, gelatine, concentrated grape juice ({2-5}%), citric acid, natural flavoring",
    ("GCH", "Grape Jellies"): "glucose syrup, sugar, modified maize starch, concentrated grape juice ({2-5}%), citric acid, natural flavoring",
    ("WGM", "Wine Gums"): "glucose syrup, sugar, gelatine, wine flavoring, acid (citric acid), color (anthocyanins)",
    ("WGM", "Sour Wine Gums"): "glucose syrup, sugar, gelatine, citric acid, wine flavoring, color (anthocyanins)",
    ("WGM", "Vegan Wine Gums"): "glucose syrup, sugar, modified maize starch, wine flavoring, citric acid, color (anthocyanins)",
}  # fmt: skip

BASE_ROWS = """
wine: wine flavoring
cola: cola flavoring
citric acid: acid (citric acid)
gelatine: gelatine
beeswax: glazing agent (beeswax)
"""
