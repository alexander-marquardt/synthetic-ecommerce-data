"""The Beauty department's bath and shaving shapes (gen#1112, slice 3).

Each is drawn as it is sold, lit on one side and shaded on the other over a ground shadow
(#1207). The bottle and the card fill over half the product area; a can is too slim to, at its
true outline, so ``tests/test_personal_care_fill_1207.py`` names its measured floor and why.

====================  ==========================================  ================================
shape                 draws                                       params
====================  ==========================================  ================================
body_wash_bottle      a bottle in three-quarter view under a      wash_finish (creamy, foaming,
                      flip cap, or a pump for a foaming wash; a   exfoliating, silky), scent (any
                      window shows the wash (a cream, bubbles,    word: printed on the band)
                      grains, a sheen), and a band prints the
                      scent
razor_cartridge_pack  a card with a clear blister of four         blades (3-blade, 4-blade,
                      cartridges: each head holds its blades and  5-blade), cartridge_strip (aloe,
                      a lubricating strip in the strip's tone     shea, charcoal, cooling)
shave_gel_can         a can under its actuator, a band in         scent (any word: printed),
                      the scent's tone that prints the scent,     skin_type (sensitive, normal,
                      and the skin type printed below it          dry: printed with a mark)
====================  ==========================================  ================================

Each param's values are the lower-cased attribute values of the spec rows (``type_specs/
shower_gel.py``, ``razor_cartridges.py`` and ``shave_gel.py``), so a derived style that swaps the
finish, the scent, the blade count, the strip or the skin type draws what it states (gen#512).
The shapes join :data:`kit.SHAPES` when :func:`kit.register_all` imports this module, as every
``kit_*`` module.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _line,
    _path,
    _shade,
    _tint,
    _word,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _lit, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: The grey of a pump, a cap and a printed word, and the steel of a can's shoulder.
GREY = "#5a5d63"
STEEL = "#b8bec6"
#: A cartridge's lubricating strip, one tone per strip.
STRIP = {"aloe": "#7fbf6a", "shea": "#efe2c4", "charcoal": "#3a3a3c", "cooling": "#7fc6e6"}
#: A shave gel's scent band, one tone per scent; another scent takes the pale default.
SCENT_BAND = {"aloe vera": "#7fbf6a", "menthol": "#7fd3c6", "sandalwood": "#a8714a",
              "unscented": "#e8e8e4", "coconut": "#efe8d8"}  # fmt: skip
DARK = frozenset({"sandalwood"})


def _lit_path(d: str, paint: str, width: float = 3, light: str = "hh-lit") -> list[str]:
    """A face in ``paint`` with the light laid over it (``hh-lit`` across, ``hh-tube`` down)."""
    return [_path(d, paint, width), _lit(d, light)]


def _window(finish: str) -> list[str]:
    """The window of a body wash bottle, showing the wash by ``finish``."""
    if finish == "foaming":  # bubbles
        return [_rect(130, 128, 104, 84, "#f4f7fa", 10, LW_DETAIL),
                *(_ell(cx, cy, r, r, "#ffffff", LW_DETAIL)
                  for cx, cy, r in ((156, 152, 12), (198, 146, 9), (176, 186, 14), (216, 188, 8)))]  # fmt: skip
    if finish == "exfoliating":  # a clear gel holding grains
        return [_rect(130, 128, 104, 84, "#e6f0e8", 10, LW_DETAIL),
                *(_ell(cx, cy, 3.5, 3.5, "#a8714a", LW_DETAIL)
                  for cx in (148, 170, 192, 214) for cy in (146, 170, 194))]  # fmt: skip
    if finish == "silky":  # a pearly sheen in waves
        return [_rect(130, 128, 104, 84, "#ece6f2", 10, LW_DETAIL),
                _line("M140,150 Q160,138 180,150 T220,150 M140,170 Q160,158 180,170 T220,170 "
                      "M140,190 Q160,178 180,190 T220,190", LW_DETAIL, stroke="#9a8ab6")]  # fmt: skip
    return [_rect(130, 128, 104, 84, "#f4efe6", 10, LW_DETAIL)]  # creamy: an opaque cream


def body_wash_bottle(
    paint: str,
    fill: Fill,
    label: str | None,
    scent: str = "unscented",
    wash_finish: str = "creamy",
) -> list[str]:
    """A body wash bottle in three-quarter view: a pump for a foaming wash, a flip cap else, a
    window by the finish and a band that prints the scent."""
    lid = _shade(fill.base, 0.3)
    front = "M104,118 Q104,96 130,94 L244,94 Q252,104 252,126 L252,346 Q252,362 236,362 L122,362 Q104,362 104,346 Z"
    side = "M252,126 Q252,104 244,94 L264,88 Q300,96 302,120 L302,336 Q302,352 286,354 L252,362 Z"
    out = [_LIT_DEFS, _shadow(204, 362, 120)]
    if wash_finish == "foaming":  # a pump head on its stem
        out += [*_lit_path("M142,96 L142,72 Q142,64 150,64 L240,64 Q248,64 248,72 L250,94 Z", GREY, 3, "hh-tube"),
                _rect(186, 40, 20, 26, GREY, 3), _rect(146, 24, 100, 20, GREY, 5),
                _rect(242, 28, 40, 12, GREY, 3, LW_DETAIL)]  # fmt: skip
    else:  # a flip cap
        out += [*_lit_path("M140,94 L140,52 Q140,38 154,38 L236,38 Q250,38 252,52 L254,92 Z", lid, 3, "hh-tube"),
                _line("M144,58 L250,58", LW_DETAIL)]  # fmt: skip
    out += [*_lit_path(side, _shade(fill.base, 0.25)), *_lit_path(front, paint)]
    out += _window(wash_finish)
    out += [_rect(104, 236, 148, 40, _tint(fill.base, 0.6), 2, LW_DETAIL),
            _word(scent.title(), 178, 256, 130, 18, GREY)]  # fmt: skip
    if label:
        out.append(_word(label, 178, 312, 130, 24, "#ffffff"))
    return out


def _cartridge(cx: float, cy: float, blades: int, strip: str) -> list[str]:
    """One cartridge head seen face on: its blades and its strip on top."""
    out = [*_lit_path(f"M{cx - 48},{cy - 20} Q{cx - 48},{cy - 30} {cx - 38},{cy - 30} L{cx + 38},{cy - 30} "
                      f"Q{cx + 48},{cy - 30} {cx + 48},{cy - 20} L{cx + 48},{cy + 20} Q{cx + 48},{cy + 30} "
                      f"{cx + 38},{cy + 30} L{cx - 38},{cy + 30} Q{cx - 48},{cy + 30} {cx - 48},{cy + 20} Z",
                      "#3a3d42", LW_DETAIL),
           _rect(cx - 44, cy - 27, 88, 10, STRIP.get(strip, STRIP["aloe"]), 2, LW_DETAIL)]  # fmt: skip
    step = 40 / max(blades, 1)
    out.append(_line(" ".join(f"M{cx - 40:g},{cy - 10 + i * step:.1f} L{cx + 40:g},{cy - 10 + i * step:.1f}"
                              for i in range(blades)), 1.8, stroke="#d0d6dc"))  # fmt: skip
    return out


def razor_cartridge_pack(
    paint: str,
    fill: Fill,
    label: str | None,
    blades: str = "3-blade",
    cartridge_strip: str = "aloe",
) -> list[str]:
    """A blister card of four razor cartridges, each with its blades and strip."""
    count = int(blades.split("-")[0]) if blades[:1].isdigit() else 3
    card = "M84,52 Q84,36 100,36 L300,36 Q316,36 316,52 L316,346 Q316,362 300,362 L100,362 Q84,362 84,346 Z"
    blister = "M100,96 Q100,84 112,84 L288,84 Q300,84 300,96 L300,300 Q300,312 288,312 L112,312 Q100,312 100,300 Z"
    out = [_LIT_DEFS, _shadow(200, 364, 130), *_lit_path(card, paint),
           _ell(200, 58, 20, 7, "#ffffff", LW_DETAIL),
           _path(blister, _tint("#dfe8ee", 0.4), LW_DETAIL, ' fill-opacity=".85"'), _lit(blister)]  # fmt: skip
    for cx, cy in ((148, 144), (252, 144), (148, 252), (252, 252)):
        out += _cartridge(cx, cy, count, cartridge_strip)
    out += [
        _rect(104, 324, 120, 28, "#ffffff", 4, LW_DETAIL),
        _word(blades.upper(), 164, 338, 108, 16, GREY),
    ]
    return _label(out, label)


def shave_gel_can(
    paint: str,
    fill: Fill,
    label: str | None,
    scent: str = "unscented",
    skin_type: str = "normal",
) -> list[str]:
    """A shave gel can under its actuator: a band in the scent's tone that prints the scent, and
    the skin type printed below it with its mark (a feather, a drop or a circle)."""
    band = SCENT_BAND.get(scent, "#ecebe6")
    lid = _shade(fill.base, 0.3)
    can = "M138,104 L262,104 L262,350 A62,12 0 0 1 138,350 Z"
    out = [_LIT_DEFS, _shadow(200, 364, 80),
           *_lit_path("M168,74 L232,74 L234,104 L166,104 Z", lid, 3, "hh-tube"),
           *_lit_path("M172,34 Q172,24 184,24 L222,24 Q234,24 234,36 L236,76 L168,76 Z", lid),
           _rect(232, 40, 20, 10, GREY, 2, LW_DETAIL),
           *_lit_path(can, paint),
           *_lit_path("M138,128 Q142,96 176,92 L224,92 Q258,96 262,128 A62,12 0 0 1 138,128 Z", STEEL, LW_DETAIL),
           _path("M138,188 L262,188 L262,232 L138,232 Z", band, LW_DETAIL),
           _word(scent.title(), 200, 210, 112, 16, "#ffffff" if scent in DARK else GREY)]  # fmt: skip
    if skin_type == "sensitive":  # a feather
        out.append(_path("M200,250 Q218,266 206,294 Q194,278 200,250 Z", "#ffffff", LW_DETAIL))
    elif skin_type == "dry":  # a drop
        out.append(
            _path(
                "M200,250 Q186,272 186,280 A14,14 0 0 0 214,280 Q214,272 200,250 Z",
                "#7fc6e6",
                LW_DETAIL,
            )
        )
    else:  # a plain circle
        out.append(_ell(200, 272, 13, 13, "#ffffff", LW_DETAIL))
    out.append(_word(f"{skin_type.title()} Skin", 200, 318, 112, 14, "#ffffff"))
    return _label(out, label)


SHAPES = {
    "body_wash_bottle": body_wash_bottle,
    "razor_cartridge_pack": razor_cartridge_pack,
    "shave_gel_can": shave_gel_can,
}
register(SHAPES)
