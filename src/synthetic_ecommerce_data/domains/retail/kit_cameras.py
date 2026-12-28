"""Cameras and camera accessories for the retail drawing kit (gen#1450).

=================  =============================================  ============================
shape              draws                                          params
=================  =============================================  ============================
camera             a camera from the front, by ``camera_style``:  camera_style
                   its body, its lens and what tells the kind     (:data:`CAMERAS`)
camera_lens        a lens standing on its mount, by               lens_style (:data:`LENSES`)
                   ``lens_style`` its length, width and front
studio_flash       a flash lamp on its stand, by ``flash_head``   flash_head (:data:`HEADS`)
                   what shapes the light
phone_video_kit    a phone with a light and a microphone, by      video_kit_style
                   ``video_kit_style`` what holds them            (:data:`KITS`)
follow_focus       a geared focus wheel on its rods, by           follow_focus_style
                   ``follow_focus_style`` how it is turned        (:data:`FOCUSERS`)
=================  =============================================  ============================

Each param's values are the lower-cased attribute values of the spec rows. The main surface takes
the record's color; glass, metal and screens keep their own.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse_d
from synthetic_ecommerce_data.domains.retail.kit_audio import _face, _poly, _rr
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

RUBBER = "#3a3b40"
GLASS = "#1d2433"
COAT = "#5b7fb8"
STEEL = "#c3c7cd"
SCREEN = "#bfe3ee"
GLOW = "#fff3cf"
DIFFUSER = "#f6f4ec"
RED = "#c8312e"
AMBER = "#e9a53a"


def _lens(cx: float, cy: float, r: float, ring: str = RUBBER) -> list[str]:
    """A lens seen from the front: its ring, its dark glass, the coating's tint and a gloss."""
    return [
        *_face(_ellipse_d(cx, cy, r, r), ring, LW),
        _ell(cx, cy, r * 0.82, r * 0.82, _shade(ring, 0.35), LW_DETAIL),
        _ell(cx, cy, r * 0.64, r * 0.64, GLASS, LW_DETAIL),
        _ell(cx, cy, r * 0.36, r * 0.36, COAT, LW_DETAIL),
        _ell(cx, cy, r * 0.16, r * 0.16, GLASS, 1.0),
        _highlight(f"M{cx - r * 0.46:.1f},{cy - r * 0.1:.1f} Q{cx - r * 0.4:.1f},{cy - r * 0.44:.1f} "
                   f"{cx - r * 0.06:.1f},{cy - r * 0.48:.1f}", max(3.0, r * 0.08), 0.75),
    ]  # fmt: skip


def _gear(cx: float, cy: float, r: float, fill: str, teeth: int = 28) -> list[str]:
    """A geared wheel: its toothed rim as one path."""
    pts = []
    for i in range(teeth * 2):
        for step in (0.0, 0.5):
            at = math.pi * (i + step) / teeth
            reach = r if i % 2 == 0 else r * 0.92
            pts.append((cx + reach * math.cos(at), cy + reach * math.sin(at)))
    return _face(_poly(*pts), fill, LW_DETAIL)


def _phone(x: float, y: float, w: float, h: float) -> list[str]:
    """A phone lying on its side, filming: its screen shows a hill and a red record dot."""
    sx, sy, sw, sh = x + 12, y + 9, w - 24, h - 18
    return [
        *_face(_rr(x, y, w, h, 14), GLASS, LW),
        _rect(sx, sy, sw, sh, SCREEN, 5, LW_DETAIL),
        _path(f"M{sx},{sy + sh} L{sx},{sy + sh * 0.7:.1f} Q{sx + sw * 0.3:.1f},{sy + sh * 0.3:.1f} "
              f"{sx + sw * 0.55:.1f},{sy + sh * 0.68:.1f} Q{sx + sw * 0.8:.1f},{sy + sh * 0.44:.1f} "
              f"{sx + sw},{sy + sh * 0.74:.1f} L{sx + sw},{sy + sh} Z", "#7fae6a", LW_DETAIL),
        _ell(sx + sw - 16, sy + 15, 6, 6, RED, 1.0),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Cameras
# --------------------------------------------------------------------------


def _compact(paint: str, base: str) -> list[str]:
    return [
        _rect(268, 84, 60, 24, _shade(base, 0.35), 8, LW_DETAIL),
        *_face(_rr(28, 100, 344, 220, 30), paint, LW),
        _path("M28,130 A30,30 0 0 1 58,100 L342,100 A30,30 0 0 1 372,130 L372,142 L28,142 Z",
              _shade(base, 0.22), LW_DETAIL),
        _rect(54, 110, 62, 24, GLOW, 5, LW_DETAIL),
        _ell(336, 122, 7, 7, AMBER, LW_DETAIL),
        *_lens(204, 226, 82, STEEL),
        _line("M50,176 L50,282 M62,176 L62,282", 3.0, stroke=_shade(base, 0.35)),
    ]  # fmt: skip


def _bridge(paint: str, base: str) -> list[str]:
    return [
        *_face("M146,112 L166,66 L254,66 L274,112 Z", paint, LW),
        _rect(172, 76, 76, 24, GLOW, 5, LW_DETAIL),
        _rect(52, 88, 54, 26, _shade(base, 0.35), 8, LW_DETAIL),
        *_face("M28,130 Q28,104 54,104 L346,104 Q372,104 372,130 L372,300 Q372,326 346,326 L56,326 "
               "Q24,326 24,296 Z", paint, LW),
        *_face("M26,140 Q74,128 84,164 L84,300 Q80,326 54,326 Q24,324 24,296 Z", RUBBER),
        *_lens(226, 220, 106),
        _path(_ellipse_d(226, 220, 95, 95), "none", 5.0, stroke=_tint(base, 0.25)),
        _ell(346, 134, 8, 8, RED, LW_DETAIL),
    ]  # fmt: skip


def _mirrorless(paint: str, base: str) -> list[str]:
    return [
        _rect(290, 72, 46, 26, STEEL, 5, LW_DETAIL), _rect(66, 78, 36, 20, STEEL, 5, LW_DETAIL),
        _rect(176, 80, 48, 16, RUBBER, 2, LW_DETAIL),
        *_face(_rr(28, 92, 344, 236, 20), paint, LW),
        _path("M28,112 A20,20 0 0 1 48,92 L352,92 A20,20 0 0 1 372,112 L372,136 L28,136 Z", STEEL,
              LW_DETAIL),
        _ell(200, 226, 104, 104, STEEL, LW_DETAIL),
        *_lens(200, 226, 90),
        _ell(294, 160, 9, 9, _shade(base, 0.4), LW_DETAIL),
        _rect(44, 106, 40, 18, GLASS, 3, LW_DETAIL),
    ]  # fmt: skip


def _dslr(paint: str, base: str) -> list[str]:
    return [
        _rect(292, 88, 56, 26, RUBBER, 6, LW_DETAIL),
        *_face("M120,122 L150,58 Q154,48 166,48 L246,48 Q258,48 262,58 L292,122 Z", paint, LW),
        _path("M164,96 L176,64 L236,64 L248,96 Z", _shade(base, 0.35), LW_DETAIL),
        *_face("M36,138 Q36,110 64,110 L350,110 Q374,110 374,136 L374,312 Q374,338 348,338 "
               "L60,338 Q22,338 24,300 Z", paint, LW),
        *_face("M30,176 Q92,150 104,206 Q110,260 98,338 L60,338 Q22,338 24,300 Z", RUBBER),
        _ell(66, 138, 15, 11, STEEL, LW_DETAIL),
        *_lens(228, 228, 100),
        _path(_ellipse_d(228, 228, 74, 74), "none", 3.5, stroke=RED),
        _rect(330, 130, 30, 14, _tint(base, 0.6), 3, LW_DETAIL),
    ]  # fmt: skip


def _waterproof(paint: str, base: str) -> list[str]:
    dark = _shade(base, 0.45)
    return [
        _path("M372,200 C396,232 392,330 340,372", "none", 9.0, stroke=dark),
        *_face(_rr(30, 84, 340, 246, 40), paint, LW),
        *(_rect(x, y, 66, 62, dark, 24, LW_DETAIL) for x in (22, 312) for y in (76, 276)),
        *(_ell(x, y, 9, 9, STEEL, LW_DETAIL) for x in (55, 345) for y in (107, 307)),
        *_face(_rr(112, 108, 176, 196, 32), _shade(base, 0.25)),
        *_lens(200, 212, 70),
        _rect(134, 118, 50, 20, GLOW, 5, LW_DETAIL),
        _path("M326,176 Q352,212 326,224 Q300,212 326,176 Z", "#7cc4e6", LW_DETAIL),
        _line("M48,170 L48,252 M62,170 L62,252 M76,170 L76,252", 4.0, stroke=dark),
    ]  # fmt: skip


def _retro(paint: str, base: str) -> list[str]:
    return [
        _ell(82, 82, 28, 12, STEEL, LW_DETAIL), _ell(318, 82, 28, 12, STEEL, LW_DETAIL),
        _rect(236, 72, 24, 18, STEEL, 4, LW_DETAIL),
        *_face(_rr(28, 86, 344, 246, 26), STEEL, LW),
        *_face("M28,148 L372,148 L372,290 L28,290 Z", paint, LW),
        *(_line(f"M{x},154 L{x},284", 1.4, stroke=_shade(base, 0.3)) for x in (44, 60, 76, 324, 340, 356)),
        _rect(48, 102, 60, 32, GLASS, 5, LW_DETAIL), _rect(54, 107, 26, 12, COAT, 2, 1.0),
        _ell(330, 118, 20, 20, GLOW, LW_DETAIL),
        *_lens(200, 220, 92, STEEL),
    ]  # fmt: skip


def _action(paint: str, base: str) -> list[str]:
    dark = _shade(base, 0.4)
    return [
        _rect(92, 44, 70, 22, RED, 7, LW_DETAIL),
        *_face("M168,336 L232,336 L240,374 L160,374 Z", RUBBER),
        *_face(_rr(46, 58, 308, 282, 40), paint, LW),
        *_face(_rr(190, 78, 144, 144, 26), dark),
        *_lens(262, 150, 62),
        _rect(70, 86, 100, 84, GLASS, 10, LW_DETAIL),
        _path("M80,156 L104,122 L122,142 L136,126 L160,156 Z", SCREEN, 1.0),
        *(_line(f"M74,{y} L326,{y}", 5.0, stroke=dark) for y in (244, 264, 284, 304)),
        _ell(120, 200, 8, 8, RED, 1.0),
    ]  # fmt: skip


def _instant(paint: str, base: str) -> list[str]:
    return [
        *_face("M70,72 Q72,44 100,44 L300,44 Q328,44 330,72 L356,230 L44,230 Z", paint, LW),
        *_face(_rr(34, 222, 332, 76, 16), _shade(base, 0.2), LW),
        *_lens(200, 144, 70, _tint(base, 0.4)),
        _rect(282, 66, 38, 34, GLOW, 5, LW_DETAIL), _rect(82, 66, 38, 34, GLASS, 5, LW_DETAIL),
        _ell(98, 180, 15, 15, RED, LW_DETAIL),
        _rect(86, 262, 228, 12, GLASS, 4, LW_DETAIL),
        _rect(100, 268, 200, 100, DIFFUSER, 2, LW),
        _rect(114, 270, 172, 74, SCREEN, 1, LW_DETAIL),
        _path("M114,344 L160,300 L196,328 L232,290 L286,344 Z", "#7fae6a", LW_DETAIL),
        _ell(140, 290, 9, 9, AMBER, 1.0),
    ]  # fmt: skip


CAMERAS = {
    "compact": _compact, "bridge": _bridge, "mirrorless": _mirrorless, "dslr": _dslr,
    "waterproof": _waterproof, "retro": _retro, "action": _action, "instant": _instant,
}  # fmt: skip


def camera(paint: str, fill: Fill, label: str | None, camera_style: str = "compact") -> list[str]:
    """A camera from the front, by ``camera_style``."""
    return _label(CAMERAS[camera_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Lenses
# --------------------------------------------------------------------------

#: Each lens as its rings from the front down to the mount: ``(half width, height, part)``.
LENSES = {
    "standard zoom": ((124, 62, "body"), (132, 78, "grip"), (120, 40, "body"), (126, 54, "grip"),
                      (112, 36, "body")),
    "telephoto": ((106, 92, "hood"), (88, 46, "body"), (96, 74, "grip"), (86, 62, "body"),
                  (92, 32, "collar"), (78, 24, "body")),
    "wide angle": ((160, 58, "hood"), (134, 50, "body"), (142, 58, "grip"), (116, 44, "body")),
    "macro": ((110, 40, "body"), (122, 118, "grip"), (110, 48, "scale"), (118, 40, "body")),
    "portrait": ((146, 46, "body"), (154, 98, "grip"), (142, 42, "scale"), (124, 32, "body")),
    "fisheye": ((134, 50, "body"), (142, 66, "grip"), (128, 58, "body")),
}  # fmt: skip


def camera_lens(paint: str, fill: Fill, label: str | None, lens_style: str = "standard zoom") -> list[str]:  # fmt: skip
    """A lens standing on its mount, its front glass up, by ``lens_style``."""
    rings = LENSES[lens_style]
    base, tall = fill.base, sum(h for _, h, _ in rings)
    bulge = 46.0 if lens_style == "fisheye" else 0.0
    top = 200 - (tall - bulge) / 2 + 6
    y, drawn = top, []
    for w, h, part in rings:
        tone = {"grip": RUBBER, "hood": _shade(base, 0.3), "collar": STEEL}.get(part, paint)
        lip = w * 0.16
        wall = (f"M{200 - w},{y:.1f} L{200 - w},{y + h:.1f} A{w},{lip:.1f} 0 0 0 {200 + w},{y + h:.1f} "
                f"L{200 + w},{y:.1f} A{w},{lip:.1f} 0 0 1 {200 - w},{y:.1f} Z")  # fmt: skip
        ring = [*_face(wall, tone, LW)]
        if part == "grip":
            for i in range(-6, 7):
                x = 200 + w * math.sin(i * math.pi / 14)
                sag = lip * math.cos(i * math.pi / 14)
                ring.append(_line(f"M{x:.1f},{y + sag + 7:.1f} L{x:.1f},{y + h + sag - 7:.1f}", 3.0,
                                  stroke="#6a6c74"))  # fmt: skip
        elif part == "scale":
            ring += [_line(f"M{200 + dx},{y + lip + 8:.1f} L{200 + dx},{y + lip + h - 14:.1f}", 3.0,
                           stroke=AMBER if dx == 0 else DIFFUSER) for dx in (-60, -30, 0, 30, 60)]  # fmt: skip
        drawn.append(ring)
        y += h
    # The mount first, then up to the front, so each ring's lower lip lies over the next one.
    mount = rings[-1][0] * 0.86
    out = _face(f"M{200 - mount:.1f},{y - 4:.1f} L{200 - mount:.1f},{y + 12:.1f} A{mount:.1f},{mount * 0.16:.1f} 0 0 0 "
                 f"{200 + mount:.1f},{y + 12:.1f} L{200 + mount:.1f},{y - 4:.1f} Z", STEEL)  # fmt: skip
    for ring in reversed(drawn):
        out += ring
    w = rings[0][0]
    lip = w * 0.16
    out.append(_ell(200, top, w, lip, _shade(base, 0.45), LW))
    if bulge:
        out += _face(f"M{200 - w * 0.86:.1f},{top:.1f} C{200 - w * 0.8:.1f},{top - bulge * 1.5:.1f} "
                     f"{200 + w * 0.8:.1f},{top - bulge * 1.5:.1f} {200 + w * 0.86:.1f},{top:.1f} "
                     f"A{w * 0.86:.1f},{lip * 0.8:.1f} 0 0 1 {200 - w * 0.86:.1f},{top:.1f} Z", COAT, LW)  # fmt: skip
        out.append(_highlight(f"M{200 - w * 0.56:.1f},{top - 18:.1f} Q{200 - w * 0.36:.1f},{top - 42:.1f} "
                              f"{200 - w * 0.04:.1f},{top - 44:.1f}", 6, 0.7))  # fmt: skip
    else:
        out += [_ell(200, top + 1, w * 0.84, lip * 0.78, GLASS, LW_DETAIL),
                _ell(200, top + 3, w * 0.5, lip * 0.44, COAT, 1.0),
                _highlight(f"M{200 - w * 0.62:.1f},{top - 1:.1f} Q{200 - w * 0.4:.1f},{top - lip * 0.5:.1f} "
                           f"{200 - w * 0.1:.1f},{top - lip * 0.52:.1f}", 3, 0.7)]  # fmt: skip
    return _label(out, label)


# --------------------------------------------------------------------------
# Studio flashes
# --------------------------------------------------------------------------


def _stand(top: float) -> list[str]:
    """The stand's pole and its three feet."""
    return [_rect(193, top, 14, 364 - top, STEEL, 2, LW_DETAIL),
            _line("M200,326 L118,368 M200,326 L282,368", 9.0),
            _line("M200,326 L118,368 M200,326 L282,368", 5.0, stroke=STEEL)]  # fmt: skip


def _softbox(paint: str, base: str) -> list[str]:
    return [
        *_face(_rr(42, 26, 316, 282, 18), paint, LW),
        _rect(66, 50, 268, 234, DIFFUSER, 8, LW_DETAIL),
        _ell(200, 167, 88, 78, GLOW, 0),
        _line("M66,50 L104,84 M334,50 L296,84 M66,284 L104,250 M334,284 L296,250", 1.6, stroke="#cfcabb"),
        *_face(_rr(164, 296, 72, 36, 8), _shade(base, 0.35)),
    ]  # fmt: skip


def _umbrella(paint: str, base: str) -> list[str]:
    rib = _shade(base, 0.35)
    canopy = "M22,214 C30,90 110,26 200,26 C290,26 370,90 378,214 Q348,188 319,214 Q289,188 259,214 Q229,188 200,214 Q171,188 141,214 Q111,188 81,214 Q52,188 22,214 Z"
    return [
        *_face(canopy, paint, LW),
        *(_line(d, 2.4, stroke=rib) for d in (
            "M200,26 C130,60 90,130 81,212", "M200,26 C164,80 144,140 141,212",
            "M200,26 L200,212", "M200,26 C236,80 256,140 259,212", "M200,26 C270,60 310,130 319,212")),
        _line("M200,206 L200,250", 6.0, stroke=STEEL),
        *_face(_rr(120, 236, 160, 78, 14), RUBBER, LW),
        _path("M120,240 L92,226 L92,324 L120,310 Z", STEEL, LW),
        _ell(92, 275, 12, 49, GLOW, LW_DETAIL),
        _rect(214, 252, 48, 24, SCREEN, 4, LW_DETAIL), _ell(238, 294, 9, 9, paint, LW_DETAIL),
    ]  # fmt: skip


def _beauty_dish(paint: str, base: str) -> list[str]:
    return [
        *_face(_rr(162, 292, 76, 40, 8), RUBBER),
        *_face(_ellipse_d(200, 168, 150, 146), paint, LW),
        _ell(200, 168, 126, 122, STEEL, LW_DETAIL), _ell(200, 168, 100, 97, DIFFUSER, LW_DETAIL),
        _ell(200, 168, 74, 72, GLOW, 0),
        *_face(_ellipse_d(200, 168, 42, 41), _shade(base, 0.25)),
        _line("M200,127 L200,46 M165,190 L96,234 M235,190 L304,234", 4.0, stroke=RUBBER),
        _highlight("M70,130 Q92,66 152,42", 6, 0.55),
    ]  # fmt: skip


def _barn_doors(paint: str, base: str) -> list[str]:
    return [
        *_face(_rr(162, 288, 76, 46, 8), RUBBER),
        *_face("M118,92 L282,92 L322,24 L78,24 Z", paint, LW),
        *_face("M118,246 L282,246 L318,306 L82,306 Z", paint, LW),
        *_face("M116,94 L116,244 L34,290 L34,48 Z", _shade(base, 0.18), LW),
        *_face("M284,94 L284,244 L366,290 L366,48 Z", _shade(base, 0.18), LW),
        *_face(_rr(106, 82, 188, 174, 14), RUBBER, LW),
        _ell(200, 169, 76, 76, STEEL, LW_DETAIL), _ell(200, 169, 60, 60, GLOW, LW_DETAIL),
        _path(_ellipse_d(200, 169, 34, 34), "none", 7.0, stroke=AMBER),
    ]  # fmt: skip


HEADS = {
    "softbox": _softbox, "umbrella": _umbrella, "beauty dish": _beauty_dish,
    "barn doors": _barn_doors,
}  # fmt: skip


def studio_flash(paint: str, fill: Fill, label: str | None, flash_head: str = "softbox") -> list[str]:
    """A studio flash on its stand, by ``flash_head``."""
    return _label([*_stand(300), *HEADS[flash_head](paint, fill.base)], label)


# --------------------------------------------------------------------------
# Smartphone video kits
# --------------------------------------------------------------------------


def _mic(x: float, y: float, paint: str) -> list[str]:
    """A short microphone in its foam cover, standing on ``y``."""
    return [_rect(x - 9, y - 22, 18, 24, RUBBER, 3, LW_DETAIL),
            *_face(_rr(x - 21, y - 80, 42, 62, 20), paint, LW_DETAIL)]  # fmt: skip


def _lamp(x: float, y: float, w: float = 92) -> list[str]:
    """A flat video light standing on ``y``."""
    dots = [_ell(x - w / 2 + 16 + i * (w - 32) / 4, y - 56 + j * 16, 4, 4, AMBER, 0.8)
            for i in range(5) for j in range(3)]  # fmt: skip
    return [_rect(x - 7, y - 20, 14, 22, RUBBER, 2, LW_DETAIL),
            _rect(x - w / 2 - 5, y - 74, w + 10, 58, RUBBER, 8, LW),
            _rect(x - w / 2 + 3, y - 66, w - 6, 42, GLOW, 4, LW_DETAIL), *dots]  # fmt: skip


def _tripod(paint: str, base: str) -> list[str]:
    return [
        *_face("M178,250 L206,250 L128,374 L92,374 Z", paint, LW),
        *_face("M222,250 L194,250 L272,374 L308,374 Z", paint, LW),
        *_face("M184,250 L216,250 L214,378 L186,378 Z", _shade(base, 0.2), LW),
        *_face(_rr(150, 216, 100, 50, 14), paint, LW),
        *_mic(120, 100, paint), *_lamp(252, 100, 110),
        *_phone(38, 96, 324, 128),
        *_face(_rr(28, 132, 24, 56, 8), paint), *_face(_rr(348, 132, 24, 56, 8), paint),
    ]  # fmt: skip


def _hand_grip(paint: str, base: str) -> list[str]:
    return [
        *_mic(112, 104, paint), *_lamp(246, 104, 116),
        *_face(_rr(24, 100, 352, 176, 30), paint, LW),
        *_face(_rr(26, 132, 62, 232, 28), _shade(base, 0.2), LW),
        *_face(_rr(312, 132, 62, 232, 28), _shade(base, 0.2), LW),
        *(_line(f"M{x},{y} L{x + 34},{y}", 4.0, stroke=_shade(base, 0.45))
          for x in (40, 326) for y in (296, 312, 328)),
        *_phone(76, 118, 248, 138),
        _ell(343, 162, 12, 12, RED, LW_DETAIL),
    ]  # fmt: skip


def _ring_light(paint: str, base: str) -> list[str]:
    return [
        *_face(_rr(186, 300, 28, 58, 4), paint, LW),
        *_face("M108,376 Q112,346 200,344 Q288,346 292,376 Z", paint, LW),
        *_face(_ellipse_d(200, 170, 150, 150), paint, LW),
        _ell(200, 170, 138, 138, GLOW, LW_DETAIL), _ell(200, 170, 104, 104, _shade(base, 0.25), LW_DETAIL),
        _ell(200, 170, 96, 96, "#eef1f4", LW_DETAIL),
        *_phone(116, 126, 168, 92),
        *_face(_rr(178, 214, 44, 58, 8), _shade(base, 0.2)),
        *_mic(328, 372, paint), _rect(300, 364, 56, 12, RUBBER, 5, LW_DETAIL),
    ]  # fmt: skip


def _desk_arm(paint: str, base: str) -> list[str]:
    return [
        *_face(_rr(24, 334, 352, 38, 14), paint, LW),
        *_face("M66,338 L88,338 L120,208 L98,202 Z", _shade(base, 0.2), LW),
        *_face("M98,190 L122,206 L210,140 L194,120 Z", paint, LW),
        _ell(109, 201, 20, 20, STEEL, LW),
        *_lamp(226, 98, 128),
        *_phone(92, 92, 280, 146),
        *_face(_rr(210, 226, 60, 30, 8), paint),
        *_mic(180, 338, paint), *_face(_rr(238, 268, 112, 70, 12), RUBBER, LW),
        _rect(252, 280, 58, 28, SCREEN, 4, LW_DETAIL), _ell(330, 294, 10, 10, paint, LW_DETAIL),
    ]  # fmt: skip


KITS = {"tripod": _tripod, "hand grip": _hand_grip, "ring light": _ring_light, "desk arm": _desk_arm}


def phone_video_kit(paint: str, fill: Fill, label: str | None, video_kit_style: str = "tripod") -> list[str]:  # fmt: skip
    """A phone set up to film, with a light and a microphone, by ``video_kit_style``."""
    return _label(KITS[video_kit_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Follow focus units
# --------------------------------------------------------------------------


def _rods() -> list[str]:
    """The two rods the unit slides along."""
    return [_rect(18, y, 364, 18, STEEL, 9, LW_DETAIL) for y in (312, 344)]


def _knob(cx: float, cy: float, r: float, paint: str) -> list[str]:
    """A hand wheel: its ribbed rim in the color and its white marking disk."""
    ticks = [(math.cos(math.radians(d)), math.sin(math.radians(d))) for d in range(-210, 31, 30)]
    return [
        *_gear(cx, cy, r, paint, 24),
        _ell(cx, cy, r * 0.76, r * 0.76, DIFFUSER, LW_DETAIL),
        *(_line(f"M{cx + c * r * 0.56:.1f},{cy + s * r * 0.56:.1f} L{cx + c * r * 0.7:.1f},{cy + s * r * 0.7:.1f}", 3.0)
          for c, s in ticks),
        _ell(cx, cy, r * 0.42, r * 0.42, RUBBER, LW_DETAIL), _ell(cx, cy, r * 0.13, r * 0.13, STEEL, LW_DETAIL),
        _highlight(f"M{cx - r * 0.3:.1f},{cy - r * 0.08:.1f} Q{cx - r * 0.24:.1f},{cy - r * 0.28:.1f} "
                   f"{cx - r * 0.04:.1f},{cy - r * 0.31:.1f}", 4, 0.6),
    ]  # fmt: skip


def _clamp(paint: str, x: float = 132, w: float = 136) -> list[str]:
    return [*_face(_rr(x, 250, w, 126, 14), paint, LW),
            *(_ell(x + w / 2, y, 8, 8, STEEL, LW_DETAIL) for y in (321, 353))]  # fmt: skip


def _single(paint: str, base: str) -> list[str]:
    return [
        *_rods(), *_clamp(_shade(base, 0.3)), *_gear(308, 92, 66, RUBBER),
        _ell(308, 92, 24, 24, STEEL, LW_DETAIL),
        *_face("M150,216 L262,66 L330,118 L240,262 Z", _shade(base, 0.3), LW),
        _ell(300, 98, 12, 12, STEEL, LW_DETAIL), *_knob(168, 178, 134, paint),
    ]  # fmt: skip


def _dual(paint: str, base: str) -> list[str]:
    return [
        *_rods(), *_clamp(_shade(base, 0.3)), *_gear(200, 78, 58, RUBBER),
        *_face(_rr(150, 70, 100, 200, 16), _shade(base, 0.3), LW),
        _ell(200, 100, 15, 15, STEEL, LW_DETAIL),
        *_knob(108, 206, 92, paint), *_knob(292, 206, 92, paint),
    ]  # fmt: skip


def _crank(paint: str, base: str) -> list[str]:
    return [
        *_rods(), *_clamp(_shade(base, 0.3)), *_gear(88, 96, 62, RUBBER),
        *_face("M66,118 L112,62 L272,176 L208,266 Z", _shade(base, 0.3), LW),
        _ell(92, 96, 12, 12, STEEL, LW_DETAIL), *_knob(214, 196, 120, paint),
        *_face("M198,186 L226,206 L344,78 L318,56 Z", STEEL, LW),
        *_face(_rr(306, 22, 58, 86, 24), RUBBER, LW),
    ]  # fmt: skip


def _wireless(paint: str, base: str) -> list[str]:
    return [
        _line("M88,66 L88,24", 8.0), _line("M88,64 L88,26", 4.0, stroke=RUBBER),
        *_face(_rr(40, 58, 190, 316, 30), paint, LW),
        _rect(64, 82, 142, 62, GLASS, 8, LW_DETAIL), _rect(74, 92, 122, 42, SCREEN, 4, 1.0),
        _line("M84,122 L120,104 L150,118 L186,100", 3.0, stroke=RED),
        *_knob(135, 226, 74, _shade(base, 0.3)),
        _ell(92, 334, 13, 13, RED, LW_DETAIL), _ell(135, 334, 13, 13, STEEL, LW_DETAIL),
        _ell(178, 334, 13, 13, STEEL, LW_DETAIL),
        *_gear(312, 116, 66, RUBBER), _ell(312, 116, 24, 24, STEEL, LW_DETAIL),
        *_face(_rr(254, 158, 116, 214, 20), paint, LW),
        _rect(272, 182, 80, 40, _shade(base, 0.3), 6, LW_DETAIL),
        _ell(312, 256, 9, 9, "#2fbf71", LW_DETAIL), _rect(286, 300, 52, 52, STEEL, 8, LW_DETAIL),
    ]  # fmt: skip


FOCUSERS = {
    "single wheel": _single, "dual wheel": _dual, "hand crank": _crank, "wireless": _wireless,
}  # fmt: skip


def follow_focus(paint: str, fill: Fill, label: str | None, follow_focus_style: str = "single wheel") -> list[str]:  # fmt: skip
    """A follow focus unit, by ``follow_focus_style``."""
    return _label(FOCUSERS[follow_focus_style](paint, fill.base), label)


SHAPES = {
    "camera": camera,
    "camera_lens": camera_lens,
    "studio_flash": studio_flash,
    "phone_video_kit": phone_video_kit,
    "follow_focus": follow_focus,
}
register(SHAPES)
