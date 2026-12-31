"""Iron-On Patch (gen#1450): Office & School > Sewing & Knitting > Iron-On Patches.

Four designs, each the whole drawing (:func:`kit_craft_supplies.iron_on_patch`): three
embroidered motifs and a square repair patch, so ``derivable`` is False. A SKU is one patch color,
sold singly; the width is an attribute.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import craft_supplies_rows as cs
from synthetic_ecommerce_data.domains.retail.toys_play_common import measured
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a

_PATH = (*cs.SEWING, "Iron-On Patches")


def _patch(code: str, title: str, brand: str, design: str, made_of: str, cm: int, price: float,
           description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return cs.goods(code, title, brand, _PATH, "Iron-On Patch", a("design", "Design", design), price, description,
                    colors, cs.material(made_of), measured("item_width", "Item width", cm, "CMT"))  # fmt: skip


ROWS = (
    _patch("IOPSTR", "Embroidered Star Iron-On Patch", cs.PURLWICK, "Star", "Polyester", 8, 4.0,
           "A stitched star with a heat-set glue back, to press onto a jacket, a bag or a cap with a household iron.",
           (cs.RED, cs.BLUE, cs.GREEN, cs.YELLOW, cs.BLACK)),
    _patch("IOPHRT", "Embroidered Heart Iron-On Patch", cs.BOBBINMERE, "Heart", "Polyester", 7, 4.0,
           "A stitched heart with a heat-set glue back, for jeans, jackets and school bags.", (cs.RED, cs.PINK, cs.WHITE)),
    _patch("IOPFLW", "Embroidered Flower Iron-On Patch", cs.PURLWICK, "Flower", "Polyester", 7, 4.0,
           "A stitched flower of five rounded parts with a heat-set glue back, for clothes and bags.", (cs.WHITE, cs.PINK, cs.BLUE)),
    _patch("IOPRPR", "Denim Repair Iron-On Patch", cs.BOBBINMERE, "Repair", "Denim", 12, 6.0,
           "A square of twill cloth with a heat-set glue back, to mend a torn knee or elbow from the inside or the outside.",
           (cs.BLUE, cs.BLACK, cs.GREY)),
)  # fmt: skip

SPEC = TypeSpec(
    key="iron_on_patch",
    department=cs.DEPARTMENT,
    product_type="Iron-On Patch",
    owners=cs.OWNERS,
    rows=ROWS,
    decoys=(
        Decoy(4, "denim iron-on patch", "vocabulary", cs.decoy(ROWS[1], "IOPDDJ", "Denim Jacket Heart Iron-On Patch", cs.PURLWICK,
              "A stitched heart to press onto a denim jacket.", cs.RED)),
        Decoy(6, "yellow iron-on patch", "generic", cs.decoy(ROWS[2], "IOPDYB", "Yellow Brick Embroidered Flower Iron-On Patch", cs.BOBBINMERE,
              "From the Yellow Brick range: a stitched flower in pink.", cs.PINK)),
    ),
)  # fmt: skip
