"""The textured drawings of pyjamas, a knitted jumper, a mug, a baby beaker, an apron, a bed valance,
a tea towel and a roll of wrapping paper (gen#1193).

:mod:`textured_looks` says which categories are drawn with :data:`DRAWINGS`; the plain drawings of
:mod:`kit_surfaces` stay for the shapes' other types (a Kitchen Roll keeps ``wrapping_paper``).
Each is lit from the upper left by a gradient over the record's paint, so a print's pattern still
shows, with its own material on top: a knit's ribs, flannel's piping and buttons, a glaze and its
unglazed foot, a beaker's soft spout, an apron's stitched pocket, a valance's pleats, a towel's
woven bands, a roll's paper layers. Each fills at least half of the product area at every size and
pack sold (``tests/test_textured_surfaces_1193.py``).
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
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import (
    _CUFF,
    _FLEECE,
    _HEM,
    _LONG_SLEEVE,
    _light,
    _shaded,
)
from synthetic_ecommerce_data.domains.retail.kit_textured_gifts import _round


def _tone(fill: Fill, t: float) -> str:
    """The record's own color made darker (``t`` above 0) or lighter (below 0)."""
    return _shade(fill.base, t) if t >= 0 else _tint(fill.base, -t)


# --------------------------------------------------------------------------
# Knitted jumper
# --------------------------------------------------------------------------

#: neckline -> its rib band, and the inside of the back seen through the open neck.
_NECKS = {
    "crew": (
        "M146,42 Q156,102 200,104 Q244,102 254,42 L240,37 Q234,84 200,86 Q166,84 160,37 Z",
        "M160,37 Q200,50 240,37 Q234,84 200,86 Q166,84 160,37 Z",
    ),
    "v_neck": (
        "M146,42 L200,146 L254,42 L240,37 L200,118 L160,37 Z",
        "M160,37 Q200,50 240,37 L200,118 Z",
    ),
    "roll_neck": (
        "M146,42 Q144,16 156,8 Q200,-2 244,8 Q256,16 254,42 Q248,94 200,96 Q152,94 146,42 Z",
        "",
    ),
}


def wool(paint: str, fill: Fill, label: str | None, neckline: str = "crew") -> list[str]:
    """A knitted jumper laid flat: the sweatshirt's cut in knit, its columns of stitches running
    down the body and sleeves, deep ribbed welts at the hem and cuffs, and its own neckline."""
    seam = _shade(fill.base, 0.45)
    collar, inside = _NECKS.get(neckline, _NECKS["crew"])
    # the knit's columns: one stroke each, bowed a little as a laid-flat body is
    columns = " ".join(
        f"M{x},{70 + abs(x - 200) // 6} Q{x + (x - 200) / 40:.1f},200 {x},316" for x in range(116, 290, 12)
    )
    sleeve_columns = " ".join(f"M{x},{y} L{x - 38},{y + 214}" for x, y in ((96, 90), (84, 120), (74, 150)))
    sleeve_columns += " " + _mirror(sleeve_columns)
    hem_ribs = " ".join(f"M{x},{320 - (x - 200) ** 2 / 2300:.1f} L{x},{352 - (x - 200) ** 2 / 2300:.1f}" for x in range(102, 300, 6))
    cuff_ribs = " ".join(
        f"M{x},{y} L{x - 3},{y + 32} M{400 - x},{y} L{403 - x},{y + 32}"
        for x, y in ((30, 303), (36, 306), (42, 309), (48, 311), (54, 312), (60, 313), (66, 313), (72, 313))
    )
    if neckline == "roll_neck":
        collar_ribs = " ".join(f"M{x},{12 + abs(x - 200) / 8:.1f} L{x},{90 - abs(x - 200) / 3:.1f}" for x in range(158, 244, 7))
        fold = _line("M150,30 Q200,44 250,30", 1.6, ' stroke-opacity=".7"', seam)
    else:
        collar_ribs = " ".join(
            f"M{x0},{y0} L{x1},{y1} M{400 - x0},{y0} L{400 - x1},{y1}"
            for x0, y0, x1, y1 in ((150, 52, 162, 47), (156, 66, 168, 59), (162, 80, 174, 71), (170, 92, 180, 80))
        )
        fold = ""
    folds = (
        "M100,170 Q132,200 146,250 Q120,218 98,204 Z",
        "M62,132 Q86,150 97,186 Q76,166 57,160 Z",
        "M34,252 Q62,264 90,260 Q62,278 30,270 Z",
    )
    return [
        _light("wool-light", 0.3, 0.32),
        _shadow(200, 356, 116),
        *_shaded(_LONG_SLEEVE, paint, "wool-light"),
        *_shaded(_mirror(_LONG_SLEEVE), paint, "wool-light"),
        *_shaded(_FLEECE, paint, "wool-light"),
        _line(f"{columns} {sleeve_columns}", 1.0, ' stroke-opacity=".28"', seam),
        *[_dim(d, 0.12) for f in folds for d in (f, _mirror(f))],
        _highlight("M150,262 Q130,224 106,208 M250,262 Q270,224 294,208", 3.5, 0.3),
        _highlight("M112,72 Q106,120 107,162 M66,128 L42,238", 5, 0.32),
        *[p for d in (_CUFF, _mirror(_CUFF)) for p in _shaded(d, paint, "wool-light")],
        _path(_HEM, paint, 3.0, ' class="part-hem"'),
        f'<path d="{_HEM}" fill="url(#wool-light)"/>',
        *([_path(inside, _shade(fill.base, 0.35), LW_DETAIL)] if inside else []),
        _path(collar, paint, 2.2, f' class="part-collar" data-neckline="{neckline}"'),
        f'<path d="{collar}" fill="url(#wool-light)"/>',
        fold,
        _line(f"{collar_ribs} {hem_ribs} {cuff_ribs}", 1.3, ' stroke-opacity=".6"', seam),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Pyjamas
# --------------------------------------------------------------------------

_PJ_TORSO = "M150,34 Q200,48 250,34 L296,52 Q300,140 300,236 Q200,248 100,236 Q100,140 104,52 Z"
_PJ_SLEEVE = "M106,52 Q74,60 62,94 L26,206 Q50,222 80,220 L102,150 Z"
_PJ_CUFF = "M26,204 Q50,220 80,218 L76,240 Q50,242 24,228 Z"
_PJ_LEGS = "M98,198 L302,198 L310,356 L212,356 L200,262 L188,356 L90,356 Z"
_PJ_ANKLE = "M91,334 L190,334 L188,356 L90,356 Z"
_PJ_LAPEL = "M150,34 Q156,40 200,120 Q178,104 148,82 L136,58 Q144,46 150,34 Z"
_PJ_POCKET = "M226,128 L268,128 L268,172 Q247,178 226,172 Z"


def flannel(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A pyjama set laid flat: the shirt, with its notched collar, piping, buttons and breast
    pocket, over its trousers, whose legs show below the shirt's hem."""
    piping = _tint(fill.base, 0.72) if fill.base.startswith("#") else "#f4f1ea"
    seam = _shade(fill.base, 0.45)
    buttons = "".join(
        f'<circle cx="200" cy="{y}" r="5" fill="{piping}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
        for y in (140, 172, 204)
    )
    return [
        _light("flannel-light", 0.3, 0.3),
        _shadow(200, 358, 120),
        # the trousers, behind the shirt
        *_shaded(_PJ_LEGS, paint, "flannel-light"),
        _dim("M200,262 L196,300 L188,356 L170,356 Q186,300 200,262 Z", 0.14),
        _dim("M122,250 Q132,300 128,334 L118,334 Q122,296 122,250 Z", 0.1),
        _dim("M278,250 Q268,300 272,334 L282,334 Q278,296 278,250 Z", 0.1),
        *[p for d in (_PJ_ANKLE, _mirror(_PJ_ANKLE)) for p in (_path(d, paint, 2.4, ' class="part-cuffs"'), f'<path d="{d}" fill="url(#flannel-light)"/>')],
        _line("M92,334 L190,334 M210,334 L308,334", 3, "", piping),
        # the shirt
        *_shaded(_PJ_SLEEVE, paint, "flannel-light"),
        *_shaded(_mirror(_PJ_SLEEVE), paint, "flannel-light"),
        *_shaded(_PJ_TORSO, paint, "flannel-light"),
        *[p for d in (_PJ_CUFF, _mirror(_PJ_CUFF)) for p in (_path(d, paint, 2.4, ' class="part-cuffs"'), f'<path d="{d}" fill="url(#flannel-light)"/>')],
        _line("M27,206 Q50,222 79,220 M373,206 Q350,222 321,220", 3, "", piping),
        _dim("M104,170 Q130,196 140,232 L118,234 Q114,206 104,190 Z", 0.1),
        _dim("M296,170 Q270,196 260,232 L282,234 Q286,206 296,190 Z", 0.1),
        _path("M160,37 Q200,50 240,37 L200,120 Z", _shade(fill.base, 0.35), LW_DETAIL),
        _line("M200,120 L200,238", LW_DETAIL),
        *[p for d in (_PJ_LAPEL, _mirror(_PJ_LAPEL)) for p in _shaded(d, paint, "flannel-light", 2.2)],
        _line(f"{_PJ_LAPEL} {_mirror(_PJ_LAPEL)}", 3, ' stroke-opacity=".9"', piping),
        *_shaded(_PJ_POCKET, paint, "flannel-light", 2.0),
        _line("M226,130 L268,130", 3, "", piping),
        buttons,
        _highlight("M114,66 Q108,140 110,222 M70,104 L40,200", 5, 0.32),
        _line("M102,236 Q200,248 298,236 M108,56 Q104,120 104,160 M292,56 Q296,120 296,160", 1.1, ' stroke-dasharray="4 3"', seam),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Mug and baby beaker
# --------------------------------------------------------------------------

_MUG_BODY = "M74,72 L290,72 L290,326 Q290,352 262,352 L102,352 Q74,352 74,326 Z"
_MUG_HANDLE = "M288,114 Q362,110 364,206 Q364,300 288,302 L288,270 Q334,266 334,206 Q334,146 288,146 Z"
_MUG_FOOT = "M74,322 Q182,334 290,322 L290,326 Q290,352 262,352 L102,352 Q74,352 74,326 Z"


def stoneware(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A glazed mug with its handle to the right: the glaze shines on the round body, the inside
    is glazed lighter, and the foot is bare clay."""
    inside = _tint(fill.base, 0.55) if fill.base.startswith("#") else "#f4f1ea"
    return [
        _round("mug-round", 0.46, 0.34),
        _light("mug-light", 0.3, 0.3),
        _shadow(200, 352, 156),
        *_shaded(_MUG_HANDLE, paint, "mug-light"),
        _highlight("M300,124 Q350,128 352,196", 4, 0.5),
        *_shaded(_MUG_BODY, paint, "mug-round"),
        _path(_MUG_FOOT, "#d9c9a8", LW_DETAIL),
        _dim(_MUG_FOOT, 0.12),
        f'<ellipse cx="182" cy="72" rx="108" ry="22" fill="{paint}" stroke="{INK}" stroke-width="3"/>',
        f'<ellipse cx="182" cy="74" rx="96" ry="16" fill="{inside}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _dim("M86,74 Q182,56 278,74 Q182,64 86,74 Z", 0.2),
        _highlight("M98,104 L98,316", 9, 0.5),
        _highlight("M120,96 L120,180", 4, 0.35),
    ]


_BEAKER_BODY = "M100,150 L300,150 L288,330 Q286,356 260,356 L140,356 Q114,356 112,330 Z"
_BEAKER_LID = "M90,122 L310,122 L310,158 Q200,170 90,158 Z"
_BEAKER_DOME = "M106,124 Q118,96 200,92 Q282,96 294,124 Z"
_BEAKER_SPOUT = "M166,100 L178,40 Q200,28 222,40 L234,100 Z"
_BEAKER_HANDLE = "M104,176 Q34,170 32,222 Q32,276 112,276 L113,246 Q64,246 64,222 Q64,200 106,206 Z"


def beaker(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A baby's beaker: a two-handled cup with measure marks, under a screw lid with a soft spout."""
    lid = _tint(fill.base, 0.6) if fill.base.startswith("#") else "#f4f1ea"
    marks = " ".join(f"M118,{y} L{140 if i % 2 else 132},{y}" for i, y in enumerate(range(200, 330, 22)))
    return [
        _round("beaker-round", 0.46, 0.3),
        _shadow(200, 356, 150),
        *_shaded(_BEAKER_HANDLE, paint, "beaker-round"),
        *_shaded(_mirror(_BEAKER_HANDLE), paint, "beaker-round"),
        *_shaded(_BEAKER_BODY, paint, "beaker-round"),
        _line(marks, 2, ' stroke-opacity=".7"', "#ffffff"),
        _highlight("M122,170 L130,324", 8, 0.45),
        _path(_BEAKER_SPOUT, "#f4f1ea", 2.4, ' class="spout"'),
        f'<path d="{_BEAKER_SPOUT}" fill="url(#beaker-round)"/>',
        _line("M190,44 L190,52 M210,44 L210,52", 2),
        *_shaded(_BEAKER_DOME, lid, "beaker-round", 2.4),
        *_shaded(_BEAKER_LID, lid, "beaker-round", 2.6),
        _line(" ".join(f"M{x},126 L{x},{160 - abs(x - 200) / 24:.1f}" for x in range(104, 300, 12)), 1.1, ' stroke-opacity=".35"'),
        _highlight("M100,132 L300,132", 3, 0.5),
    ]


# --------------------------------------------------------------------------
# Apron
# --------------------------------------------------------------------------

_APRON = "M144,64 L256,64 L260,150 Q280,178 326,180 L350,354 Q200,368 50,354 L74,180 Q120,178 140,150 Z"
_APRON_POCKET = "M108,240 L292,240 L290,306 Q200,312 110,306 Z"


def canvas(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A cotton bib apron: a neck strap, waist ties, a stitched hem and a divided front pocket."""
    strap = _shade(fill.base, 0.15) if fill.base.startswith("#") else paint
    seam = _shade(fill.base, 0.45)
    return [
        _light("apron-light", 0.32, 0.3),
        _shadow(200, 358, 150),
        # the strap and the ties, each a band of the same cloth
        _line("M150,70 Q138,20 200,16 Q262,20 250,70", 11),
        _line("M150,70 Q138,20 200,16 Q262,20 250,70", 7, "", strap),
        _line("M78,184 Q38,198 32,262 Q30,304 44,336 M322,184 Q362,198 368,262 Q370,304 356,336", 11),
        _line("M78,184 Q38,198 32,262 Q30,304 44,336 M322,184 Q362,198 368,262 Q370,304 356,336", 7, "", strap),
        *_shaded(_APRON, paint, "apron-light"),
        _dim("M120,190 Q132,270 122,352 L100,350 Q118,270 104,192 Z", 0.1),
        _dim("M284,190 Q270,270 282,352 L302,350 Q284,270 298,192 Z", 0.1),
        _dim("M196,312 Q204,336 200,360 L188,360 Q194,336 186,312 Z", 0.1),
        *_shaded(_APRON_POCKET, paint, "apron-light", 2.4),
        _path("M108,240 L292,240 L292,252 L108,252 Z", _tone(fill, 0.12) if fill.base.startswith("#") else paint, LW_DETAIL),
        _line("M200,252 L200,308 M116,258 L284,258", 1.2, ' stroke-dasharray="4 3"', seam),
        _line("M150,72 L152,148 Q130,182 82,188 L60,346 Q200,360 340,346 L318,188 Q270,182 248,148 L250,72", 1.2, ' stroke-dasharray="5 4"', seam),
        _highlight("M156,78 L156,146 M90,196 L74,330", 5, 0.32),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Bed valance
# --------------------------------------------------------------------------

_DECK = "M74,102 L326,102 L366,152 L34,152 Z"
_DROP = "M34,152 L366,152 L366,342 Q200,350 34,342 Z"


def valance(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A bed valance on its divan base, seen from a little above: the flat platform it lies on
    under the mattress, and its gathered skirt dropping to the floor with a pleat at each
    corner."""
    deck = _tint(fill.base, 0.35) if fill.base.startswith("#") else paint
    seam = _shade(fill.base, 0.4)
    gathers = [_dim(f"M{x},156 Q{x + 6},250 {x - 2},340 L{x + 10},342 Q{x + 14},250 {x + 10},156 Z", 0.1) for x in range(52, 352, 26)]
    return [
        _light("valance-light", 0.34, 0.28),
        _shadow(200, 346, 176),
        *_shaded(_DECK, deck, "valance-light"),
        _line("M88,112 L312,112 L344,144 L56,144 Z", 1.2, ' stroke-dasharray="5 4"', seam),
        *_shaded(_DROP, paint, "valance-light"),
        *gathers,
        _path("M34,152 L58,152 L50,344 Q42,344 34,342 Z", _tone(fill, 0.1) if fill.base.startswith("#") else paint, LW_DETAIL),
        _path("M366,152 L342,152 L350,344 Q358,344 366,342 Z", _tone(fill, 0.1) if fill.base.startswith("#") else paint, LW_DETAIL),
        _line("M200,156 L200,346", 1.6, ' stroke-opacity=".6"', seam),
        _line("M36,326 Q200,334 364,326", 1.2, ' stroke-dasharray="5 4"', seam),
        _highlight("M40,160 L364,160", 4, 0.45),
        _highlight("M90,106 L300,106", 3, 0.4),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Tea towel
# --------------------------------------------------------------------------

_TOWEL = "M90,52 L310,52 L312,350 Q200,358 88,350 Z"


def woven(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A cotton tea towel hanging from its loop: hemmed, a woven band near each end, and two
    soft folds down its length."""
    band = _shade(fill.base, 0.32) if fill.base.startswith("#") else INK
    seam = _shade(fill.base, 0.45)
    weave = " ".join(f"M94,{y} L306,{y}" for y in range(92, 300, 8))
    return [
        _light("towel-light", 0.34, 0.28),
        _shadow(200, 354, 128),
        _path("M200,58 Q180,32 200,22 Q220,32 200,58", "none", 7),
        _path("M200,58 Q180,32 200,22 Q220,32 200,58", "none", 4, "", band),
        *_shaded(_TOWEL, paint, "towel-light"),
        _line(weave, 0.8, ' stroke-opacity=".18"', seam),
        _dim("M150,56 Q160,200 146,352 L132,352 Q144,200 136,56 Z", 0.1),
        _lit("M162,56 Q172,200 160,352 L150,352 Q160,200 152,56 Z", 0.18),
        _dim("M258,56 Q248,200 262,352 L248,352 Q238,200 246,56 Z", 0.1),
        *[_path(f"M89,{y} L311,{y} L311,{y + h} L89,{y + h} Z", band, 1.2) for y, h in ((64, 10), (80, 5), (306, 10), (322, 5))],
        _line("M96,58 L304,58 M96,342 L304,342", 1.1, ' stroke-dasharray="4 3"', seam),
        _highlight("M102,96 L100,296", 5, 0.32),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Wrapping paper
# --------------------------------------------------------------------------

_ROLL = "M62,76 L318,76 A24,56 0 0 1 318,188 L62,188 A24,56 0 0 1 62,76 Z"
_SHEET = "M62,170 L318,170 L352,350 L40,350 Z"


def _roll_light(gid: str) -> str:
    """The gradient of a roll lying on its side: light along its upper third, shade beneath."""
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#000000" stop-opacity=".12"/>'
        '<stop offset=".28" stop-color="#ffffff" stop-opacity=".42"/>'
        '<stop offset=".55" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000000" stop-opacity=".34"/></linearGradient>'
    )


def rolled(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A roll of wrapping paper with a length unrolled toward the viewer, its front edge curling
    up to show the paper's white back; the roll's end shows its layers round a card core."""
    seam = _shade(fill.base, 0.4)
    layers = "".join(
        f'<ellipse cx="318" cy="132" rx="{rx:g}" ry="{ry:g}" fill="none" stroke="{seam}" stroke-width="1" stroke-opacity=".7"/>'
        for rx, ry in ((19, 46), (15, 37))
    )
    return [
        _roll_light("roll-light"),
        _light("paper-light", 0.3, 0.26),
        _shadow(196, 352, 160),
        *_shaded(_SHEET, paint, "paper-light"),
        _dim("M62,190 L318,190 L322,212 L58,212 Z", 0.16),
        _path("M40,350 Q196,340 352,350 L348,330 Q196,318 44,330 Z", "#f4f1ea", 2.4),
        _dim("M44,330 Q196,318 348,330 L346,336 Q196,326 46,336 Z", 0.12),
        *_shaded(_ROLL, paint, "roll-light"),
        f'<ellipse cx="318" cy="132" rx="24" ry="56" fill="{paint}" stroke="{INK}" stroke-width="3"/>',
        layers,
        f'<ellipse cx="318" cy="132" rx="10" ry="22" fill="#c9a26b" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        '<ellipse cx="318" cy="132" rx="5" ry="13" fill="#5a4630"/>',
        _highlight("M70,98 L300,98", 6, 0.45),
    ]  # fmt: skip


DRAWINGS = {
    "wool": wool,
    "flannel": flannel,
    "stoneware": stoneware,
    "beaker": beaker,
    "canvas": canvas,
    "valance": valance,
    "woven": woven,
    "rolled": rolled,
}
