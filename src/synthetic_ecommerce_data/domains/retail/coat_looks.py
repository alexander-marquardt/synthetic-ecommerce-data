"""Which drawing each product sold in the ``coat`` shape gets (gen#1204).

Coat, Jacket and Denim Jacket share the one shape and are different garments, and the Coats are a
wool overcoat, a trench, a pea coat, a rain mac, a car coat, a parka, a padded coat and a quilted
jacket among themselves. So the look is read from the product's type, from its title and, where the
title names no kind of coat, from the leaf it is filed under. Within a look, the words of the
record also say how it is cut: its length, its breasting, its belt, its hood and its cloth
(:data:`CUTS`). A kind a decoy's title only borrows ("Blue Duffle Coat", "White Puffer Coat": the
description says it is not one) is not in the tables, so it is drawn as what it is.

:func:`textured_looks.look` asks here for a ``coat``, and draws what :func:`drawings` holds.
"""

from __future__ import annotations

from typing import Any

#: The kinds of coat, as (words of the title or the leaf, look) rows, read in order.
KINDS = (
    ("Trench Coat", "trench"),
    ("Pea Coat", "pea coat"),
    ("Rain Mac", "rain mac"),
    ("Car Coat", "car coat"),
    ("Padded Coat", "padded coat"),
    ("Quilted Jacket", "quilted jacket"),
    ("Parka", "cotton parka"),
)
#: Product type -> its look; a Coat's is read from :data:`KINDS`, and this is any other Coat's.
LOOKS = {"Coat": "overcoat", "Jacket": "shell", "Denim Jacket": "trucker"}
#: look -> the drawing's param -> its (word of the title, value) rows, read in order; the last, with
#: no word, is what a title that says nothing gets.
CUTS: dict[str, dict[str, tuple[tuple[str, str], ...]]] = {
    "overcoat": {
        "length": (("Longline", "long"), ("", "mid")),
        "breasted": (("Double Breasted", "double"), ("", "single")),
        "weave": (("Herringbone", "herringbone"), ("Boucle", "boucle"), ("", "felt")),
    },
    "trench": {
        "length": (("Longline", "long"), ("", "mid")),
        "breasted": (("Single Breasted", "single"), ("", "double")),
        "belt": (("Belted", "yes"), ("Girls", "yes"), ("Boys", "yes"), ("", "no")),
    },
    "pea coat": {
        "length": (("Longline", "long"), ("", "short")),
        "hood": (("Hooded", "fixed"), ("", "none")),
        "weave": (("Herringbone", "herringbone"), ("", "felt")),
    },
    "rain mac": {
        "length": (("Longline", "long"), ("", "mid")),
        "hood": (("Hooded", "fixed"), ("", "none")),
    },
    "padded coat": {
        "length": (("Longline", "long"), ("", "short")),
        "hood": (("Hooded", "fixed"), ("", "none")),
    },
    "quilted jacket": {
        "length": (("Longline", "long"), ("", "short")),
        "hood": (("Hooded", "fixed"), ("", "none")),
    },
    "cotton parka": {
        "length": (("Longline", "long"), ("", "mid")),
        "hood": (("Hooded", "fixed"), ("", "none")),
    },
    "shell": {
        "collar": (("Hooded", "hood"), ("Shirt Collar", "point"), ("", "stand")),
        "lined": (("Insulated", "yes"), ("", "no")),
    },
    "trucker": {"belt": (("Belted", "yes"), ("", "no"))},
}


def _first(rows: tuple[tuple[str, str], ...], text: str) -> str | None:
    return next((value for words, value in rows if words in text), None)


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    ptype = rec.get("product_type", "")
    if ptype != "Coat":
        return LOOKS.get(ptype)
    leaf = (rec.get("category_path") or [""])[-1]
    return _first(KINDS, rec.get("title", "")) or _first(KINDS, leaf) or LOOKS["Coat"]


def params(rec: dict) -> dict[str, str]:
    """The look of ``rec`` and how it is cut, as its drawing's params; nothing with no look."""
    own = look(rec)
    if own is None:
        return {}
    rows = CUTS.get(own, {})
    return {"look": own} | {k: v for k, r in rows.items() if (v := _first(r, rec["title"]))}


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: it draws with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_textured_coats

    return kit_textured_coats.DRAWINGS
