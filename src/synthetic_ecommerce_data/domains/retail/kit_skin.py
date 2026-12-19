"""Facial cleansers, deodorants and nail polish for the retail drawing kit (gen#957).

===============  ===========================================  =====================================
shape            draws                                        params
===============  ===========================================  =====================================
facial_cleanser  a cleanser's pack, upright, in the pack's    texture (foaming, gel, oil, micellar,
                 color: the ``texture`` draws the pack (a     balm, clay), skin_type (any word:
                 foam pump bottle, a tube on its flip cap,    printed)
                 a square oil pump bottle, a bottle with
                 a flip cap, a low jar, a tall jar with
                 grains), and the label prints the product
                 word over the ``skin_type``
deodorant        a deodorant, upright, in the pack's color:   applicator (roll-on, stick, spray,
                 the ``applicator`` draws the pack (a domed   gel), scent (unscented, citrus,
                 roll-on, an oval stick on its twist base, a  sandalwood, aloe vera, sea breeze,
                 can under its actuator, a clear gel stick    cedarwood)
                 with a window), with a band in the
                 ``scent``'s tone that prints the scent
nail_polish      a nail polish bottle, upright, the polish    finish (gloss, matte, shimmer,
                 in the SKU's color: the ``finish`` draws     glitter, metallic, gel effect), wear
                 the glass's sheen (a gloss streak, a flat    (quick dry, long wear, chip
                 coat, a few sparkles, many glitter flecks,   resistant, strengthening)
                 bright metal bands, a domed gel top), and
                 the ``wear`` draws the cap (a short wide
                 cap, a tall slim one, a ribbed one, one
                 with a ring)
===============  ===========================================  =====================================

Each is drawn large, lit on its left and shaded on its right over a ground shadow, so it fills over
half the product area (#1207); a spray deodorant's can is too slim to, at its measured floor.

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a cleanser's ``texture``, a deodorant's ``applicator`` or a polish's ``finish``
draws what its title states (gen#512).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    PAPER,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_bath_shave import _lit_path
from synthetic_ecommerce_data.domains.retail.kit_beauty import _box, _pump, _quarter, _round
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: The grey of a pump, a cap and a printed word.
GREY = "#5a5d63"
STEEL = "#b8bec6"
#: A deodorant's band, one tone per scent.
BAND = {"unscented": "#e8e8e4", "citrus": "#f2b53a", "sandalwood": "#a8714a",
        "aloe vera": "#7fbf6a", "sea breeze": "#5fa8d0", "cedarwood": "#7a5a3a"}  # fmt: skip
#: The bands dark enough that the scent is printed on them in white.
DARK_BANDS = frozenset({"sandalwood", "cedarwood"})
#: A pack whose red, green and blue add up to less than this prints its product word in white.
DARK_PACK = 300


def facial_cleanser(
    paint: str,
    fill: Fill,
    label: str | None,
    texture: str = "foaming",
    skin_type: str = "",
) -> list[str]:
    """A facial cleanser's pack, upright: its form by ``texture``, its label printing the
    product word over the ``skin_type``."""
    lid = _shade(fill.base, 0.3)
    out = [_LIT_DEFS, _shadow(200, 354, 135)]
    if texture == "gel":  # a squeeze tube standing on its flip cap
        out += [
            *_lit_path(
                "M82,44 L318,44 L292,300 Q290,310 280,310 L120,310 Q110,310 108,300 Z", paint
            ),
            *_lit_path(_box(78, 30, 322, 54, 3), _shade(fill.base, 0.15), LW_DETAIL),
            _line(" ".join(f"M{x},34 L{x},50" for x in range(90, 316, 12)), LW_DETAIL),
            *_lit_path(_box(112, 306, 288, 358, 12), lid),
        ]
        cx, cy, width = 200, 160, 170
    elif texture == "oil":  # a square glass bottle under a long-nozzled pump
        out += [
            *_pump(186, 110, GREY),
            *_quarter(paint, fill, 92, 264, 46, 110, 358, 18),
            _path("M92,128 L264,128 L264,150 L92,150 Z", _tint(fill.base, 0.4), LW_DETAIL),
        ]
        cx, cy, width = 178, 226, 144
    elif texture == "micellar":  # a tall bottle under a flip cap
        out += [
            *_lit_path(_box(126, 32, 246, 104, 10), lid),
            _line("M126,74 L246,74", LW_DETAIL),
            *_lit_path(_box(140, 28, 196, 38, 3), GREY, LW_DETAIL),
            *_quarter(paint, fill, 92, 264, 46, 98, 358, 46),
        ]
        cx, cy, width = 178, 220, 144
    elif texture == "balm":  # a low jar under its lid
        out += [
            *_lit_path(_round(46, 354, 180, 360, 10), paint),
            *_lit_path(_box(34, 118, 366, 196, 14), lid),
            _line("M34,180 L366,180", LW_DETAIL),
        ]
        cx, cy, width = 200, 256, 220
    elif texture == "clay":  # a tall jar, its lid, the grains of the clay at the rim
        out += [
            *_lit_path(_round(72, 328, 116, 360, 10), paint),
            *_lit_path(_box(62, 52, 338, 124, 14), lid),
            _line("M62,108 L338,108", LW_DETAIL),
            *(_ell(88 + 22.4 * i, 138 + 9 * (i % 2), 4.5, 4.5, GREY, 1) for i in range(11)),
        ]
        cx, cy, width = 200, 222, 200
    else:  # foaming: a round-shouldered bottle under a wide foam pump
        out += [
            *_pump(192, 110, GREY),
            *_lit_path(_round(90, 310, 110, 360, 50), paint),
        ]
        cx, cy, width = 200, 222, 176
    out.append(_rect(cx - width / 2, cy - 34, width, 92, PAPER, 8, LW_DETAIL))
    if label:
        out.append(_word(label, cx, cy, width - 16, 24))
    if skin_type:
        out.append(_word(f"{skin_type.title()} Skin", cx, cy + 34, width - 16, 18, GREY))
    return out


def deodorant(
    paint: str,
    fill: Fill,
    label: str | None,
    applicator: str = "roll-on",
    scent: str = "unscented",
    protection: str = "",
) -> list[str]:
    """A deodorant, upright: its pack by ``applicator``, a band in the ``scent``'s tone, and
    a mark for its ``protection`` when it states one (a drop, or a struck-out 'Al')."""
    band = BAND.get(scent, BAND["unscented"])
    lid = _shade(fill.base, 0.3)
    out = [_LIT_DEFS, _shadow(200, 354, 115)]
    if applicator == "stick":  # an oval stick on its twist base
        x0, x1 = 106, 294
        out += [
            *_lit_path(_box(128, 330, 272, 360, 8), GREY, LW_DETAIL),
            *_lit_path(_box(x0, 112, x1, 344, 26), paint),
            *_lit_path("M106,122 L106,84 Q106,30 160,30 L240,30 Q294,30 294,84 L294,122 Z", lid),
        ]
    elif applicator == "spray":  # a can under its actuator
        x0, x1 = 130, 270
        out += [
            *_lit_path(_box(158, 30, 242, 90, 12), lid),
            _rect(238, 46, 14, 10, GREY, 2, LW_DETAIL),
            *_lit_path(_round(x0, x1, 112, 360, 6), paint),
            *_lit_path("M130,122 Q134,86 170,82 L230,82 Q266,86 270,122 Z", STEEL, LW_DETAIL),
        ]
    elif applicator == "gel":  # a clear stick, the gel seen through a window
        x0, x1 = 106, 294
        out += [
            *_lit_path(_box(x0, 108, x1, 358, 16), paint),
            *_lit_path(_box(x0, 32, x1, 118, 18), lid),
            *_lit_path(_box(150, 130, 250, 184, 10), _tint("#9fd4e8", 0.3), LW_DETAIL),
        ]
    else:  # roll-on: a rounded bottle under a tall domed cap
        x0, x1 = 104, 296
        out += [
            *_lit_path(_box(x0, 150, x1, 358, 36), paint),
            *_lit_path(_box(134, 146, 266, 162, 3), STEEL, LW_DETAIL),
            *_lit_path("M108,152 L108,98 Q108,30 200,30 Q292,30 292,98 L292,152 Z", lid),
        ]
    out += _lit_path(f"M{x0},232 L{x1},232 L{x1},278 L{x0},278 Z", band, LW_DETAIL)
    if protection == "antiperspirant":  # a drop
        out.append(_path("M200,188 Q184,212 184,216 A16,14 0 0 0 216,216 Q216,212 200,188 Z",
                         "#5fa8d0", LW_DETAIL))  # fmt: skip
    elif protection == "aluminum-free":  # 'Al' struck out in a circle
        out += [_ell(200, 208, 19, 19, "#ffffff", LW_DETAIL), _word("Al", 200, 208, 24, 16, GREY),
                _line("M187,223 L213,193", LW_DETAIL)]  # fmt: skip
    ink = "#ffffff" if scent in DARK_BANDS else GREY
    out.append(_word(scent.title(), 200, 255, x1 - x0 - 16, 19, ink))
    if label:
        on_dark = sum(int(fill.base[i : i + 2], 16) for i in (1, 3, 5)) < DARK_PACK
        out.append(_word(label, 200, 304, x1 - x0 - 16, 21, "#ffffff" if on_dark else INK))
    return out


def nail_polish(
    paint: str,
    fill: Fill,
    label: str | None,
    finish: str = "gloss",
    wear: str = "long wear",
) -> list[str]:
    """A nail polish bottle, upright: the glass's sheen by ``finish``, the cap by ``wear``."""
    out = [_LIT_DEFS, _shadow(200, 354, 135)]
    if wear == "quick dry":  # a short wide cap
        out += _lit_path(_box(128, 56, 272, 140, 16), GREY)
    elif wear == "chip resistant":  # a ribbed cap
        out += _lit_path(_box(146, 32, 254, 140, 10), GREY)
        out.append(
            _line(" ".join(f"M{x},42 L{x},134" for x in range(158, 250, 12)), LW_DETAIL, "", STEEL)
        )
    elif wear == "strengthening":  # a cap with a steel ring
        out += _lit_path(_box(148, 32, 252, 140, 10), GREY)
        out += _lit_path(_box(142, 104, 258, 124, 4), STEEL, LW_DETAIL)
    else:  # long wear: a tall slim cap
        out += _lit_path(_box(156, 30, 244, 140, 18), GREY)
    glass = _box(80, 148, 320, 358, 40)
    out += [
        *_lit_path(_box(152, 134, 248, 156, 4), _tint(fill.base, 0.5), LW_DETAIL),
        *_lit_path(glass, paint),
    ]
    if finish == "matte":  # a flat coat, lit but with no streak
        out += _lit_path(_box(94, 162, 306, 344, 30), _shade(fill.base, 0.12), 0)
    elif finish == "shimmer":
        out += [_ell(130 + 35 * i, 216 + 40 * (i % 3), 5.5, 5.5, "#ffffff", 0.5) for i in range(5)]
    elif finish == "glitter":
        tones = ("#ffffff", "#f2d24a", "#c0c6ce")
        out += [_ell(104 + 19 * (i % 11), 196 + 22 * (i // 11) * 2 + 8 * (i % 3), 4.4, 4.4,
                     tones[i % 3], 0.4) for i in range(33)]  # fmt: skip
    elif finish == "metallic":
        out += [_path(f"M81,{y} L319,{y} L319,{y + 18} L81,{y + 18} Z", _tint(fill.base, 0.55), 0)
                for y in (200, 250, 300)]  # fmt: skip
    elif finish == "gel effect":
        out += [_ell(200, 176, 104, 20, _tint(fill.base, 0.35), LW_DETAIL),
                _highlight("M108,212 Q200,192 292,212", 9, 0.7)]  # fmt: skip
    if finish not in ("matte",):
        out.append(_highlight("M102,196 L104,312", 9, 0.5))
    return _label(out, label)


SHAPES = {"facial_cleanser": facial_cleanser, "deodorant": deodorant, "nail_polish": nail_polish}
register(SHAPES)
