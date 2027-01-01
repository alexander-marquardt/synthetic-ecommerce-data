"""The textured drawings of a shirt, a blouse and a polo shirt (gen#1189, slice 3).

A shirt is laid flat and buttoned: its collar, its placket, a yoke seam, a chest pocket, cuffs and
a curved hem, in the cloth its record names. A blouse is cut softer: a small round collar or a tied
bow, gathers from the yoke, and full sleeves. A polo is a pique body under a knitted collar and a
two-button placket. :mod:`top_looks` reads the collar, the sleeve and the cloth from the record.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _mirror,
    _path,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_textured import _BODY, _SLEEVE
from synthetic_ecommerce_data.domains.retail.kit_textured_tops import sheen
from synthetic_ecommerce_data.domains.retail.tops_cloth import Cloth, button, lifted

_PEARL = "#f7f5ef"
_INSIDE = "M156,38 Q200,24 244,38 L200,80 Z"
#: collar -> its left leaf: how far apart the two points stand is what tells one from another.
_LEAVES = {
    "classic": "M157,36 L200,80 L166,122 L136,66 Q144,44 157,36 Z",
    "button_down": "M157,36 L200,80 L172,128 L136,66 Q144,44 157,36 Z",
    "spread": "M157,36 L200,80 L146,118 L132,66 Q142,44 157,36 Z",
    "cutaway": "M157,36 L200,80 L120,104 L130,64 Q142,44 157,36 Z",
    "camp": "M157,36 L186,112 L150,118 L160,98 L124,88 Q128,52 157,36 Z",
}
_BAND = "M152,40 Q156,76 200,84 Q244,76 248,40 L238,35 Q232,62 200,68 Q168,62 162,35 Z"
_BAND_INSIDE = "M162,35 Q200,24 238,35 Q232,62 200,68 Q168,62 162,35 Z"
_SHIRT = "M150,44 Q200,56 250,44 L298,60 Q306,118 303,176 Q299,262 308,326 Q296,350 262,352 Q200,372 138,352 Q104,350 92,326 Q101,262 97,176 Q94,118 102,60 Z"
_SHIRT_HEM = "M92,316 Q106,338 138,340 Q200,360 262,340 Q294,338 308,316 L308,326 Q296,350 262,352 Q200,372 138,352 Q104,350 92,326 Z"
#: sleeve -> its left outline, its cuff, and the seam of the cuff.
_ARMS = {
    "long": (
        "M106,58 Q72,70 60,114 L24,300 Q46,316 84,314 L102,190 Z",
        "M24,298 Q46,314 84,312 L80,344 Q46,346 20,332 Z",
        "M25,305 Q47,321 83,319 M21,326 Q47,340 80,338",
    ),
    "short": (_SLEEVE, "M29,158 Q55,179 91,185 L86,204 Q50,198 22,176 Z", "M30,163 Q55,184 90,190"),
}
_POCKET = "M228,140 L280,140 L280,190 L254,204 L228,190 Z"
_WESTERN = "M104,64 Q100,96 102,126 L128,112 L146,138 L186,104 L150,46 Z"


def _placket(cloth: Cloth, foot: int = 357) -> list[str]:
    """The buttoned strip down the front, stitched on both sides."""
    d = f"M187,82 L213,82 L213,{foot} L187,{foot} Z"
    return [
        *cloth.piece(d, width=LW_DETAIL),
        cloth.stitch(f"M191,84 L191,{foot - 3} M209,84 L209,{foot - 3}"),
    ]


def _creases() -> list[str]:
    """The folds from the arms and the hem, with the light beside them."""
    return [
        _dim("M98,166 Q128,190 142,232 Q118,206 97,196 Z", 0.13),
        _dim("M302,166 Q272,190 258,232 Q282,206 303,196 Z", 0.13),
        _dim("M118,338 Q132,290 122,236 Q142,292 138,341 Z", 0.12),
        _dim("M278,340 Q266,296 276,246 Q256,296 262,342 Z", 0.12),
        _highlight(
            "M146,240 Q124,206 104,194 M146,338 Q148,296 132,246 M256,338 Q252,296 264,250",
            3.5,
            0.3,
        ),
        _highlight("M113,80 Q108,124 109,160", 5, 0.32),
    ]


def shirt(
    paint: str,
    fill: Fill,
    label: str | None,
    collar: str = "classic",
    arm: str = "long",
    cloth: str = "poplin",
    pocket: str = "",
) -> list[str]:
    """A buttoned shirt with the ``collar``, the sleeve (``arm``) and the chest ``pocket`` of its
    record."""
    own = Cloth(paint, fill, cloth)
    out = [*own.defs(), _shadow(200, 360, 112)]
    sleeve, cuff, seam = _ARMS[arm]
    for side in (str, _mirror):
        out += [
            *own.piece(side(sleeve)),
            *own.piece(side(cuff), width=LW_DETAIL),
            own.stitch(side(seam)),
        ]
    if arm == "long":
        out += [
            own.crease("M62,268 L56,310 M338,268 L344,310", 2),
            button(64, 329, 4.5),
            button(336, 329, 4.5),
        ]
        out += [
            _dim("M62,140 Q84,158 98,196 Q76,174 56,168 Z", 0.14),
            _dim("M338,140 Q316,158 302,196 Q324,174 344,168 Z", 0.14),
            _highlight("M70,122 L44,244", 5, 0.32),
        ]
    out += own.piece(_SHIRT)
    out += [
        *own.piece(_SHIRT_HEM, "hem", 1.2),
        own.stitch("M94,317 Q108,340 140,342 Q200,362 260,342 Q292,340 306,317", "hem"),
    ]
    out += _creases()
    if collar == "western":
        for d in (_WESTERN, _mirror(_WESTERN)):
            out += [*own.piece(d, width=LW_DETAIL), _dim(d, 0.08)]
    else:
        out.append(own.stitch("M102,92 Q150,98 187,96 M298,92 Q250,98 213,96"))
    out += _placket(own)
    if pocket:
        out += own.piece(_POCKET, "pocket", LW_DETAIL)
        out.append(
            own.stitch("M229,150 L279,150 M232,152 L232,188 L254,199 L276,188 L276,152", "pocket")
        )
    if pocket == "two":
        out += own.piece(_mirror(_POCKET), "pocket", LW_DETAIL)
        out.append(
            own.stitch(
                _mirror("M229,150 L279,150 M232,152 L232,188 L254,199 L276,188 L276,152"), "pocket"
            )
        )
    out += [button(200, y, 5.5, _PEARL, "buttons") for y in (136, 176, 216, 256, 296, 334)]
    if collar == "band":
        return [
            *out,
            _path(_BAND_INSIDE, own.lining, LW_DETAIL),
            *own.piece(_BAND, "collar", 2.4),
            button(200, 76, 4.5, _PEARL),
        ]
    out.append(_path(_INSIDE, own.lining, LW_DETAIL))
    leaf = _LEAVES.get(collar, _LEAVES["classic"])
    for d in (leaf, _mirror(leaf)):
        out += own.piece(d, "collar", 2.4)
        out.append(_dim(d, 0.05))
    if collar == "camp":
        out.append(
            _path("M157,37 Q200,50 243,37 L214,112 L200,124 L186,112 Z", own.lining, LW_DETAIL)
        )
    if collar == "button_down":
        out += [button(171, 118, 3.4, _PEARL), button(229, 118, 3.4, _PEARL)]
    if collar not in ("camp", "button_down"):
        out.append(button(200, 92, 4.5, _PEARL))
    return out


# --------------------------------------------------------------------------
# Blouse
# --------------------------------------------------------------------------

_BLOUSE = "M150,44 Q200,58 250,44 L296,60 Q302,116 298,168 Q286,222 298,270 Q304,312 312,346 Q200,366 88,346 Q96,312 102,270 Q114,222 102,168 Q98,116 104,60 Z"
_BLOUSE_HEM = "M91,332 Q200,352 309,332 L312,346 Q200,366 88,346 Z"
_BLOUSE_ARMS = {
    "long": ("M108,57 Q72,68 58,116 Q28,206 22,282 Q40,314 84,304 Q104,262 104,186 Z", "M34,298 Q54,312 82,304 L80,334 Q56,342 34,328 Z"),
    "three_quarter": ("M108,57 Q72,68 58,112 Q34,166 26,214 Q48,246 96,236 Q106,206 103,170 Z", "M38,232 Q62,244 94,236 L92,258 Q62,268 38,254 Z"),
    "short": ("M108,57 Q70,62 50,96 Q26,126 24,168 Q54,202 98,192 Q104,172 102,150 Z", "M34,178 Q62,198 98,190 L96,206 Q60,212 32,192 Z"),
    "lantern": ("M108,57 Q72,68 62,116 Q10,186 14,254 Q34,306 92,290 Q116,240 104,180 Z", "M38,292 Q58,302 84,294 L82,326 Q58,334 38,320 Z"),
}  # fmt: skip
_ROUND_LEAF = "M157,36 L200,78 Q194,108 166,110 Q136,104 134,66 Q142,44 157,36 Z"
_BOW = (
    "M196,98 Q176,160 150,212 L178,222 Q196,164 206,104 Z",
    "M204,98 Q224,150 238,196 L212,210 Q202,156 194,104 Z",
    "M200,92 Q150,58 132,84 Q126,118 146,126 Q176,122 200,98 Z",
    "M200,92 Q250,58 268,84 Q274,118 254,126 Q224,122 200,98 Z",
    "M188,82 Q200,78 212,82 L214,108 Q200,112 186,108 Z",
)


def blouse(
    paint: str,
    fill: Fill,
    label: str | None,
    collar: str = "round",
    arm: str = "long",
    cloth: str = "crepe",
    front: str = "",
    pocket: str = "",
) -> list[str]:
    """A blouse: a round ``collar`` or a tied bow, full sleeves (``arm``), and a gathered, a
    pleated or a ruffled ``front``."""
    own = Cloth(paint, fill, cloth)
    out = [*own.defs(), _shadow(200, 358, 112)]
    sleeve, cuff = _BLOUSE_ARMS[arm]
    for side in (str, _mirror):
        out += [*own.piece(side(sleeve)), *own.piece(side(cuff), width=2.2)]
    if arm in ("long", "lantern"):
        gathers = "M48,302 Q44,274 42,250 M60,304 Q60,276 62,244 M72,302 Q76,278 82,252"
        out += [
            own.crease(gathers, 2),
            own.crease(_mirror(gathers), 2),
            _highlight("M66,126 Q40,196 36,256", 5, 0.32),
        ]
    out += own.piece(_BLOUSE)
    out += [*own.piece(_BLOUSE_HEM, "hem", 1.2), own.stitch("M92,336 Q200,356 308,336", "hem")]
    out += [
        _dim("M112,338 Q128,290 116,236 Q140,292 134,342 Z", 0.12),
        _dim("M288,338 Q272,290 284,236 Q260,292 266,342 Z", 0.12),
    ]
    out += [
        _highlight("M142,340 Q146,296 130,246 M258,340 Q254,296 270,246", 3.5, 0.3),
        _highlight("M113,80 Q108,124 110,160", 5, 0.32),
    ]
    if cloth == "satin":
        out += sheen()
    # the yoke, and what falls from it
    out.append(own.stitch("M103,104 Q150,112 188,110 M297,104 Q250,112 212,110"))
    if front == "pleats":
        pleats = "M128,110 L128,330 M140,111 L140,334 M152,112 L152,338 M164,112 L164,341 M176,112 L176,343"
        out += [own.crease(pleats, 2.2), own.crease(_mirror(pleats), 2.2)]
    else:
        gathers = "M124,108 Q128,130 122,152 M138,110 Q142,138 136,166 M152,111 Q154,134 150,158 M166,111 Q168,130 165,148"
        out += [own.crease(gathers, 1.8), own.crease(_mirror(gathers), 1.8)]
    out += own.piece("M191,80 L209,80 L209,355 L191,355 Z", width=LW_DETAIL)
    if front == "ruffle":
        frill = "M190,84 Q166,98 182,116 Q162,132 181,150 Q162,168 181,186 Q162,204 181,222 Q164,240 190,256 Z"
        for d in (frill, _mirror(frill)):
            out += [*own.piece(d, width=LW_DETAIL), _dim(d, 0.06)]
    if pocket:
        out += [*own.piece(_POCKET, "pocket", LW_DETAIL), own.stitch("M229,150 L279,150", "pocket")]
    out += [button(200, y, 4.2, _PEARL, "buttons") for y in (132, 164, 196, 228, 260, 292, 324)]
    out.append(_path(_INSIDE, own.lining, LW_DETAIL))
    for d in (_ROUND_LEAF, _mirror(_ROUND_LEAF)):
        out += own.piece(d, "collar", 2.4)
    if collar == "bow":
        for d in _BOW:
            out += own.piece(d, width=2.2)
        out.append(
            own.crease(
                "M190,92 Q166,86 148,92 M190,100 Q168,106 152,108 M210,92 Q234,86 252,92 M210,100 Q232,106 248,108",
                1.8,
            )
        )
    return out


# --------------------------------------------------------------------------
# Polo shirt
# --------------------------------------------------------------------------

_POLO_LEAF = "M157,38 L200,84 L168,116 L134,68 Q142,46 157,38 Z"
_POLO_TIP = "M197,88 L169,110 L139,68"
_POLO_CUFF = "M29,158 Q55,179 91,185 L86,204 Q50,198 22,176 Z"
_POLO_HEM = "M93,334 Q200,346 307,334 L308,352 Q200,364 92,352 Z"


def polo(
    paint: str,
    fill: Fill,
    label: str | None,
    neckline: str = "polo",
    sleeve: str = "short",
    kind: str = "polo",
    cloth: str = "pique",
    trim: str = "",
) -> list[str]:
    """A polo shirt: a knitted collar over a two-button placket and ribbed cuffs, ``tipped`` with
    a contrast line, or its collar points ``buttoned`` down."""
    own = Cloth(paint, fill, cloth)
    out = [*own.defs("welt"), _shadow(200, 358, 112)]
    # a striped polo has a plain collar and cuffs, in its ground color
    plain = Cloth(fill.base, fill, cloth)
    for side in (str, _mirror):
        out += [*own.piece(side(_SLEEVE)), *plain.piece(side(_POLO_CUFF), width=2.2, weave="welt")]
    out += own.piece(_BODY)
    out += [*own.piece(_POLO_HEM, "hem", 1.2), own.stitch("M94,338 Q200,350 306,338", "hem")]
    out += [*_creases(), own.crease("M97,318 L107,318 L106,352 M303,318 L293,318 L294,352", 2)]
    out += own.piece("M186,84 L214,84 L214,186 L186,186 Z", width=2.2)
    out += [
        own.stitch("M190,88 L190,170 L210,170 L210,88 M190,170 L210,184 M210,170 L190,184"),
        button(200, 124, 5.5, _PEARL),
        button(200, 154, 5.5, _PEARL),
    ]
    out.append(_path("M157,38 Q200,26 243,38 L200,84 Z", own.lining, LW_DETAIL))
    for side in (str, _mirror):
        out += plain.piece(side(_POLO_LEAF), "collar", 2.4, "welt")
        if trim == "tipped":
            out += [
                _line(side(_POLO_TIP), 3.4, stroke=own.trim),
                _line(side("M28,164 Q54,185 90,191"), 3.4, stroke=own.trim),
            ]
    if trim == "buttoned":
        out += [button(169, 106, 3.6, _PEARL), button(231, 106, 3.6, _PEARL)]
    return lifted(out, -6)


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {"shirt": shirt, "blouse": blouse, "polo": polo}
