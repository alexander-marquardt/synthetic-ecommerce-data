"""Pitchers (gen#1450): Home > Kitchen & Dining > Pitchers.

Four styles, each the whole drawing (:func:`kit_kitchen_serving.pitcher`), so ``derivable`` is
False. One size each: the capacity is an attribute. The glass one is clear and carries no color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import kitchen_serving_rows as ks
from synthetic_ecommerce_data.domains.retail.tableware_rows import CLEAR, DISHWASHER, _ml
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _pitcher(code: str, title: str, brand: str, style: str, material: str, ml: int, price: float,
             description: str, colors: tuple[tuple, ...], *attrs: tuple) -> Row:  # fmt: skip
    return ks.goods(code, title, brand, "Pitchers", "Pitcher", "pitcher", ks.style_of(style), price,
                 description, colors, a("material", "Material", material), _ml(ml), *attrs)  # fmt: skip


ROWS = (
    replace(_pitcher("PITGLS", "Straight-Sided Glass Pitcher", ks.LANTERNBY, "Straight-Sided", "Glass", 1800, 24.0,
                     "A clear 1800 ml pitcher for iced tea, lemonade or water, with a wide mouth that takes ice and fruit.",
                     (CLEAR,), DISHWASHER), colorless=True),
    _pitcher("PITRND", "Rounded Stoneware Pitcher", ks.CALDERBY, "Rounded", "Stoneware", 1500, 32.0,
             "A glazed 1500 ml pitcher with a full belly and an easy handle, for milk, gravy or a bunch of flowers.",
             (ks.BLUE, ks.WHITE, ks.GREEN, ks.CREAM), DISHWASHER),
    _pitcher("PITSLM", "Slim Plastic Pitcher with Lid", ks.HEARTH, "Slim", "Plastic", 2200, 13.0,
             "A 2200 ml pitcher that fits a refrigerator door, with a flip lid and a window that shows how much is left.",
             (ks.WHITE, ks.RED, ks.BLUE, ks.YELLOW), DISHWASHER),
    _pitcher("PITFRM", "Farmhouse Enamel Pitcher", ks.LANTERNBY, "Farmhouse", "Enamel", 2000, 28.0,
             "A 2000 ml steel pitcher coated in enamel, with a flared mouth and a dark rolled rim. Hand wash.",
             (ks.WHITE, ks.RED, ks.BLACK, ks.YELLOW)),
)  # fmt: skip


SPEC = TypeSpec(
    key="pitcher",
    department="Home",
    product_type="Pitcher",
    rows=ROWS,
    decoys=(
        Decoy(4, "glass pitcher", "vocabulary", ks.decoy(ROWS[2], "PITDGS", "Glass Shelf Slim Pitcher", ks.LANTERNBY,
              "A light pitcher, slim enough to stand on the glass shelf of a small refrigerator.", ks.GREEN)),
        Decoy(6, "blue pitcher", "generic", ks.decoy(ROWS[3], "PITDBH", "Blue Heron Farmhouse Pitcher", ks.CALDERBY,
              "From the Blue Heron range: an enamel pitcher with a flared mouth, in cream.", ks.CREAM)),
    ),
)  # fmt: skip
