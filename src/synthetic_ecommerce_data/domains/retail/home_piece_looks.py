"""The looks of a Desk, a Cushion and a Changing Mat (gen#1418).

:mod:`textured_looks` merges what this module names into its own tables. :func:`params` adds what
the drawing shows of the record beside the shape's own params: a desk's stated size, a cushion's
fabric, form and print, and a changing mat's size, binding and fittings. The form and the print are
read from the words of the title, the first row found winning.
"""

from __future__ import annotations

import re
from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("Desk", "desk"): "built desk",
    ("Cushion", "cushion"): "plump cushion",
    ("Changing Mat", "changing_mat"): "padded mat",
}
#: The scale the smallest size of a look is drawn at (``size_ladder.BOTTOMS``, by look).
BOTTOMS = {"plump cushion": 0.86}
#: A desk's sizes, in centimeters: the attribute and the param it is drawn by.
DESK_SIZES = {"item_width": "width", "item_height": "height", "item_depth": "depth"}
#: The words of a cushion's title -> its form. Any other is a square one.
FORMS = (
    ("Bolster", "bolster"),
    ("Oblong", "oblong"),
    ("Pleated", "pleated"),
    ("Fringed", "fringed"),
    ("Cushion Cover", "cover"),
    ("Harvest Mouse", "mouse"),
    ("Monitor Lizard", "lizard"),
    ("Door Stop Cat", "cat"),
    ("Headboard", "headboard"),
    ("Seat Cushion", "tied"),
    ("Back Cushion", "tied"),
    ("Bench Cushion", "tied"),
    ("Golf Ball Print", "round"),
    ("Basketball Print", "round"),
)
#: The words of a cushion's title -> what is printed on it (``kit_cushion_prints``).
PRINTS = (
    ("Picnic Check", "check"),
    ("Picnic Blanket Print", "check"),
    ("Wallpaper Print", "leaves"),
    ("Robot Mower", "Robot Mower"),
    ("Lawn Mower", "Lawn Mower"),
    ("Garden Hose", "Hose"),
    ("Hedge Trimmer", "Hedge Trimmer"),
    ("Grass Trimmer", "Trimmer"),
    ("Garden Furniture Set", "Furniture Set"),
    ("Garden Table Print", "Garden Table"),
    ("Parasol", "Parasol"),
    ("Planter", "Planter"),
    ("Outdoor Light", "Outdoor Light"),
    ("Hand Tool", "Hand Tool"),
    ("Watering Can", "Watering Can"),
    ("Bird Feeder", "Bird Feeder"),
    ("Grill Accessory", "Grill Accessory"),
    ("BBQ", "BBQ"),
    ("Garden Storage Print", "Storage Print"),
    ("Grandfather Clock", "Grandfather Clock"),
    ("Diary Print", "Diary"),
    ("Snow Trousers", "Snow Trousers"),
    ("Bike Saddle", "Bike Saddle"),
    ("Kayak", "Kayak"),
    ("Fishing Rod", "Fishing Rod"),
    ("Golf Ball", "Golf Ball"),
    ("Exercise Bike", "Exercise Bike"),
    ("Basketball", "Basketball"),
    ("Pickleball", "Pickleball"),
    ("Cooler", "Cooler"),
    ("Bike Lock", "Bike Lock"),
    ("Snowboard", "Snowboard"),
    ("Sleeping Cat", "Sleeping Cat"),
    ("Baseball", "Baseball"),
    ("Face Print", "Face"),
    ("Face Line-Art", "Face"),
)
#: The words a cushion says are printed on it.
WORDS = re.compile(r"printed with the words '([^']+)'")
#: The color of a mat's binding its title names.
RED = "#c8322b"


def _named(rows: tuple[tuple[str, str], ...], title: str) -> str:
    return next((value for words, value in rows if words in title), "")


def _cushion(rec: dict, stated: dict[str, str]) -> dict[str, str]:
    title = rec["title"]
    fabric = (stated.get("fabric") or stated.get("material") or "").lower()
    words = WORDS.search(rec.get("description", ""))
    own = {
        "form": _named(FORMS, title),
        "fabric": "needlepoint"
        if "Tent Stitch" in title
        else fabric
        if fabric in ("velvet", "linen", "chenille", "corduroy", "boucle")
        else "cotton",
        "motif": _named(PRINTS, title),
        "words": words[1] if words else "",
    }
    return {name: value for name, value in own.items() if value}


def _mat(rec: dict, stated: dict[str, str]) -> dict[str, str]:
    title, text = rec["title"], rec.get("description", "")
    fitting = (
        "handle"
        if "carry handle" in text
        else "pouch"
        if "Storage Pouch" in title
        else "clips"
        if "clips onto a pram" in text
        else ""
    )
    own = {
        "size": stated.get("mat_size", "").lower(),
        "fitting": fitting,
        "trim": RED if "Red Trim" in title else "",
        "edges": "raised" if "raised edges" in text else "",
    }
    return {name: value for name, value in own.items() if value}


def params(rec: dict) -> dict[str, str]:
    """What the drawing of ``rec`` shows of its record; nothing for any other type."""
    own = LOOKS.get((rec.get("product_type", ""), rec.get("drawing", {}).get("shape", "")))
    stated = {a["key"]: str(a["value"]) for a in rec.get("attributes", ())}
    if own == "built desk":
        return {name: stated[key] for key, name in DESK_SIZES.items() if key in stated}
    if own == "plump cushion":
        return _cushion(rec, stated)
    return _mat(rec, stated) if own == "padded mat" else {}


def tables() -> tuple[dict[str, Any], ...]:
    """Each kit's look -> drawing table."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import (
        kit_changing_mats,
        kit_cushions,
        kit_desks,
    )

    return (kit_desks.DRAWINGS, kit_cushions.DRAWINGS, kit_changing_mats.DRAWINGS)
