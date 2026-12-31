"""How each jacket is cut and what it is made of, read from its record (gen#1204).

A shape's own params say little: a ``puffer`` that is "Hooded" or "Longline" in its title may carry
none, and no shape has one for its cloth. Coat, Jacket and Puffer Jacket share the ``puffer``, and
Jacket and Bomber Jacket the ``bomber_jacket``. So :func:`params` reads the words of the title, and
the product type, into the params :mod:`kit_textured_puffers` and :mod:`kit_textured_jackets` draw
from. What the record's drawing already states is never overruled. A word a decoy only borrows
("Brown Denim Hoodie": the description says it is not denim) is not in the tables.
"""

from __future__ import annotations

Rows = tuple[tuple[str, str], ...]

#: The finishes a title can name on any of the garments.
_FINISH: Rows = (("Leather-Look", "leather"), ("Suede-Look", "suede"), ("Cashmere-Feel", "wool"))

#: shape -> param -> its (words of the title, value) rows, read in order. A title that holds none of
#: the words gives no param, and the drawing's own default holds.
CUTS: dict[str, dict[str, Rows]] = {
    "puffer": {
        "length": (("Longline", "longline"), ("Cropped", "cropped")),
        "hood": (("Hooded", "yes"),),
        "quilt": (("Quilted", "diamond"),),
        "collar": (("Funnel Neck", "funnel"),),
        "cloth": (
            ("Glossy", "gloss"),
            ("Ripstop", "ripstop"),
            ("Matte", "matte"),
            ("Recycled", "matte"),
            *_FINISH,
        ),
    },
    "gilet": {"cloth": (*_FINISH, ("Quilted", "twill"))},
    "bomber_jacket": {
        "length": (("Cropped", "cropped"),),
        "hood": (("Hooded", "yes"),),
        "quilt": (("Quilted", "diamond"), ("Padded", "channel")),
        "trim": (("Contrast", "contrast"), ("Satin Trim", "satin")),
        "cloth": (
            ("Satin Finish", "satin"),
            ("Ripstop", "ripstop"),
            ("Cord ", "cord"),
            ("Tweed", "tweed"),
            ("Boucle", "boucle"),
            *_FINISH,
            ("Wool", "wool"),
            ("Flannel", "wool"),
            ("Baseball", "wool"),
        ),
    },
    "utility_jacket": {
        "cloth": (("Denim Chore", "denim"), ("Corduroy", "cord"), *_FINISH),
    },
    "shacket": {
        "cloth": (("Corduroy", "cord"), ("Cotton", "twill"), *_FINISH),
    },
    "windbreaker": {"cloth": (("Packable", "ripstop"), *_FINISH)},
    "hoodie": {"cloth": (("Fleece", "fleece"), ("Cashmere Pullover", "wool"), *_FINISH)},
    "bolero": {
        "cloth": (
            ("Lace", "lace"),
            ("Satin", "satin"),
            ("Knitted", "knit"),
            ("Cardigan", "knit"),
            *_FINISH,
        ),
    },
}
#: (product type, shape) -> which of the shape's builds the type is.
BUILDS = {
    ("Coat", "puffer"): "coat",
    ("Jacket", "puffer"): "jacket",
    ("Puffer Jacket", "puffer"): "puffer",
    ("Jacket", "bomber_jacket"): "flight",
}


def params(rec: dict) -> dict[str, str]:
    """What the title and the type of ``rec`` add to its drawing's params; nothing for a record
    whose shape is not one of :data:`CUTS`."""
    drawing = rec.get("drawing", {})
    shape, title = drawing.get("shape", ""), rec.get("title", "")
    if shape not in CUTS:
        return {}
    stated = drawing.get("params") or {}
    own = {}
    for param, rows in CUTS[shape].items():
        value = next((value for words, value in rows if words in title), None)
        if value and param not in stated:
            own[param] = value
    build = BUILDS.get((rec.get("product_type", ""), shape))
    if build is None and "Baseball" in title:
        build = "baseball"
    return own | ({"build": build} if build else {})
