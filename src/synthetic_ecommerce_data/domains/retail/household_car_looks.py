"""Which drawing each household cleaner and car-care product sold in a ``bottle`` gets (gen#1196).

Ten product types are sold in the one shape, and one type can hold unlike things: its Air
Fresheners are a wall plug-in, an aerosol can and a room spray. So the look is read from the
product's type and, within the type, from the words of its title. A derived style keeps the title of
the template it came from after its brand and range, so it keeps the look too. The last row of each
type names no word: it is the drawing of any other product of that type.

:func:`textured_looks.look` asks here for a bottle first. A type not in :data:`LOOKS` is not of this
slice and gets None.
"""

from __future__ import annotations

from typing import Any

#: Product type -> its (words of the title, look) rows, read in order. The words are whole product
#: names: "Headlight Line Scratch Remover" is a scratch remover of a range, not for headlights, and
#: a "Ceramic Coast pH Neutral" shampoo has no ceramic in it.
LOOKS: dict[str, tuple[tuple[str, str], ...]] = {
    "Air Freshener": (("Plug-In", "wall plug-in"), ("Aerosol", "aerosol"), ("", "room mist")),
    "Bathroom Cleaner": (("Gel", "limescale gel"), ("", "bath spray")),
    "Dish Soap": (("Rinse Aid", "rinse aid"), ("", "soap pump")),
    "Floor Cleaner": (("", "floor cleaner"),),
    "Glass Cleaner": (
        ("Refill", "glass refill"),
        ("Stain Remover", "stain spray"),
        ("", "window concentrate"),
    ),
    "Kitchen Cleaner": (("", "kitchen spray"),),
    "Surface Spray": (("", "worktop spray"),),
    "Car Polish": (
        ("Scratch Remover", "scratch kit"),
        ("Headlight Restorer", "headlight polish"),
        ("", "cutting compound"),
    ),
    "Car Shampoo": (
        ("Snow Foam", "snow foam"),
        ("pH Neutral", "neutral shampoo"),
        ("Wash and Wax", "wash and wax"),
        ("", "ceramic shampoo"),
    ),
    "Car Wax": (("", "liquid wax"),),
}
#: The look of a product sold in more than one size -> the scale its smallest is drawn at
#: (:data:`textured_looks.PACK_BOTTOMS`): at 0.95 a drawing keeps nine tenths of its area.
PACK_BOTTOMS = dict.fromkeys(
    (
        "bath spray", "floor cleaner", "kitchen spray", "scratch kit", "headlight polish",
        "cutting compound", "snow foam", "neutral shampoo", "wash and wax", "ceramic shampoo",
        "liquid wax",
    ),
    0.95,
)  # fmt: skip


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    rows = LOOKS.get(rec.get("product_type", ""), ())
    return next((own for words, own in rows if words in rec.get("title", "")), None)


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_car_care, kit_home_cleaning

    return kit_home_cleaning.DRAWINGS | kit_car_care.DRAWINGS
