"""Car parts (gen#1450): Automotive > Car Parts.

Alternators, radiators, brake pads, shock absorbers and headlight bulbs, with a motorcycle kind of
those a motorcycle has. ``derivable`` is False: one row per style, and the style is the drawing
(:mod:`kit_vehicle_parts`). One size; a shock absorber has a SKU per color and the others have one.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail.automotive_fluids_rows import (
    AMPWICK,
    CORVANE,
    HOLTVANE,
)
from synthetic_ecommerce_data.domains.retail.automotive_rows import (
    BLACK,
    BLUE,
    DRAYFIELD,
    GREEN,
    KESTROVA,
    RED,
    WHITE,
    YELLOW,
    _decoy,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a
from synthetic_ecommerce_data.domains.retail.vehicle_parts_rows import (
    ALTERNATORS,
    BRAKE_PADS,
    BULBS,
    METAL,
    OWNED,
    RADIATORS,
    SHOCKS,
    part,
)

_TYPE = "Car Part"


def _alternator(code: str, title: str, brand: str, style: str, price: float, description: str,
                output: str) -> Row:  # fmt: skip
    return part(code, title, brand, ALTERNATORS, _TYPE, "alternator",
                ("alternator_style", "Alternator style", style), price, description, (METAL,),
                a("output_current", "Output current", output))  # fmt: skip


def _radiator(code: str, title: str, brand: str, style: str, price: float, description: str,
              vehicle: str) -> Row:  # fmt: skip
    return part(code, title, brand, RADIATORS, _TYPE, "radiator",
                ("radiator_style", "Radiator style", style), price, description, (METAL,),
                a("material", "Material", "Aluminum"), a("vehicle_type", "Vehicle type", vehicle))  # fmt: skip


def _pads(code: str, title: str, brand: str, fit: str, price: float, description: str,
          material: str, count: int = 2) -> Row:  # fmt: skip
    return part(code, title, brand, BRAKE_PADS, _TYPE, "brake_pads",
                ("brake_pad_fit", "Brake pad fit", fit), price, description, (METAL,),
                a("pad_material", "Pad material", material), count=count)  # fmt: skip


def _shock(code: str, title: str, brand: str, style: str, price: float, description: str,
           colors: tuple[tuple, ...], vehicle: str) -> Row:  # fmt: skip
    return part(code, title, brand, SHOCKS, _TYPE, "shock_absorber",
                ("shock_style", "Shock style", style), price, description, colors,
                a("vehicle_type", "Vehicle type", vehicle), colorless=False, count=2)  # fmt: skip


def _bulb(code: str, title: str, brand: str, technology: str, price: float, description: str,
          base: str) -> Row:  # fmt: skip
    return part(code, title, brand, BULBS, _TYPE, "headlight_bulb",
                ("bulb_technology", "Bulb technology", technology), price, description, (METAL,),
                a("bulb_base", "Bulb base", base), count=2)  # fmt: skip


ROWS = (
    _alternator("AUPAIN", "Internal Fan Alternator", AMPWICK, "Internal Fan", 169.0,
                "Charges the battery of a family car, with the fan tucked inside the case to keep it quiet.", "120 A"),
    _alternator("AUPAEX", "External Fan Alternator", HOLTVANE, "External Fan", 129.0,
                "An open fan behind the pulley cools this one, as on many older cars and tractors.", "65 A"),
    _alternator("AUPAHD", "Heavy Duty Truck Alternator", AMPWICK, "Heavy Duty", 289.0,
                "A long case with extra copper for trucks that run a winch, a fridge or a row of work lights.", "200 A"),
    _radiator("AUPRDN", "Downflow Car Radiator", CORVANE, "Downflow", 139.0,
              "Tanks at the top and bottom of an aluminum core, for a tall, narrow engine bay.", "Car"),
    _radiator("AUPRCR", "Crossflow Car Radiator", KESTROVA, "Crossflow", 149.0,
              "Tanks at the two sides of a wide aluminum core, to sit under a low hood.", "Car"),
    _radiator("AUPRMC", "Motorcycle Radiator with Fan", DRAYFIELD, "Motorcycle", 119.0,
              "A narrow curved radiator that clears the front wheel, with a fan for slow traffic.", "Motorcycle"),
    _pads("AUPBFR", "Front Brake Pads, Set of 2", KESTROVA, "Front Axle", 42.0,
          "Quiet ceramic pads for one front brake, with little dust on the wheel.", "Ceramic"),
    _pads("AUPBRR", "Rear Brake Pads, Set of 4", CORVANE, "Rear Axle", 36.0,
          "Pads for both rear brakes in a semi-metallic mix that copes with heat.", "Semi-Metallic", count=4),
    _pads("AUPBMC", "Motorcycle Brake Pads, Set of 2", DRAYFIELD, "Motorcycle", 24.0,
          "Sintered pads that bite in the rain as well as in the dry.", "Sintered"),
    _shock("AUPSTT", "Twin-Tube Shock Absorber, Pair", KESTROVA, "Twin-Tube", 98.0,
           "Oil-filled shocks that bring back the ride a car had when it was new.", (BLACK, BLUE, WHITE), "Car"),
    _shock("AUPSCO", "Coilover Shock Absorber, Pair", DRAYFIELD, "Coilover", 249.0,
           "The spring sits over the shock, and a threaded collar sets the ride height.", (RED, YELLOW, BLUE), "Car"),
    _shock("AUPSRR", "Off-Road Shock Absorber with Remote Reservoir, Pair", CORVANE, "Remote Reservoir", 329.0,
           "A second canister holds more oil, so the shocks stay cool on a long rough track.", (GREEN, RED, BLACK), "Truck"),
    _shock("AUPSMC", "Motorcycle Rear Shock Absorber, Pair", HOLTVANE, "Motorcycle", 139.0,
           "A chromed cover over a painted spring, for a cruiser's rear wheel.", (BLACK, RED, WHITE), "Motorcycle"),
    _bulb("AUPLHA", "Halogen Headlight Bulb, 2 Pack", AMPWICK, "Halogen", 16.0,
          "A pair of warm white bulbs that fit straight into most car headlights.", "H7"),
    _bulb("AUPLLE", "LED Headlight Bulb, 2 Pack", HOLTVANE, "LED", 45.0,
          "A pair of cool white bulbs with a finned cooler, which use half the current.", "H11"),
    _bulb("AUPLXE", "Xenon Headlight Bulb, 2 Pack", AMPWICK, "Xenon", 59.0,
          "A pair of gas-filled bulbs for cars that left the factory with xenon headlights.", "D2S"),
)  # fmt: skip

SPEC = TypeSpec(
    key="car_part",
    department="Automotive",
    product_type=_TYPE,
    rows=ROWS,
    owners=OWNED,
    decoys=(
        Decoy(4, "led headlight bulb", "vocabulary", _decoy("AUPDLR", "LED Dash Light Warning Relay with Halogen Headlight Bulb, 2 Pack",
              "A pair of halogen bulbs with a relay that stops the dash light from blinking.", ROWS[13], HOLTVANE)),
        Decoy(6, "red shock absorber", "generic", replace(_decoy("AUPDRC", "Red Canyon Twin-Tube Shock Absorber, Pair",
              "From the Red Canyon range: a pair of oil-filled shocks in black.", ROWS[9], DRAYFIELD), colors=(BLACK,))),
    ),
)  # fmt: skip
