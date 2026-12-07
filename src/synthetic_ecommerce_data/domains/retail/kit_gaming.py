"""Gaming for the retail drawing kit: game controllers and gaming headsets (gen#956, slice 2b),
video games and consoles (gen#1120).

===============  ============================================  ==================================
shape            draws                                         params
===============  ============================================  ==================================
game_controller  a gamepad with a d-pad, two sticks and four   controller_form (classic, pro,
                 face buttons; ``pro`` adds triggers and two   mobile), connection (wireless,
                 back paddles, ``mobile`` is two grips either  wired)
                 side of a phone; a cable when wired, a lit
                 bar when wireless
gaming_headset   a headband, two ear cups with lit rings and   connection (wireless, wired)
                 a boom mic; a cable and plug when wired, a
                 power light when wireless
video_game       a game case with its cover art and a disc     format (disc, download code),
                 beside it; ``download code`` is a card with   edition (standard, deluxe)
                 a code strip; ``deluxe`` adds a slipcover
                 behind and a gold band
game_console     a console box with a disc slot and a power    console_form (home, slim,
                 light; ``slim`` is thinner, ``handheld`` a    handheld)
                 screen between two sets of controls
===============  ============================================  ==================================

Each param's values are the lower-cased attribute values of the spec rows. A derived style that
changes a controller's ``controller_form`` or either type's ``connection`` draws what it states
(gen#512). Video games and consoles are templates only (gen#1120), so no derived style redraws
them.

A controller, a headset and a console are drawn large, lit and shaded (gen#1210): each face in
the record's fill under a light from the left, on a ground shadow, so each covers half of the
product area (docs/retail-prototype/electronics-fill-1210.md).
"""

from __future__ import annotations

import re

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse_d, _shadow, _toned
from synthetic_ecommerce_data.domains.retail.kit_audio import _band, _box, _face, _rr
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: A stick's and a phone screen's dark plastic, a plug's metal.
MESH = "#3a3b40"
STEEL = "#c3c7cd"
#: A power light's green and a lit ring's cyan.
LIGHT = "#2fbf71"
GLOW = "#5fd3e8"
#: A deluxe edition's gold band.
GOLD = "#d4a537"
#: The four face buttons.
FACE = ("#2fbf71", "#c8312e", "#3f6fb5", "#f2c230")

_PAD = ("M90,170 C90,130 130,118 160,124 L240,124 C270,118 310,130 310,170 L330,270 "
        "C336,306 300,318 282,296 L254,258 L146,258 L118,296 C100,318 64,306 70,270 Z")  # fmt: skip


def _scaled(d: str, sx: float, sy: float, cx: float = 200.0, cy: float = 215.0) -> str:
    """Path data of absolute coordinate pairs, stretched ``sx`` by ``sy`` about (``cx``, ``cy``)."""
    pair = re.compile(r"(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)")
    return pair.sub(
        lambda m: f"{cx + (float(m[1]) - cx) * sx:.1f},{cy + (float(m[2]) - cy) * sy:.1f}", d
    )


def _controls(lx: float, rx: float, y: float, fill: Fill, k: float = 1.0) -> list[str]:
    """A d-pad centered at (``lx``, ``y``) and four face buttons centered at (``rx``, ``y``),
    ``k`` times their first size."""
    arm, w, gap, r = 22 * k, 7 * k, 16 * k, 7 * k
    out = [
        _rect(lx - w, y - arm, 2 * w, 2 * arm, _shade(fill.base, 0.4), 3, LW_DETAIL),
        _rect(lx - arm, y - w, 2 * arm, 2 * w, _shade(fill.base, 0.4), 3, LW_DETAIL),
    ]
    spots = ((0, -gap), (gap, 0), (0, gap), (-gap, 0))
    pairs = zip(spots, FACE, strict=True)
    out += [_ell(rx + dx, y + dy, r, r, c, LW_DETAIL) for (dx, dy), c in pairs]
    return out


def _stick(x: float, y: float, r: float) -> list[str]:
    """A thumbstick from above: its dark well and the domed cap in it."""
    return [_ell(x, y, r, r, MESH, LW_DETAIL), _ell(x, y, r * 0.68, r * 0.68, "#55565c", LW_DETAIL)]


def game_controller(paint: str, fill: Fill, label: str | None, controller_form: str = "classic",
                    connection: str = "wireless") -> list[str]:  # fmt: skip
    """A game controller by ``controller_form``; a cable when ``connection`` is wired."""
    out = [_shadow(200, 356, 160)]
    if controller_form == "mobile":
        out += _face(_rr(112, 112, 176, 196, 12), MESH)
        out += [_rect(124, 124, 152, 172, "#1f2024", 6, LW_DETAIL)]
        for x in (30, 280):
            out += _face(_rr(x, 92, 90, 236, 40), paint, 3.0)
        out += [*_controls(75, 325, 160, fill, 1.2), *_stick(75, 250, 22), *_stick(325, 250, 22)]
        out.append(_highlight("M42,130 L42,290", 5, 0.5))
        cable, bar = "M75,328 C75,352 110,360 150,356", (180, 100)
    else:
        if controller_form == "pro":
            for x in (78, 248):
                out += _face(_rr(x, 66, 74, 40, 14), _shade(fill.base, 0.3))
        pad = _scaled(_PAD, 1.26, 1.36)
        out += _face(pad, paint, 3.0)
        out += [_rect(96, 92, 70, 14, _shade(fill.base, 0.35), 7, LW_DETAIL),
                _rect(234, 92, 70, 14, _shade(fill.base, 0.35), 7, LW_DETAIL)]  # fmt: skip
        out += _controls(124, 276, 176, fill, 1.3)
        out += [*_stick(164, 248, 26), *_stick(236, 248, 26)]
        out += [_ell(200, 166, 14, 14, _tint(fill.base, 0.4), LW_DETAIL)]
        if controller_form == "pro":
            out += [_rect(84, 318, 36, 16, _shade(fill.base, 0.45), 6, LW_DETAIL),
                    _rect(280, 318, 36, 16, _shade(fill.base, 0.45), 6, LW_DETAIL)]  # fmt: skip
        out.append(_highlight("M70,150 C82,124 104,112 132,112", 5, 0.55))
        cable, bar = "M200,104 C200,70 240,48 300,36", (180, 126)
    if connection == "wired":
        out.append(_line(cable, 6.0))
    else:
        out.append(_rect(bar[0], bar[1], 40, 7, LIGHT, 3, 1.0))
    return _label(out, label)


def gaming_headset(paint: str, fill: Fill, label: str | None,
                   connection: str = "wired") -> list[str]:  # fmt: skip
    """A gaming headset with a boom mic; a cable and plug when ``connection`` is wired."""
    out = [_shadow(200, 360, 160), *_band(paint, fill, 32, 46, 200)]
    for side, x in ((-1, 36), (1, 244)):
        cushion = _rr(x + (100 if side < 0 else -26), 168, 46, 172, 22)
        cup = _rr(x, 156, 120, 196, 46)
        out += [_path(cushion, MESH, LW_DETAIL), *_toned(cushion), *_face(cup, paint, 3.0)]
        out += [
            _ell(x + 60, 254, 40, 64, _shade(fill.base, 0.35), LW_DETAIL),
            _path(_ellipse_d(x + 60, 254, 30, 52), "none", 6.0, stroke=GLOW),
            _ell(x + 60, 254, 12, 12, _tint(fill.base, 0.3), LW_DETAIL),
        ]
    out += [
        _path("M70,330 C76,368 140,370 190,350 L192,340 C142,358 88,356 84,326 Z", MESH, LW_DETAIL),
        _ell(194, 344, 14, 11, MESH, LW_DETAIL),
    ]
    if connection == "wired":
        out += [_line("M330,346 C338,360 320,364 296,362", 4.0),
                _rect(276, 354, 24, 14, STEEL, 3, LW_DETAIL)]  # fmt: skip
    else:
        out.append(_ell(334, 200, 5, 5, LIGHT, 1.2))
    out.append(_highlight("M52,200 L52,300", 5, 0.5))
    out.append(_highlight("M84,150 C92,90 140,56 196,50", 5, 0.45))
    return _label(out, label)


def video_game(paint: str, fill: Fill, label: str | None, format: str = "disc",
               edition: str = "standard") -> list[str]:  # fmt: skip
    """A video game by ``format``: a case and its disc, or a download code card; ``deluxe`` adds
    a slipcover behind it and a gold band across it."""
    art = _tint(fill.base, 0.45)
    out: list[str] = []
    if format == "download code":
        if edition == "deluxe":
            out.append(_rect(100, 112, 240, 150, _shade(fill.base, 0.3), 12, LW_DETAIL))
        out += [
            _rect(70, 130, 260, 160, paint, 12),
            _rect(90, 150, 100, 120, art, 6, LW_DETAIL),
            _rect(206, 226, 108, 28, STEEL, 4, LW_DETAIL),
            _line("M216,240 L304,240", 2.0),
        ]
        emblem, band, gloss = (140, 210), (70, 160, 260), "M84,146 L84,276"
    else:
        if edition == "deluxe":
            out.append(_rect(136, 44, 180, 300, _shade(fill.base, 0.3), 10, LW_DETAIL))
        out += [
            _ell(262, 204, 92, 92, STEEL, LW_DETAIL),
            _ell(262, 204, 22, 22, "#ffffff", LW_DETAIL),
            _rect(100, 60, 180, 290, paint, 10),
            _rect(100, 60, 20, 290, _shade(fill.base, 0.35), 4, LW_DETAIL),
            _rect(136, 104, 128, 160, art, 6, LW_DETAIL),
        ]
        emblem, band, gloss = (200, 184), (120, 290, 160), "M112,80 L112,330"
    out.append(_ell(*emblem, 30, 30, _shade(fill.base, 0.5), LW_DETAIL))
    if edition == "deluxe":
        x, y, w = band
        out.append(_rect(x, y, w, 18, GOLD, 2, LW_DETAIL))
    out.append(_highlight(gloss, 4, 0.5))
    return _label(out, label)


def game_console(paint: str, fill: Fill, label: str | None,
                 console_form: str = "home") -> list[str]:  # fmt: skip
    """A game console by ``console_form``: a home tower (``slim`` a thin box lying down) seen from a
    little above and its left, with a disc slot and a power light, or a handheld with its screen
    between two sets of controls."""
    out = [_shadow(200, 356, 160)]
    if console_form == "handheld":
        out += _face(_rr(52, 96, 296, 14, 6), _shade(fill.base, 0.3))
        body = ("M84,104 L316,104 C350,104 370,130 370,170 L370,260 C370,300 352,318 322,318 "
                "C296,318 284,300 270,294 L130,294 C116,300 104,318 78,318 C48,318 30,300 30,260 "
                "L30,170 C30,130 50,104 84,104 Z")  # fmt: skip
        out += _face(body, paint, 3.0)
        out += _face(_rr(110, 116, 180, 164, 10), MESH)
        out += [_rect(122, 128, 156, 140, "#1f2024", 4, LW_DETAIL)]
        out += [*_controls(70, 330, 164, fill, 1.05), *_stick(70, 244, 20), *_stick(330, 244, 20)]
        out.append(_highlight("M46,160 L46,262", 5, 0.5))
        return _label(out, label)
    if console_form == "slim":
        x, y, w, h, dx, dy = 32.0, 232.0, 290.0, 92.0, 48.0, 120.0
    else:
        x, y, w, h, dx, dy = 70.0, 68.0, 180.0, 284.0, 72.0, 36.0
    out += _box(x, y, w, h, dx, dy, paint, fill)
    out.append(_rect(x, y + h - 16, w, 16, _shade(fill.base, 0.35), 4, LW_DETAIL))
    if console_form == "slim":
        out += [
            _rect(x + 30, y + 22, 150, 9, MESH, 3, LW_DETAIL),
            _ell(x + w - 26, y + 26, 6, 6, LIGHT, 1.2),
        ]
        out += [_line(f"M{x + 60 + i * 16},{y - 20} L{x + 60 + dx * 0.6 + i * 16},{y - dy + 20}",
                      2.0, "",
                      _shade(fill.base, 0.3)) for i in range(10)]  # fmt: skip
    else:
        out += [
            _rect(x + 24, y + 30, 9, 150, MESH, 3, LW_DETAIL),
            _ell(x + 28, y + 206, 6, 6, LIGHT, 1.2),
        ]
        out += [_line(f"M{x + w + 14},{y + 40 + i * 18} "
                      f"L{x + w + dx - 14},{y + 40 + i * 18 - dy * 0.6}", 2.0, "",
                      _shade(fill.base, 0.45)) for i in range(8)]  # fmt: skip
    out.append(_highlight(f"M{x + 10},{y + 12} L{x + 10},{y + h - 30}", 5, 0.5))
    return _label(out, label)


SHAPES = {"game_controller": game_controller, "gaming_headset": gaming_headset,
          "video_game": video_game, "game_console": game_console}  # fmt: skip
register(SHAPES)
