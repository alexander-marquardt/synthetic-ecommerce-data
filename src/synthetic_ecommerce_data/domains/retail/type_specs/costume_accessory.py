"""Costume accessories (gen#1450): Gifts > Costumes & Dress-Up > Costume Accessories.

Novelty headbands and fake mustaches, each sold on its card. ``derivable`` is False: one row per
style, and the style is the drawing (:func:`kit_costumes.novelty_headband` and
:func:`kit_costumes.fake_mustache`). One size, a SKU per color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.costumes_rows import (
    BLACK,
    BLUE,
    BROWN,
    CALDERBY,
    DEPARTMENT,
    FERNBY,
    GINGER,
    GREEN,
    GREY,
    HEADBANDS,
    LANTERNBY,
    MUSTACHES,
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

_BAND = (HEADBANDS, "Costume Accessory", "novelty_headband")
_MUSTACHE = (MUSTACHES, "Costume Accessory", "fake_mustache")

ROWS = (
    piece(
        "CACCAT",
        "Cat Ears Novelty Headband",
        FERNBY,
        *_BAND,
        "Cat Ears",
        5.0,
        "A novelty headband with a pair of soft cat ears.",
        (BLACK, WHITE, PINK),
        "Felt",
    ),
    piece(
        "CACBUN",
        "Bunny Ears Novelty Headband",
        FERNBY,
        *_BAND,
        "Bunny Ears",
        5.5,
        "A novelty headband with tall bunny ears for a spring party.",
        (WHITE, PINK, YELLOW),
        "Faux Fur",
    ),
    piece(
        "CACDEV",
        "Devil Horns Novelty Headband",
        THISTLE,
        *_BAND,
        "Devil Horns",
        4.5,
        "A novelty headband with two curved horns for a quick Halloween outfit.",
        (RED, BLACK),
        "Satin",
    ),
    piece(
        "CACUNI",
        "Unicorn Novelty Headband",
        PIPWICK,
        *_BAND,
        "Unicorn",
        7.0,
        "A unicorn headband with a golden horn, small ears and a row of flowers.",
        (PURPLE, PINK, BLUE),
        "Felt",
    ),
    piece(
        "CACANT",
        "Reindeer Antlers Novelty Headband",
        LANTERNBY,
        *_BAND,
        "Reindeer Antlers",
        5.0,
        "A holiday headband with soft reindeer antlers for the office party.",
        (RED, GREEN, BROWN),
        "Faux Fur",
    ),
    piece(
        "CACALN",
        "Alien Boppers Novelty Headband",
        PIPWICK,
        *_BAND,
        "Alien Boppers",
        4.0,
        "A headband with two springy boppers that nod as you walk.",
        (GREEN, YELLOW, BLUE),
        "Plastic",
    ),
    piece(
        "CACHAN",
        "Handlebar Fake Mustache",
        CALDERBY,
        *_MUSTACHE,
        "Handlebar",
        3.5,
        "A stick-on handlebar mustache with curled ends and a skin-safe adhesive strip.",
        (BLACK, BROWN, GINGER),
        "Synthetic Hair",
    ),
    piece(
        "CACWAL",
        "Walrus Fake Mustache",
        THISTLE,
        *_MUSTACHE,
        "Walrus",
        4.0,
        "A thick, droopy stick-on walrus mustache for a play or a photo booth.",
        (GREY, BROWN, BLACK),
        "Synthetic Hair",
    ),
    piece(
        "CACCHV",
        "Chevron Fake Mustache",
        LANTERNBY,
        *_MUSTACHE,
        "Chevron",
        3.0,
        "A wide stick-on chevron mustache that peels off cleanly.",
        (BROWN, BLACK, GINGER),
        "Synthetic Hair",
    ),
    piece(
        "CACHOR",
        "Horseshoe Fake Mustache",
        CALDERBY,
        *_MUSTACHE,
        "Horseshoe",
        3.5,
        "A long stick-on horseshoe mustache that runs down to the chin.",
        (GINGER, BLACK, GREY),
        "Synthetic Hair",
    ),
)

SPEC = TypeSpec(
    key="costume_accessory",
    department=DEPARTMENT,
    product_type="Costume Accessory",
    rows=ROWS,
    decoys=(
        Decoy(4, "red headband", "vocabulary", decoy(ROWS[0], "CACDRB", "Red Bow Cat Ears Novelty Headband",
              "A novelty headband with cat ears in white, to wear with a red bow of your own.", WHITE)),
        Decoy(6, "blue mustache", "generic", decoy(ROWS[6], "CACDBM", "Blue Moon Handlebar Fake Mustache",
              "From the Blue Moon costume range: a stick-on handlebar mustache in brown.", BROWN)),
    ),
)  # fmt: skip
