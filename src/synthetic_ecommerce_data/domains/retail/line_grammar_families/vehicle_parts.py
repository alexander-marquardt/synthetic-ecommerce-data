"""The vehicle parts family of the line grammar: tires, wheels, car and trailer parts (gen#1450).

A model is a plain word of the family, an optional sub-model and a number, then the
descriptors and the kind. The lead words are plain English words, not coined brand-sounding
ones, names or places.
"""

from __future__ import annotations

#: The product types of the family.
KINDS = ("Tire", "Car Wheel", "Car Part", "Trailer Part")
#: The lead word of a model.
LEADS = (
    "Piston", "Camshaft", "Overdrive", "Throttle", "Chassis", "Freeway", "Odometer",
    "Crankcase", "Drivetrain", "Manifold", "Ignition", "Detour", "Milepost", "Overpass",
    "Slipstream", "Convoy", "Interchange", "Crankshaft", "Flyover", "Sprocket", "Roadway",
)  # fmt: skip
#: The sub-model word that may follow the lead.
SUBS = ("Mini", "Plus", "Max", "Duo", "Lite", "Pro")
#: The numbers a model may carry.
NUMBERS = (2, 3, 4, 5, 6, 7, 8, 9)
