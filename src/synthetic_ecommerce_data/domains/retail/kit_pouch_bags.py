"""The wash bags, make-up bags and waist bags sold in the ``pouch`` shape (gen#1194).

:mod:`pouch_looks` says which product is drawn with which. Each fills at least half of the product
area (``tests/test_pouches_fill_1194.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import bag_light as light
from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as parts
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_accessories import HARDWARE, _circle, _rect
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit


def _sewn(label: str | None, x: float, y: float, w: float = 116, h: float = 50) -> list[str]:
    """The label on a patch sewn to the bag, or nothing for a bag that has none."""
    if not label:
        return []
    inner = parts.box(x + 5, y + 5, x + w - 5, y + h - 5, 3)
    return [_dim(parts.box(x + 2, y + 5, x + w + 2, y + h + 5, 6), 0.25), *_panel(x, y, w, h, label, 25),
            _line(inner, 1.1, ' stroke-dasharray="4 3" stroke-opacity=".55"')]  # fmt: skip


# --------------------------------------------------------------------------
# Wash bags
# --------------------------------------------------------------------------


def waffle(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A roomy wash bag in waffle cotton: a boxed top with its zip, a carry loop at the side, and
    the cloth's grid of sunken squares."""
    front = parts.box(34, 134, 366, 354, 24)
    lid = "M62,96 L338,96 Q352,96 358,110 L366,146 L34,146 L42,110 Q48,96 62,96 Z"
    seam = _shade(fill.base, 0.42)
    cells = [parts.hatch(front, angle, 18) for angle in (0, 90)]
    edges = [parts.hatch(front, angle, 18, shift=2.4) for angle in (0, 90)]
    return [
        *parts.stage(355, 160),
        *parts.strap("M150,100 C150,38 250,38 250,100", _shade(fill.base, 0.25), 15),
        *parts.cloth(lid, _shade(fill.base, 0.12)),
        *parts.zipped("M60,118 L340,118", 318, 118),
        *parts.cloth(front, paint),
        *[_line(d, 2.2, ' stroke-opacity=".5"', seam) for d in cells],
        *[_line(d, 1.8, ' stroke-opacity=".3"', "#ffffff") for d in edges],
        _line("M48,146 L352,146", 1.4, ' stroke-dasharray="5 4" stroke-opacity=".7"'),
        _line(front, 3),
        _highlight("M46,166 L46,316", 5, 0.5),
        *_sewn(label, 142, 222),
    ]


def gym_wash(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A wipe-clean nylon wash bag that hangs in a locker: a webbing handle, a zipped top, and a
    mesh pocket with its own zip over the lower half."""
    dark = _shade(fill.base, 0.34)
    body = "M58,92 L342,92 Q364,92 366,114 L372,322 Q372,354 340,354 L60,354 Q28,354 28,322 L34,114 Q36,92 58,92 Z"
    pocket = parts.box(48, 206, 352, 340, 14)
    return [
        *parts.stage(355, 160),
        *parts.strap("M138,100 C134,40 266,40 262,100", dark, 18),
        *parts.cloth(body, paint),
        # the sheen of coated nylon, pulled into creases at the zip
        _lit("M52,150 Q120,166 176,146 Q130,186 50,178 Z", 0.2),
        _lit("M230,148 Q290,168 352,150 Q320,184 252,172 Z", 0.12),
        _dim("M36,190 Q200,206 364,190 L364,202 Q200,216 36,202 Z", 0.18),
        *parts.zipped("M46,124 L354,124", 330, 124, parts.STEEL),
        *parts.patch(pocket, dark),
        *[_line(parts.hatch(pocket, a, 9), 0.9, ' stroke-opacity=".34"', "#ffffff") for a in (45, 135)],
        _line(pocket, 2.4),
        *parts.zipped("M58,220 L342,220", 90, 220, parts.STEEL),
        *[_path(f"M{x - 14},92 L{x + 14},92 L{x + 14},112 L{x - 14},112 Z", dark, 2) for x in (138, 262)],
        _highlight("M44,136 L40,196 M46,108 Q52,100 64,100", 4, 0.5),
        *_sewn(label, 142, 254),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Make-up bags
# --------------------------------------------------------------------------


def quilted(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A quilted make-up bag: diamonds of padding between stitched channels, and a gold zip over
    its domed top."""
    body = "M44,170 Q50,86 200,82 Q350,86 356,170 L370,318 Q372,354 336,354 L64,354 Q28,354 30,318 Z"
    seam = _shade(fill.base, 0.6)
    channels = [parts.hatch(body, a, 36) for a in (52, 128)]
    puffs = [parts.hatch(body, a, 36, shift=s) for a, s in ((52, 5), (128, -5))]
    return [
        *parts.stage(355, 160),
        *parts.cloth(body, paint),
        *[_line(d, 7, ' stroke-opacity=".32"', "#000000") for d in channels],
        *[_line(d, 3.4, ' stroke-opacity=".22"', "#ffffff") for d in puffs],
        *[_line(d, 1.5, ' stroke-dasharray="5 3"', _tint(seam, 0.3)) for d in channels],
        _line(body, 3.2),
        *parts.zipped("M54,158 Q64,104 200,102 Q336,104 346,158", 318, 124),
        _highlight("M44,200 L38,310", 5, 0.4),
        *_sewn(label, 134, 224, 132, 54),
    ]


def make_up(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A plain make-up bag, gathered into the binding of a gold zip, with a tassel on its pull."""
    body = "M66,108 L334,108 Q346,150 366,222 Q388,350 330,354 L70,354 Q12,350 34,222 Q54,150 66,108 Z"
    binding = parts.box(52, 82, 348, 118, 12)
    pleats = [f"M{x},118 Q{x + lean},150 {x + 2 * lean},186 Q{x + lean + 5},150 {x + 7},118 Z"
              for x, lean in ((92, -8), (126, -5), (160, -3), (226, 3), (262, 5), (296, 8))]  # fmt: skip
    tassel = "M306,128 L322,128 L330,184 L298,184 Z"
    return [
        *parts.stage(355, 156),
        *parts.cloth(body, paint),
        *[_dim(d, 0.26) for d in pleats],
        *[_line(d.split(" Q")[0] + " Q" + d.split(" Q")[1], 1.4, ' stroke-opacity=".5"') for d in pleats],
        _lit("M48,240 Q70,170 98,150 Q84,230 92,324 Q44,318 48,240 Z", 0.24),
        _dim("M40,300 Q200,336 360,300 Q362,348 328,352 L72,352 Q38,348 40,300 Z", 0.1),
        *parts.cloth(binding, _shade(fill.base, 0.2)),
        _line("M64,100 L336,100", 11),
        _line("M64,100 L336,100", 5, light.ZIP, HARDWARE),
        *light.pull(314, 100),
        *parts.cloth(tassel, HARDWARE, 1.8),
        _line("M304,140 L300,182 M310,138 L309,182 M317,138 L318,182 M322,140 L326,182", 1.1, ' stroke-opacity=".6"'),
        _rect(303, 124, 22, 12, HARDWARE, 3, 1.6),
        *_sewn(label, 134, 232, 132, 54),
    ]  # fmt: skip


def lipstick_case(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A mini zip pouch for a lipstick and a compact: a wrist loop at its side, and a lipstick
    pressed into its front."""
    body = parts.box(32, 124, 368, 350, 44)
    press = _shade(fill.base, 0.28)
    tick = (
        "M176,226 L176,196 Q186,176 214,176 L214,226 Z",
        "M170,226 L220,226 L220,244 L170,244 Z",
        "M162,244 L228,244 L228,316 L162,316 Z",
    )
    return [
        *parts.stage(351, 156),
        *parts.strap("M318,146 C392,40 262,24 300,142", _shade(fill.base, 0.2), 12),
        *parts.cloth(body, paint),
        light.stitch(parts.box(44, 178, 356, 338, 34), press),
        *parts.zipped("M58,156 L342,156", 82, 156),
        # the pressed lipstick: each part's hollow, then the lit lower edge of the press
        *[f'<g transform="translate(2.5 3)">{_line(d, 3, chr(32) + "stroke-opacity=" + chr(34) + ".7" + chr(34), "#ffffff")}</g>' for d in tick],
        *[_path(d, _shade(fill.base, 0.1), 2, "", press) for d in tick],
        _circle(310, 146, 8, HARDWARE, 2),
        _lit("M46,210 Q52,184 84,182 L132,182 Q92,250 100,336 L78,336 Q46,332 46,300 Z", 0.24),
        *_sewn(label, 240, 292, 100, 36),
    ]  # fmt: skip


def _brush(x: float, top: float, w: float, foot: float, hair: str, handle: str) -> list[str]:
    """A make-up brush standing in its pocket: a domed head, a metal ferrule and a handle."""
    head = f"M{x - w * 0.34:.1f},{top + w * 1.5:.1f} Q{x - w * 0.62:.1f},{top + w * 0.8:.1f} {x - w * 0.54:.1f},{top + w * 0.3:.1f} Q{x - w * 0.44:.1f},{top:.1f} {x:.1f},{top:.1f} Q{x + w * 0.44:.1f},{top:.1f} {x + w * 0.54:.1f},{top + w * 0.3:.1f} Q{x + w * 0.62:.1f},{top + w * 0.8:.1f} {x + w * 0.34:.1f},{top + w * 1.5:.1f} Z"
    tips = f"M{x - w * 0.55:.1f},{top + w * 0.42:.1f} L{x - w * 0.54:.1f},{top + w * 0.3:.1f} Q{x - w * 0.44:.1f},{top:.1f} {x:.1f},{top:.1f} Q{x + w * 0.44:.1f},{top:.1f} {x + w * 0.54:.1f},{top + w * 0.3:.1f} L{x + w * 0.55:.1f},{top + w * 0.42:.1f} Q{x:.1f},{top + w * 0.62:.1f} {x - w * 0.55:.1f},{top + w * 0.42:.1f} Z"
    ferrule = parts.box(x - w * 0.34, top + w * 1.45, x + w * 0.34, top + w * 1.45 + 34, 3)
    grip = parts.box(x - w * 0.27, top + w * 1.45 + 32, x + w * 0.27, foot, 3)
    return [
        _path(grip, handle, 2), parts.over(grip, "round"),
        _path(head, hair, 2.2), _path(tips, _tint(hair, 0.4), 0, "", "none"), parts.over(head, "side"), _line(head, 2.2),
        _line(f"M{x - w * 0.2:.1f},{top + w * 1.35:.1f} Q{x - w * 0.34:.1f},{top + w * 0.7:.1f} {x - w * 0.08:.1f},{top + w * 0.3:.1f} M{x:.1f},{top + w * 1.35:.1f} L{x + w * 0.06:.1f},{top + w * 0.3:.1f} M{x + w * 0.2:.1f},{top + w * 1.35:.1f} Q{x + w * 0.34:.1f},{top + w * 0.7:.1f} {x + w * 0.18:.1f},{top + w * 0.42:.1f}", 1.1, ' stroke-opacity=".5"'),
        _path(ferrule, HARDWARE, 1.8), parts.over(ferrule, "round"),
    ]  # fmt: skip


def brush_bag(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A pouch with its brush roll open: five foundation brushes standing in stitched pockets."""
    dark = _shade(fill.base, 0.3)
    back = parts.box(38, 146, 362, 330, 24)
    front = "M30,212 L370,212 L366,322 Q364,354 330,354 L70,354 Q36,354 34,322 Z"
    out = [*parts.stage(355, 160), *parts.cloth(back, dark)]
    for x, top, w, hair in ((78, 74, 46, "#5b4034"), (138, 44, 58, "#7a5748"), (204, 58, 50, "#f1e2d3"), (266, 36, 60, "#5b4034"), (326, 82, 44, "#8d6a58")):  # fmt: skip
        out += _brush(x, top, w, 240, hair, "#2f2b30")
    pockets = " ".join(f"M{x},222 L{x},262" for x in (108, 172, 236, 298))
    return [
        *out,
        _dim("M40,203 L360,203 L360,213 L40,213 Z", 0.3),
        *parts.cloth(front, paint),
        light.stitch("M40,222 L360,222", dark),
        light.stitch(pockets, dark),
        _lit("M42,232 L92,232 Q80,292 88,344 L70,344 Q46,344 46,320 Z", 0.24),
        *parts.zipped("M44,284 L356,284", 334, 284),
        *_sewn(label, 142, 300, 116, 40),
    ]


# --------------------------------------------------------------------------
# Waist bags
# --------------------------------------------------------------------------


def belt_pouch(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A small leather bag threaded on a buckled belt: a saddle-stitched flap held by a stud."""
    dark, ink = _shade(fill.base, 0.36), _tint(fill.base, 0.45)
    belt = "M28,128 L372,128 L372,172 L28,172 Z"
    body = "M66,150 L334,150 L342,318 Q342,354 306,354 L94,354 Q58,354 58,318 Z"
    flap = "M56,96 Q58,84 72,84 L328,84 Q342,84 344,96 L350,214 Q340,268 200,284 Q60,268 50,214 Z"
    grain = "M96,300 q8,-5 15,1 M130,322 q9,4 16,-2 M262,312 q8,-6 16,0 M292,330 q7,4 13,-1 M100,120 q9,-5 17,1 M150,150 q9,5 17,-1 M236,126 q8,-5 16,1 M286,160 q8,5 15,-1 M112,196 q9,-5 17,0 M262,204 q9,5 17,-1"
    return [
        *parts.stage(355, 140),
        *parts.cloth(belt, dark),
        light.stitch("M28,135 L372,135 M28,165 L372,165", ink),
        *[_circle(x, 150, 3.4, "#1d1712", 1) for x in (34, 44)],
        *light.buckle(361, 150, 20, 56, dark),
        *parts.cloth(body, paint),
        light.stitch("M68,250 L68,318 Q70,344 96,344 L304,344 Q330,344 332,318 L332,250", ink),
        *parts.patch(flap, paint, 8),
        light.stitch("M65,98 L60,210 Q72,258 200,273 Q328,258 340,210 L335,98", ink),
        _line(grain, 1.4, ' stroke-opacity=".35"'),
        # the belt's loops, folded over it
        *[p for x in (84, 288) for p in parts.cloth(parts.box(x, 76, x + 28, 128, 5), dark, 2)],
        _highlight("M74,110 Q70,160 72,206 M124,96 L276,96", 4, 0.34),
        _circle(200, 250, 13, HARDWARE, 2.4),
        _highlight("M193,246 Q198,240 205,243", 2.4, 0.9),
        *_sewn(label, 150, 170, 100, 40),
    ]


def armband(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A phone armband: a stretch band round the arm, and the clear-fronted sleeve that holds the
    phone on it."""
    band = "M128,122 Q28,118 28,196 Q28,276 128,272 Z"
    far = "M272,122 Q372,118 372,196 Q372,276 272,272 Z"
    sleeve = parts.box(106, 30, 294, 358, 28)
    window = parts.box(124, 66, 276, 332, 14)
    ribs = " ".join(f"M{x},{y0} L{x},{y1}" for x, y0, y1 in ((44, 162, 236), (56, 148, 250), (68, 139, 258), (80, 133, 263), (92, 129, 267)))  # fmt: skip
    far_ribs = " ".join(f"M{x},{y0} L{x},{y1}" for x, y0, y1 in ((356, 162, 236), (344, 148, 250), (332, 139, 258), (320, 133, 263), (308, 129, 267)))  # fmt: skip
    grey = _tint(fill.base, 0.3)
    return [
        *parts.stage(359, 100),
        *parts.cloth(band, _tint(fill.base, 0.14)),
        *parts.cloth(far, _tint(fill.base, 0.14)),
        _line(f"{ribs} {far_ribs}", 1.6, ' stroke-opacity=".4"', "#ffffff"),
        _path(parts.box(330, 172, 366, 222, 6), grey, 2),
        _line("M338,180 L338,214 M346,180 L346,214 M354,180 L354,214", 1.8, ' stroke-opacity=".6"'),
        *parts.cloth(sleeve, paint),
        light.stitch(parts.box(114, 38, 286, 350, 22), "#b9bdc4"),
        # the phone behind the clear window: its lock screen, its clock and its player
        _path(window, "#20415f", 2.4),
        _lit("M125,68 L230,68 L125,238 Z", 0.18),
        _circle(200, 158, 38, "#e9743a", 1.6),
        _path("M188,138 L222,158 L188,178 Z", "#ffffff", 1.4),
        _line("M146,226 L254,226", 5, ' stroke-opacity=".5"', "#ffffff"),
        _line("M146,226 L204,226", 5, "", "#ffffff"),
        *[_circle(x, 266, r, "#dfe7ee", 1.2) for x, r in ((164, 9), (200, 14), (236, 9))],
        _rect(178, 76, 44, 10, "#101418", 5, 1),
        parts.over(window, "side"),
        _highlight("M136,84 L136,300", 5, 0.45),
        _line("M176,48 L224,48", 6, ' stroke-opacity=".9"', "#0d0f12"),
        _line("M120,342 L280,342", 5, "", "#dfe5ea"),
        *_sewn(label, 150, 290, 100, 36),
    ]


def running_pack(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A running pack: a slim zipped pocket between two bottles in their holsters, on an elastic
    belt with a clip, and a reflective strip."""
    dark, soft = _tint(fill.base, 0.1), _tint(fill.base, 0.24)
    body = "M112,142 Q200,126 288,142 Q312,150 312,182 L308,312 Q306,346 270,350 Q200,358 130,350 Q94,346 92,312 L88,182 Q88,150 112,142 Z"
    out = [*parts.stage(355, 150), *parts.strap("M52,206 C10,60 390,60 348,206", soft, 26), *parts.clip(200, 97, 74, 46)]
    for x in (62, 338):
        flask = parts.box(x - 30, 150, x + 30, 330, 16)
        holster = f"M{x - 34},232 L{x + 34},232 L{x + 31},334 Q{x + 28},352 {x + 14},352 L{x - 14},352 Q{x - 28},352 {x - 31},334 Z"
        out += [
            _path(parts.box(x - 12, 112, x + 12, 136, 6), "#e8622c", 2),
            _path(parts.box(x - 22, 130, x + 22, 156, 6), "#e8622c", 2), parts.over(parts.box(x - 22, 130, x + 22, 156, 6), "round"),
            _path(flask, "#cfe4ee", 2.2), parts.over(flask, "round"),
            _line(f"M{x - 12},180 L{x + 12},180 M{x - 12},196 L{x + 6},196 M{x - 12},212 L{x + 12},212", 2, ' stroke-opacity=".5"'),
            *parts.cloth(holster, dark),
            light.stitch(f"M{x - 30},242 L{x + 30},242", "#c6cad0"),
        ]  # fmt: skip
    return [
        *out,
        *parts.cloth(body, paint),
        *parts.zipped("M104,180 Q200,164 296,180", 274, 177, parts.STEEL),
        _lit("M98,196 Q140,186 170,186 Q132,250 140,346 Q106,346 100,312 Z", 0.16),
        # the reflective strip, and a second pocket's seam under it
        _path("M92,262 Q200,276 309,262 L308,288 Q200,302 93,288 Z", "#dfe5ea", 2),
        parts.over("M92,262 Q200,276 309,262 L308,288 Q200,302 93,288 Z", "side"),
        light.stitch("M98,322 Q200,336 302,322", "#c6cad0"),
        *_sewn(label, 150, 204, 100, 40),
    ]


def festival(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A zipped half-moon waist bag on a webbing belt: a second zipped pocket on its front and a
    beaded pull."""
    dark, ink = _shade(fill.base, 0.32), _shade(fill.base, 0.5)
    body = "M34,150 Q200,118 366,150 Q386,214 350,280 Q306,354 200,354 Q94,354 50,280 Q14,214 34,150 Z"
    pocket = "M82,214 Q200,192 318,214 Q316,268 284,300 Q250,330 200,330 Q150,330 116,300 Q84,268 82,214 Z"
    beads = [("#f2c230", 194), ("#e85a7a", 206), ("#5bb7d8", 218), ("#f2c230", 230)]
    return [
        *parts.stage(355, 130),
        *parts.strap("M48,170 C6,22 394,22 352,170", dark, 26),
        *parts.clip(200, 62, 78, 48),
        *parts.cloth(body, paint),
        *[_path(d, dark, 2.2) for d in ("M34,150 L74,144 L70,160 L31,166 Z", "M366,150 L326,144 L330,160 L369,166 Z")],
        *parts.zipped("M52,170 Q200,144 348,170", 66, 167),
        *parts.patch(pocket, _tint(fill.base, 0.1)),
        *parts.zipped("M96,230 Q200,212 304,230", 282, 228),
        light.stitch("M100,250 Q108,284 130,302 Q160,322 200,322 Q240,322 270,302 Q292,284 300,250", ink),
        _lit("M36,206 Q42,202 54,202 Q66,270 112,316 Q50,286 36,206 Z", 0.26),
        # the beaded pull that hangs from the main zip
        *[_circle(66, y, 6.4, c, 1.6) for c, y in beads],
        *_sewn(label, 150, 252, 100, 40),
    ]  # fmt: skip


def canvas(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A canvas waist bag: a woven rectangle with tan leather trim, a zipped top and a stud-closed
    front pocket, on a cotton webbing belt."""
    tan, ink = "#a9703f", _shade(fill.base, 0.4)
    body = parts.box(34, 126, 366, 354, 30)
    pocket = parts.box(74, 220, 326, 336, 14)
    flap = "M68,208 L332,208 L332,240 Q332,256 314,258 L86,258 Q68,256 68,240 Z"
    weave = [parts.hatch(body, a, 7) for a in (0, 90)]
    return [
        *parts.stage(355, 156),
        *parts.strap("M52,160 C16,20 384,20 348,160", _shade(fill.base, 0.14), 26),
        *light.buckle(200, 57, 66, 44, tan),
        *parts.cloth(body, paint),
        *[_line(d, 1.1, ' stroke-opacity=".32"', ink) for d in weave],
        *parts.cloth("M34,156 Q34,126 64,126 L84,126 Q82,166 34,178 Z", tan, 2.2),
        *parts.cloth("M366,156 Q366,126 336,126 L316,126 Q318,166 366,178 Z", tan, 2.2),
        *parts.zipped("M92,158 L308,158", 286, 158),
        *parts.patch(pocket, paint),
        *[_line(parts.hatch(pocket, a, 7), 1.0, ' stroke-opacity=".28"', ink) for a in (0, 90)],
        light.stitch(parts.box(82, 228, 318, 328, 10), ink),
        *parts.patch(flap, tan),
        light.stitch("M76,214 L76,238 Q78,249 88,250 L312,250 Q322,249 324,238 L324,214", _tint(tan, 0.6)),
        _circle(200, 238, 10, HARDWARE, 2.2),
        _highlight("M195,235 Q199,231 204,233", 2, 0.9),
        _highlight("M44,196 L44,312", 5, 0.55),
        *_sewn(label, 150, 276, 100, 40),
    ]  # fmt: skip


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {
    "waffle": waffle,
    "gym wash": gym_wash,
    "quilted_bag": quilted,
    "make-up": make_up,
    "lipstick case": lipstick_case,
    "brush bag": brush_bag,
    "belt pouch": belt_pouch,
    "armband": armband,
    "running pack": running_pack,
    "festival": festival,
    "canvas waist": canvas,
}
