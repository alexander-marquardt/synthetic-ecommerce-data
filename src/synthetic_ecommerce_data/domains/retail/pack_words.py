"""The words a food pack prints: the diet word its label keeps, and the rows it is in (gen#1659).

A label is short, so "Gluten Free Oat Porridge" once printed "Oat Porridge". :func:`kept` puts the
diet word back. A long label that holds one is then set in rows, the diet word over the product,
where that prints larger letters than one row would (:func:`word`).
"""

from __future__ import annotations

import re
from html import escape

#: The words that make a food a different product. A claim ("Organic", "No Added Sugar") is none.
DIET_WORDS = ("Gluten Free", "Lactose Free", "Alcohol Free", "Vegan", "Decaf", "Unsalted")
_DIET = re.compile(rf"\b(?:{'|'.join(DIET_WORDS)})\b")
#: A label of up to this many letters stays on one row, whatever it says ("Decaf Coffee").
ONE_ROW = 14
#: The widest an average letter of the font is, as a share of its size.
LETTER = 0.62


def kept(phrase: str, label: str) -> str:
    """``label`` led by the diet word of ``phrase``, the title's product words, when it lacks it."""
    found = _DIET.search(phrase)
    return label if found is None or found[0] in label else f"{found[0]} {label}"


def settings(text: str) -> list[list[str]]:
    """The ways a pack may set ``text``, each a list of rows. A long label with a diet word may
    break after it, and on a narrow pack inside it too ("Alcohol", "Free", "Cider")."""
    found = _DIET.search(text)
    rest = text[found.end() :].strip() if found else ""
    if found is None or not rest or len(text) <= ONE_ROW:
        return [[text]]
    led = text[: found.end()]
    first, _, last = led.rpartition(" ")
    return [[text], [led, rest], *([[first, last, rest]] if first else [])]


def word(
    text: str, cx: float, cy: float, width: float, max_size: float, color: str, font: str
) -> str:
    """``text`` centered on (cx, cy) in the setting that prints it largest within ``width`` and
    the height one row of ``max_size`` has."""

    def fitted(lines: list[str]) -> float:
        longest = max(len(line) for line in lines)
        return min(max_size / len(lines), width / (LETTER * max(longest, 1)))

    lines = max(settings(text), key=fitted)
    size = fitted(lines)
    first = cy - size * 1.08 * (len(lines) - 1) / 2
    return "".join(
        f'<text x="{cx:g}" y="{first + size * 1.08 * i + size * 0.35:.1f}" font-family="{font}" '
        f'font-weight="700" font-size="{size:.1f}" text-anchor="middle" '
        f'fill="{color}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )
