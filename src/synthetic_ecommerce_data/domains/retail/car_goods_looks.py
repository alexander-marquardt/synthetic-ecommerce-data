"""Which textured look each kind of car care and car accessory gets, and what it shows (#1206).

:mod:`kit_car_goods` and :mod:`kit_car_cabin` draw the looks; :mod:`textured_looks` merges what this
module names into its own tables. Motor Oil and Coolant share the washer fluid's ``fluid_jug`` and
keep :mod:`kit_automotive`'s drawing of it.

A drawing follows the record's fields and not its title, because a title here can mislead ("Vanilla
Sky Pine Hanging Car Air Freshener" smells of pine). :data:`MAKES` holds the two makes that no field
states, which the title does.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("Car Air Freshener", "air_freshener"): "car scent",
    ("Microfiber Towel", "microfiber_towel"): "microfiber",
    ("Wash Mitt", "wash_mitt"): "wash pile",
    ("Windshield Washer Fluid", "fluid_jug"): "washer jug",
    ("Phone Mount", "phone_mount"): "phone cradle",
    ("Seat Cover", "seat_cover"): "fitted seat",
    ("Steering Wheel Cover", "steering_wheel_cover"): "wheel wrap",
    ("Sun Shade", "sun_shade"): "sun reflector",
}
#: look -> the attributes of the record its drawing shows.
SHOWN = {
    "car scent": ("scent",),
    "microfiber": ("towel_type",),
    "washer jug": ("blend", "fluid_form"),
    "phone cradle": ("mount_position", "hold_type"),
    "fitted seat": ("material",),
    "wheel wrap": ("material",),
}
#: look -> the words of a title that name a make no attribute states.
MAKES = {
    "phone cradle": ("Long Arm", "Wireless Charging"),
    "sun reflector": ("Reflective Bubble",),
}
#: The scale the smallest pack of each look is drawn at (:func:`pack_scale.factor`, by look).
PACK_BOTTOMS = {"washer jug": 0.94}


def params(rec: dict) -> dict[str, str]:
    """What the drawing shows of the record: its :data:`SHOWN` attributes and its make. Nothing for
    any other product."""
    own = LOOKS.get((rec.get("product_type", ""), rec.get("drawing", {}).get("shape", "")))
    if own is None:
        return {}
    keys = SHOWN.get(own, ())
    out = {a["key"]: str(a["value"]) for a in rec.get("attributes", ()) if a["key"] in keys}
    make = next((words for words in MAKES.get(own, ()) if words in rec.get("title", "")), None)
    return out | ({"make": make} if make else {})


def tables() -> tuple[dict[str, Any], ...]:
    """Each kit's look -> drawing table."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_car_cabin, kit_car_goods

    return (kit_car_goods.DRAWINGS, kit_car_cabin.DRAWINGS)
