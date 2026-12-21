"""Cup shapes for the retail drawing kit (gen#620).

Every cup kind of the catalogue has a drawing of its own: a shopper who searches ``cup`` sees a
tumbler, a paper cup, a measuring jug and a baby's sippy cup as the different things they are, not
the one mug shape the first cups shared. Outlines are the kit's ink, and the record's fill (color
and pattern) paints the main surface. A mug keeps ``mug`` in :mod:`kit_surfaces`.

===============  =============================================  ==========================
shape            draws                                          params
===============  =============================================  ==========================
tumbler          a tall insulated tumbler with a sliding lid    lid (slide, none)
tea_cup          a tea cup with a handle, on its saucer         (none)
travel_cup       a tapered cup with a domed sip lid and grip    grip (band, plain)
espresso_cup     two small espresso cups on saucers, or one     cups (2, 1)
                 (each copy of a set's pack)
party_cup        a tapered plastic cup with a rolled rim,       stack (single, stacked)
                 alone or with a second cup nested in it
paper_cup        a paper cup with a seam, a printed band and    band (printed, plain)
                 a curled lip
sippy_cup        a toddler's cup: two handles and a spout lid   handles (two, none)
measuring_cup    a measuring jug with a spout, a handle and     marks (metric, plain)
                 graduation marks
===============  =============================================  ==========================

A drawing never prints a size, a volume or a count: a style's SKUs share one image per colorway.
Every param is a string with a default, so each shape also draws bare. The lid, the saucer's
coffee and a sleeve's band are never the product's color; the fill paints the main surface only.

Every cup except the paper cup fills at least half of the product area (#1208): it is drawn
large, its body lit at the left and shaded at the right (the household kit's ``hh-lit``), its lid,
saucer and handle lit the same way, and it stands on a ground shadow.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_decor import _ell, _label
from synthetic_ecommerce_data.domains.retail.kit_garments import _dark
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _face, _lit, _rim_ell
from synthetic_ecommerce_data.domains.retail.kit_utensils import _shadow

LID = "#f4f1ea"
COFFEE = "#5a3b28"
SAUCER = "#f4f1ea"


def _lit_part(d: str, color: str, width: float = 2.6) -> list[str]:
    """A part that is not the product's paint (a lid, a band, a handle), lit like the face."""
    return [_path(d, color, width), _lit(d)]


def tumbler(paint: str, fill: Fill, label: str | None, lid: str = "slide") -> list[str]:
    """A tall insulated tumbler; ``slide`` shows a sliding lid with its slot, ``none`` an open top."""
    dark = _shade(fill.base, 0.3)
    out = [
        _LIT_DEFS,
        _shadow(200, 362, 104),
        *_face("M78,104 L322,104 L296,344 Q294,360 276,360 L124,360 Q106,360 104,344 Z", paint, ' class="tumbler"'),
        _line("M90,214 L310,214", 2.4, ' stroke-opacity=".45"'),
        _highlight("M100,132 L122,334", 7, 0.45),
    ]
    if lid.lower() == "none":
        out += [_ell(200, 104, 122, 16, _tint(fill.base, 0.25)), _dark(_rim_ell(200, 106, 108, 11), 0.25)]
    else:
        out += [
            *_lit_part("M72,106 L328,106 L328,80 Q328,64 312,64 L88,64 Q72,64 72,80 Z", LID),
            _path("M136,80 L264,80 L264,90 L136,90 Z", dark, 2.4),
            _line("M168,64 L168,52 Q168,46 176,46 L224,46 Q232,46 232,52 L232,64", 3.4),
        ]
    return _label(out, label)


def tea_cup(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A tea cup with a ring handle on a saucer."""
    handle = _tint(fill.base, 0.1) if fill.base.startswith("#") else paint
    out = [
        _LIT_DEFS,
        _shadow(200, 360, 172),
        *_lit_part(_rim_ell(200, 326, 180, 32), SAUCER),
        _ell(200, 318, 110, 14, _shade(SAUCER, 0.08), 2.4),
        *_lit_part("M292,150 Q378,142 376,216 Q374,288 288,284 L292,254 Q346,254 348,216 Q350,176 296,178 Z", handle),
        *_face("M56,118 L344,118 Q344,214 302,274 Q266,318 200,320 Q134,318 98,274 Q56,214 56,118 Z", paint, ' class="cup"'),
        _ell(200, 118, 144, 22, LID),
        _ell(200, 121, 124, 15, COFFEE, 2.4),
        _highlight("M80,150 Q88,226 128,276", 6, 0.45),
    ]
    return _label(out, label)


def travel_cup(paint: str, fill: Fill, label: str | None, grip: str = "band") -> list[str]:
    """A tapered travel cup with a domed sip lid; ``band`` adds a grip sleeve around the middle."""
    dark = _shade(fill.base, 0.3)
    out = [
        _LIT_DEFS,
        _shadow(200, 362, 100),
        *_face("M72,126 L328,126 L296,344 Q294,360 276,360 L124,360 Q106,360 104,344 Z", paint, ' class="cup"'),
    ]
    if grip.lower() != "plain":
        out += _lit_part("M82,198 L318,198 L305,290 L95,290 Z", dark)
    out += [
        *_lit_part("M62,128 L338,128 L338,104 Q338,92 326,92 L74,92 Q62,92 62,104 Z", LID),
        *_lit_part("M84,92 Q94,48 200,44 Q306,48 316,92 Z", LID),
        _ell(246, 68, 26, 7, dark, 2.4),
        _line("M62,128 L338,128", 3.4),
        _highlight("M94,152 L116,334", 7, 0.45),
    ]
    return _label(out, label)


def _small_cup(cx: float, k: float, paint: str, base: str) -> list[str]:
    """One espresso cup on its saucer, centered on ``cx``, its saucer's foot on the ground line
    and ``k`` times the size of a lone cup. A lone cup is about as wide as it is tall, so a set's
    copies, laid two across, still fill the picture (#1208)."""

    def x(v: float) -> str:
        return f"{cx + v * k:.1f}"

    def y(v: float) -> str:
        return f"{354 - (354 - v) * k:.1f}"

    handle = _tint(base, 0.1) if base.startswith("#") else paint
    return [
        *_lit_part(_rim_ell(cx, float(y(328)), 132 * k, 30 * k), SAUCER, 2.4),
        _ell(cx, float(y(320)), 81 * k, 13 * k, _shade(SAUCER, 0.08), 2.2),
        *_lit_part(f"M{x(81)},{y(146)} Q{x(138)},{y(138)} {x(136.5)},{y(206)} Q{x(135)},{y(272)} {x(72)},{y(268)} L{x(75)},{y(240)} Q{x(114)},{y(240)} {x(115.5)},{y(206)} Q{x(117)},{y(170)} {x(82.5)},{y(174)} Z", handle, 2.4),
        *_face(f"M{x(-100.5)},{y(120)} L{x(100.5)},{y(120)} Q{x(99)},{y(262)} {x(43.5)},{y(318)} L{x(-43.5)},{y(318)} Q{x(-99)},{y(262)} {x(-100.5)},{y(120)} Z", paint, ' class="cup"'),
        _ell(cx, float(y(120)), 100.5 * k, 20 * k, LID, 2.4),
        _ell(cx, float(y(122)), 85.5 * k, 13 * k, COFFEE, 2.2),
        _highlight(f"M{x(-84)},{y(150)} Q{x(-75)},{y(232)} {x(-45)},{y(290)}", 6 * k, 0.45),
    ]


def espresso_cup(paint: str, fill: Fill, label: str | None, cups: str = "2") -> list[str]:
    """Two espresso cups on saucers side by side, or (``cups`` "1", each copy of a set's pack)
    one cup on its saucer filling the picture, so a set of 4 draws four cups (#1208)."""
    if cups == "1":
        out = [_LIT_DEFS, _shadow(190, 358, 126), *_small_cup(190, 1.0, paint, fill.base)]
    else:
        out = [
            _LIT_DEFS,
            _shadow(200, 358, 180),
            *_small_cup(108, 0.64, paint, fill.base),
            *_small_cup(288, 0.64, paint, fill.base),
        ]
    return _label(out, label)


def party_cup(paint: str, fill: Fill, label: str | None, stack: str = "single") -> list[str]:
    """A tapered plastic party cup with a rolled rim; ``stacked`` nests a second cup in it."""
    tint = _tint(fill.base, 0.2) if fill.base.startswith("#") else paint
    rim = _tint(fill.base, 0.25) if fill.base.startswith("#") else paint
    out: list[str] = [_LIT_DEFS, _shadow(200, 362, 100)]
    if stack.lower() == "stacked":
        out += [
            *_lit_part("M76,56 L324,56 L304,200 L96,200 Z", tint),
            *_lit_part("M68,58 L332,58 L332,44 Q332,36 324,36 L76,36 Q68,36 68,44 Z", rim),
        ]
    out += [
        *_face("M64,114 L336,114 L298,344 Q296,360 278,360 L122,360 Q104,360 102,344 Z", paint, ' class="cup"'),
        _line("M74,176 L326,176 M84,236 L316,236 M94,296 L306,296", 2.2, ' stroke-opacity=".35"'),
        *_lit_part("M56,116 L344,116 L344,96 Q344,86 334,86 L66,86 Q56,86 56,96 Z", rim),
        _highlight("M90,140 L118,334", 7, 0.45),
    ]
    return _label(out, label)


def paper_cup(paint: str, fill: Fill, label: str | None, band: str = "printed") -> list[str]:
    """A paper cup: a side seam, a curled lip and (``printed``) a band of the product's color."""
    body = "#fbfaf6"
    out = [
        _path("M100,120 L300,120 L268,340 Q266,350 254,350 L146,350 Q134,350 132,340 Z", body),
        _line("M296,140 L266,330", 2.4, ' stroke-opacity=".5"'),
    ]
    if band.lower() == "plain":
        out.append(_line("M108,190 L292,190", 2.4, ' stroke-opacity=".4"'))
    else:
        out.append(_path("M110,190 L290,190 L280,274 L120,274 Z", paint))
    out += [
        _path("M94,120 L306,120 Q306,102 296,100 L104,100 Q94,102 94,120 Z", _tint(fill.base, 0.3) if fill.base.startswith("#") else paint),
        _line("M94,120 L306,120", 3.4),
        _highlight("M118,142 L136,326", 5, 0.5),
    ]
    return _label(out, label)


def sippy_cup(paint: str, fill: Fill, label: str | None, handles: str = "two") -> list[str]:
    """A toddler's cup: a rounded body, a spout lid and (``two``) a handle on each side."""
    dark = _shade(fill.base, 0.3)
    grip = _tint(fill.base, 0.2) if fill.base.startswith("#") else paint
    out: list[str] = [_LIT_DEFS, _shadow(200, 364, 110)]
    if handles.lower() != "none":
        out += [
            *_lit_part("M88,190 Q18,186 20,258 Q22,326 90,320 L92,290 Q52,292 52,258 Q52,218 90,222 Z", grip),
            *_lit_part("M312,190 Q382,186 380,258 Q378,326 310,320 L308,290 Q348,292 348,258 Q348,218 310,222 Z", grip),
        ]
    out += [
        *_face("M84,156 L316,156 Q342,262 318,342 Q310,364 282,364 L118,364 Q90,364 82,342 Q58,262 84,156 Z", paint, ' class="cup"'),
        *_lit_part("M74,158 L326,158 L326,130 Q326,114 310,114 L90,114 Q74,114 74,130 Z", dark, 2.8),
        *_lit_part("M158,114 Q158,74 180,56 L220,56 Q242,74 242,114 Z", LID),
        _path("M180,56 Q180,30 200,28 Q220,30 220,56 Z", dark, 2.6),
        _highlight("M100,186 Q90,262 102,334", 7, 0.45),
    ]
    return _label(out, label)


def measuring_cup(paint: str, fill: Fill, label: str | None, marks: str = "metric") -> list[str]:
    """A measuring jug: a pouring spout, a handle and (``metric``) graduation marks down the side."""
    handle = _tint(fill.base, 0.1) if fill.base.startswith("#") else paint
    out = [
        _LIT_DEFS,
        _shadow(196, 360, 104),
        *_lit_part("M292,126 Q380,120 378,214 Q376,302 284,302 L286,270 Q344,270 346,214 Q348,158 292,158 Z", handle),
        *_face("M40,78 L68,98 L68,110 L312,110 L294,340 Q292,358 272,358 L118,358 Q98,358 96,340 L80,150 Q76,112 40,78 Z", paint, ' class="jug"'),
        _ell(190, 110, 122, 13, LID, 2.4),
    ]
    if marks.lower() != "plain":
        for i, y in enumerate((178, 226, 274, 322)):
            half = 40 if i % 2 == 0 else 24
            out.append(_line(f"M{118 + (4 - i) * 3},{y} L{118 + (4 - i) * 3 + half},{y}", 2.6, ' stroke-opacity=".7"'))
    out.append(_highlight("M98,150 L112,334", 7, 0.45))
    return _label(out, label)


SHAPES = {
    "tumbler": tumbler, "tea_cup": tea_cup, "travel_cup": travel_cup, "espresso_cup": espresso_cup,
    "party_cup": party_cup, "paper_cup": paper_cup, "sippy_cup": sippy_cup, "measuring_cup": measuring_cup,
}  # fmt: skip
register(SHAPES)
