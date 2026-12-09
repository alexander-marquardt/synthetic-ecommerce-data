"""Office and school supplies for the retail drawing kit (gen#969): pens, pencils, notebooks,
binders, folders, calculators, school backpacks, colored pencils and desk organizers.

===============  =============================================  ==================================
shape            draws                                          params
===============  =============================================  ==================================
pen              a pen at a slant: its barrel in the ink's      style (ballpoint, gel, rollerball,
                 color, its tip and, by ``mechanism``, a click  felt tip), mechanism (retractable,
                 button or a cap with its clip                  capped)
pencil           a sharpened wooden pencil at a slant, with an  eraser (yes, no)
                 eraser in its ferrule or a dipped end
spiral_notebook  a closed notebook: the cover, its coil along   binding (side bound, top bound),
                 the bound edge, and a cover panel showing the  ruling (lined, squared, plain,
                 ruling                                         dotted)
ring_binder      an open binder lying flat: both covers, the    ring_type (round ring, d-ring,
                 spine, a stack of punched sheets and the ring  slanted ring)
                 mechanism, whose rings are round, D-shaped or
                 slanted
document_folder  a closed folder: its back, its front with a    closure (elastic, press stud, zip)
                 flap and, by ``closure``, two elastic bands, a
                 press stud on the flap or a zip with its pull
calculator       a calculator face on: its case, the display    calculator_type (pocket, basic,
                 and a key grid; ``calculator_type`` sets the   desktop, scientific), power
                 case and the grid, ``power`` a solar strip or  (solar, dual power, battery)
                 none
school_backpack  a backpack from the front: its handle, a       backpack_style (classic, laptop,
                 zipped front pocket and the style's parts      rolling, mini)
colored_pencils  a tin, its lid open, the pencils standing in   pencil_type (classic, watercolor,
                 it and the set's count on its front            soft core, erasable), count
desk_organizer   compartments stepped front to back behind a    compartments (a number), material
                 front panel showing the material               (mesh, plastic, felt, metal)
===============  =============================================  ==================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a pen's ``style`` or a notebook's ``ruling`` draws what it states (gen#512).

Pens, pencils, calculators, school backpacks and desk organizers are drawn large, lit and shaded,
on a ground shadow (gen#1210), so each covers half of the product area. A pen and a pencil are
sold in packs only: each stands upright among its pack's others on their card
(``pack_copies.CARDED``), and one alone lies at a slant
(docs/retail-prototype/electronics-fill-1210.md).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    PAPER,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_audio import _face, _poly, _rr
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: The metal of a pen's or a pencil's tip, clip and button.
STEEL = "#c3c7cd"
#: The bare wood of a sharpened pencil and its graphite core.
WOOD = "#e8c690"
GRAPHITE = "#4a4a50"
#: A pencil's eraser.
ERASER = "#e9a3a0"
#: The ruling printed on a notebook's cover panel.
RULE = "#6d86a8"
#: A binder's rings, darker than the plate they are riveted to.
RING = "#7d838c"
#: A document folder's elastic bands.
INK_BAND = "#2a2a2e"
#: A calculator's display and its solar cell.
DISPLAY = "#c9d4b8"
SOLAR = "#3b3f58"
#: A mini backpack's reflective strip.
REFLECT = "#dfe3e8"
#: The leads of a tin of colored pencils, left to right.
RAINBOW = ("#d93a3a", "#f08a24", "#f4d03f", "#4caf50", "#1e88e5", "#5e35b1", "#8d6e63", "#2a2a2e")
#: The most pencils a tin shows; a bigger set shows its count on the tin.
MOST_SHOWN = 12
#: A pen or a pencil alone is drawn at this slant, about the center of the sheet.
SLANT = '<g transform="rotate(35 200 200)">'


def _laid(parts: list[str], upright: str) -> list[str]:
    """A pen or a pencil: upright, one of its pack's, or alone at a slant over its shadow."""
    return parts if upright == "1" else [_shadow(200, 354, 110), SLANT, *parts, "</g>"]


def pen(
    paint: str,
    fill: Fill,
    label: str | None,
    style: str = "ballpoint",
    mechanism: str = "retractable",
    upright: str = "0",
) -> list[str]:
    """A pen: the barrel, a tip by ``style`` and, by ``mechanism``, a click button or a cap."""
    half = 26 if style == "felt tip" else 21
    x0, x1 = 200 - half, 200 + half
    out = _face(_rr(x0, 62, 2 * half, 240, 12), paint, 3.0)
    if style == "gel":
        out.append(_rect(x0 + 2, 232, 2 * half - 4, 68, _tint(fill.base, 0.55), 6, LW_DETAIL))
        out += [_line(f"M{x0 + 4},{y} L{x1 - 4},{y}", LW_DETAIL) for y in range(244, 296, 10)]
    if style == "felt tip":
        out += [
            *_face(_poly((x0, 300), (x1, 300), (210, 326), (190, 326)), _shade(fill.base, 0.3)),
            _path("M192,326 L208,326 L205,350 Q200,358 195,350 Z", paint),
        ]
    elif style == "rollerball":
        out += [
            *_face(_poly((x0, 300), (x1, 300), (205, 334), (195, 334)), STEEL),
            _rect(196.5, 334, 7, 22, STEEL, 2, LW_DETAIL),
        ]
    else:
        out += [
            *_face(_poly((x0, 300), (x1, 300), (203, 346), (197, 346)), STEEL),
            _ell(200, 349, 4, 4, GRAPHITE, LW_DETAIL),
        ]
    if mechanism == "capped":
        out += [
            *_face(_rr(x0 - 4, 36, 2 * half + 8, 112, 14), _shade(fill.base, 0.15), 3.0),
            _rect(x1 - 4, 48, 11, 88, STEEL, 4, LW_DETAIL),
            _ell(200, 38, half, 6, _shade(fill.base, 0.35), LW_DETAIL),
        ]
    else:
        out += [
            _rect(189, 34, 22, 32, STEEL, 5),
            _rect(x1 - 5, 74, 11, 100, STEEL, 4, LW_DETAIL),
        ]
    out.append(_highlight(f"M{x0 + 10},{92} L{x0 + 10},{224}", 6, 0.55))
    return _label(_laid(out, upright), label)


def pencil(
    paint: str, fill: Fill, label: str | None, eraser: str = "yes", upright: str = "0"
) -> list[str]:
    """A sharpened wooden pencil: the barrel, its facets and point, and an eraser in its ferrule
    (``eraser`` yes) or an end dipped in the barrel's color (no)."""
    out = [
        *_face(_rr(179, 84, 42, 210, 3), paint, 3.0),
        _line("M193,84 L193,292", LW_DETAIL, "", _shade(fill.base, 0.35)),
        _line("M207,84 L207,292", LW_DETAIL, "", _shade(fill.base, 0.35)),
        *_face("M179,293 L221,293 L205,340 L195,340 Z", WOOD),
        _path("M195,340 L205,340 L200,356 Z", GRAPHITE),
    ]
    if eraser == "yes":
        out += [
            *_face(_rr(181, 34, 38, 30, 9), ERASER),
            *_face(_rr(179, 58, 42, 28, 2), STEEL),
            _line("M180,66 L220,66", LW_DETAIL),
            _line("M180,78 L220,78", LW_DETAIL),
        ]
    else:
        out += _face(_rr(179, 64, 42, 30, 5), _shade(fill.base, 0.25))
    out.append(_highlight("M186,100 L186,284", 4, 0.5))
    return _label(_laid(out, upright), label)


def _ruling(ruling: str, x0: float, y0: float, x1: float, y1: float) -> list[str]:
    """The ruling of a page, printed in the box ``(x0, y0)`` to ``(x1, y1)``."""
    if ruling == "lined":
        return [_line(f"M{x0 + 8},{y} L{x1 - 8},{y}", LW_DETAIL, "", RULE)
                for y in range(int(y0) + 14, int(y1) - 4, 14)]  # fmt: skip
    if ruling == "squared":
        rows = [_line(f"M{x0 + 6},{y} L{x1 - 6},{y}", 1.0, "", RULE)
                for y in range(int(y0) + 10, int(y1) - 4, 10)]  # fmt: skip
        cols = [_line(f"M{x},{y0 + 6} L{x},{y1 - 6}", 1.0, "", RULE)
                for x in range(int(x0) + 10, int(x1) - 4, 10)]  # fmt: skip
        return rows + cols
    if ruling == "dotted":
        return [_ell(x, y, 1.6, 1.6, RULE, 0) for y in range(int(y0) + 12, int(y1) - 4, 12)
                for x in range(int(x0) + 12, int(x1) - 4, 12)]  # fmt: skip
    return []


def _coil(cx: float, cy: float, rx: float, ry: float) -> str:
    """One loop of a notebook's wire coil: an open steel ring through the bound edge."""
    return (
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
        f'fill="none" stroke="{STEEL}" stroke-width="3"/>'
    )


def spiral_notebook(
    paint: str, fill: Fill, label: str | None, binding: str = "side bound", ruling: str = "lined"
) -> list[str]:
    """A closed spiral notebook: the cover, the coil on its bound edge and a panel of its ruling."""
    top = binding == "top bound"
    x0, y0, x1, y1 = (90, 74, 320, 352) if top else (104, 48, 326, 350)
    out = [
        _rect(x0 + 6, y0 + 6, x1 - x0, y1 - y0, PAPER, 6),
        _rect(x0, y0, x1 - x0, y1 - y0, paint, 6),
    ]
    px0, py0 = (x0 + 50, y0 + 70) if top else (x0 + 46, y0 + 60)
    out.append(_rect(px0, py0, 130, 92, PAPER, 4, LW_DETAIL))
    out += _ruling(ruling, px0, py0, px0 + 130, py0 + 92)
    if top:
        out += [_coil(x, y0, 5, 13) for x in range(x0 + 14, x1 - 6, 16)]
    else:
        out += [_coil(x0, y, 13, 5) for y in range(y0 + 14, y1 - 6, 16)]
    out.append(_highlight(f"M{x1 - 16},{y0 + 20} L{x1 - 16},{y1 - 20}", 5, 0.4))
    return _label(out, label)


def _ring(kind: str, cx: float, cy: float) -> str:
    """One binder ring seen from above the open binder: round, D-shaped (flat on the back cover's
    side) or slanted."""
    if kind == "d-ring":
        d = (f"M{cx - 14},{cy - 24} L{cx - 14},{cy + 24} L{cx + 2},{cy + 24} "
             f"Q{cx + 28},{cy} {cx + 2},{cy - 24} Z")  # fmt: skip
        return _path(d, "none", 6, "", RING)
    if kind == "slanted ring":
        return (f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="12" ry="25" fill="none" stroke="{RING}" '
                f'stroke-width="6" transform="rotate(-28 {cx:.1f} {cy:.1f})"/>')  # fmt: skip
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="20" fill="none" stroke="{RING}" '
            f'stroke-width="6"/>')  # fmt: skip


def ring_binder(
    paint: str, fill: Fill, label: str | None, ring_type: str = "round ring"
) -> list[str]:
    """An open ring binder lying flat: both covers, the spine between them, a stack of punched
    sheets on the right and the mechanism's rings by ``ring_type`` (round, D-shaped, slanted)."""
    out = [
        _rect(40, 88, 160, 236, paint, 6),
        _rect(214, 88, 160, 236, paint, 6),
        _rect(196, 88, 22, 236, _shade(fill.base, 0.25), 2),
        _rect(70, 120, 100, 150, _tint(fill.base, 0.35), 4, LW_DETAIL),
        _rect(226, 98, 138, 216, PAPER, 2, LW_DETAIL),
        _rect(200, 132, 18, 152, STEEL, 4, LW_DETAIL),
    ]
    out += [_line(f"M{250},{y} L{352},{y}", LW_DETAIL, "", RULE) for y in range(128, 300, 18)]
    out += [_ring(ring_type, 222, y) for y in (166, 250)]
    out.append(_highlight("M56,108 L56,300", 5, 0.4))
    return _label(out, label)


def document_folder(
    paint: str, fill: Fill, label: str | None, closure: str = "elastic"
) -> list[str]:
    """A closed document folder: its back, its front panel with a flap folded over the top and,
    by ``closure``, two elastic bands over the corners, a press stud on the flap or a zip with
    its pull along the top."""
    zip_ = closure == "zip"
    out = [
        _rect(70, 70, 270, 290, _shade(fill.base, 0.2), 8),
        _rect(60, 84, 270, 280, paint, 8),
        _rect(84, 200, 120, 70, _tint(fill.base, 0.5), 4, LW_DETAIL),
    ]
    if zip_:
        out += [
            _rect(60, 84, 270, 22, _shade(fill.base, 0.35), 4, LW_DETAIL),
            *[_line(f"M{x},90 L{x},100", 2.0, "", STEEL) for x in range(72, 320, 8)],
            _rect(282, 98, 16, 34, STEEL, 4),
        ]
    else:
        out.append(_path("M60,84 L330,84 L330,150 Q195,176 60,150 Z", _shade(fill.base, 0.12)))
    if closure == "elastic":
        out += [
            _line("M92,84 L60,118", 7, "", INK_BAND),
            _line("M298,364 L330,330", 7, "", INK_BAND),
        ]
    elif closure == "press stud":
        out += [_ell(195, 160, 13, 13, STEEL), _ell(195, 160, 5, 5, _shade(STEEL, 0.3), LW_DETAIL)]
    out.append(_highlight("M84,200 L84,340", 5, 0.4))
    return _label(out, label)


def _keys(x0: float, y0: float, cols: int, rows: int, w: float, h: float, gap: float,
          paint: str) -> list[str]:  # fmt: skip
    """A grid of calculator keys, the right-hand column in the case's color (the operators)."""
    return [_rect(x0 + c * (w + gap), y0 + r * (h + gap), w, h, paint if c == cols - 1 else PAPER,
                  4, LW_DETAIL)
            for r in range(rows) for c in range(cols)]  # fmt: skip


def calculator(paint: str, fill: Fill, label: str | None, calculator_type: str = "pocket",
               power: str = "solar") -> list[str]:  # fmt: skip
    """A calculator face on: its case in the color, a display, a solar strip unless ``power`` is
    battery, and a key grid by ``calculator_type``: a slim case of 4 x 5 keys (pocket), a broader
    one of 4 x 6 keys (basic), a wide one of 5 x 5 big keys (desktop) or a tall one of 6 x 8 small
    keys (scientific)."""
    x0, y0, w, h, cols, rows = {
        "desktop": (46, 46, 294, 306, 5, 5),
        "scientific": (92, 28, 204, 326, 6, 8),
        "basic": (74, 30, 240, 324, 4, 6),
    }.get(calculator_type, (94, 40, 200, 312, 4, 5))
    out = [
        _shadow(200, 360, w / 2),
        *_face(_rr(x0 + 13, y0 + 7, w, h - 1, 20), _shade(fill.base, 0.35)),
        *_face(_rr(x0, y0, w, h, 20), paint, 3.0),
        _rect(x0 + 14, y0 + 44, w - 28, 54, DISPLAY, 6),
    ]
    out.append(_line(f"M{x0 + 28},{y0 + 84} L{x0 + w - 28},{y0 + 84}", LW_DETAIL, "", GRAPHITE))
    if power != "battery":
        out.append(_rect(x0 + w - 74, y0 + 14, 60, 20, SOLAR, 3, LW_DETAIL))
    gap = 8
    top = y0 + 112
    kw = (w - 28 - gap * (cols - 1)) / cols
    kh = (h - 128 - gap * (rows - 1)) / rows
    out += _keys(x0 + 14, top, cols, rows, kw, kh, gap, _shade(fill.base, 0.3))
    out.append(_highlight(f"M{x0 + 8},{y0 + 36} L{x0 + 8},{y0 + h - 30}", 4, 0.45))
    return _label(out, label)


def school_backpack(
    paint: str, fill: Fill, label: str | None, backpack_style: str = "classic"
) -> list[str]:
    """A school backpack from the front: the bag, its top handle, a zipped front pocket and, by
    ``backpack_style``, a padded laptop panel (laptop), a telescopic handle and wheels (rolling)
    or a smaller bag with a reflective strip (mini)."""
    mini = backpack_style == "mini"
    rolling = backpack_style == "rolling"
    x0, w = 72, 256
    y0 = 84 if mini else 104 if rolling else 58
    y1 = 336 if rolling else 352
    x1 = x0 + w
    out = [_shadow(200, 356, 120)]
    if rolling:
        out += [
            _rect(146, 36, 14, y0 - 24, STEEL, 3, LW_DETAIL),
            _rect(240, 36, 14, y0 - 24, STEEL, 3, LW_DETAIL),
            *_face(_rr(136, 28, 128, 22, 8), GRAPHITE),
        ]
    out.append(_path(f"M{x0 + 84},{y0 + 8} Q200,{y0 - 52} {x1 - 84},{y0 + 8}", "none", 11, "",
                     _shade(fill.base, 0.35)))  # fmt: skip
    if not mini:
        for sx in (x0 - 30, x1 - 26):  # a bottle pocket each side
            out += _face(_rr(sx, y1 - 140, 56, 122, 20), _shade(fill.base, 0.3))
    if rolling:
        for cx in (x0 + 34, x1 - 34):
            out += [_ell(cx, y1 + 2, 20, 18, GRAPHITE), _ell(cx, y1 + 2, 7, 7, STEEL, LW_DETAIL)]
    dome = (f"M{x0},{y1 - 34} L{x0},{y0 + 90} C{x0},{y0 + 26} {x0 + 40},{y0} 200,{y0} "
            f"C{x1 - 40},{y0} {x1},{y0 + 26} {x1},{y0 + 90} L{x1},{y1 - 34} "
            f"Q{x1},{y1} {x1 - 34},{y1} L{x0 + 34},{y1} Q{x0},{y1} {x0},{y1 - 34} Z")  # fmt: skip
    out += _face(dome, paint, 3.0)
    out.append(_line(f"M{x0 + 22},{y0 + 88} C{x0 + 26},{y0 + 40} {x0 + 70},{y0 + 24} 200,{y0 + 24} "
                     f"C{x1 - 70},{y0 + 24} {x1 - 26},{y0 + 40} {x1 - 22},{y0 + 88}", 3.0))
    if backpack_style == "laptop":
        out += [
            *_face(_rr(x0 + 26, y0 + 58, w - 52, 74, 14), _shade(fill.base, 0.12)),
            _line(f"M{x0 + 40},{y0 + 95} L{x1 - 40},{y0 + 95}", 1.4, ' stroke-dasharray="5 5"'),
        ]
    ph = 98 if mini else 128
    py = y1 - ph - 18
    out += [
        *_face(_rr(x0 + 26, py, w - 52, ph, 24), _shade(fill.base, 0.18), 3.0),
        _line(f"M{x0 + 44},{py + 24} L{x1 - 44},{py + 24}", 3.0),
        _rect(x1 - 70, py + 18, 13, 24, STEEL, 3, LW_DETAIL),
    ]
    if mini:
        out.append(_rect(x0 + 8, py - 30, w - 16, 16, REFLECT, 4, LW_DETAIL))
    out.append(_highlight(f"M{x0 + 14},{y1 - 60} L{x0 + 14},{y0 + 96} "
                          f"C{x0 + 16},{y0 + 50} {x0 + 40},{y0 + 22} {x0 + 76},{y0 + 14}", 6, 0.45))
    return _label(out, label)


def colored_pencils(
    paint: str, fill: Fill, label: str | None, pencil_type: str = "classic", count: str = "12"
) -> list[str]:
    """A tin of colored pencils: the open lid behind, the pencils standing in the tin in a
    rainbow of colors (thicker for ``soft core``), the tin's front in its color with the set's
    count, and a brush before a ``watercolor`` set or an eraser before an ``erasable`` one."""
    n = min(int(count), MOST_SHOWN)
    half = 9 if pencil_type == "soft core" else 7
    out = [_rect(72, 70, 256, 120, _shade(fill.base, 0.2), 10)]
    step = 224 / n
    for i in range(n):
        cx = 88 + step * (i + 0.5)
        top = 150 + (i % 2) * 14
        lead = RAINBOW[i % len(RAINBOW)]
        out += [
            _rect(cx - half, top, 2 * half, 120, lead, 2, LW_DETAIL),
            _path(f"M{cx - half},{top} L{cx + half},{top} L{cx},{top - 22} Z", WOOD, LW_DETAIL),
            _path(f"M{cx - 3},{top - 15} L{cx + 3},{top - 15} L{cx},{top - 22} Z", lead, 1.0),
        ]
    out += [
        _rect(64, 214, 272, 130, paint, 10),
        _rect(150, 250, 100, 52, PAPER, 6, LW_DETAIL),
        f'<text x="200" y="286" font-size="30" text-anchor="middle" fill="#2a2a2e">{count}</text>',
    ]
    if pencil_type == "watercolor":
        out += [
            _rect(90, 352, 170, 8, WOOD, 3, LW_DETAIL),
            _path("M260,350 L282,352 L292,356 L282,360 L260,362 Z", GRAPHITE, LW_DETAIL),
        ]
    elif pencil_type == "erasable":
        out.append(_rect(272, 346, 44, 22, ERASER, 5, LW_DETAIL))
    out.append(_highlight("M80,232 L80,326", 6, 0.4))
    return _label(out, label)


def desk_organizer(
    paint: str, fill: Fill, label: str | None, compartments: str = "4", material: str = "plastic"
) -> list[str]:
    """A desk organizer: its compartments stepped from front to back, each a section of its own,
    with a front panel in the organizer's color whose ``material`` shows as a mesh, a stitched
    felt edge, a metal sheen or plain plastic."""
    n = int(compartments)
    width = 300 / n
    out: list[str] = [_shadow(200, 358, 150)]
    for i in range(n):
        x = 50 + width * i
        top = 78 + ((i + 1) % 3) * 34
        tone = _shade(fill.base, 0.12 + 0.06 * (i % 2))
        if i % 3 == 2:  # pencils standing in each tallest compartment
            for k, core in enumerate((WOOD, STEEL, ERASER)):
                px = x + width * (0.2 + 0.24 * k)
                out += _face(_rr(px, 34 + 8 * k, width * 0.18, 70, 3), core)
        out += _face(_rr(x, top, width, 336 - top, 5), tone)
        out.append(_rect(x + 5, top + 5, width - 10, 14, _shade(fill.base, 0.5), 4, LW_DETAIL))
    out += _face(_rr(40, 222, 320, 130, 10), paint, 3.0)
    if material == "mesh":
        out += [_line(f"M{x},{226} L{x},{348}", 1.0) for x in range(52, 354, 12)]
        out += [_line(f"M44,{y} L356,{y}", 1.0) for y in range(234, 350, 12)]
    elif material == "felt":
        edge = _rect(50, 232, 300, 110, "none", 6, 1.6)
        out.append(edge.replace("/>", ' stroke-dasharray="6 5"/>'))
    elif material == "metal":
        out.append(_highlight("M60,242 L340,242", 9, 0.55))
    out.append(_highlight("M52,246 L52,334", 5, 0.45))
    return _label(out, label)


SHAPES = {
    "pen": pen,
    "pencil": pencil,
    "spiral_notebook": spiral_notebook,
    "ring_binder": ring_binder,
    "document_folder": document_folder,
    "calculator": calculator,
    "school_backpack": school_backpack,
    "colored_pencils": colored_pencils,
    "desk_organizer": desk_organizer,
}
register(SHAPES)
