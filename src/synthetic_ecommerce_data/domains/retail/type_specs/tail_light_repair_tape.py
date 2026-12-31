"""Tail light repair tape (gen#1450): Automotive > Exterior > Tail Light Repair Tape.

Three forms, each the whole drawing (:func:`kit_car_accessories.tail_light_tape`), so
``derivable`` is False. One size each, sold in the colors of the lens it mends: red, amber, clear
and smoked grey, never the other main colors (``main_colors.EXCEPTIONS``).
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import car_accessories_rows as ca
from synthetic_ecommerce_data.domains.retail.automotive_fluids_rows import HOLTVANE
from synthetic_ecommerce_data.domains.retail.automotive_rows import (
    DRAYFIELD,
    KESTROVA,
    OSTREL,
    _decoy,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import OWNED


def _tape(code: str, title: str, brand: str, form: str, price: float, description: str,
          colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return ca.goods(code, title, ca.LENS_TAPE, "Tail Light Repair Tape", "tail_light_tape", a("form", "Form", form),
                    brand, price, description, colors, ca.material("Tinted Vinyl"))  # fmt: skip


ROWS = (
    _tape("AUTROL", "Tail Light Repair Tape Roll", KESTROVA, "Roll", 8.0,
          "A 2 in wide roll of tinted tape that seals a cracked lens and lets the light through in its own color.", (ca.LENS_RED, ca.AMBER)),
    _tape("AUTSHT", "Tail Light Repair Tape Sheets", HOLTVANE, "Sheet", 11.0,
          "Four 6 x 8 in sheets on a gridded backing, to cut a patch for a large break.", (ca.LENS_RED, ca.AMBER, ca.CLEAR, ca.SMOKE)),
    _tape("AUTKIT", "Tail Light Repair Tape Kit with Squeegee", DRAYFIELD, "Kit", 15.0,
          "Lens tape with a felt squeegee to press out bubbles and a blade to trim the edge.", (ca.LENS_RED, ca.CLEAR, ca.SMOKE)),
)  # fmt: skip

SPEC = TypeSpec(
    key="tail_light_repair_tape",
    department="Automotive",
    product_type="Tail Light Repair Tape",
    rows=ROWS,
    owners=OWNED,
    decoys=(
        Decoy(4, "led tail light repair tape", "vocabulary", replace(_decoy("AUTDLS", "LED-Safe Tail Light Repair Tape Sheets",
              "Tinted sheets for a cracked lens over any bulb; the tape gives no light of its own.", ROWS[1], OSTREL), colors=(ca.LENS_RED,))),
        Decoy(6, "blue tail light repair tape", "generic", replace(_decoy("AUTDBR", "Blue Ridge Tail Light Repair Tape Roll",
              "From the Blue Ridge range: a roll of red lens tape.", ROWS[0], DRAYFIELD), colors=(ca.LENS_RED,))),
    ),
)  # fmt: skip
