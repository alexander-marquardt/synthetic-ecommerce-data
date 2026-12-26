"""Costume masks (gen#1450): Gifts > Costumes & Dress-Up > Costume Masks.

Character masks to wear and a plain art mask to paint. ``derivable`` is False: one row per style,
and the style is the whole drawing (:func:`kit_costumes.costume_mask`). One size, a SKU per color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.costumes_rows import (
    ART_MASKS,
    BLACK,
    BLUE,
    CALDERBY,
    CHARACTER_MASKS,
    DEPARTMENT,
    FERNBY,
    GREEN,
    GREY,
    LANTERNBY,
    ORANGE,
    PINK,
    PIPWICK,
    PURPLE,
    RED,
    THISTLE,
    WHITE,
    YELLOW,
    decoy,
    piece,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, TypeSpec

_KIND = ("Costume Mask", "costume_mask")

ROWS = (
    piece(
        "CMKART",
        "Plain Art Mask to Paint",
        LANTERNBY,
        ART_MASKS,
        *_KIND,
        "Blank Face",
        4.0,
        "A smooth paper pulp face mask to paint, glue and decorate, with an elastic strap.",
        (WHITE, BLACK, RED, BLUE),
        "Paper Pulp",
    ),
    piece(
        "CMKCAT",
        "Cat Costume Mask",
        FERNBY,
        CHARACTER_MASKS,
        *_KIND,
        "Cat",
        7.0,
        "A cat face mask with pointed ears and whiskers, on an elastic strap.",
        (BLACK, ORANGE, WHITE),
        "Felt",
    ),
    piece(
        "CMKWLF",
        "Wolf Costume Mask",
        PIPWICK,
        CHARACTER_MASKS,
        *_KIND,
        "Wolf",
        9.0,
        "A wolf face mask with a pale muzzle for a woodland play or Halloween.",
        (GREY, BLACK),
        "Foam",
    ),
    piece(
        "CMKSKL",
        "Skull Halloween Mask",
        THISTLE,
        CHARACTER_MASKS,
        *_KIND,
        "Skull",
        8.0,
        "A skull mask with deep eye sockets and a row of teeth for Halloween night.",
        (WHITE, BLACK, GREEN),
        "Plastic",
    ),
    piece(
        "CMKMSQ",
        "Feathered Venetian Mask",
        CALDERBY,
        CHARACTER_MASKS,
        *_KIND,
        "Venetian",
        14.0,
        "A half-face Venetian mask with gold trim and three feathers.",
        (RED, PURPLE, BLACK, BLUE),
        "Satin",
    ),
    piece(
        "CMKROB",
        "Robot Costume Mask",
        PIPWICK,
        CHARACTER_MASKS,
        *_KIND,
        "Robot",
        8.0,
        "A square robot mask with an antenna for role play and school shows.",
        (BLUE, YELLOW, GREEN, PINK),
        "Plastic",
    ),
)

SPEC = TypeSpec(
    key="costume_mask",
    department=DEPARTMENT,
    product_type="Costume Mask",
    rows=ROWS,
    decoys=(
        Decoy(4, "red mask", "vocabulary", decoy(ROWS[4], "CMKDRR", "Red Ribbon Feathered Venetian Mask",
              "A half-face Venetian mask in black, tied with a red ribbon.", BLACK)),
        Decoy(6, "blue mask", "generic", decoy(ROWS[1], "CMKDBM", "Blue Moon Cat Costume Mask",
              "From the Blue Moon costume range: a cat face mask in white.", WHITE)),
    ),
)  # fmt: skip
