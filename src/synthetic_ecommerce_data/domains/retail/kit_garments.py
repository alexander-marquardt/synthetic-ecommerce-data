"""Parametric legwear and tops for the retail drawing kit (prototype, round 2).

Two shapes, each driven by ``params`` so one function draws a whole family:

* ``trousers(fit=..., rise=..., style=..., waist=...)``: one silhouette per
  leg fit (skinny ... cigarette), built from a profile of the left leg's
  outer and inner seam at the hip, thigh, knee, calf and hem, splined and
  mirrored. The rise moves the waistband up or down above a fixed crotch.
* ``top(neckline=..., sleeve=..., kind=...)``: a body, a neckline cut with
  the garment's inside showing through it, and one of four sleeve lengths.
  ``kind`` adds a knit's rib bands (jumper) or a button placket (cardigan).

Round 1's ``jeans_straight`` and ``jeans_bootcut`` names are kept as aliases.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    SIZE,
    Fill,
    _line,
    _path,
    _shade,
    _tint,
    register,
)

Pt = tuple[float, float]


def _f(p: Pt) -> str:
    return f"{p[0]:.1f},{p[1]:.1f}"


def smooth(points: list[Pt]) -> str:
    """A Catmull-Rom spline through ``points`` as cubic segments.

    The pen must already stand on ``points[0]``; no ``M`` is emitted.
    """
    pts = [points[0], *points, points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(f"C{_f(c1)} {_f(c2)} {_f(p2)}")
    return " ".join(out)


def mirror(points: list[Pt]) -> list[Pt]:
    return [(SIZE - x, y) for x, y in points]


def _x_at(points: list[Pt], y: float) -> float:
    """The x of the polyline ``points`` (top to bottom) at height ``y``."""
    for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
        if y1 <= y <= y2 and y2 > y1:
            return x1 + (x2 - x1) * (y - y1) / (y2 - y1)
    return points[-1][0] if y > points[-1][1] else points[0][0]


def _lerp(a: Pt, b: Pt, t: float) -> Pt:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _inside_color(fill: Fill) -> str:
    """The garment's inside: a shade of a light color, a tint of a dark one."""
    r, g, b = (int(fill.base[i : i + 2], 16) for i in (1, 3, 5))
    light = (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.4
    return _shade(fill.base, 0.35) if light else _tint(fill.base, 0.4)


def _dark(d: str, opacity: float = 0.22) -> str:
    """A shadow laid over a painted area, so pattern fills shade too."""
    return f'<path d="{d}" fill="#000000" fill-opacity="{opacity:g}" stroke="none"/>'


# --------------------------------------------------------------------------
# Legwear
# --------------------------------------------------------------------------

HEM_Y = 360
#: rise -> (waistband top, waistband bottom, waist x of the left side, crotch)
RISES = {"high": (28, 66, 114, 144), "mid": (30, 60, 110, 126), "low": (32, 58, 104, 110)}

#: fit -> outer x at the hip, then (outer x, inner x) of the LEFT leg at the thigh, knee, calf and
#: hem. The right leg is the mirror image. The legs are laid apart (#1189), so a slim leg keeps its
#: width and the pair still spans the frame. ``hem_y`` ends a shorter fit above :data:`HEM_Y`; its
#: legs are laid wider, so the shorter pair still fills its picture.
FITS: dict[str, dict] = {
    # Skinny hugs the leg to a narrow ankle with a wide gap between the legs;
    # slim tapers only a little and stays close to straight below the knee.
    "skinny": {"hip": 92, "legs": [(74, 191), (55, 153), (44, 132), (36, 112)]},
    "slim": {"hip": 94, "legs": [(78, 192), (65, 183), (60, 172), (54, 160)]},
    "straight": {"hip": 94, "legs": [(76, 194), (66, 186), (60, 180), (56, 176)]},
    # Bootcut runs straight to the knee, then opens a little: no pinch at the knee.
    "bootcut": {"hip": 95, "legs": [(80, 192), (72, 180), (63, 179), (48, 181)]},
    "flared": {"hip": 92, "legs": [(76, 191), (74, 172), (56, 178), (32, 190)]},
    "wide_leg": {"hip": 88, "legs": [(68, 195), (58, 193), (51, 192), (46, 191)]},
    "barrel": {"hip": 90, "legs": [(64, 193), (38, 170), (44, 156), (74, 154)]},
    "balloon": {"hip": 86, "legs": [(60, 195), (42, 186), (46, 178), (78, 158)], "gathered": True},
    "carrot": {"hip": 76, "legs": [(58, 194), (54, 174), (54, 156), (56, 140)], "pleats": True},
    "cigarette": {"hip": 92, "legs": [(73, 194), (61, 181), (54, 173), (49, 165)], "hem_y": 310},
    # Tapered: room at the thigh, narrowing steadily to the ankle.
    "tapered": {"hip": 92, "legs": [(70, 194), (60, 178), (56, 163), (54, 147)]},
    # Relaxed: loose and straight from the hip, a wide hem.
    "relaxed": {"hip": 90, "legs": [(72, 195), (65, 188), (60, 184), (56, 180)]},
    # Mom: roomy hip and thigh, a gentle taper to an ankle-length hem.
    "mom": {"hip": 86, "legs": [(66, 194), (61, 179), (58, 168), (56, 156)], "hem_y": 338},
    # Boyfriend: slouchy and a little tapered, the hem rolled up.
    "boyfriend": {"hip": 90, "legs": [(72, 194), (65, 184), (61, 176), (58, 168)], "cuff": True},
    # Kick flare: slim to the calf, then a small flare at a cropped hem.
    "kick_flare": {"hip": 92, "legs": [(76, 191), (66, 175), (56, 173), (42, 179)], "hem_y": 330},
    # Super skinny: narrower than skinny at every point, down to a sprayed-on ankle.
    "super_skinny": {"hip": 94, "legs": [(75, 190), (54, 149), (44, 126), (36, 105)]},
    # Jegging: skinny through the leg, cut at the ankle bone.
    "jegging": {"hip": 91, "legs": [(70, 193), (49, 157), (38, 134), (30, 114)], "hem_y": 346},
    # Baggy: the widest straight leg, the hem stacked on the shoe.
    "baggy": {"hip": 82, "legs": [(60, 196), (50, 194), (44, 193), (40, 192)], "cuff": True},
    # Culotte: wide from the hip, cropped at mid calf.
    "culotte": {"hip": 84, "legs": [(62, 195), (48, 193), (40, 192), (34, 191)], "hem_y": 290},
    # Athletic: room at the seat and thigh, then a steep taper to the ankle.
    "athletic": {"hip": 80, "legs": [(56, 194), (52, 172), (49, 154), (47, 138)]},
    # Cropped: a straight leg that stops above the ankle.
    "cropped": {"hip": 92, "legs": [(73, 194), (64, 185), (58, 180), (53, 177)], "hem_y": 318},
}


def _leg_outline(fit: str, rise: str) -> tuple[list[Pt], list[Pt]]:
    """The left leg's outer seam (waist to hem) and inner seam (crotch to hem)."""
    _, bb, wx, crotch = RISES[rise]
    spec = FITS[fit]
    hem = spec.get("hem_y", HEM_Y)
    thigh, hip_y = crotch + 32, bb + (crotch - bb) * 0.6
    ys = [thigh, thigh + (hem - thigh) * 0.4, thigh + (hem - thigh) * 0.71, hem]
    # A hip much wider than the waistband (carrot, balloon) would leave the
    # band's corner at a sharp angle; an easing point lets the seam leave the
    # band almost vertically and swell out below it.
    flare = wx - spec["hip"]
    ease = [(wx - 0.08 * flare, bb + 0.35 * (hip_y - bb))]
    outer = [
        (wx, bb),
        *ease,
        (spec["hip"], hip_y),
        *[(o, y) for (o, _), y in zip(spec["legs"], ys, strict=True)],
    ]
    inner = [(198, crotch), *[(i, y) for (_, i), y in zip(spec["legs"], ys, strict=True)]]
    return outer, inner


def trousers(paint: str, fill: Fill, label: str | None, **params: str) -> list[str]:
    """Jeans or tailored trousers (:func:`trouser_figure`) lying on their ground shadow."""
    from synthetic_ecommerce_data.domains.retail.garment_light import (
        ground,  # deferred: garment_light imports this module
    )

    hem = FITS[params.get("fit", "straight")].get("hem_y", HEM_Y)
    return [ground(hem + 6, 175), *trouser_figure(paint, fill, **params)]


def trouser_figure(
    paint: str,
    fill: Fill,
    fit: str = "straight",
    rise: str = "mid",
    style: str = "jeans",
    waist: str = "standard",
    cargo: str = "",
) -> list[str]:
    """Jeans or tailored trousers in one of :data:`FITS`, at one of :data:`RISES`.

    ``style`` is ``jeans`` (rivets, coin pocket, J-stitch) or ``tailored``
    (slant pockets, pressed creases). ``waist="elasticated"`` swaps the fly and
    button for a gathered band and a drawstring. ``cargo="yes"`` adds a flapped
    patch pocket on each outer thigh (gen#447: cargo trousers show their pockets).
    """
    from synthetic_ecommerce_data.domains.retail import (
        kit_lowerbody as lower,  # deferred: kit_lowerbody imports this module
    )

    bt, bb, wx, _ = RISES[rise]
    spec = FITS[fit]
    oL, iL = _leg_outline(fit, rise)
    crotch, elastic, jeans = iL[0][1], waist == "elasticated", style == "jeans"
    out = lower._pair("legs", paint, oL, iL, bb)
    for o, i in lower._sides(oL, iL):
        out += _hem(spec, paint, o, i)

    out.append(lower._band(paint, bt, bb, wx, "waistband", ribs=elastic))
    if elastic:
        out += lower._cords(bb, (bt + bb) / 2, 1.3)
    else:
        out += _fly(bt, bb, wx, crotch, "#d6b56a" if jeans else _shade(fill.base, 0.45))
    for side in (1, -1):
        out.append(
            lower._denim_pocket(side, wx, bb, oL)
            if jeans
            else lower._slant_pocket(side, wx, bb, oL, 70, 24)
        )
    if jeans and not elastic:
        cx = SIZE - wx - 46
        out.append(_line(f"M{cx},{bb} L{cx},{bb + 26} L{cx + 24},{bb + 26} L{cx + 24},{bb}", 1.2))
    if cargo == "yes":
        top = crotch + 44
        out += [lower._cargo_pocket(side, _x_at(oL, top), top, 52, 76) for side in (1, -1)]
    return [*out, *_fit_cues(fit, style, wx, bb, oL, iL)]


def _hem(spec: dict, paint: str, o: list[Pt], i: list[Pt]) -> list[str]:
    """The foot of one leg: a gathered rib, a turned-up cuff or a stitch line."""
    from synthetic_ecommerce_data.domains.retail import (
        kit_lowerbody as lower,  # deferred: kit_lowerbody imports this module
    )

    hem = o[-1][1]
    y0 = hem - 26
    if spec.get("gathered"):
        return lower._cuff(paint, o[-1][0], i[-1][0], y0, hem)
    if not spec.get("cuff"):
        return [lower._hem_line(o, i, hem - 12)]
    d = f"M{_x_at(o, y0):.1f},{y0} L{_x_at(i, y0):.1f},{y0} L{i[-1][0]:.1f},{hem} L{o[-1][0]:.1f},{hem} Z"
    return [_path(d, paint), _dark(d, 0.15), lower._hem_line(o, i, hem - 7)]


def _fly(bt: float, bb: float, wx: float, crotch: float, button: str) -> list[str]:
    """The fly's J-stitch, the button on the waistband and its belt loops."""
    foot = bb + (crotch - bb) * 0.7
    return [
        _line(f"M214,{bb} L214,{foot - 16:.1f} Q214,{foot:.1f} 200,{foot + 7:.1f}", 1.5),
        *[
            f'<rect x="{x - 5}" y="{bt - 3}" width="10" height="{bb - bt + 9}" fill="none" stroke="{INK}" stroke-width="1.8"/>'
            for x in (wx + 20, SIZE - wx - 20)
        ],
        f'<circle cx="200" cy="{(bt + bb) / 2:g}" r="7" fill="{button}" stroke="{INK}" stroke-width="1.4"/>',
    ]


def _fit_cues(
    fit: str, style: str, wx: float, bb: float, oL: list[Pt], iL: list[Pt]
) -> list[str]:
    """What tells a fit apart beside its outline: pleats (carrot), a pressed crease (tailored), a
    curved front seam (barrel) and drape folds (balloon)."""
    out = []
    if FITS[fit].get("pleats"):
        for x in (wx + 36, wx + 52):
            out.append(
                _line(f"M{x},{bb} L{x - 4},{bb + 54} M{SIZE - x},{bb} L{SIZE - x + 4},{bb + 54}", 1.8)
            )
    if style == "tailored" or fit == "barrel":
        mid = [
            ((a[0] + b[0]) / 2, a[1]) for a, b in zip(oL[-4:], iL[-4:], strict=True)
        ]  # thigh, knee, calf, hem
        top = (_x_at(oL, bb + 40) / 2 + 100, bb + 40)
        dash = ' stroke-dasharray="5 4"' if fit == "barrel" else ' stroke-opacity=".5"'
        for pts in ([top, *mid], mirror([top, *mid])):
            out.append(_line(f"M{_f(pts[0])} {smooth(pts)}", 1.6, dash))
    if fit == "balloon":
        for x0 in (88, 138):
            crease: list[Pt] = [(x0, 206), (x0 - 20, 262), (x0 + 4, 322)]
            for pts in (crease, mirror(crease)):
                out.append(_line(f"M{_f(pts[0])} {smooth(pts)}", 1.6, ' stroke-opacity=".5"'))
    return out


def _polo_collar(paint: str) -> list[str]:
    """A polo's folded collar, its placket and its two buttons."""
    flap = "M172,58 L202,104 L184,120 L150,84 Z"
    placket = "M193,104 L207,104 L207,196 L193,196 Z"
    return [
        _path(placket, paint, LW_DETAIL),
        _dark(placket, 0.1),
        *[
            f'<circle cx="200" cy="{y}" r="3.6" fill="#ffffff" stroke="{INK}" stroke-width="1.2"/>'
            for y in (128, 160)
        ],
        *[_path(f, paint, LW_DETAIL) for f in (flap, _mirror_path(flap))],
        _dark(flap, 0.12),
        _dark(_mirror_path(flap), 0.12),
    ]


def _mirror_path(d: str) -> str:
    """The absolute ``M/L ... Z`` path ``d`` reflected about the sheet's center line."""
    pts = [tuple(map(float, p.strip("MLZ ").split(","))) for p in d.split() if "," in p]
    return _poly([(SIZE - x, y) for x, y in pts])


def shirt_dress(paint: str, fill: Fill, label: str | None, features: str = "") -> list[str]:
    """A shirt dress: a pointed collar, short sleeves, a buttoned placket to the hem and a belt at
    the waist (gen#447: it is not the strappy sundress ``dress`` draws), with the pattern and
    construction ``features`` its title names (:mod:`dress_features`, gen#922). Its placket and
    belt are marked as the button front and the belt a title may name."""
    from synthetic_ecommerce_data.domains.retail import (
        dress_body,  # deferred: dress_body draws with this kit
    )

    return dress_body.shirt_dress(paint, fill, features)


def _fit_alias(fit: str):
    def draw(paint: str, fill: Fill, label: str | None, **params) -> list[str]:
        return trousers(paint, fill, label, fit=fit, **params)

    return draw


# --------------------------------------------------------------------------
# Tops
# --------------------------------------------------------------------------

SHOULDER: Pt = (124, 88)
UNDERARM: Pt = (112, 164)
HEM_L: Pt = (110, 348)

#: neckline -> (left neck point, front cut from the right neck point back to
#: the left one, rib band drawn just outside the cut)
NECKLINES = {
    "crew": ((168, 72), "Q200,108 168,72", "M161,76 Q200,120 239,76"),
    "v_neck": ((170, 72), "L200,148 L170,72", "M162,76 L200,162 L238,76"),
    "boat": ((144, 80), "Q200,98 144,80", "M138,87 Q200,108 262,87"),
    "scoop": ((160, 72), "C240,166 160,166 160,72", "M152,76 C152,180 248,180 248,76"),
    "square": ((156, 72), "L244,130 L156,130 L156,72", "M146,74 L146,142 L254,142 L254,74"),
    "roll_neck": ((172, 76), "Q200,88 172,76", ""),
    # A halter rises to a narrow neck over bare shoulders, a cowl drapes in two folds (gen#181).
    "halter": ((184, 58), "Q200,70 184,58", "M180,62 Q200,76 220,62"),
    "cowl": ((164, 72), "Q200,124 164,72", "M158,78 Q200,138 242,78 M168,92 Q200,130 232,92"),
    # A polo's opening: a short placket slit under the collar.
    "polo": ((176, 72), "L200,112 L176,72", "M170,76 L200,124 L230,76"),
}
#: Deeper cuts a cardigan opens to.
CARDIGAN_NECKS = {
    "v_neck": ((170, 72), "L200,196 L170,72", "M162,76 L200,210 L238,76"),
}

#: sleeve -> polygon of the LEFT sleeve: shoulder, cuff outer, cuff inner, underarm
SLEEVES = {
    "short": [SHOULDER, (68, 142), (96, 176), (112, 160)],
    "three_quarter": [SHOULDER, (86, 114), (68, 262), (104, 268), (114, 170)],
    "long": [SHOULDER, (84, 114), (60, 330), (98, 336), (114, 170)],
}


def _cuff(poly: list[Pt], depth: float) -> list[Pt]:
    """The band at a sleeve's end, ``depth`` of the way back up the sleeve."""
    if len(poly) == 4:  # short: the shoulder is the top of the outer edge
        o_top, o_end, i_end, i_top = poly
    else:
        _, o_top, o_end, i_end, i_top = poly
    return [_lerp(o_end, o_top, depth), o_end, i_end, _lerp(i_end, i_top, depth)]


def _poly(points: list[Pt]) -> str:
    return "M" + " L".join(_f(p) for p in points) + " Z"


def top(
    paint: str,
    fill: Fill,
    label: str | None,
    neckline: str = "crew",
    sleeve: str = "short",
    kind: str = "tee",
) -> list[str]:
    """A tee, jumper or cardigan with a visible neckline and sleeve length.

    ``neckline`` is one of :data:`NECKLINES`; ``sleeve`` is ``sleeveless``,
    ``short``, ``three_quarter`` or ``long``; ``kind`` is ``tee``, ``jumper``,
    ``cardigan`` or ``polo`` (a folded collar over a two-button placket, gen#447).
    """
    necks = CARDIGAN_NECKS if kind == "cardigan" and neckline in CARDIGAN_NECKS else NECKLINES
    (nx, ny), cut, band = necks[neckline]
    knit = kind in ("jumper", "cardigan")
    out: list[str] = []

    # Sleeves sit behind the body.
    if sleeve != "sleeveless":
        poly = SLEEVES[sleeve]
        for pts in (poly, mirror(poly)):
            out.append(_path(_poly(pts), paint))
            cuff = _cuff(pts, 0.1 if sleeve == "long" else 0.16)
            if knit or sleeve == "long":
                out += [_path(_poly(cuff), paint, LW_DETAIL), _dark(_poly(cuff), 0.12)]
                if knit:
                    ribs = " ".join(
                        f"M{_f(_lerp(cuff[0], cuff[3], t))} L{_f(_lerp(cuff[1], cuff[2], t))}"
                        for t in (0.2, 0.4, 0.6, 0.8)
                    )
                    out.append(_line(ribs, 1.0, ' stroke-opacity=".5"'))
            else:
                out.append(_line(f"M{_f(cuff[0])} L{_f(cuff[3])}", 1.2, ' stroke-dasharray="4 3"'))

    # Body: left neck point, shoulder, armhole, side, hem, and back up.
    sx, sy = SHOULDER
    ux, uy = UNDERARM
    hx, hy = HEM_L
    if sleeve == "sleeveless":
        sx, sy = (146, 82)
        arm_l = f"L{sx},{sy} Q{sx - 4},{uy - 14} {ux - 2},{uy + 2}"
        arm_r = f"L{SIZE - ux + 2},{uy + 2} Q{SIZE - sx + 4},{uy - 14} {SIZE - sx},{sy}"
    else:
        arm_l = f"L{sx},{sy} L{ux},{uy}"
        arm_r = f"L{SIZE - ux},{uy} L{SIZE - sx},{sy}"
    body = f"M{nx},{ny} {arm_l} L{hx},{hy} L{SIZE - hx},{hy} {arm_r} L{SIZE - nx},{ny} {cut} Z"
    out.append(_path(body, paint))
    if sleeve == "sleeveless":
        out.append(
            _line(
                f"M{sx + 7},{sy + 2} Q{sx + 3},{uy - 8} {ux + 6},{uy + 4}",
                1.2,
                ' stroke-dasharray="4 3"',
            )
        )
        out.append(
            _line(
                f"M{SIZE - sx - 7},{sy + 2} Q{SIZE - sx - 3},{uy - 8} {SIZE - ux - 6},{uy + 4}",
                1.2,
                ' stroke-dasharray="4 3"',
            )
        )

    # The garment's inside, seen through the neckline, and its rib band.
    if neckline != "roll_neck":
        inside = f"M{nx},{ny} Q200,{ny + 10} {SIZE - nx},{ny} {cut} Z"
        out.append(_path(inside, _inside_color(fill), LW_DETAIL))
        if neckline == "square":
            # A solid binding round the square cut, so its corners read even
            # on a busy print: the print's own accent color, or the base on a solid.
            trim = fill.base if fill.pattern == "solid" else fill.accent
            binding = f"{band} L{SIZE - nx},{ny} {cut} Z"
            out += [_path(binding, trim, LW_DETAIL), _dark(binding, 0.08)]
        else:
            out.append(_line(band, 2.0 if knit else 1.4))
    else:
        collar = "M168,84 L170,30 Q200,22 230,30 L232,84 Q200,94 168,84 Z"
        out += [
            _path(collar, paint),
            _dark("M170,30 Q200,22 230,30 L231,54 Q200,46 169,54 Z", 0.12),
            _line("M169,54 Q200,46 231,54", 1.6),
            _line(
                " ".join(
                    f"M{x},{58 + abs(x - 200) * 0.05:.1f} L{x},{84 + (2 if x == 200 else 0)}"
                    for x in range(176, 228, 8)
                ),
                1.0,
                ' stroke-opacity=".45"',
            ),
        ]

    if kind == "polo":
        out += _polo_collar(paint)

    # Hem: a stitched hem on a tee, a rib band on a knit.
    if knit:
        rib = f"M{hx + 1},{hy - 26} L{SIZE - hx - 1},{hy - 26} L{SIZE - hx},{hy} L{hx},{hy} Z"
        out += [_path(rib, paint, LW_DETAIL), _dark(rib, 0.12)]
        out.append(
            _line(
                " ".join(f"M{x},{hy - 23} L{x},{hy - 3}" for x in range(hx + 8, SIZE - hx - 4, 8)),
                1.0,
                ' stroke-opacity=".45"',
            )
        )
    else:
        out.append(_line(f"M{hx},{hy - 10} L{SIZE - hx},{hy - 10}", 1.2, ' stroke-dasharray="4 3"'))

    if kind == "cardigan":
        top_y = {"v_neck": 196, "crew": 104}.get(neckline, 110)
        out += [
            _path(f"M193,{top_y} L193,{hy} L207,{hy} L207,{top_y} Z", paint, LW_DETAIL),
            _dark(f"M193,{top_y} L193,{hy} L207,{hy} L207,{top_y} Z", 0.1),
            *[
                f'<circle cx="200" cy="{y:.0f}" r="4.6" fill="{_tint(fill.accent, 0.1)}" stroke="{INK}" stroke-width="1.2"/>'
                for y in [top_y + 14 + k * (hy - 40 - top_y - 14) / 4 for k in range(5)]
            ],
            *[
                _path(_poly(p), paint, LW_DETAIL)
                for p in (
                    [(128, 250), (172, 250), (172, 296), (128, 296)],
                    mirror([(128, 250), (172, 250), (172, 296), (128, 296)]),
                )
            ],
        ]
    return out


register(
    {
        "trousers": trousers,
        "top": top,
        "shirt_dress": shirt_dress,
        "jeans_straight": _fit_alias("straight"),
        "jeans_bootcut": _fit_alias("bootcut"),
    },
    {"top": 6},
)

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    kit_outerwear,  # noqa: E402,F401 -- registers bomber_jacket and puffer_jacket (gen#447)
)
