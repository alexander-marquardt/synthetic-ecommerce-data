"""Which drawing each night light, toy figure and toy vehicle gets (#1197).

The three types share the motif shapes of :mod:`kit_motifs` with soft toys, bath toys and prints,
and one of them can hold unlike things: a T. rex and a stegosaurus, a taxi and a fire engine. So
the look is read from the product's type and shape and, within them, from the words of its title. A
derived style keeps the title of the template it came from after its range, so it keeps the look
too. The last row of each names no word: it is the drawing of any other product there.

:func:`textured_looks.look` asks here, and draws what :func:`drawings` holds.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> its (words of the title, look) rows, read in order.
LOOKS: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {
    ("Night Light", "bird"): (("", "bird night light"),),
    ("Night Light", "cat"): (("", "cat night light"),),
    ("Night Light", "dinosaur"): (("", "dinosaur night light"),),
    ("Night Light", "star"): (
        ("Lantern", "star lantern"),
        ("Rechargeable", "star lamp"),
        ("", "star plug light"),
    ),
    ("Night Light", "whale"): (("", "whale night light"),),
    ("Toy Figure", "bird"): (("", "robin figure"),),
    ("Toy Figure", "cat"): (("Wooden", "wooden cat"), ("", "sitting cat")),
    ("Toy Figure", "dinosaur"): (
        ("Stegosaurus", "stegosaurus"),
        ("Set", "chunky dinosaur"),
        ("", "painted T. rex"),
    ),
    ("Toy Figure", "whale"): (("Wooden", "wooden whale"), ("", "round whale")),
    ("Toy Vehicle", "car"): (
        ("Racing", "racing car"),
        ("Police", "police car"),
        ("Vintage", "vintage car"),
        ("Tow Truck", "tow truck"),
        ("Fire Engine", "fire engine"),
        ("Taxi", "taxi"),
        ("", "die-cast car"),
    ),
}


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    rows = LOOKS.get((rec.get("product_type", ""), rec.get("drawing", {}).get("shape", "")), ())
    return next((own for words, own in rows if words in rec.get("title", "")), None)


def params(rec: dict) -> dict[str, str]:
    """What the drawing shows of the record: what a night light runs from, or the material of a
    figure or a vehicle. The scaled build sells one figure in several materials, and one lamp with a
    plug, a USB lead or a battery. Nothing for any other product."""
    if look(rec) is None:
        return {}
    return {
        a["key"]: a["value"] for a in rec.get("attributes", ()) if a["key"] in ("power", "material")
    }


def tables() -> tuple[dict[str, Any], ...]:
    """Each kit's look -> drawing table."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import (
        kit_night_lights,
        kit_play_figures,
        kit_play_vehicles,
    )

    return (kit_night_lights.DRAWINGS, kit_play_figures.DRAWINGS, kit_play_vehicles.DRAWINGS)


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    return {name: draw for table in tables() for name, draw in table.items()}
