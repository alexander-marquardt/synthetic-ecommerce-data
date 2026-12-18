"""A potato or onion product's own pile: its body, its skin or neck, and how it lies (gen#1387, slice 2).

A potato or onion pack was one fixed motif outline on ``kit_produce.PILES``' fixed grid. Every
potato pack in the build is a bag of 6 and every onion pack a bag of 3, so every product of one
fruit lay in one layout, and #1311's levers (a hue turn, a size and squash under 8%, a 3 degree
lean, the eyes) were too small to see at tile size. A potato or onion product now draws its own
:class:`Look`, each field a hash of its product id and never a random draw, so every SKU of a
product shares it and adding a product moves no other:

- the body: its form (a potato round, oval, long or kidney; an onion a globe, flat or a torpedo),
  how much wider than tall it is (:data:`ASPECTS`), and where its lumps lie;
- a potato's skin (smooth, russet, patched or flaky) and its eyes; an onion's neck (long, short
  or trimmed) and its root (a tuft or trimmed);
- how the pile lies: tidy, tumbled (each fruit its own way) or turned (the whole pile turned),
  mirrored or not.

A kind the title names wins over the id (:data:`KIND_WORDS`): it sets the ranges the id picks
from, its own skin color (red), and one fruit's weight, so a kilo of baby potatoes is more,
smaller potatoes and a kilo of baking potatoes fewer, larger ones (``kit_produce.fruit_count``).
The kind is read from the title's words, never named per product. A pile still short of the
#1111 fill floor is drawn at the first of :data:`STEPS` that holds it (``kit_produce._looked``).
"""

# ruff: noqa: E501 -- data rows read better whole (prototype only).

from __future__ import annotations

import dataclasses
import hashlib
import math
import re
from typing import TypeVar

from synthetic_ecommerce_data.domains.retail import kit_carrot
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    _highlight,
    _line,
    _path,
    _shade,
)
from synthetic_ecommerce_data.domains.retail.produce_variation import SHINE_MARK, SPECK_MARK

#: Where a body is drawn about, and its half-size at an aspect of 1, in a fruit's own units.
CENTER = (200.0, 220.0)
R = 100.0

#: Fruit -> (title word, kind) in the order a title's words are tried: the first found wins.
KIND_WORDS = {
    "potato": (
        ("baby", "baby"),
        ("new", "baby"),
        ("salad", "baby"),
        ("red", "red"),
        ("baking", "baking"),
        ("jacket", "baking"),
        ("large", "baking"),
    ),
    "onion": (
        ("shallot", "shallot"),
        ("shallots", "shallot"),
        ("red", "red"),
        ("spanish", "large"),
        ("large", "large"),
    ),
}
FRUITS = tuple(KIND_WORDS)
POTATO_FORMS = ("round", "oval", "long", "kidney")
ONION_FORMS = ("globe", "flat", "torpedo")
SKINS = ("smooth", "russet", "patched", "flaky")
NECKS = ("long", "short", "trimmed")
ROOTS = ("tuft", "trimmed")
LAYS = ("tidy", "tumbled", "turned")


@dataclasses.dataclass(frozen=True)
class Kind:
    """The ranges a kind's look is picked from. ``grams`` is one fruit's weight, which sets a
    pack's count; ``fewest`` the least a pack of it draws; ``paint`` its own skin, else the
    variety's color; ``most`` the most it draws, more than ``kit_produce.MAX_FRUIT`` (7) for a
    small fruit, so a kilo of baby potatoes is a heap of small ones. ``skins`` are a potato's
    skins or an onion's necks."""

    grams: float
    forms: tuple[str, ...]
    skins: tuple[str, ...]
    fewest: int = 3
    paint: str = ""
    most: int = 7


KINDS = {
    "potato": {
        "": Kind(180.0, POTATO_FORMS, SKINS),
        "baby": Kind(40.0, ("round", "oval"), ("smooth", "flaky"), most=10),
        "baking": Kind(300.0, ("long", "oval"), ("russet", "smooth")),
        "red": Kind(180.0, ("round", "oval"), ("smooth", "patched"), paint="#a8443c"),
    },
    "onion": {
        "": Kind(150.0, ONION_FORMS, NECKS),
        "shallot": Kind(40.0, ("shallot",), ("long", "short"), most=10),
        "large": Kind(300.0, ("globe", "flat"), ("short", "trimmed"), fewest=2),
        "red": Kind(150.0, ("globe", "flat"), NECKS, paint="#8a3a5a"),
    },
}
#: Form -> its widths over its heights: a long potato is near twice as long as it is deep, an
#: onion's torpedo and a shallot taller than wide.
ASPECTS = {
    "round": (1.0, 1.08, 1.16),
    "oval": (1.26, 1.34, 1.42),
    "long": (1.58, 1.68, 1.78),
    "kidney": (1.36, 1.46),
    "globe": (0.98, 1.06, 1.14),
    "flat": (1.26, 1.36, 1.46),
    "torpedo": (0.76, 0.84),
    "shallot": (0.62, 0.68, 0.74),
}
#: How far a potato's outline swells and dents about its ellipse, by form.
LUMPS = {"round": 0.04, "oval": 0.04, "long": 0.05, "kidney": 0.03}
LUMP_PHASES = 6
EYES = (3, 4, 5, 6)
#: An onion's neck, as a share of its body's half-height.
NECK_HEIGHTS = {"long": 0.5, "short": 0.28, "trimmed": 0.1}
#: A turned pile's turn, in degrees; a tumbled fruit lies up to this far either way.
TURNS = (-24.0, -12.0, 12.0, 24.0)
TUMBLE = 70.0
#: The steps a pile is tried at, in order, until its fruit paint ``FILL`` of the product area:
#: as drawn, then lying tidy, then a long, flat or tall body drawn half as far from round (an
#: onion's long neck short), then round (an onion's neck trimmed). An onion's neck and root
#: reach far and paint little, so a lone tall onion or shallot is drawn rounder to fill its room.
STEPS = ("drawn", "tidy", "rounder", "round")
#: How much farther than a round fruit's box a body may reach in its layout: a tall shallot or a
#: long potato paints less of the box a round fruit fills, so it is drawn a little longer to paint
#: as much (as ``kit_produce.REACH`` does for a banana), the pile then shrunk to its room.
REACH = 1.3
FILL = 0.51


@dataclasses.dataclass(frozen=True)
class Look:
    """One potato or onion product's pile."""

    fruit: str
    kind: str
    form: str
    aspect: float
    lump: int  # where the lumps lie, one of LUMP_PHASES
    skin: str  # a potato's skin or an onion's neck
    eyes: int  # a potato's eyes; 0 for an onion
    root: str  # an onion's root; "" for a potato
    lay: str
    turn: float
    mirror: bool

    @property
    def paint(self) -> str:
        return KINDS[self.fruit][self.kind].paint

    def body(self) -> Look:
        """The look's body alone, its kind and lay set aside: what one fruit's box depends on."""
        return dataclasses.replace(self, kind="", lay="tidy", turn=0.0, mirror=False)


def kind_of(fruit: str, title: str) -> str:
    """The kind ``title`` names for ``fruit``: a carrot's (``kit_carrot.KIND_WORDS``), a potato's
    or an onion's (:data:`KIND_WORDS`), else ``""``. A word of the title, never a substring."""
    words = set(re.findall(r"[a-z]+", title.lower()))
    table = KIND_WORDS.get(fruit) or kit_carrot.KIND_WORDS.get(fruit) or ()
    return next((kind for word, kind in table if word in words), "")


def grams(fruit: str, kind: str, default: float) -> float:
    """One fruit of ``kind``'s weight, else ``default`` (the fruit's own)."""
    k = KINDS.get(fruit, {}).get(kind)
    return k.grams if k else default


def fewest(fruit: str, kind: str, default: int) -> int:
    """The fewest a weighed pack of ``kind`` draws, else ``default``."""
    k = KINDS.get(fruit, {}).get(kind)
    return k.fewest if k else default


def most(fruit: str, kind: str, default: int) -> int:
    """The most a pack of ``kind`` draws: its own for a small fruit, else ``default``."""
    k = KINDS.get(fruit, {}).get(kind)
    return max(k.most, default) if k else default


_T = TypeVar("_T")


def _hash(seed: str, field: str) -> int:
    """``seed``'s own number for ``field``. Not crc32: it is linear, so two ids one character
    apart moved every field of one name length alike and 3 pairs of 20 potato ids drew one pile."""
    return int.from_bytes(hashlib.blake2b(f"{seed}:pile:{field}".encode(), digest_size=8).digest())


def _pick(seed: str, field: str, levels: tuple[_T, ...]) -> _T:
    return levels[_hash(seed, field) % len(levels)]


def look(seed: str, fruit: str, kind: str = "") -> Look:
    """Product ``seed``'s pile of ``fruit``, within ``kind``'s ranges: each field one hash."""
    k = KINDS[fruit][kind]
    form = _pick(seed, "form", k.forms)
    lay = _pick(seed, "lay", LAYS)
    return Look(
        fruit=fruit,
        kind=kind,
        form=form,
        aspect=_pick(seed, "aspect", ASPECTS[form]),
        lump=_pick(seed, "lump", tuple(range(LUMP_PHASES))),
        skin=_pick(seed, "skin", k.skins),
        eyes=_pick(seed, "eyes", EYES) if fruit == "potato" else 0,
        root=_pick(seed, "root", ROOTS) if fruit == "onion" else "",
        lay=lay,
        turn=_pick(seed, "turn", TURNS) if lay == "turned" else 0.0,
        mirror=_pick(seed, "mirror", (False, True)),
    )


def stepped(lk: Look, step: str) -> Look:
    """``lk`` as :data:`STEPS`' ``step`` draws it."""
    if step == "drawn":
        return lk
    lk = dataclasses.replace(lk, lay="tidy", turn=0.0)
    onion = lk.fruit == "onion"
    if step == "rounder":
        neck = "short" if onion and lk.skin == "long" else lk.skin
        lk = dataclasses.replace(lk, aspect=round(1 + (lk.aspect - 1) / 2, 3), skin=neck)
    elif step == "round":
        lk = dataclasses.replace(lk, aspect=1.0, skin="trimmed" if onion else lk.skin)
    return lk


def tumble(seed: str, i: int) -> float:
    """Fruit ``i``'s own turn in a tumbled pile."""
    h = _hash(seed, f"tumble:{i}")
    return (h % 1000) / 999 * 2 * TUMBLE - TUMBLE


def _pt(x: float, y: float) -> str:
    return f"{x:.4g},{y:.4g}"


def _axes(lk: Look) -> tuple[float, float]:
    """The body's half-width and half-height: one area whatever its aspect."""
    return R * math.sqrt(lk.aspect), R / math.sqrt(lk.aspect)


def _phase(lk: Look, k: int) -> float:
    return math.radians((lk.lump * 59 + k * 97) % 360)


def potato_outline(lk: Look) -> str:
    """A potato's outline: its ellipse, swollen and dented by its lumps; a kidney dented along
    its top. Drawn as a smooth closed curve through 16 points."""
    cx, cy = CENTER
    a, b = _axes(lk)
    amp = LUMPS[lk.form]
    pts = []
    n = 16
    for i in range(n):
        t = 2 * math.pi * i / n
        r = 1 + sum(amp / k * 2 * math.cos(k * t + _phase(lk, k)) for k in (2, 3, 5))
        if lk.form == "kidney":
            r *= 1 - 0.16 * max(0.0, -math.sin(t)) ** 4
        pts.append((cx + a * r * math.cos(t), cy + b * r * math.sin(t)))
    return _smooth(pts)


def _smooth(pts: list[tuple[float, float]]) -> str:
    """A closed Catmull-Rom curve through ``pts``, as cubic Beziers."""
    n = len(pts)
    out = [f"M{_pt(*pts[0])}"]
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(f"C{_pt(*c1)} {_pt(*c2)} {_pt(*p2)}")
    return " ".join(out) + " Z"


def _inside(lk: Look, i: int, total: int, reach: float = 0.62) -> tuple[float, float]:
    """The ``i``-th of ``total`` points spread over the body's face, ``reach`` of its half-axes out."""
    cx, cy = CENTER
    a, b = _axes(lk)
    t = 2 * math.pi * (i + 0.5) / total + _phase(lk, 1)
    s = reach * (0.55 + 0.45 * ((i * 7 + lk.lump) % 3) / 2)
    return cx + a * s * math.cos(t), cy + b * s * math.sin(t)


def potato(lk: Look, paint: str) -> list[str]:
    """A potato of look ``lk``: its outline, its skin and its eyes, painted ``paint``."""
    out = [_path(potato_outline(lk), paint, LW)]
    if lk.skin == "russet":
        dots = " ".join(
            f"M{_pt(x - 2, y)} L{_pt(x + 2, y)}"
            for x, y in (_inside(lk, i, 22, 0.86) for i in range(22))
        )
        out.append(_line(dots, 3.2, SPECK_MARK, stroke=_shade(paint, 0.35)))
    elif lk.skin in ("patched", "flaky"):
        color = _shade(paint, 0.22) if lk.skin == "patched" else "#f4e8cc"
        size = 22.0 if lk.skin == "patched" else 11.0
        for i in range(3 if lk.skin == "patched" else 5):
            x, y = _inside(lk, i, 5, 0.55)
            w, h = size * (1 + (i % 2) * 0.4), size * 0.7
            blot = f"M{_pt(x - w, y)} Q{_pt(x - w * 0.6, y - h * 1.3)} {_pt(x + w * 0.2, y - h)} Q{_pt(x + w * 1.2, y - h * 0.4)} {_pt(x + w * 0.7, y + h * 0.5)} Q{_pt(x, y + h * 1.2)} {_pt(x - w, y)} Z"
            out.append(_path(blot, color, 0, ' fill-opacity=".7"', stroke="none"))
    for i in range(lk.eyes):
        x, y = _inside(lk, i, lk.eyes)
        out.append(
            f'<path d="M{x - 7:.4g},{y:.4g} Q{x:.4g},{y - 5:.4g} {x + 7:.4g},{y:.4g}" fill="none" stroke="{INK}" stroke-width="1.6"{SPECK_MARK}/>'
        )
    a, b = _axes(lk)
    cx, cy = CENTER
    out.append(
        _highlight(
            f"M{_pt(cx - a * 0.72, cy - b * 0.1)} Q{_pt(cx - a * 0.62, cy - b * 0.55)} {_pt(cx - a * 0.25, cy - b * 0.7)}",
            9,
            0.4,
            SHINE_MARK,
        )
    )
    return out


def onion_outline(lk: Look) -> str:
    """An onion's bulb: round shoulders drawn up to its neck, its base a little flat."""
    cx, cy = CENTER
    a, b = _axes(lk)
    neck = NECK_HEIGHTS[lk.skin] * b
    nw = a * 0.12
    tip = cy - b - neck
    return (
        f"M{_pt(cx - nw / 2, tip)} L{_pt(cx + nw / 2, tip)} "
        f"C{_pt(cx + nw, cy - b - neck * 0.3)} {_pt(cx + a * 0.5, cy - b * 1.0)} {_pt(cx + a * 0.85, cy - b * 0.58)} "
        f"C{_pt(cx + a * 1.1, cy - b * 0.15)} {_pt(cx + a * 1.02, cy + b * 0.6)} {_pt(cx + a * 0.52, cy + b * 0.92)} "
        f"Q{_pt(cx, cy + b * 1.12)} {_pt(cx - a * 0.52, cy + b * 0.92)} "
        f"C{_pt(cx - a * 1.02, cy + b * 0.6)} {_pt(cx - a * 1.1, cy - b * 0.15)} {_pt(cx - a * 0.85, cy - b * 0.58)} "
        f"C{_pt(cx - a * 0.5, cy - b * 1.0)} {_pt(cx - nw, cy - b - neck * 0.3)} {_pt(cx - nw / 2, tip)} Z"
    )


def onion(lk: Look, paint: str) -> list[str]:
    """An onion of look ``lk``: its bulb and papery lines, its neck's dry tail and its root."""
    cx, cy = CENTER
    a, b = _axes(lk)
    neck = NECK_HEIGHTS[lk.skin] * b
    tip = cy - b - neck
    out = [_path(onion_outline(lk), paint, LW)]
    lines = []
    for s in (-0.62, -0.3, 0.0, 0.3, 0.62):
        lines.append(
            f"M{_pt(cx, tip + 6)} Q{_pt(cx + a * s * 1.5, cy)} {_pt(cx + a * s * 0.8, cy + b * 0.98)}"
        )
    out.append(_line(" ".join(lines), 1.6))
    if lk.skin == "long":  # the dry neck runs on as a twisted papery tail
        out.append(
            _path(
                f"M{_pt(cx - 5, tip + 2)} Q{_pt(cx - 4, tip - b * 0.2)} {_pt(cx + b * 0.12, tip - b * 0.34)} Q{_pt(cx + 2, tip - b * 0.16)} {_pt(cx + 5, tip + 2)} Z",
                _shade(paint, 0.2),
                LW_DETAIL,
            )
        )
    elif lk.skin == "trimmed":  # a flat cut across the neck
        out.append(
            _path(f"M{_pt(cx - a * 0.08, tip + 2)} L{_pt(cx + a * 0.08, tip + 2)}", "none", LW)
        )
    base = cy + b * 1.02
    if lk.root == "tuft":
        out.append(
            _line(
                " ".join(
                    f"M{_pt(cx + d, base)} L{_pt(cx + d * 1.6, base + 18)}"
                    for d in (-16.0, -6.0, 0.0, 8.0, 16.0)
                ),
                2,
            )
        )
    else:
        out.append(
            _path(
                f"M{_pt(cx - 14, base - 2)} Q{_pt(cx, base + 7)} {_pt(cx + 14, base - 2)} Z",
                _shade(paint, 0.35),
                LW_DETAIL,
            )
        )
    out.append(
        _highlight(
            f"M{_pt(cx - a * 0.7, cy)} Q{_pt(cx - a * 0.64, cy - b * 0.38)} {_pt(cx - a * 0.32, cy - b * 0.62)}",
            8,
            0.4,
            SHINE_MARK,
        )
    )
    return out


def parts(lk: Look, paint: str) -> list[str]:
    """One fruit of look ``lk``, painted ``paint``."""
    return potato(lk, paint) if lk.fruit == "potato" else onion(lk, paint)


def attrs(lk: Look) -> str:
    """The look's fields a test reads off the drawing."""
    top = f"{lk.skin} {lk.eyes}" if lk.fruit == "potato" else f"{lk.skin} {lk.root}"
    return (
        f' data-body="{lk.form} {lk.aspect:g} {lk.lump}" data-skin="{top}"'
        f' data-lay="{lk.lay} {lk.turn:g} {int(lk.mirror)}"'
    )
