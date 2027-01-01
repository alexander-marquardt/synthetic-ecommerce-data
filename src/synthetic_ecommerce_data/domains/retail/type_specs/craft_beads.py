"""Craft Beads (gen#1450): Office & School > Art Supplies > Craft Beads.

Four kinds of bead, each the whole drawing (:func:`kit_craft_supplies.craft_beads`, a clear tray
of them), so ``derivable`` is False. A SKU is one bead color, sold singly; the count of beads in
the pack is an attribute. The bead kits for children stay in Toys (``Arts and Crafts Kit``).
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import craft_supplies_rows as cs
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a, count

_PATH = (*cs.ART, "Craft Beads")


def _beads(code: str, title: str, brand: str, bead_type: str, made_of: str, n: int, price: float,
           description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return cs.goods(code, title, brand, _PATH, "Craft Beads", a("bead_type", "Bead type", bead_type), price,
                    description, colors, cs.material(made_of), count("bead_count", "Beads in pack", n))  # fmt: skip


ROWS = (
    _beads("CBDPNY", "Pony Craft Beads", cs.CALDERBY, "Pony", "Plastic", 500, 5.0,
           "500 barrel beads of 9 mm with a wide hole, for lacing, hair braids, key rings and bracelets.", cs.SIX),
    _beads("CBDSED", "Glass Seed Craft Beads", cs.LANTERNBY, "Seed", "Glass", 2000, 6.0,
           "2000 small round glass beads of 3 mm, for bead weaving, embroidery and fine jewelry.", cs.SIX),
    _beads("CBDWOD", "Round Wooden Craft Beads", cs.THISTLE, "Wooden", "Wood", 200, 7.0,
           "200 smooth round wooden beads of 16 mm, for macrame, garlands and teething-free decorations.",
           (cs.NATURAL, cs.RED, cs.BLUE, cs.BLACK)),
    _beads("CBDLTR", "Alphabet Letter Craft Beads", cs.CALDERBY, "Letter", "Plastic", 300, 6.0,
           "300 cube beads of 7 mm, each printed with a letter, to spell names on bracelets.",
           (cs.WHITE, cs.BLACK, cs.PINK)),
)  # fmt: skip

SPEC = TypeSpec(
    key="craft_beads",
    department=cs.DEPARTMENT,
    product_type="Craft Beads",
    rows=ROWS,
    decoys=(
        Decoy(4, "jar craft beads", "vocabulary", cs.decoy(ROWS[0], "CBDDJR", "Jar Lid Pony Craft Beads", cs.LANTERNBY,
              "Pony beads in a bag, to decorate a jar lid or a gift tag.", cs.GREEN)),
        Decoy(6, "gold craft beads", "generic", cs.decoy(ROWS[2], "CBDDGC", "Gold Coast Round Wooden Craft Beads", cs.CALDERBY,
              "From the Gold Coast range: round wooden beads painted blue.", cs.BLUE)),
    ),
)  # fmt: skip
