"""Graphics cards (gen#1450): Electronics > Computers > Graphics Cards, external ones one level down.

Five styles, each the whole drawing (:func:`kit_computer_parts.graphics_card`), so ``derivable``
is False. A card comes in the one finish it is made in, so its SKU carries no color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import computer_parts_rows as cp
from synthetic_ecommerce_data.domains.retail import electronics_rows as er
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _card(code: str, title: str, brand: str, style: str, price: float, description: str,
          memory: str, connection: str = "PCIe 4.0", path: tuple[str, ...] = cp.CARDS) -> Row:  # fmt: skip
    return cp.styled(code, title, brand, path, "Graphics Card", "graphics_card", ("card_style", "Card style", style),
                     price, description, (cp.BLACK,), a("video_memory", "Video memory", memory),
                     a("connection", "Connection", connection), colorless=True)  # fmt: skip


ROWS = (
    _card("GPUDUL", "Dual-Fan Graphics Card, 8 GB", er.HALVERN, "Dual-Fan", 329.0,
          "Plays new games smoothly at 1080p and fits most mid-size tower cases.", "8 GB"),
    _card("GPUTRI", "Triple-Fan Gaming Graphics Card, 16 GB", er.TORVANE, "Triple-Fan", 799.0,
          "Three fans keep a fast card quiet through long games at 4K.", "16 GB"),
    _card("GPULOW", "Low-Profile Graphics Card for Small Cases, 4 GB", er.DASKEL, "Low-Profile", 179.0,
          "A half-height card with a short bracket for a slim office computer.", "4 GB"),
    _card("GPUBLW", "Blower Graphics Card for Workstations, 12 GB", er.MERVANE, "Blower", 649.0,
          "Blows its heat out of the back of the case, so several cards can sit side by side.", "12 GB"),
    _card("GPUEXT", "External Graphics Card with Thunderbolt Enclosure, 8 GB", er.QUORRIN, "External", 549.0,
          "A desk box with a card inside that gives a thin laptop the graphics power of a gaming tower.",
          "8 GB", "Thunderbolt 4", cp.EXTERNAL_CARDS),
)  # fmt: skip

SPEC = TypeSpec(
    key="graphics_card",
    department=cp.DEPARTMENT,
    product_type="Graphics Card",
    rows=ROWS,
    owners=cp.OWNED,
    decoys=(
        Decoy(4, "low profile graphics card", "vocabulary", cp.decoy(ROWS[1], "GPUDLN", "Low Noise Triple-Fan Graphics Card, 16 GB", er.PELLIMAR,
              "A triple-fan card whose fans stop when the computer is idle.", cp.BLACK)),
        Decoy(6, "white graphics card", "generic", cp.decoy(ROWS[0], "GPUDWP", "White Peak Dual-Fan Graphics Card, 8 GB", er.BOLTWICK,
              "From the White Peak range: a dual-fan card with a black shroud.", cp.BLACK)),
    ),
)  # fmt: skip
