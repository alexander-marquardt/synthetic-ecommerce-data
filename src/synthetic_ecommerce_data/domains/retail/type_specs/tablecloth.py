"""Tablecloths (gen#1450): Home > Kitchen & Dining > Tablecloths.

Four shapes, each the whole drawing (:func:`kit_kitchen_serving.tablecloth`), so ``derivable`` is
False. A SKU is a color times its dimensions; a round cloth states its width both ways.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kitchen_serving_rows import (
    BLACK,
    BLUE,
    CALDERBY,
    CREAM,
    GREEN,
    GREY,
    HEARTH,
    LANTERNBY,
    RED,
    WHITE,
    YELLOW,
    decoy,
    goods,
    shape_of,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _cloth(code: str, title: str, brand: str, shape: str, material: str, description: str,
           colors: tuple[tuple, ...], sizes: tuple[tuple[str, float], ...], washable: bool) -> Row:  # fmt: skip
    return goods(code, title, brand, "Tablecloths", "Tablecloth", "tablecloth", shape_of(shape),
                 sizes[0][1], description, colors, a("material", "Material", material),
                 *((a("washable", "Washable", "Yes"),) if washable else ()), sizes=sizes, size_key="dimensions",
                 axis_name="Dimensions")  # fmt: skip


ROWS = (
    _cloth("TCLREC", "Rectangular Cotton Tablecloth", CALDERBY, "Rectangular", "Cotton",
           "A plain woven cloth with a stitched hem, for every day or a holiday dinner.",
           (WHITE, RED, GREEN, BLUE),
           (("140 x 180 cm", 24.0), ("140 x 240 cm", 30.0), ("150 x 300 cm", 38.0)), True),
    _cloth("TCLSQR", "Square Linen Tablecloth", LANTERNBY, "Square", "Linen",
           "Soft washed linen for a small table, with a neat border set in from the edge.",
           (CREAM, BLUE, GREY), (("130 x 130 cm", 34.0), ("150 x 150 cm", 42.0)), True),
    _cloth("TCLRND", "Round Polyester Tablecloth", HEARTH, "Round", "Polyester",
           "Falls to the floor on a party table and comes out of the dryer without a crease.",
           (WHITE, BLACK, RED), (("230 x 230 cm", 22.0), ("275 x 275 cm", 28.0), ("305 x 305 cm", 33.0)), True),
    _cloth("TCLOVL", "Oval Wipe-Clean Tablecloth", LANTERNBY, "Oval", "Vinyl",
           "A soft-backed cloth for an oval family table: spills wipe off with a damp sponge.",
           (YELLOW, GREEN, WHITE), (("150 x 210 cm", 19.0), ("150 x 260 cm", 24.0)), False),
)  # fmt: skip


SPEC = TypeSpec(
    key="tablecloth",
    department="Home",
    product_type="Tablecloth",
    rows=ROWS,
    decoys=(
        Decoy(4, "red tablecloth", "vocabulary", decoy(ROWS[3], "TCLDRW", "Red Wine Proof Oval Tablecloth", CALDERBY,
              "A wipe-clean cloth that red wine beads on, instead of soaking in.", CREAM)),
        Decoy(6, "green tablecloth", "generic", decoy(ROWS[0], "TCLDGO", "Green Orchard Rectangular Tablecloth", HEARTH,
              "From the Green Orchard range: a plain cotton cloth with a stitched hem, in yellow.", YELLOW)),
    ),
)  # fmt: skip
