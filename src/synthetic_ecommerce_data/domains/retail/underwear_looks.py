"""What a bra, knickers, pants, a vest or a slip says of itself, as the params of its drawing
(gen#1200).

A row of these types tells its drawing the cut or the length only, and a bra's tells it nothing, so
every bra was one picture. Its style, wiring and fabric are attributes of the record: they are read
here as :func:`textured_looks.params` asks for a drawing's params, so the picture agrees with the
fields a policy reads. A title is read only for a bra with no ``bra_style`` (``Bramblewood Balcony
Row Bra`` names a range, and its style is another).
"""

from __future__ import annotations

#: The types whose fabric is an attribute their drawing shows, and that no row param holds.
FABRIC_TYPES = frozenset({"Knickers", "Pants", "Vest", "Slip"})
#: The words of a bra's style, read in order -> the kind :mod:`kit_textured_bras` draws it as.
BRA_KINDS = (
    ("sports", "sports"), ("racerback", "racerback"), ("cross back", "cross_back"),
    ("halterneck", "halterneck"), ("strapless", "strapless"), ("bandeau", "bandeau"),
    ("longline", "longline"), ("bralette", "bralette"), ("triangle", "triangle"),
    ("sleep", "sleep"), ("soft cup", "sleep"), ("nursing", "nursing"),
    ("post-surgery", "comfort"), ("mastectomy", "comfort"), ("front fastening", "front_fastening"),
    ("plunge", "plunge"), ("push-up", "plunge"), ("balcon", "balcony"), ("demi", "balcony"),
    ("quarter", "balcony"), ("high apex", "balcony"), ("strappy", "strappy"),
    ("wide strap", "full_support"), ("full support", "full_support"),
    ("side support", "full_support"), ("minimiser", "full_support"), ("full cup", "full_cup"),
    ("multiway", "multiway"), ("convertible", "multiway"), ("low back", "low_back"),
)  # fmt: skip
#: The words of a bra's style, title or fabric, read in order -> the cloth of its cups.
BRA_FABRICS = (
    ("lace", "lace"), ("embroidered", "embroidered"), ("mesh", "mesh"), ("satin", "satin"),
    ("ribbed", "rib"), ("cotton", "cotton"), ("modal", "cotton"),
)  # fmt: skip
#: A phrase that names a cloth the bra is not of.
_NOT_CLOTH = ("-look", "-feel", "-free")


def _attribute(rec: dict, key: str) -> str:
    return next((str(a["value"]) for a in rec.get("attributes", ()) if a["key"] == key), "")


def _read(rows: tuple[tuple[str, str], ...], text: str, default: str) -> str:
    return next((own for words, own in rows if words in text), default)


def bra(rec: dict) -> dict[str, str]:
    """A bra's kind, cloth and wiring, and whether a zip closes it."""
    title = rec.get("title", "").lower()
    style = _attribute(rec, "bra_style").lower()
    told = style or title
    named = title if not any(word in title for word in _NOT_CLOTH) else ""
    cloth = f"{style} {named} {_attribute(rec, 'fabric').lower()}"
    wired = _attribute(rec, "wiring") or rec.get("description", "")
    out = {
        "kind": _read(BRA_KINDS, told, "t_shirt"),
        "fabric": _read(BRA_FABRICS, cloth, "smooth"),
        "wired": "yes" if "underwired" in wired.lower() else "no",
    }
    return out | ({"zip": "yes"} if "zip front" in title else {})


def params(rec: dict) -> dict[str, str]:
    """The drawing params ``rec``'s attributes state; nothing for any other category."""
    ptype, shape = rec.get("product_type", ""), rec.get("drawing", {}).get("shape", "")
    if shape == "bra":
        return bra(rec)
    if shape == "dressing_gown":
        words = f"{rec.get('title', '')} {rec.get('description', '')}".lower()
        return {"style": "poncho"} if "poncho" in words else {}
    if ptype not in FABRIC_TYPES or shape not in ("knickers", "vest", "slip"):
        return {}
    fabric = _attribute(rec, "fabric").lower().replace(" ", "_").replace("-", "_")
    return {"fabric": fabric} if fabric else {}
