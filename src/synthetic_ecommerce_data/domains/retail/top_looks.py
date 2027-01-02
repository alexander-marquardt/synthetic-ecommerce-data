"""Which look each tee, top, shirt, blouse, polo and piece of knitwear is drawn with (gen#1189).

:mod:`textured_looks` merges what this module names into its own tables. Nine product types share
the shapes ``top``, ``blouse`` and ``tshirt``, and each is drawn as its own garment. What a drawing
shows beyond the record's drawing params (a collar, a cloth, a zip, a cropped body) is read here
from the record's stated attributes, and from its title only where no attribute says it.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> the look it is drawn with.
LOOKS = {
    ("Tee", "tshirt"): "tee",
    ("T-Shirt", "top"): "tee",
    ("Top", "top"): "top",
    ("Jumper", "top"): "jumper",
    ("Knitted Top", "top"): "jumper",
    ("Cardigan", "top"): "cardigan",
    ("Polo Shirt", "top"): "polo",
    ("Shirt", "blouse"): "shirt",
    ("Blouse", "blouse"): "blouse",
}
#: The scale the smallest size of each look is drawn at (``size_ladder.BOTTOMS``, by look).
BOTTOMS = dict.fromkeys(LOOKS.values(), 0.86)

Rows = tuple[tuple[str, str], ...]
#: The words of a title -> the weave they name, the first found winning.
_WOVEN: Rows = (
    ("Breton", "breton"),
    ("Pinstripe", "pinstripe"), ("Sequin", "sequin"), ("Seersucker", "crinkle"),
    ("Herringbone", "herringbone"), ("Ribbed", "rib"), ("Waffle", "waffle"), ("Crinkle", "crinkle"),
    ("Cord ", "cord"), ("Satin", "satin"), ("Silk", "satin"), ("Flannel", "flannel"),
    ("Brushed", "flannel"), ("Denim", "twill"), ("Chambray", "twill"), ("Twill", "twill"),
    ("Oxford", "oxford"), ("Linen", "slub"), ("Slub", "slub"), ("Crepe", "crepe"),
    ("Georgette", "voile"), ("Chiffon", "voile"), ("Voile", "voile"),
)  # fmt: skip
#: look -> the cloth of a product whose title names none.
_PLAIN = {
    "tee": "", "top": "jersey", "jumper": "knit", "cardigan": "knit", "polo": "pique",
    "shirt": "poplin", "blouse": "poplin",
}  # fmt: skip
#: The fine yarns: a knit of these shows smaller stitches than a wool one.
_FINE = ("Cashmere", "Merino wool", "Cotton")
_TEES: Rows = (
    ("Henley", "henley"), ("Raglan", "raglan"), ("Ringer", "ringer"), ("Tipped", "tipped"),
    ("Pocket", "pocket"),
)  # fmt: skip
_TRIMS: Rows = (
    ("Belted", "belt"), ("Pleated", "pleats"), ("Seamed", "seams"), ("Slash Pocket", "pockets"),
    ("Boat Print", "boat"), ("Lace Trim", "lace"), ("Embroidered", "embroidery"),
)  # fmt: skip
_POCKETS: Rows = (
    ("Denim", "two"), ("Flannel", "two"), ("Oxford", "one"), ("Linen", "one"), ("Pocket", "one"),
)  # fmt: skip
_COLLARS = {
    "Button Down": "button_down", "Spread": "spread", "Cutaway": "cutaway", "Camp": "camp",
    "Grandad": "band", "Western Yoke": "western",
}  # fmt: skip
_SLEEVES = {"Short": "short", "Three quarter": "three_quarter"}


def _first(rows: Rows, title: str) -> str:
    return next((own for words, own in rows if words in title), "")


def _stated(rec: dict) -> dict[str, str]:
    return {a["key"]: str(a["value"]) for a in rec.get("attributes", ())}


def _tee(title: str, said: dict[str, str], neckline: str) -> dict[str, str]:
    return {"cut": _first(_TEES, title)}


def _top(title: str, said: dict[str, str], neckline: str) -> dict[str, str]:
    cut = "cropped" if said.get("fit") == "Cropped" else ""
    cut = "camisole" if "Camisole" in title else "tunic" if "Tunic" in title else cut
    neck = neckline if neckline in ("slash", "collared") else ""
    return {"cut": cut, "neck": neck, "trim": _first(_TRIMS, title)}


def _knit(title: str, said: dict[str, str], neckline: str) -> dict[str, str]:
    style = said.get("knit_style", "")
    return {
        "neck": "collared" if neckline == "collared" else "",
        "cloth": "cable" if style == "Cable Knit" or "Cable Knit" in title else "",
        "close": {"Half Zip": "half_zip", "Quarter Zip": "quarter_zip"}.get(style, ""),
    }


def _cardigan(title: str, said: dict[str, str], neckline: str) -> dict[str, str]:
    style = said.get("knit_style", "")
    return {
        "neck": "shawl" if style == "Shawl Collar" else "",
        "cut": {"Cropped": "cropped", "Longline": "longline"}.get(style, ""),
        "close": "zip" if style == "Zip Through" else "",
    }


def _polo(title: str, said: dict[str, str], neckline: str) -> dict[str, str]:
    return {"trim": _first((("Tipped", "tipped"), ("Button Down", "buttoned")), title)}


def _shirt(title: str, said: dict[str, str], neckline: str) -> dict[str, str]:
    arm = said.get("sleeve_length") or ("Short" if "Short Sleeve" in title else "Long")
    return {
        "collar": "band" if "Band Collar" in title else _COLLARS.get(said.get("collar", ""), ""),
        "arm": _SLEEVES.get(arm, ""),
        "pocket": _first(_POCKETS, title),
    }


def _blouse(title: str, said: dict[str, str], neckline: str) -> dict[str, str]:
    arm = _SLEEVES.get(said.get("sleeve_length", ""), "")
    return {
        "collar": "bow" if neckline == "tie-neck" else "",
        "arm": "lantern" if "Lantern Sleeve" in title else arm,
        "front": _first((("Pleated", "pleats"), ("Ruffle", "ruffle")), title),
        "pocket": "one" if "Pocket" in title else "",
    }


_READ = {
    "tee": _tee, "top": _top, "jumper": _knit, "cardigan": _cardigan, "polo": _polo,
    "shirt": _shirt, "blouse": _blouse,
}  # fmt: skip


def params(rec: dict, own: str) -> dict[str, str]:
    """What the look ``own`` shows of the record beside its drawing params; nothing for a look of
    another module. A mark the record does not have is left out, so the drawing's default stands."""
    if own not in _READ:
        return {}
    title, said = rec["title"], _stated(rec)
    cloth = _first(_WOVEN, f"{title} {said.get('material', '')} ")
    if own in ("jumper", "cardigan"):
        cloth = "fine" if said.get("material") in _FINE else ""
    marks = {"cloth": cloth or _PLAIN[own]}
    marks |= {k: v for k, v in _READ[own](title, said, rec.get("neckline") or "").items() if v}
    return {k: v for k, v in marks.items() if v}


def tables() -> tuple[dict[str, Any], ...]:
    """Every kit's look -> drawing table."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import (
        kit_textured_knits,
        kit_textured_shirts,
        kit_textured_tops,
    )

    return (kit_textured_tops.DRAWINGS, kit_textured_knits.DRAWINGS, kit_textured_shirts.DRAWINGS)
