"""Smart home for the retail drawing kit (gen#956): smart plugs, smart bulbs, doorbell cameras.

Each is drawn large, lit and shaded (gen#1210), on a ground shadow, so each covers half of the
product area (docs/retail-prototype/electronics-fill-1210.md): a plug and a doorbell seen a little
from their right, and a bulb standing before the carton it is sold in.

===============  ===========================================  ===================================
shape            draws                                        params
===============  ===========================================  ===================================
smart_plug       a plug body with its socket, a button and a  plug_form (mini, dual outlet,
                 status light: small and square, wide with    outdoor)
                 two sockets, or tall with a hinged cover
                 and a cable
smart_bulb       a bulb by its glass outline: a pear-shaped   bulb_shape (a60 standard, candle,
                 a60, a tall candle with a pointed tip, a     golf ball, large globe,
                 small golf ball, a wide globe, a reflector   reflector, spot, edison
                 dome on a cone, a spot cone on two pins, or  filament), bulb_fitting (e27,
                 a tall clear filament bulb; on a threaded    e14, b22, gu10)
                 screw base (narrow for e14) or a smooth
                 bayonet base with two side pins
doorbell_camera  a tall doorbell with its camera lens and a   doorbell_power (battery, wired)
                 lit button, and a battery gauge or two wires
                 out of its foot
===============  ===========================================  ===================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a plug's ``plug_form`` or a bulb's ``bulb_shape`` or ``bulb_fitting`` draws what it
states (gen#512). Each bulb shape is drawn by its own outline (the 2026-11-15 ruling on gen#1005).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse_d, _shadow
from synthetic_ecommerce_data.domains.retail.kit_audio import _box, _face, _rr
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: A socket's holes and a lens's dark glass.
MESH = "#3a3b40"
#: A bulb base's metal, a status light's green and a ring light's blue.
STEEL = "#c3c7cd"
LIGHT = "#2fbf71"
RING = "#5fb6e8"
#: A bulb's carton: its board and the printed band across its top.
CARTON = "#c9d6e6"
BAND = "#4a6f9c"


def _socket(cx: float, cy: float, r: float, fill: Fill) -> list[str]:
    """One round socket face, sunk in the plug's body, with its two holes."""
    return [
        _ell(cx, cy, r, r, _shade(fill.base, 0.3), LW_DETAIL),
        *_face(_ellipse_d(cx, cy, r * 0.86, r * 0.86), _shade(fill.base, 0.12)),
        _ell(cx - r * 0.36, cy, r * 0.12, r * 0.17, MESH, 1.2),
        _ell(cx + r * 0.36, cy, r * 0.12, r * 0.17, MESH, 1.2),
    ]


def _body(x: float, y: float, w: float, h: float, r: float, paint: str, fill: Fill) -> list[str]:
    """A plug's or a doorbell's body seen a little from its right: its side in shade, then its
    face under the light."""
    return [
        *_face(_rr(x + 26, y + 6, w, h - 6, r), _shade(fill.base, 0.35)),
        *_face(_rr(x, y, w, h, r), paint, 3.0),
    ]


def smart_plug(paint: str, fill: Fill, label: str | None, plug_form: str = "mini") -> list[str]:
    """A smart plug by ``plug_form``: one socket, two sockets, or a covered socket and a cable."""
    if plug_form == "dual outlet":
        out = [_shadow(200, 330, 160), *_body(30, 78, 318, 244, 46, paint, fill)]
        out += [*_socket(113, 204, 68, fill), *_socket(265, 204, 68, fill)]
        out += [_rect(165, 96, 48, 18, _shade(fill.base, 0.3), 8, LW_DETAIL)]
        out += [_ell(189, 300, 7, 7, LIGHT, 1.2)]
        out += [_highlight("M44,124 C44,104 56,92 78,92", 5, 0.55)]
    elif plug_form == "outdoor":
        out = [_shadow(200, 356, 120)]
        out += [_line("M190,330 C196,352 250,352 344,348", 9.0, "", MESH)]
        out += [*_body(68, 34, 236, 300, 38, paint, fill), *_socket(186, 206, 82, fill)]
        out += _face(_rr(92, 82, 188, 78, 22), _shade(fill.base, 0.25))
        out += [_rect(128, 74, 30, 14, STEEL, 4, LW_DETAIL)]
        out += [_rect(214, 74, 30, 14, STEEL, 4, LW_DETAIL)]
        out += [_ell(186, 310, 7, 7, LIGHT, 1.2)]
        out += [_highlight("M82,92 C82,64 94,50 118,48", 5, 0.55)]
    else:
        out = [_shadow(200, 354, 140), *_body(52, 40, 272, 306, 60, paint, fill)]
        out += _socket(188, 204, 96, fill)
        out += [_rect(160, 60, 56, 20, _shade(fill.base, 0.3), 8, LW_DETAIL)]
        out += [_ell(188, 324, 7, 7, LIGHT, 1.2)]
        out += [_highlight("M68,104 C68,72 86,56 116,55", 5, 0.55)]
    return _label(out, label)


#: Each bulb shape's glass outline, from the left of its neck round to the right (y 226).
GLASS = {
    "a60 standard": "M168,226 C120,196 104,160 104,130 C104,74 148,40 200,40 C252,40 296,74 "
                    "296,130 C296,160 280,196 232,226 Z",
    "candle": "M174,226 C164,186 160,154 168,124 C176,96 192,74 200,40 C208,74 224,96 232,124 "
              "C240,154 236,186 226,226 Z",
    "golf ball": "M178,226 C150,214 138,194 138,166 C138,132 166,106 200,106 C234,106 262,132 "
                 "262,166 C262,194 250,214 222,226 Z",
    "large globe": "M172,226 C98,210 80,168 80,124 C80,58 134,12 200,12 C266,12 320,58 320,124 "
                   "C320,168 302,210 228,226 Z",
    "reflector": "M172,226 L116,122 C110,108 118,92 134,88 C170,80 230,80 266,88 C282,92 290,108 "
                 "284,122 L228,226 Z",
    "edison filament": "M176,226 C152,192 130,152 134,108 C138,62 166,30 200,30 C234,30 262,62 "
                       "266,108 C270,152 248,192 224,226 Z",
}  # fmt: skip
#: The gloss of a glass too narrow or too low for the a60's.
GLOSS = {
    "candle": "M178,176 C174,150 178,130 186,112",
    "golf ball": "M152,166 C152,142 164,128 182,120",
}
#: A filament bulb's clear glass shows its glowing filament.
FILAMENT = "#e0a030"


def _spot(paint: str, fill: Fill) -> list[str]:
    """A GU10 spot: a cone with its lens up, on two pins."""
    return [
        *_face("M110,100 L290,100 L240,250 L160,250 Z", paint, 3.0),
        _ell(200, 100, 90, 20, _tint(fill.base, 0.5), LW_DETAIL),
        _rect(176, 250, 12, 44, STEEL, 3, LW_DETAIL),
        _rect(212, 250, 12, 44, STEEL, 3, LW_DETAIL),
        _ell(182, 296, 9, 6, STEEL, LW_DETAIL),
        _ell(218, 296, 9, 6, STEEL, LW_DETAIL),
        _highlight("M136,112 L172,234", 4, 0.5),
    ]


def _base(bulb_fitting: str) -> list[str]:
    """The metal base under the collar: a bayonet with two side pins, or a threaded screw."""
    if bulb_fitting == "b22":
        return [
            _rect(170, 244, 60, 50, STEEL, 8, LW_DETAIL),
            _rect(158, 262, 12, 10, STEEL, 2, LW_DETAIL),
            _rect(230, 262, 12, 10, STEEL, 2, LW_DETAIL),
            _ell(186, 300, 7, 5, MESH, LW_DETAIL),
            _ell(214, 300, 7, 5, MESH, LW_DETAIL),
        ]
    half = 18 if bulb_fitting == "e14" else 30
    out = [_rect(200 - half, 244, 2 * half, 56, STEEL, 8, LW_DETAIL)]
    out += [_line(f"M{202 - half},{y} L{198 + half},{y + 6}", 1.6, "", _shade(STEEL, 0.4))
            for y in (252, 266, 280)]  # fmt: skip
    return [*out, _ell(200, 306, half / 2, 8, MESH, LW_DETAIL)]


def _carton() -> list[str]:
    """The carton a bulb is sold in, seen a little from its right: its printed band and the
    radio waves of a connected bulb."""
    waves = [
        _line(f"M{88 - r},{182 - r * 0.6:.1f} Q88,{182 - r * 1.5:.1f} {88 + r},{182 - r * 0.6:.1f}",
              6.0, "", BAND)
        for r in (14, 28, 42)
    ]  # fmt: skip
    return [
        *_box(30, 62, 232, 290, 38, 28, CARTON, Fill("solid", CARTON, BAND)),
        _rect(30, 78, 232, 34, BAND, 0, LW_DETAIL),
        *waves,
        _ell(88, 186, 7, 7, BAND, LW_DETAIL),
        *(_rect(50, y, w, 10, BAND, 4, 0.6) for y, w in ((290, 76), (310, 56))),
    ]


#: Where the bulb stands before its carton: the sheet's bulb, moved to the carton's right foot.
BEFORE_CARTON = '<g transform="translate(64 46)">'


def smart_bulb(paint: str, fill: Fill, label: str | None, bulb_fitting: str = "e27",
               bulb_shape: str = "a60 standard") -> list[str]:  # fmt: skip
    """A smart bulb before its carton: its ``bulb_shape``'s glass outline on its
    ``bulb_fitting``'s base, or a spot cone on two pins (a ``spot`` shape, or any bulb on
    ``gu10``)."""
    out = [_shadow(200, 358, 150), *_carton(), BEFORE_CARTON]
    if bulb_shape == "spot" or bulb_fitting == "gu10":
        return _label([*out, *_spot(paint, fill), "</g>"], label)
    glass = paint
    if bulb_shape == "edison filament":
        glass = _tint(fill.base, 0.75)
    out += _face(GLASS.get(bulb_shape, GLASS["a60 standard"]), glass, 3.0)
    if bulb_shape == "edison filament":
        out += [_line("M190,222 L190,120 L196,104 L204,104 L210,120 L210,222", 2.4, "", FILAMENT)]
    if bulb_shape == "reflector":
        out += [_ell(200, 90, 76, 12, _tint(fill.base, 0.4), LW_DETAIL)]
    out += [*_face(_rr(166, 222, 68, 22, 6), _shade(fill.base, 0.15)), *_base(bulb_fitting)]
    out.append(_highlight(GLOSS.get(bulb_shape, "M150,150 C150,124 160,108 180,100"), 5, 0.5))
    return _label([*out, "</g>"], label)


def doorbell_camera(paint: str, fill: Fill, label: str | None,
                    doorbell_power: str = "battery") -> list[str]:  # fmt: skip
    """A video doorbell: lens, lit button and, by ``doorbell_power``, a battery gauge or wires."""
    wired = doorbell_power == "wired"
    h = 308 if wired else 326
    out = [_shadow(200, 360, 110)]
    if wired:
        out += [
            _line("M150,330 C150,350 120,350 96,360", 5.0, "", "#b03a2e"),
            _line("M212,330 C212,350 250,350 288,360", 5.0),
        ]
    out += _body(84, 28, 200, h, 62, paint, fill)
    out += _face(_rr(98, 44, 172, 128, 50), MESH)
    out += [
        _ell(184, 108, 44, 44, "#1f2024", LW_DETAIL),
        _ell(184, 108, 24, 24, _tint(MESH, 0.3), LW_DETAIL),
        _ell(176, 100, 7, 7, "#ffffff", 0),
        _ell(184, h - 44, 54, 54, RING, LW_DETAIL),
        *_face(_ellipse_d(184, h - 44, 42, 42), _shade(fill.base, 0.2)),
    ]
    if not wired:
        out += [_rect(142, 184, 84, 28, _tint(fill.base, 0.6), 6, LW_DETAIL)]
        out += [_rect(150 + i * 24, 190, 19, 16, LIGHT, 2, 1.0) for i in range(3)]
    out.append(_highlight(f"M94,180 L94,{h - 50}", 5, 0.5))
    return _label(out, label)


SHAPES = {"smart_plug": smart_plug, "smart_bulb": smart_bulb, "doorbell_camera": doorbell_camera}
register(SHAPES)
