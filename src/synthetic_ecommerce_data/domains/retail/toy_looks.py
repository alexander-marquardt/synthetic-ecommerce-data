"""Which toy each Soft Toy and Bath Toy is drawn as, and in what material (gen#1197).

These two types share the motif shapes of :mod:`kit_motifs`, and one motif is many products: a
``bird`` is a round owl, a flat sleep buddy, a duckling or a seagull when it is sewn, and a duck or
a set of nesting cups when it is molded. So the toy is read from the product's type and shape and,
within them, from the words of its title. A derived style keeps the words of the template it came
from, so it keeps the toy too. The last row of each category names no word: it is the drawing of
any other product of the category.

:func:`textured_looks.look` asks here for a category it does not name itself.
"""

from __future__ import annotations

from typing import Any

#: (product type, shape) -> its (words of the title, toy) rows, read in order.
TOYS: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {
    ("Soft Toy", "cat"): (
        ("Beast", "beast"),
        ("Mascot", "lion"),
        ("Ghost", "ghost cat"),
        ("", "cat"),
    ),
    ("Soft Toy", "bird"): (
        ("Sleep Buddy", "sleep owl"),
        ("Owl", "owl"),
        ("Duckling", "duckling"),
        ("Seagull", "seagull"),
        ("", "small bird"),
    ),
    ("Soft Toy", "whale"): (("", "whale"),),
    ("Soft Toy", "dinosaur"): (
        ("Cuddle Toy", "long-neck dinosaur"),
        ("Rumblesaur", "long-neck dinosaur"),
        ("Plaything Story", "nervous dinosaur"),
        ("", "big-foot dinosaur"),
    ),
    ("Soft Toy", "star"): (("", "star"),),
    ("Bath Toy", "bird"): (("Cups", "cups"), ("", "duck")),
    ("Bath Toy", "cat"): (("", "floating cat"),),
    ("Bath Toy", "dinosaur"): (("", "squirting dinosaur"),),
    ("Bath Toy", "whale"): (("Bath Set", "whale and cups"), ("", "squirting whale")),
}


def _toy(rec: dict) -> str | None:
    category = (rec.get("product_type", ""), rec.get("drawing", {}).get("shape", ""))
    rows = TOYS.get(category, ())
    return next((toy for words, toy in rows if words in rec.get("title", "")), None)


def look(rec: dict) -> str | None:
    """The look of ``rec``: ``soft toy`` or ``bath toy``, if it is one of the categories above."""
    return rec["product_type"].lower() if _toy(rec) else None


def params(rec: dict) -> dict[str, str]:
    """The toy, and the cloth or the skin it is made in, as drawing params; nothing for a product
    of another category. A product that names no material is plush or glossy rubber."""
    toy = _toy(rec)
    if toy is None:
        return {}
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_plush_parts as parts

    made = [a["value"] for a in rec.get("attributes", ()) if a["key"] in ("fabric", "material")]
    if rec["product_type"] == "Bath Toy":
        return {
            "toy": toy,
            "skin": next((parts.SKINS[m] for m in made if m in parts.SKINS), "gloss"),
        }
    return {
        "toy": toy,
        "cloth": next((parts.CLOTHS[m] for m in made if m in parts.CLOTHS), "plush"),
    }


def drawings() -> dict[str, Any]:
    """look -> its drawing."""
    # deferred: these draw with the kit, which imports this module through textured_looks
    from synthetic_ecommerce_data.domains.retail import kit_bath_toys, kit_soft_toys

    return kit_soft_toys.DRAWINGS | kit_bath_toys.DRAWINGS
