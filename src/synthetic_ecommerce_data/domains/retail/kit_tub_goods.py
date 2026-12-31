"""The tubs and pots of the cleaning and car care shelves (gen#1195).

:mod:`tub_looks` says which product is drawn with which: laundry pods heaped in a tub with its lid
up, a paste car wax with its lid stood behind it, and a gel air freshener under its slotted cover.
Each fills at least half of the product area at every size sold
(``tests/test_tubs_fill_1195.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_tub_parts as tub
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)

WAX = "#f3dfa0"
#: Where the pods lie in the open tub, the back row first: (x, y, turn).
HEAP = (
    (116, 158, -14), (170, 146, 8), (228, 147, -6), (284, 158, 16),
    (92, 184, 12), (146, 178, -10), (202, 174, 6), (256, 178, -14), (308, 185, 10),
)  # fmt: skip


def _pod(x: float, y: float, turn: float, colors: tuple[str, ...]) -> str:
    """One film pouch of liquid: a frosted rim, and a chamber for each of ``colors``."""
    film = "M-33,-16 Q-34,-27 -22,-26 Q0,-31 22,-26 Q34,-27 33,-16 Q38,0 33,16 Q34,27 22,26 Q0,31 -22,26 Q-34,27 -33,16 Q-38,0 -33,-16 Z"
    pillow = "M-24,-14 Q-24,-20 -16,-20 Q0,-24 16,-20 Q24,-20 24,-14 Q29,0 24,14 Q24,20 16,20 Q0,24 -16,20 Q-24,20 -24,14 Q-29,0 -24,-14 Z"
    parts = [_path(film, "#eef4fa", 1.6, ' class="pod"'), _path(pillow, colors[0], 1.2)]
    if len(colors) > 1:
        parts.append(_path("M-25,6 Q-27,-18 -4,-21 Q4,-10 -4,0 Q-14,10 -25,6 Z", colors[1], 1))
    if len(colors) > 2:
        parts.append(_path("M25,-4 Q28,18 6,21 Q-6,14 4,2 Q14,-8 25,-4 Z", colors[2], 1))
    parts += [tub.over(pillow, "tub-ball"), _highlight("M-17,-12 Q-8,-17 6,-16", 3.6, 0.9)]
    return tub.moved(parts, x, y, 1, turn=turn)


def _lavender(x: float, y: float) -> str:
    """Three sprigs of lavender."""
    out: list[str] = []
    for lean in (-20, 0, 20):
        buds = [
            f'<ellipse cx="{side * 4}" cy="{-10 - 8 * k}" rx="4.6" ry="5.4" fill="{"#7b58a8" if k % 2 else "#9473bf"}" stroke="{INK}" stroke-width=".8"/>'
            for k in range(5)
            for side in (-1, 1)
        ]
        out.append(f'<g class="lavender" transform="rotate({lean} 0 30)">{_line("M0,30 L0,-46", 2.4, stroke="#4f8045")}{"".join(buds)}</g>')
    return tub.moved(out, x, y, 0.86)


def _wave(x: float, y: float) -> str:
    """A breaking wave under a gust of wind."""
    crest = "M-38,24 Q-36,-14 -2,-22 Q22,-26 32,-8 Q18,-16 8,-6 Q0,6 14,14 Q28,18 40,10 L40,24 Z"
    return tub.moved(
        [
            *tub.lit(crest, "#4fa3cf", "tub-flat", 1.6, ' class="wave"'),
            _highlight("M-28,16 Q-24,-8 0,-15 M-14,18 Q-12,2 0,-4", 2.6, 0.9),
            _line("M-34,-28 Q-20,-38 -6,-30 Q6,-24 18,-32", 2.4, stroke="#7fb6d2"),
        ],
        x, y, 1,
    )  # fmt: skip


def _drum(x: float, y: float) -> str:
    """A washing machine's round door, water and bubbles in it."""
    return tub.moved(
        [
            *tub.lit(tub.oval(0, 0, 34, 34), "#d8dde2", "tub-lid", 1.8, ' class="drum"'),
            _path(tub.oval(0, 0, 24, 24), "#dff0fa", 1.4),
            *tub.lit("M-24,2 Q-12,-8 0,2 Q12,12 24,0 Q24,24 0,24 Q-24,24 -24,2 Z", "#5aa9dc", "tub-flat", 1.2),
            *(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff" fill-opacity=".85" stroke="{INK}" stroke-width=".7"/>' for cx, cy, r in ((-8, -10, 4), (4, -13, 3), (9, -5, 2.4))),
        ],
        x, y, 1,
    )  # fmt: skip


def _laundry_tub(paint: str, base: str, trim: str, colors: tuple[str, ...], title: str, scent: str, size: str) -> list[str]:
    """A plastic tub with its lid up, the pods heaped to its rim, its label on the front."""
    shell = "M66,146 L84,46 Q87,30 104,30 L296,30 Q313,30 316,46 L334,146 Z"
    lining = "M84,140 L99,58 Q101,48 112,48 L288,48 Q299,48 301,58 L316,140 Z"
    mouth = "M44,196 Q42,140 78,138 L322,138 Q358,140 356,196 Q356,212 340,212 L60,212 Q44,212 44,196 Z"
    inside = "M58,192 Q58,150 86,149 L314,149 Q342,150 342,192 Q342,202 330,202 L70,202 Q58,202 58,192 Z"
    body = "M46,204 L354,204 L338,330 Q335,352 312,352 L88,352 Q65,352 62,330 Z"
    lip = "M38,194 Q38,190 44,190 Q58,206 78,206 L322,206 Q342,206 356,190 Q362,190 362,194 L360,212 Q358,222 346,222 L54,222 Q42,222 40,212 Z"
    motif = {"Lavender": _lavender, "Ocean Breeze": _wave}.get(scent, _drum)
    words = title.split()
    rows = {(1, True): (266,), (2, True): (252, 276), (1, False): (282,), (2, False): (267, 300)}
    named = [(word, y, 144, 34, INK) for word, y in zip(words, rows[len(words), bool(scent)], strict=True)]
    return [
        *tub.stage(352, 146),
        *tub.lit(shell, paint, "tub-flat", extra=' class="lid"'),
        *tub.lit(lining, _tint(base, 0.4), "tub-fall", 1.6),
        *tub.lit(mouth, _shade(base, 0.12), "tub-flat"),
        _path(inside, _shade(base, 0.5), 1.6),
        *(_pod(x, y, turn, colors) for x, y, turn in HEAP),
        *tub.lit(body, paint, extra=' class="pot"'),
        tub.shade("M46,216 L354,216 L352,232 L48,232 Z", 0.18),
        *tub.lit(lip, _tint(base, 0.15), extra=' class="lip"'),
        *tub.lit(tub.box(176, 208, 48, 24, 6), _tint(base, 0.4), "tub-flat", 1.8, ' class="lock"'),
        _path(tub.box(80, 238, 240, 100, 12), tub.PAPER, 1.8, ' class="label"'),
        _path("M80,326 L320,326 Q320,338 308,338 L92,338 Q80,338 80,326 Z", trim, 1),
        motif(122, 284),
        *tub.panel_text([*named, (scent, 296, 144, 20, _shade(base, 0.4)), (size, 315, 144, 14, tub.GREY_TEXT)], 238),
        _highlight("M106,40 L236,40", 4, 0.8),
        _highlight("M62,236 L74,330", 6, 0.6),
    ]  # fmt: skip


def pods(paint: str, fill: Fill, label: str | None, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A tub of single dose pods, in two tones of the record's color."""
    colors = (_tint(fill.base, 0.3), _shade(fill.base, 0.28))
    return _laundry_tub(paint, fill.base, trim, colors, label or "Laundry Pods", flavor, pack_size)


def capsules(paint: str, fill: Fill, label: str | None, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A tub of three-chamber capsules."""
    colors = (_tint(fill.base, 0.55), fill.base, "#3fb8a8")
    return _laundry_tub(paint, fill.base, trim, colors, label or "Laundry Capsules", flavor, pack_size)


def _car(color: str) -> list[str]:
    """A car from the side with a gleam on it, about the origin, 150 units across."""
    shell = (
        "M-74,16 Q-76,-2 -60,-6 L-38,-10 Q-22,-32 4,-33 Q30,-33 44,-11 Q70,-8 74,4 L75,16 Q75,20 70,20 "
        "L58,20 A14,14 0 0 0 30,20 L-32,20 A14,14 0 0 0 -60,20 L-70,20 Q-74,20 -74,16 Z"
    )
    glass = "M-29,-11 Q-17,-26 0,-27 L0,-11 Z M6,-27 Q24,-26 34,-11 L6,-11 Z"
    star = "M52,-40 L55,-31 L64,-28 L55,-25 L52,-16 L49,-25 L40,-28 L49,-31 Z"
    return [
        _path(shell, color, 1.6, ' class="car"'),
        _path(glass, "#8fa6b8", 1.2),
        *(_path(tub.oval(x, 21, 11, 11), "#30343a", 1.4) for x in (-46, 44)),
        *(_path(tub.oval(x, 21, 5, 5), "#d5d9dd", 0.8) for x in (-46, 44)),
        _highlight("M-60,1 Q-10,-7 62,0", 2.6, 0.9),
        _path(star, "#ffffff", 1),
    ]


def wax_pot(paint: str, fill: Fill, label: str | None, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A low round pot of paste wax, its printed lid stood behind it."""
    rim, foot = (164.0, 58.0, 252.0), (156.0, 54.0, 304.0)
    ink = tub.on(fill.base)
    swirls = "M92,248 Q124,212 204,214 Q292,218 300,250 Q296,280 208,284 Q132,284 126,256 Q136,232 204,233 Q262,236 264,254 Q256,268 206,268"
    return [
        *tub.stage(350, 158),
        *tub.lit(tub.oval(206, 140, 114, 114), _shade(fill.base, 0.25), "tub-flat"),
        *tub.lit(tub.oval(200, 140, 114, 114), paint, "tub-lid", extra=' class="lid"'),
        _line(tub.oval(200, 140, 103, 103), 2.4, ' stroke-opacity=".7"', ink),
        *tub.panel_text([(label or "Car Wax", 76, 150, 34, ink), (flavor, 104, 160, 19, ink)], 200),
        tub.moved(_car(_tint(fill.base, 0.55)), 200, 160, 1.05),
        _highlight("M98,120 Q110,66 158,44", 5, 0.8),
        *tub.lit(tub.side(200, rim, foot), paint, extra=' class="pot"'),
        _line(" ".join(tub.arc(200, tub.across(rim, foot, y)) for y in (262, 268)), 1.6, ' stroke-opacity=".5"'),
        *tub.lit(tub.oval(200, 252, 164, 58), _tint(fill.base, 0.3), "tub-lid"),
        _path(tub.oval(200, 254, 150, 50), _shade(WAX, 0.35), 1.6),
        *tub.lit(tub.oval(200, 257, 147, 46), WAX, "tub-lid", 1.4, ' class="wax"'),
        _line(swirls, 4, ' stroke-opacity=".6"', _shade(WAX, 0.24)),
        _highlight("M90,244 Q122,208 200,210", 3.4, 0.9),
        *tub.panel_text([(pack_size, 335, 90, 22, ink)], 200),
        _highlight("M54,280 L60,316", 6, 0.6),
    ]


def gel_pot(paint: str, fill: Fill, label: str | None, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A pot of scented gel under a slotted cover, the gel showing through the slots."""
    gel = "#f0c978"
    rim, foot = (146.0, 34.0, 214.0), (128.0, 30.0, 318.0)
    dome = "M58,196 Q62,64 142,40 Q200,26 258,40 Q338,64 342,196 A142,33 0 0 1 58,196 Z"
    slots: list[str] = []
    for x, lean, half in ((92, 20, 8), (126, 12, 10), (163, 5, 11), (200, 0, 11.5), (237, -5, 11), (274, -12, 10), (308, -20, 8)):
        sag = 206 + 20 * (1 - ((x - 200) / 142) ** 2) ** 0.5
        top = 82 + abs(x - 200) * 0.32
        d = f"M{x - half + lean:g},{top + 8:.1f} Q{x + lean:g},{top - 8:.1f} {x + half + lean:g},{top + 8:.1f} L{x + half:g},{sag - 34:.1f} Q{x:g},{sag - 20:.1f} {x - half:g},{sag - 34:.1f} Z"
        slots += [
            _path(d, "#6b4a1e", 1.8, ' class="slot"'),
            _path(f"M{x - half + 1.5 + lean * 0.76:.1f},{top + 26:.1f} L{x + half - 1.5 + lean * 0.76:.1f},{top + 26:.1f} L{x + half - 1.5:g},{sag - 34:.1f} Q{x:g},{sag - 22:.1f} {x - half + 1.5:g},{sag - 34:.1f} Z", gel, 0.6, ' class="gel"'),
            _highlight(f"M{x - half + 4 + lean * 0.7:.1f},{top + 34:.1f} L{x - half + 4:g},{sag - 38:.1f}", 2.2, 0.8),
        ]
    return [
        *tub.stage(348, 136),
        *tub.lit(tub.side(200, rim, foot), paint, extra=' class="pot"'),
        *tub.lit(tub.side(200, tub.across(rim, foot, 304), foot), trim, width=1.4),
        *tub.panel_text([(label or "Gel", 266, 120, 36, INK), (flavor, 294, 130, 22, _shade(fill.base, 0.6)), ("Air Freshener", 317, 124, 16, tub.GREY_TEXT)], 170),
        tub.moved(tub.vanilla(), 276, 286, 0.95),
        *tub.lit(dome, _tint(fill.base, 0.35), extra=' class="lid"'),
        *slots,
        *tub.lit(tub.oval(200, 48, 44, 13), _tint(fill.base, 0.55), "tub-lid", 2),
        *tub.lit(tub.side(200, (150, 35, 196), (150, 35, 214)), paint, extra=' class="rim"'),
        _highlight("M76,170 Q82,96 124,64", 5, 0.8),
        _highlight("M68,244 L78,300", 6, 0.7),
    ]  # fmt: skip


DRAWINGS = {
    "capsule tub": capsules,
    "gel pot": gel_pot,
    "pod tub": pods,
    "wax pot": wax_pot,
}
