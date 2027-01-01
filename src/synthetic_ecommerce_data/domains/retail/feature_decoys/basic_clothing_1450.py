"""Class-8 decoys of snow trousers, the basic clothing group's sports type (gen#1450, gen#368).

Snow trousers are a true type of the Winter Sports leaves of Sports & Outdoors, so like every type
there it gets two products of another department whose title holds its words. The structured fields
tell the truth, so a department policy drops each. No title or description names a color, and both
kinds are ones the tables already hold.
"""

# ruff: noqa: E501 -- the decoy rows read better whole than wrapped (prototype only).

from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

_Row = TypeVar("_Row")

# DY numbers 9637 and 9638: after outdoor_winter_959's 9621 to 9636.
_FIRST = 9637


def word_rows(d: Callable[..., _Row]) -> tuple[_Row, ...]:
    rows = (
        # kind, title, description, color, query, noun, cross, target
        (
            "cushion",
            "Snow Trousers Print Cushion",
            "A cushion with a print of a pair of snow trousers and a zip cover.",
            "Blue",
            "snow trousers",
            "snow",
            True,
            "Snow Trousers",
        ),
        (
            "s_tote",
            "Snow Trousers Print Tote Bag",
            "A canvas tote bag with a snow trousers print on one side.",
            "Red",
            "snow trousers",
            "snow",
            False,
            "Snow Trousers",
        ),
    )
    return tuple(
        d(
            _FIRST + i,
            kind,
            title,
            desc,
            color,
            query,
            noun,
            "department",
            cross=cross,
            target=target,
        )
        for i, (kind, title, desc, color, query, noun, cross, target) in enumerate(rows)
    )


def ids() -> frozenset[str]:
    """Every product id of these decoys (``PLT-DY9637`` and ``PLT-DY9638``): a check pinned to
    the types they share a type with leaves them out by these, not by a prefix."""
    return frozenset(word_rows(lambda n, *_, **__: f"PLT-DY{n:02d}"))
