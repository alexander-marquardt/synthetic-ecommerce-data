"""The anklet, pendant, charm, brooch and jewelry set of the kit, drawn as the real pieces
(gen#1418): polished metal in the record's color, lit from the upper left.

- A pendant hangs on its own closed chain, laid on a velvet pad with the lobster clasp at the top.
- An anklet is laid in a round on the same pad, closed by its clasp, its extender beside it.
- A charm is on the hang card it is sold on, hung from its lobster clasp; a bead is on a cord.
- A brooch is seen close up, the ends of its pin and its safety catch behind it.
- A jewelry set lies in its open box: the necklace round the top, the earrings below it, and the
  bracelet of a set of three along the front.

:mod:`kit_jewellery` registers the shapes. Every params value is a string, as a style row's
``params`` carry it. ``edge``, ``wings``, ``clasp_tone`` and ``ring`` say what a record's text
says of one product (:mod:`jewellery_looks`).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.jewellery_light import (
    GOLD,
    LIGHT,
    STEEL,
    Point,
    arc,
    bead,
    brilliant,
    choice,
    clasp,
    links,
    loop,
    metal,
    oval,
    pearl,
    set_stone,
    shadow,
    stone_color,
    wash,
)
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)

VELVET, CARD, SATIN = "#3d4658", "#efe8da", "#e9dfcc"


def _sheet(x: float, y: float, w: float, h: float, r: float) -> str:
    """A rounded panel as a path."""
    return (
        f"M{x + r:g},{y:g} H{x + w - r:g} Q{x + w:g},{y:g} {x + w:g},{y + r:g} V{y + h - r:g} "
        f"Q{x + w:g},{y + h:g} {x + w - r:g},{y + h:g} H{x + r:g} Q{x:g},{y + h:g} {x:g},{y + h - r:g} "
        f"V{y + r:g} Q{x:g},{y:g} {x + r:g},{y:g} Z"
    )


def _pad() -> list[str]:
    """The velvet pad a chain is shown on: its soft top, its seam and its front edge."""
    top = _sheet(46, 32, 308, 306, 22)
    return [
        LIGHT,
        ground_shadow.ellipse(200, 352, 150, 9),
        _path(_sheet(46, 46, 308, 306, 22), _shade(VELVET, 0.4), 2.6),
        _path(top, VELVET, 2.6, ' class="pad"'),
        wash(top, "cloth"),
        _line(_sheet(57, 43, 286, 284, 14), 1.6, ' stroke-dasharray="5 4" stroke-opacity=".6"', _tint(VELVET, 0.4)),
    ]  # fmt: skip


def _card() -> list[str]:
    """The card a charm is sold on: a hang slot and a printed border."""
    board = _sheet(62, 30, 276, 322, 12)
    return [
        LIGHT,
        ground_shadow.ellipse(200, 352, 136, 8),
        _path(board, CARD, 2.6, ' class="card"'),
        wash(board, "cloth"),
        _line(_sheet(74, 42, 252, 298, 6), 1.4, "", "#b99f6a"),
        _path(_sheet(172, 48, 56, 12, 6), "#fbfaf6", 1.8),
    ]


def _star(cx: float, cy: float, r: float, waist: float = 0.46) -> list[Point]:
    return [
        (cx + q * math.sin(math.radians(36 * k)), cy - q * math.cos(math.radians(36 * k)))
        for k in range(10)
        for q in (r * (waist if k % 2 else 1),)
    ]


def _joined(points: list[Point]) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z"


def heart(cx: float, cy: float, r: float) -> str:
    """A full heart, ``r`` in half width."""
    at = lambda x, y: f"{cx + r * x:.1f},{cy + r * y:.1f}"  # noqa: E731
    return (
        f"M{at(0, -0.52)} C{at(-0.16, -0.92)} {at(-0.98, -1.04)} {at(-1, -0.28)} C{at(-1, 0.24)} {at(-0.42, 0.56)} {at(0, 0.98)} "
        f"C{at(0.42, 0.56)} {at(1, 0.24)} {at(1, -0.28)} C{at(0.98, -1.04)} {at(0.16, -0.92)} {at(0, -0.52)} Z"
    )


def _outline(motif: str, cx: float, cy: float, r: float) -> str:
    """The outline of a flat metal motif, ``r`` in half height."""
    if motif == "heart":
        return heart(cx, cy, r)
    if motif == "star":
        return _joined(_star(cx, cy + r * 0.06, r * 1.06))
    if motif == "moon":
        return (
            f"M{cx + r * 0.3:.1f},{cy - r:.1f} A{r:.1f},{r:.1f} 0 1 0 {cx + r * 0.8:.1f},{cy + r * 0.62:.1f} "
            f"A{r * 0.84:.1f},{r * 0.84:.1f} 0 0 1 {cx + r * 0.3:.1f},{cy - r:.1f} Z"
        )
    if motif == "cross":
        a, w, up = r * 0.26, r * 0.72, r * 0.3
        xs = [(-a, -r), (a, -r), (a, -up - a), (w, -up - a), (w, -up + a), (a, -up + a), (a, r), (-a, r), (-a, -up + a), (-w, -up + a), (-w, -up - a), (-a, -up - a)]
        return _joined([(cx + x, cy + y) for x, y in xs])
    return oval(cx, cy, r, r)


def _flat_motif(motif: str, cx: float, cy: float, r: float, paint: str, edge: str) -> list[str]:
    """A polished flat motif: its raised face inside a beveled edge (``edge`` "gold" tones it)."""
    d, inner = _outline(motif, cx, cy, r), _outline(motif, cx, cy, r * 0.86)
    if motif in ("moon", "star", "cross"):
        inner = ""
    rim = GOLD if edge == "gold" else paint
    out = [shadow(d), *metal(d, rim, 2.6, f' class="{motif}"')]
    if inner:
        out += [
            _path(inner, paint, 1.2, "", _shade(rim, 0.4)),
            wash(inner, "metal"),
        ]
    if motif == "heart":
        out.append(_highlight(f"M{cx - r * 0.76:.1f},{cy - r * 0.2:.1f} Q{cx - r * 0.76:.1f},{cy - r * 0.66:.1f} {cx - r * 0.38:.1f},{cy - r * 0.7:.1f}", r * 0.1, 0.85))
    elif motif == "star":  # five ridges from the middle to the points
        for k, (x, y) in enumerate(_star(cx, cy + r * 0.06, r * 1.06)):
            px, py = _star(cx, cy + r * 0.06, r * 1.06)[(k + 1) % 10]
            dark = k in (1, 2, 4, 6, 8)
            tone = ' fill="#000000" fill-opacity=".2"' if dark else ' fill="#ffffff" fill-opacity=".22"'
            out.append(f'<path d="M{cx:.1f},{cy + r * 0.06:.1f} L{x:.1f},{y:.1f} L{px:.1f},{py:.1f} Z"{tone}/>')
    elif motif == "moon":
        out.append(_highlight(f"M{cx - r * 0.1:.1f},{cy - r * 0.84:.1f} A{r * 0.88:.1f},{r * 0.88:.1f} 0 0 0 {cx - r * 0.72:.1f},{cy + r * 0.34:.1f}", r * 0.09, 0.85))
    elif motif == "cross":
        a = r * 0.26
        out += [
            _highlight(f"M{cx - a * 0.6:.1f},{cy - r * 0.9:.1f} V{cy + r * 0.88:.1f} M{cx - r * 0.64:.1f},{cy - r * 0.46:.1f} H{cx + r * 0.6:.1f}", r * 0.05, 0.85),
            _line(f"M{cx + a * 0.72:.1f},{cy - r * 0.9:.1f} V{cy - r * 0.6:.1f} M{cx + a * 0.72:.1f},{cy:.1f} V{cy + r * 0.9:.1f}", r * 0.05, ' stroke-opacity=".28"'),
        ]
    else:
        out.append(_highlight(f"M{cx - r * 0.64:.1f},{cy - r * 0.06:.1f} A{r * 0.66:.1f},{r * 0.66:.1f} 0 0 1 {cx - r * 0.1:.1f},{cy - r * 0.64:.1f}", r * 0.08, 0.8))
    return out


def _piece(motif: str, cx: float, cy: float, r: float, paint: str, color: str, edge: str = "") -> list[str]:
    """What hangs: a flat motif, a pearl in its cap or a set stone, its top at ``cy - r``."""
    if motif == "pearl":
        cap = f"M{cx - r * 0.5:.1f},{cy - r * 0.78:.1f} Q{cx:.1f},{cy - r * 1.32:.1f} {cx + r * 0.5:.1f},{cy - r * 0.78:.1f} Q{cx:.1f},{cy - r * 0.96:.1f} {cx - r * 0.5:.1f},{cy - r * 0.78:.1f} Z"
        return [shadow(oval(cx, cy, r, r)), *pearl(cx, cy, r), *metal(cap, paint, 1.8)]
    if motif == "stone":
        return [shadow(oval(cx, cy, r, r)), *set_stone(cx, cy, r, paint, color)]
    return _flat_motif("disc" if motif == "plain" else motif, cx, cy, r, paint, edge)


PENDANTS = ("heart", "star", "moon", "cross", "disc", "pearl", "stone")


def _necklace(wide: float, top: float, low: float, paint: str, size: float) -> list[str]:
    """A closed necklace of links laid flat: round at the top, drawn to a V at ``low``."""
    mid = top + (low - top) * 0.4
    half = [(200 - wide * math.sin(a), mid - (mid - top) * math.cos(a)) for a in (math.pi * k / 60 for k in range(31))]
    for k in range(1, 31):  # a side that bends in, then runs nearly straight to the point
        s = k / 30
        half.append((200 - wide * (1 - s) * (1 + 0.95 * s), mid + (low - mid) * s))
    return [*links(half, paint, size), *links([(400 - x, y) for x, y in half], paint, size)]


def pendant(paint: str, fill: Fill, label: str | None, charm: str = "heart", stone: str = "", edge: str = "") -> list[str]:
    """One pendant on its closed chain, in the record's metal: a polished ``charm`` (heart, star, moon, cross or a disc), a round pearl, or a faceted ``stone`` of the stone named in a round setting."""
    choice("pendant charm", charm, PENDANTS)
    color = stone_color(stone, "pendant") if charm == "stone" else ""
    top = 164.0
    out = [*_pad(), *_necklace(122, 58, top, paint, 7)]
    out += clasp(200, 58, 34, paint)
    r = {"star": 74.0, "cross": 70.0}.get(charm, 72.0)
    cy = top + 16 + r * (0.72 if charm == "heart" else 1.0)
    hang = cy - r * {"heart": 0.5, "star": 0.94}.get(charm, 1.0)
    at = 200 + (r * 0.3 if charm == "moon" else 0)
    out += _piece(charm, 200 - (at - 200), cy, r, paint, color, edge)
    out += loop(200, (top + hang) / 2 + 2, 8, max(12.0, (hang - top) / 2 + 7), 5.5, paint)
    return [*out, *([_word(label, 200, 382, 200, 22)] if label else [])]


def anklet(paint: str, fill: Fill, label: str | None, style: str = "chain", clasp_tone: str = "", ring: str = "") -> list[str]:
    """An anklet laid in a round, closed by a lobster clasp with an extender: a plain ``chain``, a ``beaded`` one, a chain with small ``charm`` discs, or a ``double`` chain."""
    choice("anklet style", style, ("chain", "beaded", "charm", "double"))
    cx, cy, rx, ry = 200.0, 190.0, 122.0, 116.0
    ry = 104.0 if style == "charm" else ry  # room for the discs below it
    fasten = GOLD if clasp_tone == "gold" else paint
    out = _pad()
    line = arc(cx, cy, rx, ry, 12, 342)
    if style == "beaded":
        out.append(_line("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in line), 4, "", _shade(paint, 0.3)))
        for k in range(29):
            a = math.radians(14 + k * 11.6)
            x, y = cx + rx * math.sin(a), cy - ry * math.cos(a)
            out += [shadow(oval(x, y, 11.6, 11.6), 3, 5), *bead(x, y, 11.6, paint)]
    else:
        out += links(line, paint, 11 if style == "chain" else 9)
    if style == "double":
        out += links([(x, y) for x, y in arc(cx, cy - 12, rx - 30, ry - 32, 8, 346)], paint, 9)
    if style == "charm":
        for deg in range(70, 321, 36):
            a = math.radians(deg)
            x, y = cx + rx * math.sin(a), cy - ry * math.cos(a)
            out += [*loop(x, y + 9, 5, 7, 3, paint), *_flat_motif("disc", x, y + 30, 16, paint, "")]
    if ring:  # the ring a charm is hung from
        out += loop(cx, cy + ry + 14, 12, 12, 5, paint)
    x0, y0 = line[0]
    out += clasp(cx - 18, cy - ry - 16, 46, fasten)
    for k in range(4):  # the extender, and the drop at its end
        out += loop(x0 + 4 + 15 * k, y0 + 24 + 9 * k, 8, 6, 3.4, fasten)
    out += bead(x0 + 64, y0 + 62, 7, fasten)
    return [*out, *([_word(label, 200, 212, 160, 22)] if label else [])]


CHARM_MOTIFS = ("heart", "star", "moon", "cross", "clover", "paw", "bead", "stone")


def _clover(cx: float, cy: float, r: float, paint: str) -> list[str]:
    """Four heart leaves round a boss, on a curved stem."""
    stem = f"M{cx - 4:.1f},{cy:.1f} Q{cx + r * 0.1:.1f},{cy + r * 0.7:.1f} {cx + r * 0.46:.1f},{cy + r * 1.06:.1f} L{cx + r * 0.6:.1f},{cy + r * 0.96:.1f} Q{cx + r * 0.3:.1f},{cy + r * 0.6:.1f} {cx + 8:.1f},{cy:.1f} Z"
    out = metal(stem, paint, 2)
    for k in range(4):
        q = r * 0.48
        leaf = heart(cx, cy - r * 0.5, q)
        d = f'<g class="leaf" transform="rotate({90 * k + 45} {cx:g} {cy:g})">'
        out.append(d + "".join([_path(leaf, paint, 2.4), _line(f"M{cx:.1f},{cy - 6:.1f} V{cy - r * 0.62:.1f}", 2, ' stroke-opacity=".4"')]) + "</g>")
        a = math.radians(90 * k + 45)
        lx, ly = cx + r * 0.52 * math.sin(a), cy - r * 0.52 * math.cos(a)
        out.append(wash(oval(lx, ly, q * 0.8, q * 0.8), "round"))
    return [*out, *bead(cx, cy, r * 0.13, paint)]


def _paw(cx: float, cy: float, r: float, paint: str) -> list[str]:
    """A paw print: one pad and four toes, each a polished dome."""
    plate, well = oval(cx, cy, r, r), oval(cx, cy, r * 0.9, r * 0.9)
    cy, r = cy - 4, r * 0.86  # within the plate's rim
    pad = f"M{cx:.1f},{cy - r * 0.1:.1f} C{cx + r * 0.42:.1f},{cy - r * 0.1:.1f} {cx + r * 0.74:.1f},{cy + r * 0.5:.1f} {cx + r * 0.56:.1f},{cy + r * 0.78:.1f} C{cx + r * 0.36:.1f},{cy + r * 1.02:.1f} {cx + r * 0.16:.1f},{cy + r * 0.76:.1f} {cx:.1f},{cy + r * 0.78:.1f} C{cx - r * 0.16:.1f},{cy + r * 0.76:.1f} {cx - r * 0.36:.1f},{cy + r * 1.02:.1f} {cx - r * 0.56:.1f},{cy + r * 0.78:.1f} C{cx - r * 0.74:.1f},{cy + r * 0.5:.1f} {cx - r * 0.42:.1f},{cy - r * 0.1:.1f} {cx:.1f},{cy - r * 0.1:.1f} Z"
    out = [shadow(plate), *metal(plate, paint, 2.6), _path(well, _shade(paint, 0.42), 1.2)]
    out += [_path(pad, paint, 1.8, ' class="paw"'), wash(pad, "round")]
    for x, y, a in ((-0.56, -0.06, -24), (-0.22, -0.46, -8), (0.22, -0.46, 8), (0.56, -0.06, 24)):
        toe = oval(cx + r * x, cy + r * y, r * 0.17, r * 0.24)
        turn = f' transform="rotate({a} {cx + r * x:.1f} {cy + r * y:.1f})"'
        out += [_path(toe, paint, 1.8, turn), wash(toe, "round", turn)]
    return out


def _barrel(paint: str) -> list[str]:
    """A barrel bead with two grooves, threaded on a cord."""
    cord = "M76,214 H324"
    d = "M124,154 Q200,112 276,154 Q294,214 276,274 Q200,316 124,274 Q106,214 124,154 Z"
    out = [_line(cord, 15), _line(cord, 11, "", "#4a3a30"), _highlight("M76,211 H324", 2, 0.4), shadow(d), *metal(d, paint, 2.8, ' class="barrel"')]
    for x, bend in ((160, -14), (240, 14)):
        out += [_line(f"M{x},140 Q{x + bend},214 {x},288", 8, ' class="groove"', _shade(paint, 0.5)), _highlight(f"M{x + 6},142 Q{x + 6 + bend},214 {x + 6},286", 2.4, 0.8)]
    return [*out, _highlight("M176,140 Q206,132 226,140", 7, 0.85)]


def charm(paint: str, fill: Fill, label: str | None, motif: str = "heart", stone: str = "", edge: str = "") -> list[str]:
    """One charm in the record's metal on its card, hung from a lobster clasp that clips onto a charm bracelet: a ``motif`` (heart, star, moon, cross, a four leaf clover, a paw print) or a faceted ``stone`` of the stone named; a ``bead`` is threaded on a cord instead."""
    choice("charm motif", motif, CHARM_MOTIFS)
    color = stone_color(stone, "charm") if motif == "stone" else ""
    out = _card()
    if motif == "bead":
        return [*out, *_barrel(paint), *([_word(label, 200, 382, 200, 22)] if label else [])]
    out += clasp(200, 76, 62, paint)
    r = {"heart": 90.0, "star": 90.0}.get(motif, 86.0)
    cy = 148 + r * (0.78 if motif in ("heart", "clover") else 1.0)
    if motif == "clover":
        out += _clover(200, cy, r, paint)
    elif motif == "paw":
        out += _paw(200, cy, r, paint)
    else:
        out += _piece(motif, 200 - (r * 0.3 if motif == "moon" else 0), cy, r, paint, color, edge)
    hang = cy - r * {"heart": 0.5, "star": 0.94, "clover": 0.5}.get(motif, 1.0)
    out += loop(200, (132 + hang) / 2, 10, max(13.0, (hang - 132) / 2 + 6), 6, paint)
    return [*out, *([_word(label, 200, 382, 200, 22)] if label else [])]


BROOCH_MOTIFS = ("flower", "bee", "bow", "leaf", "pearl", "stone")


def _pin(x0: float, x1: float, y: float) -> list[str]:
    """The ends of a brooch's pin: its hinge at the left, its safety catch at the right."""
    catch = f"M{x1 - 16:g},{y - 15:g} H{x1:g} Q{x1 + 8:g},{y - 15:g} {x1 + 8:g},{y - 6:g} V{y + 8:g} Q{x1 + 8:g},{y + 15:g} {x1:g},{y + 15:g} H{x1 - 16:g} Z"
    return [
        _line(f"M{x0:g},{y:g} H{x1:g}", 9),
        _line(f"M{x0:g},{y:g} H{x1:g}", 5.5, ' class="pin"', STEEL),
        _highlight(f"M{x0:g},{y - 1:g} H{x1:g}", 1.6, 0.9),
        *bead(x0, y, 11, STEEL),
        *metal(catch, STEEL, 2, ' class="catch"'),
    ]


def _flower(paint: str) -> list[str]:
    out = []
    for k in range(6):
        a = math.radians(60 * k)
        x, y = 200 + 90 * math.sin(a), 195 - 90 * math.cos(a)
        vein = f"M{200 + 52 * math.sin(a):.1f},{195 - 52 * math.cos(a):.1f} L{200 + 128 * math.sin(a):.1f},{195 - 128 * math.cos(a):.1f}"
        out += [*metal(oval(x, y, 70, 70), paint, 2.8, ' class="petal"'), wash(oval(x, y, 70, 70), "round", ' opacity=".55"'), _line(vein, 2.4, ' stroke-opacity=".35"')]
    ring = oval(200, 195, 50, 50)
    return [*out, shadow(ring, 4, 6), *metal(ring, _shade(paint, 0.12), 2.4), *bead(200, 195, 39, paint)]


def _bee(paint: str, wings: str) -> list[str]:
    wing = GOLD if wings == "gold" else _tint(paint, 0.45)
    upper = "M208,150 C236,86 300,42 352,56 C378,66 376,120 344,148 C306,178 248,182 208,176 Z"
    lower = "M208,184 C262,178 330,188 346,220 C354,250 320,272 286,262 C250,250 222,222 208,200 Z"
    out = []
    for d, veins in ((lower, "M214,192 Q268,200 322,234 M214,196 Q252,218 288,250"), (upper, "M212,166 Q270,120 344,82 M212,170 Q282,150 350,126 M256,136 Q262,152 256,172 M300,104 Q312,128 306,160")):
        for turn in ("", ' transform="matrix(-1 0 0 1 400 0)"'):
            out.append(f'<g class="wing"{turn}>{"".join([*metal(d, wing, 2.6), _line(veins, 2.2, "", _shade(wing, 0.45))])}</g>')
    body = "M200,150 C256,150 268,206 256,256 C246,304 222,338 200,354 C178,338 154,304 144,256 C132,206 144,150 200,150 Z"
    out += [shadow(body, 5, 4), *metal(body, paint, 2.8, ' class="body"')]
    for y, half, drop in ((214, 58, 16), (250, 56, 16), (286, 45, 14)):
        band = f"M{200 - half},{y} Q200,{y + drop} {200 + half},{y} L{200 + half - 4},{y + 16} Q200,{y + drop + 18} {204 - half},{y + 16} Z"
        out.append(_path(band, "#33302f", 1.4, ' class="stripe"'))
    out += [_highlight("M160,196 Q150,236 166,284", 6, 0.6), *bead(200, 146, 38, paint), *bead(200, 98, 29, paint)]
    for s in (-1, 1):
        feeler = f"M{200 + 10 * s},{72} Q{200 + 16 * s},{48} {200 + 42 * s},{40}"
        out += [_line(feeler, 7), _line(feeler, 4, "", paint), *bead(200 + 42 * s, 40, 6, paint), *bead(200 + 13 * s, 94, 5, "#2b2a2e", 1)]
    return out


def _bow(paint: str) -> list[str]:
    loops = "M196,168 C150,60 46,34 38,92 C28,150 32,214 48,246 C74,288 160,236 196,196 Z"
    hole = "M172,170 C140,112 76,82 66,114 C60,146 62,184 72,204 C92,226 142,206 172,188 Z"
    tail = "M184,196 L96,344 L134,330 L158,360 L206,220 Z"
    out = []
    for turn in ("", ' transform="matrix(-1 0 0 1 400 0)"'):
        fold = _line("M182,180 C150,176 118,172 92,178 M180,190 C154,204 130,212 108,214", 2.4, ' stroke-opacity=".4"')
        crease = _line("M186,210 L128,330", 2, ' stroke-opacity=".35"')
        side = [*metal(tail, paint, 2.6), crease, *metal(loops, paint, 2.8), _path(hole, _shade(paint, 0.46), 1.6), fold]
        out.append(f'<g class="loop"{turn}>{"".join(side)}{_highlight("M44,214 C32,160 32,112 46,86", 6, 0.8)}</g>')
    knot = "M172,152 Q200,138 228,152 Q238,182 228,214 Q200,228 172,214 Q162,182 172,152 Z"
    return [*out, shadow(knot, 4, 6), *metal(knot, paint, 2.8), _line("M186,156 Q180,182 186,210 M214,156 Q220,182 214,210", 2.2, ' stroke-opacity=".4"')]


def _leaf(paint: str) -> list[str]:
    d = "M44,344 C36,300 40,262 52,232 C66,148 176,42 366,38 C356,214 268,318 166,330 C128,336 92,328 62,332 L50,350 Z"
    side = []
    for k in range(7):
        t = 0.16 + 0.1 * k
        x, y = 62 + 288 * t, 332 - 282 * t
        reach = 116 * math.sin(math.pi * min(0.94, t + 0.1))
        side.append(f"M{x:.1f},{y:.1f} Q{x + 2:.1f},{y - reach * 0.6:.1f} {x + reach * 0.42:.1f},{y - reach:.1f} M{x:.1f},{y:.1f} Q{x + reach * 0.6:.1f},{y - 2:.1f} {x + reach:.1f},{y - reach * 0.36:.1f}")
    half = "M62,332 C150,246 250,148 366,38 C356,214 268,318 166,330 C128,336 92,328 62,332 Z"
    rib = "M50,346 C140,258 246,150 360,44"
    veins = " ".join(side)
    return [
        *metal(d, paint, 2.8, ' class="leaf"'),
        f'<path d="{half}" fill="#000000" fill-opacity=".16"/>',
        _line(veins, 3.4, "", _shade(paint, 0.42)),
        f'<g transform="translate(-1.5 -2)">{_highlight(veins, 1.6, 0.75)}</g>',
        _line(rib, 10), _line(rib, 6.5, "", paint), _highlight(rib, 2.4, 0.85),
    ]  # fmt: skip


def brooch(paint: str, fill: Fill, label: str | None, motif: str = "flower", stone: str = "", wings: str = "") -> list[str]:
    """A brooch in the record's metal, the ends of its pin (a hinge and a safety catch) showing behind it: a ``flower`` of six lobes, a ``bee``, a ``bow``, a ``leaf``, a cluster of seven ``pearl``s, or a faceted ``stone`` of the stone named in an oval setting with a beaded edge."""
    choice("brooch motif", motif, BROOCH_MOTIFS)
    color = stone_color(stone, "brooch") if motif == "stone" else ""
    out = [LIGHT, ground_shadow.ellipse(200, 356, 110, 7)]
    if motif == "flower":
        out += [*_pin(40, 356, 195), *_flower(paint)]
    elif motif == "bee":
        out += [*_pin(116, 276, 296), *_bee(paint, wings)]
    elif motif == "bow":
        out += [*_pin(108, 284, 262), *_bow(paint)]
    elif motif == "leaf":
        out += [*_pin(70, 322, 262), *_leaf(paint)]
    elif motif == "pearl":
        edge = oval(200, 195, 142, 142)
        out += [*_pin(42, 354, 195), *metal(edge, paint, 2.8), _path(oval(200, 195, 128, 128), _shade(paint, 0.4), 1.6)]
        for k in range(24):
            a = math.radians(15 * k)
            out += bead(200 + 135 * math.sin(a), 195 - 135 * math.cos(a), 5.5, paint, 1.2)
        for k in range(6):
            a = math.radians(60 * k)
            out += pearl(200 + 84 * math.sin(a), 195 - 84 * math.cos(a), 41)
        out += pearl(200, 195, 42)
    else:
        out += [*_pin(50, 346, 195), *metal(oval(200, 195, 136, 158), paint, 2.8)]
        for k in range(30):
            a = math.radians(12 * k)
            out += bead(200 + 125 * math.sin(a), 195 - 147 * math.cos(a), 11, paint, 1.6)
        out += [_path(oval(200, 195, 112, 134), _shade(paint, 0.35), 2), *brilliant(200, 195, 106, 128, color)]
    return [*out, *([_word(label, 200, 384, 200, 22)] if label else [])]


#: What a jewelry set's pieces show: a polished disc, a heart, a pearl or a set stone.
SET_MOTIFS = ("plain", "heart", "pearl", "stone")


def _gift_box() -> list[str]:
    """The open box a set is shown in, seen from above: its satin rim, its velvet bed, and the lid
    standing open behind it."""
    lid, rim, bed = _sheet(44, 30, 312, 74, 10), _sheet(36, 86, 328, 268, 14), _sheet(52, 102, 296, 230, 8)
    return [
        LIGHT,
        ground_shadow.ellipse(200, 354, 158, 9),
        _path(lid, _shade(SATIN, 0.1), 2.6, ' class="lid"'),
        wash(lid, "cloth"),
        _path(_sheet(56, 40, 288, 54, 6), _tint(SATIN, 0.35), 1.4),
        wash(_sheet(56, 40, 288, 54, 6), "cloth"),
        _path(rim, SATIN, 2.6, ' class="box"'),
        wash(rim, "cloth"),
        _path(bed, VELVET, 2, ' class="bed"'),
        wash(bed, "cloth"),
        '<path d="M52,110 Q52,102 60,102 H340 Q348,102 348,110 V116 H66 V332 H60 Q52,332 52,324 Z" fill="#000000" fill-opacity=".32"/>',
    ]


def jewellery_set(paint: str, fill: Fill, label: str | None, pieces: str = "2", motif: str = "plain", stone: str = "", edge: str = "") -> list[str]:
    """A matching set in the record's metal in its open box: a pendant necklace and a pair of drop earrings, and with ``pieces`` 3 a chain bracelet; each piece shows the set's ``motif``, a stone motif the ``stone`` named."""
    three = choice("pieces", pieces, ("2", "3")) == "3"
    choice("jewellery set motif", motif, SET_MOTIFS)
    color = stone_color(stone, "jewellery set") if motif == "stone" else ""
    low = 178.0 if three else 206.0
    out = [*_gift_box(), '<g class="necklace">', *_necklace(104, 112, low, paint, 6.5)]
    big, small = (30.0, 20.0) if three else (44.0, 30.0)
    up = 0.5 if motif == "heart" else 1.0
    cy = low + 10 + big * (0.72 if motif == "heart" else 1.0)
    out += [*_piece(motif, 200, cy, big, paint, color, edge), *loop(200, (low + cy - big * up) / 2, 6, (cy - big * up - low) / 2 + 7, 4, paint), "</g>"]
    for x in (98, 302):
        y = 242.0 if three else 276.0
        top = y - small
        wire = f"M{x - 12},{top - 14:.1f} Q{x - 16},{top - 42:.1f} {x},{top - 42:.1f} Q{x + 13},{top - 40:.1f} {x},{top - 8:.1f}"
        out += ['<g class="earring">', _line(wire, 6), _line(wire, 3.4, "", paint), _highlight(f"M{x - 12},{top - 24:.1f} Q{x - 12},{top - 40:.1f} {x},{top - 41:.1f}", 1.4, 0.85)]
        out += [*_piece(motif, x, y, small, paint, color, edge), *loop(x, y - small * (1 + up) / 2 - 3, 5, small * (1 - up) / 2 + 8, 3, paint), "</g>"]
    if three:
        out += ['<g class="bracelet">', *links(arc(200, 294, 122, 24, 9, 351), paint, 6.5), *clasp(190, 258, 32, paint)]
        out += [*loop(200, 312, 4, 7, 3, paint), *_piece(motif, 200, 310, 14, paint, color, edge), "</g>"]
    return [*out, *([_word(label, 200, 388, 200, 20)] if label else [])]
