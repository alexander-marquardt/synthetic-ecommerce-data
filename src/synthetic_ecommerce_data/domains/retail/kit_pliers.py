"""Pliers for the retail drawing kit (gen#1130): one shape, six jaws.

The handles carry the record's fill; the jaw is the kind the title names:

=============  ==============================================
jaw            draws
=============  ==============================================
combination    a blunt square jaw with a gripping flat
long_nose      two long tapering jaws
side_cutter    a short round head with a cutting slot
pump           a long angled jaw with an adjusting slot
slip_joint     a blunt jaw with a two-position pivot
locking        a wide jaw with a lever and an adjusting screw
=============  ==============================================

The pair is drawn as large as the product area holds (gen#1372): the handles reach the two
lower corners and the jaw the top, the light lies across both, and the pair lies on a ground
shadow. Two handles around open space cannot paint half of the area, so each jaw is held at
its own measured floor in ``tests/test_small_goods_fill_1372.py``.

Every param is a string with a default, so the shape also draws bare.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import Fill, _highlight, _line, _path, register
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _lit, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

METAL = "#aeb4bb"
PIVOT = (200, 150)

#: The pivot-to-tip outline of each jaw, left and right halves mirrored about x=200.
JAWS = {
    "combination": "M{a},150 L{b},103 L{b},66 L{c},53 L200,53 L200,150 Z",
    "long_nose": "M{a},150 L{b},111 L{c},39 L{c},34 L200,34 L200,150 Z",
    "side_cutter": "M{a},150 L{b},120 L{b},91 L{c},76 L200,76 L200,150 Z",
    "pump": "M{a},150 L{b},103 L{c},63 L{c},48 L200,42 L200,150 Z",
    "slip_joint": "M{a},150 L{b},110 L{b},79 L{c},64 L200,64 L200,150 Z",
    "locking": "M{a},150 L{b},101 L{b},66 L{c},51 L200,51 L200,150 Z",
}
#: Half-widths (a at the pivot, b at the shoulder, c at the tip) per jaw.
WIDTHS = {
    "combination": (54, 61, 32),
    "long_nose": (47, 43, 9),
    "side_cutter": (54, 61, 18),
    "pump": (43, 72, 54),
    "slip_joint": (50, 58, 29),
    "locking": (61, 72, 47),
}
#: The y of each jaw's tip.
TIPS = {
    "combination": 53,
    "long_nose": 34,
    "side_cutter": 76,
    "pump": 42,
    "slip_joint": 64,
    "locking": 51,
}
#: The y the handles end at, by the length the title names.
FEET = {"short": 318, "standard": 334, "long": 350}


def pliers(
    paint: str, fill: Fill, label: str | None, jaw: str = "combination", size: str = "standard"
) -> list[str]:
    """A pair of pliers: two thick handles in the record's fill, splayed to the lower corners,
    and a steel jaw of the kind ``jaw`` names, lit across and lying on a ground shadow.
    ``size`` is the length in the title (``short``, ``standard``, ``long``): the handles' length."""
    kind = jaw if jaw in JAWS else "combination"
    foot = FEET.get(size, FEET["standard"])
    a, b, c = WIDTHS[kind]
    tip = TIPS[kind]
    out: list[str] = [_LIT_DEFS, _shadow(200, foot, 150)]
    for side in (-1, 1):
        grip = (
            f"M{200 + side * 6},158 C{200 + side * 96},176 {200 + side * 158},232 {200 + side * 158},{foot - 22} "
            f"Q{200 + side * 158},{foot} {200 + side * 138},{foot} L{200 + side * 108},{foot} "
            f"Q{200 + side * 88},{foot} {200 + side * 88},{foot - 22} "
            f"C{200 + side * 88},262 {200 + side * 52},222 {200 - side * 2},200 Z"
        )
        out += [_path(grip, paint), _lit(grip)]
        out.append(
            _highlight(
                f"M{200 + side * 72},208 Q{200 + side * 128},250 {200 + side * 126},{foot - 30}",
                6,
                0.45,
            )
        )
    for side in (-1, 1):
        half = JAWS[kind].format(a=200 + side * a, b=200 + side * b, c=200 + side * c)
        out += [_path(half, METAL, 1.8), _lit(half)]
    if kind == "side_cutter":
        out += [_path(f"M193,{tip} L207,{tip} L203,134 L197,134 Z", "#6f767e", 1.4)]
    elif kind != "long_nose":
        out += [
            _line(f"M{200 - c + 5},{y} L{200 + c - 5},{y}", 1.8) for y in range(tip + 12, 100, 10)
        ]
    if kind == "pump":
        out.append(_rect(186, 84, 28, 44, "none", 8, 2))
        out += [_line(f"M186,{y} L214,{y}", 1.4) for y in (96, 108, 120)]
    elif kind == "slip_joint":
        out += [_ell(200, 116, 9, 9, "#ffffff", 1.8)]
    elif kind == "locking":
        out += [
            _path(f"M195,196 L205,196 L170,{foot - 56} L138,{foot - 86} Z", METAL, 1.8),
            _rect(313, foot - 6, 20, 14, METAL, 4, 1.6),
        ]
    out += [_ell(*PIVOT, 20, 20, METAL, 2), _ell(*PIVOT, 6, 6, "none", 1.6)]
    return _label(out, label)


register({"pliers": pliers})
