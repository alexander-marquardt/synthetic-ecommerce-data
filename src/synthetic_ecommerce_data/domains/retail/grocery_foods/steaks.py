"""Fresh steaks."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("SKS", "Sirloin Steak"): "beef sirloin ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKR", "Ribeye Steak"): "beef ribeye ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKU", "Rump Steak"): "beef rump ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKF", "Fillet Steak"): "beef fillet ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKC", "Chuck Steak"): "beef chuck ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKT", "T-Bone Steak"): "beef t-bone ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKL", "Flank Steak"): "beef flank ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
    ("SKW", "Skirt Steak"): "beef skirt ({93-97}%), rapeseed oil, sea salt, black pepper, garlic",
}  # fmt: skip

BASE_ROWS = """
beef: beef chuck; beef fillet; beef flank; beef ribeye; beef rump; beef sirloin; beef skirt; beef t-bone
"""
