"""Craft Foam (gen#1450): Office & School > Art Supplies > Craft Foam.

Four forms, each the whole drawing (:func:`kit_craft_supplies.craft_foam`): blocks, balls and
cones of polystyrene to carve and cover, and sheets of EVA foam to cut, so ``derivable`` is False.
A SKU is one color, a pack sold singly; the count in the pack is an attribute.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import craft_supplies_rows as cs
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a, count

_PATH = (*cs.ART, "Craft Foam")


def _foam(code: str, title: str, brand: str, form: str, made_of: str, n: int, price: float,
          description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return cs.goods(code, title, brand, _PATH, "Craft Foam", a("form", "Form", form), price, description,
                    colors, cs.material(made_of), count("piece_count", "Piece count", n))  # fmt: skip


ROWS = (
    _foam("CFMBLK", "Polystyrene Craft Foam Blocks", cs.CALDERBY, "Block", "Polystyrene", 6, 9.0,
          "Six 20 x 10 x 5 cm blocks to carve, stack and push stems into, for models, displays and flower arrangements.",
          (cs.WHITE, cs.GREEN)),
    _foam("CFMBAL", "Polystyrene Craft Foam Balls", cs.LANTERNBY, "Ball", "Polystyrene", 12, 7.0,
          "Twelve smooth balls of 5 to 10 cm, to paint or cover, for ornaments, planets and snowmen.", (cs.WHITE,)),
    _foam("CFMSHT", "EVA Craft Foam Sheets", cs.THISTLE, "Sheet", "EVA Foam", 10, 8.0,
          "Ten A4 sheets of 2 mm foam that cut with scissors and stick with glue, for masks, cards and classroom crafts.",
          cs.SIX),
    _foam("CFMCON", "Polystyrene Craft Foam Cones", cs.CALDERBY, "Cone", "Polystyrene", 4, 8.0,
          "Four 30 cm cones to cover with ribbon, paper or sweets, for table trees and centerpieces.", (cs.WHITE, cs.GREEN)),
)  # fmt: skip

SPEC = TypeSpec(
    key="craft_foam",
    department=cs.DEPARTMENT,
    product_type="Craft Foam",
    rows=ROWS,
    decoys=(
        Decoy(4, "glitter craft foam", "vocabulary", cs.decoy(ROWS[2], "CFMDGG", "Glitter Glue Ready EVA Craft Foam Sheets", cs.CALDERBY,
              "Plain foam sheets with a smooth face that takes glitter glue and paint.", cs.YELLOW)),
        Decoy(6, "red craft foam", "generic", cs.decoy(ROWS[0], "CFMDRB", "Red Barn Polystyrene Craft Foam Blocks", cs.THISTLE,
              "From the Red Barn range: white foam blocks to carve.", cs.WHITE)),
    ),
)  # fmt: skip
