"""The foods seen in a jar's glass and printed on its label (gen#1196).

Each food is drawn about 20 units from its middle to its edge, round (0, 0), and :func:`put` sets
it in a picture. ``color`` is the food's own: a jar passes its record's color, shaded or tinted, so
a piece reads against what it lies in.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

import math
from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.kit import _mix, _shade, _tint

Food = Callable[[str], str]
LEAF = "#5f9148"


def put(food: Food, color: str, x: float, y: float, scale: float = 1.0, turn: float = 0.0) -> str:
    """``food`` in ``color``, its middle at (``x``, ``y``)."""
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({turn:.0f}) scale({scale:g})">{food(color)}</g>'


def _p(d: str, fill: str, edge: str, width: float = 1.4) -> str:
    return f'<path d="{d}" fill="{fill}" stroke="{edge}" stroke-width="{width}" stroke-linejoin="round"/>'


def _s(d: str, stroke: str, width: float = 1.4) -> str:
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>'


def _o(x: float, y: float, rx: float, ry: float, fill: str, edge: str = "none", width: float = 1.2) -> str:
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:g}" ry="{ry:g}" fill="{fill}" stroke="{edge}" stroke-width="{width}"/>'


def _shine(x: float, y: float, r: float = 4, alpha: float = 0.6) -> str:
    return f'<ellipse cx="{x:g}" cy="{y:g}" rx="{r:g}" ry="{r * 0.6:g}" fill="#ffffff" fill-opacity="{alpha:g}"/>'


def _leaves(y: float, reach: float, n: int = 5) -> str:
    out = []
    for k in range(n):
        a = math.radians(180 + 180 * k / (n - 1))
        x, up = reach * math.cos(a), reach * 0.55 * math.sin(a)
        out.append(f"M0,{y:g} Q{x * 0.7 + up * 0.3:.1f},{y + up - 3:.1f} {x:.1f},{y + up * 0.6:.1f} Q{x * 0.5:.1f},{y + 4:.1f} 0,{y:g} Z")
    return _p(" ".join(out), LEAF, _shade(LEAF, 0.45), 1)


def hulled(c: str) -> str:
    """A strawberry with its leaves off, as it goes into the pan."""
    seeds = ((-8, -4), (0, -6), (8, -4), (-5, 3), (4, 3), (-1, 10), (-11, -9), (11, -9))
    pips = " ".join(f"M{x},{y} v1.4" for x, y in seeds)
    return (
        _p("M0,20 Q-20,4 -17,-8 Q-13,-17 0,-13 Q13,-17 17,-8 Q20,4 0,20 Z", c, _shade(c, 0.45))
        + _s(pips, "#f6dc8a", 2.2)
        + _shine(-9, -8, 3.5, 0.45)
    )


def strawberry(c: str) -> str:
    return hulled(c) + _leaves(-13, 13)


def raspberry(c: str) -> str:
    beads = [(-7, -9), (0, -11), (7, -9), (-11, -3), (-4, -4), (4, -4), (11, -3), (-8, 4), (0, 3), (8, 4), (-4, 10), (4, 10), (0, 16)]
    return "".join(
        _o(x, y, 5, 5, c if (i % 2) else _tint(c, 0.12), _shade(c, 0.45), 1) + _shine(x - 1.5, y - 2, 1.4, 0.6)
        for i, (x, y) in enumerate(beads)
    ) + _leaves(-14, 11)


def berry(c: str) -> str:
    """A cherry or a currant: a round fruit."""
    return _o(0, 0, 17, 17, c, _shade(c, 0.5)) + _shine(-6, -7, 5)


def cherries(c: str) -> str:
    return (
        _s("M-9,4 Q-6,-14 6,-20 Q8,-10 10,2", "#5a7a3a", 2)
        + _p("M6,-20 Q18,-24 22,-14 Q12,-10 6,-20 Z", LEAF, _shade(LEAF, 0.45), 1)
        + _o(-9, 9, 9.5, 9.5, c, _shade(c, 0.5)) + _shine(-12, 6, 3)
        + _o(10, 8, 9.5, 9.5, _tint(c, 0.08), _shade(c, 0.5)) + _shine(7, 5, 3)
    )  # fmt: skip


def currants(c: str) -> str:
    beads = ((-7, -6), (6, -5), (-10, 5), (1, 4), (11, 6), (-4, 13), (6, 15))
    return (
        _s("M0,-20 Q1,-6 1,12", "#5a7a3a", 2)
        + _p("M0,-19 Q-20,-24 -21,-10 Q-10,-8 0,-19 Z", LEAF, _shade(LEAF, 0.45), 1)
        + "".join(_o(x, y, 6, 6, c, _shade(c, 0.5), 1) + _shine(x - 2, y - 2, 1.8) for x, y in beads)
    )


def damson(c: str) -> str:
    return (
        _s("M0,-14 Q2,-20 6,-22", "#6b4a2e", 2)
        + _p("M4,-18 Q18,-26 22,-14 Q12,-10 4,-18 Z", LEAF, _shade(LEAF, 0.45), 1)
        + _p("M0,-15 Q17,-14 15,4 Q12,20 0,20 Q-12,20 -15,4 Q-17,-14 0,-15 Z", c, _shade(c, 0.5))
        + _s("M0,-14 Q-6,2 0,18", _shade(c, 0.35))
        + _shine(-8, -5, 4, 0.5)
    )


def citrus(c: str) -> str:
    """A slice across an orange or a lemon."""
    spokes = " ".join(f"M0,0 L{14 * math.cos(math.radians(a)):.1f},{14 * math.sin(math.radians(a)):.1f}" for a in range(0, 360, 45))
    return (
        _o(0, 0, 19, 19, c, _shade(c, 0.35))
        + _o(0, 0, 16, 16, "#fff6dc")
        + _o(0, 0, 14, 14, _tint(c, 0.2))
        + _s(spokes, "#fff6dc", 2)
        + _shine(-7, -8, 3, 0.6)
    )


def lemon(c: str) -> str:
    return (
        _p("M-22,0 Q-18,-4 -15,-8 Q0,-20 15,-8 Q18,-4 22,0 Q18,4 15,8 Q0,20 -15,8 Q-18,4 -22,0 Z", c, _shade(c, 0.4))
        + _s("M-8,6 h.1 M2,9 h.1 M9,3 h.1 M-1,2 h.1", _shade(c, 0.25), 1.8)
        + _shine(-6, -7, 5)
    )


def peel(c: str) -> str:
    """A shred of orange peel, its pith behind it."""
    return _s("M-18,5 Q-4,-10 18,-3", _shade(c, 0.35), 7) + _s("M-18,5 Q-4,-10 18,-3", _tint(c, 0.3), 4.6)


def apricot(c: str) -> str:
    """Half an apricot, its stone's hollow showing."""
    return _o(0, 0, 18, 16, c, _shade(c, 0.4)) + _o(0, 0, 14.5, 12.5, _tint(c, 0.3)) + _o(1, 1, 6.5, 5, _shade(c, 0.35), _shade(c, 0.5), 1)


def apple(c: str) -> str:
    return (
        _s("M0,-12 Q1,-19 5,-22", "#6b4a2e", 2.4)
        + _p("M3,-15 Q14,-25 20,-16 Q12,-9 3,-15 Z", LEAF, _shade(LEAF, 0.45), 1)
        + _p("M0,-11 Q12,-19 18,-6 Q20,10 8,18 Q3,20 0,17 Q-3,20 -8,18 Q-20,10 -18,-6 Q-12,-19 0,-11 Z", c, _shade(c, 0.45))
        + _shine(-9, -5, 4)
    )


def mango(c: str) -> str:
    return (
        _s("M8,-15 Q9,-20 13,-22", "#6b4a2e", 2.4)
        + _p("M8,-16 Q22,-14 20,2 Q16,20 -4,18 Q-22,14 -19,2 Q-15,-8 -4,-13 Q2,-17 8,-16 Z", c, _shade(c, 0.4))
        + '<path d="M8,-16 Q22,-14 20,2 Q18,10 12,14 Q14,-4 8,-16 Z" fill="#c8452e" fill-opacity=".45"/>'
        + _shine(-8, -3, 5)
    )


def chunk(c: str) -> str:
    """A cooked, cut piece of fruit or vegetable."""
    return _p("M-15,-6 L-3,-14 L13,-8 L16,5 L3,13 L-13,8 Z", c, _shade(c, 0.3)) + _s("M-9,-5 L-2,-9 L8,-6", _tint(c, 0.6), 2.4)


def tomato(c: str) -> str:
    return _o(0, 2, 19, 16, c, _shade(c, 0.45)) + _shine(-8, -4, 5) + _leaves(-11, 13)


def dried_tomato(c: str) -> str:
    """Half a tomato dried in the sun: a leathery, curled edge round a wrinkled face."""
    return (
        _p("M-19,0 Q-21,-13 -8,-13 Q2,-19 11,-12 Q22,-9 19,3 Q18,14 6,13 Q-4,19 -11,12 Q-20,11 -19,0 Z", c, _shade(c, 0.5), 1.8)
        + _p("M-13,0 Q-13,-8 -4,-8 Q6,-12 12,-4 Q14,6 5,8 Q-6,12 -13,0 Z", _shade(c, 0.28), _shade(c, 0.45), 1)
        + _s("M-8,-2 Q0,2 7,-3 M-5,4 Q1,2 6,4", _tint(c, 0.3), 1.6)
        + _shine(-11, -8, 3.5, 0.5)
    )


def onion(c: str) -> str:
    """A small peeled onion."""
    return (
        _p("M0,-19 Q3,-15 6,-14 Q18,-10 18,3 Q16,17 0,18 Q-16,17 -18,3 Q-18,-10 -6,-14 Q-3,-15 0,-19 Z", c, _shade(c, 0.45))
        + _s("M0,-16 Q-10,0 -1,16 M0,-16 Q11,0 2,16", _shade(c, 0.18), 1.4)
        + _shine(-9, -5, 4, 0.8)
    )


def strand(c: str) -> str:
    """A strand of soft fried onion."""
    return _s("M-20,4 Q-10,-13 1,-2 Q11,9 20,-5", _shade(c, 0.4), 6.5) + _s("M-20,4 Q-10,-13 1,-2 Q11,9 20,-5", _tint(c, 0.28), 4)


def gherkin(c: str) -> str:
    """A gherkin standing on its end, its skin warted."""
    warts = ((-5, -24), (4, -18), (-7, -9), (6, -4), (-4, 4), (5, 13), (-6, 18), (1, 26))
    return (
        _p("M-1,-37 Q12,-36 13,-14 Q15,8 11,24 Q8,37 0,37 Q-9,37 -12,22 Q-15,4 -13,-14 Q-11,-36 -1,-37 Z", c, _shade(c, 0.5), 1.8)
        + _s("M-7,-26 Q-11,0 -6,26 M6,-26 Q10,0 5,28", _tint(c, 0.28), 2)
        + "".join(_o(x, y, 1.9, 1.9, _tint(c, 0.4), _shade(c, 0.35), 0.8) for x, y in warts)
    )


def dill(c: str) -> str:
    fronds = " ".join(f"M0,{y} l{s * 10},-8 M0,{y} l{s * 12},-2" for y in range(-10, 16, 6) for s in (-1, 1))
    return _s("M0,22 Q1,0 0,-20 " + fronds, c, 1.8)


def seed(c: str) -> str:
    return _o(0, 0, 9, 7, c, _shade(c, 0.45), 2) + _shine(-3, -2.5, 2.5, 0.6)


def pip(c: str) -> str:
    """A seed small enough to need no light of its own."""
    return _o(0, 0, 9, 6.5, c, _shade(c, 0.45), 2)


def nigella(c: str) -> str:
    return _p("M-9,0 Q-4,-8 9,-3 Q6,7 -9,0 Z", "#23201f", "#000000", 1)


def crumb(c: str) -> str:
    """A bit of chopped nut."""
    return _p("M-9,-3 L0,-9 L9,-4 L7,6 L-5,8 Z", _tint(c, 0.4), _shade(c, 0.35), 2)


def granule(c: str) -> str:
    return _p("M-10,-2 Q-6,-10 3,-9 Q12,-6 10,3 Q6,11 -3,9 Q-11,7 -10,-2 Z", c, _shade(c, 0.45), 2) + _shine(-3, -4, 3, 0.35)


def peanut(c: str) -> str:
    """A peanut in its shell."""
    return (
        '<g transform="rotate(-28)">'
        + _p("M-23,0 Q-23,-11 -11,-11 Q-2,-11 1,-7 Q6,-12 13,-11 Q24,-9 24,0 Q24,10 13,11 Q6,12 1,7 Q-2,11 -11,11 Q-23,11 -23,0 Z", c, _shade(c, 0.45))
        + _s("M-18,-4 L-6,-5 M-18,3 L-5,4 M7,-5 L19,-4 M6,4 L19,3 M-12,-9 L-12,9 M14,-9 L14,9", _shade(c, 0.28), 1.3)
        + _shine(-13, -6, 4, 0.5) + "</g>"
    )  # fmt: skip


def almond(c: str) -> str:
    skin = _mix(c, "#8a4f28", 0.6)
    return (
        '<g transform="rotate(30)">'
        + _p("M0,-22 Q15,-4 11,10 Q6,20 0,20 Q-6,20 -11,10 Q-15,-4 0,-22 Z", skin, _shade(skin, 0.45))
        + _s("M0,-15 Q-1,2 0,15 M-5,-8 Q-7,2 -5,12 M5,-8 Q7,2 5,12", _shade(skin, 0.25), 1.3)
        + "</g>"
    )


def cashew(c: str) -> str:
    return _p("M-17,-10 Q-20,8 -4,16 Q14,20 19,6 Q21,-6 11,-5 Q4,-3 1,2 Q-6,2 -5,-8 Q-7,-19 -17,-10 Z", _tint(c, 0.25), _shade(c, 0.45)) + _shine(-12, -5, 3, 0.7)


def hazelnut(c: str) -> str:
    nut = "#b9783f"
    return _p("M0,-18 Q19,-10 15,6 L-15,6 Q-19,-10 0,-18 Z", nut, _shade(nut, 0.45)) + _p("M-16,4 L16,4 Q13,18 0,18 Q-13,18 -16,4 Z", _tint(nut, 0.45), _shade(nut, 0.45)) + _shine(-7, -6, 4, 0.6)


def cocoa(c: str) -> str:
    """Squares broken from a chocolate bar."""
    cells = "".join(_p(f"M{x},{y} h15 v13 h-15 Z M{x + 3},{y + 3} h9 v7 h-9 Z", _tint(c, 0.1), _shade(c, 0.5), 1.2) for x in (-16, 0) for y in (-14, 0))
    return f'<g transform="rotate(-14)">{cells}</g>'


def chilli(c: str) -> str:
    return (
        _p("M-15,-9 Q-6,-17 2,-8 Q10,4 21,13 Q4,16 -8,6 Q-16,0 -15,-9 Z", c, _shade(c, 0.45))
        + _s("M-12,-11 Q-16,-17 -21,-17", "#4f7a3a", 4)
        + _shine(-6, -6, 4, 0.6)
    )


def coconut(c: str) -> str:
    husk = "#6b4a2e"
    return (
        _s("M17,14 Q21,-6 26,-20 M12,16 Q14,-6 16,-22", "#a9b86a", 4)
        + _o(-3, 2, 19, 17, husk, _shade(husk, 0.45))
        + _o(-3, -1, 15.5, 12, "#ffffff", _shade(husk, 0.2))
        + _o(-3, 1, 11, 7.5, "#dfe3dc")
    )


def soybeans(c: str) -> str:
    return "".join(_o(x, y, 8, 7, _tint(c, t), _shade(c, 0.45)) + _shine(x - 2, y - 3, 2.4) for x, y, t in ((-9, 7, 0.35), (9, 7, 0.45), (0, -6, 0.5)))


def spice(c: str) -> str:
    """A bowl of ground spice with a cinnamon stick."""
    bark = "#8a4f28"
    return (
        _s("M4,-4 L20,-20", _shade(bark, 0.4), 8) + _s("M4,-4 L20,-20", bark, 5)
        + _p("M-18,0 Q-6,-15 6,-11 Q14,-8 18,0 Z", c, _shade(c, 0.4))
        + _p("M-21,0 L21,0 Q19,18 6,18 L-6,18 Q-19,18 -21,0 Z", "#f7f2e6", _shade(c, 0.55))
    )  # fmt: skip


def basil(c: str) -> str:
    leaf = "#4f8f45"
    return "".join(
        f'<g transform="translate(0 10) rotate({a})">' + _p("M0,2 Q-13,-8 0,-23 Q13,-8 0,2 Z", _tint(leaf, t), _shade(leaf, 0.45), 1.2) + _s("M0,0 L0,-17", _shade(leaf, 0.3), 1.2) + "</g>"
        for a, t in ((-58, 0.0), (58, 0.12), (0, 0.22))
    )


def carrot(c: str) -> str:
    return _s("M0,-12 L-7,-23 M0,-12 L0,-24 M0,-12 L7,-23", LEAF, 3.4) + _p("M-9,-10 Q0,-16 9,-10 Q8,6 0,23 Q-8,6 -9,-10 Z", c, _shade(c, 0.45)) + _s("M-7,-3 h6 M2,3 h4 M-4,9 h4", _shade(c, 0.3))


def olives(c: str) -> str:
    fruit = "#77853a"
    leaves = "".join(
        f'<g transform="translate({x} {y}) rotate({a})">' + _p("M0,0 Q9,-6 21,0 Q9,6 0,0 Z", "#8a9f63", "#4b5a34", 1) + "</g>"
        for x, y, a in ((-10, 4, 200), (-3, 0, 235), (3, -4, -20), (9, -8, 20), (6, -7, -70))
    )
    return _s("M-16,8 Q0,0 14,-12", "#6b5836", 2) + leaves + _o(-4, 10, 6.5, 8.5, fruit, _shade(fruit, 0.45)) + _shine(-6, 7, 2) + _o(9, 4, 6.5, 8.5, _shade(fruit, 0.12), _shade(fruit, 0.45)) + _shine(7, 1, 2)


def grapes(c: str) -> str:
    beads = ((-11, -6), (0, -7), (11, -6), (-6, 3), (6, 3), (0, 12))
    return (
        _s("M0,-13 Q1,-20 6,-23", "#5b4a35", 2.4)
        + _p("M0,-14 Q-16,-26 -21,-13 Q-12,-8 0,-14 Z", LEAF, _shade(LEAF, 0.45), 1)
        + "".join(_o(x, y, 6.5, 6.5, c, _shade(c, 0.5), 1) + _shine(x - 2, y - 2, 1.8) for x, y in beads)
    )


def bee(c: str) -> str:
    return (
        "".join(f'<ellipse cx="{x}" cy="-11" rx="6.5" ry="11" transform="rotate({a} {x} -11)" fill="#eaf2f5" stroke="#2b3440" stroke-width="1.2"/>' for x, a in ((-6, -28), (6, 28)))
        + _o(0, 4, 17, 10.5, "#f0b429", "#2b2320", 1.6)
        + _p("M-6,-5.5 Q-10,4 -6,13.5 L-1,14.4 Q-5,4 -1,-6.4 Z M5,-6 Q2,4 5,14 L10,12.4 Q8,4 10,-4.4 Z", "#2b2320", "#2b2320", 0.6)
        + _o(-17, 2, 5.5, 5.5, "#2b2320")
        + _s("M-20,-2 Q-24,-7 -26,-6 M-17,-3 Q-18,-9 -21,-11", "#2b2320", 1.4)
    )
