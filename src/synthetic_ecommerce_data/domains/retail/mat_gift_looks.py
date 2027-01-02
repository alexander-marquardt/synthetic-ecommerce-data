"""Which textured look car floor mats, trunk liners and the leather gift sets get, and what it shows
(#1206, #1192).

:mod:`kit_car_mats` and :mod:`kit_leather_gifts` draw the looks; :mod:`textured_looks` merges what
this module names into its own tables. The plain ``floor_mat`` stays for the picture manifest, which
draws it for a rug.

A drawing follows the record's fields and not its title, because a title here can mislead ("Carpet
Saver All-Weather Rubber Floor Mats" are rubber). The number of mats is the SKU's own: a front pair
and a 4-piece set are two SKUs of one product.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("Floor Mat", "floor_mat"): "car mats",
    ("Trunk Liner", "trunk_liner"): "cargo liner",
    ("Gift Set", "wallet"): "boxed leather",
}
#: look -> the attributes of the record, or of its SKU, that its drawing shows.
SHOWN = {
    "car mats": ("material", "floor_mat_type", "coverage"),
    "cargo liner": ("liner_type",),
}


def params(rec: dict, sku: dict) -> dict[str, str]:
    """What the drawing shows of the record and its SKU: the look's :data:`SHOWN` attributes.
    Nothing for any other product."""
    own = LOOKS.get((rec.get("product_type", ""), rec.get("drawing", {}).get("shape", "")))
    stated = {a["key"]: a["value"] for a in rec.get("attributes", ())} | sku
    return {key: str(stated[key]) for key in SHOWN.get(own or "", ()) if key in stated}


def tables() -> tuple[dict[str, Any], ...]:
    """Each kit's look -> drawing table."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_car_mats, kit_leather_gifts

    return (kit_car_mats.DRAWINGS, kit_leather_gifts.DRAWINGS)
