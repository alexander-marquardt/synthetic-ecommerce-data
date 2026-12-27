"""The printed label of an invented soft drink brand: its color, mark and flavor band (#1462).

A soft drink of a brand in :data:`LIVERIES` is printed in the brand's color on its can, its
bottle's wrap and its multipack's carrier (:mod:`kit_soft_drinks`), with the brand's own mark over
a band in the flavor's color that names the flavor. Both marks are drawn here by code and copy no
real logo: ``goga`` is a cursive "Goga" in four pen strokes, with no ribbon under it, and
``schlepsi`` an amber disc of rising bubbles over the name, with no wave across it.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from synthetic_ecommerce_data.domains.retail.kit import INK, LW_DETAIL, _word

_PAIR = re.compile(r"(-?[\d.]+),(-?[\d.]+)")
#: "Goga" as pen strokes, x 0 to 4 and y -1 to 1.1, before the slant: G, o, g and a.
_GOGA = (
    "M1,-.7 C.75,-1.1 0,-1 0,-.2 C0,.45 .8,.5 1,-.1 L.55,-.1 M1,-.1 C1.1,.5 .9,1 .4,.9",
    "M1.75,-.25 C1.4,-.3 1.25,0 1.3,.2 C1.35,.5 1.85,.5 1.9,.1 C1.93,-.1 1.85,-.25 1.7,-.25",
    "M2.77,-.1 C2.45,-.4 2.15,0 2.2,.2 C2.25,.5 2.7,.45 2.77,-.2 L2.77,.7 C2.75,1.15 2.3,1.15 2.2,.85",
    "M3.6,-.1 C3.25,-.4 2.95,0 3,.2 C3.05,.5 3.5,.45 3.6,-.2 L3.6,.2 C3.62,.45 3.8,.45 4,.2",
)
_SLANT = 0.22
#: The bubbles in Schlepsi's disc: (x, y, r) as shares of the disc's radius.
_BUBBLES = ((-0.32, 0.38, 0.3), (0.3, 0.1, 0.22), (-0.08, -0.38, 0.15))


def _goga(cx: float, cy: float, w: float, h: float, ink: str) -> list[str]:
    """The cursive "Goga", in the box ``w`` by ``h`` round (cx, cy)."""
    k = min(w / 4.4, h / 2.4)

    def place(m: re.Match[str]) -> str:
        x, y = float(m[1]), float(m[2])
        return f"{cx + k * (x - 2 - _SLANT * y):.1f},{cy + k * (y - 0.05):.1f}"

    d = " ".join(_PAIR.sub(place, stroke) for stroke in _GOGA)
    return [
        f'<path class="wordmark-goga" d="{d}" fill="none" stroke="{ink}" stroke-width="{k * 0.24:.1f}" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    ]


def _schlepsi(cx: float, cy: float, w: float, h: float, ink: str) -> list[str]:
    """An amber disc of rising bubbles over the name, in the box ``w`` by ``h`` round (cx, cy)."""
    r = min(w * 0.36, h * 0.33)
    y = cy - h / 2 + r + 1
    return [
        f'<circle class="wordmark-schlepsi" cx="{cx:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#f2b632" '
        f'stroke="{ink}" stroke-width="{max(1.0, r * 0.12):.1f}"/>',
        *(
            f'<circle cx="{cx + r * bx:.1f}" cy="{y + r * by:.1f}" r="{r * br:.1f}" fill="{ink}"/>'
            for bx, by, br in _BUBBLES
        ),
        _word("Schlepsi", cx, cy + h * 0.36, w, h * 0.3, ink),
    ]


@dataclass(frozen=True)
class Livery:
    """A brand's printed label: its color, the ink on it, its mark's name and how that draws."""

    label: str
    ink: str
    mark: str
    draw: Callable[[float, float, float, float, str], list[str]]


#: Brand -> its label. Both brands are invented (#1462).
LIVERIES = {
    "Goga Cola": Livery("#b4232a", "#ffffff", "goga", _goga),
    "Schlepsi Cola": Livery("#1d4f9e", "#ffffff", "schlepsi", _schlepsi),
}


def printed(
    livery: Livery, cx: float, top: float, foot: float, w: float, accent: str, word: str | None
) -> list[str]:
    """The label's print in the box ``w`` wide from ``top`` to ``foot``: the brand's mark, over a
    band in the flavor's color ``accent`` that says ``word``."""
    tall = foot - top
    band = top + tall * 0.76
    r, g, b = (int(accent[i : i + 2], 16) for i in (1, 3, 5))
    ink = INK if 0.299 * r + 0.587 * g + 0.114 * b > 140 else "#ffffff"
    out = [
        f'<rect class="flavor-band" x="{cx - w / 2:.1f}" y="{band:.1f}" width="{w:.1f}" '
        f'height="{foot - band:.1f}" fill="{accent}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
    ]
    if word:
        out += livery.draw(cx, (top + band) / 2, w * 0.84, (band - top) * 0.86, livery.ink)
        out.append(_word(word, cx, (band + foot) / 2, w * 0.86, (foot - band) * 0.72, ink))
    return out
