"""Dish racks (gen#1450): Home > Kitchen & Dining > Dish Racks.

Four styles, each the whole drawing (:func:`kit_kitchen_serving.dish_rack`), so ``derivable`` is
False. One size each. A laundry airer is of the type Drying Racks, in ``Home > Laundry``.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kitchen_serving_rows as ks
from synthetic_ecommerce_data.domains.retail.tableware_rows import _cm
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _rack(code: str, title: str, brand: str, style: str, material: str, cm: float, price: float,
          description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return ks.goods(code, title, brand, "Dish Racks", "Dish Rack", "dish_rack", ks.style_of(style), price,
                 description, colors, a("material", "Material", material),
                 _cm("item_width", "Item width", cm))  # fmt: skip


ROWS = (
    _rack("DRKSGL", "Single-Tier Dish Rack with Drip Tray", ks.HEARTH, "Single-Tier", "Coated Steel", 43, 22.0,
          "A 43 cm wide drying rack for a family's plates, over a tray that catches the drips.",
          (ks.BLACK, ks.WHITE, ks.RED, ks.BLUE)),
    _rack("DRKTWO", "Two-Tier Dish Rack", ks.CALDERBY, "Two-Tier", "Coated Steel", 42, 38.0,
          "Cups on top and plates below, so a 42 cm wide drying rack holds a whole dinner's dishes.",
          (ks.BLACK, ks.GREY, ks.WHITE, ks.GREEN)),
    _rack("DRKSNK", "Over-the-Sink Dish Rack", ks.LANTERNBY, "Over-the-Sink", "Coated Steel", 85, 49.0,
          "Stands on the counter either side of an 85 cm sink and drips straight into it.",
          (ks.BLACK, ks.WHITE)),
    _rack("DRKFLD", "Folding Bamboo Dish Rack", ks.LANTERNBY, "Folding", "Bamboo", 42, 19.0,
          "Crossed slats hold plates upright to dry, then fold flat to slide beside the refrigerator.",
          (ks.NATURAL, ks.YELLOW)),
)  # fmt: skip


SPEC = TypeSpec(
    key="dish_rack",
    department="Home",
    product_type="Dish Rack",
    rows=ROWS,
    decoys=(
        Decoy(4, "steel dish rack", "vocabulary", ks.decoy(ROWS[3], "DRKDSP", "Steel Pan Folding Dish Rack", ks.CALDERBY,
              "A folding rack with its slats set wide enough apart for a steel pan.", ks.NATURAL)),
        Decoy(6, "yellow dish rack", "generic", ks.decoy(ROWS[0], "DRKDYB", "Yellow Brook Single-Tier Dish Rack", ks.LANTERNBY,
              "From the Yellow Brook range: a one-level drying rack over a drip tray, in green.", ks.GREEN)),
    ),
)  # fmt: skip
