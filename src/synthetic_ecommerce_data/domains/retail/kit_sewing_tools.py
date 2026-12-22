"""The tools of the sewing and knitting range for the retail drawing kit (gen#1118, cut 2).

================  ===========================================  =============================
shape             draws                                        params
================  ===========================================  =============================
sewing_machine    a machine's arm, pillar and bed in the        machine_type (mechanical,
                  SKU's color, its needle over the plate, a     computerized, heavy duty,
                  handwheel and a spool pin: dials for a        mini)
                  mechanical one, a screen and buttons for a
                  computerized one, a steel face plate for a
                  heavy duty one, and a small body for a mini
knitting_needles  a pair of straight needles crossed, two       needle_type (straight,
                  tips joined by a cable, or a set of four      circular, double pointed),
                  double pointed needles, a sheen for metal     material (aluminum, plastic)
crochet_hook      a hook with a throat cut at its tip, a flat   handle (inline, soft grip),
                  thumb rest, or a thick ribbed soft grip       material (aluminum, plastic)
                  handle, a sheen for metal
================  ===========================================  =============================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a machine's type or a needle's kind draws what it states (gen#512). A needle's or a
hook's size in millimeters is its SKU axis (``size_axes.AXES``): :mod:`size_ladder` scales the
drawing by it, so the kit draws one size.

Each is drawn as large as the product area holds, lit across and on a ground shadow
(gen#1372). A machine fills more than half of the area, a mini included. Needles and a hook
are thin sticks that reach from corner to corner: they cannot paint half of the area, so
each form is held at its own measured floor in ``tests/test_small_goods_fill_1372.py``.
"""

from __future__ import annotations

import math

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    PAPER,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _lit, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: The bare steel of a needle bar, a presser foot and a heavy duty machine's face plate.
STEEL = "#b8bec6"
#: The green glass of a computerized machine's screen.
SCREEN = "#9fd3c7"
#: The materials that shine: a metal needle or hook carries a highlight along its shaft.
METAL = ("aluminum", "steel")


def sewing_machine(
    paint: str, fill: Fill, label: str | None, machine_type: str = "mechanical"
) -> list[str]:
    """A sewing machine from the front, as wide as the product area: the bed, the pillar at the
    right and the arm across the top in the machine's color, the head at the left with its
    needle over the plate, a handwheel and a spool pin, lit across and on a ground shadow.
    ``machine_type`` shows on the pillar: two dials (mechanical), a screen and a row of buttons
    (computerized), a steel face plate and a large handwheel (heavy duty); a mini is a squat
    body with a deep arm, a short throat and one large dial."""
    mini = machine_type == "mini"
    left, right, top = (64, 336, 100) if mini else (52, 346, 84)
    arm, head_r, head_b, pillar = (210, 148, 262, 236) if mini else (180, 132, 256, 250)
    bed_y, bed_h = 294, 54
    shade = _shade(fill.base, 0.2)
    wheel = 46 if machine_type == "heavy duty" else 38
    body = (
        f"M{left + 18},{top} L{right - 18},{top} Q{right},{top} {right},{top + 18} "
        f"L{right},{bed_y + 6} L{pillar},{bed_y + 6} L{pillar},{arm} L{head_r},{arm} "
        f"L{head_r},{head_b - 12} Q{head_r},{head_b} {head_r - 12},{head_b} "
        f"L{left + 12},{head_b} Q{left},{head_b} {left},{head_b - 12} L{left},{top + 18} "
        f"Q{left},{top} {left + 18},{top} Z"
    )
    bed = (
        f"M{left - 8},{bed_y} L{right + 8},{bed_y} Q{right + 16},{bed_y} {right + 16},{bed_y + 8} "
        f"L{right + 16},{bed_y + bed_h - 8} "
        f"Q{right + 16},{bed_y + bed_h} {right + 8},{bed_y + bed_h} "
        f"L{left - 8},{bed_y + bed_h} Q{left - 16},{bed_y + bed_h} {left - 16},{bed_y + bed_h - 8} "
        f"L{left - 16},{bed_y + 8} Q{left - 16},{bed_y} {left - 8},{bed_y} Z"
    )
    pin, bar, px = right - 56, (left + head_r) / 2, (pillar + right) / 2
    out = [
        _LIT_DEFS,
        _shadow(200, bed_y + bed_h, 160),
        _rect(pin - 5, top - 48, 10, 50, STEEL, 2, LW_DETAIL),
        _rect(pin - 19, top - 38, 38, 28, PAPER, 4, LW_DETAIL),
        _ell(right + 8, top + 62, 12, wheel, shade),
        _path(body, paint),
        _lit(body),
        _path(bed, paint),
        _lit(bed),
        _rect(bar - 7, head_b, 14, bed_y - head_b - 12, STEEL, 2, LW_DETAIL),
        _line(f"M{bar:.1f},{bed_y - 12} L{bar:.1f},{bed_y + 4}", 1.6),
        _rect(bar - 20, bed_y - 12, 40, 8, STEEL, 2, LW_DETAIL),
        _rect(bar - 34, bed_y + 6, 84, 14, STEEL, 2, LW_DETAIL),
    ]
    if machine_type == "computerized":
        out.append(_rect(px - 34, top + 22, 68, 46, SCREEN, 4, LW_DETAIL))
        out += [_rect(px - 34 + 25 * i, arm + 18, 18, 14, PAPER, 3, LW_DETAIL)
                for i in range(3)]  # fmt: skip
    elif machine_type == "heavy duty":
        out.append(_rect(left, arm - 22, right - left, 18, STEEL, 2, LW_DETAIL))
        out.append(_ell(px, arm + 54, 28, 28, PAPER, LW_DETAIL))
        out.append(_line(f"M{px:.1f},{arm + 54} L{px + 14:.1f},{arm + 36}", 2.0))
    else:
        dials = ((top + 56, 30),) if mini else ((top + 48, 28), (arm + 54, 20))
        for cy, r in dials:
            out.append(_ell(px, cy, r, r, PAPER, LW_DETAIL))
            out.append(_line(f"M{px:.1f},{cy} L{px:.1f},{cy - r + 5}", 2.0))
    out.append(_highlight(f"M{left + 22},{top + 18} L{pillar - 16},{top + 18}", 6, 0.4))
    return _label(out, label)


def _needle_d(x0: float, y0: float, x1: float, y1: float, width: float, both: bool = False) -> str:
    """One needle from ``(x0, y0)`` to its point at ``(x1, y1)``, ``width`` thick; a double
    pointed one has a point at each end."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = -uy * width / 2, ux * width / 2
    tip = width * 2.4
    bx, by = x1 - ux * tip, y1 - uy * tip
    if both:
        ax, ay = x0 + ux * tip, y0 + uy * tip
        pts = [(x0, y0), (ax + nx, ay + ny), (bx + nx, by + ny), (x1, y1),
               (bx - nx, by - ny), (ax - nx, ay - ny)]  # fmt: skip
    else:
        pts = [(x0 + nx, y0 + ny), (bx + nx, by + ny), (x1, y1), (bx - nx, by - ny),
               (x0 - nx, y0 - ny)]  # fmt: skip
    return "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts) + " Z"


def _needle(
    x0: float, y0: float, x1: float, y1: float, width: float, paint: str, both: bool = False
) -> str:
    """The needle of :func:`_needle_d`, filled with ``paint``."""
    return _path(_needle_d(x0, y0, x1, y1, width, both), paint)


def _lit_needle(
    x0: float, y0: float, x1: float, y1: float, width: float, paint: str, both: bool = False
) -> list[str]:
    """The needle of :func:`_needle_d`, filled with ``paint``, with the light laid across it."""
    d = _needle_d(x0, y0, x1, y1, width, both)
    return [_path(d, paint), _lit(d)]


def _sheen(x0: float, y0: float, x1: float, y1: float, material: str) -> list[str]:
    """A highlight along a metal shaft; a plastic one is matte."""
    if material not in METAL:
        return []
    return [_highlight(f"M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}", 4.0, 0.6)]


def knitting_needles(
    paint: str,
    fill: Fill,
    label: str | None,
    needle_type: str = "straight",
    material: str = "aluminum",
) -> list[str]:
    """Knitting needles in the SKU's color by ``needle_type``, from corner to corner of the
    product area: a pair of straight needles crossed, each with a knob at its end; two tips
    joined by a looped cable (circular); a set of four needles pointed at both ends (double
    pointed). The light lies across each needle, the set lies on a ground shadow, and a metal
    needle shines."""
    out: list[str] = [_LIT_DEFS, _shadow(200, 350, 140)]
    if needle_type == "circular":
        cable = _shade(fill.base, 0.35)
        out.append(_line("M148,240 C40,268 70,354 200,350 C330,354 360,268 252,240", 11.0,
                         stroke=cable))  # fmt: skip
        for x0, y0, x1, y1 in ((148, 236, 78, 40), (252, 236, 322, 40)):
            out.append(_rect(x0 - 14, y0 - 6, 28, 26, _shade(fill.base, 0.15), 5, LW_DETAIL))
            out += _lit_needle(x0, y0, x1, y1, 28, paint)
            lean = 5 if x1 < x0 else -5
            out += _sheen(x0 + lean, y0 - 20, x1 + lean * 1.6, y1 + 62, material)
    elif needle_type == "double pointed":
        for i in range(4):
            dx = 61 * i
            out += _lit_needle(58 + dx, 344, 160 + dx, 46, 22, paint, both=True)
            out += _sheen(73 + dx, 286, 141 + dx, 88, material)
    else:
        for x0, y0, x1, y1 in ((52, 334, 348, 48), (348, 334, 52, 48)):
            out += _lit_needle(x0, y0, x1, y1, 28, paint)
            out.append(_ell(x0, y0, 22, 22, _shade(fill.base, 0.2)))
            lean = 6 if x1 > x0 else -6
            out += _sheen(x0 + lean * 5, y0 - 36, (x0 + x1) / 2 - lean, (y0 + y1) / 2 - 6,
                          material)  # fmt: skip
    return _label(out, label)


def crochet_hook(
    paint: str,
    fill: Fill,
    label: str | None,
    handle: str = "inline",
    material: str = "aluminum",
) -> list[str]:
    """A crochet hook lying from corner to corner of the product area in the SKU's color: the
    shaft, its outline cut at the upper tip into a throat behind the hook's barb, a flat thumb
    rest at its middle, and for a ``soft grip`` handle a thick ribbed grip over its lower half.
    The light lies across it, it lies on a ground shadow, and a metal hook shines."""
    x0, y0, x1, y1 = 344.0, 332.0, 58.0, 52.0
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    half = 16.0

    def at(t: float, n: float) -> str:
        """The point ``t`` along the hook from its handle end and ``n`` across it."""
        return f"{x0 + ux * t - uy * n:.1f},{y0 + uy * t + ux * n:.1f}"

    def band(t0: float, t1: float, h: float, r: float) -> str:
        """A bar along the hook from ``t0`` to ``t1``, ``h`` to each side, its ends rounded."""
        return (
            f"M{at(t0 + r, -h)} L{at(t1 - r, -h)} Q{at(t1, -h)} {at(t1, 0)} "
            f"Q{at(t1, h)} {at(t1 - r, h)} L{at(t0 + r, h)} Q{at(t0, h)} {at(t0, 0)} "
            f"Q{at(t0, -h)} {at(t0 + r, -h)} Z"
        )

    # One outline: up one side, round the head, back to the barb's lip, down into the throat
    # and out along the sloped cut to the other side.
    shaft = (
        f"M{at(18, -half)} L{at(length - 18, -half)} Q{at(length, -half)} {at(length, 0)} "
        f"Q{at(length, half)} {at(length - 18, half)} L{at(length - 46, half)} "
        f"L{at(length - 32, 1)} Q{at(length - 32, -5)} {at(length - 40, -5)} "
        f"L{at(length - 80, half)} L{at(18, half)} Q{at(0, half)} {at(0, 0)} "
        f"Q{at(0, -half)} {at(18, -half)} Z"
    )
    out = [_LIT_DEFS, _shadow(200, 350, 140), _path(shaft, paint), _lit(shaft)]
    if handle == "soft grip":
        grip = band(0, length * 0.55, 30, 22)
        out += [_path(grip, _shade(fill.base, 0.25)), _lit(grip)]
        t = 34.0
        while t < length * 0.55 - 24:
            out.append(_line(f"M{at(t, -24)} L{at(t, 24)}", LW_DETAIL))
            t += 22
    else:
        t0, t1 = length * 0.40, length * 0.58
        rest = (
            f"M{at(t0, -half)} Q{at((t0 + t1) / 2, -half * 2.4)} {at(t1, -half)} "
            f"L{at(t1, half)} Q{at((t0 + t1) / 2, half * 2.4)} {at(t0, half)} Z"
        )
        out += [_path(rest, _shade(fill.base, 0.15), LW_DETAIL), _lit(rest)]
    if material in METAL:
        out.append(_highlight(f"M{at(length * 0.62, -half / 2)} L{at(length - 84, -half / 2)}",
                              4.0, 0.6))  # fmt: skip
    return _label(out, label)


SHAPES = {
    "sewing_machine": sewing_machine,
    "knitting_needles": knitting_needles,
    "crochet_hook": crochet_hook,
}
register(SHAPES)
