"""The textured drawings of a tee and a top (gen#1189, slice 3).

A tee is the T-shirt of :func:`kit_textured.jersey`, with what its title names on it: a henley's
placket, a ringer's contrast edges, raglan seams, a chest pocket. A top is laid flat in the same
light, and :func:`top` draws the neckline, the sleeve, the length and the cloth its record states.
:mod:`top_looks` reads them from the record.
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
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _SLEEVE, jersey
from synthetic_ecommerce_data.domains.retail.tops_cloth import Cloth, button, lifted

# --------------------------------------------------------------------------
# Tee
# --------------------------------------------------------------------------

_CREW_BAND = "M150,44 Q158,96 200,98 Q242,96 250,44 L238,40 Q232,82 200,84 Q168,82 162,40 Z"
#: The tee's body below its collar band, for a cloth laid over the whole of it.
_TEE_CLOTH = "M150,44 Q158,96 200,98 Q242,96 250,44 L300,60 Q306,120 304,178 Q300,270 308,352 Q200,364 92,352 Q100,270 96,178 Q94,120 100,60 Z"
_TEE_CUFF = "M28,161 Q54,182 91,188 L86,204 Q50,198 22,176 Z"
_TEE_POCKET = "M226,136 L276,136 L276,186 L251,198 L226,186 Z"
_PLACKET = "M188,97 Q200,99 212,97 L212,174 L188,174 Z"


def _contrast(d: str, color: str) -> list[str]:
    """An edge in a color of its own, under the tee's light."""
    return [_path(d, color, 1.6), f'<path d="{d}" fill="url(#tee-light)"/>']


def tee(
    paint: str,
    fill: Fill,
    label: str | None,
    neckline: str = "crew",
    sleeve: str = "short",
    kind: str = "tee",
    cut: str = "",
    cloth: str = "",
) -> list[str]:
    """A tee: the T-shirt's own drawing, with the ``cut`` and the ``cloth`` its title names. A
    ``top`` passes its neckline, sleeve and kind too; a tee's are always these."""
    own = Cloth(paint, fill, cloth or "jersey")
    out = jersey(paint, fill, label)
    if cloth:
        out += [own.defs()[1], *[own.woven(d) for d in (_SLEEVE, _mirror(_SLEEVE), _TEE_CLOTH)]]
    if cut == "henley":
        out += own.piece(_PLACKET, width=LW_DETAIL)
        out += [own.defs()[0], *[button(200, y, 4.5) for y in (112, 135, 158)]]
    elif cut == "raglan":
        out.append(own.crease("M153,60 Q136,124 97,172 M247,60 Q264,124 303,172", 2.4))
        out.append(own.stitch("M159,66 Q142,128 101,178 M241,66 Q258,128 299,178"))
    elif cut in ("ringer", "tipped"):
        cuffs = [p for d in (_TEE_CUFF, _mirror(_TEE_CUFF)) for p in _contrast(d, own.trim)]
        out += cuffs + (_contrast(_CREW_BAND, own.trim) if cut == "ringer" else [])
    elif cut == "pocket":
        out += [_path(_TEE_POCKET, paint, LW_DETAIL), _dim(_TEE_POCKET, 0.06)]
        out.append(own.stitch("M226,147 L276,147 M231,149 L231,183 L251,192 L271,183 L271,149"))
    return out


# --------------------------------------------------------------------------
# Top
# --------------------------------------------------------------------------

#: neckline -> the back of the neck from left to right, the band round the cut, and the inside of
#: the back seen through it.
_V = (
    "M150,44 Q200,58 250,44",
    "M150,44 L200,152 L250,44 L239,40 L200,130 L161,40 Z",
    "M161,40 Q200,53 239,40 L200,130 Z",
)
NECKS = {
    "crew": (
        "M150,44 Q200,58 250,44",
        _CREW_BAND,
        "M162,40 Q200,52 238,40 Q232,82 200,84 Q168,82 162,40 Z",
    ),
    "v_neck": _V,
    "scoop": (
        "M138,48 Q200,62 262,48",
        "M138,48 C142,160 258,160 262,48 L251,44 C247,144 153,144 149,44 Z",
        "M149,44 Q200,57 251,44 C247,144 153,144 149,44 Z",
    ),
    "square": (
        "M138,48 Q200,60 262,48",
        "M138,48 L140,126 Q200,130 260,126 L262,48 L251,44 L249,114 Q200,118 151,114 L149,44 Z",
        "M149,44 Q200,56 251,44 L249,114 Q200,118 151,114 Z",
    ),
    "boat": (
        "M124,52 Q200,64 276,52",
        "M124,52 Q200,110 276,52 L267,48 Q200,97 133,48 Z",
        "M133,48 Q200,60 267,48 Q200,97 133,48 Z",
    ),
    "slash": (
        "M120,54 Q200,58 280,54",
        "M120,54 Q200,82 280,54 L272,50 Q200,71 128,50 Z",
        "M128,50 Q200,56 272,50 Q200,71 128,50 Z",
    ),
    "roll_neck": (
        "M150,44 Q200,58 250,44",
        "M150,46 Q150,36 156,29 Q200,20 244,29 Q250,36 250,46 Q200,78 150,46 Z",
        "M159,31 Q200,24 241,31 Q200,42 159,31 Z",
    ),
    "cowl": (
        "M138,48 Q200,62 262,48",
        "M138,48 C142,176 258,176 262,48 L251,44 C244,108 156,108 149,44 Z",
        "M149,44 Q200,57 251,44 C244,108 156,108 149,44 Z",
    ),
}  # fmt: skip

#: length -> the body's right side, hem and left side from the right shoulder of a garment with
#: sleeves, its hem band and the hem's stitching.
_LENGTHS = {
    "": (
        "L300,60 Q306,120 304,178 Q300,270 308,352 Q200,364 92,352 Q100,270 96,178 Q94,120 100,60 Z",
        "M93,334 Q200,346 307,334 L308,352 Q200,364 92,352 Z",
        "M94,338 Q200,350 306,338",
    ),
    "cropped": (
        "L300,60 Q306,120 306,172 Q304,230 310,288 Q200,302 90,288 Q96,230 94,172 Q94,120 100,60 Z",
        "M91,268 Q200,282 309,268 L310,288 Q200,302 90,288 Z",
        "M92,273 Q200,287 308,273",
    ),
    "tunic": (
        "L296,58 Q300,120 297,176 Q300,262 318,330 Q306,350 290,353 Q200,366 110,353 Q94,350 82,330 Q100,262 103,176 Q100,120 104,58 Z",
        "M84,320 Q100,338 112,340 Q200,353 288,340 Q300,338 316,320 L318,330 Q306,350 290,353 Q200,366 110,353 Q94,350 82,330 Z",
        "M86,322 Q100,341 112,343 Q200,356 288,343 Q300,341 314,322",
    ),
}  # fmt: skip
#: The same for a garment with no sleeves, cut in at the arm.
_BARE = {
    "": (
        "L284,55 Q276,126 312,156 Q306,262 318,352 Q200,364 82,352 Q94,262 88,156 Q124,126 116,55 Z",
        "M84,334 Q200,346 316,334 L318,352 Q200,364 82,352 Z",
        "M85,338 Q200,350 315,338",
    ),
    "cropped": (
        "L288,57 Q282,130 336,158 Q334,240 342,310 Q200,326 58,310 Q66,240 64,158 Q118,130 112,57 Z",
        "M59,290 Q200,306 341,290 L342,310 Q200,326 58,310 Z",
        "M60,295 Q200,311 340,295",
    ),
}  # fmt: skip
#: sleeve -> its left outline, its cuff, and the cuff's stitching.
_SLEEVES = {
    "short": (_SLEEVE, _TEE_CUFF, "M28,161 Q54,182 91,188"),
    "three_quarter": (
        "M104,58 Q72,68 60,112 L30,236 Q56,252 92,250 L102,170 Z",
        "M33,224 Q58,240 93,238 L92,250 Q56,252 30,236 Z",
        "M34,221 Q58,237 93,235",
    ),
    "long": (
        "M104,58 Q72,70 60,114 L24,326 Q48,342 84,340 L102,190 Z",
        "M26,312 Q50,328 86,326 L84,340 Q48,342 24,326 Z",
        "M27,309 Q50,325 86,323",
    ),
}  # fmt: skip
#: sleeve -> where a cropped top's shadow lies, and how far down the sheet it sits: a long sleeve
#: hangs below the hem.
_CROPPED_ROOM = {"sleeveless": (318, 14), "long": (350, 0)}
_ARMHOLE = "M116,55 Q124,126 88,156"
_CROP_ARMHOLE = "M112,57 Q118,130 64,158"
_CAMI = "M90,98 Q116,92 140,74 {cut} 260,74 Q284,92 310,98 Q314,220 334,350 Q200,364 66,350 Q86,220 90,98 Z"
#: A camisole's front edge by neckline, between the feet of its two straps.
_CAMI_CUTS = {"scoop": "Q200,126", "v_neck": "L200,128 L", "square": "L150,98 L250,98 L"}
_STRAP = "M135,82 Q131,34 148,28 Q165,34 165,88 L157,86 Q157,42 148,37 Q140,42 144,76 Z"
_CAMI_HEM = "M69,332 Q200,346 331,332 L334,350 Q200,364 66,350 Z"
#: length -> a halter's body, its hem band, the hem's stitching and the edge of its arms.
_HALTERS = {
    "": (
        "M168,38 Q200,48 232,38 Q246,112 326,146 Q316,262 330,350 Q200,364 70,350 Q84,262 74,146 Q154,112 168,38 Z",
        "M71,332 Q200,346 329,332 L330,350 Q200,364 70,350 Z",
        "M72,336 Q200,350 328,336",
        "M172,62 Q152,120 80,152 M228,62 Q248,120 320,152",
    ),
    "cropped": (
        "M164,38 Q200,48 236,38 Q252,110 352,142 Q344,230 350,302 Q200,318 50,302 Q56,230 48,142 Q148,110 164,38 Z",
        "M51,283 Q200,299 349,283 L350,302 Q200,318 50,302 Z",
        "M52,288 Q200,304 348,288",
        "M168,62 Q146,118 54,148 M232,62 Q254,118 346,148",
    ),
}
_HALTER_BAND = "M166,48 Q164,34 172,29 Q200,22 228,29 Q236,34 234,48 Q200,62 166,48 Z"
_COLLAR_LEAF = "M158,36 L200,76 L170,104 L138,62 Q144,44 158,36 Z"
_COLLAR_INSIDE = "M158,36 Q200,24 242,36 L200,76 Z"
_BOAT_PRINT = "M178,178 L222,178 L212,194 L188,194 Z M198,130 L198,172 L172,172 Z M204,138 L204,172 L226,172 Z"


def _folds(cloth: Cloth, hem: str) -> list[str]:
    """The soft folds from the arms and the hem, each a shaded hollow with a lit ridge beside it."""
    low = {"cropped": -52}.get(hem, 0)
    body = [
        _dim("M98,166 Q128,190 142,232 Q118,206 97,196 Z", 0.12),
        _dim("M302,166 Q272,190 258,232 Q282,206 303,196 Z", 0.12),
        _highlight("M146,240 Q124,206 104,194 M254,240 Q276,206 296,194", 3.5, 0.3),
    ]
    rising = [
        _dim("M112,338 Q126,290 118,236 Q138,292 132,340 Z", 0.12),
        _dim("M288,338 Q274,290 282,236 Q262,292 268,340 Z", 0.12),
        _dim("M180,341 Q196,300 188,262 Q206,306 200,342 Z", 0.1),
        _highlight(
            "M140,338 Q144,296 128,246 M208,340 Q212,304 196,264 M262,336 Q258,296 272,246",
            3.5,
            0.3,
        ),
    ]
    return [*body, *(lifted(rising, low) if low else rising)]


def sheen() -> list[str]:
    """A satin's gloss: two soft bands of light down the drape, each brighter along its middle."""
    return [
        _lit("M112,120 Q152,200 120,334 L160,336 Q184,210 150,118 Z", 0.12),
        _lit("M122,120 Q158,200 132,334 L148,335 Q172,210 138,118 Z", 0.16),
        _lit("M226,140 Q258,220 228,338 L258,336 Q288,230 256,138 Z", 0.1),
        _lit("M236,140 Q266,220 238,338 L249,337 Q278,230 246,138 Z", 0.14),
    ]


def _neck(cloth: Cloth, neckline: str) -> list[str]:
    """The neckline: its band, and the inside of the back in the open neck."""
    if neckline == "collared":
        leaf = [
            *cloth.piece(_COLLAR_LEAF, "collar", 2.2),
            *cloth.piece(_mirror(_COLLAR_LEAF), "collar", 2.2),
        ]
        placket = cloth.piece("M189,78 L211,78 L211,170 L189,170 Z", width=LW_DETAIL)
        return [
            *placket, *[button(200, y, 4.5) for y in (104, 130, 156)],
            _path(_COLLAR_INSIDE, cloth.lining, LW_DETAIL), *leaf,
            cloth.stitch("M196,79 L171,97 L144,62 M204,79 L229,97 L256,62", "collar"),
        ]  # fmt: skip
    _, band, inside = NECKS[neckline]
    out = [_path(inside, cloth.lining, LW_DETAIL), *cloth.piece(band, "collar", 2.2)]
    if neckline == "cowl":
        folds = "M143,76 C156,130 244,130 257,76 M140,62 C146,152 254,152 260,62"
        out += [cloth.crease(folds, 2), _highlight("M150,82 C164,122 236,122 250,82", 4, 0.4)]
    elif neckline == "roll_neck":
        out += [
            _path(inside, cloth.lining, LW_DETAIL),
            cloth.stitch("M156,48 Q200,72 244,48", "collar"),
        ]
    return out


def _arms(cloth: Cloth, sleeve: str) -> list[str]:
    """The two sleeves, each with its turned cuff and the light down its length."""
    arm, cuff, seam = _SLEEVES[sleeve]
    out = []
    for d, c, s in ((arm, cuff, seam), (_mirror(arm), _mirror(cuff), _mirror(seam))):
        out += [*cloth.piece(d), _dim(c, 0.07), cloth.stitch(s)]
    if sleeve != "short":
        out += [
            _dim("M62,140 Q84,158 98,196 Q76,174 56,168 Z", 0.14),
            _dim("M338,140 Q316,158 302,196 Q324,174 344,168 Z", 0.14),
        ]
    return out


def _straps(cloth: Cloth, neckline: str) -> list[str]:
    """A camisole: a front on two thin straps, the inside of its back seen behind it."""
    front = _CAMI.format(cut=_CAMI_CUTS[neckline])
    edge = front[: front.index(" Q314,220")]
    return [
        *cloth.piece(_STRAP, width=LW_DETAIL),
        *cloth.piece(_mirror(_STRAP), width=LW_DETAIL),
        _path("M118,92 Q200,64 282,92 L260,140 L140,140 Z", cloth.lining, LW_DETAIL),
        *cloth.piece(front),
        _line(edge, 1.3, ' stroke-dasharray="4 3" transform="translate(0 7)"', cloth.seam),
        *cloth.piece(_CAMI_HEM, "hem", LW_DETAIL),
    ]


def top(
    paint: str,
    fill: Fill,
    label: str | None,
    neckline: str = "crew",
    sleeve: str = "short",
    kind: str = "tee",
    neck: str = "",
    cut: str = "",
    cloth: str = "jersey",
    trim: str = "",
) -> list[str]:
    """A top laid flat. ``neck`` is a neckline the record names more closely than its drawing
    does (slash, collared); ``cut`` its length or its straps; ``trim`` a detail of its own."""
    own = Cloth(paint, fill, cloth)
    neckline = neck or neckline
    bare = sleeve == "sleeveless"
    ground, lift = _CROPPED_ROOM.get(sleeve, (296, 26)) if cut == "cropped" else (358, -6)
    out = [*own.defs(), _shadow(200, ground, 112)]
    if cut == "camisole":
        out += _straps(own, neckline)
    elif neckline == "halter":
        body, hem, sewn, arms = _HALTERS[cut]
        out += [
            *own.piece(body), *own.piece(hem, "hem", 1.2), own.stitch(sewn, "hem"), own.stitch(arms),
            *own.piece(_HALTER_BAND, "collar", 2.2),
            _path("M175,31 Q200,25 225,31 Q200,40 175,31 Z", own.lining, LW_DETAIL),
            own.crease("M178,60 Q176,90 160,122 M190,62 Q190,96 184,130 M210,62 Q210,96 216,130 M222,60 Q224,90 240,122"),
        ]  # fmt: skip
    else:
        sides, hem, sewn = (_BARE if bare else _LENGTHS)[cut]
        back = NECKS["crew" if neckline == "collared" else neckline][0]
        out += [] if bare else _arms(own, sleeve)
        out += own.piece(f"{back} {sides}")
        if bare:
            hole = _CROP_ARMHOLE if cut else _ARMHOLE
            out.append(f'<g transform="translate(7 2)">{own.stitch(hole)}</g>')
            out.append(f'<g transform="translate(-7 2)">{own.stitch(_mirror(hole))}</g>')
        out += [*own.piece(hem, "hem", 1.2), own.stitch(sewn, "hem")]
    out += [*_folds(own, cut), *(sheen() if cloth == "satin" else [])]
    if cut != "camisole" and neckline != "halter":
        out += _neck(own, neckline)
    out.append(_highlight("M112,80 Q108,124 109,160", 5, 0.32))
    out += _trims(own, trim)
    return lifted(out, lift)


def _trims(cloth: Cloth, trim: str) -> list[str]:
    """The one detail a title names beside its cut."""
    if trim == "belt":
        belt = "M97,222 Q200,234 303,222 L304,244 Q200,256 96,244 Z"
        return [
            *cloth.piece(belt, width=LW_DETAIL),
            _path("M186,226 L214,226 L214,252 L186,252 Z", "#c9ced4", LW_DETAIL),
            _path("M193,232 L207,232 L207,246 L193,246 Z", cloth.fill.base, 1.2),
        ]
    if trim == "pleats":
        return [
            cloth.crease(
                " ".join(f"M{x},104 L{x + (x - 200) // 8},330" for x in range(146, 260, 12)), 2
            )
        ]
    if trim == "seams":
        return [
            cloth.crease("M136,104 Q160,200 138,346 M264,104 Q240,200 262,346", 2),
            cloth.stitch("M142,106 Q166,200 144,346 M258,106 Q234,200 256,346"),
        ]
    if trim == "pockets":
        return [
            cloth.crease("M118,262 L146,304 M282,262 L254,304", 3),
            cloth.stitch("M125,260 L152,300 M275,260 L248,300"),
        ]
    if trim == "boat":
        return [_path(_BOAT_PRINT, cloth.trim, 1)]
    if trim == "lace":
        lace = " ".join(
            f"M{x},{342 - (x - 200) ** 2 // 1100} q5,11 10,0" for x in range(80, 312, 10)
        )
        return [_line(lace, 2, stroke=cloth.thread)]
    if trim == "embroidery":
        sprigs = " ".join(
            f"M{x},{y} L{x + 10},{y + 10} M{x + 10},{y} L{x},{y + 10} M{x + 5},{y - 3} L{x + 5},{y + 13}"
            for x, y in ((134, 120), (152, 146), (172, 168), (218, 168), (238, 146), (256, 120))
        )
        return [_line(sprigs, 1.8, stroke=cloth.trim)]
    return []


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {"tee": tee, "top": top}
