"""Lower-body basics for the retail drawing kit (gen#206): six shapes, each its own.

``leggings(length, rise, pocket)``, ``joggers(fit, cuff, rise, pocket, cargo)``,
``shorts(length, style, pocket)``, ``cycling_shorts(length, rise, pad, pocket)``,
``tracksuit(top, pieces, fit)`` and ``skirt(shape, hem)``. Every param is something a
shopper filters on, and every count the record states is a count the drawing marks: a
``pocket`` group per pocket, a ``belt-loop`` group per loop, a ``piece`` group per piece of a
tracksuit, a ``tier`` group per ruffle of a tiered skirt. The rise is stamped on the
waistband (``waistband-high``) and the length on the hem (``hem-knee``), so a test reads
them back. A shape is painted in the record's fill and prints no size.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.garment_light import edge, fold, ground, lit
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    SIZE,
    Fill,
    _line,
    _path,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_garments import (
    Pt,
    _dark,
    _f,
    _x_at,
    mirror,
    smooth,
)

GOLD = "#d6b56a"


def _group(cls: str, parts: list[str]) -> str:
    return f'<g class="{cls}">' + "".join(parts) + "</g>"


def _circle(x: float, y: float, r: float, fill: str = "#ffffff", width: float = 1.2) -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:g}" fill="{fill}" stroke="{INK}" stroke-width="{width:g}"/>'


def _trunc(pts: list[Pt], hem: float) -> list[Pt]:
    """``pts`` (top to bottom) cut at height ``hem``: the polyline ends exactly there."""
    out: list[Pt] = []
    for a, b in zip(pts, pts[1:], strict=False):
        out.append(a)
        if a[1] < hem <= b[1]:
            t = (hem - a[1]) / (b[1] - a[1])
            out.append((a[0] + (b[0] - a[0]) * t, hem))
            return out
    out.append(pts[-1])
    return out


def _legs(oL: list[Pt], iL: list[Pt]) -> str:
    """The outline of a pair of legs: the left outer seam down, the left inner seam up, then
    the right leg as the mirror image."""
    oR, iR = mirror(oL), mirror(iL)
    return (f"M{_f(oL[0])} {smooth(oL)} L{_f(iL[-1])} {smooth(iL[::-1])} "
            f"L{_f(iR[0])} {smooth(iR)} L{_f(oR[-1])} {smooth(oR[::-1])} Z")  # fmt: skip


def _band(paint: str, bt: float, bb: float, wx: float, cls: str, ribs: bool = True) -> str:
    """A waistband from ``wx`` to its mirror, with vertical rib marks."""
    d = f"M{wx},{bt} L{SIZE - wx},{bt} L{SIZE - wx},{bb} L{wx},{bb} Z"
    parts = [_path(d, paint, LW), _dark(d, 0.16)]
    if ribs:
        xs = range(int(wx) + 7, int(SIZE - wx) - 4, 7)
        parts.append(_line(" ".join(f"M{x},{bt + 4} L{x + 1},{bb - 4}" for x in xs), 1.0, ' stroke-opacity=".5"'))
    return _group(cls, parts)


def _cords(bb: float, cy: float, size: float = 1.0) -> list[str]:
    """A drawstring tied at the center of the band, the two ends hanging with a knot each."""
    mid, low = bb + 30 * size, bb + 52 * size
    return [
        _line(f"M196,{cy} Q186,{mid} 178,{low} M204,{cy} Q214,{mid} 222,{low}", 2.4 * size),
        _circle(178, low + 2, 3.5 * size), _circle(222, low + 2, 3.5 * size),
        _circle(190, cy, 2.4 * size, INK, 1), _circle(210, cy, 2.4 * size, INK, 1),
    ]  # fmt: skip


def _slant_pocket(side: int, wx: float, bb: float, outer: list[Pt], depth: float = 46, inset: float = 14) -> str:
    """A slanted side pocket opening (one ``pocket`` group), ``inset`` in from the waist's end."""

    def X(x: float) -> float:
        return x if side == 1 else SIZE - x

    py = bb + depth
    ox = _x_at(outer, py)
    return _group("pocket", [_line(f"M{X(wx + inset):.1f},{bb} Q{X(wx + inset * 0.57):.1f},{py - 8:.1f} {X(ox + 1):.1f},{py:.1f}", 1.6),
                             _line(f"M{X(wx + inset):.1f},{bb} Q{X(wx + inset * 1.43):.1f},{py + 6:.1f} {X(ox + 1):.1f},{py:.1f}", 1.0, ' stroke-opacity=".45"')])  # fmt: skip


def _cargo_pocket(side: int, x_edge: float, y0: float, w: float = 32, h: float = 46) -> str:
    """A flapped cargo patch on the outer thigh (one ``cargo-pocket`` group); ``x_edge`` is the
    outer seam's x at its top."""
    x = x_edge + 4 if side == 1 else SIZE - x_edge - 4 - w
    return _group("cargo-pocket", [
        f'<rect x="{x:.1f}" y="{y0:.1f}" width="{w}" height="{h}" fill="none" stroke="{INK}" stroke-width="1.6"/>',
        f'<path d="M{x:.1f},{y0:.1f} L{x + w:.1f},{y0:.1f} L{x + w:.1f},{y0 + 12:.1f} L{x + w / 2:.1f},{y0 + 17:.1f} L{x:.1f},{y0 + 12:.1f} Z" fill="#000000" fill-opacity=".14" stroke="{INK}" stroke-width="1.4"/>',
        _circle(x + w / 2, y0 + 12, 2.4, GOLD, 0.8),
    ])  # fmt: skip


def _denim_pocket(side: int, wx: float, bb: float, outer: list[Pt]) -> str:
    """A western scoop pocket (one ``pocket`` group): a curved opening with a topstitch beside
    it and a gold rivet at its lower corner."""

    def X(x: float) -> float:
        return x if side == 1 else SIZE - x

    py = bb + 74
    ox = _x_at(outer, py)
    return _group("pocket", [
        _line(f"M{X(wx + 16):.1f},{bb} Q{X(wx + 26):.1f},{py - 4:.1f} {X(ox + 3):.1f},{py - 6:.1f}", 1.8),
        _line(f"M{X(wx + 24):.1f},{bb + 2} Q{X(wx + 34):.1f},{py + 1:.1f} {X(ox + 8):.1f},{py - 3:.1f}", 1.0, ' stroke-dasharray="3 2" stroke-opacity=".75"'),
        _circle(X(ox + 3), py - 6, 4.5, GOLD, 0.8)])  # fmt: skip


def _hem_line(o: list[Pt], i: list[Pt], y: float) -> str:
    return _line(f"M{_x_at(o, y):.1f},{y:.1f} L{_x_at(i, y):.1f},{y:.1f}", 1.2)


def _leg_edges(oL: list[Pt], iL: list[Pt], bb: float) -> list[tuple[list[Pt], list[Pt]]]:
    """The left and right edge of each leg, from the waistband at ``bb`` to the hem."""
    outer, inner = edge(oL), [(SIZE / 2, bb), (SIZE / 2, iL[0][1] - 1), *edge(iL)]
    return [(outer, inner), (mirror(inner), mirror(outer))]


def _pair(cls: str, paint: str, oL: list[Pt], iL: list[Pt], bb: float) -> list[str]:
    """A pair of legs in ``paint``, each leg lit from the left, with the seam from the waistband to
    the crotch and the creases that run from it across the thighs."""
    d = _legs(oL, iL)
    cy = iL[0][1]
    out = [_group(cls, [_path(d, paint)])]
    for left, right in _leg_edges(oL, iL, bb):
        out += lit(left, right)
    out += [
        fold(f"M196,{cy - 3:.1f} Q176,{cy - 2:.1f} 156,{cy - 18:.1f}"),
        fold(f"M204,{cy - 3:.1f} Q224,{cy - 2:.1f} 244,{cy - 18:.1f}"),
        _line(f"M200,{bb} L200,{cy:.1f}", 1.6, ' stroke-opacity=".6"'),
        _line(d, 3.4),
    ]
    return out


def _sides(oL: list[Pt], iL: list[Pt]) -> tuple[tuple[list[Pt], list[Pt]], ...]:
    return (oL, iL), (mirror(oL), mirror(iL))


def _cuff(paint: str, x0: float, x1: float, top: float, foot: float) -> list[str]:
    """A ribbed cuff between ``x0`` and ``x1``, a little narrower at its foot."""
    x0, x1 = sorted((x0, x1))
    d = f"M{x0:.1f},{top} L{x1:.1f},{top} L{x1 - 3:.1f},{foot} L{x0 + 3:.1f},{foot} Z"
    ribs = " ".join(f"M{x:.1f},{top + 4} L{x:.1f},{foot - 4}" for x in range(int(x0) + 8, int(x1) - 5, 7))
    return [_path(d, paint), _dark(d, 0.16), _line(ribs, 1.2, ' stroke-opacity=".55"')]


# --------------------------------------------------------------------------
# Leggings
# --------------------------------------------------------------------------

#: length -> the share of the full leg it covers, and how far below the waistband's top the crotch
#: sits: a cropped pair fills the same height with a shorter leg, so its rise is the larger part.
LEG_LENGTH = {"full": (1.0, 0), "7_8": (0.86, 14), "cropped": (0.62, 46)}
#: rise -> the waistband's top and foot, its half width, and the crotch of a full-length pair.
LEG_RISE = {"high": (28, 74, 92, 134), "mid": (30, 58, 102, 124)}
#: The left leg from the crotch to the ankle: share of the leg -> outer and inner half width. The
#: legs are laid apart, so a slim leg keeps its true width and the pair still spans the frame.
LEG_LINE = ((0.0, 130, 3), (0.18, 140, 22), (0.45, 150, 56), (0.68, 161, 74), (1.0, 164, 102))
LEG_FOOT = 360


def _legging_edges(crotch: float, share: float) -> tuple[list[Pt], list[Pt]]:
    """The outer and inner edge of the left leg, cut at ``share`` of the full leg."""
    full = (LEG_FOOT - crotch) / share
    outer: list[Pt] = [(200 - o, crotch + full * t) for t, o, _ in LEG_LINE]
    inner: list[Pt] = [(200 - i, crotch + full * t) for t, _, i in LEG_LINE]
    return _trunc(outer, LEG_FOOT), _trunc(inner, LEG_FOOT)


def leggings(paint: str, fill: Fill, label: str | None, length: str = "full", rise: str = "high",
             pocket: str = "no") -> list[str]:  # fmt: skip
    """Close-fitting leggings: a tapered leg that stops at the ankle (full), above it (7/8) or
    at mid calf (cropped); a high rise shows a deep waistband; side pockets are drawn."""
    bt, bb, half = LEG_RISE[rise][:3]
    share, drop = LEG_LENGTH[length]
    crotch = LEG_RISE[rise][3] + drop
    wx = 200 - half
    thigh, iL = _legging_edges(crotch, share)
    oL = [(wx, bb), (200 - 118, bb + (crotch - bb) * 0.55), *thigh]
    out = [ground(366, 160), *_pair(f"hem-{length}", paint, oL, iL, bb)]
    for (o, i), side in zip(_sides(oL, iL), (1, -1), strict=True):
        out.append(_hem_line(o, i, LEG_FOOT - 11))
        seam = [(x + 15 * side, y) for x, y in edge(o)[8:]]
        out.append(_line("M" + " L".join(_f(p) for p in seam), 1.3, ' stroke-dasharray="5 4" stroke-opacity=".6"'))
    out.append(_band(paint, bt, bb, wx, f"waistband-{rise}", ribs=False))
    out.append(_line(f"M{wx + 4},{bb - 7} L{SIZE - wx - 4},{bb - 7}", 1.2, ' stroke-dasharray="4 3" stroke-opacity=".6"'))
    if rise == "high":
        out.append(_line(f"M{wx + 3},{bt + 16} L{SIZE - wx - 3},{bt + 16}", 1.2, ' stroke-opacity=".5"'))
    if pocket == "yes":
        y = crotch + 14
        for side in (1, -1):
            x0 = _x_at(oL, y) + 24
            x = x0 if side == 1 else SIZE - x0 - 46
            out.append(_group("pocket", [
                f'<path d="M{x:.1f},{y} L{x + 46:.1f},{y} L{x + 46:.1f},{y + 66} Q{x + 23:.1f},{y + 80} {x:.1f},{y + 66} Z" fill="#000000" fill-opacity=".1" stroke="{INK}" stroke-width="1.8"/>',
                _line(f"M{x:.1f},{y} L{x + 46:.1f},{y}", 3.0)]))  # fmt: skip
    return out


# --------------------------------------------------------------------------
# Joggers
# --------------------------------------------------------------------------

#: fit -> the left leg's outer half width at the hip, thigh, knee and calf.
JOG_FIT = {"slim": (118, 130, 142, 146), "regular": (120, 135, 149, 152),
           "relaxed": (124, 142, 158, 160), "oversized": (128, 150, 168, 169)}  # fmt: skip
#: rise -> the waistband's top and foot, its half width, and the crotch.
JOG_RISE = {"high": (28, 70, 92, 150), "mid": (30, 64, 98, 138)}
JOG_FOOT = 360
#: The top of an elastic cuff, and its outer and inner half width.
JOG_CUFF = (324, 142, 80)


def joggers(paint: str, fill: Fill, label: str | None, fit: str = "regular", cuff: str = "elastic",
            rise: str = "mid", pocket: str = "yes", cargo: str = "no") -> list[str]:  # fmt: skip
    """Sweat joggers: a drawstring waist, a leg whose width follows ``fit``, and either a ribbed
    elasticated cuff the leg gathers into or an open hem; ``cargo`` adds thigh pockets."""
    bt, bb, half, crotch = JOG_RISE[rise]
    wx = 200 - half
    hip, thigh, knee, calf = JOG_FIT[fit]
    elastic = cuff == "elastic"
    top, cuff_out, cuff_in = JOG_CUFF
    foot = top + 2 if elastic else JOG_FOOT
    oL: list[Pt] = [(wx, bb), (200 - hip, bb + 46), (200 - thigh, crotch + 26), (200 - knee, 250)]
    iL: list[Pt] = [(198, crotch), (184, crotch + 40), (154, 256)]
    if elastic:
        # The leg blouses over a snug rib cuff, narrower than the leg above it.
        oL += [(200 - calf, 300), (200 - cuff_out, foot)]
        iL += [(134, 302), (200 - cuff_in, foot)]
    else:
        oL += [(200 - calf, foot)]
        iL += [(128, foot)]
    out = [ground(366, 150), *_pair(f"hem-{cuff}", paint, oL, iL, bb)]
    for o, i in _sides(oL, iL):
        if elastic:
            out += _cuff(paint, o[-1][0], i[-1][0], top, JOG_FOOT)
        else:
            out.append(_hem_line(o, i, foot - 12))
    out += [_band(paint, bt, bb, wx, f"waistband-{rise}"), *_cords(bb, (bt + bb) / 2, 1.3)]
    if pocket == "yes":
        out += [_slant_pocket(1, wx, bb, oL, 84, 26), _slant_pocket(-1, wx, bb, oL, 84, 26)]
    if cargo == "yes":
        y = crotch + 40
        out += [_cargo_pocket(1, _x_at(oL, y), y, 54, 74), _cargo_pocket(-1, _x_at(oL, y), y, 54, 74)]
    return out


# --------------------------------------------------------------------------
# Shorts
# --------------------------------------------------------------------------

SHORT_STYLES = ("denim", "chino", "cargo", "tailored", "bermuda", "sweat")
#: length -> the waistband's top and foot, the crotch, the hem, and the half width of the waist, the
#: hip, the hem's outer and the hem's inner edge. A shorter pair is drawn wider for its height, so
#: every length fills the frame and the leg below the crotch still tells one from another.
SHORT_CUT = {
    "mini": (62, 94, 250, 316, 122, 150, 170, 14),
    "mid": (44, 80, 208, 336, 112, 142, 162, 16),
    "knee": (30, 68, 172, 358, 102, 130, 146, 18),
}


def shorts(paint: str, fill: Fill, label: str | None, length: str = "mid", style: str = "chino",
           pocket: str = "yes") -> list[str]:  # fmt: skip
    """Shorts at one of three lengths in one of :data:`SHORT_STYLES`: denim (rivets, a curved
    pocket), chino and tailored (belt loops, a fly; tailored adds pleats), cargo (belt loops and
    thigh patch pockets), bermuda (a turned-up knee hem) and sweat (an elastic drawstring waist)."""
    bt, bb, crotch, hem, half, hip, out_hem, in_hem = SHORT_CUT[length]
    sweat = style == "sweat"
    wx = 200 - half
    oL: list[Pt] = [(wx, bb), (200 - hip, bb + 62), (200 - out_hem, hem)]
    iL: list[Pt] = [(198, crotch), (200 - in_hem, hem)]
    out = [ground(hem + 8, out_hem - 4), *_pair(f"hem-{length}", paint, oL, iL, bb)]
    for o, i in _sides(oL, iL):
        if style in ("bermuda", "denim"):
            y0 = hem - 30
            d = f"M{_x_at(o, y0):.1f},{y0} L{_x_at(i, y0):.1f},{y0} L{i[-1][0]:.1f},{hem} L{o[-1][0]:.1f},{hem} Z"
            out += [_path(d, paint), _dark(d, 0.14)]
        else:
            out.append(_hem_line(o, i, hem - 12))
    out.append(_band(paint, bt, bb, wx, "waistband", ribs=sweat))
    if sweat:
        out += _cords(bb, (bt + bb) / 2, 1.3)
    else:
        fly = bb + (crotch - bb) * 0.66
        out += [_line(f"M200,{bb} L200,{fly:.1f}"), _line(f"M214,{bb} L214,{fly - 18:.1f} Q214,{fly:.1f} 200,{fly + 8:.1f}", 1.5),
                _circle(200, (bt + bb) / 2, 7, GOLD)]  # fmt: skip
        if style in ("chino", "cargo", "tailored", "bermuda"):
            for x in (wx + 14, 150, SIZE - 150, SIZE - wx - 14):
                out.append(_group("belt-loop", [f'<rect x="{x - 5}" y="{bt - 3}" width="10" height="{bb - bt + 9}" fill="none" stroke="{INK}" stroke-width="1.8"/>']))
        if style == "tailored":
            for x in (150, SIZE - 150):
                out.append(_line(f"M{x},{bb + 4} L{x - 2},{bb + 50}", 1.8))
            for o, i in _sides(oL, iL):
                x0, x1 = (o[0][0] + i[0][0]) / 2, (o[-1][0] + i[-1][0]) / 2
                out.append(_line(f"M{x0:.1f},{bb + 56} L{x1:.1f},{hem - 6}", 1.6, ' stroke-opacity=".5"'))
    if style == "cargo":
        y = hem - 122
        out += [_cargo_pocket(1, _x_at(oL, y), y, 58, 82), _cargo_pocket(-1, _x_at(oL, y), y, 58, 82)]
    if pocket == "yes" and style != "denim":
        out += [_slant_pocket(1, wx, bb, oL, 78, 26), _slant_pocket(-1, wx, bb, oL, 78, 26)]
    elif pocket == "yes":
        out += [_denim_pocket(1, wx, bb, oL), _denim_pocket(-1, wx, bb, oL)]
    return out


# --------------------------------------------------------------------------
# Cycling shorts
# --------------------------------------------------------------------------

#: length -> the top of the waistband, the crotch, the hem, and the half width of the waist, the hip,
#: the hem's outer and the hem's inner edge: closer to the leg than :data:`SHORT_CUT`.
CYCLE_CUT = {
    "mini": (52, 236, 322, 112, 146, 150, 14),
    "mid": (38, 200, 344, 102, 138, 140, 18),
    "knee": (28, 164, 360, 92, 128, 128, 20),
}
#: rise -> the depth of the waistband, and how far the crotch comes up.
CYCLE_RISE = {"high": (52, 0), "mid": (32, 14)}
GRIPPER = 30


def cycling_shorts(paint: str, fill: Fill, label: str | None, length: str = "mid",
                   rise: str = "high", pad: str = "no", pocket: str = "no") -> list[str]:  # fmt: skip
    """Close-fitting cycling shorts: a tube of a leg with a silicone gripper band at the hem,
    panel seams from the waist down each leg, and, when padded, the chamois pad outlined."""
    bt, crotch, hem, half, hip, out_hem, in_hem = CYCLE_CUT[length]
    deep, up = CYCLE_RISE[rise]
    bb, crotch, wx = bt + deep, crotch - up, 200 - half
    mid = (crotch + hem) / 2
    oL: list[Pt] = [(wx, bb), (200 - hip, bb + 60), (200 - out_hem - 4, mid), (200 - out_hem, hem)]
    iL: list[Pt] = [(198, crotch), (200 - in_hem * 0.7, mid), (200 - in_hem, hem)]
    out = [ground(hem + 6, out_hem), *_pair(f"hem-{length}", paint, oL, iL, bb)]
    for o, i in _sides(oL, iL):
        x0, x1 = sorted((o[-1][0], i[-1][0]))
        d = f"M{x0 - 2:.1f},{hem - GRIPPER} L{x1 + 1:.1f},{hem - GRIPPER} L{x1:.1f},{hem} L{x0:.1f},{hem} Z"
        out += [_path(d, paint), _dark(d, 0.26),
                _line(f"M{x0 + 4:.1f},{hem - GRIPPER / 2} L{x1 - 4:.1f},{hem - GRIPPER / 2}", 1.6, ' stroke-dasharray="5 4" stroke-opacity=".7"')]  # fmt: skip
    seam: list[Pt] = [(wx + 26, bb), (200 - hip + 40, bb + 70), (200 - out_hem + 38, mid), (200 - out_hem + 40, hem - GRIPPER)]
    for s in (seam, mirror(seam)):
        out.append(_line(f"M{_f(s[0])} {smooth(s)}", 1.8))
    out.append(_band(paint, bt, bb, wx, f"waistband-{rise}", ribs=False))
    out.append(_line(f"M{wx + 5},{bb - 8} L{SIZE - wx - 5},{bb - 8}", 1.3, ' stroke-dasharray="4 3" stroke-opacity=".6"'))
    if pocket == "yes":
        out += [_slant_pocket(1, wx, bb, oL, 72, 26), _slant_pocket(-1, wx, bb, oL, 72, 26)]
    if pad == "yes":
        y0, y1 = crotch - 74, crotch - 2
        out.append(_group("pad", [
            f'<path d="M156,{y0 + 10} Q200,{y0 - 22} 244,{y0 + 10} L248,{y1 - 16} Q200,{y1 + 22} 152,{y1 - 16} Z" fill="#ffffff" fill-opacity=".1" stroke="{INK}" stroke-width="2" stroke-dasharray="6 4"/>',
            _line(f"M168,{y0 + 18} L232,{y1 - 16} M232,{y0 + 18} L168,{y1 - 16} M200,{y0 - 4} L200,{y1 - 2}", 1.3, ' stroke-opacity=".4"')]))  # fmt: skip
    return out


# --------------------------------------------------------------------------
# Tracksuits
# --------------------------------------------------------------------------

#: fit -> how much wider than a slim one the leg is.
TRACK_FIT = {"slim": 0, "regular": 6, "relaxed": 12}
#: The jacket's own center line, left of the sheet's: the bottoms lie behind it on the right.
_JX = 146


def _jacket(paint: str, top: str) -> str:
    """The tracksuit jacket from the front: sleeves with rib cuffs, a rib hem, a zip, and a
    hood, a standing collar with a full zip, or a standing collar with a half zip."""

    def flip(pts: list[Pt]) -> list[Pt]:
        return [(2 * _JX - x, y) for x, y in pts]

    x = _JX
    parts: list[str] = []
    if top == "hooded":
        hood = f"M{x - 46},82 Q{x - 58},26 {x},28 Q{x + 58},26 {x + 46},82 Z"
        inside = f"M{x - 28},82 Q{x - 32},46 {x},46 Q{x + 32},46 {x + 28},82 Z"
        parts += [_path(hood, paint), _dark(hood, 0.14), _path(inside, INK, LW_DETAIL)]
    outer: list[Pt] = [(88, 76), (56, 104), (42, 170), (32, 232)]
    inner: list[Pt] = [(90, 124), (84, 150), (76, 200), (70, 240)]
    for left, right in ((outer, inner), (flip(inner), flip(outer))):
        d = f"M{_f(left[0])} {smooth(left)} L{_f(right[-1])} {smooth(right[::-1])} Z"
        parts += [_path(d, paint), *lit(edge(left), edge(right)), _line(d, LW),
                  *_cuff(paint, left[-1][0], right[-1][0], 230, 256)]  # fmt: skip
    body = f"M86,76 Q{x},96 {2 * x - 86},76 L{2 * x - 84},250 L84,250 Z"
    side: list[Pt] = [(86, 76), (85, 160), (84, 250)]
    parts += [_path(body, paint), *lit(edge(side), edge(flip(side))), _line(body, LW)]
    hem = f"M82,244 L{2 * x - 82},244 L{2 * x - 84},274 L84,274 Z"
    parts += [_path(hem, paint), _dark(hem, 0.16),
              _line(" ".join(f"M{r},249 L{r},269" for r in range(91, 2 * x - 86, 8)), 1.2, ' stroke-opacity=".5"')]  # fmt: skip
    collar = f"M{x - 34},66 L{x + 34},66 L{x + 36},94 L{x - 36},94 Z"
    pockets = f"M104,186 L98,236 M{2 * x - 104},186 L{2 * x - 98},236"
    if top == "hooded":
        parts += [_line(f"M{x},86 L{x},274", 2.6), _circle(x, 104, 5, GOLD), _line(pockets, 2.2),
                  _line(f"M{x - 18},84 Q{x - 24},112 {x - 20},140 M{x + 18},84 Q{x + 24},112 {x + 20},140", 2.6),
                  _circle(x - 20, 142, 4), _circle(x + 20, 142, 4)]  # fmt: skip
    elif top == "zip":
        parts += [_path(collar, paint), _dark(collar, 0.16), _line(f"M{x},66 L{x},274", 2.6),
                  _circle(x, 100, 5, GOLD), _line(pockets, 2.2)]  # fmt: skip
    else:
        pouch = f"M{x - 44},190 L{x + 44},190 L{x + 52},236 L{x - 52},236 Z"
        parts += [_path(collar, paint), _dark(collar, 0.16), _line(f"M{x},66 L{x},150", 2.6),
                  _circle(x, 100, 5, GOLD), _line(f"M{x},150 L{x - 8},160 L{x + 8},160 Z", 1.6),
                  _path(pouch, "none", 2.0), _line(f"M{x - 44},202 L{x + 44},202", 1.3, ' stroke-opacity=".5"')]  # fmt: skip
    return _group("piece", parts)


def _jogger_bottoms(paint: str, spread: float) -> str:
    """The matching bottoms, full length: a drawstring waist and tapered, cuffed legs."""
    wx = 146
    oL: list[Pt] = [(wx, 62), (132 - spread * 0.3, 110), (126 - spread, 180), (128 - spread, 250), (134 - spread * 0.7, 300), (142, 326)]
    iL: list[Pt] = [(198, 152), (196, 200), (192, 270), (188, 326)]
    parts = _pair("legs", paint, oL, iL, 62)
    for o, i in _sides(oL, iL):
        parts += _cuff(paint, o[-1][0], i[-1][0], 324, 360)
    return _group("piece", [*parts, _band(paint, 28, 62, wx, "waistband"), *_cords(62, 45)])


def _tee(paint: str, x: float, y: float) -> str:
    """The third piece, a short-sleeved tee laid over the corner of the set."""
    pts = [(0, 14), (22, 0), (32, 8), (46, 8), (56, 0), (78, 14), (66, 36), (56, 30), (56, 78), (22, 78), (22, 30), (12, 36)]
    k = 1.75
    d = "M" + " L".join(f"{x + a * k:.1f},{y + b * k:.1f}" for a, b in pts) + " Z"
    left: list[Pt] = [(x + 22 * k, y + 14), (x + 22 * k, y + 78 * k)]
    right: list[Pt] = [(x + 56 * k, y + 14), (x + 56 * k, y + 78 * k)]
    return _group("piece", [_path(d, paint), *lit(edge(left), edge(right)), _line(d, LW),
                            _line(f"M{x + 32 * k},{y + 8 * k} Q{x + 39 * k},{y + 20 * k} {x + 46 * k},{y + 8 * k}", 2.2)])  # fmt: skip


def tracksuit(paint: str, fill: Fill, label: str | None, top: str = "zip", pieces: str = "2",
              fit: str = "regular") -> list[str]:  # fmt: skip
    """A matching set shown together: the jacket (``top``: hooded, zip or half_zip) laid over its
    full-length bottoms (``fit`` sets the leg width) and, for three pieces, a tee on top of them."""
    three = int(pieces) == 3
    legs = f'<g transform="translate(90 0)">{_jogger_bottoms(paint, TRACK_FIT[fit])}</g>'
    jacket = f'<g transform="translate(0 {0 if three else 44})">{_jacket(paint, top)}</g>'
    return [ground(366, 150), legs, jacket, *([_tee(paint, 34, 216)] if three else [])]


# --------------------------------------------------------------------------
# Skirts
# --------------------------------------------------------------------------

SKIRT_SHAPES = ("a_line", "pleated", "pencil", "wrap", "tiered", "tennis")
#: length -> the waistband's top and foot, the hem, and the half width of the waist and of a flared
#: hem. A mini is wide for its height and a maxi is tall for its width, so each fills the frame.
SKIRT_CUT = {
    "mini": (62, 92, 318, 104, 158),
    "midi": (38, 70, 348, 84, 150),
    "maxi": (28, 58, 356, 72, 148),
}
#: length -> the half width of a pencil skirt at the waist, the hip and the hem.
PENCIL_CUT = {"mini": (112, 144, 136), "midi": (96, 126, 114), "maxi": (86, 114, 106)}
#: shape -> how much wider than an A-line its hem is.
SKIRT_FLARE = {"a_line": 0, "wrap": 0, "pleated": 4, "tennis": 4}


def _skirt_waist(paint: str, bt: float, bb: float, half: float) -> str:
    return _band(paint, bt, bb, 200 - half, "waistband", ribs=False)


def _panel(paint: str, top: float, bot: float, half_top: float, half_bot: float, frill: bool) -> str:
    """One skirt tier: a flared panel with a straight or a ruffled hem."""
    xl, xr = 200 - half_top, 200 + half_top
    hl, hr = 200 - half_bot, 200 + half_bot
    if frill:
        waves = 8
        step = (hr - hl) / waves
        hem = "".join(f" Q{hr - (k + 0.5) * step:.1f},{bot + 12:.1f} {hr - (k + 1) * step:.1f},{bot:.1f}" for k in range(waves))
    else:
        hem = f" Q200,{bot + 14:.1f} {hl:.1f},{bot:.1f}"
    return f"M{xl:.1f},{top:.1f} L{xr:.1f},{top:.1f} L{hr:.1f},{bot:.1f}{hem} Z"


def _flare(top: float, bot: float, half_top: float, half_bot: float) -> list[str]:
    """The light on a panel of :func:`_panel`, down its two sides."""
    side: list[Pt] = [(200 - half_top, top), (200 - half_bot, bot)]
    return lit(edge(side), edge(mirror(side)))


def _pencil(paint: str, length: str) -> list[str]:
    bt, bb, hem = SKIRT_CUT[length][:3]
    half, hip, foot = PENCIL_CUT[length]
    side: list[Pt] = [(200 - half, bb), (200 - hip, bb + (hem - bb) * 0.34), (200 - foot, hem)]
    d = f"M{_f(side[0])} {smooth(side)} Q200,{hem + 10} {200 + foot},{hem} {smooth(mirror(side)[::-1])} Z"
    return [
        _group(f"hem-{length}", [_path(d, paint)]), *lit(edge(side), edge(mirror(side))), _line(d, 3.4),
        _line(f"M200,{hem - 74} L200,{hem + 5}", 2.4),
        _line(f"M{200 - half * 0.42:.1f},{bb} L{200 - half * 0.38:.1f},{bb + 60} M{200 + half * 0.42:.1f},{bb} L{200 + half * 0.38:.1f},{bb + 60}", 1.8, ' stroke-opacity=".7"'),
        _skirt_waist(paint, bt, bb, half),
    ]  # fmt: skip


def _tiers(paint: str, length: str) -> list[str]:
    """Three ruffled tiers, the lowest behind, each gathered under the one above it."""
    bt, bb, hem, half, foot = SKIRT_CUT[length]
    span = hem - bb
    gaps = [bb, bb + span * 0.32, bb + span * 0.64, hem]
    wide = [half + (foot - half) * t for t in (0.0, 0.46, 0.76, 1.0)]
    out = []
    for k in (2, 1, 0):
        top, bot = gaps[k], gaps[k + 1] + (0 if k == 2 else 6)
        d = _panel(paint, top, bot, wide[k] - (4 if k else 0), wide[k + 1], True)
        fan = (wide[k + 1] - 8) / wide[k]
        reach = int(wide[k]) - 12
        gathers = " ".join(f"M{200 + dx:.1f},{top + 5:.1f} L{200 + dx * fan:.1f},{bot - 14:.1f}" for dx in range(-reach, reach + 1, 20))
        out.append(_group("tier", [_path(d, paint), *_flare(top, bot, wide[k], wide[k + 1]),
                                   _line(gathers, 1.4, ' stroke-opacity=".4"'), _line(d, LW)]))  # fmt: skip
    return [*out, _skirt_waist(paint, bt, bb, half)]


def _pleats(length: str, foot: float) -> list[str]:
    """Knife pleats from the waistband to the hem, every other one in the shade of the next."""
    _, bb, hem, half, _ = SKIRT_CUT[length]
    n = 15
    xs = [(200 - half + 2 * half * k / n, 200 - foot + 2 * foot * k / n) for k in range(n + 1)]
    out = []
    for k in range(1, n):
        (x0, x1), (n0, n1) = xs[k], xs[k + 1]
        out.append(_line(f"M{x0:.1f},{bb + 2} L{x1:.1f},{hem - 3}", 1.6, ' stroke-opacity=".6"'))
        if k % 2:
            out.append(_dark(f"M{x0:.1f},{bb} L{n0:.1f},{bb} L{n1:.1f},{hem - 2} L{x1:.1f},{hem - 2} Z", 0.09))
    return out


def _wrap(paint: str, length: str, foot: float) -> list[str]:
    """The overlap of a wrap skirt, its edge from the waist to the hem."""
    _, bb, hem, half, _ = SKIRT_CUT[length]
    # The overlap's lower edge follows the hem curve (the sub-curve of the hem's own quadratic).
    t = (1 - 0.55) / 2
    tip = f"{200 + foot * 0.55:.1f},{hem + 28 * t * (1 - t):.1f}"
    flap = f"M{200 - half},{bb} L{200 + half * 0.5:.1f},{bb} L{tip} Q{200 - t * foot:.1f},{hem + 14 * (1 - t):.1f} {200 - foot:.1f},{hem} Z"
    left: list[Pt] = [(200 - half, bb), (200 - foot, hem)]
    right: list[Pt] = [(200 + half * 0.5, bb), (200 + foot * 0.55, hem)]
    fallen = f"M{200 + half * 0.5:.1f},{bb} L{200 + foot * 0.55:.1f},{hem} l14,-1 L{200 + half * 0.5 + 8:.1f},{bb} Z"
    return [_dark(fallen, 0.2), _path(flap, paint), *lit(edge(left), edge(right)), _line(flap, LW),
            fold(f"M{200 + half * 0.3:.1f},{bb + 8} Q{200 + half * 0.1:.1f},{bb + 60} {200 + half * 0.3:.1f},{bb + 120}")]  # fmt: skip


def skirt(paint: str, fill: Fill, label: str | None, shape: str = "a_line", hem: str = "midi") -> list[str]:
    """A skirt in one of :data:`SKIRT_SHAPES` at mini, midi or maxi length: an A-line flare,
    knife pleats, a straight pencil with a slit, a wrap with an overlap and a tie, three
    ruffled tiers, or a short pleated tennis skirt."""
    length = "mini" if shape == "tennis" else hem
    bt, bb, foot_y, half, foot = SKIRT_CUT[length]
    shadow = ground(foot_y + 12, foot - 18)
    if shape == "pencil":
        return [shadow, *_pencil(paint, hem)]
    if shape == "tiered":
        return [shadow, *_tiers(paint, hem)]
    foot += SKIRT_FLARE[shape]
    d = _panel(paint, bb, foot_y, half, foot, False)
    out = [shadow, _group(f"hem-{hem}", [_path(d, paint)]), *_flare(bb, foot_y, half, foot), _line(d, 3.4)]
    if shape in ("pleated", "tennis"):
        out += _pleats(length, foot)
    else:
        out += [fold(f"M{200 + dx * half:.1f},{bb + 40} Q{200 + dx * (half + 14):.1f},{(bb + foot_y) / 2} {200 + dx * foot:.1f},{foot_y - 8}") for dx in (-0.55, 0.12, 0.6)]
    if shape == "wrap":
        out += _wrap(paint, length, foot)
    out.append(_skirt_waist(paint, bt, bb, half))
    if shape == "wrap":
        x, y = 200 + half * 0.5, (bt + bb) / 2
        out += [_line(f"M{x:.1f},{y} Q{x + 20:.1f},{y + 44} {x + 8:.1f},{y + 88} M{x:.1f},{y} Q{x - 16:.1f},{y + 46} {x - 12:.1f},{y + 92}", 3.6),
                _circle(x, y, 10, "#ffffff", 1.8)]  # fmt: skip
    if shape == "tennis":
        out += [_line(f"M{200 - half + 4},{bt + 10} L{200 + half - 4},{bt + 10}", 1.8, ' stroke-opacity=".6"'),
                _line(f"M{200 - foot + 8:.1f},{foot_y - 18} Q200,{foot_y - 4} {200 + foot - 8:.1f},{foot_y - 18}", 2.4)]  # fmt: skip
    return out


SHAPES = {"leggings": leggings, "joggers": joggers, "shorts": shorts,
          "cycling_shorts": cycling_shorts, "tracksuit": tracksuit, "skirt": skirt}  # fmt: skip
register(SHAPES)
