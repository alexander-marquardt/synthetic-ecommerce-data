"""Placemats (gen#1450): Home > Kitchen & Dining > Placemats.

Four shapes, each the whole drawing (:func:`kit_kitchen_serving.placemat`), so ``derivable`` is
False. A SKU is a color times its pack: one mat, or four, which the picture shows.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kitchen_serving_rows as ks
from synthetic_ecommerce_data.domains.retail.tableware_rows import _packs
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _mat(code: str, title: str, brand: str, shape: str, material: str, one: float, four: float,
         description: str, colors: tuple[tuple, ...], washable: bool) -> Row:  # fmt: skip
    return ks.goods(code, title, brand, "Placemats", "Placemat", "placemat", ks.shape_of(shape), one,
                 description, colors, a("material", "Material", material), *((a("washable", "Washable", "Yes"),) if washable else ()),
                 sizes=_packs((1, one), (4, four)))  # fmt: skip


ROWS = (
    _mat("PLMREC", "Rectangular Fringed Placemat", ks.CALDERBY, "Rectangular", "Cotton", 6.0, 20.0,
         "A ribbed cotton mat with a fringe at each end and two woven bands.",
         (ks.RED, ks.BLUE, ks.GREEN, ks.WHITE), True),
    _mat("PLMRND", "Round Braided Placemat", ks.LANTERNBY, "Round", "Jute", 7.0, 24.0,
         "Thick braided cord wound into a circle, to set under a hot plate.",
         (ks.NATURAL, ks.BLACK, ks.BLUE), False),
    _mat("PLMOVL", "Oval Quilted Placemat", ks.HEARTH, "Oval", "Cotton", 6.5, 22.0,
         "A padded mat with diamond quilting and a bound edge.",
         (ks.YELLOW, ks.RED, ks.WHITE), True),
    _mat("PLMOCT", "Octagonal Wipe-Clean Placemat", ks.LANTERNBY, "Octagonal", "Vinyl", 5.0, 16.0,
         "A woven vinyl mat that rinses under the tap, with a double border.",
         (ks.GREY, ks.BLACK, ks.GREEN), False),
)  # fmt: skip


SPEC = TypeSpec(
    key="placemat",
    department="Home",
    product_type="Placemat",
    rows=ROWS,
    decoys=(
        Decoy(4, "wood placemat", "vocabulary", ks.decoy(ROWS[3], "PLMDWT", "Wood Table Octagonal Placemat", ks.CALDERBY,
              "A soft-backed mat that will not scratch the top of a wood table.", ks.BLUE)),
        Decoy(6, "black placemat", "generic", ks.decoy(ROWS[1], "PLMDBP", "Black Pine Round Placemat", ks.HEARTH,
              "From the Black Pine range: a circle of thick braided cord, in green.", ks.GREEN)),
    ),
)  # fmt: skip
