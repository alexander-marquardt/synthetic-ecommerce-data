"""The watch, the wireless charger and the trophy cup of :mod:`kit_more`, drawn as the real thing
(gen#1192): polished metal in the record's color, lit from the upper left.

- A watch is seen from the front as a shop photographs it, its strap curving away above and below
  the case: a slim one on a fine mesh, a bracelet of links round a sunray dial, or a diver's with a
  turning bezel and its water resistance on the dial.
- A charging pad lies flat: a broad rim in the record's metal round a soft charging surface.
- A trophy is a broad two-handled cup, engraved, on a wooden plinth with a plate.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import wood_finish
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mirror,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded
from synthetic_ecommerce_data.domains.retail.kit_textured_gifts import _round
from synthetic_ecommerce_data.domains.retail.kit_textured_swimwear import _ribbon

STRAPS = ("mesh", "link")
DIALS = ("slim", "sunray", "diver")
_CX, _CY = 197.0, 195.0


def metal(gid: str) -> str:
    """The gradient ``gid`` of a polished round edge: bands of light and shade across the metal."""
    stops = ((0, "#ffffff", 0.7), (0.22, "#ffffff", 0.1), (0.4, "#000000", 0.22), (0.58, "#ffffff", 0.45), (0.78, "#000000", 0.1), (1, "#000000", 0.42))
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">' + "".join(
        f'<stop offset="{at}" stop-color="{color}" stop-opacity="{alpha}"/>' for at, color, alpha in stops
    ) + "</linearGradient>"  # fmt: skip


def _disc(r: float, paint: str, width: float = 0, cx: float = _CX, cy: float = _CY, cls: str = "") -> str:
    edge = f' stroke="{INK}" stroke-width="{width:g}"' if width else ""
    return f'<circle{cls} cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{paint}"{edge}/>'


def _hand(angle: float, length: float, wide: float, color: str) -> list[str]:
    """A hand of the watch, with the shadow it throws on the dial."""
    a = math.radians(angle)
    ux, uy, px, py = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
    pts = [(-14, -wide / 2), (length * 0.8, -wide / 2), (length, 0), (length * 0.8, wide / 2), (-14, wide / 2)]
    at = lambda dx, dy: "M" + " L".join(f"{_CX + u * ux + v * px + dx:.1f},{_CY + u * uy + v * py + dy:.1f}" for u, v in pts) + " Z"  # noqa: E731
    return [_dim(at(3, 4), 0.22), _path(at(0, 0), color, 1.2)]


def _strap(strap: str, paint: str, fill: Fill, flip: bool) -> list[str]:
    """One half of the strap, curving away from the case: a woven mesh, or brushed links between
    polished ones."""
    turn = _upside if flip else (lambda d: d)
    body = "M134,112 Q136,62 142,40 Q146,29 160,29 L234,29 Q248,29 252,40 Q258,62 260,112 Z"
    out = [*_shaded(turn(body), paint, "watch-strap", 2.8)]
    if strap == "mesh":
        rows = []
        for i, y in enumerate(range(36, 110, 5)):
            x0, x1 = 145 - (y - 36) * 0.13, 249 + (y - 36) * 0.13
            n = 13
            step = (x1 - x0) / n
            shift = step / 2 if i % 2 else 0
            rows += [f"M{x0 + k * step + shift:.1f},{y} l{step * 0.45:.1f},4" for k in range(n)]
            rows += [f"M{x0 + k * step + shift + step * 0.5:.1f},{y + 4} l{step * 0.4:.1f},-4" for k in range(n - 1)]
        d = " ".join(rows)
        out += [_line(turn(d), 1.5, ' class="mesh" stroke-opacity=".5"', _shade(fill.base, 0.6))]
        out += [_highlight(turn("M150,44 Q143,70 141,104"), 4, 0.5)]
    else:
        for y0, y1 in ((36, 54), (54, 74), (74, 96), (96, 118)):
            lean = (y1 - 36) * 0.13
            a, b, c, e = 145 - lean, 176 - lean * 0.3, 218 + lean * 0.3, 249 + lean
            out += [
                _path(turn(f"M{a:.1f},{y0} L{b:.1f},{y0} L{b:.1f},{y1} L{a:.1f},{y1} Z"), _shade(fill.base, 0.08), 1.8, ' class="link"'),
                _path(turn(f"M{c:.1f},{y0} L{e:.1f},{y0} L{e:.1f},{y1} L{c:.1f},{y1} Z"), _shade(fill.base, 0.08), 1.8, ' class="link"'),
                _path(turn(f"M{b:.1f},{y0 - 4} L{c:.1f},{y0 - 4} L{c:.1f},{y1 - 4} L{b:.1f},{y1 - 4} Z"), _tint(fill.base, 0.25), 1.8, ' class="link"'),
                _highlight(turn(f"M{a + 5:.1f},{y0 + 5} L{b - 4:.1f},{y0 + 5} M{b + 5:.1f},{y0 + 1} L{c - 5:.1f},{y0 + 1} M{c + 4:.1f},{y0 + 5} L{e - 5:.1f},{y0 + 5}"), 2.4, 0.7),
                _dim(turn(f"M{a:.1f},{y1 - 5} L{e:.1f},{y1 - 5} L{e:.1f},{y1} L{a:.1f},{y1} Z"), 0.16),
            ]  # fmt: skip
    # the strap turns away from the eye at its end
    out.append(_dim(turn("M142,40 Q146,29 160,29 L234,29 Q248,29 252,40 L254,52 L140,52 Z"), 0.24))
    return out


def _upside(d: str) -> str:
    """A path of absolute commands (and lines ``l``) turned over about the watch's middle."""
    out = []
    for word in d.split():
        cmd = word[0] if word[0].isalpha() else ""
        if word == "Z":
            out.append(word)
            continue
        x, y = word[len(cmd) :].split(",")
        out.append(f"{cmd}{x},{-float(y) if cmd == 'l' else 2 * _CY - float(y):g}")
    return " ".join(out)


def _dial(dial: str, r: float, fill: Fill) -> list[str]:
    """The dial under its glass: what is printed on it, its markers and its three hands."""
    dark = dial == "diver"
    face = "#1f2a38" if dark else "#fbf8f2" if dial == "slim" else "#f1e7cf" if fill.base == "#d4af37" else "#e6eaee"
    mark = "#eef2f5" if dark else _shade(fill.base, 0.45)
    out = [_disc(r, face, 2, cls=' class="dial"')]
    if dial == "sunray":
        rays = []
        for k in range(36):
            a0, a1 = math.radians(k * 10), math.radians(k * 10 + 5)
            rays.append(f"M{_CX:g},{_CY:g} L{_CX + (r - 2) * math.sin(a0):.1f},{_CY - (r - 2) * math.cos(a0):.1f} L{_CX + (r - 2) * math.sin(a1):.1f},{_CY - (r - 2) * math.cos(a1):.1f} Z")
        out.append(f'<path class="sunray" d="{" ".join(rays)}" fill="{_shade(fill.base, 0.1)}" fill-opacity=".3"/>')
    out.append(f'<circle cx="{_CX:g}" cy="{_CY:g}" r="{r - 1:g}" fill="url(#watch-light)"/>')
    minutes = []
    for k in range(60):
        a = math.radians(k * 6)
        r0 = r - (9 if k % 5 == 0 else 6)
        minutes.append(f"M{_CX + r0 * math.sin(a):.1f},{_CY - r0 * math.cos(a):.1f} L{_CX + (r - 3) * math.sin(a):.1f},{_CY - (r - 3) * math.cos(a):.1f}")
    out.append(_line(" ".join(minutes), 1.1, "", mark))
    for k in range(12):
        a = math.radians(k * 30)
        if dark:
            out.append(_disc(6.5 if k % 3 else 8.5, "#dff3e6", 1.2, _CX + (r - 21) * math.sin(a), _CY - (r - 21) * math.cos(a)))
            continue
        r0, r1, w = (r - 12, r - (32 if k % 3 == 0 else 26), 4.5 if k % 3 == 0 else 3)
        d = f"M{_CX + r0 * math.sin(a):.1f},{_CY - r0 * math.cos(a):.1f} L{_CX + r1 * math.sin(a):.1f},{_CY - r1 * math.cos(a):.1f}"
        out += [_line(d, w + 1.6), _line(d, w, "", fill.base)]
    if dark:
        out.append(f'<text x="{_CX:g}" y="{_CY + 44:g}" font-family="Helvetica, Arial, sans-serif" font-size="13" font-weight="700" text-anchor="middle" fill="#eef2f5">50 M</text>')
    steel = "#eef2f5" if dark else fill.base
    out += [*_hand(304, r * 0.52, 8, steel), *_hand(62, r * 0.78, 6, steel)]
    a = math.radians(214)
    out.append(_line(f"M{_CX - 18 * math.sin(a):.1f},{_CY + 18 * math.cos(a):.1f} L{_CX + r * 0.8 * math.sin(a):.1f},{_CY - r * 0.8 * math.cos(a):.1f}", 1.8, ' class="second-hand"', "#c8402f"))
    return [*out, _disc(5.5, fill.base, 1.4)]


def watch(paint: str, fill: Fill, strap: str, dial: str) -> list[str]:
    """A wristwatch: its strap, lugs, crown and polished case, and its ``dial`` under the glass."""
    if strap not in STRAPS:
        raise ValueError(f"unknown strap {strap!r}; one of {STRAPS}")
    if dial not in DIALS:
        raise ValueError(f"unknown dial {dial!r}; one of {DIALS}")
    base = fill.base
    case = 122.0
    lug = "M112,128 Q112,92 124,80 L142,80 L150,112 Z"
    out = [
        _light("watch-light", 0.3, 0.2),
        _round("watch-strap", 0.5, 0.36),
        metal("watch-metal"),
        _shadow(_CX, 358, 74),
        *_strap(strap, paint, fill, False),
        *_strap(strap, paint, fill, True),
    ]
    for d in (lug, _across(lug), _upside(lug), _upside(_across(lug))):
        out += _shaded(d, paint, "watch-metal", 2.6)
    # the crown, and a diver's guards at each side of it
    crown = "M314,179 L332,179 Q338,179 338,185 L338,205 Q338,211 332,211 L314,211 Z"
    if dial == "diver":
        out += _shaded("M300,156 Q322,160 328,176 L314,180 L314,210 L328,214 Q322,230 300,234 Z", base, "watch-metal", 2.4)
    out += [
        *_shaded(crown, paint, "watch-metal", 2.4),
        _line(" ".join(f"M320,{y} L337,{y}" for y in range(184, 210, 5)), 1.4, ' stroke-opacity=".7"'),
        _disc(case, paint, 3, cls=' class="case"'),
        _disc(case - 1, "url(#watch-metal)"),
    ]
    if dial == "diver":
        out += [_disc(case - 6, "#26303c", 1.8, cls=' class="bezel"'), _disc(case - 6, "url(#watch-light)")]
        for k in range(60):
            a = math.radians(k * 6)
            r0, r1 = case - 10, case - (21 if k % 5 == 0 else 15)
            out.append(_line(f"M{_CX + r0 * math.sin(a):.1f},{_CY - r0 * math.cos(a):.1f} L{_CX + r1 * math.sin(a):.1f},{_CY - r1 * math.cos(a):.1f}", 3.4 if k % 5 == 0 else 1.4, "", "#eef2f5"))
        out.append(_path(f"M{_CX - 8:g},{_CY - case + 9:g} L{_CX + 8:g},{_CY - case + 9:g} L{_CX:g},{_CY - case + 24:g} Z", "#f0a22e", 1.2))
        glass = case - 27
    else:
        glass = case - (11 if dial == "slim" else 17)
        out.append(f'<circle cx="{_CX:g}" cy="{_CY:g}" r="{glass + 4:g}" fill="none" stroke="{_shade(base, 0.4)}" stroke-width="2.4"/>')
    gleam = f"M{_CX - glass * 0.86:.1f},{_CY - glass * 0.34:.1f} Q{_CX - glass * 0.62:.1f},{_CY - glass * 0.82:.1f} {_CX - glass * 0.02:.1f},{_CY - glass * 0.92:.1f} L{_CX + glass * 0.3:.1f},{_CY - glass * 0.86:.1f} L{_CX - glass * 0.72:.1f},{_CY + glass * 0.4:.1f} Q{_CX - glass * 0.94:.1f},{_CY + glass * 0.04:.1f} {_CX - glass * 0.86:.1f},{_CY - glass * 0.34:.1f} Z"
    arc = case - 4
    return [
        *out,
        *_dial(dial, glass, fill),
        f'<path class="glass" d="{gleam}" fill="#ffffff" fill-opacity="{0.14 if dial == "diver" else 0.3}"/>',
        _highlight(f"M{_CX - arc * 0.97:.1f},{_CY - arc * 0.24:.1f} A{arc:g},{arc:g} 0 0 1 {_CX - arc * 0.24:.1f},{_CY - arc * 0.97:.1f}", 4, 0.85),
    ]


def _across(d: str) -> str:
    """A path on the other side of the watch's middle."""
    out = []
    for word in d.split():
        if word == "Z":
            out.append(word)
            continue
        cmd = word[0] if word[0].isalpha() else ""
        x, y = word[len(cmd) :].split(",")
        out.append(f"{cmd}{2 * _CX - float(x):g},{y}")
    return " ".join(out)


# --------------------------------------------------------------------------
# Wireless charger
# --------------------------------------------------------------------------


def _ellipse(rx: float, ry: float, cy: float, paint: str, width: float = 0, extra: str = "") -> str:
    edge = f' stroke="{INK}" stroke-width="{width:g}"' if width else ""
    return f'<ellipse cx="186" cy="{cy:g}" rx="{rx:g}" ry="{ry:g}" fill="{paint}"{edge}{extra}/>'


def charger(paint: str, fill: Fill, surface: str) -> list[str]:
    """A slim charging pad from above: a turned metal rim in the record's color, a soft ``surface``
    with its charging mark, a status light, and the USB cable it comes with."""
    base = fill.base
    cable = "M300,226 C352,232 362,262 358,292 C354,326 322,340 286,338"
    wall = "M36,170 L36,196 A150,126 0 0 0 336,196 L336,170 Z"
    coils = "".join(_ellipse(r, r * 0.84, 168, "none", 0, f' stroke="#ffffff" stroke-opacity="{o}" stroke-width="2"') for r, o in ((92, 0.16), (70, 0.24), (48, 0.34)))
    bolt = "M194,128 L160,174 L183,174 L174,208 L212,160 L188,160 Z"
    return [
        _light("pad-light", 0.3, 0.3),
        metal("pad-metal"),
        _round("pad-wall", 0.55, 0.42),
        _shadow(186, 326, 138),
        _line(cable, 13),
        _line(cable, 9, "", "#e4e7ea"),
        _highlight("M306,224 C350,230 359,262 355,290", 2.4, 0.9),
        *_shaded("M238,326 L286,326 L286,350 L238,350 Z", "#f4f5f6", "pad-light", 2.2),
        _path("M214,330 L238,330 L238,346 L214,346 Z", "#c3c9cf", 2),
        _line("M221,334 L221,342 M228,334 L228,342", 2),
        *_shaded(wall, paint, "pad-wall", 3),
        _line("M36,186 A150,126 0 0 0 336,186", 1.4, ' stroke-opacity=".45"'),
        _ellipse(150, 126, 170, paint, 3, ' class="rim"'),
        _ellipse(149, 125, 170, "url(#pad-metal)"),
        _ellipse(123, 102, 169, _shade(base, 0.35), 1.6),
        _ellipse(119, 99, 168, surface, 1.6, ' class="surface"'),
        _ellipse(119, 99, 168, "url(#pad-light)"),
        coils,
        _path(bolt, _tint(base, 0.35), 1.6),
        '<circle cx="186" cy="281" r="4.5" fill="#7fe0a0" stroke="#1f5b37" stroke-width="1.2"/>',
        _highlight("M50,138 Q82,68 168,52", 6, 0.8),
        _highlight("M90,128 Q116,90 166,80", 4, 0.3),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Trophy
# --------------------------------------------------------------------------


def _laurel(cx: float, cy: float, r: float, color: str) -> str:
    """An engraved wreath: leaves up both sides of a ring."""
    leaves = []
    for side in (-1, 1):
        for k in range(8):
            a = math.radians(200 - k * 21)
            x, y = cx + side * r * math.sin(a), cy - r * math.cos(a)
            b = a - math.radians(52)
            tip = (x + side * 17 * math.sin(b), y - 17 * math.cos(b))
            c = a - math.radians(118)
            low = (x + side * 13 * math.sin(c), y - 13 * math.cos(c))
            for end, bow in ((tip, 5), (low, 4)):
                mx, my = (x + end[0]) / 2, (y + end[1]) / 2
                leaves.append(f"M{x:.1f},{y:.1f} Q{mx + bow:.1f},{my - bow:.1f} {end[0]:.1f},{end[1]:.1f} Q{mx - bow:.1f},{my + bow:.1f} {x:.1f},{y:.1f}")
    return f'<path class="engraving" d="{" ".join(leaves)}" fill="{color}" fill-opacity=".5" stroke="{color}" stroke-width="1.2"/>'


def cup(paint: str, fill: Fill, plinth: str) -> list[str]:
    """A broad trophy cup with two scrolled handles, a wreath and a message engraved on it, on a
    ``plinth`` of polished wood with an engraved plate."""
    base = fill.base
    cut = _shade(base, 0.55)
    bowl = "M92,54 L308,54 Q312,150 268,190 Q240,212 218,218 L182,218 Q160,212 132,190 Q88,150 92,54 Z"
    handle = _ribbon([(100, 86), (66, 76), (42, 96), (44, 138), (66, 168), (98, 178), (128, 168)], 19)
    stem = "M182,216 L218,216 Q208,228 212,240 Q216,252 244,258 L246,270 L154,270 L156,258 Q184,252 188,240 Q192,228 182,216 Z"
    star = " ".join(
        f"{'M' if k == 0 else 'L'}{200 + (19 if k % 2 == 0 else 8) * math.sin(math.radians(36 * k)):.1f},{132 - (19 if k % 2 == 0 else 8) * math.cos(math.radians(36 * k)):.1f}"
        for k in range(10)
    ) + " Z"  # fmt: skip
    out = [
        _light("cup-light", 0.4, 0.3),
        _round("cup-round", 0.75, 0.5),
        metal("cup-metal"),
        _shadow(200, 358, 128),
    ]
    for d, lit in ((handle, "M92,77 Q44,62 38,104 Q38,130 50,150"), (_mirror(handle), "M310,78 Q346,68 356,98 Q360,126 346,146")):
        out += [_path(d, paint, 2.6, ' class="handle"'), f'<path d="{d}" fill="url(#cup-metal)"/>', _highlight(lit, 4, 0.85)]
    out += [
        *_shaded(stem, paint, "cup-round", 2.8),
        '<ellipse cx="200" cy="219" rx="25" ry="7" fill="' + base + f'" stroke="{INK}" stroke-width="2.2"/>',
        *_shaded(bowl, paint, "cup-round", 3),
        _dim("M132,190 Q160,212 182,218 L218,218 Q240,212 268,190 Q240,202 200,202 Q160,202 132,190 Z", 0.2),
        _lit("M110,68 Q110,142 142,178 Q158,188 160,188 Q130,142 132,68 Z", 0.34),
        _highlight("M284,72 Q286,132 262,168", 4, 0.5),
        _laurel(200, 132, 44, cut),
        f'<path class="engraving" d="{star}" fill="{cut}" fill-opacity=".7"/>',
        # the rim, and the inside of the cup seen over it
        f'<ellipse cx="200" cy="54" rx="110" ry="17" fill="{base}" stroke="{INK}" stroke-width="3"/>',
        '<ellipse cx="200" cy="54" rx="109" ry="16" fill="url(#cup-metal)"/>',
        f'<ellipse cx="200" cy="55" rx="98" ry="12" fill="{_shade(base, 0.45)}" stroke="{INK}" stroke-width="1.6"/>',
        '<ellipse cx="226" cy="58" rx="60" ry="7" fill="#ffffff" fill-opacity=".3"/>',
    ]  # fmt: skip
    block = "M98,284 L302,284 L302,340 L98,340 Z"
    plate = "M138,294 L262,294 L262,330 L138,330 Z"
    return [
        *out,
        *_shaded("M108,268 L292,268 L302,284 L98,284 Z", _tint(plinth, 0.14), "cup-light", 2.4),
        *_shaded(block, plinth, "cup-light", 2.6),
        wood_finish.grain(98, 284, 204, 56, plinth, 2),
        *_shaded("M86,340 L314,340 L314,356 L86,356 Z", _shade(plinth, 0.1), "cup-light", 2.4),
        _highlight("M104,289 L296,289 M92,344 L308,344", 2, 0.5),
        *_shaded(plate, "#dcc27a", "cup-metal", LW_DETAIL),
        _line("M156,305 Q164,299 172,305 T188,305 T204,305 T220,305 T244,304 M168,318 Q176,313 184,318 T200,318 T216,318 T232,317", 2, ' class="engraving"', "#6b5320"),
        *(f'<circle cx="{x}" cy="{y}" r="1.8" fill="#6b5320"/>' for x in (143, 257) for y in (299, 325)),
    ]  # fmt: skip
