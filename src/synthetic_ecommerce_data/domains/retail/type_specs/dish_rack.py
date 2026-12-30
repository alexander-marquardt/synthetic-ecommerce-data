"""Dish racks (gen#1450): Home > Kitchen & Dining > Dish Racks.

Four styles, each the whole drawing (:func:`kit_kitchen_serving.dish_rack`), so ``derivable`` is
False. One size each. A laundry airer is of the type Drying Racks, in ``Home > Laundry``.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kitchen_serving_rows import (
    BLACK,
    BLUE,
    CALDERBY,
    GREEN,
    GREY,
    HEARTH,
    LANTERNBY,
    NATURAL,
    RED,
    WHITE,
    YELLOW,
    decoy,
    goods,
    style_of,
)
from synthetic_ecommerce_data.domains.retail.tableware_rows import _cm
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _rack(code: str, title: str, brand: str, style: str, material: str, cm: float, price: float,
          description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return goods(code, title, brand, "Dish Racks", "Dish Rack", "dish_rack", style_of(style), price,
                 description, colors, a("material", "Material", material),
                 _cm("item_width", "Item width", cm))  # fmt: skip


ROWS = (
    _rack("DRKSGL", "Single-Tier Dish Rack with Drip Tray", HEARTH, "Single-Tier", "Coated Steel", 43, 22.0,
          "A 43 cm wide drying rack for a family's plates, over a tray that catches the drips.",
          (BLACK, WHITE, RED, BLUE)),
    _rack("DRKTWO", "Two-Tier Dish Rack", CALDERBY, "Two-Tier", "Coated Steel", 42, 38.0,
          "Cups on top and plates below, so a 42 cm wide drying rack holds a whole dinner's dishes.",
          (BLACK, GREY, WHITE, GREEN)),
    _rack("DRKSNK", "Over-the-Sink Dish Rack", LANTERNBY, "Over-the-Sink", "Coated Steel", 85, 49.0,
          "Stands on the counter either side of an 85 cm sink and drips straight into it.",
          (BLACK, WHITE)),
    _rack("DRKFLD", "Folding Bamboo Dish Rack", LANTERNBY, "Folding", "Bamboo", 42, 19.0,
          "Crossed slats hold plates upright to dry, then fold flat to slide beside the refrigerator.",
          (NATURAL, YELLOW)),
)  # fmt: skip


SPEC = TypeSpec(
    key="dish_rack",
    department="Home",
    product_type="Dish Rack",
    rows=ROWS,
    decoys=(
        Decoy(4, "steel dish rack", "vocabulary", decoy(ROWS[3], "DRKDSP", "Steel Pan Folding Dish Rack", CALDERBY,
              "A folding rack with its slats set wide enough apart for a steel pan.", NATURAL)),
        Decoy(6, "yellow dish rack", "generic", decoy(ROWS[0], "DRKDYB", "Yellow Brook Single-Tier Dish Rack", LANTERNBY,
              "From the Yellow Brook range: a one-level drying rack over a drip tray, in green.", GREEN)),
    ),
)  # fmt: skip
