"""The textured drawings of a jumper, a cardigan and a knitted top (gen#1189, slice 3).

Each is laid flat in the cut of the sweatshirt (:func:`kit_textured.fleece`) and in knit: columns
of stitches, fine or chunky by its yarn, and ribbed welts at the neck, the cuffs and the hem. The
neckline, the sleeve, a cable, a zip, a button front, a shawl collar and a cropped or long body are
drawn as the record states them (:mod:`top_looks`).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mirror,
    _path,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_textured import _CUFF, _HEM, _LONG_SLEEVE
from synthetic_ecommerce_data.domains.retail.kit_textured_tops import NECKS
from synthetic_ecommerce_data.domains.retail.tops_cloth import Cloth, button, lifted

_METAL = "#c9ced4"
#: length -> the body from the right shoulder round to the left one, and its ribbed hem.
_BODIES = {
    "": ("L292,58 Q300,110 302,170 L306,318 Q200,328 94,318 L98,170 Q100,110 108,58 Z", _HEM),
    "cropped": (
        "L292,58 Q300,110 302,170 L310,262 Q200,274 90,262 L98,170 Q100,110 108,58 Z",
        "M90,260 Q200,272 310,260 L305,294 Q200,306 95,294 Z",
    ),
    "longline": (
        "L286,56 Q292,110 291,166 L302,322 Q200,332 98,322 L109,166 Q108,110 114,56 Z",
        "M98,320 Q200,330 302,320 L300,352 Q200,362 100,352 Z",
    ),
}
_BARE = (
    "L282,54 Q272,126 312,158 L318,318 Q200,330 82,318 L88,158 Q128,126 118,54 Z",
    "M82,316 Q200,328 318,316 L312,350 Q200,362 88,350 Z",
)
_ARMHOLE = "M118,54 Q128,126 88,158 L87,176 Q146,136 132,50 Z"
#: sleeve -> its left outline and its ribbed cuff.
_SLEEVES = {
    "long": (_LONG_SLEEVE, _CUFF),
    "three_quarter": (
        "M112,57 Q74,70 62,114 L32,226 Q56,242 92,240 L101,186 Z",
        "M32,224 Q56,240 92,238 L89,262 Q54,262 29,246 Z",
    ),
    "short": (
        "M114,56 Q74,66 58,92 Q36,128 22,176 Q50,198 86,204 Q94,184 101,158 Z",
        "M29,158 Q55,179 91,185 L86,204 Q50,198 22,176 Z",
    ),
}
#: A longline cardigan's sleeve, which ends well above its hem.
_LONGLINE_SLEEVE = (
    "M116,55 Q82,68 70,112 L36,270 Q58,286 92,284 L107,196 Z",
    "M36,268 Q58,284 92,282 L89,308 Q58,308 33,294 Z",
)
_ROLL = "M148,46 Q146,34 155,29 Q200,20 245,29 Q254,34 252,46 Q252,74 244,80 Q200,98 156,80 Q148,74 148,46 Z"
_ROLL_INSIDE = "M160,31 Q200,24 240,31 Q200,40 160,31 Z"
_KNIT_COLLAR = "M158,36 L200,78 L168,112 L136,64 Q144,44 158,36 Z"
_KNIT_COLLAR_INSIDE = "M158,36 Q200,24 242,36 L200,78 Z"
_SHAWL = "M152,38 Q126,62 138,108 L187,206 L200,214 L213,206 L262,108 Q274,62 248,38 L240,35 L200,178 L160,35 Z"
#: A cardigan's neck: its ribbed band, the inside of its back, and where the front closes.
_OPENINGS = {
    "v_neck": ("M146,42 L186,166 L214,166 L254,42 L240,37 L200,152 L160,37 Z", "M160,37 Q200,50 240,37 L200,152 Z", "166"),
    "crew": (NECKS["crew"][1], NECKS["crew"][2], "97"),
    "roll_neck": (_ROLL, _ROLL_INSIDE, "80"),
    "shawl": (_SHAWL, "M160,35 Q200,48 240,35 L200,178 Z", "208"),
}  # fmt: skip
#: length -> the foot of the front and the heights of its buttons from the lowest up.
_FRONTS = {"": ("354", (338, 300, 262, 224, 186, 148, 116)), "cropped": ("299", (284, 250, 216, 182, 148, 116)), "longline": ("356", (338, 298, 258, 218, 182, 148, 116))}  # fmt: skip
_POCKET = "M114,246 L168,250 L168,304 L114,300 Z"
_POCKET_WELT = "M114,246 L168,250 L168,262 L114,258 Z"


def _laid(own: Cloth, neck: str, sleeve: str, cut: str) -> list[str]:
    """The knit's body, sleeves, cuffs and hem, with its folds."""
    out = [*own.defs("welt", "cable"), _shadow(200, 358, 112)]
    bare = sleeve == "sleeveless"
    sides, hem = _BARE if bare else _BODIES[cut]
    if not bare:
        arm, cuff = _LONGLINE_SLEEVE if cut == "longline" else _SLEEVES[sleeve]
        for d, c in ((arm, cuff), (_mirror(arm), _mirror(cuff))):
            out += [*own.piece(d), *own.piece(c, weave="welt"), _dim(c, 0.07)]
    out += own.piece(f"{NECKS[neck][0]} {sides}")
    if bare:
        for d in (_ARMHOLE, _mirror(_ARMHOLE)):
            out += own.piece(d, width=LW_DETAIL, weave="welt")
    out += own.piece(hem, "hem", 2.4, "welt")
    out += [
        _dim("M100,170 Q132,200 146,250 Q120,218 98,204 Z", 0.13),
        _dim("M300,170 Q268,200 254,250 Q280,218 302,204 Z", 0.13),
        _highlight("M150,258 Q130,222 106,206 M250,258 Q270,222 294,206", 3.5, 0.3),
        _highlight("M113,78 Q108,120 109,160", 5, 0.32),
    ]
    if sleeve == "long":
        out += [
            _dim("M62,132 Q86,150 97,186 Q76,166 57,160 Z", 0.13),
            _dim("M338,132 Q314,150 303,186 Q324,166 343,160 Z", 0.13),
            _highlight("M68,128 L46,232", 5, 0.32),
        ]
    return out


def _zip(top: str, foot: str) -> list[str]:
    """A zip from ``top`` down to ``foot``: its tape, its teeth and its puller."""
    return [
        _line(f"M200,{top} L200,{foot}", 9, stroke=INK),
        _line(f"M200,{top} L200,{foot}", 5, ' stroke-dasharray="2 2"', _METAL),
        _path(f"M195,{top} L205,{top} L205,{int(top) + 12} L203,{int(top) + 30} L197,{int(top) + 30} L195,{int(top) + 12} Z", _METAL, 1.2),
    ]  # fmt: skip


def _lifted(out: list[str], cut: str) -> list[str]:
    """The drawing on the sheet: a cropped body sits lower, so its sleeves stay centered."""
    return lifted(out, 2 if cut == "cropped" else -6)


def jumper(
    paint: str,
    fill: Fill,
    label: str | None,
    neckline: str = "crew",
    sleeve: str = "long",
    kind: str = "jumper",
    neck: str = "",
    cloth: str = "knit",
    close: str = "",
) -> list[str]:
    """A jumper or a knitted top: its ``neckline`` and ``sleeve``, a ``cable`` knit, and a half
    or a quarter zip under a funnel neck."""
    own = Cloth(paint, fill, "knit" if cloth == "cable" else cloth)
    neckline = neck or neckline
    out = _laid(own, "crew" if neckline == "collared" else neckline, sleeve, "")
    if cloth == "cable":
        for d in (
            "M120,120 L152,120 L152,317 L120,314 Z",
            "M184,104 L216,104 L216,320 L184,320 Z",
            "M248,120 L280,120 L280,314 L248,317 Z",
        ):
            out += [_dim(d, 0.05), own.woven(d, "cable")]
    if neckline == "roll_neck":
        out += [
            *own.piece(_ROLL, "collar", 2.4, "welt"),
            _path(_ROLL_INSIDE, own.lining, LW_DETAIL),
        ]
        if close:
            out += _zip("42", "186" if close == "half_zip" else "136")
        else:
            out += [
                own.crease("M149,54 Q200,76 251,54", 2.2),
                _dim("M149,54 Q200,76 251,54 Q251,62 248,66 Q200,86 152,66 Q149,62 149,54 Z", 0.12),
            ]
    elif neckline == "collared":
        out += [
            *own.piece("M188,80 L212,80 L212,160 L188,160 Z", width=LW_DETAIL, weave="welt"),
            button(200, 118, 5),
            button(200, 144, 5),
        ]
        out.append(_path(_KNIT_COLLAR_INSIDE, own.lining, LW_DETAIL))
        for d in (_KNIT_COLLAR, _mirror(_KNIT_COLLAR)):
            out += own.piece(d, "collar", 2.4, "welt")
    else:
        _, band, inside = NECKS[neckline]
        out += [_path(inside, own.lining, LW_DETAIL), *own.piece(band, "collar", 2.4, "welt")]
        if neckline == "cowl":
            out += [
                own.crease("M143,76 C156,130 244,130 257,76 M140,62 C146,152 254,152 260,62", 2.2),
                _highlight("M150,82 C164,122 236,122 250,82", 4, 0.4),
            ]
    return _lifted(out, "")


def cardigan(
    paint: str,
    fill: Fill,
    label: str | None,
    neckline: str = "v_neck",
    sleeve: str = "long",
    kind: str = "cardigan",
    neck: str = "",
    cut: str = "",
    cloth: str = "knit",
    close: str = "",
) -> list[str]:
    """A cardigan: a buttoned or zipped front under a V, a round, a funnel or a shawl neck."""
    own = Cloth(paint, fill, cloth)
    out = _laid(own, "crew", sleeve, cut)
    band, inside, top = _OPENINGS[neck or neckline]
    foot, buttons = _FRONTS[cut]
    front = f"M187,{top} L213,{top} L213,{foot} L187,{foot} Z"
    if cut != "cropped":
        for d, w in ((_POCKET, _POCKET_WELT), (_mirror(_POCKET), _mirror(_POCKET_WELT))):
            out += [*own.piece(d, width=LW_DETAIL), *own.piece(w, width=1.2, weave="welt")]
    if close != "zip":
        out += own.piece(front, width=2.0, weave="welt")
    out += [_path(inside, own.lining, LW_DETAIL), *own.piece(band, "collar", 2.4, "welt")]
    if close == "zip":
        out += _zip("42", foot)
    else:
        color = "#6b4a2e" if own.thread != "#ffffff" else "#e9e2d2"
        out += [button(200, y, 6, color) for y in buttons if y > int(top) + 8]
    return _lifted(out, cut)


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {"jumper": jumper, "cardigan": cardigan}
