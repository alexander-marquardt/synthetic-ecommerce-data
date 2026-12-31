"""Suits sold as a set (gen#215, redrawn in gen#1204): a women's trouser suit and a boys' suit.

A set is laid out as its pieces: the jacket over the trousers beside it, and a three piece boys'
suit's waistcoat below them, all at one scale and in one cloth, with the pieces of
:mod:`kit_suits`. Every piece is a ``class="piece"`` group, so the drawing counts what the record's
``piece_count`` states.

* ``trouser_suit(jacket, fit)``: the jacket is ``single`` (notch lapel), ``double`` (peak lapel
  and a second column of buttons) or ``collarless`` (a round neck, buttoned to the top); ``fit`` is
  the cut of the trouser leg, ``slim``, ``straight`` or ``wide``.
* ``boys_suit(pieces, fit)``: ``pieces`` 2 is a jacket and trousers, 3 adds the waistcoat; ``fit``
  is ``slim`` or ``regular``, which cuts the jacket and the trouser leg.

The jacket carries ``class="jacket-<style>"``, the trouser leg ``class="legfit-<fit>"`` (a trouser
suit) or ``class="fit-<fit>"`` (a boys' suit) and the set ``class="pieces-<n>"``, so
``tests/test_retail_suit_sets_215.py`` reads the record's choice back from the drawing. A shape is
painted in the record's fill and prints no size.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_suit_parts as parts
from synthetic_ecommerce_data.domains.retail.kit import Fill, register
from synthetic_ecommerce_data.domains.retail.kit_suit_parts import Lay, group
from synthetic_ecommerce_data.domains.retail.kit_suits import (
    JACKETS,
    LEGS,
    VESTS,
    WOMENS,
    WOMENS_LEGS,
    jacket,
    leg,
    set_lays,
    suit_ground,
    suit_lays,
    trousers,
    vest,
)

#: jacket -> its lapel and how it fastens (:data:`kit_suits.FRONTS`).
STYLES = {
    "single": ("notch", "2"),
    "double": ("peak", "double"),
    "collarless": ("none", "collarless"),
}


def trouser_suit(
    paint: str,
    fill: Fill,
    label: str | None,
    jacket: str = "single",
    fit: str = "straight",
    cloth: str = "worsted",
) -> list[str]:
    style = jacket if jacket in STYLES else "single"
    fit = fit if fit in WOMENS_LEGS else "straight"
    legs = leg(*WOMENS_LEGS[fit])
    top, bottom = suit_lays(legs)
    return [
        parts.defs(cloth, "satin"),
        suit_ground(),
        group("piece", group(f"legfit-{fit}", *trousers(bottom, paint, fill, cloth, legs))),
        group("piece", group(f"jacket-{style}", *_jacket(top, paint, fill, cloth, style))),
    ]


def _jacket(lay: Lay, paint: str, fill: Fill, cloth: str, style: str) -> list[str]:
    return jacket(lay, paint, fill, cloth, WOMENS, *STYLES[style])


def boys_suit(
    paint: str,
    fill: Fill,
    label: str | None,
    pieces: str = "2",
    fit: str = "regular",
    cloth: str = "worsted",
) -> list[str]:
    fit = fit if fit in ("slim", "regular") else "regular"
    legs = leg(*LEGS[fit])
    three = pieces == "3"
    top, bottom, below = set_lays() if three else (*suit_lays(legs), None)
    out = [
        group("piece", group(f"fit-{fit}", *trousers(bottom, paint, fill, cloth, legs))),
        group("piece", *jacket(top, paint, fill, cloth, JACKETS[fit])),
    ]
    if below:
        out.append(group("piece", *vest(below, paint, fill, cloth, VESTS[fit], 5)))
    own = group(f"pieces-{len(out)}", *out)
    return [parts.defs(cloth, "satin"), suit_ground(), own]


SHAPES = {"trouser_suit": trouser_suit, "boys_suit": boys_suit}
register(SHAPES)
