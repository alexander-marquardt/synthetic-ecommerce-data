"""Placemats (gen#1450): Home > Kitchen & Dining > Placemats.

Four shapes, each the whole drawing (:func:`kit_kitchen_serving.placemat`), so ``derivable`` is
False. A SKU is a color times its pack: one mat, or four, which the picture shows.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kitchen_serving_rows import (
    BLACK,
    BLUE,
    CALDERBY,
    GREEN,
    GREY,
    HEARTH,
    LANTERNBY,
    NATURAL,
    RED,
    WHITE,
    YELLOW,
    decoy,
    goods,
    shape_of,
)
from synthetic_ecommerce_data.domains.retail.tableware_rows import _packs
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _mat(code: str, title: str, brand: str, shape: str, material: str, one: float, four: float,
         description: str, colors: tuple[tuple, ...], washable: bool) -> Row:  # fmt: skip
    return goods(code, title, brand, "Placemats", "Placemat", "placemat", shape_of(shape), one,
                 description, colors, a("material", "Material", material), *((a("washable", "Washable", "Yes"),) if washable else ()),
                 sizes=_packs((1, one), (4, four)))  # fmt: skip


ROWS = (
    _mat("PLMREC", "Rectangular Fringed Placemat", CALDERBY, "Rectangular", "Cotton", 6.0, 20.0,
         "A ribbed cotton mat with a fringe at each end and two woven bands.",
         (RED, BLUE, GREEN, WHITE), True),
    _mat("PLMRND", "Round Braided Placemat", LANTERNBY, "Round", "Jute", 7.0, 24.0,
         "Thick braided cord wound into a circle, to set under a hot plate.",
         (NATURAL, BLACK, BLUE), False),
    _mat("PLMOVL", "Oval Quilted Placemat", HEARTH, "Oval", "Cotton", 6.5, 22.0,
         "A padded mat with diamond quilting and a bound edge.",
         (YELLOW, RED, WHITE), True),
    _mat("PLMOCT", "Octagonal Wipe-Clean Placemat", LANTERNBY, "Octagonal", "Vinyl", 5.0, 16.0,
         "A woven vinyl mat that rinses under the tap, with a double border.",
         (GREY, BLACK, GREEN), False),
)  # fmt: skip


SPEC = TypeSpec(
    key="placemat",
    department="Home",
    product_type="Placemat",
    rows=ROWS,
    decoys=(
        Decoy(4, "wood placemat", "vocabulary", decoy(ROWS[3], "PLMDWT", "Wood Table Octagonal Placemat", CALDERBY,
              "A soft-backed mat that will not scratch the top of a wood table.", BLUE)),
        Decoy(6, "black placemat", "generic", decoy(ROWS[1], "PLMDBP", "Black Pine Round Placemat", HEARTH,
              "From the Black Pine range: a circle of thick braided cord, in green.", GREEN)),
    ),
)  # fmt: skip
