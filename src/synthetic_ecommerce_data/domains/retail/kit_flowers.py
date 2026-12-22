"""Cut flower, house plant and plant food shapes for the retail drawing kit (gen#1115).

Each type has its own flat drawing in the kit's house style (the outlines in the kit's ink, the
record's fill on the product's main surface), and each param is the lower-cased value of the
attribute it draws, so a derived style that swaps a value is drawn true (gen#512).

============  ==============================================  =====================================
shape         draws                                           params
============  ==============================================  =====================================
cut_flowers   flower heads in the record's fill, lit from     flower (rose, tulip, lily, carnation,
              the upper left: twelve over their leaves,       gerbera, mixed flower), pack
              hand-tied in a kraft cone, or ten on their      (bouquet, letterbox)
              stems in a slim open letterbox box
house_plant   a house plant of its kind, close up, in a       kind (orchid, echeveria, christmas
              broad pot painted in the record's fill          cactus, monstera, peace lily, snake
                                                              plant, pothos, calathea, spider
                                                              plant, aloe vera), pot (ceramic,
                                                              plastic, metal)
plant_food    a liquid feed's handled bottle with its         form (liquid, feed sticks, granules),
              measuring cap, a carton of feed sticks or a     plant (the plant it feeds: its leaf
              tub of granules with a scoop, its pack in       or fruit on the pack: house plant,
              the record's fill                               orchid, rose, cactus, tomato, citrus tree)
============  ==============================================  =====================================

The bloom is the record's color on a cut flower; a house plant's leaves and blooms are its own
and the pot takes the color. A drawing never prints a size: a style's stem counts, pot sizes and
pack sizes share one image.

Each drawing carries a highlight and a shadow and fills at least half of the product area at every
size it sells (gen#1372, ``tests/test_plants_fill_1372.py``): a pot's and a bouquet's smallest size
by :data:`size_ladder.BOTTOMS`, a plant food pack's by ``pack_scale_families/flowers.py``.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

import itertools
import math

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

LEAF = "#5a8f4a"
KRAFT = "#c9a77c"
CX = 200

FLOWERS = ("rose", "tulip", "lily", "carnation", "gerbera", "mixed flower")
PACKS = ("bouquet", "letterbox")
KINDS = (
    "orchid", "echeveria", "christmas cactus", "monstera", "peace lily", "snake plant", "pothos",
    "calathea", "spider plant", "aloe vera",
)  # fmt: skip
POTS = ("ceramic", "plastic", "metal")
FORMS = ("liquid", "feed sticks", "granules")
PLANTS = ("house plant", "orchid", "rose", "cactus", "tomato", "citrus tree")


def _pick(value: str, allowed: tuple[str, ...], what: str) -> str:
    if value not in allowed:
        raise ValueError(f"no {what} {value!r}: one of {', '.join(allowed)}")
    return value


# --------------------------------------------------------------------------
# Cut flowers
# --------------------------------------------------------------------------


def _petal(cx: float, cy: float, r: float, angle: float, length: float, width: float, paint: str) -> str:
    """One pointed petal from (cx, cy) at ``angle`` degrees."""
    a = math.radians(angle)
    tx, ty = cx + math.cos(a) * length * r, cy + math.sin(a) * length * r
    nx, ny = -math.sin(a) * width * r, math.cos(a) * width * r
    mx, my = cx + math.cos(a) * 0.5 * length * r, cy + math.sin(a) * 0.5 * length * r
    return _path(f"M{cx:.1f},{cy:.1f} Q{mx + nx:.1f},{my + ny:.1f} {tx:.1f},{ty:.1f} Q{mx - nx:.1f},{my - ny:.1f} {cx:.1f},{cy:.1f} Z", paint, LW_DETAIL)


def _ray(cx: float, cy: float, r: float, degrees: float) -> tuple[float, float]:
    """The point ``r`` from (cx, cy) at ``degrees`` (clockwise from the right)."""
    return cx + math.cos(math.radians(degrees)) * r, cy + math.sin(math.radians(degrees)) * r


def _round(cx: float, cy: float, r: float) -> str:
    """The lit upper left and the shaded lower right of a round head, a third of its radius deep."""
    (x0, y0), (x1, y1) = _ray(cx, cy, 0.92 * r, 170), _ray(cx, cy, 0.92 * r, 290)
    (x2, y2), (x3, y3) = _ray(cx, cy, 0.92 * r, -10), _ray(cx, cy, 0.92 * r, 110)
    lit = _lit(f"M{x0:.1f},{y0:.1f} A{0.92 * r:.1f},{0.92 * r:.1f} 0 0 1 {x1:.1f},{y1:.1f} Q{cx - 0.3 * r:.1f},{cy - 0.4 * r:.1f} {x0:.1f},{y0:.1f} Z", 0.35)
    return lit + _dim(f"M{x2:.1f},{y2:.1f} A{0.92 * r:.1f},{0.92 * r:.1f} 0 0 1 {x3:.1f},{y3:.1f} Q{cx + 0.4 * r:.1f},{cy + 0.5 * r:.1f} {x2:.1f},{y2:.1f} Z", 0.18)


def _head(flower: str, cx: float, cy: float, r: float, paint: str, base: str) -> list[str]:
    """One flower head of ``flower``, its petals in ``paint``, lit from the upper left."""
    dark = _shade(base, 0.35)
    if flower == "rose":  # a round head of petals wrapped round its heart
        return [
            _ell(cx, cy, r, r, paint, 2.4, ' class="bloom"'),
            _round(cx, cy, r),
            _line(f"M{cx - 0.45 * r:.1f},{cy:.1f} Q{cx - 0.4 * r:.1f},{cy - 0.55 * r:.1f} {cx + 0.1 * r:.1f},{cy - 0.5 * r:.1f} "
                  f"Q{cx + 0.55 * r:.1f},{cy - 0.3 * r:.1f} {cx + 0.4 * r:.1f},{cy + 0.15 * r:.1f} Q{cx + 0.2 * r:.1f},{cy + 0.5 * r:.1f} {cx - 0.15 * r:.1f},{cy + 0.4 * r:.1f}", 1.6, stroke=dark),
            _line(f"M{cx - 0.2 * r:.1f},{cy + 0.05 * r:.1f} Q{cx - 0.1 * r:.1f},{cy - 0.3 * r:.1f} {cx + 0.15 * r:.1f},{cy - 0.1 * r:.1f} Q{cx + 0.2 * r:.1f},{cy + 0.2 * r:.1f} {cx - 0.05 * r:.1f},{cy + 0.15 * r:.1f} "
                  f"M{cx - 0.85 * r:.1f},{cy + 0.3 * r:.1f} Q{cx - 0.3 * r:.1f},{cy + 0.85 * r:.1f} {cx + 0.4 * r:.1f},{cy + 0.75 * r:.1f}", 1.6, stroke=dark),
        ]  # fmt: skip
    if flower == "tulip":  # a closed cup of three pointed petals
        return [
            _path(f"M{cx - r:.1f},{cy - 0.6 * r:.1f} Q{cx - r:.1f},{cy + r:.1f} {cx:.1f},{cy + r:.1f} Q{cx + r:.1f},{cy + r:.1f} {cx + r:.1f},{cy - 0.6 * r:.1f} "
                  f"L{cx + 0.45 * r:.1f},{cy - 0.1 * r:.1f} L{cx:.1f},{cy - r:.1f} L{cx - 0.45 * r:.1f},{cy - 0.1 * r:.1f} Z", paint, 2.4, ' class="bloom"'),
            _lit(f"M{cx - 0.9 * r:.1f},{cy - 0.4 * r:.1f} Q{cx - 0.9 * r:.1f},{cy + 0.5 * r:.1f} {cx - 0.35 * r:.1f},{cy + 0.8 * r:.1f} Q{cx - 0.5 * r:.1f},{cy + 0.3 * r:.1f} {cx - 0.45 * r:.1f},{cy:.1f} Z", 0.35),
            _dim(f"M{cx + 0.9 * r:.1f},{cy - 0.4 * r:.1f} Q{cx + 0.9 * r:.1f},{cy + 0.8 * r:.1f} {cx:.1f},{cy + 0.9 * r:.1f} Q{cx + 0.5 * r:.1f},{cy + 0.4 * r:.1f} {cx + 0.45 * r:.1f},{cy:.1f} Z", 0.18),
            _line(f"M{cx:.1f},{cy - 0.7 * r:.1f} L{cx:.1f},{cy + 0.8 * r:.1f}", 1.4, stroke=dark),
        ]  # fmt: skip
    if flower == "lily":  # six pointed petals, the shaded three behind, and three stamens
        out = [_petal(cx, cy, r, 30 + 60 * i, 1.25, 0.6, paint) for i in (0, 1, 2, 3, 4, 5)]
        out += [_line(f"M{cx:.1f},{cy:.1f} L{x:.1f},{y:.1f}", 1.0, stroke=dark) for x, y in (_ray(cx, cy, 0.9 * r, 30 + 60 * i) for i in range(6))]
        out += [_line(f"M{cx:.1f},{cy:.1f} L{x:.1f},{y:.1f}", 1.8, stroke="#7a4a2a") for x, y in (_ray(cx, cy, 0.6 * r, a) for a in (-120, -90, -60))]
        sheen = [
            f'<g transform="rotate({a} {cx:.1f} {cy:.1f})">{_lit(d, 0.35) if -170 < a < 0 else _dim(d, 0.18)}</g>'
            for a in (-150, -90, -30, 30, 90, 150)
            for d in [f"M{cx + 0.2 * r:.1f},{cy:.1f} Q{cx + 0.6 * r:.1f},{cy - 0.32 * r:.1f} {cx + 0.95 * r:.1f},{cy:.1f} Z"]
        ]
        return [f'<g class="bloom">{"".join(out)}</g>', *sheen]
    if flower == "carnation":  # a ruffled round head
        n = 14
        pts = [_ray(cx, cy, (1.0, 0.86)[i % 2] * r, 180 * i / n) for i in range(n * 2)]
        ruffle = [_ray(cx, cy, (0.6, 0.44)[i % 2] * r, 20 * i) for i in range(18)]
        return [
            _path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z", paint, 2.4, ' class="bloom"'),
            _round(cx, cy, 0.9 * r),
            _line("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in ruffle) + " Z", 1.4, stroke=dark),
            _ell(cx, cy, 0.2 * r, 0.2 * r, "none", 1.2),
        ]  # fmt: skip
    if flower == "gerbera":  # a ring of long petals round a dark disc
        out = [_petal(cx, cy, r, 360 / 16 * i, 1.1, 0.3, paint) for i in range(16)]
        return [f'<g class="bloom">{"".join(out)}</g>', _round(cx, cy, 0.78 * r), _ell(cx, cy, 0.32 * r, 0.32 * r, "#4a3524", 1.6), _ell(cx, cy, 0.16 * r, 0.16 * r, "#8a6a3a", 1.0)]
    raise ValueError(f"no flower head {flower!r}")


def _leaf(x: float, y: float, length: float, width: float, angle: float, color: str, veins: int = 0) -> str:
    """A pointed leaf from its stalk at (x, y) out at ``angle`` degrees, ``width`` across at its
    widest, the half that faces the light lit and the other shaded, with ``veins`` a side."""
    n, h = length, 0.69 * width
    up, down = f"C{0.18 * n:.1f},{-h:.1f} {0.7 * n:.1f},{-h:.1f} {n:.1f},0", f"C{0.18 * n:.1f},{h:.1f} {0.7 * n:.1f},{h:.1f} {n:.1f},0"
    a = math.radians(angle)
    lit, dim = (up, down) if math.cos(a) - 0.5 * math.sin(a) > 0 else (down, up)
    ribs = [f"M{t * n:.1f},0 L{(t + 0.14) * n:.1f},{side * 0.27 * width:.1f}" for t in ((i + 1) / (veins + 2) for i in range(veins)) for side in (-1, 1)]
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:g})">'
        + _path(f"M0,0 {up} C{0.7 * n:.1f},{h:.1f} {0.18 * n:.1f},{h:.1f} 0,0 Z", color, LW_DETAIL)
        + _lit(f"M0,0 {lit} Z", 0.2)
        + _dim(f"M0,0 {dim} Z", 0.12)
        + _line(" ".join([f"M0,0 L{0.92 * n:.1f},0", *ribs]), 1.2, stroke=_shade(color, 0.35))
        + "</g>"
    )


#: A bouquet's heads, back row first, and the leaves (x, y, angle) that show round them.
HEADS = (
    (142, 74), (200, 66), (258, 74), (92, 112), (308, 112), (166, 124), (234, 124), (72, 162),
    (328, 162), (124, 174), (200, 178), (276, 174),
)  # fmt: skip
GREENS = (
    (90, 130, -150), (90, 110, -120), (150, 90, -110), (200, 80, -75), (250, 90, -55),
    (310, 110, -45), (310, 130, -20),
)  # fmt: skip


def cut_flowers(paint: str, fill: Fill, label: str | None, flower: str = "rose", pack: str = "bouquet") -> list[str]:
    """Heads of ``flower`` (a mixed bouquet cycles rose, tulip, lily and gerbera), close up: twelve
    over their leaves, hand-tied in a kraft cone (``bouquet``), or ten on their stems in a slim
    open box seen from above (``letterbox``)."""
    _pick(flower, FLOWERS, "flower")
    _pick(pack, PACKS, "pack")
    kinds = ("rose", "tulip", "lily", "gerbera") if flower == "mixed flower" else (flower,)
    stem = _shade(LEAF, 0.2)
    if pack == "letterbox":  # the lid open behind, the flowers laid in tissue
        heads = [(74 + 63 * i, 146 + (i % 2) * 14) for i in range(5)] + [(74 + 63 * i, 214 + (i % 2) * 14) for i in range(5)]
        out = [
            _path("M50,34 L350,34 L372,104 L28,104 Z", _tint(KRAFT, 0.2)),
            _dim("M44,84 L356,84 L370,103 L30,103 Z", 0.12),
            _rect(28, 104, 344, 258, KRAFT, 4),
            _rect(42, 116, 316, 228, _tint(KRAFT, 0.55), 2, LW_DETAIL),
            _dim("M42,116 L358,116 L358,128 L54,128 L54,344 L42,344 Z", 0.14),
            _lit("M30,348 L370,348 L370,360 L30,360 Z", 0.3),
        ]
        out += [_line(f"M{x:.1f},{y:.1f} L{200 + (x - 200) * 0.75:.1f},336", 5.0, stroke=stem) for x, y in heads]
        out += [_leaf(x, y, 62, 30, a, LEAF, 2) for x, y, a in ((96, 318, -70), (150, 322, -110), (212, 320, -65), (256, 322, -110), (312, 318, -100))]
        out += [_rect(104, 296, 192, 22, "#e9e2d2", 3, LW_DETAIL), _dim("M106,308 L294,308 L294,316 L106,316 Z", 0.12)]
        r = 33.0
    else:
        heads = list(HEADS)
        out = [_shadow(200, 354, 90)]
        out += [_line(f"M{200 + dx * 0.4:.1f},300 L{200 + dx:.1f},358", 7.0, stroke=stem) for dx in (-44, -26, -8, 10, 28, 44)]
        out += [_path("M34,186 L52,104 Q200,60 348,104 L366,186 Q200,250 34,186 Z", _tint(KRAFT, 0.25))]
        out += [_leaf(x, y, 66, 38, a, LEAF, 3) for x, y, a in GREENS]
        r = 37.0
    for i, (x, y) in enumerate(heads):
        out += _head(kinds[i % len(kinds)], x, y, r, paint, fill.base)
    if pack == "bouquet":
        out += [
            _path("M32,176 Q110,226 200,222 Q290,226 368,176 L246,336 L154,336 Z", KRAFT),
            _lit("M36,182 Q74,206 116,214 L176,334 L156,334 Z", 0.28),
            _dim("M364,182 Q326,206 290,214 L226,334 L244,334 Z", 0.16),
            _line("M116,214 L180,334 M290,214 L222,334", 1.2, " stroke-opacity=\".45\""),
            _path("M130,292 L270,292 L252,318 L148,318 Z", "#d6b56a", LW_DETAIL),
            _path("M200,304 Q160,270 156,304 Q160,330 200,304 Q240,270 244,304 Q240,330 200,304 Z", "#e2c582", LW_DETAIL),
        ]
    return _label(out, label)


# --------------------------------------------------------------------------
# House plants
# --------------------------------------------------------------------------


def _pot(paint: str, base: str, pot: str) -> list[str]:
    """The pot in the record's fill, its rim at y=222: a glazed ceramic, a ribbed plastic or a
    riveted metal one, lit down its left side and shaded down its right."""
    body = "M92,240 L308,240 L284,362 L116,362 Z"
    out = [
        _path(body, paint),
        _lit("M98,248 L134,248 L148,358 L119,358 Z", 0.3),
        _dim("M258,248 L304,248 L281,358 L242,358 Z", 0.18),
        _rect(80, 218, 240, 30, _tint(base, 0.12), 6),
        _dim("M94,248 L306,248 L304,258 L96,258 Z", 0.2),
    ]
    if pot == "ceramic":
        out.append(_highlight("M112,262 L126,346", 8, 0.55))
    elif pot == "plastic":
        out.append(_line(" ".join(f"M{97 + i * 4.6:.1f},{270 + i * 22} L{303 - i * 4.6:.1f},{270 + i * 22}" for i in range(4)), 1.8))
    elif pot == "metal":
        out += [_line("M100,276 L300,276 M111,332 L289,332", 2.6), *[_ell(x, y, 4, 4, _tint(base, 0.5), 1.0) for y in (276, 332) for x in (136, 200, 264)]]
    else:
        raise ValueError(f"no pot {pot!r}: one of {', '.join(POTS)}")
    return out


def _blade(x: float, base: float, tip: tuple[float, float], w: float, color: str) -> str:
    """A stiff upright blade ``2 * w`` wide at (x, base), bowed to its ``tip``, lit on its left."""
    tx, ty = tip
    mx, my = x + (tx - x) * 0.35, base + (ty - base) * 0.6
    left, right = f"Q{mx - 1.5 * w:.1f},{my:.1f} {tx:.1f},{ty:.1f}", f"Q{mx + 1.5 * w:.1f},{my:.1f} {x + w:.1f},{base:.1f}"
    return (
        _path(f"M{x - w:.1f},{base:.1f} {left} {right} Z", color, LW_DETAIL)
        + _lit(f"M{x - w:.1f},{base:.1f} {left} Q{mx - 0.4 * w:.1f},{my:.1f} {x - 0.3 * w:.1f},{base:.1f} Z", 0.24)
        + _dim(f"M{x + 0.4 * w:.1f},{base:.1f} Q{mx + 0.6 * w:.1f},{my:.1f} {tx:.1f},{ty:.1f} {right} Z", 0.14)
    )


def _across(x: float, base: float, tip: tuple[float, float], w: float, t: float) -> tuple[float, float, float]:
    """A blade's middle (x, y) and half width, ``t`` of the way up it."""
    mx, my = x + (tip[0] - x) * 0.35, base + (tip[1] - base) * 0.6
    u = 1 - t
    return u * u * x + 2 * u * t * mx + t * t * tip[0], u * u * base + 2 * u * t * my + t * t * tip[1], u * u * w + 3 * u * t * w


def _moth(x: float, y: float, r: float) -> str:
    """A moth orchid's bloom: three narrow sepals behind two broad petals, and its lip."""
    white, blush = "#f3eef6", "#e4d3ea"
    out = [_petal(x, y, r, a, 1.05, 0.7, blush) for a in (-90, 35, 145)]
    out += [_ell(x + side * 0.5 * r, y - 0.12 * r, 0.56 * r, 0.48 * r, white, LW_DETAIL) for side in (-1, 1)]
    out += [_dim(f"M{x + 0.1 * r:.1f},{y + 0.1 * r:.1f} Q{x + 0.7 * r:.1f},{y + 0.1 * r:.1f} {x + 1.0 * r:.1f},{y - 0.2 * r:.1f} Q{x + 0.9 * r:.1f},{y + 0.45 * r:.1f} {x + 0.1 * r:.1f},{y + 0.1 * r:.1f} Z", 0.12)]
    return "".join([*out, _petal(x, y, r, 90, 0.6, 0.5, "#b8327a"), _ell(x, y, 0.13 * r, 0.13 * r, "#e8c040", 1.0)])


def _heart(x: float, y: float, r: float, angle: float, color: str) -> str:
    """A heart-shaped leaf hung from (x, y), its tip ``1.5 * r`` off at ``angle`` degrees."""
    half = f"C{-0.5 * r:.1f},{{0}}{0.5 * r:.1f} {-0.2 * r:.1f},{{0}}{1.05 * r:.1f} {0.35 * r:.1f},{{0}}{0.85 * r:.1f} Q{0.95 * r:.1f},{{0}}{0.6 * r:.1f} {1.5 * r:.1f},0"
    a = math.radians(angle)
    lit, dim = ("-", "") if math.cos(a) - 0.5 * math.sin(a) > 0 else ("", "-")
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:g})">'
        + "".join(_path(f"M0,0 {half.format(side)} Z", color, LW_DETAIL) for side in ("-", ""))
        + _lit(f"M0,0 {half.format(lit)} Z", 0.2)
        + _dim(f"M0,0 {half.format(dim)} Z", 0.1)
        + "</g>"
    )


def _split_leaf(x: float, y: float, r: float, angle: float, color: str) -> str:
    """A monstera's leaf from its stalk at (x, y): a broad heart ``2 * r`` long, its edge cut in
    toward the midrib between its lobes."""

    def side(sign: int) -> str:
        edge = [(-0.22, 0.5), (0.2, 0.92), (0.62, 0.95), (1.02, 0.82), (1.4, 0.58), (2.0, 0.0)]
        d = []
        for i, ((x0, y0), (x1, y1)) in enumerate(itertools.pairwise(edge)):
            d.append(f"Q{(x0 + x1) / 2 * r:.1f},{sign * (max(y0, y1) + 0.1) * r:.1f} {x1 * r:.1f},{sign * y1 * r:.1f}")
            if i < 4:  # the cut, narrow at the edge and round at its end
                d.append(f"L{(x1 - 0.12) * r:.1f},{sign * 0.36 * r:.1f} L{(x1 + 0.08) * r:.1f},{sign * y1 * 0.97 * r:.1f}")
        return f"M0,0 L{-0.22 * r:.1f},{sign * 0.5 * r:.1f} " + " ".join(d) + " Z"

    a = math.radians(angle)
    lit = -1 if math.cos(a) - 0.5 * math.sin(a) > 0 else 1
    ribs = " ".join(f"M{t * r:.1f},0 L{(t + 0.22) * r:.1f},{s * 0.5 * r:.1f}" for t in (0.1, 0.5, 0.9, 1.25) for s in (-1, 1))
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:g})">'
        + "".join(_path(side(sign), color, LW_DETAIL) for sign in (-1, 1))
        + _lit(side(lit), 0.18)
        + _dim(side(-lit), 0.12)
        + _line(f"M0,0 L{1.9 * r:.1f},0 {ribs}", 1.4, stroke=_tint(color, 0.35))
        + "</g>"
    )


def _strap(x1: float, y1: float, rise: float, w: float) -> str:
    """A spider plant's leaf: a long strap out of the pot that arches over to (x1, y1), pale down
    its middle."""
    x0, y0 = CX + (x1 - CX) * 0.12, 224.0
    cx, cy = x0 + (x1 - x0) * 0.45, min(y0, y1) - rise
    outer, inner = f"Q{cx:.1f},{cy - w:.1f} {x1:.1f},{y1:.1f}", f"Q{cx:.1f},{cy + w:.1f} {x0 + w / 2:.1f},{y0:.1f}"
    return (
        _path(f"M{x0 - w / 2:.1f},{y0:.1f} {outer} {inner} Z", "#4f8a3f", LW_DETAIL)
        + _path(f"M{x0 - w / 6:.1f},{y0:.1f} Q{cx:.1f},{cy - w / 2.6:.1f} {x1:.1f},{y1:.1f} Q{cx:.1f},{cy + w / 2.6:.1f} {x0 + w / 6:.1f},{y0:.1f} Z", "#e6efc8", 0.0, stroke="none")
    )


def _plant(kind: str) -> list[str]:
    """The plant of ``kind``, close up, from the pot's rim at y=222 to the top of the product
    area. The pot is drawn over its foot; what hangs in front of the pot is :func:`_trail`."""
    if kind == "orchid":  # broad basal leaves, two staked arching stems of moth-shaped blooms
        out = [_leaf(200, 232, 150, 50, a, "#4f7d3a") for a in (-162, -18, -148, -32)]
        out += [_line("M190,230 Q180,120 116,62 M210,230 Q222,120 286,62", 4, stroke="#5f7d3a")]
        blooms = ((62, 122), (338, 122), (72, 66), (328, 66), (128, 62), (272, 62), (200, 66), (118, 122), (282, 122), (172, 118), (230, 118), (200, 170))
        return out + [_moth(x, y, 36) for x, y in blooms]
    if kind == "echeveria":  # a low rosette of thick pointed leaves, seen a little from above
        out = []
        for ring, (n, reach, color) in enumerate(((14, 162, "#7fa696"), (12, 128, "#8fb3a3"), (9, 92, "#a9c7b6"), (6, 56, "#c0d8ca"))):
            rays = sorted((360 / n * (i + 0.5 * (ring % 2)) for i in range(n)), key=lambda a: math.sin(math.radians(a)))
            for a in rays:  # the ring is squashed, so a leaf at the side is longer than one in front
                x, y = _ray(0, 0, reach, a)
                out.append(_leaf(CX, 136, math.hypot(x, 0.62 * y), 58 - 9 * ring, round(math.degrees(math.atan2(0.62 * y, x)), 1), color))
        return out
    if kind == "christmas cactus":  # arching chains of flat segments, a bloom at each tip
        out = []
        for tx, ty, top in ((60, 96, 60), (340, 96, 60), (118, 66, 50), (282, 66, 50), (200, 70, 90), (58, 180, 70), (342, 180, 70), (104, 140, 80), (296, 140, 80), (160, 104, 90), (240, 104, 90)):
            pts = []
            for i in range(6):
                t = i / 5
                cx, cy = 200 + (tx - 200) * 0.45, min(228, ty) - top * 0.6
                pts.append(((1 - t) ** 2 * (200 + (tx - 200) * 0.3) + 2 * t * (1 - t) * cx + t * t * tx, (1 - t) ** 2 * 228 + 2 * t * (1 - t) * cy + t * t * ty))
            for (x0, y0), (x1, y1) in itertools.pairwise(pts):
                out.append(_leaf(x0, y0, 1.2 * math.hypot(x1 - x0, y1 - y0) + 6, 32, round(math.degrees(math.atan2(y1 - y0, x1 - x0)), 1), "#4f8a45"))
            down = round(math.degrees(math.atan2(60, tx - 200)), 1)  # out from the pot, and down
            out += [_petal(tx, ty, 26, down + a, 1.3, 0.45, c) for a, c in ((-50, "#e2689a"), (50, "#e2689a"), (0, "#d8336f"))]
        return out
    if kind == "monstera":  # big split heart leaves on long stalks
        leaves = ((150, 130, 58, -152), (250, 130, 58, -28), (176, 126, 50, -112), (228, 126, 50, -68), (140, 186, 52, 172), (260, 186, 52, 8), (200, 200, 58, -90))
        out = [_line(f"M200,236 Q{(200 + x) / 2:.0f},{y + 30} {x},{y}", 5, stroke="#3f6e2e") for x, y, _, _ in leaves]
        return out + [_split_leaf(x, y, r, a, "#2f6b2a" if i % 2 else "#3a7a34") for i, (x, y, r, a) in enumerate(leaves)]
    if kind == "peace lily":  # glossy lance leaves and white spathes on stalks
        out = []
        for x, y in ((122, 84), (276, 78), (202, 88)):
            out += [_line(f"M{x},{y} Q{x},{y + 80} 200,236", 4, stroke="#3f6e2e"), _leaf(x, y + 14, 74, 58, -90 + (x - 200) * 0.15, "#f7f6ef"), _line(f"M{x},{y} L{x + (x - 200) * 0.05:.0f},{y - 30}", 7, stroke="#e8dca0")]
        for a, n in ((-170, 164), (-10, 164), (-154, 176), (-26, 176), (-136, 172), (-44, 172), (-116, 150), (-64, 150), (-90, 128)):
            out.append(_leaf(200, 232, n, 58, a, "#2f6b33" if a % 4 else "#3b7d3f", 4))
        return out
    if kind == "snake plant":  # stiff upright banded blades with a pale edge
        out = []
        blades = ((116, (52, 92)), (284, (348, 92)), (146, (98, 44)), (254, (302, 44)), (184, (160, 30)), (220, (244, 34)), (130, (128, 108)), (270, (274, 112)), (200, (204, 76)))
        for x, tip in blades:
            out += [_blade(x, 234, tip, 24, "#c9c878"), _blade(x, 234, (tip[0], tip[1] + 10), 18, "#3d6b3a")]
            bands = [_across(x, 234, (tip[0], tip[1] + 10), 18, t / 10) for t in range(1, 9)]
            out.append(_line(" ".join(f"M{bx - bw * 0.7:.1f},{by:.1f} L{bx:.1f},{by - 5:.1f} L{bx + bw * 0.7:.1f},{by:.1f}" for bx, by, bw in bands), 2.0, stroke="#a7c48c"))
        return out
    if kind == "pothos":  # a mound of heart leaves
        spots = ((90, 150, -160), (310, 150, -20), (120, 96, -140), (280, 96, -40), (172, 76, -110), (228, 76, -70), (84, 196, 160), (316, 196, 20),
                 (150, 136, -150), (250, 136, -30), (200, 122, -90), (130, 184, 170), (270, 184, 10), (178, 176, 110), (222, 176, 70), (200, 158, 90))  # fmt: skip
        return [_heart(x, y, 36, a, "#5d9a3c" if i % 2 else "#6aa845") for i, (x, y, a) in enumerate(spots)]
    if kind == "calathea":  # upright oval leaves striped dark and light
        out = []
        for a, n in ((-168, 166), (-12, 166), (-148, 184), (-32, 184), (-126, 190), (-54, 190), (-106, 186), (-74, 186), (-90, 150)):
            x, y = _ray(200, 238, 0.3 * n, a)
            out += [_line(f"M200,238 L{x:.1f},{y:.1f}", 4, stroke="#7a3a4a"), _leaf(x, y, 0.75 * n, 70, a, "#5c9054")]
            bars = " ".join(f"M{t * n:.1f},{s * 3} L{(t + 0.07) * n:.1f},{s * h}" for t, h in ((0.12, 15), (0.22, 20), (0.32, 21), (0.42, 19), (0.52, 13)) for s in (-1, 1))
            out.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:g})">{_line(bars, 5, stroke="#203d22")}</g>')
        return out
    if kind == "spider plant":  # arching striped straps
        out = [_strap(200 + s * x, y, rise, 27) for x, y, rise in ((26, 34, 10), (72, 40, 20), (118, 56, 40), (152, 96, 60), (168, 146, 80), (166, 196, 96), (150, 232, 120), (112, 150, 96), (60, 120, 80)) for s in (-1, 1)]
        return [*out, _strap(204, 60, 10, 27)]
    if kind == "aloe vera":  # thick upright toothed spears
        out = []
        for x, tip in ((140, (36, 140)), (260, (364, 140)), (150, (70, 74)), (250, (330, 74)), (166, (128, 40)), (234, (272, 40)), (186, (176, 30)), (214, (226, 34)), (150, (110, 124)), (250, (290, 124)), (200, (202, 80))):
            out.append(_blade(x, 236, tip, 27, "#7da36a"))
            edge = [_across(x, 236, tip, 27, t / 10) for t in range(1, 9)]
            out.append(_line(" ".join(f"M{ex + s * ew * 0.92:.1f},{ey:.1f} l{s * 6},-4" for ex, ey, ew in edge for s in (-1, 1)), 1.6))
            out.append(_line(" ".join(f"M{ex + s * ew * 0.3:.1f},{ey:.1f} l0,-5" for ex, ey, ew in edge for s in (-1, 1)), 2.0, stroke="#cfe0bd"))
        return out
    raise ValueError(f"no house plant {kind!r}: one of {', '.join(KINDS)}")


def _trail(kind: str) -> list[str]:
    """What hangs over the pot's rim, in front of it: a pothos's vines and a spider plant's
    plantlets on their runners."""
    out = []
    if kind == "pothos":
        for side in (-1, 1):
            out.append(_line(f"M{200 + side * 90},226 Q{200 + side * 146},240 {200 + side * 142},340", 3, stroke="#4f7d3a"))
            out += [_heart(200 + side * dx, dy, 24, 90 - side * lean, "#6aa845") for dx, dy, lean in ((112, 214, 30), (140, 250, -20), (134, 286, 40), (142, 322, 0))]
        out.append(_heart(160, 214, 28, 100, "#5d9a3c"))
        out.append(_heart(232, 214, 28, 80, "#6aa845"))
    elif kind == "spider plant":
        for x, y in ((56, 306), (346, 290)):
            out.append(_line(f"M200,222 Q{200 + (x - 200) * 0.9:.0f},180 {x},{y}", 2.4, stroke="#8a9a5a"))
            out += [_leaf(x, y, 36, 14, a, "#4f8a3f") for a in (160, 20, 125, 55, 90, -150, -30)]
    return out


def house_plant(paint: str, fill: Fill, label: str | None, kind: str = "monstera", pot: str = "ceramic") -> list[str]:
    """A house plant of ``kind``, close up, in a ``pot`` painted in the record's fill."""
    _pick(pot, POTS, "pot")
    out = [_shadow(200, 354, 110)]
    out += _plant(_pick(kind, KINDS, "house plant"))
    out += _pot(paint, fill.base, pot)
    out += _trail(kind)
    return _label(out, label)


# --------------------------------------------------------------------------
# Plant food
# --------------------------------------------------------------------------


def _motif(plant: str, cx: float, cy: float) -> list[str]:
    """The plant a feed is for, on its pack: a bloom for a flowering plant, else a leaf."""
    if plant in ("orchid", "rose"):
        head = "rose" if plant == "rose" else "lily"
        return _head(head, cx, cy, 20, "#d8336f" if plant == "rose" else "#f3eef6", "#d8336f")
    if plant == "cactus":
        return [_rect(cx - 10, cy - 28, 20, 52, "#4f8a45", 10, LW_DETAIL), _rect(cx - 26, cy - 8, 12, 24, "#4f8a45", 6, LW_DETAIL)]
    if plant == "tomato":
        return [_ell(cx, cy, 20, 18, "#d23a2a", LW_DETAIL), _path(f"M{cx - 10},{cy - 16} L{cx},{cy - 10} L{cx + 10},{cy - 16} L{cx + 4},{cy - 8} Z", LEAF, 1.0)]
    if plant == "citrus tree":
        return [_ell(cx + 6, cy + 6, 20, 20, "#f0a020", LW_DETAIL), _leaf(cx + 6, cy - 13, 26, 14, -150, LEAF)]
    if plant != "house plant":
        raise ValueError(f"no plant food motif {plant!r}: one of {', '.join(PLANTS)}")
    return [
        _line(f"M{cx},{cy + 28} L{cx},{cy - 4}", 2.0, stroke=_shade(LEAF, 0.2)),
        _leaf(cx, cy + 12, 32, 18, -150, "#6aa845"),
        _leaf(cx, cy + 8, 32, 18, -30, LEAF),
        _leaf(cx, cy, 30, 20, -90, LEAF),
    ]


def plant_food(paint: str, fill: Fill, label: str | None, form: str = "liquid", plant: str = "house plant") -> list[str]:
    """A ``liquid`` feed's broad handled bottle with its measuring cap beside it, a carton of
    ``feed sticks`` with sticks out of its top, or a tub of ``granules`` with a scoop on its lid;
    the pack in the record's fill, lit from the left, and the plant it feeds on its panel."""
    _pick(form, FORMS, "plant food form")
    dark = _shade(fill.base, 0.25)
    out = [_shadow(200, 354, 150)]
    if form == "liquid":
        out += [
            _path("M58,196 Q58,112 138,100 L206,100 Q300,112 300,196 L300,344 Q300,362 282,362 L76,362 Q58,362 58,344 Z", paint),
            _path("M236,146 Q276,160 276,204 L276,232 Q276,244 264,244 Q252,244 252,232 L252,206 Q252,184 232,174 Q222,152 236,146 Z", dark, LW_DETAIL),
            _lit("M66,200 Q66,124 136,108 L152,108 Q92,130 90,200 L90,354 L78,354 Q66,354 66,340 Z", 0.35),
            _dim("M280,170 Q293,184 293,204 L293,342 Q293,355 280,355 L254,355 L254,262 Q280,262 284,232 Z", 0.18),
            _rect(132, 30, 80, 72, dark, 8),
            _line(" ".join(f"M{x},42 L{x},92" for x in range(146, 206, 12)), 2.0),
            _highlight("M140,42 L140,90", 5, 0.5),
            _rect(94, 206, 146, 128, "#fbfaf6", 8, LW_DETAIL),
            _path("M296,268 L372,268 L362,362 L306,362 Z", _tint(fill.base, 0.55), LW_DETAIL),
            _path("M301,312 L367,312 L362,362 L306,362 Z", "#7a4a2a", LW_DETAIL),
            _line("M346,284 L362,284 M348,298 L361,298", 1.6),
            _highlight("M308,278 L314,350", 5, 0.5),
        ]
        cx, cy = 167, 270
    elif form == "feed sticks":
        out += [_path(f"M{x - 9},120 L{x - 9},50 L{x},34 L{x + 9},50 L{x + 9},120 Z", "#7ab648", LW_DETAIL) for x in (104, 146, 188, 230, 272)]
        out += [
            _path("M50,112 L300,112 L300,362 L50,362 Z", paint),
            _path("M50,112 L96,82 L350,82 L300,112 Z", _tint(fill.base, 0.35)),
            _path("M300,112 L350,82 L350,332 L300,362 Z", dark),
            _lit("M54,116 L84,116 L84,358 L54,358 Z", 0.3),
            _dim("M54,340 L296,340 L296,358 L54,358 Z", 0.14),
            _rect(92, 158, 168, 164, "#fbfaf6", 8, LW_DETAIL),
        ]
        # the sticks stand in the carton's open top, in front of its back edge
        out += [_path(f"M{x - 9},104 L{x - 9},50 L{x},34 L{x + 9},50 L{x + 9},104 Z", "#7ab648", LW_DETAIL) for x in (124, 164, 204, 244, 284)]
        cx, cy = 176, 240
    else:
        out += [
            _path("M50,130 L350,130 L330,344 Q328,362 310,362 L90,362 Q72,362 70,344 Z", paint),
            _lit("M58,136 L104,136 L116,356 L92,356 Q78,356 76,342 Z", 0.3),
            _dim("M296,136 L342,136 L324,342 Q322,356 308,356 L278,356 Z", 0.18),
            _rect(38, 96, 324, 38, dark, 10),
            _highlight("M54,106 L340,106", 5, 0.45),
            _path("M96,58 L196,58 Q194,96 146,96 Q98,96 96,58 Z", "#d9d4c8", LW_DETAIL),
            _path("M102,58 Q146,28 190,58 Z", "#a8794a", LW_DETAIL),
            _path("M194,62 L306,50 Q318,58 306,68 L192,76 Z", "#d9d4c8", LW_DETAIL),
            _rect(118, 164, 164, 160, "#fbfaf6", 8, LW_DETAIL),
        ]
        cx, cy = 200, 244
    out.append(f'<g transform="translate({cx} {cy}) scale(2)">{"".join(_motif(plant, 0, 0))}</g>')
    return _label(out, label)


SHAPES = {"cut_flowers": cut_flowers, "house_plant": house_plant, "plant_food": plant_food}
register(SHAPES)
