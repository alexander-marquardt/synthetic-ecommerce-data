"""Acrylic Paint (gen#1450): Office & School > Art Supplies > Acrylic Paints.

Three containers, each the whole drawing (:func:`kit_craft_supplies.acrylic_paint`), so
``derivable`` is False. A SKU is one paint color, sold singly; the volume is an attribute.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import craft_supplies_rows as cs
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a

_PATH = (*cs.ART, "Acrylic Paints")


def _paint(code: str, title: str, brand: str, container: str, ml: int, finish: str, price: float,
           description: str) -> Row:  # fmt: skip
    return cs.goods(code, title, brand, _PATH, "Acrylic Paint", a("container", "Container", container), price,
                    description, cs.SIX, ("volume", "Volume", str(ml), "MLT"), a("finish", "Finish", finish))  # fmt: skip


ROWS = (
    _paint("APTTUB", "Heavy Body Acrylic Paint Tube", cs.CALDERBY, "Tube", 75, "Satin", 7.0,
           "A thick 75 ml artist paint that holds a brush or knife mark, for canvas, board and paper. Dries water-resistant."),
    _paint("APTBTL", "Craft Acrylic Paint Squeeze Bottle", cs.LANTERNBY, "Bottle", 120, "Matte", 3.0,
           "A fluid 120 ml paint for wood, terracotta, canvas and paper crafts, in a squeeze bottle with a flip cap."),
    _paint("APTJAR", "Student Acrylic Paint Jar", cs.THISTLE, "Jar", 500, "Gloss", 12.0,
           "A 500 ml jar of bright, washable-from-brushes paint for classrooms, posters and large pieces."),
)  # fmt: skip

SPEC = TypeSpec(
    key="acrylic_paint",
    department=cs.DEPARTMENT,
    product_type="Acrylic Paint",
    rows=ROWS,
    decoys=(
        Decoy(4, "gold acrylic paint", "vocabulary", cs.decoy(ROWS[2], "APTDGL", "Gold Lid Student Acrylic Paint Jar", cs.LANTERNBY,
              "A classroom jar of acrylic paint, its screw lid printed with a gold band; the paint is blue.", cs.BLUE)),
        Decoy(6, "black acrylic paint", "generic", cs.decoy(ROWS[0], "APTDBS", "Black Swan Heavy Body Acrylic Paint Tube", cs.THISTLE,
              "From the Black Swan range: a heavy body artist paint, in red.", cs.RED)),
    ),
)  # fmt: skip
