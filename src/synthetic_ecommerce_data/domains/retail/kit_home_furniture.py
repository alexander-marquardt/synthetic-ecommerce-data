"""Own-kind shapes for the home furniture the kit could not draw (gen#1022, slice 1).

Bar stools, desks, office chairs, TV stands and kitchen islands, each a drawing in the kit's house
style with the record's fill (its finish: a wood tone, a paint, a fabric) on the main surface. A
bar stool, an office chair and a TV stand are seen from in front and a little above, lit from the
left, on a ground shadow, so each fills half the product area (gen#1372); a desk and a kitchen
island are flat front drawings. Each is drawn from the attributes a record states: the variant axis that changes how the
piece looks is a param, so two products that differ on it draw differently, and the drawn count of
drawers, doors or shelves is the stated count.

=================  ==============================================  ==========================
shape              draws                                           params
=================  ==============================================  ==========================
bar_stool          a stool at counter or bar height, its seat,     height, back, seat, base
                   its back and its base
desk               a desk top over its legs, a drawer pedestal     outline, drawers, legs
                   (one front per drawer), an L-shaped return
office_chair       a swivel chair: back, seat, arms, its base      back, cover, arms, base
tv_stand           a low media unit: one front per door, an open   doors, shelves, legs
                   bay with one board per shelf
kitchen_island     a worktop over a run of drawers and doors       doors, drawers, top, wheels
=================  ==============================================  ==========================

:data:`PARAMS` is each shape's table of params and the values it draws; any other value is refused
with a ``ValueError`` naming the param. Every value is a string, as a style row's ``params`` carry
it. A White piece reads white (gen#226): no body is shaded far toward black, and the metal parts
(legs, castors, gas lifts) are drawn in the kit's metal.

These shapes draw no generator product yet: gen#1022's later slices add the public draw call and
the products that use them.
"""

# ruff: noqa: E501 -- param tables and SVG path literals read better whole than wrapped.

from __future__ import annotations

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
from synthetic_ecommerce_data.domains.retail.kit_furniture import (
    METAL,
    _bar,
    _dim,
    _drawer_fronts,
    _front,
    _grain,
    _knob,
    _legs,
    _lit,
    _quad,
    _rect,
    _veins,
)

#: Each shape's params and the values it draws, in the order a picker would list them.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "bar_stool": {"seat_height": ("counter", "bar"), "back": ("none", "low", "full"), "seat": ("round", "square"), "base": ("four_leg", "pedestal", "sled")},
    "desk": {"outline": ("rectangular", "l_shaped"), "drawers": ("0", "1", "2", "3", "4"), "legs": ("straight", "panel", "hairpin")},
    "office_chair": {"back": ("mid", "high"), "cover": ("mesh", "fabric"), "arms": ("yes", "no"), "base": ("castor", "sled")},
    "tv_stand": {"doors": ("0", "1", "2", "3", "4"), "shelves": ("0", "1", "2", "3"), "legs": ("short", "plinth", "hairpin")},
    "kitchen_island": {"doors": ("0", "1", "2", "3", "4"), "drawers": ("0", "1", "2", "3"), "top": ("wood", "marble_effect", "steel"), "wheels": ("no", "yes")},
}  # fmt: skip

FLOOR = 352
#: A kitchen island's worktop, by its ``top`` (the worktop is not the body's color).
WORKTOPS = {"wood": "#c8a06a", "marble_effect": "#ece9e4", "steel": "#c9ccd1"}


def _valid(shape: str, **given: str) -> None:
    """Refuse a value the shape does not draw, naming the param."""
    for key, value in given.items():
        if value not in PARAMS[shape][key]:
            raise ValueError(f"unknown {shape} {key} {value!r}; one of {PARAMS[shape][key]}")


def _group(cls: str, parts: list[str]) -> list[str]:
    return [f'<g class="{cls}">', *parts, "</g>"]


def _slab(x: float, y: float, w: float, h: float, paint: str) -> str:
    """A top seen a little from above: its front edge, a lip proud of the body."""
    return _path(f"M{x:.1f},{y:.1f} L{x + w:.1f},{y:.1f} L{x + w:.1f},{y + h:.1f} L{x:.1f},{y + h:.1f} Z", paint, LW_DETAIL)


#: A bar stool's seat: its half-width, and the half-height of its top seen from above, by back
#: (a backless stool is seen from higher up, so its top reads as a surface: gen#1372).
STOOL_SEAT = {"none": (150.0, 74.0), "low": (146.0, 54.0), "full": (140.0, 48.0)}
#: Where a stool's seat stands, by its back and its ``seat_height`` (a bar seat 32 units higher).
STOOL_Y = {"none": 104.0, "low": 150.0, "full": 196.0}
#: Where a stool's back starts, whatever its height: the top of the product area.
STOOL_BACK_TOP = 34.0


def _stool_top(seat: str, sy: float, rx: float, ry: float, paint: str) -> list[str]:
    """A stool's seat from above its front edge: its cushion edge, its top, lit from the left."""
    if seat == "round":
        cy = ry * 0.75
        edge = f'<rect class="seat" x="{200 - rx:.1f}" y="{sy - cy:.1f}" width="{2 * rx:.1f}" height="{30 + 2 * cy:.1f}" rx="{rx:.1f}" ry="{cy:.1f}" fill="{_shade(paint, 0.14)}" stroke="{INK}" stroke-width="{LW}"/>'
        top = f"M{200 - rx:.1f},{sy:.1f} C{200 - rx:.1f},{sy - ry * 1.33:.1f} {200 + rx:.1f},{sy - ry * 1.33:.1f} {200 + rx:.1f},{sy:.1f} C{200 + rx:.1f},{sy + ry * 1.33:.1f} {200 - rx:.1f},{sy + ry * 1.33:.1f} {200 - rx:.1f},{sy:.1f} Z"
        lit = f"M{200 - rx + 10:.1f},{sy:.1f} C{200 - rx + 10:.1f},{sy - ry:.1f} {200 - rx * 0.2:.1f},{sy - ry + 6:.1f} {200 - rx * 0.1:.1f},{sy - ry + 8:.1f} C{200 - rx * 0.6:.1f},{sy - ry * 0.4:.1f} {200 - rx * 0.6:.1f},{sy + ry * 0.4:.1f} {200 - rx * 0.4:.1f},{sy + ry - 8:.1f} C{200 - rx * 0.8:.1f},{sy + ry * 0.7:.1f} {200 - rx + 10:.1f},{sy + ry * 0.4:.1f} {200 - rx + 10:.1f},{sy:.1f} Z"
        shade = f"M{200 + rx * 0.3:.1f},{sy + ry - 4:.1f} C{200 + rx * 0.8:.1f},{sy + ry * 0.8:.1f} {200 + rx - 6:.1f},{sy + ry * 0.4:.1f} {200 + rx - 6:.1f},{sy:.1f} C{200 + rx * 0.8:.1f},{sy + ry * 0.4:.1f} {200 + rx * 0.6:.1f},{sy + ry * 0.7:.1f} {200 + rx * 0.3:.1f},{sy + ry - 4:.1f} Z"
        return [edge, _path(top, paint, LW), _lit(lit, 0.3), _dim(shade, 0.12)]
    back, front = rx * 0.86, rx
    top = _quad((200 - back, sy - ry), (200 + back, sy - ry), (200 + front, sy + ry * 0.7), (200 - front, sy + ry * 0.7))
    lit = _quad((200 - back + 8, sy - ry + 6), (200 - back * 0.15, sy - ry + 6), (200 - front * 0.45, sy + ry * 0.7 - 6), (200 - front + 10, sy + ry * 0.7 - 6))
    return [_rect(200 - front, sy + ry * 0.7, 2 * front, 30, _shade(paint, 0.08), LW, rx=6, cls="seat"), _dim(_quad((200 - front, sy + ry * 0.7 + 16), (200 + front, sy + ry * 0.7 + 16), (200 + front, sy + ry * 0.7 + 30), (200 - front, sy + ry * 0.7 + 30)), 0.14), _path(top, paint, LW), _lit(lit, 0.3), _dim(_quad((200 + back * 0.4, sy - ry + 4), (200 + back - 4, sy - ry + 4), (200 + front - 6, sy + ry * 0.7 - 4), (200 + front * 0.5, sy + ry * 0.7 - 4)), 0.1)]


def bar_stool(paint: str, fill: Fill, label: str | None, seat_height: str = "bar", back: str = "low", seat: str = "round", base: str = "four_leg") -> list[str]:
    """A stool whose seat (``class="seat"``) stands at ``counter`` or ``bar`` ``seat_height``, with no
    back, a ``low`` or a ``full`` back, a ``round`` or ``square`` seat, on four legs, a pedestal
    or a sled frame. Seen from in front and above, close up, as a dining chair is: its seat's top,
    lit from the left, its legs splayed to the floor, on a ground shadow (gen#1372)."""
    _valid("bar_stool", seat_height=seat_height, back=back, seat=seat, base=base)
    rx, ry = STOOL_SEAT[back]
    sy = STOOL_Y[back] + (32 if seat_height == "counter" else 0)
    under = sy + (30 + ry * 0.75 if seat == "round" else ry * 0.7 + 30)
    under = min(under, FLOOR - 120)
    out = [ground_shadow.ellipse(200, FLOOR, 150, 10)]
    far = _shade(paint, 0.15)
    if base == "four_leg":
        out += [_bar(x0, under - 6, x1, FLOOR - 10, 22, 16, far) for x0, x1 in ((200 - rx * 0.5, 200 - rx * 0.72), (200 + rx * 0.5, 200 + rx * 0.72))]
        rung = under + (FLOOR - under) * 0.62
        out.append(_bar(200 - rx * 0.62, rung - 10, 200 + rx * 0.62, rung - 10, 9, 9, far))
        out += [_bar(x0, under - 4, x1, FLOOR, 30, 22, _shade(paint, 0.07)) for x0, x1 in ((200 - rx * 0.78, 200 - rx * 1.0), (200 + rx * 0.78, 200 + rx * 1.0))]
        out += [_bar(200 - rx * 0.92, rung, 200 + rx * 0.92, rung, 12, 12, METAL), _highlight(f"M{200 - rx * 0.86:.1f},{rung - 3:.1f} L{200 - rx * 0.2:.1f},{rung - 3:.1f}", 2, 0.7)]
        out.append(_lit(_quad((200 - rx * 0.78 - 10, under), (200 - rx * 0.78 - 2, under), (200 - rx - 2, FLOOR - 2), (200 - rx - 8, FLOOR - 2)), 0.3))
    elif base == "pedestal":
        ring = under + (FLOOR - under) * 0.55
        out += [f'<ellipse cx="200" cy="{FLOOR - 12}" rx="{rx * 0.82:.1f}" ry="22" fill="{METAL}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>', _lit(f"M{200 - rx * 0.7:.1f},{FLOOR - 14} Q{200 - rx * 0.5:.1f},{FLOOR - 30} {200 - rx * 0.1:.1f},{FLOOR - 30} Q{200 - rx * 0.4:.1f},{FLOOR - 22} {200 - rx * 0.7:.1f},{FLOOR - 14} Z", 0.35)]
        out += [_bar(200, under - 4, 200, FLOOR - 16, 44, 52, METAL), _highlight(f"M190,{under + 4:.1f} L188,{FLOOR - 28}", 4, 0.6)]
        out += [f'<ellipse cx="200" cy="{ring:.1f}" rx="{rx * 0.72:.1f}" ry="{ry * 0.42:.1f}" fill="none" stroke="{METAL}" stroke-width="12"/>', _bar(200 - rx * 0.4, ring - 4, 200 - rx * 0.1, under + 10, 9, 9, METAL), _bar(200 + rx * 0.4, ring - 4, 200 + rx * 0.1, under + 10, 9, 9, METAL)]
        out.append(f'<ellipse cx="200" cy="{ring + ry * 0.42:.1f}" rx="{rx * 0.6:.1f}" ry="8" fill="{_shade(METAL, 0.1)}" stroke="none"/>')
    else:  # sled: two side frames that run along the floor, joined by a footrest
        for s in (-1, 1):
            out += [_bar(200 + s * rx * 0.72, under - 4, 200 + s * rx * 0.98, FLOOR - 6, 24, 24, METAL), _bar(200 + s * rx * 0.98, FLOOR - 6, 200 + s * rx * 0.55, FLOOR - 16, 20, 20, METAL)]
        rung = under + (FLOOR - under) * 0.6
        out += [_bar(200 - rx * 0.9, rung, 200 + rx * 0.9, rung, 14, 14, METAL), _bar(200 - rx * 0.6, FLOOR - 16, 200 + rx * 0.6, FLOOR - 16, 14, 14, _shade(METAL, 0.1)), _highlight(f"M{200 - rx * 0.84:.1f},{rung - 3:.1f} L{200 - rx * 0.2:.1f},{rung - 3:.1f}", 2, 0.7)]
    if back != "none":
        # The back rises from the seat to the top of the product area: a low back stops short of the
        # seat on its two posts, a full one runs down behind it (gen#1372).
        top, bw = STOOL_BACK_TOP, rx * 0.94
        low = back == "low"
        pb = sy - ry - 6 if low else sy - ry + 10
        posts = [_bar(200 + s * bw * 0.7, pb - 10, 200 + s * bw * 0.74, sy - 6, 16, 16, _shade(paint, 0.1)) for s in (-1, 1)]
        panel = f"M{200 - bw:.1f},{top + 14:.1f} Q200,{top - 10:.1f} {200 + bw:.1f},{top + 14:.1f} L{200 + bw * 0.94:.1f},{pb:.1f} Q200,{pb - 14:.1f} {200 - bw * 0.94:.1f},{pb:.1f} Z"
        lit = f"M{200 - bw + 8:.1f},{top + 16:.1f} Q{200 - bw * 0.5:.1f},{top + 4:.1f} {200 - bw * 0.1:.1f},{top + 4:.1f} L{200 - bw * 0.45:.1f},{pb - 14:.1f} L{200 - bw * 0.88:.1f},{pb - 10:.1f} Z"
        out += [*posts, _path(panel, paint, LW), _lit(lit, 0.28), _dim(f"M{200 + bw * 0.45:.1f},{top + 6:.1f} Q{200 + bw * 0.8:.1f},{top + 8:.1f} {200 + bw - 4:.1f},{top + 16:.1f} L{200 + bw * 0.9:.1f},{pb - 10:.1f} L{200 + bw * 0.5:.1f},{pb - 14:.1f} Z", 0.12)]
        if not low:
            seam = top + (pb - top) * 0.4
            out.append(_line(f"M{200 - bw * 0.8:.1f},{seam:.1f} Q200,{seam - 12:.1f} {200 + bw * 0.8:.1f},{seam:.1f}", 1.0, ' stroke-dasharray="4 3" stroke-opacity=".6"'))
    out += _stool_top(seat, sy, rx, ry, paint)
    return out


def desk(paint: str, fill: Fill, label: str | None, outline: str = "rectangular", drawers: str = "2", legs: str = "straight") -> list[str]:
    """A desk top over its ``legs``, with a pedestal of exactly ``drawers`` drawer fronts
    (``class="drawer"``) under its right end; an ``l_shaped`` desk adds its return
    (``class="return"``), the wing that runs back from the right end."""
    _valid("desk", outline=outline, drawers=drawers, legs=legs)
    n = int(drawers)
    x0, x1, ty = (48, 352, 168) if outline == "rectangular" else (40, 290, 182)
    out: list[str] = []
    if outline == "l_shaped":
        wing = [_path(f"M{x1 - 6},{ty} L{x1 + 30},{ty} L{x1 + 80},{ty - 34} L{x1 + 44},{ty - 34} Z", paint, LW), _path(f"M{x1 + 30},{ty} L{x1 + 80},{ty - 34} L{x1 + 80},{ty - 22} L{x1 + 30},{ty + 12} Z", _shade(paint, 0.12), LW_DETAIL), _rect(x1 + 70, ty - 22, 10, FLOOR - ty - 8, paint, LW_DETAIL)]
        out += _group("return", wing)
    span = FLOOR - ty - 14
    if legs == "straight":
        out += [_rect(x0 + 8, ty + 14, 14, span, paint, LW_DETAIL), _rect(x1 - 22, ty + 14, 14, span, paint, LW_DETAIL)]
    elif legs == "panel":
        out += [_rect(x0 + 4, ty + 14, 20, span, paint, LW_DETAIL), _rect(x1 - 24, ty + 14, 20, span, paint, LW_DETAIL), _line(f"M{x0 + 24},{FLOOR - 70} L{x1 - 24},{FLOOR - 70}", 4, stroke=_shade(paint, 0.12))]
    else:  # hairpin: two rods per end, meeting at the floor
        pins = " ".join(f"M{x - 12},{ty + 14} L{x},{FLOOR} L{x + 12},{ty + 14}" for x in (x0 + 22, x1 - 22))
        out.append(_line(pins, 4, stroke=METAL))
    if n:
        px1 = x1 - (30 if legs != "hairpin" else 44)
        out += [_rect(px1 - 84, ty + 14, 84, 40 * n + 8, paint, LW_DETAIL), *_drawer_fronts(px1 - 82, ty + 16, 80, 40 * n + 4, n, paint)]
    out += [_slab(x0, ty, x1 - x0, 14, paint), _grain(x0, ty, x1 - x0, 14, paint)]
    return out


#: An office chair's back top, by its back (a high back carries a headrest over it), and its seat's
#: top and front edges: drawn close, from in front and a little above (gen#1372).
CHAIR_BACK_TOP = {"mid": 44.0, "high": 92.0}
CHAIR_SEAT = (196.0, 270.0)
#: The five-star base: its hub, and the reach of its legs across and toward the viewer.
CHAIR_HUB, CHAIR_STAR = (200.0, 310.0), (134.0, 34.0)


def office_chair(paint: str, fill: Fill, label: str | None, back: str = "mid", cover: str = "mesh", arms: str = "yes", base: str = "castor") -> list[str]:
    """A swivel chair seen close from in front and a little above, as a dining chair is
    (:func:`.kit_furniture._one_chair`): a ``mid`` or ``high`` back (a high one carries a headrest)
    covered in ``mesh`` (a woven grid) or ``fabric`` (a stitched seam), its seat (``class="seat"``),
    two arms (``class="arm"``) when ``arms`` is yes, on a five-star ``castor`` base or a cantilever
    ``sled``, lit from the left and standing on a ground shadow (gen#1372)."""
    _valid("office_chair", back=back, cover=cover, arms=arms, base=base)
    top = CHAIR_BACK_TOP[back]
    sy0, sy1 = CHAIR_SEAT
    out = [ground_shadow.ellipse(200, FLOOR, 156, 10)]
    if base == "castor":
        hx, hy = CHAIR_HUB
        reach, depth = CHAIR_STAR
        feet = [(hx + reach * c, hy + depth * k) for c, k in ((0.62, -0.8), (-0.62, -0.8), (0.95, 0.31), (-0.95, 0.31), (0.0, 1.0))]
        for i, (fx, fy) in enumerate(feet):
            if i == 2:  # the near legs stand in front of the gas lift
                out += [_bar(200, sy1 - 4, 200, hy - 6, 30, 26, METAL), _highlight(f"M192,{sy1 + 2:.1f} L193,{hy - 14:.1f}", 3, 0.6)]
            out += [_bar(hx, hy, fx, fy - 6, 22, 16, METAL), f'<circle class="castor" cx="{fx:.1f}" cy="{fy + 2:.1f}" r="11" fill="{METAL}" stroke="{INK}" stroke-width="1"/>']
        out.append(f'<ellipse cx="{hx}" cy="{hy}" rx="20" ry="9" fill="{METAL}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>')
    else:  # sled: one bent rod per side, down from the seat, back along the floor, joined behind
        out.append(_bar(96, FLOOR - 36, 304, FLOOR - 36, 14, 14, METAL))
        for s in (-1, 1):
            out += [_bar(200 + s * 112, sy1 - 6, 200 + s * 134, FLOOR - 8, 22, 22, METAL), _bar(200 + s * 134, FLOOR - 8, 200 + s * 104, FLOOR - 36, 20, 16, METAL)]
        out += [_rect(100, sy1 - 6, 200, 14, METAL, LW_DETAIL), _highlight(f"M{200 - 120:.1f},{sy1 + 6:.1f} L{200 - 130:.1f},{FLOOR - 16}", 3, 0.6)]
    if back == "high":
        out += [_bar(200, top - 10, 200, top + 6, 16, 16, METAL), _path(f"M136,{top - 56:.1f} Q200,{top - 66:.1f} 264,{top - 56:.1f} Q272,{top - 54:.1f} 272,{top - 44:.1f} L268,{top - 14:.1f} Q266,{top - 6:.1f} 258,{top - 6:.1f} L142,{top - 6:.1f} Q134,{top - 6:.1f} 132,{top - 14:.1f} L128,{top - 44:.1f} Q128,{top - 54:.1f} 136,{top - 56:.1f} Z", paint, LW), _lit(f"M140,{top - 50:.1f} Q170,{top - 58:.1f} 196,{top - 58:.1f} L176,{top - 12:.1f} L142,{top - 12:.1f} Z", 0.28)]
    by = sy0 + 18
    out += [_path(f"M96,{top + 8:.1f} Q200,{top - 16:.1f} 304,{top + 8:.1f} Q316,{top + 12:.1f} 314,{top + 28:.1f} L300,{by:.1f} L100,{by:.1f} L86,{top + 28:.1f} Q84,{top + 12:.1f} 96,{top + 8:.1f} Z", paint, LW)]
    if cover == "mesh":
        rows = " ".join(f"M{104 + (y - top) * 0.09:.1f},{y:.1f} L{296 - (y - top) * 0.09:.1f},{y:.1f}" for y in range(int(top) + 16, int(by) - 4, 10))
        cols = " ".join(f"M{x},{top + 8:.1f} L{x + (200 - x) * 0.07:.1f},{by - 6:.1f}" for x in range(106, 296, 10))
        out.append(_line(f"{rows} {cols}", 0.8, ' stroke-opacity=".45"', _shade(paint, 0.4)))
    else:
        out.append(_line(f"M112,{top + 22:.1f} Q200,{top + 4:.1f} 288,{top + 22:.1f} L278,{by - 6:.1f} M112,{top + 22:.1f} L122,{by - 6:.1f}", 1.0, ' stroke-dasharray="4 3" stroke-opacity=".6"'))
    out += [_lit(f"M100,{top + 14:.1f} Q140,{top:.1f} 182,{top - 2:.1f} L150,{by - 8:.1f} L106,{by - 8:.1f} L92,{top + 28:.1f} Q92,{top + 18:.1f} 100,{top + 14:.1f} Z", 0.22), _dim(f"M256,{top + 2:.1f} Q290,{top + 6:.1f} 302,{top + 14:.1f} L306,{top + 28:.1f} L294,{by - 8:.1f} L252,{by - 8:.1f} Z", 0.12)]
    seat = f"M82,{sy0:.1f} Q200,{sy0 - 12:.1f} 318,{sy0:.1f} Q332,{sy0 + 4:.1f} 332,{sy0 + 20:.1f} L332,{sy1 - 22:.1f} Q330,{sy1:.1f} 312,{sy1:.1f} L88,{sy1:.1f} Q70,{sy1:.1f} 68,{sy1 - 22:.1f} L68,{sy0 + 20:.1f} Q68,{sy0 + 4:.1f} 82,{sy0:.1f} Z"
    mid = sy1 - 30
    out += [_path(seat, paint, LW).replace("<path", '<path class="seat"', 1), _lit(f"M84,{sy0 + 6:.1f} Q200,{sy0 - 6:.1f} 316,{sy0 + 6:.1f} Q326,{sy0 + 10:.1f} 326,{sy0 + 22:.1f} Q200,{sy0 + 12:.1f} 74,{sy0 + 22:.1f} Q74,{sy0 + 10:.1f} 84,{sy0 + 6:.1f} Z", 0.3), _dim(f"M68,{mid:.1f} L332,{mid:.1f} L332,{sy1 - 20:.1f} Q330,{sy1:.1f} 312,{sy1:.1f} L88,{sy1:.1f} Q70,{sy1:.1f} 68,{sy1 - 20:.1f} Z", 0.14)]
    if arms == "yes":
        for s in (-1, 1):
            pad = 200 + s * 144
            out += _group("arm", [_bar(pad, sy0 - 26, 200 + s * 132, sy0 + 44, 16, 14, METAL), _rect(pad - 26, sy0 - 44, 52, 18, paint, LW_DETAIL, rx=8), _lit(_quad((pad - 24, sy0 - 41), (pad + 4, sy0 - 41), (pad - 4, sy0 - 34), (pad - 24, sy0 - 34)), 0.3)])
    return out


#: A TV unit's front (width, height) and the depth its top and right side recede, so that it
#: fills half the product area as the sideboard does (gen#1372); and its legs' height.
TV_UNIT = (292.0, 168.0, 40.0)
TV_LEGS = {"short": 34.0, "plinth": 14.0, "hairpin": 44.0}


def tv_stand(paint: str, fill: Fill, label: str | None, doors: str = "2", shelves: str = "1", legs: str = "short") -> list[str]:
    """A media unit seen from in front, a little above and to the right, as the sideboard is
    (:func:`.kit_storage_furniture.sideboard`): its top and right side show, lit from the left, on a
    ground shadow (gen#1372). Exactly ``doors`` door fronts (``class="door"``), each with a recessed
    panel, beside an open bay with exactly ``shelves`` boards (``class="shelf"``) in it, on short
    legs, a plinth or hairpin legs. With no open shelf the doors fill the front; with neither, the
    front is one plain panel."""
    _valid("tv_stand", doors=doors, shelves=shelves, legs=legs)
    nd, ns = int(doors), int(shelves)
    w, h, d = TV_UNIT
    lip = 6.0
    x0 = 200 - (w + 2 * lip + d) / 2 + lip
    x1 = x0 + w
    y1 = FLOOR - TV_LEGS[legs]
    y0 = y1 - h
    rise = d * 0.4
    side = _shade(paint, 0.17)
    out = [ground_shadow.ellipse(x0 + (w + d) / 2, FLOOR, (w + d) / 2 + 4, 8.0)]
    out.append(_path(_quad((x1, y0), (x1 + d, y0 - rise), (x1 + d, y1 - d * 0.5), (x1, y1)), side, LW_DETAIL))
    out.append(_dim(_quad((x1, y0), (x1 + d, y0 - rise), (x1 + d, y1 - d * 0.5), (x1, y1)), 0.12))
    out.append(_rect(x0, y0, w, h, paint))
    t0 = y0 - 12
    top = _quad((x0 - lip, t0), (x0 - lip + d, t0 - rise), (x1 + lip + d, t0 - rise), (x1 + lip, t0))
    out += [_path(top, _tint(paint, 0.08), LW_DETAIL), _lit(_quad((x0, t0 - 2), (x0 + d * 0.6, t0 - rise + 2), (x0 + w * 0.45, t0 - rise + 2), (x0 + w * 0.35, t0 - 2)), 0.35)]
    out.append(_path(_quad((x1 + lip, t0), (x1 + lip + d, t0 - rise), (x1 + lip + d, y0 - rise), (x1 + lip, y0)), side, LW_DETAIL))
    out += [_rect(x0 - lip, t0, w + 2 * lip, 12, paint, LW_DETAIL), _grain(x0 - lip, t0, w + 2 * lip, 12, paint), _highlight(f"M{x0:.1f},{t0 + 2:.1f} L{x0 + w * 0.4:.1f},{t0 + 2:.1f}", 2.5, 0.8)]
    out.append(_dim(_quad((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y0 + 8), (x0 + 2, y0 + 8)), 0.12))
    iy, ih = y0 + 8, h - 14
    left = (nd + 1) // 2 if ns else nd
    bay = 104.0 if ns and nd else w - 12 if ns else 0.0
    # The open bay sits between the doors, or at the right end when every door is on its left.
    bx = x0 + 6 if not nd else x1 - 6 - bay if left == nd else x0 + (w - bay) / 2
    if ns:
        out += [_rect(bx, iy, bay, ih, _shade(paint, 0.12), LW_DETAIL), _dim(_quad((bx, iy), (bx + bay, iy), (bx + bay, iy + 14), (bx, iy + 22)), 0.18)]
        for k in range(ns):
            board = iy + ih * (k + 1) / (ns + 1)
            out.append(_rect(bx + 2, board - 3, bay - 4, 7, paint, 1.0, cls="shelf"))
    if nd:
        spans = [(x0 + 6, bx - x0 - 6, left), (bx + bay, x1 - 6 - bx - bay, nd - left)] if ns else [(x0 + 6, w - 12, nd)]
        for sx, sw, k in spans:
            if not k:
                continue
            dw = sw / k
            for i in range(k):
                dx = sx + i * dw
                knob = dx + dw - 12 if i % 2 == 0 else dx + 12
                out += [_rect(dx + 3, iy, dw - 6, ih, paint, LW_DETAIL, rx=2, cls="door"), _rect(dx + 14, iy + 16, dw - 28, ih - 32, _shade(paint, 0.06), 1.0, rx=1), _knob(knob, iy + ih / 2)]
            out += _front(sx, iy, sw, ih)
    elif not ns:
        out += [_rect(x0 + 8, iy, w - 16, ih, paint, LW_DETAIL, rx=2), *_front(x0 + 8, iy, w - 16, ih)]
    if legs == "short":
        out += _legs([x0 + 18, x1 - 18], y1, FLOOR, paint, 16)
    elif legs == "plinth":
        out += [_path(_quad((x1 - 10, y1), (x1 - 10 + d * 0.8, y1 - d * 0.4), (x1 - 10 + d * 0.8, y1 - d * 0.4 + 14), (x1 - 10, FLOOR)), side, LW_DETAIL), _rect(x0 + 10, y1, w - 20, 14, _shade(paint, 0.1), LW_DETAIL)]
    else:  # hairpin: two rods per end, meeting at the floor
        pins = " ".join(f"M{x - 12:.1f},{y1:.1f} L{x:.1f},{FLOOR} L{x + 12:.1f},{y1:.1f}" for x in (x0 + 28, x1 - 28))
        out.append(_line(pins, 4, stroke=METAL))
    return out


def kitchen_island(paint: str, fill: Fill, label: str | None, doors: str = "2", drawers: str = "2", top: str = "wood", wheels: str = "no") -> list[str]:
    """A kitchen island: a ``top`` worktop (wood grain, marble-effect veins or brushed steel) over
    a row of exactly ``drawers`` drawer fronts (``class="drawer"``) and exactly ``doors`` door
    fronts (``class="door"``) below it (no door: open shelves), on a plinth or on castors. Drawn
    across the product area on a ground shadow, lit from the left and shaded under its worktop's
    overhang (gen#1372)."""
    _valid("kitchen_island", doors=doors, drawers=drawers, top=top, wheels=wheels)
    nd, nr = int(doors), int(drawers)
    x0, w, y0 = 52, 296, 116
    y1 = FLOOR - (22 if wheels == "yes" else 14)
    out = [ground_shadow.ellipse(200, FLOOR, 170, 10), _rect(x0, y0, w, y1 - y0, paint)]
    band = 46 if nr else 0
    if nr:
        out += _drawer_fronts(x0 + 4, y0 + 4, w - 8, band, nr, paint, cols=nr)
    lo = y0 + 4 + band
    if nd:
        dw = (w - 8) / nd
        for i in range(nd):
            dx = x0 + 4 + i * dw
            out += [_rect(dx + 3, lo + 3, dw - 6, y1 - lo - 10, paint, LW_DETAIL, rx=2, cls="door"), _line(f"M{dx + dw / 2:.1f},{lo + 18:.1f} L{dx + dw / 2:.1f},{lo + 42:.1f}", 4, stroke=METAL)]
    else:
        out.append(_rect(x0 + 8, lo + 4, w - 16, y1 - lo - 12, _shade(paint, 0.1), LW_DETAIL))
        out += [_line(f"M{x0 + 10},{y:.1f} L{x0 + w - 10},{y:.1f}", 4, stroke=_shade(paint, 0.25)) for y in (lo + (y1 - lo) / 3, lo + 2 * (y1 - lo) / 3)]
    if wheels == "yes":
        out += [f'<circle class="castor" cx="{x}" cy="{FLOOR - 10}" r="10" fill="{METAL}" stroke="{INK}" stroke-width="1"/>' for x in (x0 + 20, x0 + w - 20)]
    else:
        out.append(_rect(x0 + 8, y1, w - 16, 14, _shade(paint, 0.1), LW_DETAIL))
    # the light falls from the upper left across the fronts; the right end and the foot are in shade
    out += [_lit(_quad((x0 + 3, y0 + 12), (x0 + w * 0.5, y0 + 12), (x0 + w * 0.3, y1 - 3), (x0 + 3, y1 - 3)), 0.2), _dim(_quad((x0 + w - 44, y0 + 12), (x0 + w - 3, y0 + 12), (x0 + w - 3, y1 - 3), (x0 + w - 44, y1 - 3)), 0.12)]
    out.append(_dim(_quad((x0 + w * 0.3, y1 - 40), (x0 + w - 44, y1 - 40), (x0 + w - 44, y1 - 3), (x0 + w * 0.3, y1 - 3)), 0.08))
    out.append(_dim(_quad((x0, y0), (x0 + w, y0), (x0 + w, y0 + 12), (x0, y0 + 12)), 0.2))
    worktop = WORKTOPS[top]
    tx, tw, ty = x0 - 20, w + 40, y0 - 20
    out.append(_slab(tx, ty, tw, 20, worktop).replace("<path", '<path class="top"', 1))
    if top == "wood":
        out.append(_grain(tx, ty, tw, 20, worktop))
    elif top == "marble_effect":
        out += _veins(tx + tw / 2, ty + 10, tw / 2, 10, worktop)
    else:
        out.append(_highlight(f"M{tx + 20},{ty + 6} L{tx + tw - 20},{ty + 6}", 3, 0.8))
    return out


register(
    {"bar_stool": bar_stool, "desk": desk, "office_chair": office_chair, "tv_stand": tv_stand,
     "kitchen_island": kitchen_island},
)  # fmt: skip
