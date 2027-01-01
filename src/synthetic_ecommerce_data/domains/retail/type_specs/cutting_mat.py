"""Cutting mats (gen#1450): Office & School > Art Supplies > Cutting Mats.

Four styles, each the whole drawing (:func:`kit_desk_tools.cutting_mat`), so ``derivable`` is
False. A SKU is a color, one size each, which the title states.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import desk_tools_rows as dt
from synthetic_ecommerce_data.domains.retail.office_rows import (
    CALDERBY,
    DEPARTMENT,
    LANTERNBY,
    THISTLE,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _mat(code: str, title: str, brand: str, style: str, material: str, size: str, price: float, description: str) -> Row:
    return dt.goods(code, title, brand, dt.CUTTING_MATS, "Cutting Mat", "cutting_mat", dt.drawn("style", style), description,
                    a("material", "Material", material), a("dimensions", "Dimensions", size), sizes=dt.single(price))


ROWS = (
    _mat("CMTSLF", "Self-Healing Cutting Mat 18 x 24 in", THISTLE, "Self-Healing", "PVC", "18 x 24 in", 22.0,
         "A mat whose surface closes behind the blade, printed with an inch grid and angle guides."),
    _mat("CMTDBL", "Double-Sided Cutting Mat 12 x 18 in", CALDERBY, "Double-Sided", "PVC", "12 x 18 in", 14.0,
         "A grid on one side and a plain surface on the other, in two tones, to turn over when one is worn."),
    _mat("CMTROT", "Rotating Cutting Mat 14 x 14 in", LANTERNBY, "Rotating", "PVC", "14 x 14 in", 26.0,
         "A round mat that turns on its base, so a quilt block can be trimmed on every side without lifting it."),
    _mat("CMTGLS", "Glass Cutting Mat 14 x 20 in", THISTLE, "Glass", "Tempered Glass", "14 x 20 in", 24.0,
         "A tempered glass mat on rubber feet that a blade does not mark, for paper, leather and clay."),
)

SPEC = TypeSpec(
    key="cutting_mat",
    department=DEPARTMENT,
    product_type="Cutting Mat",
    rows=ROWS,
    decoys=(
        Decoy(4, "rubber cutting mat", "vocabulary", dt.decoy(ROWS[3], "CMTDRB", "Rubber Feet Glass Cutting Mat 14 x 20 in", CALDERBY,
              "A glass mat that stands on four non-slip feet.", dt.GREY)),
        Decoy(6, "blue cutting mat", "generic", dt.decoy(ROWS[0], "CMTDBR", "Blue Ridge Self-Healing Cutting Mat 18 x 24 in", LANTERNBY,
              "From the Blue Ridge range: a self-healing mat in green.", dt.GREEN)),
    ),
)  # fmt: skip
