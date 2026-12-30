"""Cutlery drainers (gen#1450): Home > Kitchen & Dining > Cutlery Drainers.

Three styles, each the whole drawing (:func:`kit_kitchen_serving.cutlery_drainer`), so
``derivable`` is False. One size each.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kitchen_serving_rows as ks
from synthetic_ecommerce_data.domains.retail.tableware_rows import DISHWASHER, _cm
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _drainer(code: str, title: str, brand: str, style: str, material: str, cm: float, price: float,
             description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return ks.goods(code, title, brand, "Cutlery Drainers", "Cutlery Drainer", "cutlery_drainer",
                 ks.style_of(style), price, description, colors, a("material", "Material", material),
                 _cm("item_width", "Item width", cm), DISHWASHER)  # fmt: skip


ROWS = (
    _drainer("CDRRND", "Round Cutlery Drainer", ks.CALDERBY, "Round", "Ceramic", 13, 16.0,
             "A 13 cm wide pot with holes all round, so forks and spoons dry standing up.",
             (ks.WHITE, ks.BLUE, ks.YELLOW)),
    _drainer("CDRDIV", "Divided Cutlery Drainer", ks.HEARTH, "Divided", "Plastic", 20, 8.0,
             "Three slotted boxes in one 20 cm wide holder keep the knives, forks and spoons apart.",
             (ks.WHITE, ks.RED, ks.GREEN, ks.GREY)),
    _drainer("CDRHNG", "Hanging Cutlery Drainer", ks.LANTERNBY, "Hanging", "Coated Steel", 18, 12.0,
             "An 18 cm wide basket that hooks over a dish rack or a rail and frees the counter.",
             (ks.BLACK, ks.WHITE, ks.RED)),
)  # fmt: skip


SPEC = TypeSpec(
    key="cutlery_drainer",
    department="Home",
    product_type="Cutlery Drainer",
    rows=ROWS,
    decoys=(
        Decoy(4, "silver cutlery drainer", "vocabulary", ks.decoy(ROWS[1], "CDRDSC", "Silver Cutlery Drainer, Divided", ks.LANTERNBY,
              "Smooth boxes that will not scratch silver cutlery as it dries.", ks.BLUE)),
        Decoy(6, "red cutlery drainer", "generic", ks.decoy(ROWS[0], "CDRDRB", "Red Barn Round Cutlery Drainer", ks.HEARTH,
              "From the Red Barn range: a ceramic pot with holes all round, in green.", ks.GREEN)),
    ),
)  # fmt: skip
