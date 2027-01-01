"""Face powder, powder highlighter and moisturizing gel socks, drawn as they are sold (gen#1192).

A pressed powder is an open hinged compact, its mirror in the lid over the powder in the record's
shade. A loose one is a clear jar with its sifter, its lid off and its puff. The gel socks that
:mod:`kit_more` draws for a Foot Cream are a pair of soft ankle socks, one turned inside out to show
the clear gel it is lined with.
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
    _mix,
    _panel,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse, _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded
from synthetic_ecommerce_data.domains.retail.kit_textured_gifts import _round

CASE = "#2f2f35"
METAL = "#c8ccd2"
GLASS = "#eef3f6"
MIRROR = "#cfdde6"
FORMS = ("pressed", "loose")


def _box(x0: float, y0: float, x1: float, y1: float, r: float, splay: float = 0.0) -> str:
    """A rectangle with round corners, its top edge ``splay`` wider each side than its foot."""
    a, b = x0 - splay, x1 + splay
    return (
        f"M{a + r:g},{y0:g} L{b - r:g},{y0:g} Q{b:g},{y0:g} {b:g},{y0 + r:g} L{x1:g},{y1 - r:g} Q{x1:g},{y1:g} {x1 - r:g},{y1:g} "
        f"L{x0 + r:g},{y1:g} Q{x0:g},{y1:g} {x0:g},{y1 - r:g} L{a:g},{y0 + r:g} Q{a:g},{y0:g} {a + r:g},{y0:g} Z"
    )


def _sparkle(x: float, y: float, r: float) -> str:
    """A four-pointed glint."""
    k = r * 0.16
    return f'<path class="shimmer" d="M{x:g},{y - r:g} L{x + k:.1f},{y - k:.1f} L{x + r:g},{y:g} L{x + k:.1f},{y + k:.1f} L{x:g},{y + r:g} L{x - k:.1f},{y + k:.1f} L{x - r:g},{y:g} L{x - k:.1f},{y - k:.1f} Z" fill="#ffffff" fill-opacity=".9"/>'


def _pressed(paint: str, fill: Fill, label: str | None, shimmer: bool) -> list[str]:
    """The compact stood open: the lid leaning back with its mirror, and the pan in the base."""
    lid, mirror = _box(70, 30, 330, 186, 30, 8), _box(84, 42, 316, 176, 20, 7)
    base, pan = _box(58, 196, 342, 350, 34, -10), _box(80, 212, 320, 330, 22, -7)
    edge = _shade(fill.base, 0.4)
    rays = []
    for degrees in range(180, 361, 12):  # from the sun's rim out to the pan's wall
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        far = min(112 / abs(c) if abs(c) > 0.01 else 999, 82 / abs(s) if abs(s) > 0.01 else 999)
        rays.append(f"M{200 + 20 * c:.1f},{304 + 14 * s:.1f} L{200 + far * c:.1f},{304 + far * s:.1f}")
    sun = " ".join(rays)
    arcs = " ".join(f"M{200 - r:g},304 A{r:g},{r * 0.72:.0f} 0 0 1 {200 + r:g},304" for r in (26, 50, 74, 98))
    out = [
        _light("compact-light", 0.34, 0.34),
        _light("compact-glass", 0.8, 0.22),
        _light("compact-powder", 0.3, 0.16),
        _shadow(200, 354, 140),
        # the hinge, behind both halves
        _path("M150,182 L250,182 L250,204 L150,204 Z", METAL, LW_DETAIL),
        _dim("M150,194 L250,194 L250,204 L150,204 Z", 0.3),
        *_shaded(lid, CASE, "compact-light"),
        _path(mirror, MIRROR, LW_DETAIL, ' class="mirror"'),
        # the powder's own color, caught at the foot of the mirror
        f'<path d="M82,150 Q200,128 318,150 L316,158 Q316,176 296,176 L104,176 Q84,176 84,158 Z" fill="{fill.base}" fill-opacity=".45"/>',
        f'<path d="{mirror}" fill="url(#compact-glass)"/>',
        _lit("M150,43 L196,43 L118,175 L98,175 Q88,172 86,160 Z", 0.5),
        _lit("M214,43 L230,43 L152,175 L136,175 Z", 0.4),
        # the base: its front edge, its face and its catch
        _path(_box(58, 210, 342, 360, 34), _shade(CASE, 0.35)),
        *_shaded(base, CASE, "compact-light"),
        _path("M178,346 L222,346 L219,358 L181,358 Z", METAL, 1.6),
        _highlight("M78,206 Q140,200 240,201", 3.5, 0.5),
        _path(_box(74, 207, 326, 335, 26, -7), METAL, 1.4),
        _path(pan, paint, 1.8),
        # the pattern pressed into the powder: each groove has a dark side and a lit one
        _line(sun, 2.2, ' stroke-opacity=".4"', edge),
        _highlight(sun, 1.8, 0.5, ' transform="translate(2 2)"'),
        _line(arcs, 2, ' stroke-opacity=".3"', edge),
        _highlight(arcs, 1.6, 0.45, ' transform="translate(1 2)"'),
        f'<path d="{pan}" fill="url(#compact-powder)"/>',
        _dim("M87,222 Q88,212 106,212 L296,212 Q312,212 313,222 L104,221 Q96,222 95,232 L88,316 Q82,318 81,308 Z", 0.24),
    ]
    if shimmer:
        out += [_sparkle(x, y, r) for x, y, r in ((126, 246, 11), (182, 232, 7), (244, 252, 10), (290, 238, 7), (150, 296, 7), (222, 312, 8), (278, 300, 11), (108, 312, 6), (204, 272, 6))]
    return [*out, *(_panel(140, 256, 120, 40, label, 22) if label else [])]


def _loose(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A clear jar of loose powder with its sifter in place, its lid leant behind it and the puff
    in front."""
    dark = _shade(fill.base, 0.45)
    jar = "M36,196 L36,316 C36,346 78,360 158,360 C238,360 280,346 280,316 L280,196 Z"
    inside = "M50,232 L50,308 C50,332 90,346 158,346 C226,346 266,332 266,308 L266,232 C250,252 206,258 158,258 C110,258 66,252 50,232 Z"
    holes = [
        (158 + rx * math.cos(a), 190 + ry * math.sin(a))
        for rx, ry, n in ((18, 6, 5), (42, 14, 10), (66, 22, 16))
        for a in (2 * math.pi * i / n for i in range(n))
    ]
    grains = ((244, 356, 3), (258, 350, 2), (236, 348, 2), (228, 358, 2.4), (206, 361, 2))
    return [
        _light("loose-lid", 0.42, 0.4),
        _round("loose-jar", 0.5, 0.3),
        _light("loose-puff", 0.5, 0.2),
        _shadow(196, 358, 166),
        # the lid: its turned side and its glossy top
        _ellipse(264, 134, 103, 100, _shade(CASE, 0.45), LW_DETAIL),
        _ellipse(254, 128, 101, 98, CASE, LW_DETAIL),
        '<ellipse cx="254" cy="128" rx="101" ry="98" fill="url(#loose-lid)"/>',
        f'<ellipse cx="254" cy="128" rx="88" ry="85" fill="none" stroke="{METAL}" stroke-width="2.4"/>',
        _highlight("M180,112 Q188,68 232,54", 8, 0.55),
        # the jar, its powder seen through the wall
        _path(jar, GLASS),
        _path(inside, paint, 1.4, "", _shade(fill.base, 0.3)),
        f'<path d="{jar}" fill="url(#loose-jar)"/>',
        _highlight("M62,250 L62,320", 7, 0.8),
        _highlight("M252,250 L252,318", 3, 0.6),
        _ellipse(158, 196, 122, 42, _tint(GLASS, 0.4), LW_DETAIL),
        _ellipse(158, 192, 108, 36, _tint(fill.base, 0.25), 1.6),
        _ellipse(158, 190, 88, 29, paint, 1.4),
        _dim("M52,190 A108,36 0 0 1 264,190 A108,30 0 0 0 52,190 Z", 0.18),
        *[f'<ellipse class="hole" cx="{x:.1f}" cy="{y:.1f}" rx="4" ry="2.5" fill="{dark}"/>' for x, y in holes],
        _lit("M82,200 Q92,216 134,220 Q104,208 98,192 Z", 0.5),
        # the puff, with powder on its face, and its ribbon
        _path("M214,312 C214,276 250,258 290,258 C334,258 370,280 370,314 C370,346 334,360 290,360 C250,360 214,346 214,312 Z", "#f7e6e1"),
        *[_line(f"M{292 + 74 * math.cos(a):.1f},{309 + 46 * math.sin(a):.1f} l{6 * math.cos(a):.1f},{5 * math.sin(a):.1f}", 1.4, ' stroke-opacity=".4"') for a in (2 * math.pi * i / 46 for i in range(46))],
        '<path d="M214,312 C214,276 250,258 290,258 C334,258 370,280 370,314 C370,346 334,360 290,360 C250,360 214,346 214,312 Z" fill="url(#loose-puff)"/>',
        f'<ellipse cx="282" cy="318" rx="46" ry="26" fill="{fill.base}" fill-opacity=".75"/>',
        _path("M222,290 Q290,262 362,292 L358,310 Q290,282 226,308 Z", "#e7b9b4", 1.8),
        _highlight("M236,294 Q290,272 340,288", 3, 0.7),
        *[f'<circle cx="{x}" cy="{y}" r="{r}" fill="{paint}" stroke="{dark}" stroke-width=".6"/>' for x, y, r in grains],
        *(_panel(78, 270, 112, 44, label, 24) if label else []),
    ]


def compact(paint: str, fill: Fill, label: str | None, form: str = "pressed", shimmer: str = "no") -> list[str]:
    """A powder in the record's shade: ``pressed`` in an open compact, with glints in it when it
    shimmers, or ``loose`` in its jar."""
    if form not in FORMS:
        raise ValueError(f"unknown compact form {form!r}; pressed or loose")
    return _pressed(paint, fill, label, shimmer == "yes") if form == "pressed" else _loose(paint, fill, label)


# --------------------------------------------------------------------------
# Moisturizing gel socks
# --------------------------------------------------------------------------

#: One low ankle sock laid on its side, its toe to the right.
_SOCK = "M30,34 Q82,26 134,34 L134,92 Q136,112 162,116 L238,124 Q292,132 292,172 Q290,212 238,212 L94,212 Q26,208 26,144 Z"
_CUFF = "M28,30 Q82,20 136,30 L136,64 Q82,56 28,64 Z"
#: What the gel lines: the sole, the heel and the toe.
_LINED = "M40,96 Q76,104 96,128 Q118,152 168,152 L232,148 Q262,148 280,162 Q280,200 238,201 L96,201 Q38,198 38,144 Z"
_GEL = "#bfe0e6"


def _gel_sock(paint: str, fill: Fill, inside_out: bool, transform: str) -> str:
    seam = _shade(fill.base, 0.45)
    knit = " ".join(f"M{x},{70 + 2 * (i % 2)} l3,5 l3,-5" for i, x in enumerate(range(36, 126, 9)))
    rows = "".join(_line(knit, 1.1, f' stroke-opacity=".3" transform="translate(0 {dy})"', seam) for dy in range(0, 40, 9))
    ribs = " ".join(f"M{x},{28 - 0.0026 * (x - 82) ** 2 * -1:.1f} L{x},{58 + 0.002 * (x - 82) ** 2:.1f}" for x in range(38, 132, 8))
    foot = " ".join(f"M{x},{126 + 9 * r} l3,5 l3,-5" for r in range(9) for x in range(150 if r < 2 else 76, 236, 9))
    out = [*_shaded(_SOCK, paint, "gel-light")]
    if inside_out:
        out += [
            _path(_LINED, _mix(fill.base, _GEL, 0.75), 1.8, ' class="gel"'),
            f'<path d="{_LINED}" fill="url(#gel-wet)"/>',
            # the molded ridges of the gel, and the wet light on it
            _line("M70,186 Q60,170 64,142 M92,190 Q82,172 84,146 M116,190 Q106,176 106,160 M262,188 Q268,174 262,160 M240,192 Q246,176 240,158", 1.5, ' stroke-opacity=".3"'),
            _highlight("M54,150 Q54,122 62,112 M130,168 Q180,172 230,164", 7, 0.9),
            _highlight("M140,186 L212,186 M58,172 L60,178", 4, 0.75),
            *[f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" fill-opacity=".75" stroke="{INK}" stroke-opacity=".3" stroke-width=".8"/>' for x, y, r in ((156, 180, 3), (196, 176, 2.4), (226, 180, 3.2), (100, 176, 2.6), (252, 176, 2.4))],
        ]
    else:
        out += [
            _line(foot, 1.1, ' stroke-opacity=".28"', seam),
            _path("M28,140 Q56,146 74,172 Q84,190 82,211 Q28,204 26,144 Z", paint, 1.5),
            _dim("M28,140 Q56,146 74,172 Q84,190 82,211 Q28,204 26,144 Z", 0.1),
            _path("M244,125 Q292,134 292,172 Q290,211 240,212 Q226,168 244,125 Z", paint, 1.5),
            _dim("M244,125 Q292,134 292,172 Q290,211 240,212 Q226,168 244,125 Z", 0.1),
        ]
    out += [
        rows,
        _dim("M134,90 Q112,106 78,102 Q112,120 142,110 Z", 0.16),
        _dim("M30,190 Q90,214 240,206 Q280,204 290,182 Q286,212 238,212 L94,212 Q46,210 30,190 Z", 0.16),
        *_shaded(_CUFF, paint, "gel-light", 2.4),
        _line(ribs, 1.5, ' stroke-opacity=".45"', seam),
        # the gel lining seen in the open mouth
        _path("M28,30 Q82,18 136,30 Q82,40 28,30 Z", _mix(fill.base, _GEL, 0.9), 1.6),
        _highlight("M48,29 Q82,24 104,26", 2.5, 0.9),
    ]
    return f'<g class="sock" transform="{transform}">{"".join(out)}</g>'


def gel_socks(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A pair of soft ankle socks lined with moisturizing gel: one right side out, and one turned
    inside out before it, its glossy gel sole showing."""
    return [
        _light("gel-light", 0.3, 0.26),
        _light("gel-wet", 0.75, 0.2),
        _shadow(200, 358, 150),
        _gel_sock(paint, fill, False, "translate(64 4)"),
        _gel_sock(paint, fill, True, "translate(4 146)"),
    ]
