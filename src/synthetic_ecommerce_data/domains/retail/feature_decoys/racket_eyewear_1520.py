"""Class-8 decoys of the racket sports glasses (gen#1520 slice 2, the rule of gen#368).

The racket sports glasses are a true type of ``Sports & Outdoors > Team & Racket Sports > Racket
Sports Eyewear``; two products of another department hold their words in the title: a cushion
printed with squash glasses and a beach towel printed with racquetball glasses. The structured
fields tell the truth (department, category path, product type, drawing), so a department policy
drops each. No title or description names a color, and both kinds are ones the tables already
hold. Neither is a clothing kind, so no apparel decoy is cloned from them.
"""

# ruff: noqa: E501 -- the decoy rows read better whole than wrapped (prototype only).

from __future__ import annotations

from collections.abc import Callable
from typing import Any

# DY numbers 9639 and 9640: a block of its own after basic_clothing_1450's 9637 and 9638.
_FIRST = 9639


def word_rows(d: Callable[..., Any]) -> tuple[Any, ...]:
    rows = (
        # kind, title, description, color, query, noun, cross, target
        ("cushion", "Squash Glasses Print Cushion", "A cushion with a print of squash glasses and a zip cover.", "Blue", "squash glasses", "squash", True, "Racket Sports Glasses"),
        ("s_towel", "Racquetball Glasses Print Beach Towel", "A large cotton towel with a racquetball glasses print, for the beach.", "Green", "racquetball glasses", "racquetball", True, "Racket Sports Glasses"),
    )
    return tuple(
        d(_FIRST + i, kind, title, desc, color, query, noun, "department", cross=cross, target=target)
        for i, (kind, title, desc, color, query, noun, cross, target) in enumerate(rows)
    )
