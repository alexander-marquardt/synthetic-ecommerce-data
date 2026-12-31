"""Which drawing each product sold in a tub, a pot or a butter wrapper gets (gen#1195).

Four shapes held unlike products: the ``lidded_tub`` a plant spread, an ice cream and laundry pods,
and the ``tub`` a car wax, an air freshener gel and a yogurt. So the look is read from the product
type and its shape, and for the yogurts from the words of the title.

:func:`textured_looks.look` asks here for the shapes of :data:`SHAPES` and draws what
:func:`drawings` holds. A type not in :data:`LOOKS` keeps the shape's own flat drawing.
:func:`params` adds what the record states and the pack prints: the SKU's own flavor or scent, its
size, and the brand's color.
"""

from __future__ import annotations

import re
from typing import Any

#: (product type, shape) -> its (words of the title, look) rows, read in order.
LOOKS: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {
    ("Butter & Spreads", "lidded_tub"): (("", "spread tub"),),
    ("Butter & Spreads", "butter_block"): (("", "butter wrap"),),
    ("Ice Cream", "lidded_tub"): (("", "ice cream tub"),),
    ("Laundry Detergent", "lidded_tub"): (("", "pod tub"),),
    ("Laundry Detergent", "tub"): (("Capsules", "capsule tub"), ("", "pod tub")),
    ("Car Wax", "tub"): (("", "wax pot"),),
    ("Air Freshener", "tub"): (("", "gel pot"),),
    ("Yogurt", "tub"): (("Strawberries and Cream", "cream yogurt pot"), ("", "fruit yogurt pot")),
    ("Yogurt", "yogurt"): (("", "yogurt pack"),),
}
#: The shapes this module picks a look for.
SHAPES = frozenset(shape for _, shape in LOOKS)
#: The scale the smallest pack of a look is drawn at (:func:`pack_scale.factor`).
PACK_BOTTOMS = {"spread tub": 0.88, "butter wrap": 0.94, "ice cream tub": 0.86, "wax pot": 0.93}
#: The looks drawn open, which would spill at a house style's angle: every one but the closed tubs.
LEVEL = frozenset({"butter wrap", "capsule tub", "gel pot", "pod tub", "wax pot"})
_VOLUME = re.compile(r"\b(\d+\s?ml)\b")
_WASHES = re.compile(r"\b(\d+ Washes)\b")


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    rows = LOOKS.get((rec.get("product_type", ""), rec.get("drawing", {}).get("shape", "")), ())
    return next((own for words, own in rows if words in rec.get("title", "")), None)


def _flavor(rec: dict, sku: dict) -> str:
    """The SKU's own flavor, its product's scent, a wax's type and form ("Carnauba Paste"), or
    what the title names before "Ice Cream"."""
    if "flavor" in sku:
        return str(sku["flavor"])
    stated = {a["key"]: str(a["value"]) for a in rec.get("attributes", ())}
    kind = " ".join(stated[key] for key in ("scent", "wax_type", "wax_form") if key in stated)
    if kind:
        return kind
    named = str(rec["title"]).removesuffix(" Ice Cream")
    return named if named != rec["title"] else ""


def _size(rec: dict, sku: dict) -> str:
    """The size the record states: the SKU's pack size or weight, the washes of the title, or the
    volume of the description."""
    if "pack_size" in sku:
        return str(sku["pack_size"])
    if "net_weight_g" in sku:
        return f"{sku['net_weight_g']}g"
    stated = _WASHES.search(rec["title"]) or _VOLUME.search(rec.get("description", ""))
    return stated[1] if stated else ""


def fifties(size: str) -> int:
    """The 50 g portions in a block of butter of ``size`` ("250g"), which its wrapper marks off;
    0 for a block whose record states no weight."""
    return int(size.removesuffix("g")) // 50 if size else 0


def params(rec: dict, sku: dict) -> dict[str, str]:
    """The flavor, size and brand color the pack prints; nothing for any other product."""
    from synthetic_ecommerce_data.domains.retail import house_styles  # deferred: it reads the kit

    if not look(rec):
        return {}
    trim = house_styles.HOUSE_STYLES[rec["brand"]].color
    return {"flavor": _flavor(rec, sku), "pack_size": _size(rec, sku), "trim": trim}


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_tub_dairy, kit_tub_goods

    return kit_tub_dairy.DRAWINGS | kit_tub_goods.DRAWINGS
