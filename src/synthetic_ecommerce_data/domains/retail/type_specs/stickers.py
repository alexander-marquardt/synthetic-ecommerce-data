"""Stickers (gen#887): Toys > Arts & Crafts > Stickers, sheets of kids' stickers.

The leaf came with the merchandise of the invented kids' films (:mod:`kids_films`): a film's
sticker sheets sell here beside two plain ranges of the same house, so ``stickers`` finds more
than film products. A sheet's SKU carries no color (a sheet holds many), and the drawing is
:func:`kit_textured_party.sticker_sheet`: a sheet of glossy die-cut stickers, the largest in the
row's first color. Every name here is invented.
"""

# ruff: noqa: E501 -- data rows and SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import barry_plotter, kids_films
from synthetic_ecommerce_data.domains.retail.kit import register
from synthetic_ecommerce_data.domains.retail.kit_textured_party import sticker_sheet
from synthetic_ecommerce_data.domains.retail.type_registry import Row, TypeSpec, cw

register({"sticker_sheet": sticker_sheet})

_PATH = kids_films.KINDS["ST"].path

ROWS = (
    Row(
        "STKGLT",
        "Glitter Star Sticker Sheets",
        "Little Fernby",
        "Toys",
        _PATH,
        "Stickers",
        3.5,
        "sticker_sheet",
        "Six sheets of glitter stickers: stars, moons and planets that peel off cleanly for cards and diaries.",
        (cw("Purple", "#7b4fa0"),),
        audience="kids",
        colorless=True,
    ),
    Row(
        "STKPUF",
        "Puffy Animal Sticker Sheets",
        "Little Fernby",
        "Toys",
        _PATH,
        "Stickers",
        4.5,
        "sticker_sheet",
        "Four sheets of raised, squashy animal stickers for little hands, from foxes to whales.",
        (cw("Green", "#3c8d4f"),),
        audience="kids",
        colorless=True,
    ),
    *kids_films.rows_of("Stickers"),
)

SPEC = TypeSpec(
    key="stickers",
    department="Toys",
    product_type="Stickers",
    rows=(*ROWS, *barry_plotter.rows_of("Stickers")),
)
