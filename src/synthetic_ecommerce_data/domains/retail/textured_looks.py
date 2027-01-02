"""Which categories of a shared shape are drawn in a textured look of their own (gen#1559).

A shape can be shared by several product types, and one of them can get a new drawing before the
others are redrawn: a T-Shirt is drawn in its own look while a Tee keeps ``kit``'s flat
``tshirt``, Brogues while the other shoes keep ``shoe``, and a Foundation while a Body Lotion
keeps ``bottle``. The shape's name stays the same, so what is keyed by it (a named part, a print's
place, a film's emblem) still applies.

Each family of looks is a module of :mod:`textured_look_families`, which says what one holds; this
module merges them and names none, so a new family edits no line here (#1653).

:data:`LOOKS` names the look of each (product type, shape). :func:`params` puts it in the
drawing's params as its image is drawn, as :mod:`snack_packs` does a bag's brand, and
``kit.render`` draws what :func:`drawing` returns in place of the shape's drawing.
"""

from __future__ import annotations

from typing import Any

from synthetic_ecommerce_data.domains.retail import textured_look_families

FAMILIES = textured_look_families.families()
#: (product type, shape) -> the look it is drawn with.
LOOKS: dict[tuple[str, str], str] = textured_look_families.merged(FAMILIES, "LOOKS")
#: look -> the words of a title that name the kind drawn, the first found winning (gen#1194). A
#: title that names none is drawn as the look's own default.
KINDS: dict[str, tuple[tuple[str, str], ...]] = textured_look_families.merged(FAMILIES, "KINDS")
#: The scale the smallest size of a look is drawn at (:data:`size_ladder.BOTTOMS`, by look).
BOTTOMS: dict[str, float] = textured_look_families.merged(FAMILIES, "BOTTOMS")
#: The scale the smallest pack of a look is drawn at (:func:`pack_scale.factor`, by look).
PACK_BOTTOMS: dict[str, float] = textured_look_families.merged(FAMILIES, "PACK_BOTTOMS")


def look(rec: dict) -> str | None:
    """The textured look ``rec`` is drawn with, if its category has one: its row in :data:`LOOKS`,
    or what a family that reads more than the type and the shape picks."""
    own = LOOKS.get((rec.get("product_type", ""), rec.get("drawing", {}).get("shape", "")))
    picks = (family.look(rec) for family in FAMILIES if hasattr(family, "look"))
    return own or next((picked for picked in picks if picked), None)


def params(rec: dict) -> dict[str, str]:
    """The look as a drawing param, with the kind the title names (:data:`KINDS`), and what each
    family's drawing shows of the record; nothing for any other category."""
    own = look(rec)
    out = {"look": own} if own else {}
    kind = next((k for word, k in KINDS.get(own or "", ()) if word in rec["title"]), None)
    if kind:
        out["kind"] = kind
    for family in FAMILIES:
        if hasattr(family, "params"):
            out |= family.params(rec)
    return out


def sku_params(rec: dict, sku: dict) -> dict[str, str]:
    """What each family's drawing shows of one SKU; nothing for any other category."""
    out: dict[str, str] = {}
    for family in FAMILIES:
        if hasattr(family, "sku_params"):
            out |= family.sku_params(rec, sku)
    return out


def tables() -> tuple[dict[str, Any], ...]:
    """Every kit's look -> drawing table, which :func:`drawing` merges. No two may name a look
    alike, or the later one draws both (``test_no_two_kits_name_a_look_alike``)."""
    return tuple(table for family in FAMILIES for table in family.tables())


def drawing(params: dict | None) -> Any:
    """The drawing of the look ``params`` names, or None where it names none."""
    own = (params or {}).get("look")
    if not own:
        return None
    return {name: draw for table in tables() for name, draw in table.items()}[own]
