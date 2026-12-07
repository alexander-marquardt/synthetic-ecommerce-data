"""Gadgets for the retail drawing kit (gen#956, slice 3a): power banks, webcams and smartwatches.

==========  ============================================  ======================================
shape       draws                                         params
==========  ============================================  ======================================
power_bank  a battery brick with four charge lights;      power_bank_form (slim, rugged,
            ``rugged`` adds corner bumpers, ``magnetic``  magnetic), power_bank_charging (usb-c,
            a metal ring; a port and cable for usb-c,     wireless)
            charge waves on the face for wireless
webcam      a camera on a monitor clip; ``streaming`` is  webcam_use (streaming, conference),
            a round body, ``conference`` a wide bar with  webcam_feature (ring light, privacy
            speaker grilles; a lit ring around the lens   shutter)
            or a slide shutter above it
smartwatch  a strap, a case with a crown and a dark       smartwatch_face (round, square),
            screen; a map pin on screen for gps, a red    smartwatch_network (gps, cellular)
            crown for cellular
==========  ============================================  ======================================

Each param's values are the lower-cased attribute values of the spec rows. A derived style that
changes any of these params draws what it states (gen#512).

Each is drawn large, lit and shaded (gen#1210): a power bank seen a little from its right, its
side in shade; a webcam's body, clip and lens; a smartwatch's case over its strap. Each face is in
the record's fill under a light from the left, on a ground shadow, so each covers half of the
product area (docs/retail-prototype/electronics-fill-1210.md).
"""

from __future__ import annotations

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
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse_d, _shadow
from synthetic_ecommerce_data.domains.retail.kit_audio import _face, _poly, _rr
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: A lens's and a screen's dark glass, a clip's and a case's metal.
MESH = "#3a3b40"
STEEL = "#c3c7cd"
#: A charge light's green, a screen's cyan, a ring light's warm white and a cellular crown's red.
LIGHT = "#2fbf71"
GLOW = "#5fd3e8"
WARM = "#fff1c2"
CROWN = "#c8312e"


def power_bank(paint: str, fill: Fill, label: str | None, power_bank_form: str = "slim",
               power_bank_charging: str = "usb-c") -> list[str]:  # fmt: skip
    """A power bank by ``power_bank_form``, seen a little from its right: a port and cable for
    usb-c, charge waves on its face for wireless."""
    if power_bank_form == "rugged":
        x, y, w, h, r, d = 86.0, 52.0, 200.0, 296.0, 30.0, 34.0
    elif power_bank_form == "magnetic":
        x, y, w, h, r, d = 98.0, 58.0, 196.0, 284.0, 44.0, 24.0
    else:
        x, y, w, h, r, d = 96.0, 50.0, 190.0, 300.0, 22.0, 30.0
    out = [_shadow(x + (w + d) / 2, y + h + 4, (w + d) / 2 + 10)]
    side = _poly((x + w - 4, y + r * 0.6), (x + w + d, y + r * 0.6 + 12),
                 (x + w + d, y + h - r * 0.6 - 12),
                 (x + w - 4, y + h - r * 0.6))  # fmt: skip
    out += _face(side, _shade(fill.base, 0.3))
    out += _face(_rr(x, y, w, h, r), paint, 3.0)
    if power_bank_form == "rugged":
        out += [_rect(cx, cy, 44, 44, _shade(fill.base, 0.45), 12, LW_DETAIL)
                for cx in (x - 8, x + w - 36) for cy in (y - 8, y + h - 36)]  # fmt: skip
        out += [_line(f"M{x + 40},{y + 10 + i * 18} L{x + w - 40},{y + 10 + i * 18}", 1.2, "",
                      _shade(fill.base, 0.3)) for i in (0, 15)]  # fmt: skip
    if power_bank_form == "magnetic":
        ring = _ellipse_d(x + w / 2, y + h * 0.42, 66, 66)
        out += [_path(ring, "none", 8.0, stroke=STEEL), _path(ring, "none", 1.2)]
    out += [_rect(x + w / 2 - 44 + 24 * i, y + h - 40, 16, 9, LIGHT, 2, 1.0) for i in range(4)]
    if power_bank_charging == "wireless":
        cx, cy = x + w / 2, y + h * 0.42
        out += [_line(f"M{cx - s},{cy - s / 2} C{cx - s / 2},{cy - s} {cx + s / 2},{cy - s} "
                      f"{cx + s},{cy - s / 2}", 3.0) for s in (16, 30, 44)]  # fmt: skip
    else:
        out += [_rect(x + w / 2 - 18, y - 8, 36, 12, MESH, 3, LW_DETAIL),
                _line(f"M{x + w / 2},{y - 8} C{x + w / 2},{y - 30} {x + w / 2 + 60},{y - 34} "
                      f"{x + w + 70},{y - 24}", 5.0)]  # fmt: skip
    out.append(
        _highlight(
            f"M{x + 14},{y + 44} C{x + 16},{y + 28} {x + 26},{y + 16} {x + 44},{y + 14}", 5, 0.55
        )
    )
    out.append(_highlight(f"M{x + 12},{y + 70} L{x + 12},{y + h - 50}", 4, 0.4))
    return _label(out, label)


def webcam(paint: str, fill: Fill, label: str | None, webcam_use: str = "streaming",
           webcam_feature: str = "privacy shutter") -> list[str]:  # fmt: skip
    """A webcam on its monitor clip by ``webcam_use``, with a ring light or a privacy shutter."""
    out = [_shadow(200, 356, 120)]
    clip = "M126,296 L274,296 L290,344 C292,352 286,356 278,356 L122,356 C114,356 108,352 110,344 Z"
    out += _face(clip, _shade(fill.base, 0.45))
    out += _face(_rr(182, 256, 36, 48, 8), MESH)
    if webcam_use == "conference":
        cy = 186.0
        out += _face(_rr(28, 100, 344, 172, 76), paint, 3.0)
        for gx in (76, 324):
            out += _face(_ellipse_d(gx, cy, 38, 52), _shade(fill.base, 0.4))
            out += [
                _ell(gx + dx, cy + dy, 3, 3, MESH, 0.6)
                for dx in (-16, 0, 16)
                for dy in (-24, -8, 8, 24)
            ]
        lens = 40.0
    else:
        cy = 178.0
        out += _face(_ellipse_d(200, cy, 156, 124), paint, 3.0)
        lens = 54.0
    if webcam_feature == "ring light":
        out.append(_path(_ellipse_d(200, cy, lens + 26, lens + 26), WARM, LW_DETAIL))
        out.append(
            _path(_ellipse_d(200, cy, lens + 12, lens + 12), _tint(fill.base, 0.2), LW_DETAIL)
        )
    out += _face(_ellipse_d(200, cy, lens, lens), MESH)
    out += [
        _ell(200, cy, lens * 0.5, lens * 0.5, "#1f2024", LW_DETAIL),
        _ell(200, cy, lens * 0.24, lens * 0.24, GLOW, 1.0),
        _ell(200 + lens * 0.9 + 24, cy - lens * 0.5, 4, 4, LIGHT, 1.0),
    ]
    if webcam_feature == "privacy shutter":
        out.append(_rect(168, cy - lens - 22, 64, 14, _shade(fill.base, 0.5), 5, LW_DETAIL))
    gloss = (f"M{200 - lens * 0.6},{cy - lens * 0.2} C{200 - lens * 0.5},{cy - lens * 0.6} "
             f"{200 - lens * 0.2},{cy - lens * 0.7} {200},{cy - lens * 0.7}")  # fmt: skip
    out += [
        _highlight(gloss, 4, 0.6),
        _highlight(f"M60,{cy - 40} C70,{cy - 80} 100,{cy - 100} 140,{cy - 106}", 5, 0.5),
    ]
    return _label(out, label)


def smartwatch(paint: str, fill: Fill, label: str | None, smartwatch_face: str = "round",
               smartwatch_network: str = "gps") -> list[str]:  # fmt: skip
    """A smartwatch by ``smartwatch_face``, its case over its strap: a map pin on screen for gps,
    a red crown for cellular (``smartwatch_network``)."""
    out = [_shadow(200, 362, 80)]
    strap = _rr(136, 30, 128, 330, 30)
    out += _face(strap, paint, 3.0)
    out += [_ell(200, hy, 5, 5, _shade(fill.base, 0.45), 1.0) for hy in (318, 336)]
    out.append(_rect(136, 64, 128, 14, _shade(fill.base, 0.3), 4, LW_DETAIL))
    crown = CROWN if smartwatch_network == "cellular" else STEEL
    cy = 196.0
    if smartwatch_face == "square":
        out += _face(_rr(84, 62, 232, 268, 58), STEEL, 3.0)
        out += _face(_rr(100, 78, 200, 236, 46), MESH)
        out.append(_rect(314, cy - 38, 18, 44, crown, 5, LW_DETAIL))
    else:
        out += _face(_ellipse_d(200, cy, 132, 132), STEEL, 3.0)
        out += _face(_ellipse_d(200, cy, 112, 112), MESH)
        out.append(_rect(328, cy - 20, 18, 40, crown, 5, LW_DETAIL))
    out += [_path(_ellipse_d(200, cy, 70, 70), "none", 8.0, stroke=_tint(fill.base, 0.2)),
            _line(f"M200,{cy} L200,{cy - 50}", 4.0, stroke=GLOW),
            _line(f"M200,{cy} L236,{cy + 18}", 4.0, stroke=GLOW)]  # fmt: skip
    if smartwatch_network == "gps":
        pin = (
            f"M200,{cy + 82} C190,{cy + 70} 186,{cy + 64} 186,{cy + 58} A14,14 0 1 1 214,{cy + 58} "
            f"C214,{cy + 64} 210,{cy + 70} 200,{cy + 82} Z"
        )
        out.append(_path(pin, LIGHT, LW_DETAIL))
    else:
        out += [_rect(186 + 8 * i, cy + 70 - 6 * i, 6, 10 + 6 * i, LIGHT, 1, 0.8) for i in range(4)]
    out.append(_highlight(f"M100,{cy - 30} C108,{cy - 80} 140,{cy - 112} 186,{cy - 118}", 5, 0.55))
    return _label(out, label)


SHAPES = {"power_bank": power_bank, "webcam": webcam, "smartwatch": smartwatch}
register(SHAPES)
