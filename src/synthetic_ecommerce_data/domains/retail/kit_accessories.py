"""Bag, umbrella and jewelry shapes for the retail drawing kit (gen#207).

Each type of :mod:`accessory_rows` has its own flat drawing in the kit's house style:
outlines in the kit's ink, the record's fill (color and pattern) on the product's main
surface, so a shopper tells a crossbody bag from a bucket bag and a pendant from a choker
at thumbnail size. Jewelry is painted in the metal's fill.

==========  =============================================  ===========================
shape       draws                                          params
==========  =============================================  ===========================
handbag     shoulder, crossbody, top handle, clutch or     style, flap, strap
            bucket (drawstring); flap or open top
backpack    school, laptop or roll-top rucksack; front     use, pockets
            pockets (one ``class="pocket"`` group each)
tote_bag    two parallel handles over an open top; the     gusset, pocket
            opening deepens with the gusset
purse       coin purse, card holder or long wallet; card   type, closure, slots
            slots (one ``class="slot"`` group each)
umbrella    an open canopy or a furled one, curved or      state, handle, ribs
            straight handle (one ``class="rib"`` each)
necklace    pendant, plain chain, choker or layered        kind, layers, stone
            (one ``class="chain"`` group per chain)
bracelet    bangle, cuff, chain, beaded or charm (one      kind, charms, stone
            ``class="charm"`` group per charm)
ring        plain band, signet, stone setting, statement   kind, pieces, stone
            or a stack (one ``class="band"`` per band)
==========  =============================================  ===========================

A drawing never prints a size: a style's sizes share one image per colorway. Every param is
a string with a default, so each shape also draws bare. A count the row states (pockets,
card slots, ribs, layers, charms, stacked bands) is drawn as that many marked groups, which
``tests/test_retail_accessories_207.py`` counts.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import math
from types import ModuleType

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)

HARDWARE = "#c9a24a"
HARDWARE_DARK = "#8a6a22"
LINING = "#4a4540"
#: A gem's fill by stone name; a stone not listed is drawn in a neutral blue.
STONES = {
    "diamond": "#eaf5ff", "cubic zirconia": "#eef6ff", "clear crystal": "#eaf5ff",
    "ruby": "#c8243a", "garnet": "#8e1f33", "sapphire": "#2f4fa8", "emerald": "#2e8b57",
    "amethyst": "#8a5bb5", "topaz": "#e6a93a", "citrine": "#e8b923", "aquamarine": "#8ad8d8",
    "turquoise": "#3fb8b0", "opal": "#d9e6e8", "moonstone": "#dfe8f2", "rose quartz": "#f2b6c4",
    "pearl": "#f6f0e6", "peridot": "#a8c83f", "onyx": "#2c2c32", "lapis lazuli": "#27408b",
}  # fmt: skip
NEUTRAL_STONE = "#7aa6d8"
#: Where a cuff's band starts and ends its opening, in degrees (270 is the far side).
CUFF_GAP = (244.0, 296.0)


def _n(value: str, default: int) -> int:
    try:
        return max(0, int(str(value).split()[0]))
    except (ValueError, IndexError):
        return default


def _group(cls: str, parts: list[str]) -> str:
    return f'<g class="{cls}">' + "".join(parts) + "</g>"


def _circle(cx: float, cy: float, r: float, fill: str, width: float = LW_DETAIL) -> str:
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'


def _ell(cx: float, cy: float, rx: float, ry: float, fill: str, width: float = LW_DETAIL) -> str:
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'


def _rect(
    x: float, y: float, w: float, h: float, fill: str, r: float = 4, width: float = LW_DETAIL
) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:g}" fill="{fill}" stroke="{INK}" stroke-width="{width}"/>'


def _band(d: str, color: str, width: float) -> list[str]:
    """A flat strap or handle: an ink edge under a ``width`` stroke in ``color``."""
    return [_line(d, width + 4, stroke=INK), _line(d, width, stroke=color)]


def _stitch(d: str) -> str:
    return _line(d, 1.2, ' stroke-dasharray="4 3" stroke-opacity=".6"')


def _gem(cx: float, cy: float, r: float, stone: str) -> list[str]:
    """A cut gem in ``stone`` color: a kite with facet lines."""
    c = STONES.get(stone.lower(), NEUTRAL_STONE) if stone else NEUTRAL_STONE
    top, mid, bot = cy - r * 0.8, cy - r * 0.2, cy + r
    d = f"M{cx - r:.1f},{mid:.1f} L{cx - r * 0.55:.1f},{top:.1f} L{cx + r * 0.55:.1f},{top:.1f} L{cx + r:.1f},{mid:.1f} L{cx:.1f},{bot:.1f} Z"
    return [
        _path(d, c, 2),
        _line(
            f"M{cx - r:.1f},{mid:.1f} L{cx + r:.1f},{mid:.1f} M{cx - r * 0.55:.1f},{top:.1f} L{cx - r * 0.3:.1f},{mid:.1f} L{cx:.1f},{bot:.1f} M{cx + r * 0.55:.1f},{top:.1f} L{cx + r * 0.3:.1f},{mid:.1f}",
            1,
            ' stroke-opacity=".55"',
        ),
        _highlight(
            f"M{cx - r * 0.45:.1f},{top + 3:.1f} L{cx - r * 0.2:.1f},{mid - 2:.1f}", 2.4, 0.7
        ),
    ]


# --------------------------------------------------------------------------
# Handbag
# --------------------------------------------------------------------------


def _body(x0: float, y0: float, x1: float, y1: float, t: float, r: float) -> str:
    """A bag body: ``t`` narrower at the top, rounded at the bottom corners."""
    return (f"M{x0 + t},{y0} L{x1 - t},{y0} L{x1},{y1 - r} Q{x1},{y1} {x1 - r},{y1} "
            f"L{x0 + r},{y1} Q{x0},{y1} {x0},{y1 - r} Z")  # fmt: skip


def _lit(d: str, paint: str) -> list[str]:
    """The outline ``d`` in ``paint``, lit from the left and shaded to the right and the bottom as a
    bag is (:func:`bag_light.body`, gen#1198)."""
    from synthetic_ecommerce_data.domains.retail import bag_light  # it imports this module

    return bag_light.body(d, paint)


def _flap(d: str, paint: str) -> list[str]:
    """A flap ``d`` laid over a bag, throwing its shadow (:func:`bag_light.panel`)."""
    from synthetic_ecommerce_data.domains.retail import bag_light

    return bag_light.panel(d, paint)


def _handbag_strap(d: str, dark: str, strap: str) -> list[str]:
    if strap == "chain":
        return [_line(d, 9, stroke=INK), _line(d, 5.5, stroke=HARDWARE),
                _line(d, 5.5, ' stroke-dasharray="2 4"', HARDWARE_DARK)]  # fmt: skip
    return _band(d, dark, 11)


def _on_arch(arch: str, t: float) -> tuple[float, float]:
    """The point at ``t`` of the cubic strap ``M x,y C x,y x,y x,y``."""
    p = [
        tuple(float(v) for v in xy.split(","))
        for xy in arch.replace("M", "").replace("C", "").split()
    ]
    return tuple(
        sum(math.comb(3, k) * (1 - t) ** (3 - k) * t**k * p[k][i] for k in range(4)) for i in (0, 1)
    )  # type: ignore[return-value]


#: A handbag's body by style, close up (gen#1198): left, top, right, bottom, the inset of the top
#: corners, the radius of the bottom ones, and the strap or handle over it.
HANDBAG_BODY = {
    "shoulder": (32, 138, 368, 352, 14, 24, "M112,142 C96,22 304,22 288,142"),
    "crossbody": (40, 132, 360, 352, 4, 48, "M62,138 C48,8 352,8 338,138"),
    "top handle": (34, 132, 366, 354, 26, 18, "M136,136 C130,40 270,40 264,136"),
}


def handbag(
    paint: str,
    fill: Fill,
    label: str | None,
    style: str = "shoulder",
    flap: str = "open",
    strap: str = "leather",
) -> list[str]:
    """A handbag close up and lit (gen#1198): ``shoulder`` (short strap), ``crossbody`` (long
    strap, rounded), ``top handle`` (rigid arch, tapered), ``clutch`` (no strap, an envelope) or
    ``bucket`` (drawstring); ``flap`` is ``flap`` (with a turn-lock) or ``open`` (a zip)."""
    dark = _shade(fill.base, 0.3)
    out: list[str] = []
    s = style.lower()
    if s == "clutch":
        x0, y0, x1, y1 = 32, 112, 368, 330
        out += _lit(_body(x0, y0, x1, y1, 0, 20), paint)
        if flap == "flap":
            out += _flap(
                f"M{x0},{y0 + 10} Q{x0},{y0} {x0 + 14},{y0} L{x1 - 14},{y0} Q{x1},{y0} {x1},{y0 + 10} L{x1},{y0 + 50} L200,{y0 + 138} L{x0},{y0 + 50} Z",
                paint,
            )
            out += [_circle(200, y0 + 120, 11, HARDWARE, 1.6)]
        else:
            out += [_line(f"M{x0 + 16},{y0 + 24} L{x1 - 16},{y0 + 24}", 2.2, ' stroke-dasharray="7 3"'),
                    _rect(x1 - 72, y0 + 12, 34, 24, HARDWARE, 5, 1.6)]  # fmt: skip
        out += [_stitch(f"M{x0 + 12},{y1 - 14} L{x1 - 12},{y1 - 14}"),
                _highlight(f"M{x0 + 16},{y1 - 40} L{x0 + 16},{y0 + 60}", 4, 0.4)]  # fmt: skip
        y_label = y1 - 70
    elif s == "bucket":
        out += _handbag_strap("M120,156 C100,20 300,20 280,156", dark, strap)
        out += _lit("M44,150 Q30,276 60,346 Q200,374 340,346 Q370,276 356,150 Z", paint)
        out += [
            _path("M44,150 Q200,118 356,150 Q200,182 44,150 Z", _shade(fill.base, 0.45), LW_DETAIL),
            _path("M44,150 Q200,182 356,150 L356,166 Q200,200 44,166 Z", _tint(fill.base, 0.2), LW_DETAIL),
            _line("M200,178 L178,272 M200,178 L224,280", 3, stroke=dark),
            _circle(177, 278, 10, HARDWARE, 1.6), _circle(225, 286, 10, HARDWARE, 1.6),
            _highlight("M62,200 Q56,272 72,326", 5, 0.4),
        ]  # fmt: skip
        y_label = 300
    else:
        x0, y0, x1, y1, t, r, arch = HANDBAG_BODY.get(s, HANDBAG_BODY["shoulder"])
        if s == "top handle":
            out += [_line(arch, 16, stroke=INK), _line(arch, 11, stroke=dark)]
        else:
            out += _handbag_strap(arch, dark, strap)
        out += _lit(_body(x0, y0, x1, y1, t, r), paint)
        if flap == "flap":
            fh = 96
            out += _flap(
                f"M{x0 + t},{y0} L{x1 - t},{y0} L{x1 - t * 0.4:g},{y0 + fh} Q200,{y0 + fh + 30} {x0 + t * 0.4:g},{y0 + fh} Z",
                paint,
            )
            out += [
                _rect(178, y0 + fh + 2, 44, 28, HARDWARE, 6, 2),
                _rect(195, y0 + fh + 8, 10, 16, HARDWARE_DARK, 3, 1.4),
            ]
        else:
            out += [_line(f"M{x0 + t + 14},{y0 + 20} L{x1 - t - 14},{y0 + 20}", 2.2, ' stroke-dasharray="7 3"'),
                    _rect(x1 - t - 60, y0 + 8, 30, 22, HARDWARE, 5, 1.6)]  # fmt: skip
        if strap == "adjustable" and s != "top handle":
            bx, by = _on_arch(arch, 0.2)
            out += [
                _rect(bx - 14, by - 12, 28, 24, HARDWARE, 4, 1.8),
                _rect(bx - 7, by - 6, 14, 12, dark, 2, 1.2),
            ]
        out += [_stitch(f"M{x0 + 12},{y1 - 16} L{x1 - 12},{y1 - 16}"),
                _highlight(f"M{x0 + 18},{y1 - 40} L{x0 + 24},{y0 + 110}", 5, 0.4)]  # fmt: skip
        ends = (arch.split()[0][1:], arch.split()[-1])
        for end in ends:
            x, y = (float(v) for v in end.split(","))
            out += [
                _rect(x - 12, y - 10, 24, 22, dark, 4, 1.8),
                _circle(x, y - 10, 5, HARDWARE, 1.4),
            ]
        y_label = y1 - 60
    if label:
        out += _panel(150, y_label, 100, 28, label, 16)
    return out


# --------------------------------------------------------------------------
# Backpack
# --------------------------------------------------------------------------


def backpack(
    paint: str, fill: Fill, label: str | None, use: str = "school", pockets: str = "1"
) -> list[str]:
    """A backpack: ``school`` (domed top), ``laptop`` (squarer, padded) or ``rucksack`` (roll-top
    with buckled straps). Each of ``pockets`` front pockets is a ``class="pocket"`` group."""
    n = min(max(_n(pockets, 1), 1), 3)
    dark = _shade(fill.base, 0.3)
    u = use.lower()
    out: list[str] = [
        _path("M96,150 Q70,230 92,332 L112,332 L112,170 Z", dark, LW_DETAIL),
        _path("M304,150 Q330,230 308,332 L288,332 L288,170 Z", dark, LW_DETAIL),
        _line("M176,96 C176,56 224,56 224,96", 9, stroke=INK), _line("M176,96 C176,56 224,56 224,96", 5, stroke=dark),
    ]  # fmt: skip
    if u == "laptop":
        out += [_path("M120,82 L280,82 Q298,82 298,100 L298,338 Q298,356 280,356 L120,356 Q102,356 102,338 L102,100 Q102,82 120,82 Z", paint),
                _line("M118,112 L282,112", 2, ' stroke-dasharray="6 3"'), _rect(262, 102, 18, 14, HARDWARE, 3, 1.4),
                _highlight("M116,130 L116,300", 4, 0.3)]  # fmt: skip
    elif u == "rucksack":
        out += [_path("M114,136 L286,136 L296,338 Q296,356 278,356 L122,356 Q104,356 104,338 Z", paint),
                _rect(112, 76, 176, 66, _shade(fill.base, 0.12), 24, LW),
                _line("M148,78 Q142,108 148,140 M200,76 Q194,108 200,142 M252,78 Q246,108 252,140", 1.4, ' stroke-opacity=".5"'),
                _line("M160,138 L160,206 M240,138 L240,206", 9, stroke=INK), _line("M160,138 L160,206 M240,138 L240,206", 5, stroke=dark),
                _rect(150, 196, 20, 16, HARDWARE, 3, 1.4), _rect(230, 196, 20, 16, HARDWARE, 3, 1.4)]  # fmt: skip
    else:
        out += [_path("M112,120 Q112,82 152,82 L248,82 Q288,82 288,120 L298,336 Q298,356 278,356 L122,356 Q102,356 102,336 Z", paint),
                _line("M126,130 Q200,108 274,130", 2, ' stroke-dasharray="6 3"'), _rect(188, 100, 24, 12, HARDWARE, 3, 1.4),
                _highlight("M118,150 L114,300", 4, 0.3)]  # fmt: skip
    hs = (92, 56, 40)[n - 1]
    for i in range(n):
        y1 = 344 - i * (hs + 8)
        y0 = y1 - hs
        out.append(_group("pocket", [
            _path(f"M122,{y1} L122,{y0 + 10} Q122,{y0} 132,{y0} L268,{y0} Q278,{y0} 278,{y0 + 10} L278,{y1} Q278,{y1 + 6} 270,{y1 + 6} L130,{y1 + 6} Q122,{y1 + 6} 122,{y1} Z", _tint(fill.base, 0.12) if fill.pattern == "solid" else paint, 2),
            _line(f"M132,{y0 + 12} L268,{y0 + 12}", 1.6, ' stroke-dasharray="5 3"'), _rect(196, y0 + 6, 12, 12, HARDWARE, 3, 1.2),
        ]))  # fmt: skip
    if label:
        out += _panel(150, 366, 100, 28, label, 16)
    return out


# --------------------------------------------------------------------------
# Tote bag
# --------------------------------------------------------------------------

#: Depth of the open top by gusset, in sheet units.
GUSSET_DEPTH = {"flat": 8, "standard": 20, "wide": 34}


def tote_bag(
    paint: str, fill: Fill, label: str | None, gusset: str = "standard", pocket: str = "no"
) -> list[str]:
    """A tote close up and lit (gen#1198): two parallel handles (one behind the open top, one in
    front), the opening deepening with the ``gusset`` (flat, standard or wide); ``pocket`` adds a
    patch pocket (one ``class="pocket"`` group)."""
    g = GUSSET_DEPTH.get(gusset.lower(), 20)
    dark = _shade(fill.base, 0.3)
    top = 150
    out = [
        *_band(f"M140,{top - g + 2} C132,30 268,30 260,{top - g + 2}", _shade(fill.base, 0.45), 13),
        _path(f"M40,{top} L56,{top - g} L344,{top - g} L360,{top} Z", LINING, LW_DETAIL),
        *_lit(f"M40,{top} L360,{top} L370,338 Q371,354 354,354 L46,354 Q29,354 30,338 Z", paint),
        *_band(f"M118,{top + 12} C108,44 292,44 282,{top + 12}", dark, 13),
        _line(f"M118,{top + 26} L118,{top + 4} M282,{top + 26} L282,{top + 4}", 2, stroke=INK),
        _stitch(f"M44,{top + 28} L356,{top + 28}"),
        _highlight(f"M48,{top + 60} L42,330", 5, 0.4),
    ]  # fmt: skip
    if pocket.lower() in ("yes", "true", "1"):
        out.append(_group("pocket", [
            *_flap("M220,236 L330,236 L333,326 Q333,334 325,334 L227,334 Q218,334 218,326 Z", _tint(fill.base, 0.12) if fill.pattern == "solid" else paint),
            _stitch("M226,248 L326,248"),
        ]))  # fmt: skip
    if label:
        out += _panel(80, 290, 100, 28, label, 16)
    return out


# --------------------------------------------------------------------------
# Purse
# --------------------------------------------------------------------------

CARDS = ("#ffffff", "#e5edf6", "#f6e6d0", "#e6f1e3", "#f3e4ec", "#ece7f6")


def _slots(n: int, x0: float, x1: float, y_body: float) -> list[str]:
    """``n`` cards peeking out of the top, each a ``class="slot"`` group, one step higher each."""
    out = []
    for i in range(n):
        y = y_body - 12 * (i + 1)
        out.append(_group("slot", [_rect(x0 + 14 + 6 * (i % 2), y, x1 - x0 - 28 - 6 * (i % 2), 30, CARDS[i % len(CARDS)], 4, 1.6),
                                   _line(f"M{x0 + 26},{y + 6} L{x0 + 60},{y + 6}", 1.2, ' stroke-opacity=".4"')]))  # fmt: skip
    return out[::-1]


def purse(
    paint: str,
    fill: Fill,
    label: str | None,
    type: str = "wallet",
    closure: str = "zip",
    slots: str = "0",
) -> list[str]:  # noqa: A002
    """A small leather good close up and lit (gen#1198): a ``coin`` purse (rounded pouch), a
    ``card`` holder (cards peeking from a slim case) or a long ``wallet``; ``closure`` is ``zip``
    or ``clasp``; each of the ``slots`` cards is a ``class="slot"`` group (card and wallet only)."""
    n = min(_n(slots, 0), 6)
    out: list[str] = []
    t = type.lower()
    if t == "coin":
        out += _lit(
            "M40,190 Q40,104 200,100 Q360,104 360,190 L360,250 Q360,350 200,352 Q40,350 40,250 Z",
            paint,
        )
        if closure == "clasp":
            out += [_path("M48,170 Q200,110 352,170 L352,190 Q200,132 48,190 Z", HARDWARE, 2),
                    _highlight("M70,166 Q200,118 330,166", 2.4, 0.7),
                    _circle(178, 120, 11, HARDWARE, 1.6), _circle(222, 120, 11, HARDWARE, 1.6)]  # fmt: skip
        else:
            out += [_line("M52,180 Q200,120 348,180", 8, ' stroke-dasharray="2 2"'), _line("M52,180 Q200,120 348,180", 3, stroke="#ffffff"),
                    _rect(40, 164, 30, 26, HARDWARE, 4, 1.6), _rect(48, 188, 14, 30, HARDWARE, 4, 1.4)]  # fmt: skip
        out += [_stitch("M70,318 Q200,350 330,318"), _highlight("M62,226 Q62,292 98,326", 5, 0.4)]
        y_label = 270
    elif t == "card":
        yb = 150
        out += _slots(n, 40, 360, yb)
        out += _lit(
            f"M40,{yb + 10} Q40,{yb} 50,{yb} L350,{yb} Q360,{yb} 360,{yb + 10} L360,{yb + 190} Q360,{yb + 204} 346,{yb + 204} L54,{yb + 204} Q40,{yb + 204} 40,{yb + 190} Z",
            paint,
        )
        out += [_stitch(f"M54,{yb + 16} L346,{yb + 16}"), _stitch(f"M54,{yb + 190} L346,{yb + 190}"),
                _line(f"M40,{yb + 70} L360,{yb + 70}", 1.6, ' stroke-opacity=".5"'),
                _highlight(f"M56,{yb + 34} L56,{yb + 176}", 5, 0.4)]  # fmt: skip
        y_label = yb + 110
    else:
        yb = 128
        out += _slots(n, 34, 366, yb)
        out += _lit(
            f"M34,{yb + 12} Q34,{yb} 46,{yb} L354,{yb} Q366,{yb} 366,{yb + 12} L366,{yb + 198} Q366,{yb + 214} 350,{yb + 214} L50,{yb + 214} Q34,{yb + 214} 34,{yb + 198} Z",
            paint,
        )
        if closure == "clasp":
            out += _flap(
                f"M34,{yb + 12} Q34,{yb} 46,{yb} L354,{yb} Q366,{yb} 366,{yb + 12} L366,{yb + 76} L200,{yb + 92} L34,{yb + 76} Z",
                paint,
            )
            out += [_circle(200, yb + 84, 11, HARDWARE, 1.6)]
        else:
            out += [_stitch(f"M48,{yb + 14} L352,{yb + 14} L352,{yb + 200} L48,{yb + 200} Z"),
                    _line(f"M48,{yb + 14} L352,{yb + 14}", 6, ' stroke-dasharray="2 2"'), _line(f"M48,{yb + 14} L352,{yb + 14}", 2, stroke="#ffffff"),
                    _rect(336, yb + 2, 26, 26, HARDWARE, 4, 1.6)]  # fmt: skip
        out += [_highlight(f"M50,{yb + 50} L50,{yb + 186}", 5, 0.4)]
        y_label = yb + 130
    if label:
        out += _panel(150, y_label, 100, 28, label, 16)
    return out


# --------------------------------------------------------------------------
# Umbrella
# --------------------------------------------------------------------------

#: The canopy's hem and apex, and the lowest point of its underside, when open (gen#1198).
HEM, APEX, UNDER = 262, 44, 352


def umbrella(
    paint: str,
    fill: Fill,
    label: str | None,
    state: str = "open",
    handle: str = "curved",
    ribs: str = "8",
) -> list[str]:
    """An umbrella close up and lit (gen#1198): ``open`` (a dome with a scalloped hem, seen a
    little from below so its underside shows) or ``closed`` (furled and strapped, laid
    diagonally), on a ``curved`` or ``straight`` handle. Each of the ``ribs`` is a ``class="rib"``
    group."""
    n = min(max(_n(ribs, 8), 2), 24)
    dark = _shade(fill.base, 0.35)
    grip = _shade(fill.base, 0.2) if fill.pattern == "solid" else dark
    if state == "closed":
        return _furled(paint, dark, grip, n, handle, label)
    xs = [28 + k * (344 / (n - 1)) for k in range(n)]
    sil = f"M28,{HEM} C28,128 90,{APEX + 2} 200,{APEX} C310,{APEX + 2} 372,128 372,{HEM} "
    sil += (
        " ".join(
            f"Q{(xs[k] + xs[k - 1]) / 2:.1f},{HEM - 18} {xs[k - 1]:.1f},{HEM}"
            for k in range(n - 1, 0, -1)
        )
        + " Z"
    )
    out = [_path(f"M28,{HEM} Q200,{UNDER} 372,{HEM} Z", _shade(fill.base, 0.5), LW_DETAIL),
           _rect(194, HEM, 12, 66, HARDWARE, 3, 1.6), *_lit(sil, paint)]  # fmt: skip
    for k, x in enumerate(xs):
        seam = f"M200,{APEX + 2} Q{200 + (x - 200) * 0.8:.1f},{APEX + 40} {x:.1f},{HEM if k in (0, n - 1) else HEM - 6}"
        under = f"M200,300 L{x:.1f},{HEM + 2}"
        out.append(
            _group(
                "rib",
                [
                    _line(seam, 1.6, ' stroke-opacity=".7"', dark),
                    _line(under, 1.4, ' stroke-opacity=".6"', paint),
                ],
            )
        )
    out += [_line(f"M200,{APEX} L200,{APEX - 12}", 5), _circle(200, 33, 4, HARDWARE, 1.4),
            _highlight("M54,214 C58,150 102,86 170,64", 6, 0.45), _circle(200, 300, 8, HARDWARE, 1.4)]  # fmt: skip
    out += _grip(200, 328, handle, grip)
    if label:
        out += _panel(150, 150, 100, 28, label, 16)
    return out


def _grip(x: float, y: float, handle: str, grip: str) -> list[str]:
    """The handle below the shaft's end at (x, y): ``straight`` or a ``curved`` hook."""
    if handle == "straight":
        return [_path(f"M{x - 12},{y - 6} L{x + 12},{y - 6} L{x + 12},{y + 22} Q{x + 12},{y + 30} {x + 4},{y + 30} L{x - 4},{y + 30} Q{x - 12},{y + 30} {x - 12},{y + 22} Z", grip, 2.4),
                _highlight(f"M{x - 6},{y} L{x - 6},{y + 20}", 2.4, 0.5)]  # fmt: skip
    d = f"M{x},{y - 6} L{x},{y + 6} C{x},{y + 30} {x - 36},{y + 30} {x - 36},{y + 8}"
    return [_line(d, 12, stroke=INK), _line(d, 8, stroke=grip)]


def _furled(paint: str, dark: str, grip: str, n: int, handle: str, label: str | None) -> list[str]:
    """A closed umbrella, furled and strapped, laid diagonally across the frame: a slim rod (its
    named floor in ``tests/test_accessories_fill_1198.py``)."""
    canopy = (
        "M200,-8 C238,70 266,170 262,244 Q232,268 200,252 Q168,268 138,244 C134,170 162,70 200,-8 Z"
    )
    out = [_rect(194, 250, 12, 40, HARDWARE, 3, 1.6), *_lit(canopy, paint)]
    for k in range(n):
        x = 146 + k * (108 / (n - 1))
        out.append(
            _group(
                "rib",
                [
                    _line(
                        f"M200,4 Q{200 + (x - 200) * 0.9:.1f},150 {x:.1f},{246 + 8 * math.sin(math.pi * k / (n - 1)):.1f}",
                        1.2,
                        ' stroke-opacity=".7"',
                        dark,
                    )
                ],
            )
        )
    out += [_rect(134, 152, 132, 22, dark, 6, 1.8), _circle(200, 163, 6, HARDWARE, 1.4),
            _highlight("M178,40 C160,100 150,170 152,230", 5, 0.45), _line("M200,-8 L200,-22", 4)]  # fmt: skip
    out += _grip(200, 292, handle, grip)
    out = ['<g transform="rotate(42 200 175)">' + "".join(out) + "</g>"]
    if label:
        out += _panel(40, 300, 100, 28, label, 16)
    return out


# --------------------------------------------------------------------------
# Jewelry
# --------------------------------------------------------------------------


def _chain(d: str, paint: str, width: float = 5.5) -> list[str]:
    """A chain of links along ``d``: an ink edge, the metal, and link gaps."""
    return [_line(d, width + 3, stroke=INK), _line(d, width, stroke=paint),
            _line(d, 1.6, ' stroke-dasharray="1.5 4.5" stroke-opacity=".45"')]  # fmt: skip


def _jewel() -> ModuleType:  # imported late: kit_jewellery imports this module
    from synthetic_ecommerce_data.domains.retail import kit_jewellery

    return kit_jewellery


def _oval(cx: float, cy: float, rx: float, ry: float, deg: float) -> str:
    """The ellipse (cx, cy, rx, ry) turned ``deg`` degrees, as a closed path."""
    a = math.radians(deg)
    pts = [
        (rx * math.cos(math.radians(t)), ry * math.sin(math.radians(t))) for t in range(0, 360, 20)
    ]
    return (
        "M"
        + " L".join(
            f"{cx + x * math.cos(a) - y * math.sin(a):.1f},{cy + x * math.sin(a) + y * math.cos(a):.1f}"
            for x, y in pts
        )
        + " Z"
    )


def _ring_pts(
    cx: float, cy: float, rx: float, ry: float, n: int, a0: float = -90, a1: float = 270
) -> list[tuple[float, float]]:
    return [_ellipse_arc(cx, cy, rx, ry, a0 + (a1 - a0) * k / n) for k in range(n + 1)]


def _links(pts: list[tuple[float, float]], size: float, paint: str) -> list[str]:
    """A chain of oval links close up (gen#1198), one between each two of ``pts``: a link seen
    flat shows its hole, the next is seen edge on, in shade, and every other flat one catches the
    light; a glint runs along the chain."""
    out: list[str] = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        cx, cy, deg = (x0 + x1) / 2, (y0 + y1) / 2, math.degrees(math.atan2(y1 - y0, x1 - x0))
        half = math.hypot(x1 - x0, y1 - y0) * 0.66
        if i % 2:
            # A dark wash over the metal, not a solid shade: a grey metal (silver, steel) has
            # no hue for a solid shade to be read as its shadow (picture_fill_1129.tone).
            edge = _oval(cx, cy, half, size * 0.2, deg)
            out += [_path(edge, paint, 1.4), f'<path d="{edge}" fill="#000000" fill-opacity=".25"/>']
        else:
            face = _tint(paint, 0.3) if i % 4 else paint
            out += [_path(_oval(cx, cy, half, size / 2, deg), face, 1.6),
                    _path(_oval(cx, cy, half - size * 0.32, size * 0.15, deg), _shade(paint, 0.45), 1.2)]  # fmt: skip
    glint = "M" + " L".join(
        f"{x - 2:.1f},{y - size * 0.3:.1f}" for x, y in pts[len(pts) // 2 : len(pts) * 3 // 4]
    )
    return [*out, _highlight(glint, 2.2, 0.55)]


def _bead(x: float, y: float, r: float, paint: str) -> list[str]:
    """A round bead lit from the upper left: a shaded rim, its face and a glint."""
    return [_circle(x, y, r, _shade(paint, 0.3), 1.6),
            f'<circle cx="{x - r * 0.1:.1f}" cy="{y - r * 0.1:.1f}" r="{r * 0.78:.1f}" fill="{paint}"/>',
            f'<path d="M{x + r * 0.7:.1f},{y - r * 0.4:.1f} A{r * 0.8:.1f},{r * 0.8:.1f} 0 0 1 {x - r * 0.4:.1f},{y + r * 0.7:.1f} Z" fill="#000000" fill-opacity=".18"/>',
            f'<circle cx="{x - r * 0.38:.1f}" cy="{y - r * 0.38:.1f}" r="{r * 0.22:.1f}" fill="#ffffff" fill-opacity=".7"/>']  # fmt: skip


def necklace(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "pendant",
    layers: str = "2",
    stone: str = "",
) -> list[str]:
    """A necklace laid flat and close up (gen#1198): a ``pendant`` on a chain (a gem when
    ``stone`` is named), a plain ``chain``, a ``choker`` band seen from above and in front, or
    ``layered`` chains. Each chain is a ``class="chain"`` group."""
    k = kind.lower()
    out: list[str] = []
    if k == "choker":
        out.append(_group("chain", _jewel()._loop(200, 124, 166, 92, 96, 26, paint)))
        out += [_rect(186, 300, 28, 18, HARDWARE, 4, 1.6), *_bead(200, 334, 20, paint)]
    elif k == "layered":
        n = min(max(_n(layers, 2), 2), 3)
        for i in range(n):
            out.append(
                _group(
                    "chain",
                    _links(
                        _ring_pts(200, 148 + 20 * i, 124 + 18 * i, 96 + 24 * i, 34 + 6 * i),
                        22,
                        paint,
                    ),
                )
            )
        out += _bead(200, 148 + 20 * (n - 1) + 96 + 24 * (n - 1) + 6, 18, paint)
        out += [_rect(186, 30, 28, 22, HARDWARE, 6, 1.6)]
    else:
        heavy = k == "chain"
        out.append(
            _group(
                "chain",
                _links(
                    _ring_pts(200, 166 if heavy else 150, 150, 112 if heavy else 90, 34),
                    30 if heavy else 24,
                    paint,
                ),
            )
        )
        out += [_rect(186, 42, 28, 22, HARDWARE, 6, 1.6)]
        if k == "pendant":
            top = 150 + 90
            out += [_rect(192, top - 6, 16, 24, paint, 6, 1.8)]
            if stone:
                out += [
                    *_jewel()._disc(200, top + 54, 46, paint, 8),
                    *_gem(200, top + 54, 32, stone),
                ]
            else:
                out += [*_jewel()._lit_part(f"M200,{top + 14} C266,{top + 64} 250,354 200,354 C150,354 134,{top + 64} 200,{top + 14} Z", paint),
                        _highlight(f"M180,{top + 56} Q170,{top + 76} 180,{top + 86}", 5, 0.6)]  # fmt: skip
    if label:
        out += _panel(264, 330, 100, 28, label, 16)
    return out


def _ellipse_arc(cx: float, cy: float, rx: float, ry: float, deg: float) -> tuple[float, float]:
    a = math.radians(deg)
    return cx + rx * math.cos(a), cy + ry * math.sin(a)


def _charm_shape(i: int, x: float, y: float, paint: str) -> list[str]:
    """Charm ``i`` hanging from (x, y), close up: a heart, a star or a disc, in turn."""
    j = i % 3
    if j == 0:
        return [_path(f"M{x},{y + 54} C{x - 54},{y + 14} {x - 26},{y - 18} {x},{y + 8} C{x + 26},{y - 18} {x + 54},{y + 14} {x},{y + 54} Z", paint, 2.2),
                _highlight(f"M{x - 22},{y + 12} Q{x - 26},{y + 22} {x - 16},{y + 32}", 3, 0.6)]  # fmt: skip
    if j == 1:
        pts = [
            (
                x + math.sin(math.radians(a)) * (28 if a % 72 == 0 else 12),
                y + 26 - math.cos(math.radians(a)) * (28 if a % 72 == 0 else 12),
            )
            for a in range(0, 360, 36)
        ]
        return [
            _path(
                "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts) + " Z",
                _shade(paint, 0.12),
                2.2,
            )
        ]
    return [*_bead(x, y + 26, 24, paint), _circle(x, y + 26, 8, "#fbfaf6", 1.4)]


def _open_band(
    cx: float, cy: float, rx: float, ry: float, depth: float, wall: float, paint: str
) -> list[str]:
    """A cuff seen from above and in front: :func:`kit_jewellery._loop`'s band, its far side cut
    away through the rim and the wall from ``CUFF_GAP[0]`` to ``CUFF_GAP[1]`` degrees. The opening
    is out of the band's one outline, so whatever sheet it lies on shows through (gen#1198)."""
    j = _jewel()
    g0, g1 = CUFF_GAP
    rix, riy = rx - wall, ry - wall * ry / rx
    low = cy + depth
    a = math.degrees(math.asin(min(depth / 2 / riy, 1.0)))
    band = j._poly([
        *j._arc(cx, cy, rx, ry, 180, g0), *j._arc(cx, cy, rix, riy, g0, g0, 1),
        *j._arc(cx, low, rix, riy, g0, 180 + a), *j._arc(cx, cy, rix, riy, 180 - a, a),
        *j._arc(cx, low, rix, riy, 360 - a, g1), *j._arc(cx, cy, rix, riy, g1, g1, 1),
        *j._arc(cx, cy, rx, ry, g1, 360), *j._arc(cx, low, rx, ry, 0, 180),
    ])  # fmt: skip
    inside = [
        j._poly([*j._arc(cx, cy, rix, riy, 180 - a, g0), *j._arc(cx, low, rix, riy, g0, 180 + a)]),
        j._poly([*j._arc(cx, cy, rix, riy, g1, 360 + a), *j._arc(cx, low, rix, riy, 360 - a, g1)]),
    ]
    out = [_path(band, paint, 0), *j.light.shading(band)]
    for d in inside:
        out += [_path(d, _shade(paint, 0.3), 0), j._dim(d, 0.12), _line(d, LW_DETAIL)]
    return [
        *out,
        _line(band, LW),
        _highlight(j._open(j._arc(cx, cy, rx - wall / 2, ry - wall / 2, 190, g0 - 8, 10)), 4, 0.7),
        _highlight(j._open(j._arc(cx, cy + depth * 0.5, rx - 6, ry, 115, 160, 10)), 6, 0.55),
    ]


def bracelet(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "bangle",
    charms: str = "3",
    stone: str = "",
) -> list[str]:
    """A bracelet close up (gen#1198): a ``bangle`` or an open ``cuff`` seen from above and in
    front, its inside showing; a ``chain`` with a clasp, a ``beaded`` loop or a ``charm`` chain laid
    flat. Each of the ``charms`` is a ``class="charm"`` group."""
    k = kind.lower()
    cx, cy, rx, ry = 200, 180, 138, 104
    out: list[str] = []
    if k in ("bangle", "cuff"):
        depth = 104 if k == "bangle" else 116
        if k == "bangle":
            out += _jewel()._loop(200, 128, 166, 94, depth, 20, paint)
        else:
            out += _open_band(200, 128, 166, 94, depth, 30, paint)
        if stone:
            out += _gem(200, 128 + depth + 94 - 34, 22, stone)
    elif k == "beaded":
        beads = 16
        pts = sorted(
            (_ellipse_arc(cx, cy, rx - 8, ry - 8, 360 * i / beads) for i in range(beads)),
            key=lambda p: p[1],
        )
        for x, y in pts:
            out += _bead(
                x,
                y,
                30 + 6 * (y - cy) / ry,
                _tint(fill.base, 0.1) if fill.pattern == "solid" else paint,
            )
        out += [_rect(cx + rx - 22, cy - 14, 28, 28, HARDWARE, 8, 1.6)]
    else:
        out += _links(_ring_pts(cx, cy, rx, ry, 30, 0, 360), 26, paint)
        out += [_path(f"M{cx + rx - 18},{cy - 16} L{cx + rx + 18},{cy - 16} Q{cx + rx + 28},{cy} {cx + rx + 18},{cy + 16} L{cx + rx - 18},{cy + 16} Z", HARDWARE, 2),
                _circle(cx - rx, cy, 9, HARDWARE, 1.6)]  # fmt: skip
        if k == "charm":
            n = min(max(_n(charms, 3), 1), 5)
            span = 30 + 16 * n
            for i in range(n):
                ang = 90 - span / 2 + (span / (n - 1) * i if n > 1 else span / 2)
                x, y = _ellipse_arc(cx, cy, rx, ry, ang)
                out.append(
                    _group(
                        "charm",
                        [
                            _line(f"M{x:.1f},{y:.1f} L{x:.1f},{y + 10:.1f}", 3),
                            *_charm_shape(i, round(x, 1), round(y + 8, 1), paint),
                        ],
                    )
                )
    if label:
        out += _panel(264, 330, 100, 28, label, 16)
    return out


def _annulus(cx: float, cy: float, ro: float, ri: float, paint: str, ry_scale: float = 1.0) -> str:
    rox, roy, rix, riy = ro, ro * ry_scale, ri, ri * ry_scale
    d = (f"M{cx - rox},{cy} A{rox},{roy} 0 1 0 {cx + rox},{cy} A{rox},{roy} 0 1 0 {cx - rox},{cy} Z "
         f"M{cx - rix},{cy} A{rix},{riy} 0 1 1 {cx + rix},{cy} A{rix},{riy} 0 1 1 {cx - rix},{cy} Z")  # fmt: skip
    return _path(d, paint, LW, ' fill-rule="evenodd"')


def ring(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "band",
    pieces: str = "1",
    stone: str = "",
) -> list[str]:
    """A ring close up, its band seen from above and in front with its inside showing (gen#1198):
    a plain ``band``, a ``signet`` face, a ``stone`` on prongs, a ``statement`` gem with a halo, all
    on the band's far rim, or a ``stacking`` set (each of the ``pieces`` is a ``class="band"``)."""
    k = kind.lower()
    j = _jewel()
    out: list[str] = []
    if k == "stacking":
        n = min(max(_n(pieces, 3), 1), 4)
        if n == 1:
            out.append(_group("band", j._loop(200, 128, 168, 88, 100, 26, paint)))
        else:
            step = min(50.0, 100 / (n - 1))
            for i in range(n):
                out.append(_group("band", j._loop(200, 120 + step * i, 168, 90, 46, 14, paint)))
    elif k == "band":
        out += j._loop(200, 128, 168, 88, 100, 26, paint)
    else:
        out += j._loop(200, 186, 160, 78, 92, 24, paint)
        if k == "signet":
            out += [_path(_oval(200, 108, 76, 50, 0), _shade(paint, 0.3), LW), *j._lit_part(_oval(200, 96, 76, 50, 0), paint),
                    _path(_oval(200, 96, 56, 34, 0), "none", 1.6, ' stroke-opacity=".6"'),
                    _highlight("M146,86 Q160,62 196,56", 4, 0.7)]  # fmt: skip
        elif k == "statement":
            out += [*j._disc(200, 92, 62, paint, 10)]
            for i in range(10):
                x, y = _ellipse_arc(200, 92, 50, 50, i * 36)
                out += [_circle(x, y, 8, STONES["diamond"], 1.4)]
            out += _gem(200, 92, 34, stone or "sapphire")
        else:
            out += [_line("M168,140 L160,92 M232,140 L240,92", 8, stroke=INK),
                    _line("M168,140 L160,92 M232,140 L240,92", 4.4, stroke=paint)]  # fmt: skip
            out += _gem(200, 80, 56, stone or "diamond")
            out += [_line("M150,64 L160,92 M250,64 L240,92", 4, stroke=INK)]
    if label:
        out += _panel(264, 330, 100, 28, label, 16)
    return out


SHAPES = {
    "handbag": handbag, "backpack": backpack, "tote_bag": tote_bag, "purse": purse,
    "umbrella": umbrella, "necklace": necklace, "bracelet": bracelet, "ring": ring,
}  # fmt: skip
register(SHAPES)
