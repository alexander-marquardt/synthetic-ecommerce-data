"""The parts of a glass jar, shared by the jar looks (gen#1196).

A :class:`Jar` holds a jar's outline: its neck, its shoulder, its sides and its foot. The glass, what
is in it and where a piece of it may lie are all read off that one outline, so a piece never pokes
through the wall. A jar is seen from a little above (:data:`TILT`), and the light falls from the
upper left. A drawing lays, in order: :func:`glass`, its pieces (:func:`spots` places them),
:func:`glaze`, its label and its lid.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import random
from dataclasses import dataclass

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
)

#: How deep a round rim looks for its width, seen from a little above.
TILT = 0.11
#: Clear flint glass over a pale paper.
FLINT = "#dfe9ea"
#: The light on a round jar and its label: a lit band left of center, the far edges dark.
LIGHT = (
    '<linearGradient id="jar-light" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".24"/>'
    '<stop offset=".1" stop-color="#ffffff" stop-opacity=".1"/>'
    '<stop offset=".24" stop-color="#ffffff" stop-opacity=".36"/>'
    '<stop offset=".4" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".66" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".34"/></linearGradient>'
)


@dataclass(frozen=True)
class Jar:
    """One jar: half widths and rows. ``neck`` runs from ``top`` to ``collar``, the shoulder from
    there to ``shoulder``, and the sides on to ``foot``, ``low`` wide (``half`` if not given)."""

    neck: float
    top: float
    collar: float
    shoulder: float
    half: float
    foot: float
    low: float = 0.0
    bulge: float = 0.0  #: how far the sides swell (or, negative, are waisted) between the two
    heel: float = 20.0
    cx: float = 200.0

    def width(self, y: float) -> float:
        """The half width of the jar at the row ``y``."""
        if y <= self.collar:
            return self.neck
        if y <= self.shoulder:
            t = (y - self.collar) / (self.shoulder - self.collar)
            return self.neck + (self.half - self.neck) * t * (2 - t)
        t = min((y - self.shoulder) / (self.foot - self.shoulder), 1.0)
        side = self.half + ((self.low or self.half) - self.half) * t + 2 * self.bulge * t * (1 - t)
        # the heel turns in to the foot
        turned = max(0.0, (y - self.foot + self.heel) / self.heel)
        return side - self.heel * min(turned, 1.0) ** 2

    def outline(self, top: float, wall: float = 0.0, floor: float = 0.0) -> str:
        """The closed outline from the row ``top`` of the neck down, ``wall`` inside the glass and
        ``floor`` above its foot."""
        cx, foot = self.cx, self.foot - floor
        neck, half = self.neck - wall, self.half - wall
        low = (self.low or self.half) - wall
        heel = self.heel
        mid = (self.shoulder + foot) / 2, (half + low) / 2 + self.bulge
        # the neck stands under the lid; the shoulder leaves it level and meets the side upright
        side = [
            ("L", ((neck, self.collar),)),
            ("Q", ((half, self.collar + (self.shoulder - self.collar) * 0.25), (half, self.shoulder))),
            ("Q", ((mid[1], mid[0]), (low, foot - heel))),
            ("Q", ((low, foot), (low - heel, foot + heel * 0.2))),
        ]  # fmt: skip
        ends = [(neck, top), *(points[-1] for _, points in side)]

        def at(point: tuple[float, float], sign: int) -> str:
            return f"{cx + sign * point[0]:.1f},{point[1]:.1f}"

        right = " ".join(kind + " ".join(at(p, 1) for p in points) for kind, points in side)
        left = " ".join(
            kind + " ".join(at(p, -1) for p in (*points[-2::-1], ends[i]))
            for i, (kind, points) in reversed(list(enumerate(side)))
        )
        sag = low * TILT * 0.8
        base = f"Q{cx:g},{foot + heel * 0.2 + sag:.1f} {at(ends[-1], -1)}"
        return f"M{at(ends[0], 1)} {right} {base} {left} Z"


def glass(
    jar: Jar, contents: str, surface: float, wall: float = 6.0, floor: float = 11.0, tint: str = FLINT
) -> list[str]:
    """The jar, holding ``contents`` up to the row ``surface`` of its neck."""
    rx = jar.neck - wall
    return [
        _path(jar.outline(jar.top), tint),
        _path(jar.outline(surface, wall, floor), contents, 1.0, stroke=_shade(contents, 0.35)),
        f'<ellipse cx="{jar.cx:g}" cy="{surface:g}" rx="{rx:g}" ry="{rx * TILT * 0.6:.1f}" fill="{_tint(contents, 0.35)}"/>',
    ]


def glaze(jar: Jar) -> list[str]:
    """The light on the glass, laid over what it holds: its round sides, a gloss down the left
    shoulder, and the thick foot."""
    x = jar.cx - jar.half
    low = (jar.low or jar.half) - jar.heel
    down = jar.shoulder + (jar.foot - jar.shoulder) * 0.72
    foot = jar.foot - 5
    return [
        f'<path d="{jar.outline(jar.top)}" fill="url(#jar-light)"/>',
        _highlight(
            f"M{jar.cx - jar.width(down) + 13:.1f},{down:.1f} L{x + 13:.1f},{jar.shoulder + 8:.1f} "
            f"Q{x + 14:.1f},{jar.collar + 14:.1f} {jar.cx - jar.neck + 8:.1f},{jar.collar + 8:.1f}",
            6, 0.6,
        ),
        _highlight(
            f"M{jar.cx - low:.1f},{foot:.1f} Q{jar.cx:g},{foot + low * TILT:.1f} {jar.cx + low:.1f},{foot:.1f}",
            3, 0.65,
        ),
    ]  # fmt: skip


def spots(
    jar: Jar, top: float, foot: float, step: float, seed: int, margin: float = 0.0
) -> list[tuple[float, float, float]]:
    """``(x, y, turn)`` of the pieces seen in the jar between two rows, about ``step`` apart in
    staggered rows, each ``margin`` or more inside the glass. The same ``seed`` lays the same ones."""
    rng = random.Random(seed)
    out = []
    y, row = top, 0
    while y <= foot:
        reach = jar.width(y) - margin
        x = -reach + (step / 2 if row % 2 else 0.0)
        while x <= reach:
            dx, dy = rng.uniform(-0.22, 0.22) * step, rng.uniform(-0.2, 0.2) * step
            at = max(-reach, min(reach, x + dx))
            out.append((round(jar.cx + at, 1), round(min(max(y + dy, top), foot), 1), rng.uniform(0, 360)))
            x += step
        y, row = y + step * 0.8, row + 1
    return out


def band(cx: float, half: float, y: float, h: float, bow: float | None = None) -> str:
    """The outline of a band round a round body: its two edges sag toward the viewer."""
    ry = half * TILT if bow is None else bow
    return (
        f"M{cx - half:.1f},{y:.1f} Q{cx:g},{y + 2 * ry:.1f} {cx + half:.1f},{y:.1f} L{cx + half:.1f},{y + h:.1f} "
        f"Q{cx:g},{y + h + 2 * ry:.1f} {cx - half:.1f},{y + h:.1f} Z"
    )


def label_round(
    jar: Jar, y: float, h: float, word: str | None, size: float, gap: float = 9.0
) -> list[str]:
    """A paper label round the front of the jar, its word and marks as :func:`kit._panel` sets
    them, shaded as the jar is."""
    half = min(jar.width(y), jar.width(y + h))
    w = half - gap
    rim = (half, round(half * TILT * 1.4, 1))
    sag = rim[1] * (1 - (1 - (w / half) ** 2) ** 0.5)
    return [
        *_panel(jar.cx - w, y, 2 * w, h, word, size, rim=rim),
        f'<path d="{band(jar.cx, w, y, h, sag)}" fill="url(#jar-light)" fill-opacity=".3"/>',
    ]


def lid(
    cx: float, half: float, top: float, h: float, color: str, ribs: int = 0, rolled: bool = True
) -> list[str]:
    """A round lid ``h`` tall whose top disc is centered on ``top``: a metal twist-off with a
    ``rolled`` lower edge, or, with ``ribs``, a screw lid with a grip."""
    ry = half * TILT
    side = (
        f"M{cx - half:g},{top:g} L{cx - half:g},{top + h:g} Q{cx:g},{top + h + 2 * ry:.1f} {cx + half:g},{top + h:g} "
        f"L{cx + half:g},{top:g} Z"
    )
    grip = []
    for k in range(1, ribs):
        # even steps round the lid crowd toward its edges as seen from the front
        t = 2 * k / ribs - 1
        across = t * (1.5 - 0.5 * t * t)
        drop = 2 * ry * (1 - across * across) / 2
        x = cx + half * across
        grip.append(f"M{x:.1f},{top + drop + 7:.1f} L{x:.1f},{top + h + drop - 5:.1f}")
    edge = [
        _line(f"M{cx - half:g},{top + h - 9:g} Q{cx:g},{top + h - 9 + 2 * ry:.1f} {cx + half:g},{top + h - 9:g}", 1.4),
        _highlight(f"M{cx - half + 5:g},{top + h - 4:g} Q{cx:g},{top + h - 4 + 2 * ry:.1f} {cx + half - 5:g},{top + h - 4:g}", 2, 0.5),
    ]  # fmt: skip
    return [
        _path(side, color),
        *([_line(" ".join(grip), 1.2, ' stroke-opacity=".5"', _shade(color, 0.55))] if grip else []),
        f'<path d="{side}" fill="url(#jar-light)"/>',
        *(edge if rolled else []),
        f'<ellipse cx="{cx:g}" cy="{top:g}" rx="{half:g}" ry="{ry:.1f}" fill="{_tint(color, 0.22)}" stroke="{INK}" stroke-width="{LW}"/>',
        f'<ellipse cx="{cx:g}" cy="{top + 0.6:g}" rx="{half * 0.84:.1f}" ry="{ry * 0.76:.1f}" fill="{color}" stroke="{_shade(color, 0.4)}" stroke-width="{LW_DETAIL * 0.6:g}"/>',
        _highlight(f"M{cx - half * 0.62:.1f},{top - ry * 0.2:.1f} Q{cx - half * 0.3:.1f},{top - ry * 0.68:.1f} {cx + half * 0.1:.1f},{top - ry * 0.62:.1f}", 3, 0.7),
    ]  # fmt: skip
