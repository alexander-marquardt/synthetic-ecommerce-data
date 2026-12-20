"""Vanity lights and benches, variants of the wall light and dining bench (gen#1022, slice 7).

WANDS sells vanity lighting and benches, and the kit already draws their nearest kin: the wall
light (:mod:`kit_lighting`) and the dining-chair bench (:mod:`kit_furniture`). Each variant here is
a type of its own, because ``drawings.PROPORTIONS`` holds one row per type: a vanity bar is wide
where a sconce is tall, and a bench is wide where a chair is tall, so neither fits its kin's row.
Both are drawn close up, lit from the left and shaded to the right, and fill half the product area
(gen#1372). (Kitchen mats, doormats and kids' rugs fit the rug's row: they are new values of
``rug`` in :mod:`kit_softfurn`.)

============  ==============================================  ==================================
shape         draws                                           params
============  ==============================================  ==================================
vanity_light  a bar of ``lights`` shades on a wall plate      lights, shade, aim, finish
              over the top of a mirror, the shades a cone,
              a drum or a globe, aimed up or down
bench         a padded, buttoned seat (or a wooden            back, seat, storage
              slab) on four legs, with or without a back,
              over nothing, a shelf of baskets or two drawers
============  ==============================================  ==================================

:data:`PARAMS` is each shape's table of params and the values it draws; any other value is refused
with a ``ValueError`` naming the param. The record's color fills the shades and the bench; the
plate and arms are drawn in the light's ``finish``, and the mirror stays light, so a White piece
reads white (gen#226). ``drawings.render`` draws both in a finish, and the built templates
draw both (gen#1093).
"""

# ruff: noqa: E501 -- param tables and SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    Fill,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_decor_pieces import _crescent, _ellipse, _oval
from synthetic_ecommerce_data.domains.retail.kit_furniture import (
    GLASS,
    _dim,
    _drawer_fronts,
    _front,
    _grain,
    _legs,
    _lit,
    _quad,
    _rect,
)
from synthetic_ecommerce_data.domains.retail.kit_home_furniture import FLOOR, _group
from synthetic_ecommerce_data.domains.retail.kit_lighting import (
    FINISHES,
    GLOW,
    _circle,
    _plate,
    finish_color,
)

#: Each shape's params and the values it draws, in the order a picker would list them.
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "vanity_light": {"lights": ("1", "2", "3", "4", "5"), "shade": ("cone", "drum", "globe"), "aim": ("up", "down"), "finish": tuple(FINISHES)},
    "bench": {"back": ("no", "yes"), "seat": ("upholstered", "wood"), "storage": ("none", "shelf", "drawers")},
}  # fmt: skip
#: The drawers a bench with ``storage="drawers"`` draws under its seat.
BENCH_DRAWERS = 2
#: The woven baskets a bench's shelf holds.
WICKER = "#c8a06a"


def _valid(kind: str, /, **given: str) -> None:
    """Refuse a value the shape does not draw, naming the param."""
    for key, value in given.items():
        if value not in PARAMS[kind][key]:
            raise ValueError(f"unknown {kind} {key} {value!r}; one of {PARAMS[kind][key]}")


#: A vanity light's plate (left, width, height) and the mirror under it (left, top, width, height).
PLATE = (35.0, 330.0, 34.0)

MIRROR = (40.0, 246.0, 320.0, 116.0)

#: The top of the plate, by where the shades are aimed: under them, or over them.
PLATE_Y = {"up": 198.0, "down": 34.0}

#: The width the shades share, and the widest and tallest one is drawn.
SPAN, SHADE_W, SHADE_H = 320.0, 156.0, 146.0


def _shade_at(x: float, root: float, shade: str, up: bool, w: float, paint: str, metal: str) -> list[str]:
    """One shade ``w`` wide on its arm from the plate's edge at (``x``, ``root``), its mouth away from the plate, lit
    from the left: above the plate when it is aimed ``up``, below it when ``down``."""
    sign = -1 if up else 1
    neck, mouth = root + sign * 10, root + sign * (10 + SHADE_H)
    half, narrow = w / 2, w * {"cone": 0.24, "drum": 0.46, "globe": 0.2}[shade]
    out = [_rect(x - 8, min(root, neck) - 2, 16, 14, metal, LW_DETAIL)]
    if shade == "globe":
        r = min(half, SHADE_H / 2)
        cy = neck + sign * r
        out += [_circle(x, cy, r, paint, LW), _lit(_oval(x - r * 0.4, cy, r * 0.42, r * 0.8), 0.32), _dim(_crescent(x, cy, r, r, 1), 0.12), _lit(_oval(x - r * 0.4, cy - r * 0.45, r * 0.16, r * 0.12), 0.7)]
        return ['<g class="shade">', *out, "</g>"]
    body = _quad((x - narrow, neck), (x + narrow, neck), (x + half, mouth), (x - half, mouth))
    lit = _quad((x - narrow + 2, neck + sign * 2), (x - narrow * 0.2, neck + sign * 2), (x - half * 0.3, mouth - sign * 2), (x - half + 3, mouth - sign * 2))
    dim = _quad((x + narrow * 0.45, neck + sign * 2), (x + narrow - 2, neck + sign * 2), (x + half - 3, mouth - sign * 2), (x + half * 0.45, mouth - sign * 2))
    out += [_path(body, paint), _lit(lit, 0.34), _dim(dim, 0.12)]
    for y, a in ((neck + sign * 7, narrow), (mouth - sign * 7, half)):
        out.append(_line(f"M{x - a + 2:.1f},{y:.1f} L{x + a - 2:.1f},{y:.1f}", 1.2, ' stroke-opacity=".6"'))
    if not up:  # the glow in its open mouth
        out.append(_path(_oval(x, mouth, half * 0.9, 7), GLOW, LW_DETAIL))
    return ['<g class="shade">', *out, "</g>"]


def vanity_light(
    paint: str,
    fill: Fill,
    label: str | None,
    lights: str = "3",
    shade: str = "cone",
    aim: str = "up",
    finish: str = "chrome",
) -> list[str]:
    """A vanity bar over the top of a bathroom mirror, close up (gen#1372): ``lights`` shades
    (``class="shade"``) side by side on one wall plate, each a ``shade`` in the record's fill, aimed
    ``up`` or ``down``, the plate and arms in the ``finish``. It hangs on the wall, so nothing of it
    throws a shadow on a floor."""
    _valid("vanity_light", lights=lights, shade=shade, aim=aim, finish=finish)
    metal = finish_color(finish)
    n = int(lights)
    mx, my, mw, mh = MIRROR
    px, pw, ph = PLATE
    step = SPAN / n
    w = min(SHADE_W, step - 8)
    # a globe is as tall as it is wide, so a bar of them aimed down hangs lower, close over the mirror
    py = PLATE_Y[aim] + (max(0.0, SHADE_H - w) if shade == "globe" and aim == "down" else 0.0)
    out = [_rect(mx, my, mw, mh, metal, LW, rx=5), _rect(mx + 8, my + 8, mw - 16, mh - 8, GLASS, LW_DETAIL, rx=2),
           _lit(_quad((mx + 60, my + 10), (mx + 130, my + 10), (mx + 80, my + mh - 2), (mx + 14, my + mh - 2)), 0.6),
           _lit(_quad((mx + 150, my + 10), (mx + 170, my + 10), (mx + 120, my + mh - 2), (mx + 100, my + mh - 2)), 0.5),
           _plate(px, py, pw, ph, metal), _lit(_quad((px + 14, py + 5), (px + pw - 14, py + 5), (px + pw - 18, py + 13), (px + 18, py + 13)), 0.4),
           _dim(_quad((px + 14, py + ph - 10), (px + pw - 14, py + ph - 10), (px + pw - 18, py + ph - 3), (px + 18, py + ph - 3)), 0.16)]  # fmt: skip
    for i in range(n):
        out += _shade_at(200 + (i - (n - 1) / 2) * step, py if aim == "up" else py + ph, shade, aim == "up", w, paint, metal)
    return out


#: A bench's seat, by its ``back``: where its top starts and ends and its edge's foot; and the
#: half-widths of its back and front edges.
BENCH_Y = {"no": (112.0, 214.0, 264.0), "yes": (176.0, 244.0, 284.0)}

BENCH_HALF = (152.0, 170.0)


def bench(
    paint: str,
    fill: Fill,
    label: str | None,
    back: str = "no",
    seat: str = "upholstered",
    storage: str = "none",
) -> list[str]:
    """A bench from in front and a little above, close up (gen#1372): a padded seat
    (``upholstered``) or a wooden slab (``wood``) on four legs, a slatted ``back`` (``class="back"``),
    and under the seat nothing, a ``shelf`` of baskets (``class="shelf"``) or :data:`BENCH_DRAWERS`
    drawers (``class="drawer"``), all in the record's fill, on a ground shadow."""
    _valid("bench", back=back, seat=seat, storage=storage)
    rear = _shade(paint, 0.14)
    y0, y1, y2 = BENCH_Y[back]
    far, near = BENCH_HALF
    out: list[str] = [ground_shadow.ellipse(200, FLOOR, near, 8)]
    if back == "yes":
        slats = [p for k in range(6) for p in (_rect(70 + 45 * k, 62, 34, y0 - 60, rear, LW_DETAIL), _lit(_quad((72 + 45 * k, 64), (84 + 45 * k, 64), (84 + 45 * k, y0), (72 + 45 * k, y0)), 0.25))]
        posts = [_rect(x, 40, 20, y0 - 30, paint, LW_DETAIL) for x in (46, 334)]
        out += _group("back", [*posts, *slats, _rect(40, 34, 320, 34, paint, LW, rx=6), _lit(_quad((44, 38), (356, 38), (350, 48), (48, 48)), 0.35)])
    out += _legs([74, 326], y2 - 6, FLOOR - 14, rear, 22)
    out += [_rect(56, y2 - 4, 288, 22, rear, LW_DETAIL), _dim(_quad((58, y2), (342, y2), (342, y2 + 8), (58, y2 + 8)), 0.16)]
    if storage == "shelf":
        top = FLOOR - 24
        tall = min(54.0, top - y2 - 12)
        baskets = [
            p
            for x in (70, 207)
            for p in (
                _rect(x, top - tall, 123, tall, WICKER, LW_DETAIL, rx=4),
                _lit(_quad((x + 3, top - tall + 3), (x + 44, top - tall + 3), (x + 36, top - 2), (x + 3, top - 2)), 0.3),
                _line(" ".join(f"M{x + 4},{top - tall * t:.1f} L{x + 119},{top - tall * t:.1f}" for t in (0.25, 0.5, 0.75)), 1.2, ' stroke-opacity=".5"'),
            )
        ]  # fmt: skip
        out += _group("shelf", [_path(_quad((66, top - 10), (334, top - 10), (348, top), (52, top)), _tint(paint, 0.15), LW_DETAIL), *baskets, _rect(50, top, 300, 14, paint, LW_DETAIL, rx=2)])
    elif storage == "drawers":
        tall = FLOOR - 18 - y2
        out += [_rect(52, y2 - 4, 296, tall, rear, LW_DETAIL), *_drawer_fronts(56, y2, 288, tall - 8, BENCH_DRAWERS, paint, cols=BENCH_DRAWERS), *_front(56, y2, 288, tall - 8)]
    out += [p for x in (48, 352) for p in (*_legs([x], y2 - 6, FLOOR, paint, 28), _dim(_quad((x + 4, y2), (x + 12, y2), (x + 11, FLOOR - 2), (x + 4, FLOOR - 2)), 0.14))]
    pad = 12.0 if seat == "upholstered" else 0.0
    face = f"M{200 - far + pad:.1f},{y0:.1f} L{200 + far - pad:.1f},{y0:.1f} Q{200 + far:.1f},{y0:.1f} {200 + far + pad * 0.2:.1f},{y0 + pad:.1f} L{200 + near:.1f},{y1:.1f} L{200 - near:.1f},{y1:.1f} L{200 - far - pad * 0.2:.1f},{y0 + pad:.1f} Q{200 - far:.1f},{y0:.1f} {200 - far + pad:.1f},{y0:.1f} Z"
    light = _quad((200 - far + 8, y0 + 4), (190, y0 + 4), (150, y1 - 3), (204 - near, y1 - 3))
    if seat == "upholstered":
        puff = f"M{200 - near:.1f},{y1:.1f} L{200 + near:.1f},{y1:.1f} Q{206 + near:.1f},{(y1 + y2) / 2:.1f} {200 + near - 4:.1f},{y2:.1f} L{204 - near:.1f},{y2:.1f} Q{194 - near:.1f},{(y1 + y2) / 2:.1f} {200 - near:.1f},{y1:.1f} Z"
        mid = (y0 + y1) / 2
        out += [_path(puff, _shade(paint, 0.1), LW), _path(face, paint, LW), _lit(light, 0.3), _dim(_quad((300, y0 + 4), (194 + far, y0 + 4), (196 + near, y1 - 3), (310, y1 - 3)), 0.1),
                *(_ellipse(72 + 64 * k, mid, 6, 4, rear) for k in range(5)),
                _line(f"M{206 - near:.1f},{y1 + 7:.1f} L{194 + near:.1f},{y1 + 7:.1f} M{206 - near:.1f},{y2 - 7:.1f} L{194 + near:.1f},{y2 - 7:.1f}", 1.0, ' stroke-dasharray="4 3" stroke-opacity=".6"')]  # fmt: skip
    else:
        out += [_path(face, paint, LW), _lit(light, 0.3), _dim(_quad((300, y0 + 4), (194 + far, y0 + 4), (196 + near, y1 - 3), (310, y1 - 3)), 0.1), _grain(200 - far, y0, 2 * far, y1 - y0, paint),
                _rect(200 - near, y1, 2 * near, (y2 - y1) * 0.6, _shade(paint, 0.1), LW), _rect(206 - near, y1 + (y2 - y1) * 0.6, 2 * near - 12, (y2 - y1) * 0.4, rear, LW_DETAIL)]  # fmt: skip
    return out


register({"vanity_light": vanity_light, "bench": bench})
