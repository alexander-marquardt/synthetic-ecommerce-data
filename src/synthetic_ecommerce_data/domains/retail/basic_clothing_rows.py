"""Basic clothing the catalog did not carry (gen#1450, slice 3): paths, sizes and the row helper.

Kids' underwear, snow trousers, rompers, leotards, overalls, baby trousers and girls' skirts each
have a spec of their own in ``type_specs`` and a leaf of their own, and :mod:`kit_basic_clothing`
draws them. There is one row per drawn value, so no two rows of a leaf share a picture. The
brands are the babywear range's invented ones, already owned in :data:`breadth_rows.OWNERS`.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import (
    kit_basic_clothing,  # noqa: F401 -- registers the seven shapes
)
from synthetic_ecommerce_data.domains.retail.babywear_rows import (
    ADULT,
    BABY,
    BLACK,
    BLUE,
    FENWOLD,
    GREEN,
    GREY,
    HARBOUR,
    KIDS,
    LARKMOOR,
    LITTLE_FERNBY,
    NAVY,
    PINK,
    RED,
    WHITE,
    WRENFIELD,
    YELLOW,
    priced,
)
from synthetic_ecommerce_data.domains.retail.breadth_rows import Row
from synthetic_ecommerce_data.domains.retail.type_registry import a

__all__ = [
    "ADULT", "BABY", "BLACK", "BLUE", "FENWOLD", "GREEN", "GREY", "HARBOUR", "KIDS", "LARKMOOR",
    "LITTLE_FERNBY", "NAVY", "PINK", "RED", "WHITE", "WRENFIELD", "YELLOW",
]  # fmt: skip

CLOTHING = "Clothing"


def wear(code: str, title: str, brand: str, path: tuple[str, ...], product_type: str,
         drawn: tuple[str, str, str], price: float, description: str, colors: tuple[tuple, ...],
         sizes: tuple[str, ...], *attrs: tuple, department: str = CLOTHING,
         audience: str = "kids") -> Row:  # fmt: skip
    """One style: its colors times its sizes are its SKUs, a bigger size costing a little more.
    ``drawn`` is the attribute the picture shows, and its key is the shape's param; ``attrs`` are
    the ones no picture shows. The shape is the spec's key: the product type, lower-cased, its
    spaces as underscores."""
    return Row(code, title, brand, department, path, product_type, price,
               product_type.lower().replace(" ", "_"), description, colors, (drawn, *attrs),
               priced(sizes, price), params=((drawn[0], drawn[2].lower()),),
               audience=audience)  # fmt: skip


def material(value: str) -> tuple[str, str, str]:
    """What the garment is made of, which no picture shows. The document's ``fabric`` facet is read
    from it (``facet_leaves.MATERIAL_FABRICS``), as a dress's or a coat's is."""
    return a("material", "Material", value)
