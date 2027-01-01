"""Tablet cases (gen#1450): Electronics > Accessories > Tablet Cases, beside the phone cases.

Four styles, each the whole drawing (:func:`kit_device_cases.tablet_case`), so ``derivable`` is
False. A SKU per color; each case names the tablet it fits.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import device_cases_rows as dc
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _case(code: str, title: str, brand: str, style: str, price: float, description: str,
          colors: tuple[tuple, ...], fits: str, material: str) -> Row:  # fmt: skip
    return dc.styled(code, title, brand, "Tablet Case", "tablet_case", ("tablet_case_style", "Tablet case style", style),
                     price, description, colors, a("material", "Material", material), fits=fits)  # fmt: skip


ROWS = (
    _case("TBCFOL", "Folio Tablet Case", er.NIMBREL, "Folio", 24.0,
          "A cover that folds into a stand for video and wakes the screen when it opens.", (dc.BLACK, dc.BLUE, dc.RED), "GrapePad", "Faux Leather"),
    _case("TBCRGD", "Rugged Tablet Case with Kickstand", er.BOLTWICK, "Rugged", 34.0,
          "Thick rubber corners take a fall onto a hard floor, and a kickstand folds out of the back.", (dc.BLACK, dc.GREEN, dc.YELLOW), "Halvern Tab 10", "Silicone and Polycarbonate"),
    _case("TBCKBD", "Keyboard Tablet Case", er.MARRICK, "Keyboard", 59.0,
          "A case with a Bluetooth keyboard in its front cover, so the tablet works like a laptop.", (dc.BLACK, dc.GREY, dc.WHITE), "Torvane Slate Pro", "Faux Leather"),
    _case("TBCKID", "Kids Tablet Case with Handle", er.DASKEL, "Kids", 19.0,
          "A light foam case with a handle that doubles as a stand, made for small hands.", (dc.BLUE, dc.RED, dc.GREEN, dc.YELLOW), "Daskel Kids Tab", "EVA Foam"),
)  # fmt: skip

SPEC = TypeSpec(
    key="tablet_case",
    department=dc.DEPARTMENT,
    product_type="Tablet Case",
    rows=ROWS,
    owners=dc.OWNED,
    decoys=(
        Decoy(4, "red tablet case", "vocabulary", dc.decoy(ROWS[0], "TBCDRT", "Red Trim Folio Tablet Case for GrapePad", er.QUORRIN,
              "A black folio case with a thin red trim round its edge.", dc.BLACK)),
        Decoy(6, "blue tablet case", "generic", dc.decoy(ROWS[1], "TBCDBB", "Bluebell Rugged Tablet Case for Halvern Tab 10", er.ARDMOOR,
              "From the Bluebell range: a rugged case in green.", dc.GREEN)),
    ),
)  # fmt: skip
