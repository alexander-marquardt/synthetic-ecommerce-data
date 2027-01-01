"""Eyewear: the options each spec declares (gen#413, gen#1183).

The reading glasses are sold by strength, +1.00 to +3.00 (gen#1520, slice 3).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.type_registry import Option

MOVED: dict[str, list[Option]] = {
    "reading_glasses": [Option("strength", "lens_strength", "Lens strength")],
}
