"""Device cases and stands for the retail drawing kit (gen#1450).

=====================  ============================================  ==================================
shape                  draws                                         params
=====================  ============================================  ==================================
tablet_case            a tablet case, by ``tablet_case_style`` a     tablet_case_style (:data:`TABLET_CASES`)
                       closed folio, a rugged back with its
                       kickstand, an open keyboard case or a kids'
                       foam case with its handle
earbud_case            an earbud charging case in its cover, by      earbud_case_style (:data:`EARBUD_CASES`)
                       ``earbud_case_style`` a silicone skin with a
                       clip, a hard shell or a zip pouch
watch_case             a square smartwatch in its case, by           watch_case_style (:data:`WATCH_CASES`)
                       ``watch_case_style`` an open bumper, a cover
                       with a glass front or a rugged case with its
                       own band
phone_stand            a phone stand holding a phone, by             phone_stand_style (:data:`PHONE_STANDS`)
                       ``phone_stand_style`` a folding plate, an
                       arm on a weighted base or a solid wedge
watch_stand            a smartwatch stand holding a watch, by        watch_stand_style (:data:`WATCH_STANDS`)
                       ``watch_stand_style`` an upright, a base
                       with a phone rest or a low bedside pod
ring_holder            a phone ring holder from the front, by        ring_style (:data:`RING_HOLDERS`)
                       ``ring_style`` a round or square pad with
                       its ring, or a magnetic ring
=====================  ============================================  ==================================

Each param's values are the lower-cased attribute values of the spec rows. The product takes the
record's color; the phone, the watch, its screen and its strap keep their own, so the picture
shows which part is for sale.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit
from synthetic_ecommerce_data.domains.retail.kit import LW, LW_DETAIL, _line, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse_d, _rr
from synthetic_ecommerce_data.domains.retail.kit_audio import _face, _poly
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

SCREEN = "#2b2e36"
GLASS = "#5d6b7e"
DEVICE = "#c9ccd2"
STRAP = "#6b6e75"
METAL = "#b9bdc4"


def _screen(x: float, y: float, w: float, h: float, r: float) -> list[str]:
    """A dark screen with a pale reflection across one corner."""
    return [
        _path(_rr(x, y, w, h, r), SCREEN, LW_DETAIL),
        _path(f"M{x + w * 0.55:.0f},{y + 4} L{x + w - 4},{y + 4} L{x + w - 4},{y + h * 0.35:.0f} Z", _tint(SCREEN, 0.25), 0),
    ]


# --------------------------------------------------------------------------
# Tablet cases
# --------------------------------------------------------------------------


def _folio_tablet(paint: str, base: str) -> list[str]:
    """A closed folio from the front: its cover folds in three strips along the long side."""
    return [
        _path(_rr(62, 16, 284, 362, 22), _shade(base, 0.3), LW),
        *_face(_rr(56, 12, 280, 362, 20), paint, LW),
        _line("M150,12 v362 M244,12 v362", 3.0, stroke=_shade(base, 0.3)),
        _rect(70, 26, 40, 40, SCREEN, 10, LW_DETAIL),
        kit._gloss_arc((84, 340), (78, 200), (90, 80), 8, 0.5),
    ]


def _rugged_tablet(paint: str, base: str) -> list[str]:
    """A rugged back with thick corner bumpers and a kickstand folded into it."""
    dark = _shade(base, 0.3)
    return [
        *_face(_rr(48, 14, 304, 372, 44), paint, LW),
        *[_ell(x, y, 38, 38, dark, LW) for x in (70, 330) for y in (44, 356)],
        _path(_rr(84, 60, 232, 280, 18), _tint(base, 0.15), LW_DETAIL),
        _path(_rr(120, 150, 160, 120, 12), dark, LW_DETAIL),
        _line("M120,250 h160", 3.0, stroke=_shade(base, 0.5)),
        _rect(94, 72, 38, 38, SCREEN, 10, LW_DETAIL),
    ]


def _keyboard_tablet(paint: str, base: str) -> list[str]:
    """An open case: the tablet stands in its cover above the keyboard."""
    keys = " ".join(f"M{x},{y} h18" for y in range(276, 352, 22) for x in range(62, 340, 26))
    return [
        *_face(_rr(40, 14, 320, 222, 16), paint, LW),
        *_screen(58, 30, 284, 190, 8),
        *_face(_poly((40, 236), (360, 236), (390, 380), (10, 380)), paint, LW),
        _line(keys, 12.0, stroke=_shade(base, 0.45)),
        _line("M150,366 h100", 6.0, stroke=_shade(base, 0.3)),
    ]


def _kids_tablet(paint: str, base: str) -> list[str]:
    """A thick foam case with a handle over the top that also props it up."""
    return [
        _path("M96,96 L96,58 Q96,14 140,14 L260,14 Q304,14 304,58 L304,96 L262,96 L262,62 Q262,52 252,52 L148,52 Q138,52 138,62 L138,96 Z", paint, LW),
        *_face(_rr(28, 86, 344, 300, 60), paint, LW),
        *_screen(80, 132, 240, 206, 10),
        *[_ell(x, 360, 12, 6, _shade(base, 0.3), LW_DETAIL) for x in (120, 200, 280)],
    ]


TABLET_CASES = {
    "folio": _folio_tablet, "rugged": _rugged_tablet, "keyboard": _keyboard_tablet,
    "kids": _kids_tablet,
}  # fmt: skip


def tablet_case(
    paint: str, fill: kit.Fill, label: str | None, tablet_case_style: str = "folio"
) -> list[str]:
    """A tablet case, by ``tablet_case_style``."""
    return _label(TABLET_CASES[tablet_case_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Earbud cases
# --------------------------------------------------------------------------


def _clip(cx: float, cy: float) -> list[str]:
    """A metal carabiner hanging from the case's loop."""
    return [
        _path(f"M{cx - 26},{cy} a26,34 0 1 1 52,0 v28 a26,26 0 0 1 -52,0 Z", "none", 10.0, stroke=METAL),
        _line(f"M{cx - 26},{cy + 2} l18,30", 6.0, stroke=_shade(METAL, 0.3)),
    ]


def _silicone_buds(paint: str, base: str) -> list[str]:
    """A soft skin with rounded corners, its lid seam, its light and a clip on top."""
    return [
        *_clip(200, 44),
        *_face(_rr(34, 92, 332, 290, 110), paint, LW),
        _line("M40,196 h320", 3.0, stroke=_shade(base, 0.35)),
        _ell(200, 252, 9, 9, _tint(base, 0.6), LW_DETAIL),
        kit._gloss_arc((70, 300), (62, 200), (110, 120), 8, 0.5),
    ]


def _hard_buds(paint: str, base: str) -> list[str]:
    """A hard shell in two halves, square-cornered, with its hinge and its lanyard hole."""
    dark = _shade(base, 0.3)
    return [
        *_face(_rr(30, 40, 340, 150, 40), paint, LW),
        *_face(_rr(30, 184, 340, 196, 40), _shade(base, 0.08), LW),
        _path(_rr(176, 176, 48, 18, 6), dark, LW_DETAIL),
        _ell(330, 80, 14, 14, _tint(base, 0.7), LW_DETAIL),
        _line("M60,206 h280", 2.0, stroke=dark),
        kit._gloss_arc((60, 160), (60, 90), (110, 60), 8, 0.6),
    ]


def _pouch_buds(paint: str, base: str) -> list[str]:
    """A padded zip pouch with the zip round its top and a puller."""
    zip_line = "M40,150 Q200,60 360,150"
    return [
        *_face("M30,160 Q200,40 370,160 L370,330 Q370,380 320,380 L80,380 Q30,380 30,330 Z", paint, LW),
        _line(zip_line, 12.0, stroke=_shade(base, 0.45)),
        _line(zip_line, 3.0, ' stroke-dasharray="4 4"', _tint(base, 0.5)),
        _rect(300, 112, 22, 56, METAL, 6, LW_DETAIL),
        _line("M60,350 h280", 2.0, ' stroke-dasharray="6 5"', _tint(base, 0.5)),
    ]


EARBUD_CASES = {"silicone": _silicone_buds, "hard shell": _hard_buds, "pouch": _pouch_buds}


def earbud_case(
    paint: str, fill: kit.Fill, label: str | None, earbud_case_style: str = "silicone"
) -> list[str]:
    """An earbud case, by ``earbud_case_style``."""
    return _label(EARBUD_CASES[earbud_case_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Smartwatch cases
# --------------------------------------------------------------------------


def _straps(w: float) -> list[str]:
    """The watch's own strap above and below the case, in its own grey."""
    x = 200 - w / 2
    return [_rect(x, 0, w, 120, STRAP, 14, LW), _rect(x, 280, w, 120, STRAP, 14, LW)]


def _bumper_watch(paint: str, base: str) -> list[str]:
    """A thin frame round the watch's edge, the whole screen open."""
    return [
        *_straps(170),
        *_face(_rr(50, 40, 300, 320, 70), paint, LW),
        *_screen(80, 70, 240, 260, 48),
        _rect(342, 150, 20, 60, _shade(base, 0.3), 6, LW_DETAIL),
    ]


def _cover_watch(paint: str, base: str) -> list[str]:
    """A hard case whose glass front lies over the screen, with its raised lip."""
    return [
        *_straps(170),
        *_face(_rr(46, 36, 308, 328, 64), paint, LW),
        _path(_rr(72, 62, 256, 276, 46), GLASS, LW_DETAIL),
        _path(_rr(84, 74, 232, 252, 38), SCREEN, LW_DETAIL, ' fill-opacity="0.8"'),
        _line("M110,300 L290,100 M150,320 L310,150", 10.0, ' stroke-opacity="0.35"', "#ffffff"),
    ]


def _rugged_watch(paint: str, base: str) -> list[str]:
    """A thick case with corner guards and screws, its band made in one with it."""
    dark = _shade(base, 0.3)
    return [
        _rect(126, 0, 148, 400, paint, 16, LW),
        _line("M140,20 h120 M140,46 h120 M140,354 h120 M140,380 h120", 4.0, stroke=dark),
        *_face(_rr(36, 64, 328, 272, 40), paint, LW),
        *[_ell(x, y, 12, 12, METAL, LW_DETAIL) for x in (64, 336) for y in (92, 308)],
        *_screen(92, 96, 216, 208, 30),
    ]


WATCH_CASES = {"bumper": _bumper_watch, "screen cover": _cover_watch, "rugged": _rugged_watch}


def watch_case(
    paint: str, fill: kit.Fill, label: str | None, watch_case_style: str = "bumper"
) -> list[str]:
    """A square smartwatch in its case, by ``watch_case_style``."""
    return _label(WATCH_CASES[watch_case_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Phone stands
# --------------------------------------------------------------------------


def _phone(points: tuple[tuple[float, float], ...]) -> list[str]:
    """A phone, its four corners given, its screen a little inside them."""
    mx = sum(x for x, _ in points) / 4
    my = sum(y for _, y in points) / 4
    inset = _poly(*((x * 0.88 + mx * 0.12, y * 0.9 + my * 0.1) for x, y in points))
    return [_path(_poly(*points), DEVICE, LW), _path(inset, SCREEN, LW_DETAIL)]


def _folding_stand(paint: str, base: str) -> list[str]:
    """A folding stand from the front: its leg behind the phone, a lip under it, a wide foot."""
    dark = _shade(base, 0.3)
    return [
        *_face(_poly((150, 120), (250, 120), (330, 330), (70, 330)), dark, LW),
        *_phone(((96, 14), (304, 14), (316, 318), (84, 318))),
        *_face(_rr(60, 296, 280, 44, 12), paint, LW),
        *_face(_poly((40, 340), (360, 340), (392, 390), (8, 390)), paint, LW),
        _line("M60,352 h280", 3.0, stroke=dark),
    ]


def _arm_stand(paint: str, base: str) -> list[str]:
    """A weighted round base, a bending arm and a sprung cradle holding a phone on its side."""
    return [
        _ell(200, 360, 150, 30, _shade(base, 0.2), LW),
        *_face(_rr(60, 320, 280, 40, 20), paint, LW),
        _line("M200,330 C200,260 120,250 160,200", 22.0 + 2 * LW),
        _line("M200,330 C200,260 120,250 160,200", 22.0, stroke=paint),
        *_phone(((20, 40), (380, 40), (380, 200), (20, 200))),
        *_face(_rr(10, 30, 30, 180, 10), paint, LW),
        *_face(_rr(360, 30, 30, 180, 10), paint, LW),
    ]


def _weighted_stand(paint: str, base: str) -> list[str]:
    """A heavy wedge in three quarter view with the phone standing in its slot."""
    return [
        *_phone(((150, 20), (290, 20), (300, 300), (140, 300))),
        *_face(_poly((30, 250), (300, 250), (370, 300), (370, 390), (30, 390)), paint, LW),
        _path(_poly((300, 250), (370, 300), (370, 390), (300, 390)), _shade(base, 0.25), LW),
        _path(_rr(120, 262, 170, 14, 6), _shade(base, 0.5), LW_DETAIL),
        kit._gloss_arc((50, 370), (48, 320), (70, 268), 8, 0.5),
    ]


PHONE_STANDS = {"folding": _folding_stand, "adjustable": _arm_stand, "weighted": _weighted_stand}


def phone_stand(
    paint: str, fill: kit.Fill, label: str | None, phone_stand_style: str = "folding"
) -> list[str]:
    """A phone stand holding a phone, by ``phone_stand_style``."""
    return _label(PHONE_STANDS[phone_stand_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Smartwatch stands
# --------------------------------------------------------------------------


def _watch_on_side(cx: float, cy: float, r: float) -> list[str]:
    """A watch on its side, face to the viewer, its strap opened out flat behind it."""
    return [
        _rect(cx - r * 1.7, cy - r * 0.45, r * 3.4, r * 0.9, STRAP, r * 0.3, LW_DETAIL),
        _path(_rr(cx - r, cy - r, 2 * r, 2 * r, r * 0.3), DEVICE, LW),
        *_screen(cx - r * 0.8, cy - r * 0.8, r * 1.6, r * 1.6, r * 0.22),
    ]


def _upright_stand(paint: str, base: str) -> list[str]:
    """A slim upright on a wide foot, the watch hung on the charging puck in its face."""
    return [
        *_face(_rr(30, 330, 340, 56, 24), paint, LW),
        *_face(_rr(110, 20, 180, 330, 80), paint, LW),
        _ell(200, 140, 46, 46, _shade(base, 0.25), LW_DETAIL),
        *_watch_on_side(200, 160, 62),
    ]


def _two_device_stand(paint: str, base: str) -> list[str]:
    """A base with a leaning phone rest in front and a post for the watch behind."""
    return [
        *_face(_rr(14, 320, 372, 66, 20), paint, LW),
        *_face(_rr(270, 60, 70, 270, 30), paint, LW),
        *_watch_on_side(305, 110, 44),
        *_face(_poly((40, 330), (200, 330), (230, 64), (110, 40)), _shade(base, 0.12), LW),
        *_phone(((62, 300), (192, 300), (216, 80), (116, 62))),
    ]


def _bedside_stand(paint: str, base: str) -> list[str]:
    """A low round pod for a night table, the watch lying on its side on top as a clock."""
    return [
        *_face("M14,388 C14,220 386,220 386,388 Z", paint, LW),
        _ell(200, 388, 186, 10, _shade(base, 0.3), LW_DETAIL),
        *_watch_on_side(200, 170, 110),
    ]


WATCH_STANDS = {
    "upright": _upright_stand, "two-device": _two_device_stand, "bedside": _bedside_stand,
}  # fmt: skip


def watch_stand(
    paint: str, fill: kit.Fill, label: str | None, watch_stand_style: str = "upright"
) -> list[str]:
    """A smartwatch stand holding a watch, by ``watch_stand_style``."""
    return _label(WATCH_STANDS[watch_stand_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Phone ring holders
# --------------------------------------------------------------------------


def _ring(cx: float, cy: float, r: float, paint: str, base: str) -> list[str]:
    """The finger ring, swung out below its hinge."""
    d = _ellipse_d(cx, cy, r, r, 1)
    return [_line(d, 34.0 + 2 * LW), _line(d, 34.0, stroke=paint), _line(d, 4.0, stroke=_tint(base, 0.5))]


def _round_ring(paint: str, base: str) -> list[str]:
    return [
        *_face(_ellipse_d(200, 160, 150, 150, 1), paint, LW),
        _ell(200, 160, 40, 40, _shade(base, 0.3), LW_DETAIL),
        *_ring(200, 250, 120, paint, base),
    ]


def _square_ring(paint: str, base: str) -> list[str]:
    """A square pad; the ring also props the phone up, so it stands a little open."""
    return [
        *_face(_rr(40, 10, 320, 300, 40), paint, LW),
        _rect(150, 130, 100, 40, _shade(base, 0.3), 10, LW_DETAIL),
        *_ring(200, 270, 110, paint, base),
    ]


def _magnetic_ring(paint: str, base: str) -> list[str]:
    """A flat ring round a magnet disc, its fold-out ring lying open below."""
    return [
        _ell(200, 150, 170, 140, paint, LW),
        _ell(200, 150, 110, 90, _shade(base, 0.35), LW_DETAIL),
        _ell(200, 150, 60, 50, METAL, LW_DETAIL),
        *_ring(200, 300, 80, paint, base),
    ]


RING_HOLDERS = {"round": _round_ring, "square": _square_ring, "magnetic": _magnetic_ring}


def ring_holder(
    paint: str, fill: kit.Fill, label: str | None, ring_style: str = "round"
) -> list[str]:
    """A phone ring holder from the front, by ``ring_style``."""
    return _label(RING_HOLDERS[ring_style](paint, fill.base), label)


SHAPES = {
    "tablet_case": tablet_case,
    "earbud_case": earbud_case,
    "watch_case": watch_case,
    "phone_stand": phone_stand,
    "watch_stand": watch_stand,
    "ring_holder": ring_holder,
}
kit.register(SHAPES)
