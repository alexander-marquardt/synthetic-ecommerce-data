"""Oral care and shaving for the retail drawing kit (gen#957): toothbrushes, toothpaste, razors.

Each is drawn as it is sold, at its true outline, laid on the slant so its length spans the
product area's diagonal (#1207): lit along its left edge and shaded along its right, on a ground
shadow. Even so a toothbrush, a tube and a razor are too slim to paint half the product area, so
``tests/test_personal_care_fill_1207.py`` names each one's measured floor and its reason.

==========  ==============================================  =====================================
shape       draws                                           params
==========  ==============================================  =====================================
toothbrush  a toothbrush on the slant, head up: a handle    power (manual, electric, sonic,
            in the SKU's color whose body is drawn by       battery), bristle (soft, medium,
            ``power`` (a slim manual grip, a thick          extra soft, firm)
            electric body with a round head, a tall sonic
            body with a ring, a battery body with its end
            cap), and bristle tufts in the ``bristle``'s
            tone
toothpaste  a toothpaste tube on the slant, cap down: the   benefit (any word: printed), flavour
            label prints the product word over the          (mint, spearmint, peppermint, cool
            ``benefit``, and the stripe's tone is the       mint, eucalyptus, herbal)
            ``flavour``
razor       a razor on the slant, head up: a handle in the  blades (2-blade to 6-blade), handle
            SKU's color drawn by ``handle`` (a ribbed       (rubber grip, weighted, slim,
            grip, a wide weighted bar, a slim stick, a      ergonomic)
            curved ergonomic one) under a head with one
            line per blade
==========  ==============================================  =====================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a toothbrush's ``power``, a toothpaste's ``flavour`` or a razor's ``blades`` draws
what its title states (gen#512).
"""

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
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect, _tilted

#: The grey of a button, a cap and a blade.
GREY = "#5a5d63"
STEEL = "#b8bec6"
#: A toothbrush's bristle tufts, one tone per bristle.
TUFT = {"soft": "#f4f4f2", "medium": "#7fb8e0", "extra soft": "#f2d4e6", "firm": "#3a6fb0"}
#: A toothpaste tube's stripe, one tone per flavour.
STRIPE = {"mint": "#5fbf9a", "spearmint": "#3f9f6a", "peppermint": "#2f7f9f",
          "cool mint": "#7fc8e0", "eucalyptus": "#6f8f8a", "herbal": "#8aa05a"}  # fmt: skip
#: The slant every long piece here lies at, about the product area's middle: drawn upright
#: about (200, 195), then turned so its head points to the top right (#1207).
SLANT = 45


def _laid(parts: list[str], shadow: float = 150) -> list[str]:
    """``parts`` drawn upright, laid on the slant over a ground shadow, under the light."""
    return [_LIT_DEFS, _shadow(200, 352, shadow), *_tilted(parts, SLANT, 200, 195)]


def _lit_path(d: str, paint: str, width: float = 3) -> list[str]:
    """A face in ``paint`` with the light laid across it (lit left, shaded right)."""
    return [_path(d, paint, width), _lit(d)]


def toothbrush(
    paint: str,
    fill: Fill,
    label: str | None,
    power: str = "manual",
    bristle: str = "soft",
) -> list[str]:
    """A toothbrush on the slant, head up: the handle by ``power`` and the bristle tufts by
    ``bristle``."""
    tuft = TUFT.get(bristle, TUFT["soft"])
    head = _tint(fill.base, 0.4)
    if power == "manual":
        grip = ("M182,392 Q180,330 180,290 Q180,230 186,170 L192,92 L208,92 L214,170 "
                "Q220,230 220,290 Q220,330 218,392 Q200,402 182,392 Z")  # fmt: skip
        out = [*_lit_path(grip, paint),
               *_lit_path("M184,-4 Q184,-12 192,-12 L208,-12 Q216,-12 216,-4 L216,84 "
                          "Q216,96 208,96 L192,96 Q184,96 184,84 Z", head),  # fmt: skip
               _path("M188,250 Q200,244 212,250 L212,350 Q200,356 188,350 Z",
                     _shade(fill.base, 0.25), LW_DETAIL)]  # fmt: skip
        out += [_rect(160, y, 26, 11, tuft, 3, 1) for y in range(-6, 84, 13)]
        return _label(_laid(out), label)
    width, top = {"electric": (60, 150), "sonic": (50, 120), "battery": (44, 140)}.get(
        power, (60, 150)
    )  # fmt: skip
    x = 200 - width / 2
    body = (
        f"M{x},{top + width / 2} Q{x},{top} {200},{top} Q{x + width},{top} {x + width},"
        f"{top + width / 2} L{x + width},380 Q{x + width},398 200,398 Q{x},398 {x},380 Z"
    )
    neck = f"M192,{top + 6} L190,40 L210,40 L208,{top + 6} Z"
    out = [*_lit_path(neck, _tint(fill.base, 0.6), LW_DETAIL), *_lit_path(body, paint),
           _ell(200, top + 60, 10, 10, GREY, LW_DETAIL)]  # fmt: skip
    if power == "electric":
        out += [*_lit_path("M170,22 A30,30 0 1 0 230,22 A30,30 0 1 0 170,22 Z", head)]
        out += [_ell(182 + 9 * (i % 5), 10 + 8 * (i // 5), 3.5, 3.5, tuft, 1) for i in range(15)]
    elif power == "sonic":
        out += [*_lit_path("M186,-12 Q186,-20 200,-20 Q214,-20 214,-12 L214,52 Q214,62 200,62 "
                           "Q186,62 186,52 Z", head),  # fmt: skip
                _rect(x, top + 110, width, 12, STEEL, 2, LW_DETAIL),
                _ell(200, top + 90, 6, 6, GREY, LW_DETAIL)]  # fmt: skip
        out += [_rect(164, y, 22, 8, tuft, 3, 1) for y in range(-14, 56, 10)]
    else:  # battery: a manual-style head, an end cap at the foot
        out += [*_lit_path("M186,-8 Q186,-16 200,-16 Q214,-16 214,-8 L214,58 Q214,66 200,66 "
                           "Q186,66 186,58 Z", head),  # fmt: skip
                _path(f"M{x},360 L{x + width},360 L{x + width},380 Q{x + width},398 200,398 "
                      f"Q{x},398 {x},380 Z", GREY, LW_DETAIL)]  # fmt: skip
        out += [_rect(164, y, 22, 8, tuft, 3, 1) for y in range(-10, 60, 10)]
    return _label(_laid(out), label)


def toothpaste(
    paint: str,
    fill: Fill,
    label: str | None,
    benefit: str = "",
    flavour: str = "mint",
) -> list[str]:
    """A toothpaste tube on the slant, cap down: the product word over the ``benefit`` on its
    label, and a stripe in the ``flavour``'s tone."""
    tube = "M136,34 L264,34 L262,54 L242,322 Q238,336 222,338 L178,338 Q162,336 158,322 L138,54 Z"
    out = [
        *_lit_path(tube, paint),
        _rect(134, 22, 132, 20, _shade(fill.base, 0.15), 2, LW_DETAIL),
        *_lit_path(
            "M168,336 L232,336 L234,384 Q234,394 222,394 L178,394 Q166,394 166,384 Z",
            _shade(fill.base, 0.3),
        ),  # fmt: skip
        _path("M143,94 L257,94 L254,130 L146,130 Z", STRIPE.get(flavour, GREY), LW_DETAIL),
    ]
    out += [_line(f"M{x},24 L{x},40", LW_DETAIL) for x in range(144, 260, 10)]
    if label:
        out.append(_word(label, 200, 186, 100, 24))
    if benefit:
        out.append(_word(benefit.title(), 200, 224, 96, 15, "#5a5f66"))
    return _laid(out, 140)


def _blade_count(blades: str) -> int:
    head = blades.split("-")[0]
    return int(head) if head.isdigit() else 3


def razor(
    paint: str,
    fill: Fill,
    label: str | None,
    blades: str = "3-blade",
    handle: str = "rubber grip",
) -> list[str]:
    """A razor on the slant, head up: the handle by ``handle`` and the head's blades by
    ``blades``."""
    if handle == "weighted":
        grip = "M176,92 L224,92 L226,380 Q226,400 200,400 Q174,400 174,380 Z"
        out = [*_lit_path(grip, paint), _rect(176, 190, 48, 60, STEEL, 4, LW_DETAIL)]
    elif handle == "slim":
        out = _lit_path("M188,92 L212,92 L214,384 Q214,398 200,398 Q186,398 186,384 Z", paint)
    elif handle == "ergonomic":
        out = _lit_path("M184,92 Q168,190 180,280 Q188,350 188,384 Q188,400 204,400 "
                        "Q222,398 222,384 Q220,330 218,280 Q232,190 216,92 Z", paint)  # fmt: skip
    else:  # rubber grip
        grip = "M180,92 L220,92 L222,382 Q222,400 200,400 Q178,400 178,382 Z"
        out = _lit_path(grip, paint)
        out += [_rect(180, y, 40, 9, _shade(fill.base, 0.35), 3, LW_DETAIL)
                for y in range(170, 330, 20)]  # fmt: skip
    n = _blade_count(blades)
    out += [
        *_lit_path("M192,60 L208,60 L210,96 L190,96 Z", _shade(fill.base, 0.2), LW_DETAIL),
        *_lit_path(
            "M136,10 Q136,0 146,0 L254,0 Q264,0 264,10 L264,58 Q264,68 254,68 "
            "L146,68 Q136,68 136,58 Z",
            _tint(fill.base, 0.5),
        ),  # fmt: skip
        _rect(142, 6, 116, 10, "#7fbf6a", 2, LW_DETAIL),
    ]
    out += [_line(f"M144,{24 + i * 38 / n:.1f} L256,{24 + i * 38 / n:.1f}", 2.5, "", STEEL)
            for i in range(n)]  # fmt: skip
    return _label(_laid(out), label)


SHAPES = {"toothbrush": toothbrush, "toothpaste": toothpaste, "razor": razor}
register(SHAPES)
