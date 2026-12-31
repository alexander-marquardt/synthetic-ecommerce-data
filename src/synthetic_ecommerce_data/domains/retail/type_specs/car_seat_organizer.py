"""Car seat organizers (gen#1450): Automotive > Interior > Car Seat Organizers.

Four styles, each the whole drawing (:func:`kit_car_accessories.seat_organizer`), so ``derivable``
is False. One size each, sold by color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import car_accessories_rows as ca
from synthetic_ecommerce_data.domains.retail.automotive_fluids_rows import HOLTVANE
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


def _organizer(code: str, title: str, brand: str, style: str, material: str, price: float,
               description: str, colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return ca.goods(code, title, ca.SEAT_ORGANIZERS, "Car Seat Organizer", "seat_organizer",
                    a("style", "Style", style), brand, price, description, colors, ca.material(material))  # fmt: skip


ROWS = (
    _organizer("AUOBKS", "Back-Seat Car Seat Organizer", HOLTVANE, "Back-Seat", "Polyester", 22.0,
               "Hangs from the headrest with three pockets and a bottle sleeve for snacks, wipes and maps.", (BLACK, ca.GREY, ca.BEIGE)),
    _organizer("AUOTAB", "Tablet Car Seat Organizer", OSTREL, "Tablet", "Faux Leather", 29.0,
               "A clear touch window holds a tablet up to 10 in at eye level for the back seat, over three pockets.", (BLACK, WHITE, BLUE)),
    _organizer("AUOKCK", "Kick Mat Car Seat Organizer", DRAYFIELD, "Kick Mat", "Oxford Fabric", 18.0,
               "A wide wipe-clean mat that keeps small shoes off the seat back, with one deep pocket for toys.", (RED, BLUE, GREEN, YELLOW, BLACK)),
    _organizer("AUOGAP", "Seat Gap Car Seat Organizer with Cup Holder", KESTROVA, "Seat Gap", "Faux Leather", 16.0,
               "Fills the gap beside a front seat so a phone or keys cannot fall in, with a cup holder and a side pocket.", (BLACK, ca.BEIGE, RED)),
)  # fmt: skip

SPEC = TypeSpec(
    key="car_seat_organizer",
    department="Automotive",
    product_type="Car Seat Organizer",
    rows=ROWS,
    owners=OWNED,
    decoys=(
        Decoy(4, "leather car seat organizer", "vocabulary", replace(_decoy("AUODLS", "Leather Seat Saver Back-Seat Car Seat Organizer",
              "A polyester organizer that keeps muddy shoes off the back of a leather seat.", ROWS[0], DRAYFIELD), colors=(BLACK,))),
        Decoy(6, "green car seat organizer", "generic", replace(_decoy("AUODGV", "Green Valley Tablet Car Seat Organizer",
              "From the Green Valley range: a tablet organizer in black.", ROWS[1], HOLTVANE), colors=(BLACK,))),
    ),
)  # fmt: skip
