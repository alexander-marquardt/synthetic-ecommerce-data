"""Phone mounts, seat covers, steering wheel covers and sun shades, drawn textured (#1206).

:mod:`car_goods_looks` says which product gets which look, and what its drawing shows of the record.

=============  ===========================================  ======================================
look           draws                                        params
=============  ===========================================  ======================================
phone cradle   a phone held crosswise by spring or motor    style (vent, suction, cup_holder,
               arms or by a magnet, on its clip, blade,     magnetic), mount_position, hold_type,
               suction cup, gooseneck or stuck pad          make
fitted seat    a front seat with its headrest, or a rear    style (bucket, bench), material
               bench, in a fitted cover
wheel wrap     a steering wheel in its cover                style (stitched, grip), material
sun reflector  an open accordion, two twist-fold rounds,    style (accordion, twist, umbrella,
               an umbrella, or a side window's mesh         side), make
=============  ===========================================  ======================================

The record's color is the mount, the cover or a shade's binding; a shade's face is its foil. The
light is :data:`kit_play_parts.LIGHT`, from the upper left.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import Fill, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_car_goods import wool
from synthetic_ecommerce_data.domains.retail.kit_play_parts import (
    LIGHT,
    box,
    clip,
    drum,
    flat,
    gloss,
    ink,
    oval,
    solid,
    wash,
    within,
)

WHITE, BLACK, STEEL, HUB, GLASS, FOIL = "#ffffff", "#000000", "#c3c9d0", "#3a3f47", "#1e2b38", "#cdd3d9"  # fmt: skip


def hole(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse drawn against the way of :func:`kit_play_parts.oval`, so that after an outline
    it is cut out of it."""
    kx, ky = rx * 0.5523, ry * 0.5523
    return (
        f"M{cx - rx:g},{cy:g} C{cx - rx:g},{cy + ky:g} {cx - kx:g},{cy + ry:g} {cx:g},{cy + ry:g} "
        f"C{cx + kx:g},{cy + ry:g} {cx + rx:g},{cy + ky:g} {cx + rx:g},{cy:g} "
        f"C{cx + rx:g},{cy - ky:g} {cx + kx:g},{cy - ry:g} {cx:g},{cy - ry:g} "
        f"C{cx - kx:g},{cy - ry:g} {cx - rx:g},{cy - ky:g} {cx - rx:g},{cy:g} Z"
    )


def dashed(d: str, width: float, color: str, dash: str = "6 4", opacity: float = 0.9) -> str:
    """A row of stitches along ``d``."""
    return ink(d, width, opacity, color).replace("/>", f' stroke-dasharray="{dash}"/>')


# --------------------------------------------------------------------------
# Phone mounts
# --------------------------------------------------------------------------

#: The phone's place: it lies crosswise, twice as long as it is high.
_PX, _PY, _PW, _PH = 34.0, 46.0, 332.0, 158.0


def _phone(charging: bool) -> list[str]:
    """A phone lying crosswise with a route on its screen, or the charging mark."""
    screen = box(_PX + 9, _PY + 9, _PW - 18, _PH - 18, 14)
    out = [
        *solid(box(_PX, _PY, _PW, _PH, 24), "#15181d", "slab", 3),
        clip("screen", screen),
        flat(screen, GLASS if charging else "#dfe8dc"),
    ]
    if charging:
        out += [
            _path(oval(200, 125, 47, 47), "none", 7, "", "#4fd08a"),
            flat("M208,88 L178,132 L198,132 L192,162 L222,118 L202,118 Z", "#7df0ae"),
        ]
    else:
        out += [
            within(
                "screen",
                flat(
                    "M40,50 L150,50 L120,120 L40,140 Z M250,130 L362,110 L362,200 L220,200 Z",
                    "#bcd6b0",
                ),
            ),
            within("screen", flat("M300,50 L362,50 L362,84 Q326,92 300,50 Z", "#a7cfe6")),
            within(
                "screen",
                ink("M40,160 L170,128 L362,96 M150,40 L210,210 M270,40 L300,210", 15, 1, WHITE),
            ),
            within("screen", ink("M116,200 L128,139 L182,126 L282,110 L270,40", 8, 1, "#2f7be0")),
            _path("M128,121 L142,151 L128,144 L114,151 Z", "#e0452f", 1.6, "", WHITE),
        ]
    return [*out, gloss(f"M{_PX + 20},{_PY + 20} L{_PX + 110},{_PY + 20}", 5, 0.45)]  # fmt: skip


def _arms(paint: str, fill: Fill, motor: bool) -> list[str]:
    """The cradle's jaws over the phone's long edges, each lined with soft rubber."""
    pad = _shade(fill.base, 0.55)
    out = []
    for x in (104, 236) if motor else (140,):
        w = 60 if motor else 120
        out += [
            flat(box(x + 5, 52, w - 10, 13, 5), pad),
            *solid(box(x, 29, w, 27, 9), paint, "slab", 2.6),
        ]
    out += [flat(box(108, 184, 184, 14, 5), pad), *solid(box(98, 194, 204, 30, 11), paint, "slab", 2.6)]  # fmt: skip
    if motor:
        out += [_path(oval(200, 209, 7, 7), "#4fd08a", 1.6)]
    else:
        out.append(ink(" ".join(f"M{x},201 l0,16" for x in range(178, 226, 8)), 2.4, 0.5, pad))
    return out


def _joint(paint: str, fill: Fill, x: float = 200, y: float = 238) -> list[str]:
    """The ball the cradle turns on, in its ribbed locking ring."""
    return [
        *solid(oval(x, y, 24, 22), HUB, "ball", 2.4),
        *solid(box(x - 36, y + 8, 72, 24, 9), _shade(fill.base, 0.25), "drum", 2.4),
        ink(" ".join(f"M{x + k},{y + 11} l0,18" for k in range(-28, 32, 8)), 2, 0.5, _shade(fill.base, 0.6)),
    ]  # fmt: skip


def _clip_base(paint: str, fill: Fill) -> list[str]:
    """A hook clip closed on one blade of an air vent."""
    blade = "M52,302 L348,302 Q356,310 348,322 L52,322 Q44,310 52,302 Z"
    return [
        *solid(blade, "#565d67", "slab", 2.4),
        *solid("M148,266 L252,266 Q262,266 262,278 L258,346 Q257,358 246,358 L154,358 Q143,358 142,346 L138,278 Q138,266 148,266 Z", paint, "drum", 2.8),
        flat(box(164, 300, 72, 24, 6), _shade(fill.base, 0.6)),
        ink("M172,307 L228,307 M172,317 L228,317", 3, 0.45, WHITE),
        *solid(oval(200, 344, 26, 9), _tint(fill.base, 0.2), "ball", 1.8),
        gloss("M154,280 L157,340", 5, 0.45),
    ]  # fmt: skip


def _blade_base(paint: str, fill: Fill) -> list[str]:
    """A flat blade for the CD slot under a block with the screw that spreads it."""
    return [
        *solid("M70,322 L330,322 L318,358 L82,358 Z", _shade(fill.base, 0.35), "slab", 2.6),
        ink("M92,334 L308,334 M96,345 L304,345", 3, 0.45, _tint(fill.base, 0.4)),
        *solid("M136,266 L264,266 Q276,266 280,280 L290,326 L110,326 L120,280 Q124,266 136,266 Z", paint, "slab", 2.8),
        *solid(oval(200, 298, 21, 19), STEEL, "ball", 2.2),
        ink("M188,298 L212,298", 4, 0.8),
    ]  # fmt: skip


def _cup_base(paint: str, fill: Fill, place: str, long_arm: bool) -> list[str]:
    """A suction cup on a jointed arm. A dashboard's stands flat under a short arm and a
    windshield's leans on the glass behind a longer one; a long arm slides out of its sleeve."""
    dark = _shade(fill.base, 0.4)
    if place != "Windshield":
        return [
            *solid("M166,262 L234,262 L244,318 L156,318 Z", paint, "drum", 2.8),
            *solid("M62,346 Q70,322 124,312 L276,312 Q330,322 338,346 Q338,360 320,361 L80,361 Q62,360 62,346 Z", _shade(fill.base, 0.2), "slab", 2.8),
            flat("M66,350 Q200,362 334,350 Q334,361 320,361 L80,361 Q66,361 66,350 Z", "#7fb6c9", 0.9),
            *solid(box(250, 296, 70, 20, 8), paint, "slab", 2.2),
            gloss("M92,332 Q120,322 180,320", 5, 0.5),
        ]  # fmt: skip
    sleeve = (
        [
            *solid("M232,222 L262,246 L170,318 L142,290 Z", STEEL, "slab", 2.4),
            ink(
                " ".join(
                    f"M{x},{y} l20,20" for x, y in ((214, 242), (202, 251), (190, 260), (178, 269))
                ),
                2.6,
                0.6,
            ),
            *solid("M176,258 L210,286 L122,346 L92,306 Z", paint, "slab", 2.8),
            *solid(oval(194, 272, 15, 15), dark, "ball", 2),
        ]
        if long_arm
        else [
            *solid("M196,258 L232,282 L120,330 L92,300 Z", paint, "slab", 2.8),
            ink("M196,275 L122,312", 7, 0.5, dark),
        ]
    )
    return [
        *sleeve,
        '<g transform="rotate(-24 96 316)">',
        *solid("M24,330 Q34,292 78,286 L122,286 Q160,292 168,330 Q160,344 96,344 Q32,344 24,330 Z", _shade(fill.base, 0.2), "slab", 2.8),
        flat("M26,331 Q96,346 166,331 Q160,345 96,345 Q32,345 26,331 Z", "#7fb6c9", 0.9),
        gloss("M46,316 Q56,300 84,297", 5, 0.5),
        "</g>",
    ]  # fmt: skip


def _cup_holder_base(paint: str, fill: Fill) -> list[str]:
    """A base that spreads in a cup holder: three rubber fins on a ribbed drum, a dial on top."""
    ribs = " ".join(f"M{x},312 L{x},350" for x in range(132, 276, 12))
    return [
        ink("M200,262 Q184,276 200,292", 24, 1),
        ink("M200,262 Q184,276 200,292", 19, 1, HUB),
        *(p for x in (92, 268) for p in solid(box(x, 306, 40, 40, 10), "#4b525c", "slab", 2.4)),
        *solid(drum(200, 304, 82, 44, 12), paint, "drum", 2.8),
        ink(ribs, 3, 0.45, _shade(fill.base, 0.5)),
        *solid(oval(200, 302, 82, 15), _tint(fill.base, 0.15), "ball", 2.6),
        *solid(oval(200, 298, 34, 8), HUB, "ball", 2),
    ]


def _magnet(paint: str, fill: Fill, place: str, charging: bool) -> list[str]:
    """A magnet's round face in front of the phone's lower edge, on a vent clip or a stuck pad."""
    face = [
        *solid(oval(200, 244, 84, 66), paint, "slab", 3),
        _path(oval(200, 240, 62, 48), _shade(fill.base, 0.5), 2),
        _path(oval(200, 240, 50, 38), "none", 7, "", STEEL),
        flat(oval(200, 240, 30, 22), _tint(fill.base, 0.25)),
        *(
            [flat("M204,222 L188,243 L198,243 L195,258 L212,237 L202,237 Z", "#7df0ae")]
            if charging
            else [ink("M188,246 L188,238 Q188,228 200,228 Q212,228 212,238 L212,246", 6, 1, "#d6402f"),
                  ink("M188,249 L188,246 M212,249 L212,246", 6, 1, WHITE)]
        ),
        gloss("M130,232 Q138,204 168,192", 6, 0.55),
    ]  # fmt: skip
    if place == "Dashboard":
        base = [
            *solid("M84,348 Q92,312 140,304 L260,304 Q308,312 316,348 Q200,366 84,348 Z", _shade(fill.base, 0.2), "slab", 2.8),
            flat("M86,346 Q200,364 314,346 L312,354 Q200,370 88,354 Z", "#c8463a"),
        ]  # fmt: skip
    else:
        base = [
            *solid("M64,318 L336,318 Q344,326 336,336 L64,336 Q56,326 64,318 Z", "#565d67", "slab", 2.4),
            *solid("M156,296 L244,296 L238,350 Q237,359 228,359 L172,359 Q163,359 162,350 Z", _shade(fill.base, 0.2), "drum", 2.6),
            flat(box(176, 318, 48, 17, 5), _shade(fill.base, 0.65)),
        ]  # fmt: skip
    lead = [ink("M250,290 Q300,300 320,360", 9, 1), ink("M250,290 Q300,300 320,360", 5, 1, "#e9ecef")]  # fmt: skip
    return [*base, *(lead if charging else []), *face]


def phone_cradle(paint: str, fill: Fill, label: str | None, style: str = "vent", mount_position: str = "",
                 hold_type: str = "", make: str = "") -> list[str]:  # fmt: skip
    """A phone in its mount. What holds the phone and what holds the mount are the record's."""
    charging = make == "Wireless Charging"
    if style == "magnetic":
        return [LIGHT, *_phone(charging), *_magnet(paint, fill, mount_position, charging)]
    if style == "suction":
        base = _cup_base(paint, fill, mount_position, make == "Long Arm")
    elif style == "cup_holder":
        base = _cup_holder_base(paint, fill)
    elif mount_position == "CD Slot":
        base = _blade_base(paint, fill)
    else:
        base = _clip_base(paint, fill)
    arms = _arms(paint, fill, hold_type == "Motorized Clamp")
    held = [*_joint(paint, fill), *_phone(charging), *arms]
    if make == "Long Arm":  # the phone stands off at the arm's far end
        held = ['<g transform="translate(32.94 2.61) scale(.91)">', *held, "</g>"]
    return [LIGHT, *base, *held]


# --------------------------------------------------------------------------
# Seat covers
# --------------------------------------------------------------------------

_REST = "M158,28 L242,28 Q264,28 266,48 L264,72 Q262,92 240,92 L160,92 Q138,92 136,72 L134,48 Q136,28 158,28 Z"
_BACK = "M128,102 Q200,88 272,102 Q298,108 304,140 L322,250 Q324,268 306,270 Q200,284 94,270 Q76,268 78,250 L96,140 Q102,108 128,102 Z"
_BASE = "M74,262 Q200,282 326,262 Q346,262 352,292 L358,328 Q358,350 334,354 Q200,368 66,354 Q42,350 42,328 L48,292 Q54,262 74,262 Z"
#: The middle panels between the bolsters of the back and of the seat.
_BACK_IN = "M146,112 Q200,102 254,112 L268,258 Q200,268 132,258 Z"
_BASE_IN = "M124,280 Q200,290 276,280 L288,334 Q200,346 112,334 Z"


def _dots(x0: int, y0: int, x1: int, y1: int, step: int, r: float) -> str:
    return " ".join(
        oval(x + (step / 2 if j % 2 else 0), y, r, r)
        for j, y in enumerate(range(y0, y1, step))
        for x in range(x0, x1, step)
    )


def _diamonds(x0: int, y0: int, x1: int, y1: int, step: int) -> str:
    tall = y1 - y0
    return " ".join(
        f"M{x},{y0} L{x + lean},{y1}"
        for x in range(x0 - tall, x1 + tall, step)
        for lean in (tall, -tall)
    )


def _fabric(cid: str, material: str, color: str, area: tuple[int, int, int, int]) -> list[str]:
    """What the cover's face shows of its ``material`` over ``area``, cut to the clip ``cid``."""
    x0, y0, x1, y1 = area
    dark, lit = _shade(color, 0.45), _tint(color, 0.45)
    if material == "Faux Leather":
        pleats = " ".join(f"M{x0},{y} Q200,{y - 9} {x1},{y}" for y in range(y0 + 8, y1, 23))
        sheen = " ".join(f"M{x0},{y + 6} Q200,{y - 3} {x1},{y + 6}" for y in range(y0 + 8, y1, 23))
        return [within(cid, ink(pleats, 3.4, 0.75, dark)), within(cid, ink(sheen, 5, 0.5, lit))]
    if material == "Polyester Mesh":
        return [
            within(cid, flat(_dots(x0, y0, x1, y1, 11, 3.1), _shade(color, 0.6), 0.75)),
            within(cid, ink(" ".join(f"M{x},{y0} L{x},{y1}" for x in range(x0, x1, 44)), 2, 0.4, lit)),
        ]  # fmt: skip
    if material == "Canvas":
        across = " ".join(f"M{x0},{y} L{x1},{y}" for y in range(y0, y1, 6))
        down = " ".join(f"M{x},{y0} L{x},{y1}" for x in range(x0, x1, 6))
        return [within(cid, ink(across, 1.5, 0.5, dark)), within(cid, ink(down, 1.3, 0.45, lit))]
    if material == "Quilted Polyester":
        quilt = _diamonds(x0, y0, x1, y1, 36)
        return [within(cid, ink(quilt, 5, 0.3, lit)), within(cid, dashed(quilt, 2.2, dark, "5 4"))]
    if material == "Faux Sheepskin":
        points = [
            (x + (8.0 if j % 2 else 0.0), float(y))
            for j, y in enumerate(range(y0, y1, 13))
            for x in range(x0, x1, 17)
        ]
        return [within(cid, part) for part in wool(points, color)]  # fmt: skip
    if material == "Neoprene":
        return [within(cid, flat(_dots(x0, y0, x1, y1, 9, 1.1), dark, 0.55)),
                within(cid, ink(f"M200,{y0} L200,{y1}", 3, 0.4, dark))]  # fmt: skip
    ribs = " ".join(f"M{x},{y0} L{x},{y1}" for x in range(x0, x1, 16))
    return [within(cid, ink(ribs, 2, 0.45, dark))]


def _bucket(paint: str, fill: Fill, material: str) -> list[str]:
    """A front seat in its cover: headrest, bolstered back and seat, each panel piped and sewn."""
    pipe = _shade(fill.base, 0.5)
    thread = _tint(fill.base, 0.65)
    light = "slab" if material in ("Faux Leather", "Neoprene") else "matte"
    whole = material == "Faux Sheepskin"
    inner = _shade(fill.base, 0.18)
    out = [
        ink("M178,84 L178,110 M222,84 L222,110", 9, 1),
        ink("M178,84 L178,110 M222,84 L222,110", 5, 1, STEEL),
        clip("rest", _REST), clip("back", _BACK if whole else _BACK_IN), clip("base", _BASE if whole else _BASE_IN),
        _path(_BACK, paint, 3),
        *([] if whole else [flat(_BACK_IN, inner)]),
        *_fabric("back", material, fill.base, (76, 96, 326, 278)),
        wash(_BACK, light),
        _path(_REST, paint, 3),
        *(_fabric("rest", material, fill.base, (130, 30, 272, 94)) if whole else []),
        wash(_REST, light),
        _path(_BASE, paint, 3),
        *([] if whole else [flat(_BASE_IN, inner)]),
        *_fabric("base", material, fill.base, (42, 268, 360, 362)),
        wash(_BASE, light),
    ]  # fmt: skip
    if not whole:
        out += [
            ink(f"{_BACK_IN} {_BASE_IN}", 4, 1, pipe),
            dashed("M138,114 L123,258 M262,114 L277,258 M116,282 L103,336 M284,282 L297,336", 2.2, thread),
            dashed("M148,82 Q200,88 252,82", 2, thread),
            ink("M44,336 Q200,356 356,336", 3, 0.55, pipe),
        ]  # fmt: skip
    out += [
        flat(box(84, 196, 14, 24, 2), "#e9e3d2"),
        gloss("M150,42 Q170,36 200,36 M114,128 Q118,116 134,112 M64,290 Q70,278 86,276", 6, 0.45),
    ]
    return out


_BENCH_BACK = "M44,84 Q200,72 356,84 Q374,88 374,110 L376,226 Q376,240 360,242 Q200,252 40,242 Q24,240 24,226 L26,110 Q26,88 44,84 Z"
_BENCH_BASE = "M38,234 Q200,246 362,234 Q374,236 376,256 L376,312 Q374,336 350,338 Q200,350 50,338 Q26,336 24,312 L24,256 Q26,236 38,234 Z"


def _bench(paint: str, fill: Fill, material: str) -> list[str]:
    """A rear bench in its cover: three headrests over a back and a seat. The plain cover has the
    zips that open it at 60/40; the quilted one is a pet's sheet on straps round the headrests."""
    pipe, thread = _shade(fill.base, 0.5), _tint(fill.base, 0.65)
    pet = material == "Quilted Polyester"
    rest = "#5a616b" if pet else paint
    out = [clip("back", _BENCH_BACK), clip("base", _BENCH_BASE)]
    for x in (84, 200, 316):
        out += [
            ink(f"M{x - 14},72 l0,18 M{x + 14},72 l0,18", 6, 1, STEEL),
            *solid(box(x - 42, 36, 84, 42, 15), rest, "slab", 2.8),
        ]
    for d, cid, area in (
        (_BENCH_BACK, "back", (24, 74, 378, 250)),
        (_BENCH_BASE, "base", (24, 234, 378, 348)),
    ):
        out += [_path(d, paint, 3), *_fabric(cid, material, fill.base, area), wash(d, "slab" if cid == "base" else "matte")]  # fmt: skip
    out.append(ink("M30,240 Q200,252 370,240", 5, 0.8, pipe))
    if pet:
        for x in (84, 316):
            out += [
                ink(f"M{x - 20},118 L{x - 20},34 L{x + 20},34 L{x + 20},118", 8, 1, "#23272d"),
                *solid(box(x - 30, 92, 20, 26, 4), HUB, "slab", 2),
                *solid(box(x + 10, 92, 20, 26, 4), HUB, "slab", 2),
            ]
        pads = (
            oval(200, 176, 21, 17)
            + " "
            + " ".join(
                oval(200 + dx, y, 8, 10) for dx, y in ((-27, 158), (-10, 144), (10, 144), (27, 158))
            )
        )
        out += [
            _path(oval(200, 164, 44, 42), _tint(fill.base, 0.7), 2.4),
            flat(pads, _shade(fill.base, 0.35)),
        ]
    else:
        seams = "M142,80 L140,240 M258,80 L260,240 M140,246 L138,338 M260,246 L262,338"
        out += [
            ink(seams, 4, 0.9, pipe),
            dashed("M136,82 L134,338 M264,82 L266,338", 2, thread),
            ink("M252,90 L254,236", 5, 1, STEEL),
            dashed("M252,90 L254,236", 5, "#59606a", "2 3"),
            *solid(box(246, 128, 13, 22, 4), STEEL, "slab", 1.6),
            *(flat(box(x, 226, 30, 12, 5), pipe) for x in (68, 185, 302)),
        ]
    return [*out, gloss("M44,104 Q100,94 130,94 M42,262 Q80,258 124,260", 6, 0.4)]  # fmt: skip


def fitted_seat(paint: str, fill: Fill, label: str | None, style: str = "bucket", material: str = "") -> list[str]:  # fmt: skip
    """A car seat in its cover: a front ``bucket`` or a rear ``bench``, in the record's material."""
    return [LIGHT, *(_bench if style == "bench" else _bucket)(paint, fill, material)]


# --------------------------------------------------------------------------
# Steering wheel covers
# --------------------------------------------------------------------------

_CX, _CY, _RIM, _BORE = 200.0, 195.0, 166.0, 121.0


def _spot(r: float, turn: float) -> tuple[float, float]:
    return _CX + r * math.cos(turn), _CY + r * math.sin(turn)


def _spokes(r0: float, r1: float, turns: list[float]) -> str:
    """A short line across the rim from ``r0`` to ``r1`` at each of ``turns``."""
    out = []
    for a in turns:
        (x0, y0), (x1, y1) = _spot(r0, a), _spot(r1, a)
        out.append(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}")
    return " ".join(out)


def _wheel() -> list[str]:
    """The bare wheel a cover is fitted to: three spokes, their buttons and the airbag's pad."""
    spokes = (
        "M70,164 L330,164 L334,226 L262,232 L236,262 L240,324 L160,324 L164,262 L138,232 L66,226 Z"
    )
    pad = "M142,146 Q200,132 258,146 Q274,152 272,176 L262,228 Q252,258 200,260 Q148,258 138,228 L128,176 Q126,152 142,146 Z"
    return [
        *solid(spokes, "#4a5059", "slab", 2.6),
        *(p for x in (88, 276) for p in solid(box(x, 180, 36, 30, 8), "#2c3037", "slab", 1.8)),
        ink("M98,195 l16,0 M106,187 l0,16 M286,195 l16,0", 2.6, 0.8, "#dfe3e8"),
        *solid(pad, HUB, "matte", 2.6),
        _path(oval(200, 196, 24, 17), "none", 4, "", STEEL),
        ink("M152,240 Q200,254 248,240", 2, 0.5, "#8b9199"),
    ]


def wheel_wrap(paint: str, fill: Fill, label: str | None, style: str = "stitched", material: str = "") -> list[str]:  # fmt: skip
    """A steering wheel in its cover: laced leather or suede, or silicone or rubber with molded
    ``grip`` ridges at ten and two."""
    ring = oval(_CX, _CY, _RIM, _RIM) + " " + hole(_CX, _CY, _BORE, _BORE)
    mid = (_RIM + _BORE) / 2
    dark, lit, thread = _shade(fill.base, 0.45), _tint(fill.base, 0.5), _tint(fill.base, 0.7)
    turns = [math.pi * k / 36 for k in range(72)]
    grain: list[str]
    if material == "Microfiber Suede":
        nap = [_spot(_BORE + 5 + k * 0.618 % 1 * 36, k * 0.0377) for k in range(500)]
        grain = [
            ink(" ".join(f"M{x:.0f},{y:.0f} l4,-3" for x, y in nap[::2]), 1.6, 0.45, dark),
            ink(" ".join(f"M{x:.0f},{y:.0f} l4,-3" for x, y in nap[1::2]), 1.6, 0.5, lit),
        ]
    elif style == "grip":
        bumps = [oval(*_spot(r, a), 3.6, 3.6) for a in turns for r in (mid - 11, mid, mid + 11)]
        ridged = [math.radians(a) for side in (-150, -30) for a in range(side - 20, side + 21, 8)]
        knobs = " ".join(oval(*_spot(mid, a), 7.5, 7.5) for a in ridged)
        across = _spokes(_BORE + 3, _RIM - 3, ridged)
        grain = [
            flat(" ".join(bumps), dark if material != "Rubber" else _shade(fill.base, 0.6), 0.5),
            ink(across, 13, 1, dark),
            ink(across, 7, 1, _tint(fill.base, 0.16)),
            *([flat(knobs, _shade(fill.base, 0.55))] if material == "Rubber" else []),
        ]
    else:
        pores = [_spot(_BORE + 5 + k * 0.618 % 1 * 36, k * 0.0377) for k in range(500)]
        grain = [flat(" ".join(oval(round(x), round(y), 1.3, 1.1) for x, y in pores), dark, 0.5)]
    out = [LIGHT, *_wheel(), _path(ring, paint, 3), *grain]
    if style != "grip":
        seam = oval(_CX, _CY, _BORE + 13, _BORE + 13)
        laces = []
        for a in turns:
            (x0, y0), (x1, y1) = _spot(_BORE + 8, a - 0.018), _spot(_BORE + 18, a + 0.018)
            laces.append(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}")
        panels = _spokes(_BORE, _RIM, [math.radians(a) for a in (-140, -40, 40, 140)])
        out += [
            ink(seam, 2.6, 0.9, dark),
            ink(" ".join(laces), 3, 1, thread),
            ink(panels, 4, 0.9, dark),
            dashed(_spokes(_BORE + 22, _RIM - 2, [math.radians(a) for a in (-144, -36, 36, 144)]), 2.2, thread, "5 4"),
        ]  # fmt: skip
    return [
        *out,
        wash(ring, "slab"),
        ink(oval(_CX, _CY, _BORE + 2, _BORE + 2), 5, 0.28, BLACK),
        ink(oval(_CX, _CY, _RIM - 3, _RIM - 3), 5, 0.2, BLACK),
        gloss(
            "M{:.0f},{:.0f} A{r:g},{r:g} 0 0 1 {:.0f},{:.0f}".format(
                *_spot(mid + 8, math.radians(-165)), *_spot(mid + 8, math.radians(-62)), r=mid + 8
            ),
            11 if material != "Microfiber Suede" else 7,
            0.42 if material != "Microfiber Suede" else 0.22,
        ),
    ]


# --------------------------------------------------------------------------
# Sun shades
# --------------------------------------------------------------------------


def _accordion(paint: str, fill: Fill, bubble: bool) -> list[str]:
    """An open windshield shade: foil in standing pleats, or in rows of sealed air bubbles, its
    edges bound in the record's color, a notch for the mirror and two elastic straps."""
    n, x0, x1, top, foot = 12, 28.0, 372.0, 88.0, 306.0
    step = (x1 - x0) / n
    zigzag = [(x0 + step * k, 9 if k % 2 else -3) for k in range(n + 1)]
    notch = [(176.0, 114.0), (184.0, 123.0), (216.0, 123.0), (224.0, 114.0)]
    edge_top = [(x, top + dy) for x, dy in zigzag]
    edge_foot = [(x, foot + dy) for x, dy in zigzag]
    edge_top[n // 2 : n // 2 + 1] = notch  # the pleat that stands behind the mirror
    whole = "M" + " L".join(f"{x:.1f},{y:g}" for x, y in [*edge_top, *reversed(edge_foot)]) + " Z"
    out = [clip("foil", whole), _path(whole, FOIL, 3)]
    for k in range(n):
        (ax, ay), (bx, by) = zigzag[k], zigzag[k + 1]
        d = f"M{ax:.1f},{top + ay:g} L{bx:.1f},{top + by:g} L{bx:.1f},{foot + by:g} L{ax:.1f},{foot + ay:g} Z"
        out.append(
            within("foil", _path(d, _tint(FOIL, 0.35) if k % 2 else _shade(FOIL, 0.14), 1.6))
        )
    if bubble:
        out += [
            within("foil", flat(_dots(36, 100, 372, 312, 18, 7.2), _shade(FOIL, 0.3), 0.8)),
            within("foil", flat(_dots(34, 98, 372, 310, 18, 5.2), WHITE, 0.85)),
        ]
    else:
        glints = " ".join(
            f"M{x0 + step * k + 8:.1f},{top + 16:g} L{x0 + step * k + 8:.1f},{foot - 16:g}"
            for k in range(1, n, 2)
        )
        creases = " ".join(
            f"M{x0 + step * k + 4:.1f},{y} l{step - 10:.1f},{-7 if k % 2 else 7}"
            for k in range(n)
            for y in range(112, 300, 26)
        )
        out += [within("foil", ink(creases, 1.5, 0.35, "#6f7883")), within("foil", gloss(glints, 6, 0.75))]  # fmt: skip
    line_top = "M" + " L".join(f"{x:.1f},{y:g}" for x, y in edge_top)
    line_foot = "M" + " L".join(f"{x:.1f},{y:g}" for x, y in edge_foot)
    bound = (
        f"{line_top} {line_foot} M{x0},{top - 3} L{x0},{foot - 3} M{x1},{top - 3} L{x1},{foot - 3}"
    )
    return [
        *out,
        wash(whole, "slab"),
        ink(bound, 12, 1),
        ink(bound, 8, 1, paint),
        *(p for x in (36, 340) for p in solid(box(x, 184, 24, 32, 5), paint, "slab", 2)),
    ]  # fmt: skip


def _twist(paint: str, fill: Fill) -> list[str]:
    """Two spring-wire rounds of foil, one over the other, bound in the record's color, and the
    pouch they twist down into."""
    out = []
    for k, cx in enumerate((262, 138)):
        rim = oval(cx, 182, 110, 150)
        folds = f"M{cx - 76},82 Q{cx - 10},180 {cx - 70},286 M{cx + 76},82 Q{cx + 10},180 {cx + 70},286 M{cx - 104},160 Q{cx},204 {cx + 104},160"
        out += [
            _path(rim, _shade(FOIL, 0.06 if k else 0.16), 3),
            clip(f"round{k}", rim),
            within(f"round{k}", flat(f"M{cx - 110},30 L{cx - 20},30 L{cx - 84},340 L{cx - 110},340 Z M{cx + 30},30 L{cx + 62},30 L{cx},340 L{cx - 32},340 Z", WHITE, 0.55)),
            within(f"round{k}", ink(folds, 3, 0.45, "#6f7883")),
            within(f"round{k}", ink(folds, 1.2, 0.9, WHITE)),
            wash(rim, "matte"),
            ink(oval(cx, 182, 105, 145), 13, 1),
            ink(oval(cx, 182, 105, 145), 9, 1, paint),
            dashed(oval(cx, 182, 105, 145), 1.8, _tint(fill.base, 0.65), "5 4"),
        ]  # fmt: skip
    pouch = "M150,286 Q200,278 250,286 L256,346 Q254,360 240,360 L160,360 Q146,360 144,346 Z"
    return [
        *out,
        *solid(pouch, paint, "slab", 2.8),
        ink("M152,300 Q200,292 248,300", 4, 1, _shade(fill.base, 0.5)),
        ink("M176,296 Q160,320 178,330 M180,296 Q196,314 190,332", 3, 1, "#e9e3d2"),
        gloss("M52,126 Q66,76 100,56", 6, 0.6),
    ]


_CANOPY = "M44,106 Q200,20 356,106 Q378,170 372,262 Q330,246 288,262 Q244,246 200,262 Q156,246 112,262 Q70,246 28,262 Q22,170 44,106 Z"


def _umbrella(paint: str, fill: Fill) -> list[str]:
    """An umbrella shade, open: a foil canopy on eight ribs, bound in the record's color, its shaft
    and folding handle below."""
    tips = ((44, 106), (128, 68), (272, 68), (356, 106), (372, 262), (288, 262), (200, 262), (112, 262), (28, 262))  # fmt: skip
    hub = (200, 150)
    panels = []
    for k in range(len(tips)):
        (ax, ay), (bx, by) = tips[k], tips[(k + 1) % len(tips)]
        if k % 2 == 0:
            panels.append(f"M{hub[0]},{hub[1]} L{ax},{ay} L{bx},{by} Z")
    ribs = " ".join(f"M{hub[0]},{hub[1]} L{x},{y}" for x, y in tips)
    return [
        ink("M200,240 L200,300", 13, 1),
        ink("M200,240 L200,300", 9, 1, STEEL),
        *solid(box(180, 292, 40, 68, 14), paint, "drum", 2.8),
        ink("M186,310 l28,0 M186,322 l28,0 M186,334 l28,0", 3, 0.5, _shade(fill.base, 0.6)),
        clip("canopy", _CANOPY),
        _path(_CANOPY, FOIL, 3),
        within("canopy", flat(" ".join(panels), _shade(FOIL, 0.16))),
        wash(_CANOPY, "slab"),
        ink(ribs, 5, 0.9, "#59626d"),
        gloss(
            " ".join(f"M{hub[0] - 2},{hub[1] - 3} L{x - 2},{y - 3}" for x, y in tips[:3]), 2.4, 0.8
        ),
        ink(_CANOPY, 11, 1),
        ink(_CANOPY, 7.5, 1, paint),
        *(_path(oval(x, y, 6, 6), STEEL, 1.8) for x, y in tips if y > 100),
        *solid(oval(200, 150, 17, 15), paint, "ball", 2.4),
    ]


def _side(paint: str, fill: Fill) -> list[str]:
    """One side window's shade: dark mesh on a spring wire bound in the record's color, the glass
    it clings to showing through."""
    pane = "M98,60 L284,60 Q316,60 320,92 L328,306 Q328,338 298,338 L102,338 Q72,338 72,308 L74,88 Q76,60 98,60 Z"
    fine = " ".join(
        [f"M40,{y} L360,{y}" for y in range(40, 356, 9)]
        + [f"M{x},30 L{x},360" for x in range(48, 356, 9)]
    )
    return [
        clip("pane", pane),
        _path(pane, "#4a525c", 3),
        within("pane", flat("M50,300 L230,30 L300,30 L50,400 Z M50,200 L170,30 L196,30 L50,240 Z", "#a9c4d6", 0.4)),
        within("pane", ink(fine, 2, 0.75, "#1f242b")),
        wash(pane, "slab"),
        ink(pane, 17, 1),
        ink(pane, 12, 1, paint),
        dashed(pane, 2, _tint(fill.base, 0.65), "6 4"),
        *solid(box(174, 323, 52, 22, 6), paint, "slab", 2.2),
        gloss("M100,82 L160,82", 5, 0.55),
    ]  # fmt: skip


def sun_reflector(paint: str, fill: Fill, label: str | None, style: str = "accordion", make: str = "") -> list[str]:  # fmt: skip
    """A shade for a windshield, or for a side window, as its record folds it."""
    others = {"twist": _twist, "umbrella": _umbrella, "side": _side}
    if style in others:
        return [LIGHT, *others[style](paint, fill)]
    return [LIGHT, *_accordion(paint, fill, make == "Reflective Bubble")]


DRAWINGS: dict[str, Callable[..., list[str]]] = {
    "phone cradle": phone_cradle,
    "fitted seat": fitted_seat,
    "wheel wrap": wheel_wrap,
    "sun reflector": sun_reflector,
}
