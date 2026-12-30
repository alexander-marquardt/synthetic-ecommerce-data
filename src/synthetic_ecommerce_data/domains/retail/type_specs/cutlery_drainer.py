"""Cutlery drainers (gen#1450): Home > Kitchen & Dining > Cutlery Drainers.

Three styles, each the whole drawing (:func:`kit_kitchen_serving.cutlery_drainer`), so
``derivable`` is False. One size each.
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
    RED,
    WHITE,
    YELLOW,
    decoy,
    goods,
    style_of,
)
from synthetic_ecommerce_data.domains.retail.tableware_rows import DISHWASHER, _cm
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _drainer(code: str, title: str, brand: str, style: str, material: str, cm: float, price: float,
             description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return goods(code, title, brand, "Cutlery Drainers", "Cutlery Drainer", "cutlery_drainer",
                 style_of(style), price, description, colors, a("material", "Material", material),
                 _cm("item_width", "Item width", cm), DISHWASHER)  # fmt: skip


ROWS = (
    _drainer("CDRRND", "Round Cutlery Drainer", CALDERBY, "Round", "Ceramic", 13, 16.0,
             "A 13 cm wide pot with holes all round, so forks and spoons dry standing up.",
             (WHITE, BLUE, YELLOW)),
    _drainer("CDRDIV", "Divided Cutlery Drainer", HEARTH, "Divided", "Plastic", 20, 8.0,
             "Three slotted boxes in one 20 cm wide holder keep the knives, forks and spoons apart.",
             (WHITE, RED, GREEN, GREY)),
    _drainer("CDRHNG", "Hanging Cutlery Drainer", LANTERNBY, "Hanging", "Coated Steel", 18, 12.0,
             "An 18 cm wide basket that hooks over a dish rack or a rail and frees the counter.",
             (BLACK, WHITE, RED)),
)  # fmt: skip


SPEC = TypeSpec(
    key="cutlery_drainer",
    department="Home",
    product_type="Cutlery Drainer",
    rows=ROWS,
    decoys=(
        Decoy(4, "silver cutlery drainer", "vocabulary", decoy(ROWS[1], "CDRDSC", "Silver Cutlery Drainer, Divided", LANTERNBY,
              "Smooth boxes that will not scratch silver cutlery as it dries.", BLUE)),
        Decoy(6, "red cutlery drainer", "generic", decoy(ROWS[0], "CDRDRB", "Red Barn Round Cutlery Drainer", HEARTH,
              "From the Red Barn range: a ceramic pot with holes all round, in green.", GREEN)),
    ),
)  # fmt: skip
