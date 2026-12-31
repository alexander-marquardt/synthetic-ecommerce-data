"""Drives, graphics cards, single-board computers and mouse pads for the retail drawing kit (gen#1450).

=====================  ============================================  ==============================
shape                  draws                                         params
=====================  ============================================  ==============================
hard_drive             a hard drive, by ``drive_style`` an external  drive_style (:data:`HARD_DRIVES`)
                       case (portable, desktop, rugged) or a bare
                       internal drive (3.5-inch, 2.5-inch)
solid_state_drive      a solid state drive, by ``ssd_style`` an      ssd_style (:data:`SSDS`)
                       M.2 stick with its heatsink, a 2.5-inch
                       case or a portable one with its cable
flash_drive            a USB flash drive, by ``flash_style`` its     flash_style (:data:`FLASH_DRIVES`)
                       cap, swivel cover, slider or key ring
disc_drive             a disc drive in three quarter view, by        disc_drive_style (:data:`DISC_DRIVES`)
                       ``disc_drive_style`` a slim DVD case, a
                       Blu-ray case with its tray out, or a bare
                       internal drive
graphics_card          a graphics card from the side, by             card_style (:data:`CARDS`)
                       ``card_style`` its fans and its height, or
                       the external enclosure that holds one
single_board           a bare board from above, by ``board_style``   board_style (:data:`BOARDS`)
                       its size and its ports, or in its case
mouse_pad              a mouse pad from above, by ``pad_style`` its  pad_style (:data:`PADS`)
                       outline and its wrist rest
=====================  ============================================  ==============================

Each param's values are the lower-cased attribute values of the spec rows. The product takes the
record's color; the circuit boards, the chips, the gold contacts and the metal keep their own.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit
from synthetic_ecommerce_data.domains.retail.kit import LW, LW_DETAIL, _line, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_audio import _face, _poly, _rr
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

STEEL = "#c3c7cd"
BOARD = "#2f7a45"
CHIP = "#2d2d33"
GOLD = "#d8b56a"
PORT = "#4a4c52"
LED = "#7fd6ff"
DISC = "#dfe3ea"


def _chip(x: float, y: float, w: float, h: float) -> list[str]:
    """A black chip with its pins on two sides."""
    pins = " ".join(
        f"M{x + i:.0f},{y - 6} v6 M{x + i:.0f},{y + h} v6" for i in range(8, int(w) - 4, 10)
    )
    return [_line(pins, 2.0, stroke=GOLD), _rect(x, y, w, h, CHIP, 3, LW_DETAIL)]


def _port(x: float, y: float, w: float, h: float) -> str:
    return _rect(x, y, w, h, PORT, 2, LW_DETAIL)


# --------------------------------------------------------------------------
# Hard drives
# --------------------------------------------------------------------------


def _cable(d: str) -> list[str]:
    """A black USB cable, ``d`` its run, ending in a plug drawn by the caller."""
    return [_line(d, 14 + 2 * LW), _line(d, 14, stroke=CHIP)]


def _portable_hdd(paint: str, base: str) -> list[str]:
    """A slim case with a light on top and its cable curled below."""
    return [
        *_cable("M200,332 C200,370 300,372 330,350"),
        _rect(318, 330, 46, 30, STEEL, 4),
        *_face(_rr(70, 28, 260, 310, 34), paint, LW),
        _path(_rr(92, 50, 216, 266, 22), _shade(base, 0.08), LW_DETAIL),
        _line(
            " ".join(f"M110,{y} h180" for y in range(232, 300, 12)), 2.0, stroke=_shade(base, 0.25)
        ),
        _ell(200, 80, 7, 7, LED, LW_DETAIL),
        _port(182, 322, 36, 12),
        kit._gloss_arc((96, 290), (90, 170), (104, 64), 8, 0.6),
    ]


def _desktop_hdd(paint: str, base: str) -> list[str]:
    """A tall case on a foot, with a grille and a power button."""
    dark = _shade(base, 0.35)
    return [
        _path(_rr(60, 336, 280, 28, 10), dark, LW),
        *_face(_rr(84, 24, 232, 320, 16), paint, LW),
        _path(_poly((316, 40), (348, 60), (348, 336), (316, 344)), _shade(base, 0.22), LW),
        _line(" ".join(f"M{x},64 v220" for x in range(118, 290, 16)), 3.0, stroke=dark),
        _ell(200, 312, 12, 12, dark, LW_DETAIL),
        _ell(200, 312, 5, 5, LED, 1.0),
        kit._gloss_arc((104, 300), (98, 180), (106, 44), 7, 0.5),
    ]


def _rugged_hdd(paint: str, base: str) -> list[str]:
    """A dark case inside a thick rubber bumper, its short cable wrapped around the edge."""
    return [
        *_face(_rr(36, 28, 328, 334, 64), paint, LW),
        _path(_rr(84, 74, 232, 242, 26), _shade(base, 0.7), LW),
        _line(
            "M84,180 C60,180 52,200 52,230 L52,300 C52,330 70,346 110,346 L240,346", 10, stroke=CHIP
        ),
        _ell(200, 110, 8, 8, LED, LW_DETAIL),
        _line(
            " ".join(f"M{x},140 v140" for x in range(120, 290, 28)), 3.0, stroke=_shade(base, 0.85)
        ),
        kit._gloss_arc((60, 300), (48, 180), (80, 60), 10, 0.5),
    ]


def _bare_drive_screws(x0: float, y0: float, x1: float, y1: float) -> list[str]:
    return [_ell(x, y, 7, 7, STEEL, LW_DETAIL) for x in (x0, x1) for y in (y0, y1)]


def _internal_35(paint: str, base: str) -> list[str]:
    """A 3.5-inch desktop drive from above: its metal cover, its label and its connector edge."""
    return [
        *_face(_rr(48, 28, 304, 334, 10), paint, LW),
        _rect(80, 58, 240, 150, "#f4f1ea", 4, LW_DETAIL),
        _line(
            "M98,84 h150 M98,108 h204 M98,132 h120 M98,156 h180 M98,180 h96",
            4.0,
            stroke=_shade(base, 0.4),
        ),
        _ell(200, 286, 62, 62, _tint(base, 0.25), LW_DETAIL),
        _ell(200, 286, 14, 14, STEEL, LW_DETAIL),
        _rect(96, 346, 120, 16, CHIP, 2, LW_DETAIL),
        _rect(228, 346, 70, 16, CHIP, 2, LW_DETAIL),
        *_bare_drive_screws(66, 46, 334, 336),
    ]


def _internal_25(paint: str, base: str) -> list[str]:
    """A 2.5-inch laptop drive: a thinner cover with its connector on the short side."""
    return [
        *_face(_rr(44, 60, 312, 260, 12), paint, LW),
        _rect(70, 84, 200, 212, "#f4f1ea", 4, LW_DETAIL),
        _line("M88,112 h140 M88,140 h164 M88,168 h100 M88,196 h150", 4.0, stroke=_shade(base, 0.4)),
        _rect(342, 120, 16, 140, CHIP, 2, LW_DETAIL),
        _ell(306, 252, 20, 20, _tint(base, 0.25), LW_DETAIL),
        *_bare_drive_screws(60, 76, 324, 304),
    ]


HARD_DRIVES = {
    "portable": _portable_hdd, "desktop": _desktop_hdd, "rugged": _rugged_hdd,
    "3.5-inch": _internal_35, "2.5-inch": _internal_25,
}  # fmt: skip


def hard_drive(
    paint: str, fill: kit.Fill, label: str | None, drive_style: str = "portable"
) -> list[str]:
    """A hard drive, by ``drive_style``."""
    return _label(HARD_DRIVES[drive_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Solid state drives
# --------------------------------------------------------------------------


def _m2_stick(x: float, y: float) -> list[str]:
    """A bare M.2 stick, upright: green board, two memory chips, a controller and gold contacts."""
    return [
        _rect(x, y, 140, 320, BOARD, 6),
        _path(f"M{x + 58},{y + 320} h24 v-26 h-24 Z", "#fbfaf6", LW_DETAIL),
        _rect(x + 10, y + 304, 136 - 16, 14, GOLD, 1, 1.0),
        *_chip(x + 24, y + 26, 92, 60),
        *_chip(x + 24, y + 112, 92, 76),
        *_chip(x + 24, y + 212, 92, 76),
    ]


def _m2_ssd(paint: str, base: str) -> list[str]:
    """The stick and, beside it, the finned heatsink it comes with."""
    fins = " ".join(f"M60,{y} h134" for y in range(70, 330, 18))
    return [
        *_m2_stick(220, 34),
        *_face(_rr(46, 34, 162, 320, 10), paint, LW),
        _line(fins, 5.0, stroke=_shade(base, 0.3)),
        kit._gloss_arc((62, 330), (56, 200), (64, 50), 6, 0.5),
    ]


def _sata_ssd(paint: str, base: str) -> list[str]:
    """A 2.5-inch case with a broad stripe and its connector on the short side."""
    return [
        *_face(_rr(40, 56, 320, 268, 18), paint, LW),
        _path("M40,150 L360,104 L360,186 L40,232 Z", _shade(base, 0.3), LW_DETAIL),
        _rect(344, 132, 18, 116, CHIP, 2, LW_DETAIL),
        _line("M80,286 h120", 6.0, stroke=_tint(base, 0.6)),
        kit._gloss_arc((64, 300), (52, 190), (70, 80), 8, 0.5),
    ]


def _portable_ssd(paint: str, base: str) -> list[str]:
    """A small rounded block, tilted, with a USB-C cable looped beside it."""
    return [
        *_cable("M330,280 C380,250 380,150 330,110 C300,90 280,70 290,40"),
        _rect(276, 28, 30, 22, STEEL, 3),
        *_face(
            "M60,96 Q52,52 96,46 L282,32 Q322,30 326,72 L340,290 Q344,334 300,338 L104,352 Q62,356 58,312 Z",
            paint,
            LW,
        ),
        _path("M96,96 L284,84 L292,274 L106,290 Z", _shade(base, 0.12), LW_DETAIL),
        _port(318, 150, 14, 34),
        kit._gloss_arc((82, 300), (70, 200), (82, 70), 9, 0.6),
    ]


SSDS = {"m.2": _m2_ssd, "2.5-inch sata": _sata_ssd, "portable": _portable_ssd}


def solid_state_drive(
    paint: str, fill: kit.Fill, label: str | None, ssd_style: str = "portable"
) -> list[str]:
    """A solid state drive, by ``ssd_style``."""
    return _label(SSDS[ssd_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# USB flash drives
# --------------------------------------------------------------------------


def _usb_plug(x: float, y: float, w: float = 96, h: float = 86) -> list[str]:
    """A USB-A plug, its open end up, with the two square holes."""
    return [
        _rect(x, y, w, h, STEEL, 3),
        _rect(x + w * 0.24, y + 18, w * 0.16, 16, PORT, 1, 1.0),
        _rect(x + w * 0.6, y + 18, w * 0.16, 16, PORT, 1, 1.0),
    ]


def _capped_flash(paint: str, base: str) -> list[str]:
    """The body with its plug out, and the cap that fits over it beside it."""
    return [
        *_usb_plug(76, 34),
        *_face(_rr(48, 112, 152, 252, 26), paint, LW),
        *_face(_rr(230, 80, 128, 160, 22), _shade(base, 0.15), LW),
        _path(_rr(252, 92, 84, 18, 6), _shade(base, 0.4), LW_DETAIL),
        _ell(124, 324, 14, 14, "#fbfaf6", LW_DETAIL),
        kit._gloss_arc((66, 340), (60, 240), (70, 132), 7, 0.6),
    ]


def _swivel_flash(paint: str, base: str) -> list[str]:
    """A body whose metal cover swings round on a pin."""
    return [
        *_usb_plug(150, 34, 100, 90),
        *_face(_rr(96, 112, 208, 250, 30), paint, LW),
        _path(
            "M66,160 L66,330 Q66,370 108,370 L292,370 Q334,370 334,330 L334,160 L310,160 L310,330 Q310,346 292,346 L108,346 Q90,346 90,330 L90,160 Z",
            STEEL,
            LW,
        ),
        _ell(200, 300, 18, 18, STEEL, LW),
        _ell(200, 300, 6, 6, PORT, 1.0),
        kit._gloss_arc((116, 330), (110, 240), (122, 132), 7, 0.6),
    ]


def _retractable_flash(paint: str, base: str) -> list[str]:
    """A body with a slider on its face that pushes the plug out."""
    return [
        *_usb_plug(144, 30, 112, 80),
        *_face(_rr(84, 104, 232, 264, 34), paint, LW),
        _path(_rr(176, 136, 48, 140, 22), _shade(base, 0.3), LW_DETAIL),
        _path(_rr(184, 150, 32, 44, 12), _tint(base, 0.4), LW_DETAIL),
        _line("M190,164 h20 M190,172 h20 M190,180 h20", 2.0, stroke=_shade(base, 0.4)),
        kit._gloss_arc((104, 340), (96, 240), (108, 124), 8, 0.6),
    ]


_RING = "M326,30 a46,46 0 1 1 -0.1,0"


def _mini_flash(paint: str, base: str) -> list[str]:
    """A stub drive on a key ring, small enough to leave in a laptop."""
    return [
        _line(_RING, 12),
        _line(_RING, 7, stroke=STEEL),
        *_usb_plug(64, 84, 196, 120),
        *_face(_rr(26, 180, 300, 184, 40), paint, LW),
        _ell(288, 220, 16, 16, "#fbfaf6", LW_DETAIL),
        _line("M288,204 C300,150 300,120 312,116", 6, stroke=STEEL),
        kit._gloss_arc((52, 340), (46, 290), (62, 216), 8, 0.6),
    ]


FLASH_DRIVES = {
    "capped": _capped_flash, "swivel": _swivel_flash, "retractable": _retractable_flash,
    "mini": _mini_flash,
}  # fmt: skip


def flash_drive(
    paint: str, fill: kit.Fill, label: str | None, flash_style: str = "capped"
) -> list[str]:
    """A USB flash drive, by ``flash_style``."""
    return _label(FLASH_DRIVES[flash_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Disc drives
# --------------------------------------------------------------------------


def _slab(paint: str, base: str, top: float, front: float) -> list[str]:
    """A flat box in three quarter view: its top face and its front face."""
    return [
        *_face(_poly((24, top + 120), (210, top), (376, top + 60), (190, top + 180)), paint, LW),
        _path(
            _poly(
                (24, top + 120), (190, top + 180), (190, top + 180 + front), (24, top + 120 + front)
            ),
            _shade(base, 0.3),
            LW,
        ),
        _path(
            _poly(
                (190, top + 180), (376, top + 60), (376, top + 60 + front), (190, top + 180 + front)
            ),
            _shade(base, 0.15),
            LW,
        ),
    ]


def _slim_dvd(paint: str, base: str) -> list[str]:
    """A slim external DVD drive with a disc logo ring on its lid."""
    return [
        *_slab(paint, base, 50, 88),
        _ell(200, 150, 96, 44, _tint(base, 0.2), LW_DETAIL, ' transform="rotate(-14 200 150)"'),
        _ell(200, 150, 22, 10, _shade(base, 0.2), LW_DETAIL, ' transform="rotate(-14 200 150)"'),
        _line("M52,224 L170,268", 3.0, stroke=_shade(base, 0.6)),
        _ell(176, 290, 4, 4, LED, 1.0),
    ]


def _bluray(paint: str, base: str) -> list[str]:
    """A taller external Blu-ray drive with its tray out and a disc on it."""
    return [
        *_slab(paint, base, 40, 104),
        _path(_poly((40, 268), (150, 308), (124, 372), (14, 332)), STEEL, LW),
        _ell(82, 320, 52, 26, DISC, LW_DETAIL, ' transform="rotate(20 82 320)"'),
        _ell(82, 320, 12, 6, PORT, 1.0, ' transform="rotate(20 82 320)"'),
        _line("M232,248 L350,206", 6.0, stroke=_tint(base, 0.5)),
        kit._gloss_arc((60, 156), (140, 100), (220, 70), 8, 0.5),
    ]


def _internal_dvd(paint: str, base: str) -> list[str]:
    """A bare 5.25-inch drive: a metal box with a black front bezel and its tray slot."""
    return [
        *_face(_poly((24, 150), (226, 40), (376, 104), (176, 214)), paint, LW),
        _path(_poly((176, 214), (376, 104), (376, 214), (176, 336)), _shade(base, 0.2), LW),
        _path(_poly((24, 150), (176, 214), (176, 336), (24, 270)), CHIP, LW),
        _line("M40,186 L160,236", 4.0, stroke=STEEL),
        _rect(140, 272, 18, 10, STEEL, 2, 1.0),
        _line(
            " ".join(f"M{196 + i * 24},{204 - i * 13} l0,26" for i in range(7)),
            2.0,
            stroke=_shade(base, 0.45),
        ),
    ]


DISC_DRIVES = {"slim": _slim_dvd, "blu-ray": _bluray, "internal": _internal_dvd}


def disc_drive(
    paint: str, fill: kit.Fill, label: str | None, disc_drive_style: str = "slim"
) -> list[str]:
    """A disc drive, by ``disc_drive_style``."""
    return _label(DISC_DRIVES[disc_drive_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Graphics cards
# --------------------------------------------------------------------------


def _fan(cx: float, cy: float, r: float, base: str) -> list[str]:
    blades = " ".join(
        f"M{cx:.0f},{cy:.0f} q{r * 0.5:.0f},{-r * 0.1:.0f} {r * 0.8:.0f},{r * 0.4:.0f}" if i % 2 else
        f"M{cx:.0f},{cy:.0f} q{-r * 0.5:.0f},{r * 0.1:.0f} {-r * 0.8:.0f},{-r * 0.4:.0f}"
        for i in range(2)
    )  # fmt: skip
    return [
        _ell(cx, cy, r, r, _shade(base, 0.55), LW),
        _line(
            blades
            + f" M{cx - r * 0.4:.0f},{cy + r * 0.7:.0f} q{r * 0.1:.0f},{-r * 0.5:.0f} {r * 0.4:.0f},{-r * 0.7:.0f} M{cx + r * 0.4:.0f},{cy - r * 0.7:.0f} q{-r * 0.1:.0f},{r * 0.5:.0f} {-r * 0.4:.0f},{r * 0.7:.0f}",
            5.0,
            stroke=_tint(base, 0.2),
        ),
        _ell(cx, cy, r * 0.22, r * 0.22, _shade(base, 0.25), LW_DETAIL),
    ]


def _card(
    paint: str, base: str, x0: float, x1: float, y0: float, y1: float, fans: int
) -> list[str]:
    """A card from its fan side: the shroud from ``x0`` to ``x1``, a bracket at ``x0``, gold
    contacts along the bottom and ``fans`` fans."""
    step = (x1 - x0) / max(fans, 1)
    r = min(step / 2 - 16, (y1 - y0) / 2 - 18)
    return [
        _rect(x0 - 22, y0 - 6, 26, y1 - y0 + 40, STEEL, 2),
        _rect(x0 + 30, y1 - 4, min(240, x1 - x0 - 60), 22, BOARD, 2),
        _line(
            " ".join(
                f"M{x},{y1 + 6} v10"
                for x in range(int(x0) + 40, int(x0) + 30 + int(min(240, x1 - x0 - 60)) - 6, 8)
            ),
            3.0,
            stroke=GOLD,
        ),
        *_face(_rr(x0, y0, x1 - x0, y1 - y0, 14), paint, LW),
        *[
            part
            for i in range(fans)
            for part in _fan(x0 + step * (i + 0.5), (y0 + y1) / 2, r, base)
        ],
        kit._gloss_arc(
            (x0 + 20, y1 - 16), (x0 + (x1 - x0) / 2, y0 + 6), (x1 - 20, y0 + 16), 6, 0.35
        ),
    ]


def _dual_fan(paint: str, base: str) -> list[str]:
    return _card(paint, base, 50, 372, 90, 290, 2)


def _triple_fan(paint: str, base: str) -> list[str]:
    return _card(paint, base, 50, 376, 70, 300, 3)


def _low_profile(paint: str, base: str) -> list[str]:
    """A half-height card for a small case, with its short bracket."""
    return _card(paint, base, 54, 366, 100, 284, 1)


def _blower(paint: str, base: str) -> list[str]:
    """A closed shroud with one fan at the back end that blows out through the bracket."""
    return [
        *_card(paint, base, 50, 372, 96, 296, 0),
        _line(
            "M70,120 h170 M70,150 h170 M70,240 h170 M70,270 h170", 6.0, stroke=_shade(base, 0.35)
        ),
        *_fan(300, 196, 64, base),
    ]


def _external_card(paint: str, base: str) -> list[str]:
    """An enclosure with a window, the card inside it, and its power and cable ports."""
    return [
        *_face(_rr(28, 40, 344, 300, 20), paint, LW),
        _path(_rr(56, 70, 288, 200, 10), "#1f2a33", LW_DETAIL),
        _path(_rr(74, 120, 252, 100, 8), _shade(base, 0.45), LW_DETAIL),
        *_fan(140, 170, 40, base),
        *_fan(260, 170, 40, base),
        _port(70, 296, 40, 22),
        _port(124, 296, 26, 22),
        _ell(330, 306, 10, 10, LED, LW_DETAIL),
    ]


CARDS = {
    "dual-fan": _dual_fan, "triple-fan": _triple_fan, "low-profile": _low_profile,
    "blower": _blower, "external": _external_card,
}  # fmt: skip


def graphics_card(
    paint: str, fill: kit.Fill, label: str | None, card_style: str = "dual-fan"
) -> list[str]:
    """A graphics card, by ``card_style``."""
    return _label(CARDS[card_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Single-board computers
# --------------------------------------------------------------------------


def _board(paint: str, base: str, x: float, y: float, w: float, h: float, usb: int) -> list[str]:
    """A board from above, painted ``paint``: a pin header along the top edge, the processor, a
    memory chip and ``usb`` USB ports on the right edge."""
    pins = " ".join(
        f"M{x + 26 + i * 12:.0f},{y + 16} h0.1 M{x + 26 + i * 12:.0f},{y + 30} h0.1"
        for i in range(int((w - 70) / 12))
    )
    return [
        *_face(_rr(x, y, w, h, 12), paint, LW),
        _line(pins, 8.0, stroke=GOLD),
        *_chip(x + w * 0.28, y + h * 0.36, w * 0.22, w * 0.22),
        *_chip(x + w * 0.56, y + h * 0.4, w * 0.14, w * 0.12),
        *[_rect(x + w - 54, y + h * 0.3 + i * 62, 64, 50, STEEL, 3) for i in range(usb)],
        _port(x + 24, y + h - 20, 46, 26),
        _ell(x + 16, y + 16, 6, 6, "#fbfaf6", 1.0),
        _ell(x + w - 16, y + h - 16, 6, 6, "#fbfaf6", 1.0),
    ]


def _full_size_board(paint: str, base: str) -> list[str]:
    return _board(paint, base, 30, 70, 330, 250, 2)


def _compact_board(paint: str, base: str) -> list[str]:
    return [*_board(paint, base, 46, 60, 300, 270, 1), _rect(60, 230, 70, 46, STEEL, 3)]


def _mini_board(paint: str, base: str) -> list[str]:
    """A small square board with the camera and display connectors on its faces."""
    return [
        *_board(paint, base, 60, 50, 290, 290, 0),
        _rect(80, 280, 110, 22, "#fbfaf6", 2, LW_DETAIL),
        _rect(280, 120, 22, 110, "#fbfaf6", 2, LW_DETAIL),
    ]


def _cased_board(paint: str, base: str) -> list[str]:
    """A board inside its clear-lidded case, with the case's vents and a fan."""
    return [
        *_face(_rr(28, 70, 344, 270, 24), _shade(base, 0.4), LW),
        *_board(paint, base, 50, 96, 300, 218, 2),
        _path(_rr(28, 70, 344, 270, 24), "#ffffff", LW, ' fill-opacity="0.25"'),
        _ell(170, 200, 44, 44, "#ffffff", LW_DETAIL, ' fill-opacity="0.35"'),
        _line("M140,200 h60 M170,170 v60", 3.0),
    ]


BOARDS = {
    "full-size": _full_size_board, "compact": _compact_board, "mini": _mini_board,
    "cased": _cased_board,
}  # fmt: skip


def single_board(
    paint: str, fill: kit.Fill, label: str | None, board_style: str = "full-size"
) -> list[str]:
    """A single-board computer, by ``board_style``."""
    return _label(BOARDS[board_style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Mouse pads
# --------------------------------------------------------------------------


def _stitch(d: str, base: str) -> str:
    return _line(d, 2.0, ' stroke-dasharray="6 5"', _tint(base, 0.55))


def _standard_pad(paint: str, base: str) -> list[str]:
    return [
        *_face(_rr(30, 50, 340, 290, 22), paint, LW),
        _stitch(_rr(40, 60, 320, 270, 16), base),
        kit._gloss_arc((60, 300), (60, 120), (110, 70), 8, 0.4),
    ]


def _extended_pad(paint: str, base: str) -> list[str]:
    """A long desk mat that takes the keyboard and the mouse, drawn with both on it."""
    return [
        *_face(_rr(16, 84, 368, 230, 16), paint, LW),
        _stitch(_rr(26, 94, 348, 210, 12), base),
        _path(_rr(46, 150, 210, 90, 10), _shade(base, 0.5), LW_DETAIL, ' fill-opacity="0.5"'),
        _path(
            "M300,170 C300,140 340,140 340,170 L340,214 C340,244 300,244 300,214 Z",
            _shade(base, 0.5),
            LW_DETAIL,
            ' fill-opacity="0.5"',
        ),
    ]


def _wrist_rest_pad(paint: str, base: str) -> list[str]:
    """A pad with a padded gel rest along its near edge."""
    return [
        *_face(_rr(40, 30, 320, 330, 26), paint, LW),
        *_face(
            "M40,266 C120,232 280,232 360,266 L360,334 Q360,360 334,360 L66,360 Q40,360 40,334 Z",
            _shade(base, 0.25),
            LW,
        ),
        kit._gloss_arc((90, 276), (200, 252), (310, 276), 8, 0.5),
    ]


def _round_pad(paint: str, base: str) -> list[str]:
    return [
        _ell(200, 196, 168, 168, paint, LW),
        _stitch("M200,40 a156,156 0 1 1 -0.1,0", base),
        kit._gloss_arc((70, 270), (60, 140), (150, 50), 8, 0.4),
    ]


PADS = {
    "standard": _standard_pad, "extended": _extended_pad, "wrist rest": _wrist_rest_pad,
    "round": _round_pad,
}  # fmt: skip


def mouse_pad(
    paint: str, fill: kit.Fill, label: str | None, pad_style: str = "standard"
) -> list[str]:
    """A mouse pad from above, by ``pad_style``."""
    return _label(PADS[pad_style](paint, fill.base), label)


SHAPES = {
    "hard_drive": hard_drive,
    "solid_state_drive": solid_state_drive,
    "flash_drive": flash_drive,
    "disc_drive": disc_drive,
    "graphics_card": graphics_card,
    "single_board": single_board,
    "mouse_pad": mouse_pad,
}
kit.register(SHAPES)
