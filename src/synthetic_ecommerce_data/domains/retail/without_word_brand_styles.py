"""Marks and house styles of the two invented brands whose name holds a without word (gen#1293).

``Without the Pig`` (plant-based meat) and ``Without You`` (clothing), the brands of
:mod:`without_word_rows`. Each draws its own name on its product images: a lockup whose wordmark is
the brand field, spelled the way the title spells it.

:mod:`house_styles` imports this module with the other brand-style modules, so the two marks join
``MARKS`` and the two styles join ``HOUSE_STYLES`` whichever module is imported first.
"""

# ruff: noqa: E501 -- the style table reads best whole (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import house_styles as hs
from synthetic_ecommerce_data.domains.retail.house_styles import H, _stroke


def m_seedling(c: str) -> list[str]:
    """A sprout of two leaves on one stem: the plant that stands in for the pig."""
    return [
        _stroke("M0,.9 L0,-.1", 0.12, c),
        f'<path d="M0,-.1 Q-.85,-.2 -.8,-.85 Q-.1,-.8 0,-.1 Z" fill="{c}"/>',
        f'<path d="M0,.15 Q.85,.05 .8,-.6 Q.1,-.55 0,.15 Z" fill="{c}"/>',
    ]


def m_halfheart(c: str) -> list[str]:
    """A heart drawn as one solid half and one outlined half."""
    return [
        f'<path d="M0,-.45 Q-.35,-.95 -.75,-.55 Q-1,-.15 0,.85 Z" fill="{c}"/>',
        _stroke("M0,-.45 Q.35,-.95 .75,-.55 Q1,-.15 0,.85", 0.1, c),
    ]


NEW_MARKS = {"seedling": m_seedling, "halfheart": m_halfheart}
hs.MARKS.update(NEW_MARKS)

# fmt: off
#: Brand -> house style: both lockups, so the wordmark is the brand field.
STYLES = {
    "Without the Pig": H("rounded", "#4f8a3a", "#1f3318", 1.0, False, "round", "seedling",  "mark_left",  "bottom_left", "none", "humanist", 700, "lower", 0.0),
    "Without You":     H("thin",    "#9a3a5a", "#3a1a26", 0.9, False, "round", "halfheart", "mark_above", "top_right",   "none", "serif",    400, "caps",  2.5, True),
}
# fmt: on
hs.HOUSE_STYLES.update(STYLES)
