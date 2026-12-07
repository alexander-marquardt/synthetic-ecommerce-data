"""Household bags and wraps for the retail drawing kit (gen#962): trash bags, food bags, food wrap.

=================  ===========================================  ================================
shape              draws                                        params
=================  ===========================================  ================================
trash_bag          a full trash bag in the bag's color,         closure (drawstring, tie handle,
                   standing, closed at its neck                 flap tie), use (bathroom,
                                                                kitchen, outdoor: the bag's size)
zip_bag            a clear food bag standing up, its seal       closure (zip seal, slider, fold
                   along the top and what it holds inside       top), kind (freezer draws a
                                                                write-on panel and a snowflake,
                                                                sandwich a slice of bread, snack
                                                                crackers), bag_size (small,
                                                                medium, large)
wrap_box           a long box of food wrap a little from its    material (aluminum foil, plastic
                   left, a sheet pulled from under its lid      wrap, parchment paper, wax
                   and laid out on the counter before it        paper), roll (regular, large,
                                                                jumbo: the box's length), grade
                                                                (extra wide draws a deeper box)
=================  ===========================================  ================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a bag's ``closure`` or a box's ``material`` draws what it states (gen#512). A trash
bag is painted in the SKU's color. A food bag is clear film, its seal track in the paint, and a
wrap box is painted with a band and a sheet in the material's own color: both are sold without a
color.

Each one is drawn large, lit across its front (``kit_cleaning._lit``) and standing on a ground
shadow (``class="ground"``, which the fill measure does not count), so that every size of it,
and every pack of copies :mod:`pack_copies` lays out, paints over half the product area
(gen#1213, ``tests/test_fill_cleaning_1213.py``). The sizes a param sets still differ, but by
less than the real bags do: the smallest is drawn at the floor, the largest near the area's edge.
"""

from __future__ import annotations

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
from synthetic_ecommerce_data.domains.retail.kit_cleaning import BASE, _ground, _lit, _side
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: A trash bag's half width and the height of its neck by ``use``: a bathroom bin's bag is the
#: smallest.
TRASH_SIZES = {"bathroom": (136, 120), "kitchen": (146, 106), "outdoor": (156, 94)}
#: A food bag's width and height by ``bag_size``.
BAG_SIZES = {"small": (250, 262), "medium": (276, 288), "large": (304, 314)}
#: A wrap box's length by ``roll``: a longer roll comes in a longer box.
ROLL_LENGTHS = {"regular": 246, "large": 268, "jumbo": 282}
#: Each wrap's own color: the sheet and the band on its box.
MATERIALS = {
    "aluminum foil": "#c4cad1",
    "plastic wrap": "#d9edf4",
    "parchment paper": "#e2c99a",
    "wax paper": "#f0e6c2",
}
#: The clear film of a food bag, and the bread and crackers seen through it.
FILM = "#eaf4f8"
BREAD = "#e2b877"
CRACKER = "#d9a55c"
#: The blue of a freezer bag's snowflake.
FROST = "#4f86b8"


def _trash_closure(cx: float, neck: float, paint: str, closure: str) -> list[str]:
    """The neck of a trash bag, closed as ``closure`` closes it."""
    if closure == "drawstring":
        cord = _tint(paint, 0.55)
        return [
            _rect(cx - 26, neck - 12, 52, 20, _shade(paint, 0.15), 6, LW_DETAIL),
            _path(
                f"M{cx - 10},{neck - 10} Q{cx - 60},{neck - 72} {cx - 8},{neck - 62} "
                f"Q{cx + 2},{neck - 36} {cx - 2},{neck - 10} Z",
                cord,
                LW_DETAIL,
            ),  # fmt: skip
            _path(
                f"M{cx + 10},{neck - 10} Q{cx + 60},{neck - 72} {cx + 8},{neck - 62} "
                f"Q{cx - 2},{neck - 36} {cx + 2},{neck - 10} Z",
                cord,
                LW_DETAIL,
            ),  # fmt: skip
        ]
    if closure == "tie handle":
        return [
            _path(
                f"M{cx - 12},{neck} L{cx - 64},{neck - 60} L{cx - 38},{neck - 66} "
                f"L{cx + 2},{neck - 16} Z",
                paint,
                LW_DETAIL,
            ),  # fmt: skip
            _path(
                f"M{cx + 12},{neck} L{cx + 64},{neck - 60} L{cx + 38},{neck - 66} "
                f"L{cx - 2},{neck - 16} Z",
                paint,
                LW_DETAIL,
            ),  # fmt: skip
            _ell(cx, neck - 14, 17, 12, _shade(paint, 0.2), LW_DETAIL),
        ]
    # flap tie: four narrow flaps knotted in pairs
    out = []
    for dx, tip in ((-44, -52), (-16, -64), (16, -64), (44, -52)):
        out.append(_path(f"M{cx + dx * 0.3 - 6},{neck} L{cx + dx},{neck + tip} "
                         f"L{cx + dx * 0.3 + 6},{neck - 4} Z", paint, LW_DETAIL))  # fmt: skip
    out.append(_ell(cx, neck - 8, 15, 10, _shade(paint, 0.2), LW_DETAIL))
    return out


def trash_bag(paint: str, fill: Fill, label: str | None, closure: str = "drawstring",
              use: str = "kitchen") -> list[str]:  # fmt: skip
    """A full trash bag in its color, standing, its neck closed by ``closure``: a broad, soft
    body that fills out to its shoulders, the creases running down from its gathered neck."""
    half, neck = TRASH_SIZES[use]
    cx, bottom = 200, BASE
    height = bottom - neck
    shoulder = neck + height * 0.22
    body = (
        f"M{cx - 20},{neck} C{cx - half * 0.55},{neck + 6} {cx - half},{shoulder - 24} "
        f"{cx - half},{shoulder + 20} L{cx - half + 2},{bottom - 44} "
        f"C{cx - half + 4},{bottom - 6} {cx - half * 0.6},{bottom} {cx},{bottom} "
        f"C{cx + half * 0.6},{bottom} {cx + half - 4},{bottom - 6} {cx + half - 2},{bottom - 44} "
        f"L{cx + half},{shoulder + 20} C{cx + half},{shoulder - 24} {cx + half * 0.55},{neck + 6} "
        f"{cx + 20},{neck} Z"
    )  # fmt: skip
    out = [_ground(cx - half + 12, cx + half - 12), _path(body, paint), *_lit(body)]
    for dx, reach in ((-0.62, 0.55), (-0.25, 0.8), (0.2, 0.7), (0.58, 0.5)):
        crease = (f"M{cx + dx * 30},{neck + 12} Q{cx + dx * half * 0.7},{neck + height * 0.4} "
                  f"{cx + dx * half},{neck + height * reach}")  # fmt: skip
        out.append(_line(crease, 1.0))
    out += _trash_closure(cx, neck, paint, closure)
    out.append(_highlight(f"M{cx - half + 22},{shoulder + 10} L{cx - half + 22},{bottom - 56}",
                          7, 0.5))  # fmt: skip
    return _label(out, label)


def _bag_kind(x0: float, y0: float, w: float, h: float, kind: str) -> list[str]:
    """What a food bag's ``kind`` shows: a freezer bag's write-on panel and snowflake, the slice
    of bread in a sandwich bag, the crackers in a snack bag."""
    cx, cy = x0 + w / 2, y0 + h / 2 + 18
    if kind == "freezer":
        out = [_rect(x0 + 20, y0 + 56, w * 0.5, h * 0.3, "#ffffff", 3, LW_DETAIL)]
        out += [_line(f"M{x0 + 30},{y0 + 74 + 14 * i} L{x0 + w * 0.5 + 10},{y0 + 74 + 14 * i}",
                      0.8) for i in range(int(h * 0.3 // 14) - 1)]  # fmt: skip
        sx, sy = x0 + w - 52, y0 + 92
        out += [_line(f"M{sx - 22},{sy} L{sx + 22},{sy} M{sx - 11},{sy - 19} L{sx + 11},{sy + 19} "
                      f"M{sx - 11},{sy + 19} L{sx + 11},{sy - 19}", 3.0, stroke=FROST)]  # fmt: skip
        return out
    if kind == "sandwich":
        r = min(w, h) * 0.3
        return [_path(f"M{cx - r},{cy + r} L{cx - r},{cy - r * 0.3} Q{cx - r},{cy - r * 1.1} "
                      f"{cx},{cy - r} Q{cx + r},{cy - r * 1.1} {cx + r},{cy - r * 0.3} "
                      f"L{cx + r},{cy + r} Z", BREAD, LW_DETAIL)]  # fmt: skip
    # snack: a few crackers
    return [_ell(cx + dx, cy + dy, 24, 24, CRACKER, LW_DETAIL)
            for dx, dy in ((-46, 14), (0, -14), (44, 18), (8, 40))]  # fmt: skip


def zip_bag(paint: str, fill: Fill, label: str | None, closure: str = "zip seal",
            kind: str = "sandwich", bag_size: str = "medium") -> list[str]:  # fmt: skip
    """A clear food bag standing up: its seal along the top and what it holds inside, seen
    through the film."""
    w, h = BAG_SIZES[bag_size]
    x0, y0 = 200 - w / 2, BASE - h
    x1 = x0 + w
    body = (f"M{x0 + 8},{y0} L{x1 - 8},{y0} Q{x1},{y0} {x1},{y0 + 8} L{x1},{BASE - 10:g} "
            f"Q{x1 - w / 2},{BASE + 4:g} {x0},{BASE - 10:g} L{x0},{y0 + 8} "
            f"Q{x0},{y0} {x0 + 8},{y0} Z")  # fmt: skip
    out = [_ground(x0 + 14, x1 - 14), _path(body, FILM)]
    out += _bag_kind(x0, y0, w, h, kind)
    out += _lit(body)
    if closure == "fold top":
        out += [
            _path(
                f"M{x0},{y0 + 8} Q{x0},{y0} {x0 + 8},{y0} L{x1 - 8},{y0} Q{x1},{y0} {x1},{y0 + 8} "
                f"L{x1},{y0 + 34} L{x0},{y0 + 34} Z",
                _shade(FILM, 0.1),
                LW_DETAIL,
            ),  # fmt: skip
            _line(f"M{x0},{y0 + 34} L{x1},{y0 + 34}", 1.0, ' stroke-dasharray="6 3"'),
        ]
    else:
        out.append(_rect(x0 + 4, y0 + 14, w - 8, 14, _tint(paint, 0.3), 3, LW_DETAIL))
        if closure == "slider":
            out.append(_rect(x1 - 46, y0 + 6, 30, 30, _shade(paint, 0.35), 4, LW_DETAIL))
    out.append(_highlight(f"M{x0 + 18},{y0 + 50} L{x0 + 18},{BASE - 26:g}", 6, 0.6))
    return _label(out, label)


def wrap_box(paint: str, fill: Fill, label: str | None, material: str = "aluminum foil",
             roll: str = "regular", grade: str = "everyday") -> list[str]:  # fmt: skip
    """A long box of food wrap a little from its left, its lid closed over the roll and a sheet
    of the wrap pulled from under the lid's cutting edge, down its front and out on the counter
    before it."""
    length = ROLL_LENGTHS[roll]
    height = 116 if grade == "extra wide" else 100
    dx, dy = 40, 34
    sheet = MATERIALS[material]
    x0 = 200 - (length + dx) / 2
    x1 = x0 + length
    y1 = 236.0
    y0 = y1 - height
    lid = y0 + height * 0.42  # the lid's cutting edge across the front
    front = f"M{x0},{y0} L{x1},{y0} L{x1},{y1} L{x0},{y1} Z"
    solid = fill.pattern == "solid"
    out = [
        _ground(x0 + 10, x1 + dx - 14),
        _path(
            f"M{x0},{y0} L{x0 + dx},{y0 - dy} L{x1 + dx},{y0 - dy} L{x1},{y0} Z",
            _tint(fill.base, 0.12) if solid else paint,
        ),  # fmt: skip
        _side(f"M{x1},{y0} L{x1 + dx},{y0 - dy} L{x1 + dx},{y1 - dy} L{x1},{y1} Z", fill),
        _path(front, paint),
        _rect(x0 + 16, y0 + 10, length * 0.45, height * 0.3, sheet, 3, LW_DETAIL),
    ]
    # the sheet: down the front from the lid's edge, then flat on the counter, wider toward us
    sheet_d = (f"M{x0 + 8},{lid} L{x1 - 8},{lid} L{x1 - 8},{y1} L{x1 + 8},{BASE:g} "
               f"L{x0 - 8},{BASE:g} L{x0 + 8},{y1} Z")  # fmt: skip
    out.append(_path(sheet_d, sheet, LW_DETAIL))
    if material == "aluminum foil":
        shine = ' stroke-opacity=".7"'
        out += [_line(f"M{x0 + 40 + 56 * i},{y1 + 16} L{x0 + 18 + 56 * i},{BASE - 14:g}", 3.0,
                      shine, "#ffffff") for i in range(int(length // 60))]  # fmt: skip
    elif material == "wax paper":
        out += [_line(f"M{x0},{y1 + 28 + 22 * i} L{x1},{y1 + 28 + 22 * i}", 0.8,
                      ' stroke-opacity=".4"') for i in range(4)]  # fmt: skip
    out += _lit(front, sheet_d)
    teeth = " ".join(f"L{x0 + 6 + 8 * i + 4},{lid + (6 if i % 2 == 0 else 0)}"
                     for i in range(int((length - 12) // 8)))  # fmt: skip
    out.append(_line(f"M{x0 + 6},{lid} {teeth}", 1.2))
    out.append(_line(f"M{x0 + 8},{y1} L{x1 - 8},{y1}", 1.0))
    out.append(_highlight(f"M{x0 + 14},{y0 - 6} L{x0 + dx + 14},{y0 - dy + 6}", 4, 0.5))
    return _label(out, label)


SHAPES = {
    "trash_bag": trash_bag,
    "zip_bag": zip_bag,
    "wrap_box": wrap_box,
}
register(SHAPES)
