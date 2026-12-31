"""The travel cases sold in the ``pouch`` shape (gen#1194): bra cases, a card holder, a laptop
sleeve, a gift card case, a nightwear case, a memory card wallet, a cosmetic case, a passport pouch
and an organizer.

:mod:`pouch_looks` says which product is drawn with which. Each fills at least half of the product
area (``tests/test_pouches_fill_1194.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import bag_light as light
from synthetic_ecommerce_data.domains.retail import kit_pouch_parts as parts
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_accessories import HARDWARE, _circle, _rect
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

#: Thread that shows on a pale case and on a dark one.
THREAD = "#8f969e"


def _tag(label: str | None, x: float, y: float) -> list[str]:
    return parts.named(x, y, 96, 34, label, 20)


def bra_case(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A molded case that keeps a bra in shape: two domed cups in its shell, a zip round its rim
    and a carry loop."""
    shell = "M96,86 Q200,112 304,86 Q372,92 372,196 Q372,330 268,346 Q222,350 200,318 Q178,350 132,346 Q28,330 28,196 Q28,92 96,86 Z"
    cup = "M58,206 Q62,124 122,124 Q184,130 186,206 Q182,296 122,304 Q62,298 58,206 Z"
    seam = "M62,212 Q122,176 184,212"
    return [
        *parts.stage(350, 150),
        *parts.strap("M160,100 C158,30 242,30 240,100", _shade(fill.base, 0.24), 13),
        *parts.cloth(shell, _shade(fill.base, 0.1)),
        _line("M96,98 Q200,124 304,98 Q360,104 360,196 Q360,318 268,334 Q224,338 200,300 Q176,338 132,334 Q40,318 40,196 Q40,104 96,98 Z", 7),
        _line("M96,98 Q200,124 304,98 Q360,104 360,196 Q360,318 268,334 Q224,338 200,300 Q176,338 132,334 Q40,318 40,196 Q40,104 96,98 Z", 3.4, light.ZIP, parts.STEEL),
        *light.pull(338, 126),
        *[f'<g transform="translate({x} 0)">{"".join([*parts.cloth(cup, paint, 2.6), _lit("M76,190 Q84,142 122,140 Q100,164 96,216 Q78,220 76,190 Z", 0.7), _dim("M180,216 Q172,288 122,296 Q92,294 76,272 Q140,276 180,216 Z", 0.12), light.stitch(seam, THREAD)])}</g>' for x in (0, 156)],
        *_tag(label, 152, 300),
    ]  # fmt: skip


def bra_case_flat(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A padded flat case for two bras: a stitched, quilted front with the outline of a bra on it,
    zipped round three sides."""
    body = parts.box(28, 88, 372, 354, 34)
    pad = parts.box(54, 116, 346, 328, 22)
    rim = parts.box(40, 101, 360, 341, 28)
    bra = "M96,196 Q110,164 124,190 Q150,232 200,232 Q250,232 276,190 Q290,164 304,196 Q318,268 262,276 Q222,276 200,246 Q178,276 138,276 Q82,268 96,196 Z"
    drawn = [
        *parts.stage(355, 160),
        *parts.strap("M150,96 C150,36 250,36 250,96", _shade(fill.base, 0.24), 14),
        *parts.cloth(body, _shade(fill.base, 0.1)),
        _line(rim, 9), _line(rim, 4.4, light.ZIP, parts.STEEL),
        *light.pull(338, 112),
        *parts.cloth(pad, paint, 2.4),
        *[_line(parts.hatch(pad, a, 30), 4, ' stroke-opacity=".1"', "#000000") for a in (45, 135)],
        *[_line(parts.hatch(pad, a, 30), 1.2, ' stroke-dasharray="4 3"', THREAD) for a in (45, 135)],
        *parts.cloth(bra, _tint(fill.base, 0.4), 2.4),
        _line("M112,178 Q122,146 116,122 M288,178 Q278,146 284,122", 3.4),
        light.stitch("M108,238 Q140,206 178,242 M292,238 Q260,206 222,242", THREAD),
        _highlight("M64,142 L64,300", 5, 0.8),
        *_tag(label, 152, 286),
    ]  # fmt: skip
    return parts.fit(drawn, 0.92)


def _card(x: float, y: float, w: float, h: float, color: str, stripe: str) -> list[str]:
    """A bank card or travel pass: its chip, its number and its lit face."""
    d = parts.box(x, y, x + w, y + h, 9)
    return [
        _path(d, color, 2),
        _path(f"M{x + w * 0.62:g},{y + 1:g} L{x + w * 0.8:g},{y + 1:g} L{x + w * 0.6:g},{y + h - 1:g} L{x + w * 0.42:g},{y + h - 1:g} Z", stripe, 0),
        parts.over(d, "side"),
        _rect(x + 16, y + 15, 26, 18, HARDWARE, 4, 1.2),
        _line(f"M{x + 29:g},{y + 15:g} L{x + 29:g},{y + 33:g} M{x + 16:g},{y + 24:g} L{x + 42:g},{y + 24:g}", 0.9),
    ]  # fmt: skip


def card_case(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A slim zip case for cards: a bank card and two passes fanned out of its slots, the zip along
    its foot."""
    body = parts.box(36, 150, 364, 354, 22)
    slots = ("M50,176 L350,176", "M50,214 L350,214", "M50,252 L350,252")
    cards = [
        *_card(72, 40, 256, 150, "#d9553f", "#f0a08f"),
        *_card(64, 78, 272, 150, "#2f7fb8", "#9fd0ee"),
        *_card(56, 114, 288, 150, "#efe9dc", "#c9b98f"),
    ]
    thumb = "M166,150 L234,150 Q232,182 200,182 Q168,182 166,150 Z"
    drawn = [
        *parts.stage(355, 156),
        *parts.cloth(parts.box(40, 130, 360, 340, 20), _shade(fill.base, 0.3)),
        *cards,
        _dim("M42,140 L358,140 L358,151 L42,151 Z", 0.3),
        *parts.cloth(body, paint),
        _path(thumb, "#efe9dc", 2.4),
        _dim("M166,150 L234,150 L233,160 L167,160 Z", 0.25),
        *[_line(d, 3.4) for d in slots[1:]],
        *[_highlight(d.replace("214", "218").replace("252", "256"), 1.8, 0.4) for d in slots[1:]],
        light.stitch(parts.box(46, 160, 354, 344, 16), THREAD),
        *parts.zipped("M58,302 L342,302", 318, 302),
        _highlight("M54,190 L54,284", 5, 0.4),
        *_tag(label, 152, 262),
    ]
    return parts.fit(drawn, 0.92)


def laptop_sleeve(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A padded sleeve for a notebook computer, unzipped along its top, the computer half drawn
    out of it."""
    body = "M28,150 L372,150 L372,330 Q372,354 348,354 L52,354 Q28,354 28,330 Z"
    lid = parts.box(52, 62, 348, 250, 14)
    drawn = [
        *parts.stage(355, 164),
        *parts.cloth("M28,152 Q28,132 48,132 L352,132 Q372,132 372,152 L372,190 L28,190 Z", _shade(fill.base, 0.4)),
        *parts.cloth(lid, "#c9ced4"),
        _lit("M54,66 L190,66 L112,248 L54,248 Z", 0.4),
        _circle(200, 112, 15, "#eef1f4", 1.8),
        _dim("M54,136 L346,136 L346,152 L54,152 Z", 0.3),
        *parts.cloth(body, paint),
        # the open zip along the mouth, and its two pulls run to the ends
        _line("M30,156 L370,156", 10), _line("M30,156 L370,156", 4.6, light.ZIP, parts.STEEL),
        *light.pull(48, 156), *light.pull(352, 156),
        light.stitch("M40,174 L40,328 Q40,342 54,342 L346,342 Q360,342 360,328 L360,174", THREAD),
        *[_line(f"M64,{y} L336,{y}", 5, ' stroke-opacity=".22"', "#000000") for y in (212, 246, 280, 314)],
        *[_highlight(f"M64,{y + 4} L336,{y + 4}", 2, 0.2) for y in (212, 246, 280, 314)],
        _lit("M44,178 L118,178 L76,338 L56,338 Q44,338 44,326 Z", 0.16),
        *_tag(label, 152, 246),
    ]  # fmt: skip
    return parts.fit(drawn, 0.92)


def gift_card_case(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A slim zip case with a window: the gift card and its bow show through it, and a few notes
    stand out of the slot behind."""
    body = parts.box(30, 120, 370, 354, 24)
    window = parts.box(66, 178, 334, 324, 12)
    notes = [(92, 58, "#9cc3a5", -4), (112, 48, "#c9b7d6", 3)]
    red, gold = "#c8322b", HARDWARE
    out = [*parts.stage(355, 160)]
    for x, y, color, turn in notes:
        d = parts.box(x, y, x + 204, y + 110, 4)
        out.append(f'<g transform="rotate({turn} 200 130)">{"".join([*parts.cloth(d, color, 2), _line(parts.box(x + 9, y + 9, x + 195, y + 101, 3), 1.2, chr(32) + "stroke-opacity=" + chr(34) + ".5" + chr(34)), _circle(x + 102, y + 38, 20, _tint(color, 0.5), 1.4)])}</g>')  # fmt: skip
    drawn = [
        *out,
        *parts.cloth(body, paint),
        *parts.zipped("M52,148 L348,148", 72, 148),
        light.stitch(parts.box(54, 168, 346, 336, 16), THREAD),
        # the gift card behind the window: a ribbon each way and its bow
        _path(window, red, 2.6),
        _path("M66,240 L334,240 L334,260 L66,260 Z", gold, 1.6),
        _path("M132,178 L152,178 L152,324 L132,324 Z", gold, 1.6),
        _path("M142,250 Q86,204 80,228 Q80,252 142,254 Z", gold, 2),
        _path("M142,250 Q198,204 204,228 Q204,252 142,254 Z", gold, 2),
        _path("M142,254 L116,292 L132,290 L142,262 L154,290 L168,290 Z", gold, 2),
        _circle(142, 250, 10, _tint(gold, 0.25), 2),
        _line("M224,206 L310,206 M224,220 L286,220", 4, ' stroke-opacity=".75"', "#ffffff"),
        _lit("M68,180 L150,180 L92,322 L68,322 Z", 0.24),
        _lit("M200,180 L226,180 L168,322 L142,322 Z", 0.2),
        parts.over(window, "side"),
        _highlight("M44,180 L44,320", 5, 0.4),
        *_tag(label, 226, 282),
    ]
    return parts.fit(drawn, 0.92)


def _flower(x: float, y: float, r: float, petal: str) -> list[str]:
    """One embroidered flower: satin-stitch petals round a gold knot."""
    out = []
    for i in range(6):
        a = math.radians(60 * i)
        px, py = x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62
        out += [_circle(px, py, r * 0.42, petal, 1.3),
                _line(f"M{x + math.cos(a) * r * 0.3:.1f},{y + math.sin(a) * r * 0.3:.1f} L{x + math.cos(a) * r:.1f},{y + math.sin(a) * r:.1f}", 1.4, ' stroke-opacity=".7"', "#ffffff")]  # fmt: skip
    return [*out, _circle(x, y, r * 0.26, HARDWARE, 1.3)]


def _leaf(x: float, y: float, turn: float) -> str:
    leaf = _path("M0,0 Q12,-12 28,0 Q12,12 0,0 Z", "#6f9a68", 1.3) + _line("M3,0 L25,0", 1.1, ' stroke-opacity=".6"', "#ffffff")
    return f'<g transform="translate({x} {y}) rotate({turn})">{leaf}</g>'  # fmt: skip


def nightwear_case(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A soft case that keeps nightwear under the pillow: scalloped edges, a zip along the top and
    a spray of flowers embroidered on its front."""
    cushion = "M52,86 Q200,72 348,86 Q366,92 366,112 Q376,212 366,320 Q364,342 346,344 Q200,358 54,344 Q36,342 34,320 Q24,212 34,112 Q34,92 52,86 Z"
    lace = [*[(x, 80 + abs(x - 200) * 0.05) for x in range(52, 360, 21)], *[(x, 351 - abs(x - 200) * 0.05) for x in range(52, 360, 21)],
            *[(33 - math.sin((y - 90) / 255 * math.pi) * 3, y) for y in range(104, 340, 21)], *[(367 + math.sin((y - 90) / 255 * math.pi) * 3, y) for y in range(104, 340, 21)]]  # fmt: skip
    petal = _shade(fill.base, 0.24)
    drawn = [
        *parts.stage(361, 156),
        *[_circle(x, y, 11, "#fdf8f2", 1.6) for x, y in lace],
        *parts.cloth(cushion, paint),
        *parts.zipped("M58,112 Q200,100 342,112", 318, 111),
        light.stitch("M50,138 Q44,220 52,322 Q200,338 348,322 Q356,220 350,138 Q200,126 50,138 Z", petal),
        _line("M110,268 Q160,300 206,246 Q246,196 300,204", 3, "", "#6f9a68"),
        *[_leaf(*p) for p in ((132, 282, 60), (150, 284, -70), (186, 268, 70), (222, 226, -120), (254, 205, 60), (274, 202, -60))],
        *_flower(204, 242, 36, "#ffffff"),
        *_flower(122, 258, 28, petal),
        *_flower(296, 206, 30, petal),
        *_flower(256, 278, 22, "#ffffff"),
        *_flower(158, 200, 20, "#ffffff"),
        _lit("M50,146 Q74,140 112,138 Q74,220 84,328 Q60,328 56,316 Q48,230 50,146 Z", 0.3),
        *_tag(label, 152, 296),
    ]  # fmt: skip
    return parts.fit(drawn, 0.92)


def memory_wallet(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A zip wallet lying open: eight memory cards in their slots, four on each side of the
    spine."""
    cover = parts.box(28, 62, 372, 352, 24)
    rim = parts.box(37, 71, 363, 343, 18)
    lining = _tint(fill.base, 0.2)
    colors = ("#2f6db5", "#c8322b", "#3f444b", "#e08a2e")
    out = [
        *parts.stage(353, 160),
        *parts.cloth(cover, paint),
        _line(rim, 8), _line(rim, 4, light.ZIP, parts.STEEL),
        *light.pull(300, 71),
    ]  # fmt: skip
    for x0 in (48, 206):
        out += parts.cloth(parts.box(x0, 82, x0 + 146, 332, 12), lining, 2)
    for i in range(8):
        x = (58, 128, 216, 286)[i % 4]
        y = (94, 216)[i // 4]
        card = f"M{x},{y + 6} Q{x},{y} {x + 6},{y} L{x + 42},{y} L{x + 58},{y + 16} L{x + 58},{y + 92} L{x},{y + 92} Z"
        slot = f"M{x - 4},{y + 62} L{x + 62},{y + 62} L{x + 62},{y + 106} L{x - 4},{y + 106} Z"
        out += [
            '<g class="item">',
            *parts.cloth(card, "#4a5059", 1.8),
            _path(f"M{x + 6},{y + 24} L{x + 52},{y + 24} L{x + 52},{y + 60} L{x + 6},{y + 60} Z", colors[i % 4], 1.2),
            _line(f"M{x + 10},{y + 33} L{x + 38},{y + 33} M{x + 10},{y + 42} L{x + 30},{y + 42}", 2.6, "", "#ffffff"),
            _line(f"M{x + 10},{y + 6} L{x + 10},{y + 16} M{x + 18},{y + 6} L{x + 18},{y + 16} M{x + 26},{y + 6} L{x + 26},{y + 16} M{x + 34},{y + 6} L{x + 34},{y + 16}", 3, "", HARDWARE),
            "</g>",
            _dim(f"M{x - 4},{y + 56} L{x + 62},{y + 56} L{x + 62},{y + 62} L{x - 4},{y + 62} Z", 0.3),
            *parts.cloth(slot, _tint(fill.base, 0.1), 1.8),
            light.stitch(f"M{x},{y + 68} L{x + 58},{y + 68}", THREAD),
        ]  # fmt: skip
    drawn = [
        *out,
        _dim("M196,64 L204,64 L204,350 L196,350 Z", 0.4),
        _highlight("M192,76 L192,338", 2, 0.35),
        *_tag(label, 152, 310),
    ]
    return parts.fit(drawn, 0.92)


def cosmetic_case(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A boxy cosmetic case: a padded lid with a top handle, a zip round its middle and a side that
    falls into shade."""
    front = "M30,176 L306,176 L306,354 L56,354 Q30,354 30,328 Z"
    side = "M306,176 L372,150 L372,312 Q372,326 360,332 L306,354 Z"
    lid = "M30,172 L30,140 Q30,112 58,108 L306,108 L306,172 Z"
    lid_side = "M306,108 L346,92 Q372,86 372,112 L372,146 L306,172 Z"
    top = "M40,116 Q46,108 58,106 L124,80 L346,80 Q360,80 364,92 L306,110 L58,110 Z"
    ink = _shade(fill.base, 0.4)
    return [
        *parts.stage(355, 160),
        *parts.cloth(top, _tint(fill.base, 0.24)),
        *parts.strap("M136,98 C136,28 264,28 264,98", _shade(fill.base, 0.3), 16),
        *[_circle(x, 98, 8, HARDWARE, 2) for x in (136, 264)],
        *parts.cloth(front, paint),
        _path(side, _shade(fill.base, 0.24)), parts.over(side, "fall"),
        *parts.cloth(lid, paint),
        _path(lid_side, _shade(fill.base, 0.2)),
        _line("M30,174 L306,174 L372,148", 12), _line("M30,174 L306,174 L372,148", 5.4, light.ZIP, HARDWARE),
        *light.pull(282, 174),
        light.stitch("M42,190 L42,328 Q42,342 58,342 L296,342 L296,190 M42,160 L42,140 Q44,122 60,120 L296,120 L296,160", ink),
        *[_line(parts.hatch("M42,190 L296,190 L296,342 L42,342 Z", a, 38), w, o, c) for a in (52, 128) for w, o, c in ((5, ' stroke-opacity=".12"', "#000000"), (1.3, ' stroke-dasharray="4 3" stroke-opacity=".8"', ink))],
        _lit("M44,194 L108,194 L66,338 L58,338 Q44,338 44,326 Z", 0.3),
        _highlight("M58,130 L240,130", 5, 0.5),
        *parts.cloth(parts.box(140, 236, 206, 274, 8), HARDWARE, 2),
        _highlight("M148,244 L196,244", 2.4, 0.8),
        *_tag(label, 120, 296),
    ]  # fmt: skip


def passport_pouch(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A pouch for travel papers on a neck cord: a passport and a boarding pass standing out of its
    open pocket, a zipped pocket below."""
    back = parts.box(66, 122, 334, 330, 18)
    front = "M58,208 L342,208 L338,328 Q336,356 308,356 L92,356 Q64,356 62,328 Z"
    crest = "#e4c263"
    passport = parts.box(92, 60, 236, 268, 10)
    ticket = parts.box(196, 84, 318, 268, 6)
    bars = " ".join(f"M{x},104 L{x},150" for x in (216, 221, 229, 234, 243, 248, 257, 266, 271, 280, 288, 295))
    return [
        *parts.stage(357, 140),
        *parts.strap("M74,150 C-6,24 120,24 200,30 C280,24 406,24 326,150", _shade(fill.base, 0.24), 9),
        *parts.cloth(back, _shade(fill.base, 0.3)),
        f'<g transform="rotate(5 256 260)">{"".join([*parts.cloth(ticket, "#fbfaf4", 2), _path("M196,88 Q196,84 200,84 L314,84 Q318,84 318,88 L318,98 L196,98 Z", "#e8622c", 1.4), _line(bars, 2.6), _line("M212,166 L300,166 M212,180 L270,180", 3, chr(32) + "stroke-opacity=" + chr(34) + ".6" + chr(34))])}</g>',
        # a passport with a globe for its crest, in the maroon of no one country
        *parts.cloth(passport, "#7a2536"),
        _circle(164, 138, 30, "none", 0), _line("M134,138 A30,30 0 1 0 194,138 A30,30 0 1 0 134,138 M134,138 L194,138 M164,108 L164,168 M164,108 Q140,138 164,168 M164,108 Q188,138 164,168", 2.4, "", crest),
        _line("M118,86 L210,86 M134,186 L194,186", 4, "", crest),
        _dim("M68,198 L332,198 L332,209 L68,209 Z", 0.3),
        *parts.cloth(front, paint),
        light.stitch("M68,220 L332,220", THREAD),
        *parts.zipped("M78,256 L322,256", 300, 256),
        light.stitch("M74,274 L74,326 Q76,344 94,344 L306,344 Q324,344 326,326 L326,274", THREAD),
        _lit("M70,224 L128,224 Q104,284 110,346 L94,346 Q74,344 74,326 Z", 0.2),
        *_tag(label, 152, 290),
    ]  # fmt: skip


def organizer(paint: str, fill: Fill, label: str | None) -> list[str]:
    """An organizer that stands inside a bag: two grab handles, and a row of pockets outside that
    hold a pen, a phone, keys and a notebook."""
    dark, ink = _shade(fill.base, 0.36), _shade(fill.base, 0.5)
    body = "M40,132 L360,132 Q368,132 368,142 L372,326 Q372,354 344,354 L56,354 Q28,354 28,326 L32,142 Q32,132 40,132 Z"
    mouth = "M36,136 Q200,96 364,136 Q200,152 36,136 Z"
    phone, book, pen = parts.box(58, 164, 122, 290, 9), parts.box(238, 170, 340, 300, 5), parts.box(168, 158, 182, 280, 5)
    return [
        *parts.stage(355, 160),
        *parts.strap("M136,132 C136,52 264,52 264,132", dark, 13),
        _path(mouth, dark),
        *parts.cloth(body, paint),
        *parts.zipped("M46,148 L354,148", 210, 148, parts.STEEL),
        # what its pockets hold
        _path(phone, "#22272e", 2.2), _path(parts.box(64, 174, 116, 284, 5), "#4d86b8", 1.4), parts.over(phone, "side"),
        *parts.cloth(book, "#c9574a", 2.2), _line("M252,172 L252,250", 2), _line("M268,190 L324,190", 4, ' stroke-opacity=".7"', "#ffffff"),
        _path(pen, "#2f6db5", 1.8), parts.over(pen, "round"), _path(parts.box(196, 172, 206, 280, 4), "#f2c230", 1.8),
        _dim("M30,208 L370,208 L370,218 L30,218 Z", 0.28),
        *parts.cloth("M31,216 L369,216 L372,326 Q372,354 344,354 L56,354 Q28,354 28,326 Z", _tint(fill.base, 0.12)),
        _line("M142,216 L142,352 M222,216 L222,352", 2.6),
        light.stitch("M36,226 L364,226 M136,232 L136,346 M148,232 L148,346 M216,232 L216,346 M228,232 L228,346", ink),
        # the mesh of the middle pocket, and the zipped one at the right
        *[_line(parts.hatch("M150,236 L214,236 L214,344 L150,344 Z", a, 9), 1.1, ' stroke-opacity=".45"') for a in (45, 135)],
        *parts.zipped("M238,262 L352,262", 336, 262, parts.STEEL),
        _lit("M40,234 L92,234 Q76,290 82,344 L58,344 Q38,342 38,324 Z", 0.28),
        _highlight("M42,162 L40,204", 5, 0.5),
        *_tag(label, 240, 300),
    ]  # fmt: skip


#: look -> its drawing, called as a shape's own is.
DRAWINGS = {
    "bra case": bra_case,
    "bra case, flat": bra_case_flat,
    "card case": card_case,
    "laptop sleeve": laptop_sleeve,
    "gift card case": gift_card_case,
    "nightwear case": nightwear_case,
    "memory wallet": memory_wallet,
    "cosmetic case": cosmetic_case,
    "passport pouch": passport_pouch,
    "organizer": organizer,
}
