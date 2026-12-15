"""Electronics shapes for the retail drawing kit (gen#332): phones, computers, tablets, their
accessories and the products that share a word with them, each drawn as the device it is.

A real brand is text only (``real_brands``): no drawing prints a name, a logo or a trade dress, so
a phone of any brand is drawn by its form.

==================  =========================================  ==============================
shape               draws                                      params
==================  =========================================  ==============================
smartphone          a phone, front, its edge seen at the       form (flagship, midrange,
                    right: its screen and camera cut-out       budget, foldable, compact)
basic_phone         a phone with a keypad                      form (bar, flip, bigbutton)
laptop              an open laptop, its keyboard deck seen     form (clamshell, two_in_one,
                    from a little above                        gaming, workstation)
desktop             a computer seen from a little above and    form (tower, all_in_one, mini)
                    to its left; an all-in-one is a screen
tablet              a tablet, front                            form (standard, kids, pro)
e_reader            a reader with a page of text               (none)
phone_case          a phone's back in its case                 style (clear, rugged, wallet)
screen_protector    a phone front, its glass sheet lifting     finish (clear, matte, privacy)
                    off it
charger             a charger                                  kind (wall, wireless, power_bank,
                                                               car)
cable               a coiled cable tied in a loop, its two     end (usb_c, micro, multi)
                    connectors hanging below
earbuds             earbuds in their open case, or             form (buds, over_ear)
                    headphones (``kit_audio.headphones``)
laptop_sleeve       a padded sleeve with a zip                 (none)
mouse               a computer mouse                           form (wireless, gaming, ergonomic)
keyboard            a keyboard seen from a little above        layout (full, compact)
monitor             a monitor on its stand                     form (standard, ultrawide, curved)
tv                  a wide panel on two feet                   form (flat, curved)
memory_card         a memory card with its gold contacts       form (sd, microsd)
dishwasher_tablets  a tub of dishwasher tablets                (none)
==================  =========================================  ==============================

A drawing never prints a capacity, a size or a price. Every param is a string with a default.

Each shape but ``tablet`` is drawn large, lit and shaded (gen#1210): its faces in the record's
fill under a light from the left (``kit_appliances._toned``), on a ground shadow, so it covers half
of the product area. A cable sold in lengths is drawn coiled, as it is sold; a monitor's, a TV's, a
cable's and a sleeve's smallest size keeps most of its largest (``size_ladder.BOTTOMS``). A
keyboard is about three times as wide as it is deep, so it covers under half the area and is the
test's named exception at its measured floor (docs/retail-prototype/electronics-fill-1210.md).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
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
from synthetic_ecommerce_data.domains.retail.kit_audio import _box, _face, _poly, _rr, headphones
from synthetic_ecommerce_data.domains.retail.kit_sports import PAPER2, _ell, _label, _rect

SCREEN = "#1f2a38"
GLASS = "#cfe3ee"
#: A camera lens and a cut-out's black, a connector's or a stand's metal, a power light's green.
LENS = "#0b0f14"
STEEL = "#b8c2cc"
LIGHT = "#2fbf71"
#: A page of e-ink and its text.
PAGE = "#e9e6dc"
TEXT = "#6b6f76"


def _screen(x: float, y: float, w: float, h: float, r: float = 12) -> str:
    return _rect(x, y, w, h, SCREEN, r, 1.6)


def _glass(x: float, y: float, w: float, h: float, r: float) -> list[str]:
    """A dark screen under its glass: lit across its upper left by a pale band."""
    band = _poly((x + 4, y + h * 0.42), (x + w * 0.62, y + 4), (x + w * 0.86, y + 4),
                 (x + 4, y + h * 0.62))  # fmt: skip
    return [
        *_face(_rr(x, y, w, h, r), SCREEN, 1.6),
        _path(band, "#ffffff", 0, ' fill-opacity="0.14"', stroke="none"),
    ]


def _slab(x: float, y: float, w: float, h: float, r: float, paint: str, fill: Fill,
          d: float = 14) -> list[str]:  # fmt: skip
    """A flat device seen a little from its right: its edge (``d`` deep) in shade behind its
    front face, each lit."""
    return [
        *_face(_rr(x + d, y - d * 0.6, w, h, r), _shade(fill.base, 0.3)),
        *_face(_rr(x, y, w, h, r), paint, 3.0),
    ]


def _gloss(x: float, y: float, h: float) -> str:
    """The light's line down a body's left edge."""
    return _highlight(f"M{x + 10},{y + 50} C{x + 10},{y + 30} {x + 18},{y + 16} {x + 36},{y + 12} "
                      f"M{x + 9},{y + 70} L{x + 9},{y + h - 50}", 5, 0.5)  # fmt: skip


def smartphone(paint: str, fill: Fill, label: str | None, form: str = "flagship") -> list[str]:
    """A phone from the front, its edge seen at the right: ``flagship`` has a pill cut-out,
    ``midrange`` a punch hole, ``budget`` a wide bezel and a notch, ``foldable`` is open on its
    hinge, ``compact`` a smaller body."""
    if form == "compact":
        x, y, w, h = 98.0, 52.0, 192.0, 298.0
    elif form == "foldable":
        x, y, w, h = 62.0, 40.0, 264.0, 310.0
    else:
        x, y, w, h = 92.0, 34.0, 204.0, 316.0
    out = [_shadow(x + w / 2 + 7, y + h + 4, w / 2 + 16), *_slab(x, y, w, h, 34, paint, fill)]
    bezel = 18 if form == "budget" else 9
    out += _glass(x + bezel, y + bezel, w - 2 * bezel, h - 2 * bezel, 26)
    cx = x + w / 2
    if form == "flagship":
        out.append(_rect(cx - 26, y + 18, 52, 14, LENS, 7, 1))
    elif form == "midrange":
        out.append(_ell(x + 36, y + 30, 7, 7, LENS, 1))
    elif form == "budget":
        out.append(_path(f"M{cx - 26},{y + bezel} L{cx + 26},{y + bezel} L{cx + 18},{y + bezel + 14} "
                         f"L{cx - 18},{y + bezel + 14} Z", LENS, 1))  # fmt: skip
    elif form == "foldable":
        out += [
            _line(f"M{cx},{y + 6} L{cx},{y + h - 6}", 4, "", _shade(fill.base, 0.35)),
            _line(f"M{cx},{y + 6} L{cx},{y + h - 6}", 1.4, "", INK),
            _ell(cx + 40, y + 26, 6, 6, LENS, 1),
        ]
    else:
        out.append(_ell(cx, y + 26, 6, 6, LENS, 1))
    out.append(_line(f"M{cx - 26},{y + h - 20} L{cx + 26},{y + h - 20}", 3, "", _tint(SCREEN, 0.6)))
    out.append(_rect(x + w + 6, y + 70, 8, 44, _shade(fill.base, 0.4), 3, 1.0))
    out.append(_gloss(x, y, h))
    return _label(out, label)


def basic_phone(paint: str, fill: Fill, label: str | None, form: str = "bar") -> list[str]:
    """A phone with a keypad: ``bar`` a slab, ``flip`` a clamshell open on its hinge,
    ``bigbutton`` large keys and a red emergency key."""
    key = _tint(fill.base, 0.55)
    if form == "flip":
        x, w = 104.0, 190.0
        out = [_shadow(x + w / 2 + 7, 354, w / 2 + 16)]
        out += _slab(x, 30, w, 150, 30, paint, fill, 12)
        out += _glass(x + 20, 50, w - 40, 104, 10)
        out += _slab(x, 192, w, 158, 30, _shade(fill.base, 0.1), fill, 12)
        out.append(_rect(x - 6, 172, w + 12, 26, _shade(fill.base, 0.35), 12, LW_DETAIL))
        out += [_ell(x + 44 + 51 * c, 236 + 30 * r, 17, 11, key, 1.6)
                for r in range(3) for c in range(3)]  # fmt: skip
        out.append(_gloss(x, 192, 158))
        return _label(out, label)
    big = form == "bigbutton"
    x, y, w, h = 104.0, 32.0, 188.0, 320.0
    out = [_shadow(x + w / 2 + 7, y + h + 4, w / 2 + 16), *_slab(x, y, w, h, 30, paint, fill, 12)]
    out += _glass(x + 20, y + 24, w - 40, 84 if big else 104, 10)
    rows, cols = (3, 3) if big else (4, 3)
    kw, kh = (44, 40) if big else (40, 26)
    top = y + (126 if big else 146)
    gap = (w - 40 - cols * kw) / (cols - 1)
    out += [_rect(x + 20 + c * (kw + gap), top + r * (kh + 10), kw, kh, key, 8, 1.6)
            for r in range(rows) for c in range(cols)]  # fmt: skip
    if big:
        out.append(_ell(x + w / 2, y + h - 26, 30, 13, "#c8312e", 1.6))
    out.append(_gloss(x, y, h))
    return _label(out, label)


def laptop(paint: str, fill: Fill, label: str | None, form: str = "clamshell") -> list[str]:
    """An open laptop, its keyboard deck seen from a little above: ``gaming`` has vents and an
    accent strip, ``two_in_one`` a stylus, ``workstation`` a number pad."""
    deck = _poly((52, 230), (348, 230), (374, 306), (26, 306))
    edge = _poly((26, 306), (374, 306), (374, 318), (26, 318))
    out = [
        _shadow(200, 322, 186),
        *_face(_rr(54, 30, 292, 200, 12), paint, 3.0),
        *_glass(68, 44, 264, 172, 4),
        *_face(deck, _tint(fill.base, 0.22), 3.0),
        *_face(edge, _shade(fill.base, 0.3)),
    ]
    cols = 14 if form == "workstation" else 12
    for r in range(4):
        y = 240 + r * 11
        left, right = 72 - r * 3.4, 328 + r * 3.4
        step = (right - left) / cols
        out += [_rect(left + c * step + 1, y, step - 3, 8, PAPER2, 1.5, 1) for c in range(cols)]
    if form == "workstation":
        out += [_rect(300 + c * 11, 240 + r * 11, 8, 8, STEEL, 1.5, 1)
                for r in range(4) for c in range(3)]  # fmt: skip
    out.append(_rect(160, 286, 80, 16, _tint(fill.base, 0.45), 3, 1.2))
    if form == "gaming":
        out += [_line(f"M{60 + i * 8},234 L{72 + i * 8},234", 3, "", _shade(fill.base, 0.5))
                for i in range(6)]  # fmt: skip
        out.append(_line("M40,312 L360,312", 4, "", "#c8312e"))
        out.append(_line("M70,212 L330,212", 3, "", "#2fbf71"))
    elif form == "two_in_one":
        out += [
            _path("M352,60 L364,60 L364,206 L358,218 L352,206 Z", "#f4f4ee", 1.6),
            _line("M358,66 L358,100", 1.4),
        ]
    out.append(_highlight("M64,70 C64,52 72,40 90,38", 5, 0.5))
    return _label(out, label)


def desktop(paint: str, fill: Fill, label: str | None, form: str = "tower") -> list[str]:
    """A computer: a ``tower`` with drive bays, an ``all_in_one`` screen on a stand, a ``mini``
    box, each seen from a little above and to its left."""
    if form == "all_in_one":
        stand = _tint(fill.base, 0.2)
        out = [
            _shadow(200, 352, 130),
            *_face(_poly((176, 270), (224, 270), (240, 336), (160, 336)), _shade(fill.base, 0.2)),
            *_face(_rr(110, 330, 180, 20, 8), stand),
            *_face(_rr(30, 32, 340, 244, 14), paint, 3.0),
            *_glass(44, 46, 312, 186, 4),
            _ell(200, 254, 6, 6, _shade(fill.base, 0.4), 1.2),
        ]
        out.append(_highlight("M42,78 C42,58 50,46 70,44", 5, 0.5))
        return _label(out, label)
    if form == "mini":
        x, y, w, h, dx, dy = 40.0, 208.0, 250.0, 118.0, 80.0, 112.0
        out = [_shadow(205, y + h + 2, 170), *_box(x, y, w, h, dx, dy, paint, fill)]
        out += [_line(f"M{x + 40 + 34 * i + dx * 0.2},{y - dy * 0.2} L{x + 40 + 34 * i + dx * 0.8},"
                      f"{y - dy * 0.8}", 2.4, "", _shade(fill.base, 0.35)) for i in range(5)]  # fmt: skip
        out += [_rect(x + 24 + 26 * i, y + 66, 18, 10, SCREEN, 2, 1.2) for i in range(4)]
        out.append(_ell(x + w - 34, y + 70, 10, 10, LIGHT, 1.6))
        out.append(_highlight(f"M{x + 10},{y + 30} L{x + 10},{y + h - 20}", 5, 0.5))
        return _label(out, label)
    x, y, w, h, dx, dy = 110.0, 68.0, 168.0, 284.0, 52.0, 36.0
    out = [_shadow(x + (w + dx) / 2, y + h + 2, (w + dx) / 2 + 14), *_box(x, y, w, h, dx, dy, paint, fill)]
    out += [
        _rect(x + 20, y + 22, w - 40, 22, SCREEN, 3, 1.4),
        _rect(x + 20, y + 52, w - 40, 22, SCREEN, 3, 1.4),
        _ell(x + w / 2, y + 112, 16, 16, _tint(fill.base, 0.4), 2),
    ]
    out += [_line(f"M{x + 22},{y + 162 + 14 * i} L{x + w - 22},{y + 162 + 14 * i}", 2, "",
                  _shade(fill.base, 0.35)) for i in range(6)]  # fmt: skip
    out.append(_highlight(f"M{x + 10},{y + 30} L{x + 10},{y + h - 30}", 5, 0.5))
    return _label(out, label)


def tablet(paint: str, fill: Fill, label: str | None, form: str = "standard") -> list[str]:
    """A tablet: ``kids`` has a thick bumper, ``pro`` a camera bump and a home line."""
    out = [_rect(84, 60, 232, 280, paint, 22), _screen(100, 76, 200, 248, 8)]
    if form == "kids":
        out = [
            _rect(70, 48, 260, 304, _shade(paint, 0.15), 40),
            _rect(84, 62, 232, 276, paint, 28),
            _screen(106, 84, 188, 232, 8),
            _ell(96, 70, 8, 8, "#f2c230", 1.6),
            _ell(304, 330, 8, 8, "#f2c230", 1.6),
        ]
    elif form == "pro":
        out.append(_rect(290, 66, 18, 40, _shade(paint, 0.25), 6, 1.6))
    out.append(_line("M180,314 L220,314", 3, "", _tint(SCREEN, 0.6)))
    return _label(out, label)


def e_reader(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A reader: a body with a pale page of lines of text and a page-turn bar, its edge seen at the
    right."""
    x, y, w, h = 96.0, 34.0, 198.0, 316.0
    out = [_shadow(x + w / 2 + 7, y + h + 4, w / 2 + 16), *_slab(x, y, w, h, 22, paint, fill)]
    out += _face(_rr(x + 16, y + 18, w - 32, h - 70, 6), PAGE, 1.6)
    out += [_line(f"M{x + 32},{y + 42 + 15 * i} L{x + w - 32 - (i % 3) * 18},{y + 42 + 15 * i}",
                  2.6, "", TEXT) for i in range(15)]  # fmt: skip
    out.append(_rect(x + w / 2 - 30, y + h - 40, 60, 16, _shade(fill.base, 0.2), 8, 1.6))
    out.append(_gloss(x, y, h))
    return _label(out, label)


def phone_case(paint: str, fill: Fill, label: str | None, style: str = "clear") -> list[str]:
    """A phone's back in its case: ``clear`` shows the phone through, ``rugged`` has corner
    bumpers, ``wallet`` a folio cover open to its left with card slots and a strap."""
    phone = "#2a2a2e"
    x, y, w, h = 108.0, 32.0, 192.0, 320.0
    out = [_shadow(200, y + h + 4, 130)]
    if style == "wallet":
        cover = _poly((x - 4, y + 6), (28, y + 26), (28, y + h - 6), (x - 4, y + h - 2))
        out += _face(cover, _shade(fill.base, 0.12), 3.0)
        out += [_rect(42, y + 70 + 52 * i, 58, 38, _tint(fill.base, 0.3), 4, 1.4) for i in range(3)]
    out += _slab(x, y, w, h, 40, paint, fill, 12)
    if style == "clear":
        out += _face(_rr(x + 12, y + 12, w - 24, h - 24, 30), phone)
    camera = _shade(phone, 0.3) if style == "clear" else _shade(fill.base, 0.4)
    out += _face(_rr(x + 18, y + 18, 76, 82, 18), camera, 1.6)
    out += [_ell(x + 40, y + 42, 12, 12, "#6c7a89", 1.6), _ell(x + 40, y + 76, 12, 12, "#6c7a89", 1.6),
            _ell(x + 72, y + 58, 6, 6, "#f4f4ee", 1.2)]  # fmt: skip
    if style == "rugged":
        out += [_path(f"M{cx},{cy} l{sx * 44},0 l{-sx * 44},{sy * 44} Z", _shade(fill.base, 0.35), 1.6)
                for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1),
                                       (x + w, y + h, -1, -1))]  # fmt: skip
        out.append(_rect(x + w / 2 - 40, y + h - 34, 80, 14, _shade(fill.base, 0.3), 7, 1.4))
    elif style == "wallet":
        out.append(_rect(x + w - 30, y + 140, 40, 46, _tint(fill.base, 0.3), 6, 1.6))
    out.append(_gloss(x, y, h))
    return _label(out, label)


def screen_protector(paint: str, fill: Fill, label: str | None, finish: str = "clear") -> list[str]:
    """A phone front with its glass sheet lifting off to the upper right: ``clear`` a gloss line,
    ``matte`` a stipple, ``privacy`` louver stripes, and the sheet's pull tab in the fill."""
    x, y, w, h = 84.0, 50.0, 196.0, 306.0
    out = [
        _shadow(x + w / 2, y + h + 2, w / 2 + 14),
        *_face(_rr(x, y, w, h, 32), "#2a2a2e", 3.0),
        *_glass(x + 10, y + 10, w - 20, h - 20, 24),
    ]
    gx, gy = x + 34, y - 22
    sheet = _rr(gx, gy, w - 4, h - 8, 30)
    out.append(_path(sheet, GLASS, 2.4, ' fill-opacity="0.55"'))
    if finish == "matte":
        out += [_ell(gx + 16 + (i * 37) % (w - 36), gy + 20 + (i * 53) % (h - 50), 2.2, 2.2, "#ffffff", 0)
                for i in range(48)]  # fmt: skip
    elif finish == "privacy":
        out += [_line(f"M{gx + 16 + 16 * i},{gy + 14} L{gx + 16 + 16 * i},{gy + h - 22}", 2, "", SCREEN)
                for i in range(11)]  # fmt: skip
    else:
        out.append(_highlight(f"M{gx + 30},{gy + h - 60} L{gx + w - 40},{gy + 50}", 8, 0.55))
    out.append(_rect(gx + w / 2 - 34, gy - 18, 68, 26, paint, 6, 1.6))
    return _label(out, label)


def charger(paint: str, fill: Fill, label: str | None, kind: str = "wall") -> list[str]:
    """A charger: a ``wall`` plug with prongs, a ``wireless`` pad, a ``power_bank`` and a ``car``
    adapter, each seen from a little above."""
    if kind == "wireless":
        out = [
            _shadow(200, 300, 176),
            *_face(_ellipse_d(200, 222, 168, 110), _shade(fill.base, 0.3)),
            _rect(192, 286, 16, 18, STEEL, 3, 1.4),
            *_face(_ellipse_d(200, 198, 168, 110), paint, 3.0),
            _path(_ellipse_d(200, 198, 92, 56), "none", 5.0, stroke=_tint(fill.base, 0.4)),
            _ell(200, 286, 7, 5, LIGHT, 1.2),
            _line("M208,304 C220,340 300,352 360,340", 6),
            _highlight("M60,180 C70,140 120,110 180,100", 6, 0.5),
        ]
    elif kind == "power_bank":
        x, y, w, h = 96.0, 36.0, 206.0, 312.0
        out = [_shadow(x + w / 2 + 7, y + h + 4, w / 2 + 16), *_slab(x, y, w, h, 26, paint, fill)]
        out += [_ell(x + w / 2 - 39 + 26 * i, y + 40, 8, 8, LIGHT if i < 3 else PAPER2, 1.6) for i in range(4)]
        out += [_rect(x + w / 2 - 30, y + h - 24, 60, 14, SCREEN, 4, 1.4)]
        out.append(_gloss(x, y, h))
    elif kind == "car":
        head = _rr(70, 34, 254, 136, 34)
        out = [
            _shadow(200, 354, 90),
            _rect(172, 318, 56, 34, STEEL, 8, LW_DETAIL),
            *_face(_rr(122, 150, 156, 176, 24), _shade(fill.base, 0.1), 3.0),
            _rect(110, 214, 16, 30, STEEL, 4, 1.4),
            _rect(274, 214, 16, 30, STEEL, 4, 1.4),
            *_face(_rr(82, 26, 254, 136, 34), _shade(fill.base, 0.3)),
            *_face(head, paint, 3.0),
            _rect(104, 82, 70, 26, SCREEN, 4, 1.4),
            _rect(222, 82, 70, 26, SCREEN, 4, 1.4),
            _ell(197, 138, 8, 8, LIGHT, 1.2),
            _highlight("M84,90 C84,62 96,46 120,42", 5, 0.5),
        ]
    else:
        x, y, w, h, dx, dy = 78.0, 96.0, 202.0, 206.0, 58.0, 48.0
        out = [
            _shadow(200, 352, 130),
            _rect(x + 58, y + h - 6, 18, 56, STEEL, 3),
            _rect(x + w - 76, y + h - 6, 18, 56, STEEL, 3),
            *_box(x, y, w, h, dx, dy, paint, fill),
            _rect(x + w / 2 - 34, y + 70, 68, 26, SCREEN, 5, 1.4),
            _rect(x + w / 2 - 22, y + 112, 44, 20, SCREEN, 8, 1.4),
            _ell(x + w / 2, y + 160, 6, 6, LIGHT, 1.2),
            _highlight(f"M{x + 10},{y + 40} L{x + 10},{y + h - 30}", 5, 0.5),
        ]
    return _label(out, label)


def _plug(x: float, y: float, tip: str, body: str) -> list[str]:
    """A cable's connector hanging below the coil: its molded body (``x`` its left, ``y`` its top)
    and its metal tip: ``usb_c`` a rounded oval, ``micro`` a tapered one, ``usb_a`` a wide
    rectangle with its tongue."""
    out = [_line(f"M{x + 20},{y - 30} L{x + 20},{y}", 8, "", body)]
    out += _face(_rr(x, y, 40, 46, 8), body, 2.0)
    if tip == "usb_a":
        out += [_rect(x - 2, y + 46, 44, 26, STEEL, 2, 1.6), _rect(x + 6, y + 52, 28, 8, LENS, 1, 1.0)]
    elif tip == "micro":
        out.append(_path(f"M{x + 6},{y + 46} L{x + 34},{y + 46} L{x + 28},{y + 64} L{x + 12},{y + 64} Z",
                         STEEL, 1.6))  # fmt: skip
    elif tip == "lightning":
        out.append(_rect(x + 12, y + 46, 16, 22, STEEL, 3, 1.6))
    else:
        out += [_rect(x + 6, y + 46, 28, 20, STEEL, 9, 1.6), _rect(x + 12, y + 53, 16, 6, LENS, 3, 1.0)]
    return out


def cable(paint: str, fill: Fill, label: str | None, end: str = "usb_c") -> list[str]:
    """A cable as it is sold: coiled and tied, its two connectors hanging below. ``usb_c`` has a
    USB-C plug at each end, ``micro`` a USB-A plug and a flat tapered micro-USB tip, ``multi`` a
    USB-A plug and three heads."""
    cx, cy, rx, ry = 200.0, 168.0, 164.0, 138.0
    ring = f"{_ellipse_d(cx, cy, rx, ry)} {_ellipse_d(cx, cy, 64, 52, 1)}"
    out = [_shadow(200, 352, 150), *_face(ring, paint, 3.0)]
    out += [_path(_ellipse_d(cx, cy, 64 + k * (rx - 64), 52 + k * (ry - 52)), "none", 2.4,
                  stroke=_shade(fill.base, 0.35)) for k in (0.25, 0.5, 0.75)]  # fmt: skip
    out += _face(_rr(cx - 18, cy - ry - 4, 36, ry - 46, 8), _shade(fill.base, 0.45), 1.8)
    body = _shade(fill.base, 0.2)
    if end == "usb_c":
        out += _plug(96, 266, "usb_c", body) + _plug(264, 266, "usb_c", body)
    elif end == "micro":
        out += _plug(96, 266, "usb_a", body) + _plug(264, 266, "micro", body)
    else:
        out += _plug(80, 266, "usb_a", body)
        out += [p for i, tip in enumerate(("usb_c", "micro", "lightning"))
                for p in _plug(196 + 56 * i, 262 + 8 * (i % 2), tip, body)]  # fmt: skip
    out.append(_highlight(f"M{cx - rx + 16},{cy + 10} C{cx - rx + 18},{cy - 60} {cx - 90},{cy - ry + 14} "
                          f"{cx - 20},{cy - ry + 6}", 6, 0.5))  # fmt: skip
    return _label(out, label)


def earbuds(paint: str, fill: Fill, label: str | None, form: str = "buds") -> list[str]:
    """Earbuds in their open charging case, the lid up behind them, or over-ear headphones on a
    band (``kit_audio.headphones``)."""
    if form == "over_ear":
        return headphones(paint, fill, label, "over-ear", "wireless")
    out = [
        _shadow(200, 352, 150),
        *_face(_rr(64, 64, 272, 150, 66), _tint(fill.base, 0.18), 3.0),
        *_face(_rr(88, 92, 224, 96, 44), _shade(fill.base, 0.45), 1.6),
        *_face(_rr(64, 194, 272, 156, 60), paint, 3.0),
        *_face(_rr(84, 200, 232, 44, 22), _shade(fill.base, 0.5), 1.6),
    ]
    for cx in (148, 252):
        out += [
            *_face(_rr(cx - 14, 150, 28, 66, 14), PAPER2, 2.0),
            *_face(_ellipse_d(cx, 146, 32, 30), PAPER2, 2.4),
            _ell(cx + 6, 142, 12, 10, _shade("#c8ccd2", 0.3), 1.2),
        ]
    out += [
        _rect(64, 190, 272, 10, _shade(fill.base, 0.25), 4, 1.4),
        _ell(200, 290, 6, 6, LIGHT, 1.2),
        _highlight("M80,250 C80,226 90,212 108,206", 5, 0.5),
    ]
    return _label(out, label)


def laptop_sleeve(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A padded sleeve, its depth seen at the right, with a zip round its top corner and a pull
    tab."""
    x, y, w, h = 38.0, 94.0, 306.0, 238.0
    out = [_shadow(x + w / 2 + 9, y + h + 4, w / 2 + 14), *_slab(x, y, w, h, 30, paint, fill, 18)]
    zip_ = f"M{x + 26},{y + 14} L{x + w - 30},{y + 14} C{x + w - 16},{y + 14} {x + w - 14},{y + 22} {x + w - 14},{y + 40} L{x + w - 14},{y + h - 40}"
    out += [_line(zip_, 6, "", _shade(fill.base, 0.4)), _line(zip_, 1.4, ' stroke-dasharray="4 4"', STEEL)]
    out += [_rect(x + w - 26, y + 52, 24, 40, STEEL, 5, 1.6)]
    out += [_line(f"M{x + 26},{y + 36 + 46 * i} L{x + w - 36},{y + 36 + 46 * i}", 1.8,
                  ' stroke-dasharray="6 5"', _shade(fill.base, 0.25)) for i in range(1, 5)]  # fmt: skip
    out.append(_highlight(f"M{x + 12},{y + 50} C{x + 12},{y + 30} {x + 20},{y + 16} {x + 38},{y + 12}", 5, 0.5))
    return _label(out, label)


def mouse(paint: str, fill: Fill, label: str | None, form: str = "wireless") -> list[str]:
    """A computer mouse: ``wireless`` an oval with two buttons and a wheel, ``gaming`` side buttons
    and a light strip, ``ergonomic`` a tall vertical grip seen from its thumb side."""
    if form == "ergonomic":
        body = "M60,330 C46,250 70,140 150,76 C220,22 320,40 336,150 C348,236 322,300 300,330 Z"
        out = [
            _shadow(200, 340, 160),
            *_face(_rr(48, 314, 300, 30, 14), _shade(fill.base, 0.35)),
            *_face(body, paint, 3.0),
            *_face("M96,300 C92,250 110,210 150,196 C190,186 214,220 206,262 C200,290 170,304 96,300 Z",
                   _shade(fill.base, 0.2), 2.0),
            _line("M168,84 C196,130 214,170 222,220", 2.4),
            _line("M222,220 C254,200 290,176 324,160", 2.4),
            _rect(238, 92, 14, 40, PAPER2, 6, 1.6),
            _highlight("M76,280 C70,220 90,150 140,104", 6, 0.5),
        ]
        return _label(out, label)
    body = "M200,30 C300,30 318,130 318,220 C318,312 270,350 200,350 C130,350 82,312 82,220 C82,130 100,30 200,30 Z"
    side = "M318,200 C330,220 332,300 300,334 L270,350 C300,330 318,290 318,220 Z"
    out = [
        _shadow(200, 352, 130),
        *_face(side, _shade(fill.base, 0.3)),
        *_face(body, paint, 3.0),
        _line("M86,150 C150,160 250,160 314,150", 2.4),
        _line("M200,30 L200,158", 2.4),
        _rect(190, 66, 20, 48, PAPER2, 8, 1.6),
    ]
    if form == "gaming":
        out += [
            _rect(76, 176, 16, 34, "#c8312e", 5, 1.6),
            _rect(76, 218, 16, 34, "#c8312e", 5, 1.6),
            _line("M120,318 C160,336 240,336 280,318", 5, "", LIGHT),
        ]
    out.append(_highlight("M98,200 C98,130 116,70 170,44", 6, 0.5))
    return _label(out, label)


def keyboard(paint: str, fill: Fill, label: str | None, layout: str = "full") -> list[str]:
    """A keyboard seen from a little above, its front edge below its keys: ``full`` with a number
    pad, ``compact`` without. A keyboard is about three times as wide as it is deep."""
    full = layout == "full"
    depth = 120.0 if full else 134.0
    top = 300.0 - depth
    deck = _poly((44, top), (356, top), (372, 300), (28, 300))
    out = [
        _shadow(200, 322, 180),
        *_face(deck, paint, 3.0),
        *_face(_poly((28, 300), (372, 300), (372, 320), (28, 320)), _shade(fill.base, 0.3)),
    ]
    rows = 5
    main = 14 if full else 15
    for r in range(rows):
        y = top + 12 + r * (depth - 20) / rows
        inset = 16 * (1 - r / rows)
        left, right = 44 + inset, (270 if full else 356 - 12) - inset * 0.3
        step = (right - left) / main
        out += [_rect(left + c * step + 1, y, step - 4, (depth - 20) / rows - 5, PAPER2, 2, 1.0)
                for c in range(main) if not (r == rows - 1 and 3 <= c <= 9)]  # fmt: skip
        if r == rows - 1:
            out.append(_rect(left + 3 * step + 1, y, 7 * step - 4, (depth - 20) / rows - 5, PAPER2, 2, 1.0))
        if full:
            pad = 282 + inset * 0.3
            out += [_rect(pad + c * 20, y, 16, (depth - 20) / rows - 5, PAPER2, 2, 1.0) for c in range(4)]
    out.append(_highlight(f"M40,{top + 24} L56,{top + 6}", 5, 0.5))
    return _label(out, label)


def monitor(paint: str, fill: Fill, label: str | None, form: str = "standard") -> list[str]:
    """A monitor on a stand: ``standard`` 16:9, ``ultrawide`` a long panel, ``curved`` a bowed
    panel."""
    stand = _tint(fill.base, 0.2)
    if form == "ultrawide":
        x0, y0, h, bow = 28.0, 54.0, 164.0, 0.0
    elif form == "curved":
        x0, y0, h, bow = 28.0, 34.0, 200.0, 24.0
    else:
        x0, y0, h, bow = 28.0, 30.0, 206.0, 0.0
    x1, foot = 372.0, 344.0
    out = [
        _shadow(200, foot + 2, 120),
        *_face(_poly((180, y0 + h - 20), (220, y0 + h - 20), (226, foot - 14), (174, foot - 14)), _shade(fill.base, 0.2)),
        *_face(_rr(96, foot - 22, 208, 24, 10), stand),
    ]
    if bow:
        panel = (f"M{x0},{y0} C140,{y0 + bow * 1.5} 260,{y0 + bow * 1.5} {x1},{y0} L{x1},{y0 + h} "
                 f"C260,{y0 + h + bow * 1.5} 140,{y0 + h + bow * 1.5} {x0},{y0 + h} Z")  # fmt: skip
        inner = (f"M{x0 + 12},{y0 + 14} C140,{y0 + 14 + bow * 1.4} 260,{y0 + 14 + bow * 1.4} {x1 - 12},{y0 + 14} "
                 f"L{x1 - 12},{y0 + h - 22} C260,{y0 + h - 22 + bow * 1.4} 140,{y0 + h - 22 + bow * 1.4} "
                 f"{x0 + 12},{y0 + h - 22} Z")  # fmt: skip
        out += [*_face(panel, paint, 3.0), *_face(inner, SCREEN, 1.6)]
    else:
        out += _face(_rr(x0, y0, x1 - x0, h, 8), paint, 3.0)
        out += _glass(x0 + 10, y0 + 10, x1 - x0 - 20, h - 30, 3)
    out.append(_ell(x1 - 30, y0 + h - 10, 4, 4, LIGHT, 1.0))
    out.append(_highlight(f"M{x0 + 8},{y0 + 40} C{x0 + 8},{y0 + 20} {x0 + 14},{y0 + 10} {x0 + 30},{y0 + 8}", 5, 0.5))
    return _label(out, label)


def tv(paint: str, fill: Fill, label: str | None, form: str = "flat") -> list[str]:
    """A TV on two feet, wider than a monitor and with no central stand: ``flat`` or ``curved``."""
    x0, x1, y0, h = 28.0, 372.0, 88.0, 206.0
    foot = _shade(fill.base, 0.2)
    out = [
        _shadow(200, 352, 170),
        *_face(_poly((92, y0 + h - 6), (112, y0 + h - 6), (84, 350), (58, 350)), foot),
        *_face(_poly((288, y0 + h - 6), (308, y0 + h - 6), (342, 350), (316, 350)), foot),
    ]
    if form == "curved":
        panel = (f"M{x0},{y0} C140,{y0 + 30} 260,{y0 + 30} {x1},{y0} L{x1},{y0 + h} "
                 f"C260,{y0 + h + 30} 140,{y0 + h + 30} {x0},{y0 + h} Z")  # fmt: skip
        inner = (f"M{x0 + 12},{y0 + 14} C140,{y0 + 40} 260,{y0 + 40} {x1 - 12},{y0 + 14} L{x1 - 12},{y0 + h - 14} "
                 f"C260,{y0 + h + 14} 140,{y0 + h + 14} {x0 + 12},{y0 + h - 14} Z")  # fmt: skip
        out += [*_face(panel, paint, 3.0), *_face(inner, SCREEN, 1.6)]
    else:
        out += _face(_rr(x0, y0, x1 - x0, h, 6), paint, 3.0)
        out += _glass(x0 + 10, y0 + 10, x1 - x0 - 20, h - 22, 3)
    out.append(_ell(200, y0 + h - 5, 4, 3, LIGHT, 1.0))
    out.append(_highlight(f"M{x0 + 8},{y0 + 40} C{x0 + 8},{y0 + 20} {x0 + 14},{y0 + 10} {x0 + 30},{y0 + 8}", 5, 0.5))
    return _label(out, label)


CONTACT = "#d8b56a"


def _microsd(x: float, y: float, w: float, h: float) -> str:
    """A microSD card's outline: a step cut into its right side below the contacts."""
    return (f"M{x},{y} L{x + w},{y} L{x + w},{y + 106} L{x + w - 22},{y + 128} L{x + w - 22},"
            f"{y + 170} L{x + w},{y + 190} L{x + w},{y + h} L{x},{y + h} Z")  # fmt: skip


def memory_card(paint: str, fill: Fill, label: str | None, form: str = "sd") -> list[str]:
    """A memory card, front, its edge seen at the right: an ``sd`` card with a clipped corner, gold
    contacts and a lock switch, or a ``microsd`` card with a step in one side and a row of
    contacts."""
    if form == "microsd":
        x, y, w, h = 90.0, 40.0, 216.0, 306.0
        out = [_shadow(x + w / 2 + 7, y + h + 4, w / 2 + 16)]
        out += _face(_microsd(x + 12, y - 8, w, h), _shade(fill.base, 0.3))
        outline = _microsd(x, y, w, h)
        out += _face(outline, paint, 3.0)
        out += _face(_rr(x + 22, y + 150, w - 70, h - 170, 8), _tint(fill.base, 0.35), 1.6)
        out += [_rect(x + 14 + 24 * i, y + 14, 16, 48, CONTACT, 2, 1.2) for i in range(8)]
    else:
        x, y, w, h = 76.0, 36.0, 240.0, 312.0
        outline = f"M{x},{y} L{x + w - 48},{y} L{x + w},{y + 48} L{x + w},{y + h} L{x},{y + h} Z"
        edge = f"M{x + 14},{y - 9} L{x + w - 34},{y - 9} L{x + w + 14},{y + 39} L{x + w + 14},{y + h - 9} L{x + w},{y + h} L{x},{y} Z"
        out = [_shadow(x + w / 2 + 7, y + h + 4, w / 2 + 16)]
        out += _face(edge, _shade(fill.base, 0.3))
        out += _face(outline, paint, 3.0)
        out += _face(_rr(x + 22, y + 120, w - 44, h - 142, 10), _tint(fill.base, 0.35), 1.6)
        out += [_rect(x + 14, y + 128, 14, 50, "#b8c2cc", 3, 1.6)]
        out += [_rect(x + 20 + 22 * i, y + 14, 15, 54, CONTACT, 2, 1.2) for i in range(8)]
    out.append(_highlight(f"M{x + 10},{y + 90} L{x + 10},{y + h - 30}", 5, 0.5))
    return _label(out, label)


def dishwasher_tablets(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A tub of dishwasher tablets seen from a little above, its label showing a tablet, and three
    tablets stood beside it."""
    x, y, w, h, dx, dy = 54.0, 110.0, 228.0, 232.0, 40.0, 40.0
    out = [_shadow(210, 346, 168), *_box(x, y, w, h, dx, dy, paint, fill)]
    out += _face(_poly((x - 6, y - 2), (x + dx - 6, y - dy - 2), (x + w + dx + 6, y - dy - 2),
                       (x + w + 6, y - 2), (x + w + 6, y + 22), (x - 6, y + 22)),
                 _shade(fill.base, 0.2), 2.0)  # fmt: skip
    out += _face(_rr(x + 24, y + 56, w - 48, h - 92, 10), PAPER2, 1.6)
    out += [_rect(x + w / 2 - 46, y + 104, 92, 34, "#4f8fd6", 8, 1.4),
            _rect(x + w / 2 - 46, y + 104, 46, 34, "#f4f4ee", 8, 1.4),
            _ell(x + w / 2, y + 121, 9, 9, "#c8312e", 1.2)]  # fmt: skip
    for i in range(3):
        ty = 266 + 26 * i
        out += [_rect(300, ty, 66, 24, "#f4f4ee", 6, 1.6), _rect(333, ty, 33, 24, "#4f8fd6", 6, 1.6)]
    out.append(_highlight(f"M{x + 10},{y + 40} L{x + 10},{y + h - 30}", 5, 0.5))
    return _label(out, label)


SHAPES = {
    "smartphone": smartphone, "basic_phone": basic_phone, "laptop": laptop, "desktop": desktop,
    "tablet": tablet, "e_reader": e_reader, "phone_case": phone_case,
    "screen_protector": screen_protector, "charger": charger, "cable": cable,
    "earbuds": earbuds, "laptop_sleeve": laptop_sleeve, "mouse": mouse, "keyboard": keyboard,
    "monitor": monitor, "dishwasher_tablets": dishwasher_tablets, "tv": tv,
    "memory_card": memory_card,

}  # fmt: skip
register(SHAPES)
