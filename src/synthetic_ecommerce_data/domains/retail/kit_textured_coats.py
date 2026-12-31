"""The textured drawings of coats: a wool overcoat, a trench, a peacoat, a rain mac, a car coat, a
parka, padded and quilted coats, a waterproof shell and a denim jacket (gen#1204).

A ``trench_coat``, ``raincoat``, ``parka`` or ``peacoat`` is drawn here, whoever sells it. The
``coat`` shape is shared by three product types, Coat, Jacket and Denim Jacket, so
:mod:`coat_looks` says which of :data:`DRAWINGS` each of its products gets. Each garment is laid
flat with its sleeves a little out, built from the parts of :mod:`kit_tailoring`, and fills at
least half of the product area at every size sold (``tests/test_coats_fill_1204.py``).

What a record states is marked as before, for a test to read back: the length on the body
(``hem-mid``), one ``belt``, one ``hood`` (``fur``, ``hood-pack``) and a circle for each button.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from typing import Any

from synthetic_ecommerce_data.domains.retail import kit_tailoring as t
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim

#: garment length -> its scale and its hem on the sheet: a longer coat is drawn smaller, so its
#: hem hangs further below its cuffs.
LENGTHS = {"short": (0.98, 342), "mid": (0.86, 362), "long": (0.75, 368)}
#: The same of a coat with a hood up behind its neck, which takes :data:`HOOD` units of the height.
HOODED = {"short": (0.89, 354), "mid": (0.79, 364), "long": (0.73, 368)}
HOOD = 74
GOLD = "#d59a3c"


def _cut(length: str, hood: str = "none", collar: float = 8) -> t.Cut:
    if hood == "none":
        k, hem = LENGTHS[length]
        return t.Cut(k, 28 + collar * k, hem)
    k, hem = HOODED[length]
    return t.Cut(k, 28 + HOOD * k, hem)


def _laid(
    cut: t.Cut, paint: str, kind: str | None, length: str, hem: float, waist: float = 92,
    puff: float = 0, shine: float = 0.0, cuff: float = 26,
) -> list[str]:  # fmt: skip
    """The coat before its front: the shadow under it, its sleeves and cuffs, and its body, whose
    hem is marked by its length, with the turned-up hem on it."""
    hem += 12 * (length == "long")  # a long coat flares, as its skirt does
    base = [
        *([t.weave(kind)] if kind else []),
        t.cloth_light(shine),
        _shadow(200, cut.hem + 4, hem * cut.k),
        *t.sleeves(cut, paint, kind, puff),
    ]
    for d in cut.both(t.cuff(cuff, puff)):
        base += t.cloth(d, paint, kind, "arm-light", "", 2)
    return [
        *base,
        t.group(f"hem-{length}", *t.cloth(cut.d(t.body(cut.length, hem, waist)), paint, kind)),
        *t.cloth(t.hem_band(cut, hem, waist), paint, kind, "cloth-light", "part-hem", 1.4),
        *t.folds(cut, hem),
    ]


def _front(cut: t.Cut, fill: Fill, low: float, u: float, sag: float = 6) -> list[str]:
    """The front edge, from the lapels at ``low`` down to the hem, ``u`` off the center line, with
    the shade of the overlap beside it."""
    end = cut.length
    edge = f"M{u * 0.3:.1f},{low} Q{u},{low + 14} {u},{low + 40} L{u},{end + sag * 0.45}"
    return [
        _dim(cut.d(f"M{u},{low + 30} L{u + 9},{low + 40} L{u + 7},{end + sag * 0.45} L{u},{end + sag * 0.45} Z"), 0.2),
        _line(cut.d(edge), 2.2),
        _line(cut.d(edge), 1.1, "", t.seam(fill.base)),
        t.stitches(cut.d(f"M{u - 6},{low + 26} L{u - 6},{end}"), t.seam(fill.base), 1.0),
    ]  # fmt: skip


def _rows(first: float, last: float, n: int) -> list[float]:
    return [first + (last - first) * i / (n - 1) for i in range(n)]


def _darts(cut: t.Cut, fill: Fill, low: float) -> str:
    """The tailored seams from the armholes down over the chest."""
    seams = " ".join(cut.both(f"M-90,86 Q-64,110 -62,{low} L-66,{cut.length + 1}"))
    return _line(seams, 1.2, ' stroke-opacity=".55"', t.seam(fill.base))


# --------------------------------------------------------------------------
# Tailored wool: overcoat and peacoat
# --------------------------------------------------------------------------


def overcoat(
    paint: str, fill: Fill, label: str | None, length: str = "mid", breasted: str = "single",
    weave: str = "felt",
) -> list[str]:  # fmt: skip
    """A wool overcoat: notched lapels (peaked when double-breasted) over a satin lining, a chest
    welt, two flap pockets and horn buttons."""
    cut = _cut(length)
    double = breasted == "double"
    low = 118 if double else 132
    u = 26 if double else 13
    end = cut.length
    rows = _rows(low + 14, min(end - 62, 232), 3)
    return [
        *_laid(cut, paint, weave, length, 108, 94, 9),
        _darts(cut, fill, 150),
        *_front(cut, fill, low, u),
        t.group("welt", *t.cloth(cut.d("M46,104 L76,99 L77,109 L47,114 Z"), paint, weave, "cloth-light", "", 2)),
        *t.flap_pocket(cut, paint, weave, fill, (-82, 186, 44)),
        *t.lining(cut, fill, low - 8, 37),
        *t.notch_lapels(cut, paint, weave, low, 62 if double else 54, 13 if double else 0),
        *[t.button(cut, x, y, 7.4, t.horn(fill.base)) for y in rows for x in ((-22, 22) if double else (2,))],
        *_cuff_buttons(cut, fill),
    ]  # fmt: skip


def _cuff_buttons(cut: t.Cut, fill: Fill) -> list[str]:
    """Two small buttons on each cuff. They are not the front's, which a test counts."""
    out = []
    for v in (262, 274):
        for side in (-1, 1):
            (x, y) = cut.xy(side * 122, v)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.4 * cut.k:.1f}" fill="{t.horn(fill.base)}" stroke="{INK}" stroke-width="1"/>')  # fmt: skip
    return out


def peacoat(
    paint: str, fill: Fill, label: str | None, length: str = "short", breasted: str = "double",
    hood: str = "none", weave: str = "felt",
) -> list[str]:  # fmt: skip
    """A naval peacoat in felted wool: a broad ulster collar, big anchor buttons in one or two
    columns, slanted hand pockets and, when ``hood`` is fixed, a hood behind the collar."""
    cut = _cut(length, hood)
    double = breasted == "double"
    u, low = (34 if double else 15), 92
    rows = _rows(low + 24, min(cut.length - 62, 226), 3)
    return [
        *_laid(cut, paint, weave, length, 112, 101, 11),
        _darts(cut, fill, 150),
        *_front(cut, fill, low, u),
        *t.welt_pocket(cut, paint, weave, (-70, 156, -84, 208), 13),
        *(t.hood(cut, paint, weave, fill) if hood == "fixed" else []),
        *t.lining(cut, fill, low - 6, 37),
        *t.notch_lapels(cut, paint, weave, low, 74, 8),
        *[_anchor_button(cut, x, y, fill) for y in rows for x in ((-28, 28) if double else (3,))],
        *_cuff_buttons(cut, fill),
    ]


def _anchor_button(cut: t.Cut, u: float, v: float, fill: Fill) -> str:
    """A peacoat's big button, with the fouled anchor pressed in it in place of the holes."""
    (x, y), r, color = cut.xy(u, v), 10.5 * cut.k, t.horn(fill.base)
    line = f"M{x:.1f},{y - r * 0.5:.1f} L{x:.1f},{y + r * 0.5:.1f} M{x - r * 0.45:.1f},{y + r * 0.15:.1f} Q{x:.1f},{y + r * 0.8:.1f} {x + r * 0.45:.1f},{y + r * 0.15:.1f} M{x - r * 0.25:.1f},{y - r * 0.25:.1f} L{x + r * 0.25:.1f},{y - r * 0.25:.1f}"
    return (
        f'<circle cx="{x + 1:.1f}" cy="{y + 2.4:.1f}" r="{r * 1.06:.1f}" fill="#000000" fill-opacity=".25"/>'
        f'<circle class="button" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" stroke="{INK}" stroke-width="1.3"/>'
        + _line(line, 1.5, "", _tint(color, 0.5))
        + _highlight(f"M{x - r * 0.78:.1f},{y:.1f} Q{x - r * 0.65:.1f},{y - r * 0.7:.1f} {x:.1f},{y - r * 0.8:.1f}", 1.5, 0.7)
    )  # fmt: skip


# --------------------------------------------------------------------------
# Cotton: trench and car coat
# --------------------------------------------------------------------------


def trench_coat(
    paint: str, fill: Fill, label: str | None, length: str = "mid", belt: str = "yes",
    breasted: str = "double",
) -> list[str]:  # fmt: skip
    """A trench in cotton gabardine: a wide collar, epaulettes, a storm flap over the chest, cuff
    straps, and, when ``belt`` is yes, a buckled belt through its loops."""
    cut = _cut(length)
    double = breasted == "double"
    u, low, end = (34 if double else 15), 88, cut.length
    seam = t.seam(fill.base)
    waist = 152
    rows = [114, 188, min(end - 58, 232)] if belt == "yes" else _rows(low + 20, min(end - 58, 230), 4)
    out = [
        *_laid(cut, paint, "twill", length, 116, 91, 9),
        *_front(cut, fill, low, u),
        *t.welt_pocket(cut, paint, "twill", (-66, 172, -80, 218), 12),
    ]
    flap = cut.d("M96,34 Q92,62 96,98 Q66,112 36,104 L20,60 L40,22 Z")
    out += [t.group("storm-flap", _dim(t._shifted(flap, 0, 5), 0.18), *t.cloth(flap, paint, "twill", "cloth-light", "", 2), t.stitches(cut.d("M85,94 Q64,106 40,99"), seam))]
    for d in cut.both("M-98,29 L-52,10 Q-44,14 -48,21 L-94,41 Z"):
        out.append(t.group("epaulette", *t.cloth(d, paint, "twill", "cloth-light", "", 2)))
    out += [t.stud(cut, side * 54, 16, 3.6, t.horn(fill.base)) for side in (-1, 1)]
    for d in cut.both("M-154,242 Q-134,254 -112,249 L-113,261 Q-136,266 -157,254 Z"):
        out += [t.group("cuff-strap", *t.cloth(d, paint, "twill", "arm-light", "", 2))]
    out += [_buckle(cut, side * 136, 254, 15, 15) for side in (-1, 1)]
    out += [
        *t.lining(cut, fill, low - 6, 37),
        *t.notch_lapels(cut, paint, "twill", low, 72, 2),
        *[t.button(cut, x, y, 7.2, t.horn(fill.base)) for y in rows for x in ((-28, 28) if double else (3,))],
    ]
    if belt == "yes":
        out.append(t.group("belt", *_belt(cut, paint, fill, waist)))
    return out  # fmt: skip


def _buckle(cut: t.Cut, u: float, v: float, w: float, h: float) -> str:
    """A leather-covered buckle round a strap."""
    (x, y), k = cut.xy(u, v), cut.k
    d = f"M{x - w / 2 * k:.1f},{y - h / 2 * k:.1f} L{x + w / 2 * k:.1f},{y - h / 2 * k:.1f} L{x + w / 2 * k:.1f},{y + h / 2 * k:.1f} L{x - w / 2 * k:.1f},{y + h / 2 * k:.1f} Z"
    return _line(d, 5.4 * k) + _line(d, 3.4 * k, "", "#7a4d2b") + _highlight(d, 0.9, 0.4)


def _belt(cut: t.Cut, paint: str, fill: Fill, v: float) -> list[str]:
    """The belt at height ``v``: its loops, its buckle and the end that hangs from it."""
    band = cut.d(f"M-93,{v - 9} Q0,{v - 1} 93,{v - 9} L93,{v + 11} Q0,{v + 19} -93,{v + 11} Z")
    tail = cut.d(f"M40,{v - 4} Q56,{v + 14} 56,{v + 40} L62,{v + 82} L52,{v + 91} L42,{v + 86} Q44,{v + 44} 34,{v + 14} Z")
    seam = t.seam(fill.base)
    out = [_dim(t._shifted(band, 0, 5), 0.2), *t.cloth(band, paint, "twill", "cloth-light", "", 2.4)]
    out += [
        t.stitches(cut.d(f"M-91,{v - 5} Q0,{v + 3} 91,{v - 5} M-91,{v + 7} Q0,{v + 15} 91,{v + 7}"), seam),
        _dim(t._shifted(tail, 3, 3), 0.18),
        *t.cloth(tail, paint, "twill", "cloth-light", "", 2.2),
        t.stitches(cut.d(f"M48,{v + 24} L52,{v + 80}"), seam),
    ]
    for side in (-1, 1):
        x, y = cut.xy(side * 70, v - 13)
        out.append(_path(f"M{x - 4:.1f},{y:.1f} L{x + 4:.1f},{y:.1f} L{x + 4:.1f},{y + 28 * cut.k:.1f} L{x - 4:.1f},{y + 28 * cut.k:.1f} Z", _shade(fill.base, 0.08), 1.6))
    return [*out, _buckle(cut, 2, v + 8, 30, 27), _line(cut.d(f"M-12,{v + 8} L15,{v + 8}"), 2.4, "", "#5c3a20")]  # fmt: skip


def car_coat(paint: str, fill: Fill, label: str | None, length: str = "short") -> list[str]:
    """A car coat: a straight, hip-length cotton coat with a shirt collar, four buttons and two
    patch pockets. A checked one has its collar in the check's second color."""
    cut = _cut(length)
    plain = paint.startswith("#")
    collar = paint if plain else fill.accent
    return [
        *_laid(cut, paint, "twill", length, 108, 100, 8),
        *_front(cut, fill, 22, 13),
        *t.flap_pocket(cut, paint, "twill", fill, (-84, 172, 50), 66),
        *t.lining(cut, fill, 28, 36),
        *t.point_collar(cut, collar, "twill", 58),
        *[t.button(cut, 3, y, 7.6, t.horn(fill.base)) for y in _rows(70, 222, 4)],
    ]


# --------------------------------------------------------------------------
# Rainwear: mac and shell jacket
# --------------------------------------------------------------------------


def raincoat(paint: str, fill: Fill, label: str | None, length: str = "mid", hood: str = "none") -> list[str]:  # fmt: skip
    """A rubberized mac: a straight A-line under a wet shine, a storm placket shut with press
    studs over its zip, taped seams, vent eyelets and cuff tabs. ``hood`` is fixed, one that folds
    into its zipped collar (packaway) or none."""
    cut = _cut(length, hood, 24)
    end, seam = cut.length, t.seam(fill.base)
    taped = " ".join(cut.both(f"M-98,30 Q-66,58 -58,106 L-66,{end + 2}"))
    placket = cut.d(f"M-13,20 L15,20 L15,{end + 3} L-13,{end + 3} Z")
    out = [
        *_laid(cut, paint, None, length, 124, 105, 12, 0.16),
        _line(taped, 1.5, ' stroke-opacity=".7"', seam),
        t.sheen(cut.d(f"M-78,66 Q-70,150 -84,{end - 44}"), 11),
        t.sheen(cut.d(f"M38,74 Q46,150 44,{end - 50}"), 8, 0.15),
        *[t.sheen(d, 8) for d in cut.both("M-120,60 Q-130,140 -144,228")],
        *t.flap_pocket(cut, paint, None, fill, (-84, 178, 48)),
    ]  # fmt: skip
    if hood == "none":
        out += [t.group("collar-stand", *t.stand_collar(cut, paint, None, fill, 20))]
    else:
        out += t.hood(cut, paint, None, fill, hood)
    out += [
        *t.zipper(cut, 22, 50, fill),
        _dim(t._shifted(placket, 4, 0), 0.2),
        *t.cloth(placket, paint, None, "cloth-light", "", 2),
        t.stitches(cut.d(f"M-8,26 L-8,{end} M10,26 L10,{end}"), seam),
        _highlight(cut.d(f"M-4,34 L-4,{end - 14}"), 2.6, 0.4),
        *[t.stud(cut, 1, y, 5.6) for y in _rows(34, end - 40, 5)],
        *[t.stud(cut, side * u, 98, 2.6) for side in (-1, 1) for u in (72, 80)],
    ]
    for d in cut.both("M-157,250 L-132,257 Q-126,262 -133,268 L-160,262 Z"):
        out.append(t.group("cuff-tab", *t.cloth(d, paint, None, "arm-light", "", 2)))
    return out + [t.stud(cut, side * 134, 262, 3.4) for side in (-1, 1)]


def shell(paint: str, fill: Fill, label: str | None, collar: str = "stand", lined: str = "no") -> list[str]:  # fmt: skip
    """A waterproof jacket: a technical shell with a darker yoke, a sealed zip up to its chin,
    zipped hand and chest pockets and strapped cuffs. ``collar`` is a peaked hood, a high stand or
    a shirt collar; ``lined`` shows the quilted insulation's seams through the shell."""
    hooded = collar == "hood"
    cut = _cut("short", "fixed" if hooded else "none", 24)
    end, seam = cut.length, t.seam(fill.base)
    dark = _tint(fill.base, 0.12) if t.is_dark(fill.base) else _shade(fill.base, 0.24)
    out = [*_laid(cut, paint, None, "short", 98, 92, 7, 0.08, 20)]
    if lined == "yes":
        shape = t.body(end, 98)
        out.append(t.group("quilt", *[_channel(cut, *t.span(shape, v), v, seam) for v in range(112, int(end) - 24, 26)]))
    for d in cut.both("M-38,3 L-99,26 Q-91,56 -91,84 Q-50,96 0,76 L0,10 Q-20,12 -38,3 Z"):
        out += t.cloth(d, dark, None, "cloth-light", "", 1.8)
    for d in cut.both(t.above(t.sleeve(7), 84)):
        out += t.cloth(d, dark, None, "arm-light", "", 1.8)
    for d in cut.both("M-74,158 L-60,214"):
        out.append(t.group("pocket", _line(d, 8), _line(d, 5, "", dark), _line(d, 1.6, ' stroke-dasharray="2 2"', "#e4e7ea")))
    chest = cut.d("M42,96 L42,140")
    out += [_line(chest, 7), _line(chest, 4.4, "", dark), _line(chest, 1.4, ' stroke-dasharray="2 2"', "#e4e7ea")]
    if hooded:
        out += t.hood(cut, paint, None, fill)
        peak = cut.d("M-36,-34 Q-30,-64 0,-66 Q30,-64 36,-34 Q22,-50 0,-51 Q-22,-50 -36,-34 Z")
        out += [*t.cloth(peak, dark, None, "cloth-light", "", 2)]
    elif collar == "point":
        out += [*t.lining(cut, fill, 26, 36), *t.point_collar(cut, paint, None, 50)]
    else:
        out += t.stand_collar(cut, paint, None, fill, 22)
    out += [
        *t.zipper(cut, 20, end + 2, fill),
        t.sheen(cut.d(f"M-80,104 Q-72,130 -78,{end - 30}"), 9, 0.15),
        _line(cut.d("M-28,24 L-28,52 M28,24 L28,52"), 2.4, "", seam) if hooded else "",
        t.stitches(cut.d(f"M-96,{end - 20} Q0,{end - 13} 96,{end - 20}"), seam),
    ]
    for d in cut.both("M-156,248 L-126,254 Q-120,259 -126,266 L-159,260 Z"):
        out.append(t.group("cuff-tab", *t.cloth(d, dark, None, "arm-light", "", 1.8)))
    return [p for p in out if p]


# --------------------------------------------------------------------------
# Padded: parka, padded coat and quilted jacket
# --------------------------------------------------------------------------


def parka(paint: str, fill: Fill, label: str | None, length: str = "long", hood: str = "fixed") -> list[str]:  # fmt: skip
    """A padded parka: a deep hood, plain, trimmed with fur or none, a zip under a studded storm
    flap, a drawcord run round the waist and two bellows pockets."""
    cut = _cut(length, hood, 24)
    end, seam = cut.length, t.seam(fill.base)
    waist = 142
    pucker = " ".join(f"M{x},{waist - 7} Q{x + 2},{waist - 16} {x - 1},{waist - 24} M{x + 3},{waist + 9} Q{x + 1},{waist + 20} {x + 5},{waist + 28}" for x in (*range(-82, -20, 11), *range(28, 84, 11)))
    out = [
        *_laid(cut, paint, "twill", length, 116, 105, 14, 0.02),
        _line(" ".join(cut.both(f"M-97,42 Q-70,70 0,72 M-80,{waist + 30} L-84,{end + 1}")), 1.4, ' stroke-opacity=".7"', seam),
        _dim(cut.d(f"M-98,{waist + 6} Q0,{waist + 14} 98,{waist + 6} Q60,{waist + 30} 0,{waist + 30} Q-60,{waist + 30} -98,{waist + 6} Z"), 0.12),
        _line(cut.d(pucker), 1.3, ' stroke-opacity=".6"', seam),
        *t.flap_pocket(cut, paint, "twill", fill, (-86, 176, 56), 62),
    ]  # fmt: skip
    if hood == "none":
        out += t.stand_collar(cut, paint, "twill", fill, 22)
    else:
        out += t.hood(cut, paint, "twill", fill, hood)
    placket = cut.d(f"M-13,22 L17,22 L17,{end + 3} L-13,{end + 3} Z")
    out += [
        _dim(t._shifted(placket, 4, 0), 0.2),
        *t.cloth(placket, paint, "twill", "cloth-light", "", 2.2),
        t.stitches(cut.d(f"M-8,28 L-8,{end} M12,28 L12,{end}"), seam),
        *[t.stud(cut, 2, y, 5.4, "#b9975a") for y in _rows(36, end - 34, 5)],
    ]
    cord = cut.d(f"M-105,{waist - 2} Q0,{waist + 8} 105,{waist - 2}")
    ends = cut.d(f"M-20,{waist + 5} Q-30,{waist + 22} -24,{waist + 38} M24,{waist + 5} Q34,{waist + 22} 29,{waist + 38}")
    out.append(t.group("drawcord", _line(cord, 11 * cut.k), _line(cord, 8 * cut.k, "", _shade(fill.base, 0.12)), _line(ends, 5), _line(ends, 3, "", "#e9e2cf"), *[_toggle(cut, u, waist + 38) for u in (-24, 29)]))
    if hood != "none":
        cords = cut.d("M-24,26 Q-28,46 -22,60 M26,26 Q32,46 27,60")
        out += [_line(cords, 5), _line(cords, 3, "", "#e9e2cf"), *[_toggle(cut, u, 60) for u in (-22, 27)]]
    return out


def _toggle(cut: t.Cut, u: float, v: float) -> str:
    """The barrel a drawcord ends in."""
    x, y = cut.xy(u, v)
    return f'<rect class="toggle" x="{x - 3.4:.1f}" y="{y:.1f}" width="6.8" height="11" rx="2.4" fill="#6d5136" stroke="{INK}" stroke-width="1.1"/>'


def padded_coat(paint: str, fill: Fill, label: str | None, length: str = "short", hood: str = "none") -> list[str]:  # fmt: skip
    """A padded coat: a soft nylon shell stitched into deep channels of filling, on the body and
    on the sleeves, with a zip up to its collar or its padded hood."""
    cut = _cut(length, hood, 24)
    end, seam = cut.length, t.seam(fill.base)
    shape, arm = t.body(end, 104, 98), t.sleeve(12)
    out = [*_laid(cut, paint, None, length, 104, 98, 12, 0.1, 18)]
    rows = []
    for v in range(50, int(end) - 26, 28):
        left, right = t.span(shape, v)
        rows.append(_channel(cut, left, right, v, seam))
    for v in range(58, 250, 28):
        left, right = _arm(arm, shape, v)
        rows += [_channel(cut, left, right, v, seam), _channel(cut, -right, -left, v, seam)]
    out.append(t.group("quilt", *rows))
    out += t.welt_pocket(cut, paint, None, (-70, 158, -78, 208), 10)
    out += t.hood(cut, paint, None, fill) if hood == "fixed" else t.stand_collar(cut, paint, None, fill, 22)
    return [*out, *t.zipper(cut, 20, end + 2, fill)]  # fmt: skip


def _arm(arm: str, trunk: str, v: float) -> tuple[float, float]:
    """The left sleeve's edges at ``v``, its inner one where the body covers it."""
    left, right = t.span(arm, v)
    end = max(y for _, y in t.outline(trunk))
    return left, min(right, t.span(trunk, v)[0]) if v <= end else right


def _channel(cut: t.Cut, left: float, right: float, v: float, seam: str) -> str:
    """One stitched seam of a padded coat from ``left`` to ``right`` at ``v``: the filling swells
    under it, lit along its crest, and falls into shade above the next one."""
    mid, wide = (left + right) / 2, right - left
    dip = 4 + wide * 0.03
    return (
        _dim(cut.d(f"M{left:.1f},{v} Q{mid:.1f},{v + dip} {right:.1f},{v} Q{mid:.1f},{v - 11 + dip} {left:.1f},{v} Z"), 0.2)
        + _line(cut.d(f"M{left:.1f},{v} Q{mid:.1f},{v + dip} {right:.1f},{v}"), 1.6, "", seam)
        + _highlight(cut.d(f"M{left + wide * 0.1:.1f},{v + 9} Q{mid:.1f},{v + 9 + dip} {left + wide * 0.62:.1f},{v + 8 + dip * 0.6:.1f}"), 5 * cut.k, 0.32)
    )  # fmt: skip


def quilted_jacket(paint: str, fill: Fill, label: str | None, length: str = "short", hood: str = "none") -> list[str]:  # fmt: skip
    """A country jacket quilted in diamonds, bound along its edges, with a corduroy collar, two
    patch pockets and a zip."""
    cut = _cut(length, hood, 12)
    end, seam = cut.length, t.seam(fill.base)
    dark = _tint(fill.base, 0.14) if t.is_dark(fill.base) else _shade(fill.base, 0.34)
    out = [*_laid(cut, paint, None, length, 104, 96, 5, 0.04, 14)]
    out.append(t.group("diamond", *_diamonds(cut, end, seam)))
    out += t.flap_pocket(cut, paint, None, fill, (-84, 170, 52), 64)
    bound = cut.d(f"M-9,18 L-9,{end + 3} M9,18 L9,{end + 3}")
    out += [_line(bound, 6), _line(bound, 3.6, "", dark), *t.zipper(cut, 22, end + 2, fill)]
    if hood == "fixed":
        return out + t.hood(cut, paint, None, fill)
    ribs = " ".join(cut.both(" ".join(f"M-{40 + i * 5},{2 + i * 9} L-{12 + i * 8},{17 + i * 9}" for i in range(4))))
    return [*out, *t.lining(cut, fill, 26, 36), *t.point_collar(cut, dark, None, 54), _line(ribs, 1.2, ' stroke-opacity=".5"', _tint(dark, 0.4))]  # fmt: skip


def _diamonds(cut: t.Cut, end: float, seam: str) -> list[str]:
    """Crossed quilting over the body and the sleeves, each diamond lit at its upper left."""
    lines, lit, step = [], [], 26
    shape, arm = t.body(end, 104, 96), t.sleeve(5)
    for v in range(30, int(end) - 50, step):
        (left, right), (low_left, low_right) = t.span(shape, v), t.span(shape, v + step)
        for col in range(-5, 5):
            u = col * step
            for a, b in (((u, v), (u + step, v + step)), ((u + step, v), (u, v + step))):
                if left < a[0] < right and low_left < b[0] < low_right:
                    lines.append(f"M{a[0]},{a[1]} L{b[0]},{b[1]}")
            if left < u - 9 and u + 9 < right:
                lit.append(f"M{u - 8},{v + 10} L{u - 1},{v + 4}")
    for v in range(44, 252, step):
        (left, right), (low_left, low_right) = _arm(arm, shape, v), _arm(arm, shape, v + step)
        for s in (-1, 1):
            half, low_half = (left + right) / 2, (low_left + low_right) / 2
            for x, y in ((left, low_half), (half, low_right), (half, low_left), (right, low_half)):
                lines.append(f"M{s * x:.1f},{v} L{s * y:.1f},{v + step}")
    drawn = cut.d(" ".join(lines))
    return [
        f'<path d="{drawn}" transform="translate(0 1.6)" fill="none" stroke="#000000" stroke-opacity=".16" stroke-width="3"/>',
        _line(drawn, 1.3, "", seam),
        _highlight(cut.d(" ".join(lit)), 3 * cut.k, 0.34),
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Denim jacket
# --------------------------------------------------------------------------


def trucker(paint: str, fill: Fill, label: str | None, belt: str = "no") -> list[str]:
    """A denim jacket, cropped at the waist: a yoke, two pointed chest pockets, tapered seams,
    metal buttons, a waistband and cuffs, all in gold twin stitching over worn, faded cloth."""
    cut = t.Cut(1.1, 46, 334)
    end, thread = cut.length, GOLD
    band = end - 26
    out = [
        t.weave("denim"), t.cloth_light(0.04), _shadow(200, cut.hem + 4, 104),
        *t.sleeves(cut, paint, "denim", -4),
        *t.cloth(cut.d(t.body(end, 92, 90, 4)), paint, "denim"),
    ]  # fmt: skip
    for d in cut.both(t.cuff(28, -4)):
        out += t.cloth(d, paint, "denim", "arm-light", "", 2.2)
    out += [
        *[t.sheen(d, 20, 0.1) for d in cut.both("M-68,130 Q-62,170 -64,214")],
        *[t.sheen(d, 16, 0.1) for d in cut.both("M-116,66 Q-126,140 -136,222")],
        *t.folds(cut, 92)[:2],
    ]  # fmt: skip
    seams = f"M-94,66 Q-50,72 0,66 M-58,112 L-34,{band} M-24,112 L-22,{band} M-104,30 Q-92,70 -87,112"
    sewn = " ".join(cut.both(seams))
    out += [
        _line(sewn, 1.8, ' stroke-opacity=".8"', t.seam(fill.base, 0.5)),
        t.stitches(t._shifted(sewn, 3, 3), thread, 1.3),
    ]
    out += [
        *_front(cut, fill, 20, 12, 3),
        t.stitches(cut.d(f"M-10,30 L-10,{band} M7,34 L7,{band}"), thread, 1.3),
    ]
    waistband = cut.d(f"M-92,{band} Q0,{band + 5} 92,{band} L93,{end} Q0,{end + 3} -93,{end} Z")
    out += [
        *t.cloth(waistband, paint, "denim", "cloth-light", "part-hem", 2.2),
        t.stitches(cut.d(f"M-90,{band + 4} Q0,{band + 9} 90,{band + 4} M-90,{end - 4} Q0,{end + 1} 90,{end - 4}"), thread, 1.3),
        *[t.stitches(d, thread, 1.3) for d in cut.both("M-154,250 Q-134,263 -114,258 M-159,271 Q-138,284 -116,279")],
    ]  # fmt: skip
    for d in cut.both("M-74,72 L-24,72 L-24,86 L-49,102 L-74,86 Z"):
        out.append(t.group("pocket", _dim(t._shifted(d, 1, 5), 0.22), *t.cloth(d, paint, "denim", "cloth-light", "", 2.2), t.stitches(_inset(d), thread, 1.3)))
    out += [
        *t.lining(cut, fill, 28, 36),
        *t.point_collar(cut, paint, "denim", 56),
        *[t.stitches(d, thread, 1.3) for d in cut.both("M-54,36 L-34,48 L-6,22")],
        *[t.stud(cut, u, v, 5.2, "#b5793c") for u, v in ((-49, 93), (49, 93), (-122, 268), (122, 268))],
        *[t.stud(cut, 0, v, 6.4, "#b5793c") for v in (*_rows(42, band - 28, 5), band + 14)],
    ]
    if belt == "yes":
        out.append(t.group("belt", *_denim_belt(cut, paint, fill, 176)))
    return out  # fmt: skip


def _inset(d: str) -> str:
    """The outline ``d`` drawn in toward its own middle, for the stitching along its edge."""
    pts = [tuple(float(n) for n in tok.lstrip("ML").split(",")) for tok in d.split() if "," in tok]
    cx, cy = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    return "M" + " L".join(f"{cx + (x - cx) * 0.86:.1f},{cy + (y - cy) * 0.78:.1f}" for x, y in pts) + " Z"  # fmt: skip


def _denim_belt(cut: t.Cut, paint: str, fill: Fill, v: float) -> list[str]:
    """A belt in the jacket's own denim, tied in a knot at the front with both ends hanging."""
    band = cut.d(f"M-91,{v - 9} Q0,{v - 3} 91,{v - 9} L91,{v + 9} Q0,{v + 15} -91,{v + 9} Z")
    ends = ("M-4,{0} Q-24,{1} -30,{2} L-14,{3} Q-8,{1} 6,{0} Z", "M2,{0} Q18,{1} 20,{2} L35,{3} Q30,{1} 12,{0} Z")
    knot = cut.d(f"M-12,{v - 8} Q0,{v - 13} 12,{v - 7} Q16,{v + 5} 10,{v + 15} Q0,{v + 19} -11,{v + 14} Q-16,{v + 3} -12,{v - 8} Z")
    out = [_dim(t._shifted(band, 0, 5), 0.2), *t.cloth(band, paint, "denim", "cloth-light", "", 2.2)]
    out.append(t.stitches(cut.d(f"M-89,{v - 5} Q0,{v + 1} 89,{v - 5} M-89,{v + 5} Q0,{v + 11} 89,{v + 5}"), GOLD, 1.3))
    for e in ends:
        d = cut.d(e.format(v + 8, v + 34, v + 66, v + 70))
        out += [_dim(t._shifted(d, 2, 4), 0.18), *t.cloth(d, paint, "denim", "cloth-light", "", 2.2)]
    return [*out, *t.cloth(knot, paint, "denim", "cloth-light", "", 2.2)]  # fmt: skip


#: The kit's own shapes: a type of its own each, so none of them needs a look.
SHAPES = {
    "trench_coat": trench_coat, "raincoat": raincoat, "parka": parka, "peacoat": peacoat,
}  # fmt: skip
#: look -> its drawing (:mod:`coat_looks`).
DRAWINGS: dict[str, Any] = {
    "overcoat": overcoat, "trench": trench_coat, "pea coat": peacoat, "rain mac": raincoat,
    "car coat": car_coat, "padded coat": padded_coat, "quilted jacket": quilted_jacket,
    "cotton parka": parka, "shell": shell, "trucker": trucker,
}  # fmt: skip
