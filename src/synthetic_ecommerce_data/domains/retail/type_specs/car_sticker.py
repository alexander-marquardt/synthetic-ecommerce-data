"""Car stickers (gen#1450): Automotive > Exterior > Car Stickers.

Three designs, each the whole drawing (:func:`kit_car_accessories.car_sticker`), so ``derivable``
is False. One size each, sold by the color of the vinyl.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import car_accessories_rows as ca
from synthetic_ecommerce_data.domains.retail.automotive_rows import (
    BLACK,
    BLUE,
    DRAYFIELD,
    GREEN,
    KESTROVA,
    OSTREL,
    RED,
    WHITE,
    YELLOW,
    _decoy,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import OWNED


def _sticker(code: str, title: str, brand: str, design: str, price: float, description: str,
             colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return ca.goods(code, title, ca.STICKERS, "Car Sticker", "car_sticker", a("design", "Design", design),
                    brand, price, description, colors, ca.material("Vinyl"), a("finish", "Finish", "Matte"))  # fmt: skip


ROWS = (
    _sticker("AUSMTN", "Mountain Range Car Sticker", OSTREL, "Mountains", 6.0,
             "A 10 in die-cut decal of peaks over a line, for a back window or a bumper. Applies with its transfer tape.", (WHITE, BLACK, RED, BLUE)),
    _sticker("AUSPAW", "Paw Prints Car Sticker", DRAYFIELD, "Paw Prints", 5.0,
             "Three paw prints walking up a window, cut from outdoor vinyl that lasts through car washes.", (WHITE, BLACK, YELLOW, GREEN)),
    _sticker("AUSWAV", "Ocean Wave Car Sticker", KESTROVA, "Wave", 6.0,
             "A curling wave over a line of water, for a window, a bumper or a board.", (BLUE, WHITE, BLACK, GREEN)),
)  # fmt: skip

SPEC = TypeSpec(
    key="car_sticker",
    department="Automotive",
    product_type="Car Sticker",
    rows=ROWS,
    owners=OWNED,
    decoys=(
        Decoy(4, "reflective car sticker", "vocabulary", replace(_decoy("AUSDRF", "Reflective-Look Mountain Range Car Sticker",
              "A matte vinyl decal: it looks bright by day and does not reflect headlights.", ROWS[0], KESTROVA), colors=(WHITE,))),
        Decoy(6, "red car sticker", "generic", replace(_decoy("AUSDRX", "Red Fox Paw Prints Car Sticker",
              "From the Red Fox range: three paw prints in black vinyl.", ROWS[1], OSTREL), colors=(BLACK,))),
    ),
)  # fmt: skip
