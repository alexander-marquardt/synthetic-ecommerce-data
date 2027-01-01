"""Snow Trousers (gen#1450): Sports & Outdoors > Winter Sports > Snow Trousers.

Padded, waterproof trousers for skiing and playing in the snow, for adults and for kids. One row
per way of holding them up, an elastic waist, a bib (salopettes) or suspenders, which is the
drawing (:func:`kit_basic_clothing.snow_trousers`), so ``derivable`` is False. A SKU is a color in
a size. They sit beside the ski goggles and the snowboards; the baby snowsuits stay in Kids.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from dataclasses import replace

from synthetic_ecommerce_data.domains.retail import basic_clothing_rows as bc
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a

_DEPARTMENT = "Sports & Outdoors"
_PATH = (_DEPARTMENT, "Winter Sports", "Snow Trousers")


def _snow(code: str, title: str, brand: str, style: str, price: float, description: str,
          colors: tuple[tuple, ...], sizes: tuple[str, ...], audience: str) -> Row:  # fmt: skip
    return bc.wear(code, title, brand, _PATH, "Snow Trousers", a("style", "Style", style), price,
                   description, colors, sizes, a("material", "Material", "Polyester"),
                   a("season", "Season", "Winter"), department=_DEPARTMENT, audience=audience)  # fmt: skip


ROWS = (
    _snow("SNTELW", "Waterproof Snow Trousers with Elastic Waist", bc.LARKMOOR, "Elastic Waist", 45.0,
          "Insulated snow trousers with an elastic waist, taped seams, reinforced knees and snow gaiters at the ankle.",
          (bc.BLACK, bc.RED, bc.BLUE), bc.ADULT, "adult"),
    _snow("SNTBIB", "Kids' Bib Snow Trousers (Salopettes)", bc.HARBOUR, "Bib", 38.0,
          "Padded salopettes with a high bib and adjustable straps that keep snow out when a child sits down to sled.",
          (bc.GREEN, bc.YELLOW, bc.PINK), bc.KIDS, "kids"),
    _snow("SNTSUS", "Ski Snow Trousers with Suspenders", bc.LARKMOOR, "Suspenders", 52.0,
          "Ski trousers with detachable suspenders, a padded seat and zipped vents on the thigh.",
          (bc.WHITE, bc.NAVY, bc.GREY), bc.ADULT, "adult"),
)  # fmt: skip


def _decoy(base: Row, code: str, title: str, description: str, color: tuple) -> Row:
    return replace(base, code=code, title=title, brand=bc.HARBOUR, description=description, colors=(color,))


SPEC = TypeSpec(
    key="snow_trousers",
    department=_DEPARTMENT,
    product_type="Snow Trousers",
    rows=ROWS,
    decoys=(
        Decoy(4, "jacket snow trousers", "vocabulary", _decoy(ROWS[0], "SNTDJK", "Jacket-Matching Snow Trousers",
              "Snow trousers cut to match our ski jacket, sold on their own.", bc.BLUE)),
        Decoy(6, "white snow trousers", "generic", _decoy(ROWS[2], "SNTDWP", "White Peak Snow Trousers with Suspenders",
              "From the White Peak range: ski trousers with suspenders.", bc.NAVY)),
    ),
)  # fmt: skip
