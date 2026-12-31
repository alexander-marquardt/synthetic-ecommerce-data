"""The textured drawings of the trigger sprays and of a dish-soap bottle (gen#1194).

:mod:`textured_looks` says which categories are drawn with them. The sprays share one trigger
head, one collar and one way of lighting a molded bottle; each product has the bottle, the nozzle
and the label it is sold with, so a glass cleaner is not an oven cleaner in another color. The
bottle is the record's fill, the head or cap its accent. Each fills at least half of the product
area at every size sold (``tests/test_sprays_fill_1194.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _panel_word,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _shaded

STEEL = "#c9d0d6"
WATER = "#6db7e0"
FLAME = "#e8662c"

_LIGHTS = (
    # a molded bottle: a soft edge, the band of light left of its middle, its far side in shade
    '<linearGradient id="spray-body" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".24"/>'
    '<stop offset=".12" stop-color="#ffffff" stop-opacity=".3"/>'
    '<stop offset=".3" stop-color="#ffffff" stop-opacity=".08"/>'
    '<stop offset=".62" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".36"/></linearGradient>'
    # its head, lit from above
    '<linearGradient id="spray-head" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".42"/>'
    '<stop offset=".4" stop-color="#ffffff" stop-opacity=".04"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".3"/></linearGradient>'
    # the label, wrapped round the front
    '<linearGradient id="spray-label" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#000000" stop-opacity=".1"/>'
    '<stop offset=".2" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset=".7" stop-color="#000000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".18"/></linearGradient>'
)  # fmt: skip


def _luma(color: str) -> float:
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.3 * r + 0.59 * g + 0.11 * b


def _print(fill: Fill) -> str:
    """The ink a label is printed in: the bottle's color, or its head's where that is too pale."""
    inks = [c for c in (fill.base, fill.accent) if _luma(c) < 190]
    return inks[0] if inks else _shade(fill.base, 0.45)


# --------------------------------------------------------------------------
# The trigger head
# --------------------------------------------------------------------------

_ROUND_HEAD = "M112,70 Q110,34 150,31 L262,30 Q286,30 298,40 L320,43 L320,79 L296,82 Q262,86 248,94 L246,114 L154,114 Q152,100 136,95 Q114,90 112,70 Z"
_SQUARE_HEAD = "M104,82 L112,44 L140,30 L284,30 L300,40 L320,42 L320,80 L298,82 L262,88 L248,98 L246,114 L154,114 L150,98 L118,94 Z"
_LEVER = "M262,84 L292,82 Q300,104 292,128 Q286,148 272,162 Q264,168 258,161 Q255,156 260,148 Q272,126 262,106 Q256,98 250,94 Z"


def _head(color: str, square: bool, foam: bool) -> list[str]:
    """A trigger head seen from the side: the shroud, the lever under it, the nozzle's twist cap
    (with a ``foam`` nozzle's mesh box) and the ribbed collar that screws on the neck."""
    tip = _shade(color, 0.28) if _luma(color) > 70 else _tint(color, 0.3)
    shroud = _SQUARE_HEAD if square else _ROUND_HEAD
    nozzle = "M318,40 L340,37 L340,85 L318,82 Z"
    out = [
        *_shaded(_LEVER, tip, "spray-head", 2),
        _highlight("M284,92 Q289,112 280,134", 3, 0.45),
        *_shaded(shroud, color, "spray-head"),
        *_shaded(nozzle, tip, "spray-head", 2),
        _line("M325,41 L325,81 M332,40 L332,83", 1.2, ' stroke-opacity=".5"'),
    ]
    if foam:
        out += [
            *_shaded("M338,32 L358,32 L358,90 L338,90 Z", STEEL, "spray-head", 2),
            _line(
                "M343,34 L343,88 M348,34 L348,88 M353,34 L353,88 M339,44 L357,44 M339,54 L357,54 M339,64 L357,64 M339,76 L357,76",
                1,
                ' stroke-opacity=".55"',
            ),
        ]
    if square:
        out += [
            _dim("M150,58 L276,58 L268,74 L146,74 Z", 0.18),
            _line("M150,58 L276,58 L268,74 L146,74 Z", 1.2, ' stroke-opacity=".6"'),
            _highlight("M122,48 L142,37 L276,37", 4, 0.5),
        ]
    else:
        out += [
            _line("M134,80 Q190,70 290,70", 1.4, ' stroke-opacity=".5"'),
            _highlight("M124,58 Q128,41 154,39 L262,38", 5, 0.55),
        ]
    collar = "M152,110 L248,110 L252,136 L148,136 Z"
    ribs = " ".join(f"M{x},113 L{x + (x - 200) * 0.04:.1f},134" for x in range(160, 246, 9))
    return [
        *out,
        *_shaded(collar, _shade(color, 0.12), "spray-body", 2),
        _line(ribs, 1.4, ' stroke-opacity=".45"'),
    ]


# --------------------------------------------------------------------------
# The bottle and its label
# --------------------------------------------------------------------------


def _bottle(body: str, paint: str, foot: str = "M94,350 Q200,357 306,350") -> list[str]:
    return [
        _path(body, paint, extra=' class="bottle"'),
        f'<path d="{body}" fill="url(#spray-body)"/>',
        _line(foot, 1.4, ' stroke-opacity=".4"'),
    ]


def _air(d: str, level: str) -> list[str]:
    """A clear bottle above its liquid: the empty shoulder, the dip tube and the liquid's edge."""
    return [
        _lit(d, 0.62),
        _line("M203,136 L206,200", 5, ' stroke-opacity=".3"'),
        _line(level, 2, ' stroke-opacity=".45"'),
        _highlight(level, 1.2, 0.8, ' transform="translate(0 3)"'),
    ]


def _label(d: str, fill: Fill, ground: str | None = None) -> list[str]:
    """The stuck-on label: white, or tinted from the head on a bottle as pale as a label."""
    plain = "#ffffff" if _luma(fill.base) < 235 else _tint(fill.accent, 0.82)
    return _shaded(d, ground or plain, "spray-label", LW_DETAIL)


def _spray(
    paint: str,
    fill: Fill,
    body: str,
    over: list[str],
    square: bool,
    foam: bool,
) -> list[str]:
    """A trigger bottle: its shadow, the bottle, what is on it (``over``), and its head."""
    return [
        f"<defs>{_LIGHTS}</defs>",
        _shadow(200, 358, 138),
        *_bottle(body, paint),
        *over,
        *_head(fill.accent, square, foam),
    ]


def _star(x: float, y: float, r: float, color: str) -> str:
    """A four-pointed gleam."""
    s = r * 0.2
    return _path(
        f"M{x:g},{y - r:g} L{x + s:g},{y - s:g} L{x + r:g},{y:g} L{x + s:g},{y + s:g} L{x:g},{y + r:g} L{x - s:g},{y + s:g} L{x - r:g},{y:g} L{x - s:g},{y - s:g} Z",
        color, 1,
    )  # fmt: skip


def _drop(x: float, y: float, r: float, color: str = WATER) -> str:
    return _path(
        f"M{x:g},{y - r * 1.6:g} Q{x + r:g},{y - r * 0.3:g} {x + r:g},{y + r * 0.2:g} Q{x + r:g},{y + r:g} {x:g},{y + r:g} Q{x - r:g},{y + r:g} {x - r:g},{y + r * 0.2:g} Q{x - r:g},{y - r * 0.3:g} {x:g},{y - r * 1.6:g} Z",
        color, 1.2,
    )  # fmt: skip


# --------------------------------------------------------------------------
# Household sprays
# --------------------------------------------------------------------------


def window(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Glass cleaner: a clear flat flask, the liquid's color in it, a window on the label."""
    body = "M166,132 L166,144 Q164,152 140,157 Q90,168 86,204 L84,344 Q84,360 100,360 L300,360 Q316,360 316,344 L314,204 Q310,168 260,157 Q236,152 234,144 L234,132 Z"
    air = "M166,134 L166,144 Q164,152 140,157 Q94,167 88,196 Q200,204 312,196 Q306,167 260,157 Q236,152 234,144 L234,134 Z"
    ink = _print(fill)
    # a label with no word on it is all window
    size = "" if label else ' transform="translate(-120 -116) scale(1.6)"'
    over = [
        *_air(air, "M88,196 Q200,204 312,196"),
        *_label("M104,218 Q200,224 296,218 L296,336 Q200,342 104,336 Z", fill),
        # the pane, half of it wiped clear
        f"<g{size}>",
        _path("M172,226 L228,226 L228,266 L172,266 Z", _tint(WATER, 0.45), LW_DETAIL),
        _lit("M174,264 Q190,234 226,228 L226,248 Q204,250 196,264 Z", 0.8),
        _line("M200,226 L200,266 M172,246 L228,246", 1.6),
        _star(242, 236, 11, _tint(ink, 0.2)),
        _star(156, 254, 8, _tint(ink, 0.2)),
        "</g>",
        *_panel_word(108, 264, 184, 70, label, 26),
        _highlight("M94,212 L93,334", 5, 0.6),
    ]
    return _spray(paint, fill, body, over, square=False, foam=False)


def shower(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Bathroom cleaner: a bottle cut away under the trigger for the hand, a foaming nozzle, and
    a shower head over tiles on the label."""
    body = "M166,132 L166,144 Q112,148 94,178 Q84,196 84,226 L84,344 Q84,360 100,360 L300,360 Q316,360 316,344 L316,250 Q316,228 304,214 Q296,204 292,190 Q286,164 234,146 L234,132 Z"
    ink = _print(fill)
    face = "M100,214 Q200,220 296,232 L300,338 Q200,344 100,338 Z"
    over = [
        *_label(face, fill),
        _dim("M286,176 Q298,206 314,232 L314,250 Q300,226 280,212 Z", 0.16),
        _line("M102,300 L299,302 M102,320 L299,322 M134,300 L134,340 M168,300 L168,341 M202,300 L202,341 M236,301 L236,341 M270,301 L270,340", 1.2, ' stroke-opacity=".7"', ink),
        _line("M152,292 L152,244 Q152,232 166,232 L196,232 Q208,232 208,244", 6, "", _shade(STEEL, 0.2)),
        *_shaded("M184,258 Q186,242 208,242 Q230,242 232,258 Z", STEEL, "spray-head", LW_DETAIL),
        *[_drop(x, y, 4.5) for x, y in ((188, 272), (208, 270), (228, 272), (196, 290), (218, 290))],
        *_panel_word(104, 298, 192, 40, label, 24),
        _highlight("M94,226 L93,336", 5, 0.55),
        _highlight("M112,182 Q122,162 150,156", 6, 0.5),
    ]  # fmt: skip
    return _spray(paint, fill, body, over, square=False, foam=True)


def oven(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Oven cleaner: a square-shouldered bottle with ribbed sides, and an oven alight on its
    label."""
    body = "M166,132 L166,146 L104,156 Q86,160 86,180 L86,344 L98,360 L302,360 L314,344 L314,180 Q314,160 296,156 L234,146 L234,132 Z"
    ribs = " ".join(f"M88,{y} L104,{y} M296,{y} L312,{y}" for y in range(206, 336, 13))
    dark = "#2b2d33"
    over = [
        _line(ribs, 4, ' stroke-opacity=".22"', "#000000"),
        *_label("M112,192 L288,192 L288,338 L112,338 Z", fill, dark),
        _path("M112,192 L288,192 L288,206 L112,206 Z", FLAME, LW_DETAIL),
        *_shaded("M144,218 L256,218 L256,326 L144,326 Z", STEEL, "spray-head", LW_DETAIL),
        *[f'<circle cx="{x}" cy="230" r="5" fill="{dark}" stroke="{INK}" stroke-width="1"/>' for x in (160, 178, 222, 240)],
        _path("M154,246 L246,246 L246,316 L154,316 Z", "#46231a", LW_DETAIL),
        _path("M200,252 Q226,276 220,296 Q216,314 200,314 Q184,314 180,296 Q178,284 188,276 Q190,284 196,284 Q194,268 200,252 Z", FLAME, 1),
        _path("M201,280 Q212,294 209,304 Q206,312 200,312 Q193,312 191,304 Q190,294 201,280 Z", "#f7c948", 1),
        _highlight("M160,308 L160,254 L186,254", 3, 0.5),
        *_panel_word(116, 316, 168, 22, label, 16),
        _highlight("M98,176 Q100,167 112,165 L160,157", 5, 0.6),
    ]  # fmt: skip
    return _spray(paint, fill, body, over, square=True, foam=True)


def tap(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Limescale remover: a bottle pinched at its middle, and a dripping tap on the label."""
    body = "M166,132 L166,144 Q92,152 86,194 Q84,214 92,228 Q84,246 84,270 L84,342 Q84,360 102,360 L298,360 Q316,360 316,342 L316,270 Q316,246 308,228 Q316,214 314,194 Q308,152 234,144 L234,132 Z"
    ink = _print(fill)
    over = [
        _dim("M92,228 Q200,240 308,228 Q200,218 92,228 Z", 0.18),
        *_label("M102,212 Q200,200 298,212 L298,338 Q200,346 102,338 Z", fill),
        _path("M102,316 Q200,324 298,316 L298,338 Q200,346 102,338 Z", ink, LW_DETAIL),
        *_shaded("M130,254 L176,254 L176,240 L160,240 L160,230 L212,230 L212,240 L196,240 L196,254 L216,254 Q250,254 250,284 L250,290 L226,290 L226,284 Q226,278 216,278 L130,278 Z", STEEL, "spray-head", 2),
        _highlight("M136,260 L214,260 Q238,261 243,276", 3, 0.7),
        _drop(238, 306, 6.5),
        _star(276, 238, 12, _tint(WATER, 0.2)),
        _star(120, 296, 9, _tint(WATER, 0.2)),
        *_panel_word(106, 314, 188, 24, label, 16),
        _highlight("M100,200 Q104,172 146,162", 6, 0.6),
    ]  # fmt: skip
    return _spray(paint, fill, body, over, square=False, foam=False)


def wipe(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Surface cleaner: a clear, round-shouldered bottle, and a worktop wiped to a shine."""
    body = "M166,132 Q166,150 138,162 Q88,184 84,252 L84,340 Q84,360 104,360 L296,360 Q316,360 316,340 L316,252 Q312,184 262,162 Q234,150 234,132 Z"
    air = "M167,134 Q166,150 138,162 Q110,174 97,200 Q200,208 303,200 Q290,174 262,162 Q234,150 233,134 Z"
    ink = _print(fill)
    over = [
        *_air(air, "M97,200 Q200,208 303,200"),
        *_label("M200,212 Q302,212 302,280 Q302,344 200,344 Q98,344 98,280 Q98,212 200,212 Z", fill),
        _line("M200,220 Q292,220 292,280 Q292,336 200,336 Q108,336 108,280 Q108,220 200,220 Z", 4, "", _tint(ink, 0.15)),
        *_shaded("M138,304 L262,304 L274,320 L126,320 Z", STEEL, "spray-head", LW_DETAIL),
        _line("M146,300 Q170,288 200,299 Q230,309 254,297", 5, ' stroke-opacity=".85"', _tint(WATER, 0.2)),
        _star(172, 236, 9, _tint(ink, 0.25)),
        _star(222, 235, 12, _tint(ink, 0.25)),
        *_panel_word(118, 256, 164, 42, label, 36),
        _highlight("M93,256 Q96,226 106,210", 5, 0.6),
    ]  # fmt: skip
    return _spray(paint, fill, body, over, square=False, foam=False)


def bloom(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Air freshener: a waisted room-spray bottle, and a blossom in a drift of scent."""
    body = "M166,132 L166,143 Q92,148 86,200 Q86,228 98,250 Q82,286 86,336 Q90,360 112,360 L288,360 Q310,360 314,336 Q318,286 302,250 Q314,228 314,200 Q308,148 234,143 L234,132 Z"
    ink = _print(fill)
    petals = "".join(
        f'<g transform="rotate({a} 200 268)">{_path("M200,264 Q180,246 188,226 Q194,216 200,222 Q206,216 212,226 Q220,246 200,264 Z", _tint(ink, 0.45), LW_DETAIL)}</g>'
        for a in range(0, 360, 72)
    )
    over = [
        *_label("M200,186 Q298,186 290,250 Q302,344 200,344 Q98,344 110,250 Q102,186 200,186 Z", fill),
        _line("M126,216 Q146,200 166,214 Q184,226 202,210 M212,206 Q236,192 262,212 M124,318 Q150,304 172,320 Q192,332 212,320 Q236,306 270,320", 4, ' stroke-opacity=".7"', _tint(ink, 0.5)),
        _path("M206,296 Q236,286 262,298 Q240,316 210,306 Z M194,296 Q164,286 138,298 Q160,316 190,306 Z", _tint("#4f7a3a", 0.15), LW_DETAIL),
        petals,
        f'<circle cx="200" cy="268" r="10" fill="{fill.third}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        *_panel_word(124, 318, 152, 24, label, 16),
        _highlight("M98,206 Q102,170 146,160", 6, 0.6),
        _highlight("M98,322 Q94,292 104,268", 5, 0.5),
    ]  # fmt: skip
    return _spray(paint, fill, body, over, square=False, foam=False)


# --------------------------------------------------------------------------
# Car care sprays
# --------------------------------------------------------------------------


def _car(x: float, y: float, k: float, color: str) -> list[str]:
    """A small car from the side, its nose to the right, ``k`` times 120 wide."""
    shell = "M4,34 Q6,24 20,22 L34,6 Q38,2 46,2 L74,2 Q80,2 85,7 L98,20 L112,24 Q118,26 118,36 L116,42 L4,42 Z"
    return [
        f'<g transform="translate({x:g} {y:g}) scale({k:g})">',
        *_shaded(shell, color, "spray-head", 2),
        _path("M40,20 L48,8 L60,8 L60,20 Z M65,8 L73,8 L86,20 L65,20 Z", _tint(WATER, 0.55), 1.2),
        _line("M62,8 L62,40", 1, ' stroke-opacity=".6"'),
        *[f'<circle cx="{cx}" cy="42" r="10" fill="#26292e" stroke="{INK}" stroke-width="1.4"/><circle cx="{cx}" cy="42" r="4.6" fill="{STEEL}"/>' for cx in (28, 94)],
        _highlight("M10,30 L108,30", 2, 0.6),
        "</g>",
    ]  # fmt: skip


def cockpit(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Car interior cleaner: a round detailing bottle with a stepped shoulder, and a steering
    wheel on its dark label."""
    body = "M166,132 L166,143 Q96,146 90,180 L90,194 L84,200 L84,342 Q84,360 102,360 L298,360 Q316,360 316,342 L316,200 L310,194 L310,180 Q304,146 234,143 L234,132 Z"
    ink, dark = _print(fill), "#23272d"
    over = [
        _line("M90,194 Q200,204 310,194", 2, ' stroke-opacity=".55"'),
        _highlight("M94,199 Q200,209 306,199", 2, 0.4),
        *_label("M86,214 Q200,224 314,214 L314,338 Q200,348 86,338 Z", fill, dark),
        _path("M86,214 Q200,224 314,214 L314,224 Q200,234 86,224 Z M86,328 Q200,338 314,328 L314,338 Q200,348 86,338 Z", _tint(ink, 0.25), 1),
        f'<circle cx="200" cy="280" r="40" fill="none" stroke="{STEEL}" stroke-width="11"/>',
        f'<circle cx="200" cy="280" r="45.5" fill="none" stroke="{INK}" stroke-width="1.4"/>',
        *_shaded("M163,274 Q200,262 237,274 L236,286 L214,290 L207,318 L193,318 L186,290 L164,286 Z", STEEL, "spray-head", LW_DETAIL),
        f'<circle cx="200" cy="280" r="8" fill="{_tint(ink, 0.25)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _highlight("M167,262 Q178,243 200,241", 3, 0.8),
        _star(272, 258, 13, "#ffffff"),
        _star(130, 302, 10, "#ffffff"),
        *_panel_word(100, 322, 200, 20, label, 16),
        _highlight("M102,184 Q106,164 146,158", 6, 0.55),
    ]  # fmt: skip
    return _spray(paint, fill, body, over, square=True, foam=False)


def suds(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Waterless car shampoo: a big flask with a molded grip down its side, and a car under
    beads of water."""
    body = "M166,132 L166,144 L116,150 Q74,154 72,190 L72,342 Q72,360 90,360 L304,360 Q322,360 322,342 L322,206 Q322,172 290,160 L234,146 L234,132 Z"
    grip = "M92,196 Q92,180 104,180 Q116,180 116,196 L116,322 Q116,336 104,336 Q92,336 92,322 Z"
    ink = _print(fill)
    over = [
        *_shaded(grip, _shade(fill.base, 0.35), "spray-head", 2),
        _highlight("M114,200 L114,322", 2.4, 0.55),
        _line("M95,214 L113,214 M95,236 L113,236 M95,258 L113,258 M95,280 L113,280 M95,302 L113,302", 2, ' stroke-opacity=".5"'),
        *_label("M130,186 L308,186 L308,338 L130,338 Z", fill),
        _path("M130,318 Q160,306 190,318 Q220,330 250,318 Q280,306 308,318 L308,338 L130,338 Z", _tint(WATER, 0.1), LW_DETAIL),
        *_car(150, 252, 1.16, ink),
        *[_drop(x, y, r) for x, y, r in ((160, 226, 6), (186, 212, 7), (214, 224, 6), (242, 210, 8), (268, 226, 6), (286, 206, 5), (146, 206, 5))],
        *_panel_word(134, 318, 170, 20, label, 16),
        _highlight("M84,196 Q88,170 124,164", 6, 0.55),
    ]  # fmt: skip
    return _spray(paint, fill, body, over, square=True, foam=False)


def gleam(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Spray car wax or sealant: a glossy bottle broad at the shoulder and narrower at the foot,
    and a polished car on a metallic label."""
    body = "M166,132 L166,142 Q84,146 80,192 Q82,276 96,344 Q100,360 116,360 L284,360 Q300,360 304,344 Q318,276 320,192 Q316,146 234,142 L234,132 Z"
    ink = _print(fill)
    over = [
        *_label("M98,204 Q200,216 302,204 Q300,272 288,330 Q200,340 112,330 Q100,272 98,204 Z", fill, STEEL),
        _lit("M150,212 L196,213 L160,334 L128,331 Z M214,213 L226,213 L190,335 L178,335 Z", 0.5),
        _path("M98,204 Q200,216 302,204 L301,220 Q200,232 99,220 Z", "#2b2f36", LW_DETAIL),
        _dim("M126,304 Q200,314 274,304 Q200,296 126,304 Z", 0.3),
        *_car(131, 246, 1.15, ink),
        _star(166, 246, 13, "#ffffff"),
        _star(252, 252, 17, "#ffffff"),
        *_panel_word(118, 310, 164, 22, label, 16),
        _highlight("M94,198 Q98,166 142,158", 8, 0.7),
        _highlight("M93,226 Q96,280 106,330", 4, 0.6),
    ]  # fmt: skip
    return _spray(paint, fill, body, over, square=False, foam=False)


# --------------------------------------------------------------------------
# Dish soap
# --------------------------------------------------------------------------


def dishes(paint: str, fill: Fill, label: str | None) -> list[str]:
    """Dish soap: a clear squeeze bottle pinched for the hand, a flip cap in the accent, and a
    clean plate in suds on the label."""
    body = "M160,92 Q104,98 92,140 Q84,176 100,204 Q82,236 82,286 L86,342 Q88,360 106,360 L294,360 Q312,360 314,342 L318,286 Q318,236 300,204 Q316,176 308,140 Q296,98 240,92 Z"
    air = "M160,94 Q110,99 96,130 Q200,138 304,130 Q290,99 240,94 Z"
    ink = _print(fill)
    cap = "M152,94 L156,62 Q158,54 168,54 L232,54 Q242,54 244,62 L248,94 Z"
    flip = "M172,54 L178,32 Q180,28 186,28 L214,28 Q220,28 222,32 L228,54 Z"
    ribs = " ".join(f"M{x},70 L{x + (x - 200) * 0.05:.1f},92" for x in range(162, 242, 8))
    return [
        f"<defs>{_LIGHTS}</defs>",
        _shadow(200, 358, 138),
        *_bottle(body, paint),
        _lit(air, 0.62),
        _line("M96,130 Q200,138 304,130", 2, ' stroke-opacity=".45"'),
        *[f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" fill-opacity=".45" stroke="#ffffff" stroke-width="1"/>' for x, y, r in ((128, 156, 5), (140, 172, 3), (270, 152, 4), (284, 170, 6), (262, 176, 3))],
        *_label("M200,178 Q296,184 300,258 Q302,334 200,342 Q98,334 100,258 Q104,184 200,178 Z", fill),
        f'<ellipse cx="200" cy="222" rx="42" ry="32" fill="#ffffff" stroke="{INK}" stroke-width="2"/>',
        '<ellipse cx="200" cy="222" rx="42" ry="32" fill="url(#spray-body)"/>',
        f'<ellipse cx="200" cy="222" rx="27" ry="20" fill="none" stroke="{ink}" stroke-width="3"/>',
        *[f'<circle cx="{x}" cy="{y}" r="{r}" fill="{_tint(WATER, 0.65)}" stroke="{INK}" stroke-width="1.2"/>' for x, y, r in ((152, 244, 11), (168, 252, 9), (246, 246, 11), (231, 253, 8), (258, 230, 7), (143, 226, 6))],
        _star(236, 198, 13, _tint(ink, 0.3)),
        *_panel_word(118, 258, 164, 66, label, 32),
        _highlight("M94,330 L91,286 Q92,246 106,218", 6, 0.6),
        _highlight("M104,150 Q110,116 146,106", 6, 0.6),
        *_shaded(cap, fill.accent, "spray-body"),
        _line(ribs, 1.4, ' stroke-opacity=".35"'),
        *_shaded(flip, _shade(fill.accent, 0.12), "spray-body", 2),
        _line("M155,67 L245,67", 1.6),
        _highlight("M166,62 L226,62", 3, 0.5),
    ]  # fmt: skip


#: look -> its drawing, called as a shape's own is.
DRAWINGS: dict[str, Callable[..., list[str]]] = {
    "window": window,
    "shower": shower,
    "oven": oven,
    "tap": tap,
    "wipe": wipe,
    "bloom": bloom,
    "cockpit": cockpit,
    "suds": suds,
    "gleam": gleam,
    "dishes": dishes,
}
