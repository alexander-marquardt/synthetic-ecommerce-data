"""Food trays (gen#1450): Home > Kitchen & Dining > Food Trays.

Four styles, each the whole drawing (:func:`kit_kitchen_serving.food_tray`), so ``derivable`` is
False. One size each. A tray that only decorates a room is a Decorative Tray (``decor_rows``).
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kitchen_serving_rows as ks
from synthetic_ecommerce_data.domains.retail.tableware_rows import DISHWASHER, _cm
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _tray(code: str, title: str, brand: str, style: str, material: str, cm: float, price: float,
          description: str, colors: tuple[tuple, ...], *attrs: tuple) -> Row:  # fmt: skip
    return ks.goods(code, title, brand, "Food Trays", "Food Tray", "food_tray", ks.style_of(style), price,
                 description, colors, a("material", "Material", material),
                 _cm("item_width", "Item width", cm), *attrs)  # fmt: skip


ROWS = (
    _tray("FTRCAF", "Cafeteria Food Tray", ks.HEARTH, "Cafeteria", "Plastic", 45, 9.0,
          "A stackable 45 cm wide tray with a raised lip and a textured floor, for a burger and fries or a buffet line.",
          (ks.RED, ks.BLUE, ks.GREEN, ks.YELLOW, ks.BLACK), DISHWASHER),
    _tray("FTRRND", "Round Serving Food Tray", ks.CALDERBY, "Round", "Fiberglass", 35, 18.0,
          "A 35 cm waiter's tray with a non-slip ribbed floor that keeps glasses from sliding.",
          (ks.BLACK, ks.RED, ks.GREY), DISHWASHER),
    _tray("FTRDIV", "Divided Lunch Food Tray", ks.LANTERNBY, "Divided", "Melamine", 38, 11.0,
          "A 38 cm wide tray with five wells, so the peas stay out of the applesauce.",
          (ks.WHITE, ks.BLUE, ks.GREEN, ks.YELLOW), DISHWASHER),
    _tray("FTRHAN", "Breakfast Food Tray with Handles", ks.LANTERNBY, "Handled", "Bamboo", 50, 26.0,
          "A 50 cm wide tray with deep sides and a cut-out grip at each end, for breakfast in bed. Hand wash.",
          (ks.NATURAL, ks.WHITE, ks.BLACK)),
)  # fmt: skip


SPEC = TypeSpec(
    key="food_tray",
    department="Home",
    product_type="Food Tray",
    rows=ROWS,
    decoys=(
        Decoy(4, "red food tray", "vocabulary", ks.decoy(ROWS[2], "FTRDRM", "Red Meat Divided Food Tray", ks.CALDERBY,
              "A divided tray with one large well, deep enough for red meat and its gravy.", ks.GREY)),
        Decoy(6, "green food tray", "generic", ks.decoy(ROWS[1], "FTRDGM", "Green Meadow Round Food Tray", ks.HEARTH,
              "From the Green Meadow range: a round waiter's tray with a non-slip floor, in blue.", ks.BLUE)),
    ),
)  # fmt: skip
