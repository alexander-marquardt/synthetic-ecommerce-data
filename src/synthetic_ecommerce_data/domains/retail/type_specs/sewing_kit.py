"""Sewing Kit (gen#1450): Office & School > Sewing & Knitting > Sewing Kits.

Three styles, each the whole drawing (:func:`kit_craft_supplies.sewing_kit`, the kit open with its
spools in it), so ``derivable`` is False. A SKU is one case color, sold singly; the number of
pieces is an attribute. The thread on the spools keeps its own colors.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import craft_supplies_rows as cs
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a, count

_PATH = (*cs.SEWING, "Sewing Kits")


def _kit(code: str, title: str, brand: str, style: str, made_of: str, pieces: int, price: float,
         description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return cs.goods(code, title, brand, _PATH, "Sewing Kit", a("style", "Style", style), price, description,
                    colors, cs.material(made_of), count("piece_count", "Piece count", pieces))  # fmt: skip


ROWS = (
    _kit("SWKTRV", "Travel Sewing Kit", cs.PURLWICK, "Travel", "Polyester", 40, 9.0,
         "A zip case with six spools of thread, needles, pins, a threader, a tape measure and folding scissors, for repairs on the go.",
         cs.SIX),
    _kit("SWKBSK", "Woven Basket Sewing Kit", cs.BOBBINMERE, "Basket", "Seagrass", 90, 29.0,
         "A lidded basket filled with twelve spools of thread, needles, pins, a pincushion, scissors and a seam ripper.",
         (cs.NATURAL, cs.RED, cs.BLUE)),
    _kit("SWKBOX", "Compartment Box Sewing Kit", cs.PURLWICK, "Box", "Plastic", 120, 19.0,
         "A clear-lidded box of nine compartments, each with a spool of thread, and a tray of needles, pins and buttons.",
         (cs.WHITE, cs.BLACK, cs.GREEN)),
)  # fmt: skip

SPEC = TypeSpec(
    key="sewing_kit",
    department=cs.DEPARTMENT,
    product_type="Sewing Kit",
    owners=cs.OWNERS,
    rows=ROWS,
    decoys=(
        Decoy(4, "leather sewing kit", "vocabulary", cs.decoy(ROWS[0], "SWKDLT", "Leather Tab Travel Sewing Kit", cs.BOBBINMERE,
              "A fabric zip case with a pull tab, holding thread, needles and scissors for clothes.", cs.BLUE)),
        Decoy(6, "blue sewing kit", "generic", cs.decoy(ROWS[1], "SWKDBB", "Blue Bay Woven Basket Sewing Kit", cs.PURLWICK,
              "From the Blue Bay range: a red lidded basket filled with thread and notions.", cs.RED)),
    ),
)  # fmt: skip
