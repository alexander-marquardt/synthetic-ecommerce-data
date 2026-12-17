"""Household shapes for the retail drawing kit (gen#200): cookware, bins, storage, laundry.

Each type of :mod:`household_rows` has its own drawing in the kit's house style:
outlines in the kit's ink, the record's fill (color and pattern) on the product's main
surface, lit on its left and shaded on its right on a ground shadow, filling at least half of
the product area or its named floor (#1208), so a shopper tells a saucepan from a skillet, a
pedal bin from a recycling bin and a spin mop from a mop bucket at thumbnail size.

==============  ==================================================  ========================
shape           draws                                               params
==============  ==================================================  ========================
saucepan        one pan from above at an angle, or a set's pans in  count, lid
                two rows (one ``class="pan"`` group per piece)
frying_pan      a pan from above at an angle: frying, skillet,      kind, coating
                wok, griddle (ridged) or crepe (shallow)
casserole       a lidded pot with two loop handles; glass is clear  form, material
kitchen_bin     a tall bin: a pedal, a touch-top button, a sensor   kind, compartments
                panel, or a lid split per compartment
storage_box     a lidded or open box; clear plastic shows inside    form, lid, clear, material
laundry_basket  a basket, hamper, folding or two-compartment one    kind, material
mop             a spin mop in its bucket, a flat mop with spare     kind
                pads, a sponge mop or a mop bucket
clothes_airer   a folding, tower, heated or wall-mounted airer of   kind, tiers
                filled, lit tubes
==============  ==================================================  ========================

A drawing never prints a size: a style's sizes share one image per colorway, so a number
on it would be wrong for every size but one. Every param is a string with a default, so
each shape also draws bare. A count the row states (pans in a set, compartments, tiers)
is drawn as that many marked groups, which ``tests/test_retail_household_200.py`` counts.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from itertools import pairwise

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)

STEEL = "#cfd5da"
STEEL_DARK = "#8f989f"
BLACK = "#2f2f35"
GLASS = "#dcebef"
WOOD = "#b8875a"
#: A pan's cooking surface by coating.
COATINGS = {"non-stick": "#3a3a40", "ceramic": "#efe6d2", "pre-seasoned": "#2b2b2e",
            "uncoated": "#6f6f72", "enamel": "#e9e2d0"}  # fmt: skip
WOVEN = frozenset({"wicker", "seagrass", "rattan", "water hyacinth"})


def _n(value: str, default: int) -> int:
    try:
        return max(1, int(str(value).split()[0]))
    except (ValueError, IndexError):
        return default


def _ell(
    cx: float, cy: float, rx: float, ry: float, fill: str, width: float = LW, extra: str = ""
) -> str:
    return (f'<ellipse{extra} cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="{fill}" stroke="{INK}" stroke-width="{width}"/>')  # fmt: skip


def _rect(
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str,
    r: float = 4,
    width: float = LW,
    extra: str = "",
) -> str:
    return (f'<rect{extra} x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:g}" '
            f'fill="{fill}" stroke="{INK}" stroke-width="{width}"/>')  # fmt: skip


def _group(cls: str, parts: list[str]) -> str:
    return f'<g class="{cls}">' + "".join(parts) + "</g>"


def _shadow(cx: float, cy: float, rx: float) -> str:
    return ground_shadow.ellipse(cx, cy, rx, rx * 0.08)


def _weave(x0: float, y0: float, x1: float, y1: float, step: float = 14) -> list[str]:
    """A basket weave over a box: rows of short alternating strokes."""
    out, row, y = [], 0, y0 + step / 2
    while y < y1 - 2:
        d = " ".join(f"M{x:.1f},{y - 4:.1f} L{x + step * 0.6:.1f},{y + 4:.1f}" if row % 2 else
                     f"M{x:.1f},{y + 4:.1f} L{x + step * 0.6:.1f},{y - 4:.1f}"
                     for x in _steps(x0 + 3, x1 - step * 0.6 - 2, step))  # fmt: skip
        out.append(_line(d, 1.2, ' stroke-opacity=".55"'))
        y, row = y + step, row + 1
    return out


def _steps(a: float, b: float, step: float) -> list[float]:
    out, x = [], a
    while x <= b:
        out.append(x)
        x += step
    return out


#: The light laid over a body (#1208): ``hh-lit`` runs across it, lit on its left, its own color
#: in the middle and shaded on its right; ``hh-tube`` runs down a bar, lit on top, shaded under.
#: Both are in the box of the face they lie on, so one definition serves every face.
_LIT_DEFS = (
    '<linearGradient id="hh-lit" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".36"/>'
    '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".28"/></linearGradient>'
    '<linearGradient id="hh-tube" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".5"/>'
    '<stop offset=".45" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".34"/></linearGradient>'
)


def _lit(d: str, light: str = "hh-lit") -> str:
    """The light over the face ``d`` (its outline is the face's own, so none is drawn)."""
    return f'<path class="lit" d="{d}" fill="url(#{light})" stroke="none"/>'


def _face(d: str, paint: str, extra: str = "") -> list[str]:
    """A front face in the record's fill, with the light laid over it."""
    return [_path(d, paint, LW, extra), _lit(d)]


def _bar(x0: float, y0: float, x1: float, y1: float, w: float, color: str) -> list[str]:
    """A tube from (x0, y0) to (x1, y1), ``w`` thick, filled and lit as a round bar."""
    length = max(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5, 1e-6)
    nx, ny = -(y1 - y0) / length * w / 2, (x1 - x0) / length * w / 2
    if ny < 0:
        nx, ny = -nx, -ny
    d = (f"M{x0 - nx:.1f},{y0 - ny:.1f} L{x1 - nx:.1f},{y1 - ny:.1f} "
         f"L{x1 + nx:.1f},{y1 + ny:.1f} L{x0 + nx:.1f},{y0 + ny:.1f} Z")  # fmt: skip
    return [_path(d, color, 1.0), _lit(d, "hh-tube")]


def _rim_ell(cx: float, cy: float, rx: float, ry: float) -> str:
    """An ellipse as a closed path, for a face the light is laid over."""
    return (f"M{cx - rx:.1f},{cy:.1f} A{rx:.1f},{ry:.1f} 0 1 0 {cx + rx:.1f},{cy:.1f} "
            f"A{rx:.1f},{ry:.1f} 0 1 0 {cx - rx:.1f},{cy:.1f} Z")  # fmt: skip


def _wall(cx: float, top: float, w: float, wall: float, ry: float) -> str:
    """A round vessel's wall seen from above at an angle: straight sides ``wall`` deep from its
    rim's center line, and the near half of its base ellipse (``ry`` deep) below."""
    left, right = cx - w / 2, cx + w / 2
    return (f"M{left:.1f},{top:.1f} L{left:.1f},{top + wall:.1f} A{w / 2:.1f},{ry:.1f} 0 0 0 "
            f"{right:.1f},{top + wall:.1f} L{right:.1f},{top:.1f} Z")  # fmt: skip


# --------------------------------------------------------------------------
# Cookware
# --------------------------------------------------------------------------

#: A saucepan seen from above at an angle, per unit of its width: the rim's half-depth and the
#: wall's depth under it (#1208). Its whole height, rim to base, is ``2 * PAN_RY + PAN_WALL``.
PAN_RY, PAN_WALL = 0.28, 0.42


def _pan(cx: float, base: float, w: float, paint: str, fill: Fill, lid: str, handle: bool) -> str:
    """One saucepan seen from above at an angle: its round wall in the fill, lit on the left
    and shaded on the right, its rim, a long handle reaching up to the right, and its lid."""
    ry, wall = w * PAN_RY, w * PAN_WALL
    top = base - ry - wall
    right = cx + w / 2
    parts = []
    if handle:
        parts += _bar(right - w * 0.08, top + ry * 0.2, right + w * 0.3, top - w * 0.2, w * 0.085, STEEL_DARK)
    parts += _face(_wall(cx, top, w, wall, ry), paint)
    parts.append(_line(f"M{cx - w / 2 + 4:.1f},{top + wall * 0.32:.1f} A{w / 2 - 4:.1f},{ry:.1f} 0 0 0 {cx + w / 2 - 4:.1f},{top + wall * 0.32:.1f}", 1.2, ' stroke-opacity=".45"'))
    parts.append(_ell(cx, top, w / 2, ry, _shade(fill.base, 0.4)))
    if lid == "none":
        parts.append(_ell(cx, top + ry * 0.12, w / 2 - 8, ry - 6, _shade(fill.base, 0.55), LW_DETAIL))
    else:
        glass = lid == "glass"
        rim = _rim_ell(cx, top - 3, w / 2 + 2, ry + 1)
        parts.append(_path(rim, GLASS if glass else STEEL, LW, ' fill-opacity=".8"' if glass else ""))
        parts.append(_lit(rim))
        parts.append(_ell(cx, top - 3, w / 2 - 10, ry - 8, "none", 1.2))
        parts.append(_rect(cx - w * 0.04, top - ry * 0.3 - 4, w * 0.08, ry * 0.3 + 2, STEEL_DARK, 2, LW_DETAIL))
        parts.append(_ell(cx, top - ry * 0.3 - 4, w * 0.11, w * 0.035, BLACK if glass else STEEL_DARK, LW_DETAIL))
        parts.append(_highlight(f"M{cx - w * 0.36:.1f},{top - ry * 0.25:.1f} Q{cx - w * 0.22:.1f},{top - ry * 0.75:.1f} {cx - w * 0.02:.1f},{top - ry * 0.8:.1f}", 4, 0.7))
    parts.append(_highlight(f"M{cx - w * 0.42:.1f},{top + ry * 0.5:.1f} L{cx - w * 0.42:.1f},{top + wall * 0.85:.1f}", 5, 0.4))
    return _group("pan", parts)


def saucepan(
    paint: str, fill: Fill, label: str | None, count: str = "1", lid: str = "glass"
) -> list[str]:
    """One saucepan with its handle, or a set's ``count`` pans in two rows, largest at the back
    left, so the set reads as many pans at the size of the picture (#1208).

    A pan's handle tucks behind the next pan, so each row is drawn left to right, back first."""
    n = _n(count, 1)
    if n == 1:
        return [_LIT_DEFS, _shadow(170, 350, 140), _pan(170, 350, 270, paint, fill, lid, True)]
    raw = [1 - 0.07 * i for i in range(n)]
    back = n // 2  # the fewer, larger pans stand behind
    rows = [raw[:back], raw[back:]]
    lap, reach, height = 0.2, 0.28, 2 * PAN_RY + PAN_WALL + 0.1  # knob included

    def span(row: list[float]) -> float:
        return row[0] + sum(r * (1 - lap) for r in row[1:]) + row[-1] * reach

    unit = min(336 / max(span(row) for row in rows), 310 / (height * (rows[0][0] + 0.75 * rows[1][0])))
    out = [_LIT_DEFS, _shadow(200, 350, 175)]
    bases = (352 - 0.75 * height * unit * rows[1][0], 352.0)
    for row, base in ((rows[0], bases[0]), (rows[1], bases[1])):
        x = 200 - span(row) * unit / 2
        for r in row:
            w = r * unit
            out.append(_pan(x + w / 2, base, w, paint, fill, lid, True))
            x += w * (1 - lap)
    return out


def frying_pan(
    paint: str, fill: Fill, label: str | None, kind: str = "frying", coating: str = "non-stick"
) -> list[str]:
    """A pan seen from above at an angle, its handle reaching up to the right: the outside in
    the fill, lit on the left and shaded on the right, the cooking surface in its coating's
    color. A skillet has pour spouts and a helper handle, a wok a deep bowl and a wooden
    handle, a griddle ridges, a crepe pan a shallow wall."""
    surface = COATINGS.get(coating, COATINGS["non-stick"])
    wall = {"crepe": 10, "wok": 0, "skillet": 30, "griddle": 26}.get(kind, 24)
    rx, ry = (150.0, 116.0) if kind == "wok" else (150.0, 126.0)
    cx = 180.0
    deep = 80.0 if kind == "wok" else 0.0
    cy = 348.0 - ry - wall - deep
    out = [_LIT_DEFS, _shadow(cx, 350, rx * 0.95)]
    hx0, hy0 = cx + rx * 0.82, cy - ry * 0.42
    out += _bar(hx0, hy0, 368, cy - ry - 22, 24, WOOD if kind == "wok" else (BLACK if kind != "skillet" else paint))
    if kind == "skillet":
        out += _bar(cx - rx * 0.86, cy + ry * 0.3, cx - rx - 6, cy + ry * 0.5, 22, paint)
    if kind == "wok":
        bowl = f"M{cx - rx:.1f},{cy:.1f} C{cx - rx:.1f},{cy + ry + deep:.1f} {cx + rx:.1f},{cy + ry + deep:.1f} {cx + rx:.1f},{cy:.1f} Z"
        out += _face(bowl, paint)
    else:
        out += _face(_wall(cx, cy, rx * 2, wall, ry), paint)
    out.append(_ell(cx, cy, rx, ry, paint))
    inner = 0.95 if kind == "crepe" else 0.88
    cook = _rim_ell(cx, cy + 4, rx * inner, ry * inner)
    out += [_path(cook, surface, LW_DETAIL), _lit(cook)]
    if kind == "wok":
        out.append(_ell(cx, cy + 10, rx * 0.5, ry * 0.42, _shade(surface, 0.15) if surface != "#2b2b2e" else "#3d3d42", LW_DETAIL))
    if kind == "skillet":
        out += [_path(f"M{cx - 16},{cy - ry + 1} L{cx},{cy - ry - 11} L{cx + 16},{cy - ry + 1} Z", paint, LW_DETAIL),
                _path(f"M{cx - 16},{cy + ry - 1} L{cx},{cy + ry + 11} L{cx + 16},{cy + ry - 1} Z", paint, LW_DETAIL)]  # fmt: skip
    if kind == "griddle":
        for i in range(-6, 7):
            x = cx + i * rx * 0.13
            dy = ry * 0.86 * (max(0.0, 1 - ((x - cx) / (rx * 0.88)) ** 2)) ** 0.5
            out.append(_line(f"M{x:.1f},{cy + 4 - dy:.1f} L{x:.1f},{cy + 4 + dy:.1f}", 3, stroke=_tint(surface, 0.3)))
    out.append(_highlight(f"M{cx - rx * 0.62:.1f},{cy - ry * 0.38:.1f} Q{cx - rx * 0.32:.1f},{cy - ry * 0.7:.1f} {cx:.1f},{cy - ry * 0.72:.1f}", 5, 0.4))
    return out


def casserole(
    paint: str, fill: Fill, label: str | None, form: str = "round", material: str = "cast iron"
) -> list[str]:
    """A lidded casserole seen from above at an angle, with two loop handles and a knob; an
    oval one is longer and lower. A glass dish is clear: the fill shows faintly over it."""
    oval = form == "oval"
    w, wall = (318.0, 118.0) if oval else (282.0, 146.0)
    ry = w * (0.15 if oval else 0.18)
    cx, base = 200.0, 350.0
    top = base - ry - wall
    glass = material == "glass"
    op = ' fill-opacity=".45"' if glass else ""
    out = [_LIT_DEFS, _shadow(cx, base, w * 0.5)]
    for side in (-1, 1):
        x = cx + side * w / 2
        lug = f"M{x - side * 4:.1f},{top + 10:.1f} Q{x + side * 34:.1f},{top + 6:.1f} {x + side * 26:.1f},{top + 40:.1f} L{x - side * 4:.1f},{top + 48:.1f} Z"
        out.append(_path(lug, _shade(fill.base, 0.15) if not glass else GLASS, LW, op))
    out += _face(_wall(cx, top, w, wall, ry), paint, op)
    if glass:
        out.append(_line(f"M{cx - w / 2 + 14:.1f},{top + wall * 0.55:.1f} A{w / 2 - 14:.1f},{ry:.1f} 0 0 0 {cx + w / 2 - 14:.1f},{top + wall * 0.55:.1f}", 1.6, ' stroke-opacity=".5"'))
    else:
        out.append(_line(f"M{cx - w / 2 + 2:.1f},{top + 24:.1f} A{w / 2 - 2:.1f},{ry:.1f} 0 0 0 {cx + w / 2 - 2:.1f},{top + 24:.1f}", 1.4, ' stroke-opacity=".45"'))
    lid = _rim_ell(cx, top - 4, w / 2 + 6, ry + 4)
    out += [_path(lid, paint, LW, op), _lit(lid)]
    dome = f"M{cx - w * 0.4:.1f},{top - 4:.1f} Q{cx:.1f},{top - ry - 46:.1f} {cx + w * 0.4:.1f},{top - 4:.1f} Q{cx:.1f},{top + ry * 0.55:.1f} {cx - w * 0.4:.1f},{top - 4:.1f} Z"
    out += [_path(dome, _tint(fill.base, 0.12) if not glass else GLASS, LW_DETAIL, op), _lit(dome)]
    knob_y = top - ry * 0.5 - 30
    out += [_rect(cx - 9, knob_y + 4, 18, 18, STEEL if not glass else GLASS, 3, LW_DETAIL),
            _ell(cx, knob_y + 4, 26, 9, STEEL if not glass else GLASS, LW_DETAIL)]  # fmt: skip
    out.append(_highlight(f"M{cx - w * 0.4:.1f},{top + ry * 0.6:.1f} L{cx - w * 0.4:.1f},{top + wall * 0.85:.1f}", 6, 0.4))
    out.append(_highlight(f"M{cx - w * 0.3:.1f},{top - 10:.1f} Q{cx - w * 0.15:.1f},{top - ry - 10:.1f} {cx:.1f},{top - ry - 16:.1f}", 4, 0.6))
    return out


# --------------------------------------------------------------------------
# Bins and storage
# --------------------------------------------------------------------------

#: Lid tab colors of a recycling bin's compartments, left to right.
RECYCLE_TABS = ("#3f8f4a", "#3f6fb5", "#c8312e", "#d4a32a")


def kitchen_bin(
    paint: str, fill: Fill, label: str | None, kind: str = "pedal", compartments: str = "1"
) -> list[str]:
    """A tall bin seen from the front and a little to its right, so its side shows in shade,
    with its lid. A pedal bin has a foot pedal, a touch-top bin a button on the lid, a sensor
    bin a dark sensor window, a recycling bin one lid per compartment, each with its colored
    tab (``class="lid-segment"``)."""
    recycling = kind == "recycling"
    n = _n(compartments, 2) if recycling else 1
    dx, dy = (40.0, -24.0) if recycling else (60.0, -34.0)
    x0 = 36.0 if recycling and n > 2 else (46.0 if recycling else 64.0)
    x1 = 368.0 - dx if recycling and n > 2 else (360.0 - dx if recycling else 272.0)
    top, base = (132.0 if recycling else 112.0), 346.0
    side = f"M{x1},{top} L{x1 + dx},{top + dy} L{x1 + dx},{base + dy} L{x1},{base} Z"
    front = f"M{x0},{top} L{x1},{top} L{x1},{base - 8} Q{x1},{base} {x1 - 8},{base} L{x0 + 8},{base} Q{x0},{base} {x0},{base - 8} Z"
    out = [_LIT_DEFS, _shadow((x0 + x1 + dx) / 2, base, (x1 + dx - x0) * 0.52),
           _path(side, _shade(fill.base, 0.3)), *_face(front, paint),
           _highlight(f"M{x0 + 18},{top + 24} L{x0 + 18},{base - 26}", 7, 0.35)]  # fmt: skip
    if kind == "pedal":
        mid = (x0 + x1) / 2
        out.append(_path(f"M{mid - 30},{base - 4} L{mid + 30},{base - 4} L{mid + 38},{base + 10} L{mid - 38},{base + 10} Z", BLACK, LW_DETAIL))
    if recycling:
        seg = (x1 - x0) / n
        for i in range(n):
            a = x0 + i * seg
            out.append(_group("lid-segment", [
                _path(f"M{a + 2:.1f},{top} L{a + 2 + dx:.1f},{top + dy} L{a + seg - 2 + dx:.1f},{top + dy} L{a + seg - 2:.1f},{top} Z", _shade(fill.base, 0.12)),
                _rect(a + seg / 2 - 18 + dx / 2, top + dy / 2 - 6, 36, 11, RECYCLE_TABS[i % len(RECYCLE_TABS)], 3, LW_DETAIL)]))  # fmt: skip
            if i:
                out.append(_line(f"M{a:.1f},{top} L{a:.1f},{base - 4}", 1.6, ' stroke-opacity=".6"'))
        return out
    lid = f"M{x0 - 4},{top + 2} L{x0 - 4 + dx},{top + dy + 2} Q{x0 + dx + 10},{top + dy - 34} {(x0 + x1) / 2 + dx / 2},{top + dy - 38} Q{x1 + dx - 10},{top + dy - 34} {x1 + dx + 4},{top + dy + 2} L{x1 + 4},{top + 2} Z"
    out += [_path(lid, _shade(fill.base, 0.1)), _lit(lid),
            _path(f"M{x0 - 4},{top + 2} L{x1 + 4},{top + 2} L{x1 + 4},{top + 14} L{x0 - 4},{top + 14} Z", _shade(fill.base, 0.18), LW_DETAIL)]  # fmt: skip
    cx, cy = (x0 + x1 + dx) / 2, top + dy / 2 - 16
    if kind == "touch-top":
        out += [_ell(cx, cy, 30, 10, _tint(fill.base, 0.3), LW_DETAIL), _ell(cx, cy - 1, 16, 5, STEEL_DARK, LW_DETAIL)]
    elif kind == "sensor":
        out += [_rect(cx - 34, cy - 6, 68, 15, BLACK, 7, LW_DETAIL), f'<circle cx="{cx + 18:.1f}" cy="{cy + 1.5:.1f}" r="2.5" fill="#7fe0a0"/>']
    return out


#: A storage box's front width and height and the offset of its back edge (across, up) by form:
#: an underbed box is long and low, seen steeply from above so its lid shows (#1208).
BOX_FORMS = {"underbed": (296, 86, 40, -128), "crate": (256, 184, 56, -40)}
BOX_DEFAULT = (254, 196, 56, -40)


def storage_box(paint: str, fill: Fill, label: str | None, form: str = "box", lid: str = "yes",
                clear: str = "no", material: str = "plastic") -> list[str]:  # fmt: skip
    """A box seen from the front and a little above, its front lit and its side in shade.
    ``form`` sets its proportions (a low ``underbed`` box on wheels, a slatted ``crate``, a
    ``round`` basket); a lid sits on top as its own slab, else the open top shows the inside.
    A ``clear`` body is see-through with folded things inside; a woven material draws a weave,
    and fabric or felt loop handles."""
    clr = clear == "yes"
    op = ' fill-opacity=".38"' if clr else ""
    if form == "round":
        y0, base = 150.0, 340.0
        body = f"M40,{y0} L58,{base - 14} Q200,{base + 18} 342,{base - 14} L360,{y0} Z"
        out = [_LIT_DEFS, _shadow(200, base + 2, 150), *_face(body, paint)]
        out += _weave(48, y0 + 30, 352, base - 6) if material in WOVEN else []
        out += [_ell(200, y0, 160, 36, _shade(fill.base, 0.3)), _ell(200, y0 + 4, 142, 27, _shade(fill.base, 0.5), LW_DETAIL),
                _rect(28, y0 + 22, 30, 12, _tint(fill.base, 0.2), 4, LW_DETAIL), _rect(342, y0 + 22, 30, 12, _tint(fill.base, 0.2), 4, LW_DETAIL)]  # fmt: skip
        return out
    w, h, dx, dy = BOX_FORMS.get(form, BOX_DEFAULT)
    base = 334.0 if form == "underbed" else 348.0
    fx0 = 200 - (w + dx) / 2
    fx1, top = fx0 + w, base - h
    out = [_LIT_DEFS, _shadow(200, base, (w + dx) * 0.5)]
    if clr:  # what is inside, seen through the front
        out += [_rect(fx0 + 26, base - h * 0.66, w * 0.38, h * 0.56, _tint(fill.base, 0.1) if fill.base != "#e3eef0" else "#c9a46a", 3, LW_DETAIL),
                _rect(fx0 + 32 + w * 0.4, base - h * 0.52, w * 0.42, h * 0.42, "#9bb0c8", 3, LW_DETAIL)]  # fmt: skip
    out.append(_path(f"M{fx1},{top} L{fx1 + dx},{top + dy} L{fx1 + dx},{base + dy} L{fx1},{base} Z", _shade(fill.base, 0.28), LW, op))
    out += _face(f"M{fx0},{top} L{fx1},{top} L{fx1},{base} L{fx0},{base} Z", paint, op)
    if form == "crate":
        for i in range(1, 4):
            y = top + i * h / 4
            out.append(_line(f"M{fx0},{y:.1f} L{fx1},{y:.1f} L{fx1 + dx},{y + dy:.1f}", 2))
        out.append(_rect(200 - dx / 2 - 28, top + 14, 56, 18, _shade(fill.base, 0.5), 8, LW_DETAIL))
    elif material in WOVEN:
        out += _weave(fx0, top + 4, fx1, base - 2)
    elif material in ("fabric", "felt"):
        out += [_line(f"M{fx0 + 8},{top + 8} L{fx1 - 8},{top + 8} L{fx1 - 8},{base - 8} L{fx0 + 8},{base - 8} Z", 1.2, ' stroke-dasharray="5 4"'),
                _rect(200 - dx / 2 - 26, top + 22, 52, 13, _shade(fill.base, 0.35), 6, LW_DETAIL)]  # fmt: skip
    if form == "underbed":
        out += [_ell(fx0 + 30, base + 6, 11, 11, BLACK, LW_DETAIL), _ell(fx1 - 30, base + 6, 11, 11, BLACK, LW_DETAIL)]
    if lid == "yes":
        lip = 12
        slab = f"M{fx0 - 6},{top} L{fx0 - 6 + dx},{top + dy} L{fx1 + 6 + dx},{top + dy} L{fx1 + 6},{top} Z"
        out += [_path(slab, _tint(fill.base, 0.2), LW, op), _lit(slab),
                _path(f"M{fx0 - 6},{top} L{fx1 + 6},{top} L{fx1 + 6},{top + lip} L{fx0 - 6},{top + lip} Z", _shade(fill.base, 0.1), LW, op)]  # fmt: skip
        if material == "plastic":
            out += [_rect(fx0 + 14, top + 4, 18, 22, _shade(fill.base, 0.3), 3, LW_DETAIL), _rect(fx1 - 32, top + 4, 18, 22, _shade(fill.base, 0.3), 3, LW_DETAIL)]
    else:
        out.append(_path(f"M{fx0},{top} L{fx0 + dx},{top + dy} L{fx1 + dx},{top + dy} L{fx1},{top} Z", _shade(fill.base, 0.45)))
    if clr:
        out.append(_highlight(f"M{fx0 + 14},{top + 24} L{fx0 + 14},{base - 14}", 5, 0.6))
    return out


# --------------------------------------------------------------------------
# Laundry and cleaning
# --------------------------------------------------------------------------


def laundry_basket(
    paint: str, fill: Fill, label: str | None, kind: str = "basket", material: str = "plastic"
) -> list[str]:
    """A ``basket`` is an open oval tub with hand holes and air holes; a ``hamper`` is tall
    with a lid; a ``folding`` one is soft fabric on a wire rim; a ``two-compartment``
    hamper shows two openings (``class="compartment"``) on one frame. Each front is lit on its
    left and shaded on its right (#1208)."""
    woven = material in WOVEN
    if kind == "basket":
        body = "M36,150 L68,334 Q200,358 332,334 L364,150 Z"
        out = [_LIT_DEFS, _shadow(200, 346, 160), *_face(body, paint)]
        if woven:
            out += _weave(56, 168, 344, 330)
        else:
            out += [f'<circle cx="{x}" cy="{y}" r="5.5" fill="{_shade(fill.base, 0.45)}" stroke="{INK}" stroke-width="1"/>'
                    for y in (214, 250, 286, 318) for x in range(92, 316, 28)]  # fmt: skip
        out += [_ell(200, 150, 166, 38, _shade(fill.base, 0.35)), _ell(200, 154, 148, 28, _shade(fill.base, 0.55), LW_DETAIL),
                _rect(56, 168, 46, 15, _shade(fill.base, 0.5), 7, LW_DETAIL), _rect(298, 168, 46, 15, _shade(fill.base, 0.5), 7, LW_DETAIL)]  # fmt: skip
        return out
    if kind == "two-compartment":
        body = "M40,132 L52,350 L348,350 L360,132 Z"
        out = [_LIT_DEFS, _shadow(200, 352, 172), *_face(body, paint)]
        out += (_weave(46, 142, 354, 346) if woven
                else [_line("M58,142 L66,340 L334,340 L342,142", 1.2, ' stroke-dasharray="5 4"')])  # fmt: skip
        out.append(_line("M200,132 L200,350", LW))
        for x in (120, 280):
            out.append(_group("compartment", [_ell(x, 132, 78, 18, _shade(fill.base, 0.45)),
                                              _rect(x - 22, 102, 44, 15, _tint(fill.base, 0.25), 6, LW_DETAIL)]))  # fmt: skip
        return out
    if kind == "folding":
        body = "M56,104 Q70,230 78,350 L322,350 Q330,230 344,104 Q272,126 200,110 Q128,126 56,104 Z"
        return [_LIT_DEFS, _shadow(200, 352, 150), *_face(body, paint),
                _line("M90,180 Q200,198 310,180 M84,262 Q200,280 316,262", 1.4, ' stroke-opacity=".45"'),
                _line("M56,104 Q128,126 200,110 Q272,126 344,104", 4, stroke=STEEL_DARK),
                _line("M140,114 Q150,64 182,74 M218,74 Q250,64 260,114", 7, stroke=_shade(fill.base, 0.4))]  # fmt: skip
    # hamper
    body = "M70,108 L86,350 L314,350 L330,108 Z"
    out = [_LIT_DEFS, _shadow(200, 352, 130), *_face(body, paint)]
    out += (_weave(78, 120, 322, 346) if woven
            else [_line("M84,124 L98,336 M316,124 L302,336", 1.2, ' stroke-dasharray="5 4"')])  # fmt: skip
    lid = "M60,112 Q200,58 340,112 L340,126 Q200,80 60,126 Z"
    out += [_path(lid, _shade(fill.base, 0.15)), _lit(lid),
            _rect(182, 66, 36, 13, _shade(fill.base, 0.45), 6, LW_DETAIL),
            _rect(76, 176, 16, 38, _shade(fill.base, 0.45), 6, LW_DETAIL), _rect(308, 176, 16, 38, _shade(fill.base, 0.45), 6, LW_DETAIL)]  # fmt: skip
    return out


def _pole(x0: float, y0: float, x1: float, y1: float, paint: str, fill: Fill) -> list[str]:
    """A mop's pole from its grip (x0, y0) down to its head, and its grip."""
    return [*_bar(x0, y0, x1, y1, 13, paint if fill.pattern == "solid" else STEEL),
            *_bar(x0, y0, x0 + (x1 - x0) * 0.12, y0 + (y1 - y0) * 0.12, 22, BLACK)]


def mop(paint: str, fill: Fill, label: str | None, kind: str = "spin") -> list[str]:
    """A ``spin`` mop stands in its round bucket with a spinner basket; a ``flat`` mop lies
    across the picture with its swivel pad and the spare pads it is sold with; a ``sponge`` mop
    lies across it with its sponge roller and wringer lever; a ``bucket`` is a wheeled
    janitorial bucket with a wringer. Each is lit on its left and shaded on its right (#1208)."""
    if kind == "bucket":
        body = "M36,164 L66,330 L334,330 L364,164 Z"
        press = "M222,72 L330,72 L344,176 L208,176 Z"
        return [_LIT_DEFS, _shadow(200, 352, 160), *_face(body, paint),
                _line("M52,214 L348,214", 1.4, ' stroke-opacity=".5"'),
                *[_ell(x, 340, 13, 13, BLACK, LW_DETAIL) for x in (96, 304)],
                _path(press, _shade(fill.base, 0.35)), _lit(press),
                _line("M234,96 L322,96 M232,120 L324,120 M230,144 L326,144", 1.6),
                *_bar(322, 80, 362, 34, 12, BLACK),
                _path("M36,164 Q200,124 364,164", "none", 5, stroke=STEEL_DARK),
                _highlight("M58,188 L82,316", 6, 0.35)]  # fmt: skip
    if kind == "flat":
        out = [_LIT_DEFS, _shadow(200, 350, 165)]
        for i, y in enumerate((262.0, 286.0)):  # the spare pads, laid flat
            pad = f"M{150 + i * 12},{y} L{356},{y} L{366},{y + 46} L{142 + i * 12},{y + 46} Z"
            out += [_path(pad, _tint(fill.base, 0.35) if i else _tint(fill.base, 0.2)), _lit(pad),
                    _line(f"M{156 + i * 12},{y + 34} L{360},{y + 34}", 1.2, ' stroke-dasharray="3 3"')]  # fmt: skip
        out += _pole(340, 40, 150, 222, paint, fill)
        frame = "M36,214 L244,196 L262,236 L40,258 Z"
        out += [_path(frame, paint), _lit(frame),
                _path("M38,256 L262,234 L264,252 L42,276 Z", _tint(fill.base, 0.45), LW_DETAIL),
                _ell(150, 222, 16, 9, STEEL_DARK, LW_DETAIL)]  # fmt: skip
        return out
    if kind == "sponge":
        out = [_LIT_DEFS, _shadow(190, 350, 160)]
        out += _pole(350, 36, 196, 214, STEEL, fill)
        out += _bar(232, 178, 300, 118, 10, paint)  # the wringer lever
        frame = "M48,214 L332,214 L332,244 L48,244 Z"
        sponge = "M40,244 L340,244 L340,318 Q340,332 326,332 L54,332 Q40,332 40,318 Z"
        out += [_path(frame, STEEL_DARK), _lit(frame), *_face(sponge, paint),
                _line("M52,288 L328,288", 1.2, ' stroke-opacity=".5"'),
                _highlight("M56,258 L56,318", 6, 0.4)]  # fmt: skip
        return out
    # spin
    body = "M44,170 L76,346 L324,346 L356,170 Z"
    return [_LIT_DEFS, _shadow(200, 352, 160), *_pole(252, 32, 214, 196, paint, fill),
            *_face(body, paint), _ell(200, 170, 156, 34, _shade(fill.base, 0.35)),
            _ell(166, 186, 74, 18, STEEL, LW_DETAIL), _line("M112,186 L220,186 M124,195 L208,195", 1, ' stroke-opacity=".6"'),
            *[_line(f"M{214 + dx},{204} Q{214 + dx * 1.6},{216} {214 + dx * 2},{232}", 5, stroke="#f1ede4") for dx in range(-30, 31, 8)],
            _rect(262, 326, 48, 16, BLACK, 4, LW_DETAIL), _highlight("M66,192 L92,330", 7, 0.35)]  # fmt: skip


def clothes_airer(
    paint: str, fill: Fill, label: str | None, kind: str = "folding", tiers: str = "1"
) -> list[str]:
    """A ``folding`` wing airer on crossed legs, a ``tower`` of ``tiers`` racks on posts and
    wheels, a ``heated`` one with its plug lead, a ``wall-mounted`` one on its wall plate.
    Each rack is a ``class="tier"`` group, so the drawing shows the row's tier count. Every bar
    is a filled tube, lit on top and shaded under (#1208): an airer is open between its bars,
    so it is drawn across the whole picture and held at its own floor."""
    n = _n(tiers, 1)
    bar = _shade(fill.base, 0.12)

    def rack(x0: float, x1: float, y: float, depth: float, bars: int) -> str:
        rise = depth * 0.5
        parts = [*_bar(x0, y, x1, y, 9, paint), *_bar(x0 + depth, y - rise, x1 + depth, y - rise, 9, paint),
                 *_bar(x0, y, x0 + depth, y - rise, 9, paint), *_bar(x1, y, x1 + depth, y - rise, 9, paint)]  # fmt: skip
        for i in range(1, bars):
            t = i / bars
            parts += _bar(x0 + depth * t, y - rise * t, x1 + depth * t, y - rise * t, 6, bar)
        return _group("tier", parts)

    out: list[str] = [_LIT_DEFS]
    if kind == "wall-mounted":
        plate = "M36,60 L76,60 L76,344 L36,344 Z"
        out += [_path(plate, "#e6e2da", LW_DETAIL), _lit(plate)]
        bars = [part for i, y in enumerate((112, 150, 188, 226)) for part in _bar(76, y + 60 - i * 6, 360, y, 10, paint)]
        out.append(_group("tier", bars).replace('class="tier"', 'class="tier" data-wall="1"'))
        out += _bar(76, 300, 356, 222, 8, _shade(fill.base, 0.3))
        out += _bar(76, 90, 356, 112, 8, _shade(fill.base, 0.3))
        return out
    if kind == "tower":
        top, base = 44.0, 330.0
        out.append(_shadow(200, base + 18, 160))
        for x in (56, 316):
            out += [*_bar(x, top, x, base, 12, paint), _ell(x, base + 10, 11, 11, BLACK, LW_DETAIL)]
        step = (base - top - 30) / n
        out += [rack(56, 316, top + 50 + i * step, 52, 8) for i in range(n)]
        for x in (108, 368):  # the back posts, behind the racks' far corners
            out[2:2] = _bar(x, top - 26, x, base - 26, 12, _shade(fill.base, 0.2))
        return out
    # folding and heated: a wing airer seen from one end and a little above, so its gull-wing
    # profile shows: a flat middle, two wings raised on hinges, and the drying bars running
    # back from the front profile to the back one. Crossed legs hold it up; each further tier
    # is a flat rack between the legs, and the heated one is plugged in.
    dx, dy = 24.0, -64.0
    front = [(34.0, 150.0), (118.0, 222.0), (250.0, 222.0), (334.0, 150.0)]
    back = [(x + dx, y + dy) for x, y in front]
    out.append(_shadow(200, 350, 160))
    for (x0, y0), (x1, y1) in (((118, 222), (250, 340)), ((250, 222), (118, 340))):
        out += _bar(x0 + dx, y0 + dy, x1 + dx, y1 + dy, 10, _shade(fill.base, 0.2))
    wing = []
    for (ax, ay), (bx, by), nbars in ((front[0], front[1], 6), (front[1], front[2], 7), (front[2], front[3], 6)):
        for i in range(nbars + 1):
            t = i / nbars
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            wing += _bar(x, y, x + dx, y + dy, 7, bar)
    for prof in (back, front):
        for (ax, ay), (bx, by) in pairwise(prof):
            wing += _bar(ax, ay, bx, by, 10, paint)
    out.append(_group("tier", wing))
    for x0, y0, x1, y1 in ((118, 222, 250, 340), (250, 222, 118, 340)):
        out += [*_bar(x0, y0, x1, y1, 11, paint), _ell(x1, y1 + 4, 12, 6, BLACK, LW_DETAIL)]
    for i in range(1, n):
        out.append(rack(130, 238, 222 + i * 110 / n, 40, 6))
    if kind == "heated":
        out += [_line("M334,150 Q370,250 352,334", 3, stroke=BLACK), _rect(340, 330, 24, 18, "#ffffff", 3, LW_DETAIL),
                _ell(52, 166, 6, 6, "#e0533a", 1)]  # fmt: skip
    return out


SHAPES = {"saucepan": saucepan, "frying_pan": frying_pan, "casserole": casserole,
          "kitchen_bin": kitchen_bin, "storage_box": storage_box, "laundry_basket": laundry_basket,
          "mop": mop, "clothes_airer": clothes_airer}  # fmt: skip
register(SHAPES)
