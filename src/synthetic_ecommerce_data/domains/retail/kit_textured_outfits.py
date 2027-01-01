"""The textured drawings of a belt, a co-ord set, an outfit set, a pack of hangers and a filled gift
bag (gen#1194).

:mod:`textured_looks` says which categories are drawn with them, and which kind of each a title
names (a boat neck, a scarf hanger). A co-ord is a matching top and trousers and an outfit set a
tee with jeans, so each has a drawing of its own; a Gift Set's bag shows its three products, which
the empty Gift Bag of :mod:`kit_textured_gifts` has none of. Each fills at least half of the
product area at every size and pack sold (``tests/test_textured_looks_1559.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _disk, _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded
from synthetic_ecommerce_data.domains.retail.kit_textured_gifts import _rect, _rope, _round

BRASS = "#d0a648"
STEEL = "#c3c8ce"
DENIM = "#4a6a94"
THREAD = "#dba24a"


def _is_dark(color: str) -> bool:
    return sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) < 240


def _seam(color: str) -> str:
    """The color a seam shows in on cloth of ``color``: darker, or lighter on a dark cloth, where
    a darker one cannot be seen."""
    return _tint(color, 0.42) if _is_dark(color) else _shade(color, 0.45)


# --------------------------------------------------------------------------
# Belt
# --------------------------------------------------------------------------

#: The coil's half width, and per kind the strap's width, the coil's half depth and the top of it.
_COIL = 166
_STRAP = {"jeans": (150, 74, 108), "brogue": (132, 78, 116), "slim": (108, 84, 126)}


def coil(paint: str, fill: Fill, label: str | None, kind: str = "jeans") -> list[str]:
    """A leather belt rolled up, as it is sold: the turns of its strap from above, and round the
    front its buckle, its keeper and the punched tip. ``jeans`` is wide with a brass roller buckle,
    ``slim`` narrower with a steel pin buckle, and ``brogue`` punched along both edges."""
    wide, deep, top = _STRAP[kind]
    metal = STEEL if kind == "slim" else BRASS
    seam = _shade(fill.base, 0.42)

    def at(u: float, v: float) -> tuple[float, float]:
        """The point of the front face ``u`` radians round from its middle, ``v`` down the strap."""
        return 200 + _COIL * math.sin(u), top + v + deep * math.cos(u)

    def along(u0: float, u1: float, v: float) -> str:
        pts = [at(u0 + (u1 - u0) * i / 16, v) for i in range(17)]
        return " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)

    def strip(u0: float, u1: float, v0: float, v1: float) -> str:
        return f"M{along(u0, u1, v0)} L{along(u1, u0, v1)} Z"

    def ring(r: float) -> str:
        return (
            f"M{200 - _COIL * r:.1f},{top} A{_COIL * r:.1f},{deep * r:.1f} 0 1 1 {200 + _COIL * r:.1f},{top} "
            f"A{_COIL * r:.1f},{deep * r:.1f} 0 1 1 {200 - _COIL * r:.1f},{top} Z"
        )

    def turns(r0: float, r1: float, n: int, grow: float = 0.0) -> str:
        pts = []
        for i in range(n * 40 + 1):
            a, r = 0.9 + i * math.tau / 40, r0 + (r1 - r0) * i / (n * 40) + grow
            pts.append(f"{200 + _COIL * r * math.cos(a):.1f},{top + deep * r * math.sin(a):.1f}")
        return "M" + " L".join(pts)

    wall = (
        f"M{200 - _COIL},{top} L{200 - _COIL},{top + wide} A{_COIL},{deep} 0 0 0 {200 + _COIL},{top + wide} "
        f"L{200 + _COIL},{top} A{_COIL},{deep} 0 0 1 {200 - _COIL},{top} Z"
    )
    edge = _tint(fill.base, 0.16)
    out = [
        _round("belt-round", 0.36, 0.44),
        _light("belt-light", 0.34, 0.3),
        _shadow(200, top + wide + deep - 4, 158),
        *_shaded(wall, paint, "belt-round"),
        # the turns of the strap, seen edge on, round the hollow middle
        _path(ring(1), edge),
        f'<path d="{ring(1)}" fill="url(#belt-light)"/>',
        _line(turns(0.93, 0.5, 4), 3.4, "", _shade(fill.base, 0.62)),
        _highlight(turns(0.93, 0.5, 4, 0.03), 1.4, 0.4),
        _path(ring(0.46), _shade(fill.base, 0.62), LW_DETAIL),
        _path(
            f"M{200 - _COIL * 0.46:.1f},{top} A{_COIL * 0.46:.1f},{deep * 0.46:.1f} 0 0 1 {200 + _COIL * 0.46:.1f},{top} "
            f"Q200,{top + 14} {200 - _COIL * 0.46:.1f},{top} Z",
            _shade(fill.base, 0.36),
            0,
        ),
    ]
    # the strap's face: a creased edge, and stitching or the brogue's punched holes
    if kind == "brogue":
        for v in (17, wide - 17):
            big = [at(-1.2 + 0.1 * i, v) for i in range(25)]
            small = [at(-1.15 + 0.1 * i, v + dv) for i in range(24) for dv in (-5, 5)]
            out += [
                _line(
                    " ".join(f"M{x:.1f},{y:.1f} h.1" for x, y in big), 8, "", _shade(fill.base, 0.7)
                ),
                _line(
                    " ".join(f"M{x:.1f},{y:.1f} h.1" for x, y in small),
                    3.2,
                    "",
                    _shade(fill.base, 0.7),
                ),
            ]
        rim = [7, 28, wide - 28, wide - 7]
    else:
        rim = [9, wide - 9]
    dash = ' stroke-dasharray="7 4"'
    out += [_line(f"M{along(-1.5, 1.5, v)}", 1.8, dash, _tint(fill.base, 0.45)) for v in rim]
    # the tip, laid over the strap through the buckle and the keeper
    tip = f"M{along(-0.7, 1.06, 5)} L{at(1.2, wide / 2)[0]:.1f},{at(1.2, wide / 2)[1]:.1f} L{along(1.06, -0.7, wide - 5)} Z"
    middle = wide / 2
    out += [
        _dim(strip(0.1, 1.17, 14, wide + 3), 0.22),
        *_shaded(tip, paint, "belt-round", 2.4),
        _line(
            f"M{along(0.02, 1.02, 14)} M{along(0.02, 1.02, wide - 14)}",
            1.8,
            dash,
            _tint(fill.base, 0.45),
        ),
    ]
    if kind == "brogue":
        for v in (26, wide - 26):
            dots = [at(0.36 + 0.085 * i, v) for i in range(9)]
            out.append(
                _line(
                    " ".join(f"M{x:.1f},{y:.1f} h.1" for x, y in dots),
                    7.5,
                    "",
                    _shade(fill.base, 0.7),
                )
            )
    for u in (0.4, 0.55, 0.7, 0.85, 1.0):
        x, y = at(u, middle)
        rx = 6.5 * math.cos(u) + 1
        out += [
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="7" fill="{_shade(fill.base, 0.78)}" stroke="{seam}" stroke-width="1.4"/>',
            _highlight(
                f"M{x - rx:.1f},{y + 5:.1f} Q{x:.1f},{y + 10:.1f} {x + rx:.1f},{y + 5:.1f}",
                1.4,
                0.5,
            ),
        ]
    keeper = strip(0.1, 0.22, -4, wide + 4)
    out += [
        _dim(strip(0.13, 0.26, 0, wide + 5), 0.25),
        *_shaded(keeper, _shade(fill.base, 0.14), "belt-round", 2),
    ]
    # the buckle: its frame, the roller the strap turns on, and the prong across to it
    frame = f"M{along(-0.72, -0.1, -9)} L{along(-0.1, -0.72, wide + 9)} Z"
    bar = strip(-0.17, -0.05, 4, wide - 4)
    (px, py), (qx, qy) = at(-0.7, middle), at(-0.06, middle)
    return [
        *out,
        _line(frame, 19),
        _line(frame, 14, "", metal),
        _line(frame, 4, ' stroke-opacity=".35"', "#000000"),
        _highlight(f"M{along(-0.7, -0.12, -12)} M{at(-0.74, 0)[0]:.1f},{at(-0.74, 0)[1]:.1f} L{at(-0.74, wide)[0]:.1f},{at(-0.74, wide)[1]:.1f}", 3, 0.75),
        *([_path(bar, _shade(metal, 0.1), LW_DETAIL), _lit(strip(-0.15, -0.12, 6, wide - 6), 0.6)] if kind != "slim" else []),
        _line(f"M{px:.1f},{py:.1f} L{qx:.1f},{qy:.1f}", 14),
        _line(f"M{px:.1f},{py:.1f} L{qx:.1f},{qy:.1f}", 10, "", metal),
        _highlight(f"M{px:.1f},{py - 2:.1f} L{qx:.1f},{qy - 2:.1f}", 2.4, 0.7),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Co-ord set and outfit set
# --------------------------------------------------------------------------


def _cloth(d: str, paint: str, gid: str, edge: str, extra: str = "") -> list[str]:
    """A piece of a garment: ``d`` in ``paint``, outlined in the kit's ink, which a house style
    redraws in its brand's own hand. A dark cloth hides that ink, so it gets a fine line in its
    light seam color ``edge`` along the outline too, or its pieces would run together."""
    rim = [_line(d, 1.3, "", edge)] if paint.startswith("#") and _is_dark(paint) else []
    return [_path(d, paint, 2.8, extra), f'<path d="{d}" fill="url(#{gid})"/>', *rim]


_WIDE_LEFT = "M218,58 Q200,110 194,160 Q184,260 178,350 Q218,362 262,354 Q266,250 278,154 L278,58 Z"
_WIDE_RIGHT = (
    "M338,58 Q354,110 358,160 Q366,260 371,350 Q332,362 292,354 Q288,250 278,154 L278,58 Z"
)
_TOP_BODY = "M66,76 L98,64 Q132,78 166,64 L198,76 Q188,130 190,180 Q192,250 200,318 Q132,332 64,318 Q72,250 74,180 Q76,130 66,76 Z"
_TOP_LEFT = "M67,75 Q46,88 42,130 Q38,200 29,268 Q48,280 72,274 Q76,210 75,150 Q74,110 67,75 Z"
_TOP_RIGHT = (
    "M197,75 Q218,88 222,130 Q226,200 235,268 Q216,280 192,274 Q188,210 189,150 Q190,110 197,75 Z"
)


def _neck(kind: str, paint: str, fill: Fill, edge: str) -> list[str]:
    """The neckline of a co-ord's top: a wide boat, a straight slash, a tied bow or a round neck."""
    inside = _shade(fill.base, 0.34)
    if kind == "boat":
        return [
            _path("M78,71 L98,63 Q132,58 166,63 L186,71 Q132,104 78,71 Z", inside, 2, "", edge),
            _line("M76,75 Q132,112 188,75", 1.3, ' stroke-dasharray="4 3"', edge),
        ]
    if kind == "slash":
        return [
            _path("M66,75 L98,63 Q132,60 166,63 L198,75 Q132,83 66,75 Z", inside, 2, "", edge),
            _line("M70,84 Q132,92 194,84", 1.3, ' stroke-dasharray="4 3"', edge),
        ]
    if kind == "tie":
        band = "M100,66 Q132,46 164,66 Q160,88 132,94 Q104,88 100,66 Z"
        bow = (
            "M132,96 Q112,150 96,190 L120,200 Q132,150 136,98 Z",
            "M132,96 Q148,146 154,206 L178,198 Q164,140 138,96 Z",
            "M132,96 Q96,66 82,92 Q80,122 132,100 Z",
            "M132,96 Q168,66 182,92 Q184,122 132,100 Z",
            "M122,88 L144,88 L146,108 L120,108 Z",
        )
        return [
            _path(band, inside, 2, "", edge),
            *[p for d in bow for p in _cloth(d, paint, "cloth-light", edge)],
            _dim(
                "M132,98 Q104,96 90,98 Q104,110 132,100 Z M132,98 Q160,96 174,98 Q160,110 132,100 Z",
                0.2,
            ),
        ]
    return [
        _path("M98,65 Q132,58 166,65 Q160,108 132,110 Q104,108 98,65 Z", inside, 2, "", edge),
        _line("M93,68 Q100,117 132,118 Q164,117 171,68", 1.3, ' stroke-dasharray="4 3"', edge),
    ]  # fmt: skip


def coord(
    paint: str, fill: Fill, label: str | None, tee: str = "#ffffff", kind: str = "round"
) -> list[str]:
    """A co-ord: a long-sleeved top laid over wide, pressed trousers, both cut from the one cloth
    in the record's color. ``kind`` is the top's neckline. A co-ord matches by definition, so
    ``tee``, the color the flat drawing gave the top, is not drawn."""
    edge = _seam(fill.base)
    band = "M219,32 Q278,38 337,32 L340,59 Q278,66 216,59 Z"
    folds = (
        "M76,196 Q104,216 124,262 Q98,230 74,224 Z",
        "M190,150 Q164,176 152,224 Q172,196 190,184 Z",
        "M112,324 Q124,280 118,232 Q134,282 128,326 Z",
        "M44,150 Q58,168 74,170 Q58,182 40,172 Z",
        "M220,150 Q206,168 190,170 Q206,182 224,172 Z",
    )
    return [
        _light("cloth-light", 0.34, 0.26),
        _shadow(200, 354, 158),
        *_cloth(_WIDE_LEFT, paint, "cloth-light", edge),
        *_cloth(_WIDE_RIGHT, paint, "cloth-light", edge),
        # the pressed creases, the fly, the slant pockets and the hems
        _dim("M322,90 Q334,220 334,356 L346,355 Q346,220 322,90 Z", 0.12),
        _dim("M293,354 Q289,250 279,156 L286,156 Q300,250 306,356 Z", 0.16),
        _highlight("M314,86 Q326,220 326,350", 3.4, 0.42),
        _line("M318,88 Q330,220 330,354 M238,88 Q226,220 222,356", 1.4, "", edge),
        _line("M278,64 L278,152 M278,132 Q292,128 292,112 L292,64", 1.4, "", edge),
        _line("M330,66 L349,124 M226,66 L207,124", 1.8, "", edge),
        _line("M179,342 Q220,353 262,345 M370,342 Q332,353 292,345", 1.2, ' stroke-dasharray="4 3"', edge),
        *_cloth(band, paint, "cloth-light", edge, ' class="part-waistband"'),
        # the top's own shadow on the trousers under it
        _dim("M199,82 Q228,92 232,132 Q236,204 246,274 L236,284 Q214,290 203,284 L208,328 L184,330 L184,82 Z", 0.24),
        *_cloth(_TOP_LEFT, paint, "cloth-light", edge),
        *_cloth(_TOP_RIGHT, paint, "cloth-light", edge),
        *_cloth(_TOP_BODY, paint, "cloth-light", edge),
        *_neck(kind, paint, fill, edge),
        *[_dim(d, 0.13) for d in folds],
        _highlight("M82,196 Q106,214 128,258 M184,152 Q160,180 148,218 M134,322 Q140,280 126,238", 3, 0.32),
        _highlight("M54,100 Q48,170 41,256", 5, 0.36),
        _line("M66,308 Q132,322 198,308 M31,258 Q50,270 72,264 M233,258 Q214,270 192,264", 1.2, ' stroke-dasharray="4 3"', edge),
    ]  # fmt: skip


_JEAN_LEFT = "M62,58 Q46,100 42,150 Q36,250 40,352 Q74,360 112,354 Q114,250 123,150 L123,58 Z"
_JEAN_RIGHT = (
    "M184,58 Q200,100 204,150 Q210,250 206,352 Q172,360 134,354 Q132,250 123,150 L123,58 Z"
)
_TEE_BODY = "M200,82 L236,68 Q272,84 308,68 L344,82 Q336,130 338,180 Q338,240 342,300 Q272,314 202,300 Q206,240 206,180 Q208,130 200,82 Z"
_TEE_LEFT = "M201,81 Q180,94 170,128 L160,164 Q180,180 206,182 Q207,130 201,81 Z"
_TEE_RIGHT = "M343,81 Q360,94 366,128 L372,164 Q358,180 337,182 Q336,130 343,81 Z"


def outfit(paint: str, fill: Fill, label: str | None, tee: str = "#ffffff") -> list[str]:
    """An outfit set: a cotton tee in ``tee`` laid over five-pocket jeans in the record's fill,
    with an adjustable waist, topstitching, rivets and turned-up hems."""
    edge, tee_edge = _seam(fill.base), _seam(tee)
    band = "M63,32 Q123,38 183,32 L186,59 Q123,66 60,59 Z"
    cuffs = (
        "M39,322 Q76,332 113,325 L113,354 Q76,362 39,352 Z",
        "M207,322 Q170,332 133,325 L133,354 Q170,362 207,352 Z",
    )
    ribs = " ".join(
        f"M{x},{y} L{x + dx},{y - 9}"
        for x, y, dx in (
            (240, 86, 7),
            (247, 98, 6),
            (257, 106, 4),
            (272, 109, 0),
            (287, 106, -4),
            (297, 98, -6),
            (304, 86, -7),
        )
    )
    stitch = ' stroke-dasharray="5 3"'
    rivets = ((73, 70), (52, 112), (173, 70), (194, 112))
    return [
        _light("cloth-light", 0.34, 0.26),
        _light("tee-light", 0.3, 0.22),
        _shadow(200, 354, 158),
        *_cloth(_JEAN_LEFT, paint, "cloth-light", edge),
        *_cloth(_JEAN_RIGHT, paint, "cloth-light", edge),
        # the worn fade down each thigh, and the creases at the hip
        _lit("M72,120 Q64,200 72,290 Q92,290 98,200 Q98,140 88,116 Z", 0.16),
        _lit("M80,140 Q74,200 79,262 Q89,258 91,200 Q91,156 86,136 Z", 0.2),
        _dim("M135,322 Q132,240 124,152 L132,152 Q144,240 148,324 Z", 0.18),
        _dim("M118,152 Q92,156 70,176 Q96,166 120,166 Z M46,240 Q72,252 108,246 Q74,264 44,254 Z", 0.16),
        # the fly, the scooped pockets, the side seams, the rivets and the belt loops
        _line("M123,64 L123,150", 1.6, "", edge),
        _line("M126,140 Q140,134 140,116 L140,66 M137,140 Q146,132 146,116 L146,66", 1.5, stitch, THREAD),
        _line("M76,64 Q78,104 50,112 M170,64 Q168,104 196,112", 2, "", edge),
        _line("M80,64 Q82,109 49,117 M166,64 Q164,109 197,117", 1.5, stitch, THREAD),
        _line("M50,124 Q44,220 47,320", 1.5, stitch, THREAD),
        *[f'<circle cx="{x}" cy="{y}" r="3.2" fill="{BRASS}" stroke="{INK}" stroke-width=".9"/>' for x, y in rivets],
        *[p for d in cuffs for p in (*_cloth(d, paint, "cloth-light", edge), _lit(d, 0.2))],
        _line("M40,329 Q76,339 113,332 M206,329 Q170,339 133,332", 1.5, stitch, THREAD),
        *_cloth(band, paint, "cloth-light", edge, ' class="part-waistband"'),
        *[f'<rect x="{x}" y="{y}" width="8" height="33" rx="2" fill="{paint}" stroke="{edge}" stroke-width="1.5"/>' for x, y in ((84, 32), (154, 32))],
        f'<circle cx="123" cy="49" r="7" fill="{BRASS}" stroke="{INK}" stroke-width="1.4"/>',
        _highlight("M119,46 Q122,43 126,45", 1.8, 0.8),
        # the tee's own shadow on the jeans under it
        _dim("M196,90 Q172,102 162,132 L150,170 Q176,188 198,190 L194,308 L205,308 L212,84 Z", 0.24),
        *_cloth(_TEE_LEFT, tee, "tee-light", tee_edge),
        *_cloth(_TEE_RIGHT, tee, "tee-light", tee_edge),
        *_cloth(_TEE_BODY, tee, "tee-light", tee_edge),
        # the neck: the inside of the back, then the ribbed collar
        _path("M242,67 Q272,58 302,67 Q296,100 272,102 Q248,100 242,67 Z", _shade(tee, 0.3), LW_DETAIL, "", tee_edge),
        _path("M234,69 Q242,112 272,114 Q302,112 310,69 L300,66 Q294,99 272,101 Q250,99 244,66 Z", tee, 2, "", tee_edge),
        _line(ribs, 1, ' stroke-opacity=".7"', tee_edge),
        # a chest pocket, folds from the arms, and the hems' stitching
        _path("M296,136 L328,136 L328,164 L312,174 L296,164 Z", tee, 1.5, "", tee_edge),
        _line("M296,143 L328,143", 1.2, ' stroke-dasharray="4 3"', tee_edge),
        _dim("M207,186 Q238,206 250,250 Q226,224 206,216 Z M338,186 Q314,206 306,254 Q326,224 338,214 Z M236,306 Q252,262 244,222 Q264,264 256,309 Z", 0.12),
        _highlight("M213,186 Q240,206 254,246 M262,306 Q268,264 252,226", 3, 0.36),
        _highlight("M184,108 Q176,134 171,158", 4.4, 0.4),
        _line("M203,290 Q272,304 341,290 M163,155 Q182,170 206,172 M370,155 Q356,170 338,172", 1.2, ' stroke-dasharray="4 3"', tee_edge),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Hangers
# --------------------------------------------------------------------------


def _hook(x: float, y: float, rise: float = 40) -> list[str]:
    """A wire hook standing on (x, y): its stem, and its open crook to the right."""
    d = f"M{x},{y} L{x},{y - rise * 0.4:.1f} C{x},{y - rise * 1.15:.1f} {x + 28},{y - rise * 1.15:.1f} {x + 26},{y - rise * 0.55:.1f}"
    return [_line(d, 7.4), _line(d, 4.8, "", STEEL), _highlight(d, 1.4, 0.8)]


def _shoulders(paint: str, base: str, y: float, velvet: bool) -> list[str]:
    """One hanger shaped for the shoulders, its neck at ``y``: a broad, glossy one with a trouser
    bar, or a slim ``velvet`` one with a notch cut in each shoulder."""
    foot = 116
    if velvet:
        arm = (
            f"M36,{y + 92} Q58,{y + 78} 78,{y + 66} Q82,{y + 80} 94,{y + 74} Q99,{y + 66} 96,{y + 56} Q160,{y + 18} 200,{y} "
            f"Q240,{y + 18} 304,{y + 56} Q301,{y + 66} 306,{y + 74} Q318,{y + 80} 322,{y + 66} Q342,{y + 78} 364,{y + 92} "
            f"Q376,{y + 106} 362,{y + foot} L38,{y + foot} Q24,{y + 106} 36,{y + 92} Z "
            f"M70,{y + 100} L330,{y + 100} Q262,{y + 44} 200,{y + 26} Q138,{y + 44} 70,{y + 100} Z"
        )
        light = f"M52,{y + 88} Q64,{y + 80} 74,{y + 74} M102,{y + 60} Q160,{y + 24} 200,{y + 8} Q240,{y + 24} 298,{y + 60}"
        gloss, soft = 5, 0.24
    else:
        arm = (
            f"M34,{y + 88} Q110,{y + 14} 200,{y} Q290,{y + 14} 366,{y + 88} Q378,{y + 106} 360,{y + foot} "
            f"L40,{y + foot} Q22,{y + 106} 34,{y + 88} Z "
            f"M88,{y + 100} L312,{y + 100} Q262,{y + 48} 200,{y + 34} Q138,{y + 48} 88,{y + 100} Z"
        )
        light = f"M50,{y + 86} Q116,{y + 24} 200,{y + 9} Q284,{y + 24} 350,{y + 86}"
        gloss, soft = 5, 0.5
    return [
        *_hook(200, y + 6),
        f'<g class="hanger">{_path(arm, paint, 2.2, " fill-rule=" + chr(34) + "evenodd" + chr(34), _seam(base))}</g>',
        f'<path d="{arm}" fill="url(#hanger-light)" fill-rule="evenodd"/>',
        _dim(f"M40,{y + foot} L360,{y + foot} L362,{y + foot - 6} L38,{y + foot - 6} Z", 0.2),
        _highlight(light, gloss, soft),
    ]


def _stack(paint: str, base: str, count: int, velvet: bool) -> list[str]:
    """``count`` nested hangers, each in front of and below the one before."""
    gap = min(34.0, 168 / max(count - 1, 1))
    first = 190 - (gap * (count - 1) + 76) / 2 + 2
    out = []
    for i in range(count):
        out += _shoulders(paint, base, round(first + gap * i, 1), velvet)
    return out


def _bar(paint: str, base: str, y: float, thick: float = 24) -> list[str]:
    """The arched bar of a clip hanger, ``thick`` deep, its neck at ``y``, under its hook."""
    t = y + thick
    d = f"M42,{y + 18:g} Q120,{y:g} 200,{y - 4:g} Q280,{y:g} 358,{y + 18:g} Q374,{y + 6 + thick:g} 356,{t + 18:g} Q280,{t + 2:g} 200,{t:g} Q120,{t + 2:g} 44,{t + 18:g} Q26,{y + 6 + thick:g} 42,{y + 18:g} Z"
    return [
        *_hook(200, round(y + 2, 1)),
        f'<g class="hanger">{_path(d, paint, 2.2, "", _seam(base))}</g>',
        f'<path d="{d}" fill="url(#hanger-light)"/>',
        _dim(f"M44,{t + 18:g} Q120,{t + 2:g} 200,{t:g} Q280,{t + 2:g} 356,{t + 18:g} L358,{t + 12:g} Q280,{t - 6:g} 200,{t - 8:g} Q120,{t - 6:g} 42,{t + 12:g} Z", 0.2),
        _highlight(f"M50,{y + 21:g} Q120,{y + 5:g} 200,{y + 1:g} Q280,{y + 5:g} 350,{y + 21:g}", 3.4, 0.55),
    ]  # fmt: skip


def _clip(x: float, y: float, paint: str, base: str) -> list[str]:
    """A spring clip in the hanger's color, its jaw closed at ``y + 58`` on a grip of ridges."""
    body = f"M{x - 20},{y} L{x + 20},{y} L{x + 25},{y + 58} L{x - 25},{y + 58} Z"
    return [
        *_cloth(body, paint, "hanger-light", _seam(base)),
        _path(f"M{x - 11},{y + 14} L{x + 11},{y + 14} L{x + 11},{y + 24} L{x - 11},{y + 24} Z", STEEL, 1.2),
        _line(" ".join(f"M{x - 17},{y + v} L{x + 17},{y + v}" for v in (36, 42, 48)), 1.6, "", _seam(base)),
        _highlight(f"M{x - 14},{y + 6} L{x - 17},{y + 52}", 2.6, 0.6),
    ]  # fmt: skip


def _shorts(y: float) -> list[str]:
    """Denim shorts with turned hems, hung by the waistband at ``y``."""
    edge, stitch = _seam(DENIM), ' stroke-dasharray="5 3"'
    band = f"M84,{y} L316,{y} L318,{y + 28} L82,{y + 28} Z"
    left = f"M82,{y + 28} Q62,{y + 70} 46,344 Q46,352 56,352 L186,352 Q193,352 193,344 L200,{y + 92} L200,{y + 28} Z"
    right = f"M318,{y + 28} Q338,{y + 70} 354,344 Q354,352 344,352 L214,352 Q207,352 207,344 L200,{y + 92} L200,{y + 28} Z"
    fade = f"{(y + 380) / 2:.1f}"
    return [
        *_cloth(left, DENIM, "cloth-light", edge),
        *_cloth(right, DENIM, "cloth-light", edge),
        *[_lit(f"M{x},{fade} a26,40 0 1,1 52,0 a26,40 0 1,1 -52,0 Z", 0.13) for x in (92, 246)],
        _dim(f"M200,{y + 92} L193,352 L176,352 Q186,{y + 130} 200,{y + 92} Z", 0.16),
        _line(f"M200,{y + 28} L200,{y + 92} M203,{y + 84} Q218,{y + 80} 218,{y + 62} L218,{y + 28}", 1.6, stitch, THREAD),
        _line(f"M110,{y + 28} Q108,{y + 64} 72,{y + 72} M290,{y + 28} Q292,{y + 64} 328,{y + 72}", 1.8, "", edge),
        _line(f"M116,{y + 28} Q114,{y + 70} 71,{y + 79} M284,{y + 28} Q286,{y + 70} 329,{y + 79}", 1.5, stitch, THREAD),
        _lit("M51,328 L194,328 L193,352 L47,352 Z M349,328 L206,328 L207,352 L353,352 Z", 0.22),
        _line("M51,328 L194,328 M349,328 L206,328", 1.6, "", edge),
        *_cloth(band, DENIM, "cloth-light", edge),
        f'<circle cx="200" cy="{y + 14}" r="7" fill="{BRASS}" stroke="{INK}" stroke-width="1.4"/>',
    ]  # fmt: skip


def _clip_stack(paint: str, base: str, count: int, apart: float) -> list[str]:
    """``count`` nested clip hangers, each in front of and below the one before, its two clips
    ``apart`` from its middle."""
    gap = min(50.0, 200 / max(count - 1, 1))
    first = 170 - gap * (count - 1) / 2
    out = []
    for i in range(count):
        y = round(first + gap * i, 1)
        out += _bar(paint, base, y, 36)
        for x in (200 - apart, 200 + apart):
            out += _clip(x, round(y + 24 + (apart / 158) ** 2 * 8, 1), paint, base)
    return out


def _towel_grips(paint: str, base: str, count: int) -> list[str]:
    """``count`` grip hangers side by side: each a hook for the oven door and a broad clip in the
    hanger's color, with a checked tea towel hung from it."""
    pitch = 344 / count
    half = pitch / 2 - 4
    out = []
    for i in range(count):
        x = 28 + pitch * (i + 0.5)
        x0, x1 = x - half, x + half
        towel = f"M{x0 + 8:.1f},116 L{x1 - 8:.1f},116 Q{x1 - 2:.1f},170 {x1:.1f},348 Q{x:.1f},358 {x0:.1f},348 Q{x0 + 2:.1f},170 {x0 + 8:.1f},116 Z"
        weft = " ".join(
            f"M{x0 + 3:.1f},{y} Q{x:.1f},{y + 8} {x1 - 3:.1f},{y}"
            for y in (196, 206, 216, 292, 302, 312)
        )
        warp = " ".join(
            f"M{x + s * half * 0.55:.1f},118 L{x + s * half * 0.66:.1f},351" for s in (-1, 1)
        )
        grip = f"M{x - 25:.1f},72 Q{x:.1f},60 {x + 25:.1f},72 L{x + 31:.1f},128 Q{x:.1f},138 {x - 31:.1f},128 Z"
        out += [
            *_cloth(towel, "#efe9dc", "cloth-light", "#8d8775"),
            _line(weft + " " + warp, 5, ' stroke-opacity=".75"', "#a8574b"),
            _dim(f"M{x + 2:.1f},130 Q{x + 12:.1f},230 {x + 5:.1f},354 L{x + 17:.1f},353 Q{x + 22:.1f},230 {x + 10:.1f},130 Z", 0.13),
            _highlight(f"M{x0 + 13:.1f},134 Q{x0 + 8:.1f},230 {x0 + 7:.1f},340", 3.4, 0.7),
            *_hook(round(x - 4, 1), 72, 42),
            f'<g class="hanger">{_path(grip, paint, 2.6)}</g>',
            f'<path d="{grip}" fill="url(#hanger-light)"/>',
            _path(f"M{x - 15:.1f},82 L{x + 15:.1f},82 L{x + 16:.1f},96 L{x - 16:.1f},96 Z", _shade(base, 0.12), LW_DETAIL),
            _line(" ".join(f"M{x - 22:.1f},{y} Q{x:.1f},{y + 6} {x + 22:.1f},{y}" for y in (108, 115, 122)), 1.6, "", _seam(base)),
        ]  # fmt: skip
    return out


def _scarf_loops(paint: str, base: str) -> list[str]:
    """A scarf hanger: twelve round loops in two rows under its shoulders, scarves drawn through
    the lower row."""
    arm = "M34,108 Q116,68 200,60 Q284,68 366,108 Q376,122 362,134 L38,134 Q24,122 34,108 Z"
    out = [
        *_hook(200, 68, 36),
        f'<g class="hanger">{_path(arm, paint, 2.4)}</g>',
        f'<path d="{arm}" fill="url(#hanger-light)"/>',
        _highlight("M50,108 Q120,76 200,68 Q280,76 350,108", 4, 0.55),
    ]
    xs = [60 + 56 * i for i in range(6)]
    scarves = ("#b5483f", "#e2c48c", "#3f6f7d", "#8a6f9c", "#d98f4e", "#5f7f56")
    for y in (152, 200):
        for x in xs:
            ring = f"{_disk(x, y, 27.5)} {_disk(x, y, 16.5, 1)}"
            out += [
                _path(ring, paint, 1.8, ' class="loop"'),
                _highlight(f"M{x - 21},{y - 6} Q{x - 16},{y - 20} {x},{y - 22.5}", 2.6, 0.65),
            ]
    for i, (x, color) in enumerate(zip(xs, scarves, strict=True)):
        foot = 344 if i % 2 else 352
        cloth = f"M{x - 15},206 Q{x},190 {x + 15},206 Q{x + 18},240 {x + 27},{foot - 14} L{x - 27},{foot - 14} Q{x - 18},240 {x - 15},206 Z"
        fringe = " ".join(f"M{x + k},{foot - 14} L{x + k},{foot}" for k in range(-24, 26, 6))
        out += [
            _line(fringe, 3, "", _shade(color, 0.15)),
            *_cloth(cloth, color, "cloth-light", _shade(color, 0.5)),
            _dim(f"M{x + 2},204 Q{x + 6},250 {x + 3},{foot - 14} L{x + 11},{foot - 14} Q{x + 12},250 {x + 5},204 Z", 0.2),
            _highlight(f"M{x - 9},210 Q{x - 14},250 {x - 16},{foot - 22}", 2.6, 0.45),
        ]  # fmt: skip
    return out


def hung(
    paint: str, fill: Fill, label: str | None, kind: str = "jeans", nested: str = "1"
) -> list[str]:
    """A pack of ``nested`` hangers, every one drawn, of the ``kind`` its title names: shoulders for
    a shirt, notched velvet for a dress, clips for jeans, trousers or shorts (which the front one
    holds), grips for tea towels or loops for scarves. The hangers are in the record's color."""
    count, base = int(nested), fill.base
    out = [
        _light("hanger-light", 0.32, 0.3),
        _light("cloth-light", 0.28, 0.24),
        _shadow(200, 354, 150),
    ]
    if kind == "scarf":
        return [*out, *_scarf_loops(paint, base)]
    if kind == "towel":
        return [*out, *_towel_grips(paint, base, count)]
    if kind in ("shirt", "velvet"):
        return [*out, *_stack(paint, base, count, kind == "velvet")]
    if kind != "shorts":  # barrel trousers are wide, and so are their hangers' clips
        return [*out, *_clip_stack(paint, base, count, 122 if kind == "trousers" else 84)]
    front = 72 + 20 * (count - 1)
    for i in range(count):
        out += _bar(paint, base, 72 + 20 * i)
    return [
        *out,
        *_shorts(front + 62),
        *_clip(130, front + 16, paint, base),
        *_clip(270, front + 16, paint, base),
    ]


# --------------------------------------------------------------------------
# Gift set
# --------------------------------------------------------------------------


def _vessel(form: str, x: float, color: str, cap: str) -> list[str]:
    """One bath, skin or hair product standing in the bag at ``x``, its foot hidden by the bag."""
    card = [
        _path(f"M{x - 24},142 L{x + 24},142 L{x + 24},184 L{x - 24},184 Z", "#fffdf8", 1.2),
        _line(f"M{x - 15},154 L{x + 15},154 M{x - 10},163 L{x + 10},163", 2.6, "", _shade(color, 0.35)),
    ]  # fmt: skip
    if form == "pump":
        body = f"M{x - 35},220 L{x - 35},118 Q{x - 35},98 {x - 14},96 L{x + 14},96 Q{x + 35},98 {x + 35},118 L{x + 35},220 Z"
        return [
            _path(f"M{x - 5},76 L{x + 5},76 L{x + 5},54 L{x - 5},54 Z", _shade(cap, 0.2), 1.4),
            _path(f"M{x - 32},40 Q{x - 32},34 {x - 24},34 L{x + 16},34 Q{x + 22},34 {x + 22},42 L{x + 22},56 L{x - 14},56 L{x - 16},48 L{x - 32},50 Z", cap, 2),
            *_shaded(_rect(x - 15, 74, 30, 23), cap, "pack-round", 2),
            *_shaded(body, color, "pack-round"),
            _highlight(f"M{x - 26},212 L{x - 26},120 Q{x - 25},108 {x - 14},106", 4.4, 0.6),
            *card,
        ]  # fmt: skip
    if form == "tube":  # a squeeze tube standing on its cap, its crimped end up
        body = f"M{x - 34},62 L{x + 34},62 L{x + 28},220 L{x - 28},220 Z"
        return [
            *_shaded(body, color, "pack-round"),
            *_shaded(_rect(x - 35, 50, 70, 16), _shade(color, 0.1), "pack-round", 2),
            _line(" ".join(f"M{x + k},52 L{x + k},64" for k in range(-30, 32, 5)), 1.1, ' stroke-opacity=".6"'),
            _highlight(f"M{x - 25},76 L{x - 21},212", 4.4, 0.6),
            *card,
        ]  # fmt: skip
    if form == "dropper":  # a serum bottle under a rubber teat
        body = f"M{x - 31},220 L{x - 31},132 Q{x - 30},112 {x - 13},110 L{x + 13},110 Q{x + 30},112 {x + 31},132 L{x + 31},220 Z"
        return [
            _path(f"M{x - 9},78 L{x - 10},52 Q{x},36 {x + 10},52 L{x + 9},78 Z", _shade(cap, 0.35), 2),
            _highlight(f"M{x - 4},72 L{x - 4},54", 2.6, 0.55),
            *_shaded(_rect(x - 15, 76, 30, 35), cap, "pack-round", 2),
            _line(" ".join(f"M{x + k},79 L{x + k},108" for k in (-9, -3, 3, 9)), 1.1, ' stroke-opacity=".5"'),
            *_shaded(body, color, "pack-round"),
            _highlight(f"M{x - 22},212 L{x - 22},134", 4.4, 0.6),
            *card,
        ]  # fmt: skip
    if form == "jar":  # a low jar, so it stands on the others' tissue
        return [
            *_shaded(f"M{x - 38},220 L{x - 38},134 L{x + 38},134 L{x + 38},220 Z", color, "pack-round"),
            *_shaded(f"M{x - 41},136 L{x - 41},106 Q{x - 41},98 {x - 33},98 L{x + 33},98 Q{x + 41},98 {x + 41},106 L{x + 41},136 Z", cap, "pack-round"),
            _line(" ".join(f"M{x + k},104 L{x + k},132" for k in range(-34, 36, 6)), 1.1, ' stroke-opacity=".45"'),
            _highlight(f"M{x - 30},106 L{x - 30},130", 4, 0.6),
            _path(f"M{x - 24},148 L{x + 24},148 L{x + 24},180 L{x - 24},180 Z", "#fffdf8", 1.2),
            _line(f"M{x - 14},158 L{x + 14},158 M{x - 9},167 L{x + 9},167", 2.4, "", _shade(color, 0.35)),
        ]  # fmt: skip
    body = f"M{x - 34},220 L{x - 34},106 Q{x - 33},88 {x - 18},86 L{x + 18},86 Q{x + 33},88 {x + 34},106 L{x + 34},220 Z"
    return [
        *_shaded(f"M{x - 21},88 L{x - 21},48 Q{x - 21},42 {x - 15},42 L{x + 15},42 Q{x + 21},42 {x + 21},48 L{x + 21},88 Z", cap, "pack-round", 2),
        _line(f"M{x - 21},60 L{x + 21},60", 1.6),
        *_shaded(body, color, "pack-round"),
        _highlight(f"M{x - 25},212 L{x - 25},110 Q{x - 24},100 {x - 16},97", 4.4, 0.6),
        *card,
    ]  # fmt: skip


#: The three products each kind of gift bag is filled with: shower gel, body lotion and hand cream;
#: cleanser, serum and moisturizer; shampoo, conditioner and a hair mask.
FILLED = {
    "bath": ("flip", "pump", "tube"),
    "skin": ("pump", "dropper", "jar"),
    "hair": ("pump", "flip", "jar"),
}


def filled(paint: str, fill: Fill, label: str | None, kind: str = "bath") -> list[str]:
    """A gift bag packed as a present: its three products (:data:`FILLED`) standing in tissue, a
    cord handle folded down over the front and ``label`` on the tag that hangs from it. The hair
    care one is a satin bag."""
    cord = _shade(fill.accent, 0.05)
    front, side = _rect(40, 196, 264, 156), "M304,196 L350,178 L350,330 L304,352 Z"
    colors = (_tint(fill.accent, 0.42), _tint(fill.base, 0.5), _tint(fill.accent, 0.7))
    vessels = [
        f'<g class="gift-item">{"".join(_vessel(form, x, color, cord))}</g>'
        for x, form, color in zip((92, 176, 260), FILLED[kind], colors, strict=True)
    ]
    tissue = "M44,204 L52,170 L74,188 L98,164 L122,190 L146,168 L172,190 L200,166 L226,188 L252,164 L276,188 L306,162 L346,180 L304,204 Z"
    sheen = []
    if kind == "hair":  # satin: broad, soft bands of light down its folds
        for x in (62, 128, 214, 272):
            sheen += [
                _lit(f"M{x},198 Q{x + 14},270 {x - 4},350 L{x + 16},350 Q{x + 30},270 {x + 14},198 Z", 0.34),
                _dim(f"M{x + 20},198 Q{x + 34},270 {x + 20},350 L{x + 32},350 Q{x + 44},270 {x + 28},198 Z", 0.12),
            ]  # fmt: skip
    return [
        _light("bag-light", 0.34, 0.24),
        _round("pack-round", 0.4, 0.34),
        _shadow(200, 352, 158),
        # the far wall and handle, the products, then the tissue they stand in
        _path("M40,196 L86,178 L350,178 L304,196 Z", _shade(fill.base, 0.42)),
        *vessels,
        _path(tissue, "#ffffff", 1.8, "", "#9aa3ad"),
        _dim("M98,164 L104,204 L122,190 Z M200,166 L206,204 L226,188 Z M306,162 L304,204 L346,180 Z M52,170 L60,204 L74,188 Z M252,164 L256,204 L276,188 Z M146,168 L150,204 L172,190 Z", 0.1),
        _path(side, paint),
        _dim(side, 0.28),
        _line("M327,188 L324,316 M324,316 L304,352 M324,316 L350,330", 1.4, ' stroke-opacity=".6"'),
        *_shaded(front, paint, "bag-light"),
        *sheen,
        _lit(_rect(41, 197, 262, 14), 0.25),
        _line("M40,212 L304,212", 1.2, ' stroke-opacity=".5"'),
        _dim(_rect(41, 326, 262, 25), 0.1),
        _line("M40,326 L304,326", 1.2, ' stroke-opacity=".45"'),
        _highlight("M48,218 L48,320", 4, 0.5),
        *[f'<circle cx="{x}" cy="205" r="6" fill="{STEEL}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>' for x in (108, 236)],
        *_rope("M108,205 C104,276 240,276 236,205", cord),
        *([_line("M172,258 L172,268", 2), *_panel(116, 266, 112, 56, label, 30, rx=10)] if label else []),
    ]  # fmt: skip


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {"coil": coil, "coord": coord, "outfit": outfit, "hung": hung, "filled": filled}
