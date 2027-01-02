"""Gift shapes for the retail drawing kit (gen#425): a mug, a greeting card, a notebook, a money box
and a pamper hamper, each drawn as its own product (not a recolored neighbour). The drawings are
:mod:`kit_textured_presents`'s (gen#1194); this module registers them.

==============  ==========================================  ==============================
shape           draws                                       params
==============  ==========================================  ==============================
gift_mug        a mug with a handle and a design printed    design (slogan, initial,
                on its glaze; a slogan printed in words     pattern, plain), material
                (gen#1522)                                  (ceramic, stoneware, enamel),
                                                            slogan (the words, or "")
greeting_card   a card stood open before its envelope,      occasion (birthday,
                the occasion's motif and words on it        anniversary, thank_you,
                                                            wedding, new_baby, christmas)
notebook        a closed notebook before one of its         ruling (lined, dotted, plain),
                pages, which shows the ruling; its          cover (hardback, softback,
                cover shows its kind                        leather)
money_box       a pig, a rocket or a house with a coin      form (pig, rocket, house),
                slot (one ``class="slot"``)                 material (ceramic, tin, wood)
gift_hamper     a lidless wicker basket with a bow, the     contents (bath_body,
                things it holds sticking out                candle_diffuser, sock_slipper)
==============  ==========================================  ==============================

A drawing never prints a capacity, a size or a price. Every param is a string with a default.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import register
from synthetic_ecommerce_data.domains.retail.kit_textured_presents import (
    SLOGAN_WRAP,
    gift_hamper,
    gift_mug,
    greeting_card,
    money_box,
    notebook,
)

__all__ = ["SHAPES", "SLOGAN_WRAP"]

SHAPES = {
    "gift_mug": gift_mug,
    "greeting_card": greeting_card,
    "notebook": notebook,
    "money_box": money_box,
    "gift_hamper": gift_hamper,
}
register(SHAPES)
