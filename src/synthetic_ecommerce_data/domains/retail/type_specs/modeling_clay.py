"""Modeling Clay (gen#1450): Office & School > Art Supplies > Modeling Clay.

Three kinds of clay, each the whole drawing (:func:`kit_craft_supplies.modeling_clay`): air dry
clay as a cut block, polymer clay as two scored oven-bake bars and oil-based clay as a row of
sticks, so ``derivable`` is False. A SKU is one clay color, sold singly; the weight is an attribute.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import craft_supplies_rows as cs
from synthetic_ecommerce_data.domains.retail.toys_play_common import measured
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a

_PATH = (*cs.ART, "Modeling Clay")


def _clay(code: str, title: str, brand: str, clay_type: str, kg: float, price: float, description: str,
          colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return cs.goods(code, title, brand, _PATH, "Modeling Clay", a("clay_type", "Clay type", clay_type), price,
                    description, colors, measured("weight", "Weight", kg, "KGM"))  # fmt: skip


ROWS = (
    _clay("MCLAIR", "Air Dry Modeling Clay", cs.CALDERBY, "Air Dry", 1.0, 9.0,
          "A 1 kg block of smooth clay that hardens in the air in a day or two, no kiln or oven needed. Sand and paint it when dry.",
          (cs.WHITE, cs.TERRACOTTA, cs.GREY)),
    _clay("MCLPOL", "Oven-Bake Polymer Modeling Clay", cs.LANTERNBY, "Polymer", 0.112, 4.0,
          "Two 56 g bars of soft clay that stays workable until it is baked hard in a home oven, for beads, charms and figures.",
          cs.SIX),
    _clay("MCLOIL", "Non-Drying Oil-Based Modeling Clay", cs.THISTLE, "Oil-Based", 0.45, 6.0,
          "Five sticks of clay that never dries, to model, squash and model again, for animation and practice.",
          (cs.RED, cs.BLUE, cs.GREEN, cs.YELLOW)),
)  # fmt: skip

SPEC = TypeSpec(
    key="modeling_clay",
    department=cs.DEPARTMENT,
    product_type="Modeling Clay",
    rows=ROWS,
    decoys=(
        Decoy(4, "black modeling clay", "vocabulary", cs.decoy(ROWS[2], "MCLDBT", "Black Tray Non-Drying Oil-Based Modeling Clay", cs.CALDERBY,
              "Sticks of yellow clay that never dries, packed in a black plastic tray.", cs.YELLOW)),
        Decoy(6, "green modeling clay", "generic", cs.decoy(ROWS[0], "MCLDGV", "Green Valley Air Dry Modeling Clay", cs.LANTERNBY,
              "From the Green Valley range: a block of white clay that hardens in the air.", cs.WHITE)),
    ),
)  # fmt: skip
