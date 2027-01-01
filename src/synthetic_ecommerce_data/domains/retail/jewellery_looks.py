"""What a jewelry or watch record's text says of its picture beyond the style it is sold in
(gen#1418): a gold tone edge, clasp or wings, a ring to hang a charm from, pink numbers, a black
stitched edge, a leather look grain.

:data:`SAID` maps a product type to the words its title or description says and the param its
drawing is told. ``export.drawing_spec`` puts it in the drawing's params, so a record's own
``drawing`` stays as it was. A style derived from one of these says the same words.
"""

from __future__ import annotations

SAID: dict[str, tuple[tuple[str, dict[str, str]], ...]] = {
    "Anklet": (
        ("on a gold tone clasp", {"clasp_tone": "gold"}),
        ("a ring to hang a charm from", {"ring": "yes"}),
    ),
    "Brooch": (("wings carry a thin gold tone", {"wings": "gold"}),),
    "Charm": (("thin gold tone edge", {"edge": "gold"}),),
    "Jewellery Set": (("thin gold tone edge", {"edge": "gold"}),),
    "Kids Watch": (("pink numbers", {"numbers": "pink"}),),
    "Pendant": (("thin gold tone edge", {"edge": "gold"}),),
    "Watch Strap": (
        ("black stitched edge", {"stitch": "black"}),
        ("leather look grain", {"grain": "leather"}),
    ),
}


def params(rec: dict) -> dict[str, str]:
    """The drawing params the record's text adds; nothing for a record that says none of it."""
    said = SAID.get(rec["product_type"], ())
    text = f"{rec['title']} {rec.get('description', '')}".lower() if said else ""
    return {key: value for words, own in said if words in text for key, value in own.items()}
