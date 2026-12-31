"""The cloth each suit, and each thing worn with one, is drawn in (gen#1204).

A tailoring shape has one product type, so it needs no look of its own; what its drawing cannot
read from its params is the cloth, which the record states as its ``material`` or ``fabric`` and,
for a textured or a satin one, as its finish. :func:`params` puts it in the drawing's params as the
image is drawn (:func:`textured_looks.params`), so tweed is flecked and a velvet jacket has a pile.
"""

from __future__ import annotations

SHAPES = (
    "suit_jacket", "suit_trousers", "waistcoat", "dinner_suit", "formal_accessory",
    "trouser_suit", "boys_suit",
)  # fmt: skip
#: A word of the record's cloth -> the cloth drawn (:data:`kit_suit_parts.CLOTHS`), read in order.
CLOTHS = (
    ("textured", "basket"), ("herringbone", "herringbone"), ("birdseye", "birdseye"),
    ("tweed", "tweed"), ("twill", "twill"), ("tonic", "tonic"), ("flannel", "flannel"),
    ("linen", "linen"), ("crepe", "crepe"), ("barathea", "barathea"), ("mohair", "mohair"),
    ("velvet", "velvet"), ("satin", "satin"), ("silk", "silk"), ("knitted", "knit"),
    ("cotton", "cotton"),
)  # fmt: skip
#: The cloth of a record that names none of them: smooth suiting, or a tie's woven silk look.
PLAIN = "worsted"
#: The accessories whose polyester is woven to shine like silk.
SILKY = ("tie", "bow_tie", "cummerbund", "pocket_square")


def cloth(rec: dict) -> str:
    """The cloth ``rec`` is drawn in."""
    stated = {a["key"]: str(a["value"]).lower() for a in rec.get("attributes", ())}
    text = " ".join(stated.get(k, "") for k in ("finish", "material", "fabric"))
    own = next((drawn for word, drawn in CLOTHS if word in text), None)
    item = rec["drawing"].get("params", {}).get("item")
    return own or ("silk" if item in SILKY and "polyester" in text else PLAIN)


def params(rec: dict) -> dict[str, str]:
    """The cloth as a drawing param; nothing for a shape that is no tailoring."""
    return {"cloth": cloth(rec)} if rec["drawing"].get("shape") in SHAPES else {}
