"""Goga Cola and Schlepsi Cola (#1462): a sugar-free cola lists sweeteners and no sugar."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "GGC": "natural flavoring, caffeine",
    "SLC": "natural flavoring, caffeine",
}

HEAD = {
    ("GGC", "Original"): "carbonated water, sugar, color (caramel e150d), phosphoric acid",
    ("GGC", "Zero Sugar"): "carbonated water, color (caramel e150d), phosphoric acid, sweeteners (aspartame, acesulfame k)",
    ("GGC", "Diet"): "carbonated water, color (caramel e150d), phosphoric acid, sweeteners (sucralose, acesulfame k), citric acid",
    ("GGC", "Cherry"): "carbonated water, sugar, cherry juice from concentrate ({1-2}%), color (caramel e150d), phosphoric acid",
    ("GGC", "Vanilla"): "carbonated water, sugar, color (caramel e150d), phosphoric acid, vanilla extract",
    ("SLC", "Original"): "carbonated water, sugar, color (caramel e150d), phosphoric acid",
    ("SLC", "Zero Sugar"): "carbonated water, color (caramel e150d), phosphoric acid, sweeteners (aspartame, acesulfame k)",
    ("SLC", "Diet"): "carbonated water, color (caramel e150d), phosphoric acid, sweeteners (sucralose, acesulfame k), citric acid",
    ("SLC", "Cherry"): "carbonated water, sugar, cherry juice from concentrate ({1-2}%), color (caramel e150d), phosphoric acid",
    ("SLC", "Vanilla"): "carbonated water, sugar, color (caramel e150d), phosphoric acid, vanilla extract",
}  # fmt: skip

BASE_ROWS = """
aspartame: sweeteners (aspartame, acesulfame k)
"""
