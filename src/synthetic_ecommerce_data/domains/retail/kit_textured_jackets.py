"""The textured drawings of bomber jackets, utility jackets, shackets, windbreakers, hoodies and
boleros (gen#1204).

Each is laid flat and drawn as what it is sold as: a bomber blouses over a knitted hem, a utility
jacket carries its patch pockets, a shacket is a big shirt with a curved tail, a windbreaker is a
thin bright shell drawn in by elastic, a hoodie is heavy jersey under a deep hood, and a bolero, a
shrug and a cape are short and open. :mod:`jacket_looks` reads the cloth and the trims of each record. The
parts are :mod:`kit_jacket_parts`'.

What a record states is marked for a test to read back: each ``pocket``, the collar
(``collar-point``), the zip (``zip-half``), a ``hood``, a teddy's ``pile``, a bolero's style
(``hem-shrug``, ``cape``) and its sleeve (``sleeve-short``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from collections.abc import Callable
from itertools import pairwise

from synthetic_ecommerce_data.domains.retail import kit_jacket_parts as j
from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim

GOLD = "#c98f3a"

# --------------------------------------------------------------------------
# Bomber jacket
# --------------------------------------------------------------------------

BOMBERS = {
    ("regular", "no"): j.Fit(66, 316, 100, 112, 108, 30, 306, 54),
    ("cropped", "no"): j.Fit(74, 272, 104, 116, 112, 22, 312, 56),
    ("regular", "yes"): j.Fit(122, 334, 92, 104, 100, 36, 320, 52),
    ("cropped", "yes"): j.Fit(122, 310, 92, 104, 100, 36, 326, 52),
}


def bomber_jacket(
    paint: str, fill: Fill, label: str | None, cloth: str = "twill", length: str = "regular",
    hood: str = "no", trim: str = "own", quilt: str = "none", build: str = "bomber",
) -> list[str]:  # fmt: skip
    """A bomber: a short, full body gathered into a knitted collar, cuffs and hem. ``build`` flight
    is the nylon jacket with a zipped pocket on its sleeve, baseball the one with sleeves and
    striped ribs in a second color. ``trim`` is the color of the ribs: the jacket's own, a contrast
    or satin."""
    fit, color = BOMBERS[length, hood], fill.base
    plain = paint.startswith("#")
    rib = {"own": j.other(color, 0.2), "contrast": fill.accent, "satin": j.other(fill.accent, 0.1)}[trim]  # fmt: skip
    if not plain and trim == "own":
        rib = fill.accent
    pale = sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) > 560
    arm = ("#3d4654" if pale else "#efe9dc") if build == "baseball" else paint
    body = fit.body(9)
    out = [
        j.lights(cloth),
        _shadow(200, fit.hem + 36, fit.skirt + 16),
        *j.rib_cuffs(fit, rib, rib),
        *j.arms(fit, arm, cloth),
        *j.rib_hem(fit, paint if plain else rib),
        *j.piece(body, paint, cloth),
        *j.drape(fit),
        *_gathers(fit, color),
    ]
    if quilt == "diamond":
        out += [j.diamonds(d, j.seam(color, 0.5), 32) for d in (*j.sides(fit.sleeve()), body)]
    elif quilt == "channel":
        for row in range(int(fit.pit) + 8, int(fit.hem) - 16, 30):
            w = fit.side(row)
            out.append(j.puckers((200 - w, row), (200 + w, row), 10, j.seam(color, 0.45)))
    if build == "baseball":
        out += _stripes(fit, arm)
    if build == "flight":
        out += _sleeve_pocket(fit, color)
    y = fit.pit + 40
    out += [
        j.stitches(f"M{200 - 14},{fit.top + 14} L{200 - 14},{fit.hem} M{200 + 14},{fit.top + 14} L{200 + 14},{fit.hem}", j.seam(color)),
        *j.slash((146, y, 126, y + 56), paint if build != "baseball" else rib, cloth, 14),
        *[j.dot(x, y + 32, 4, j.METAL) for x in (144, 256)],
        j.gloss(f"M{200 - fit.chest * 0.76:.1f},{fit.pit - 10} L{200 - fit.chest * 0.8:.1f},{fit.hem - 30}", cloth),
        j.gloss(f"M{200 + fit.chest * 0.4:.1f},{fit.pit - 30} L{200 + fit.chest * 0.36:.1f},{fit.hem - 50}", cloth, 7),
    ]  # fmt: skip
    if hood == "yes":
        out += j.hood(fit, paint, cloth, color, 88, 60)
        return [*out, *j.zipper(fit.top + 26, fit.hem + 34, color), *j.cords(fit, 40)]
    return [*out, *_rib_collar(fit, rib, color), *j.zipper(fit.top + 7, fit.hem + 34, color)]


def _gathers(fit: j.Fit, color: str) -> list[str]:
    """The fullness of the body, drawn in above the hem band."""
    y = fit.hem
    marks = " ".join(
        f"M{x},{y + 5 - abs(x - 200) / 20:.1f} Q{x + 3},{y - 12} {x + (200 - x) * 0.05:.1f},{y - 22 - (x * 7) % 13}"
        for x in range(int(200 - fit.skirt) + 10, int(200 + fit.skirt) - 4, 11)
        if abs(x - 200) > 16
    )
    return [_line(marks, 1.5, ' stroke-opacity=".55"', j.seam(color))]


def _rib_collar(fit: j.Fit, rib: str, color: str) -> list[str]:
    """A knitted collar that curves round the open neck, and the lining behind it."""
    n, y = fit.neck + 3, fit.top
    neck = f"M{200 - n},{y - 10} Q200,{y - 20} {200 + n},{y - 10} Q{200 + n * 0.6:.1f},{y + 14} 200,{y + 20} Q{200 - n * 0.6:.1f},{y + 14} {200 - n},{y - 10} Z"
    leaf = f"M{200 - n + 5},{y - 14} Q{200 - n - 9},{y - 6} {200 - n - 9},{y + 5} Q{200 - n * 0.7:.1f},{y + 30} 197,{y + 37} L197,{y + 13} Q{200 - n * 0.55:.1f},{y + 8} {200 - n + 5},{y - 14} Z"
    lines = " ".join(
        f"M{x0},{y + a} L{x1},{y + b}"
        for x0, a, x1, b in ((154, 2, 164, -9), (157, 11, 167, -2), (163, 19, 171, 3), (170, 25, 176, 7), (178, 30, 182, 10), (187, 33, 189, 12))
    )  # fmt: skip
    out = [
        _path(neck, j.inside(color), LW_DETAIL),
        _path(f"M187,{y - 7} L213,{y - 7} L213,{y + 3} L187,{y + 3} Z", "#f6f3ea", 1),
    ]
    for d in j.sides(leaf):
        out += [_dim(j.moved(d, 1, 4), 0.16), *j.piece(d, rib, "", "flat", "", 2.4)]
    return out + [_line(d, 1.2, ' stroke-opacity=".7"', j.seam(rib)) for d in j.sides(lines)]


def _stripes(fit: j.Fit, tone: str) -> list[str]:
    """The two stripes of a baseball jacket's ribs."""
    y = fit.hem
    w = fit.skirt - 7
    band = " ".join(f"M{200 - w},{y + k} Q200,{y + k + 7} {200 + w},{y + k}" for k in (9, 18))
    (x0, y0), (x1, y1) = fit.outer(1), fit.inner(1)
    cuffs = " ".join(f"M{x0 + 4:.1f},{y0 + k} L{x1 - 6:.1f},{y1 + k - 1}" for k in (9, 17))
    return [_line(d, 3.4, "", tone) for d in (band, *j.sides(cuffs))]


def _sleeve_pocket(fit: j.Fit, color: str) -> list[str]:
    """A flight jacket's zipped pocket high on the left arm, with its pull tape."""
    (x0, y0), (x1, _) = fit.outer(0.3), fit.inner(0.34)
    a = (400 - x0 - (x1 - x0) * 0.24, y0 + 6)
    b = (a[0] + 10, a[1] + 42)
    d = f"M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f}"
    tape = f"M{b[0] - 3:.1f},{b[1]:.1f} L{b[0] + 3:.1f},{b[1]:.1f} L{b[0] + 5:.1f},{b[1] + 20:.1f} L{b[0] - 1:.1f},{b[1] + 20:.1f} Z"
    return [_line(d, 8), _line(d, 5.6, "", j.other(color, 0.4)), _line(d, 2.4, ' stroke-dasharray="1.8 1.6"', "#dfe3e7"), _path(tape, "#d8622b", 1.2)]  # fmt: skip


# --------------------------------------------------------------------------
# Utility jacket and shacket
# --------------------------------------------------------------------------

UTILITY = j.Fit(66, 350, 100, 107, 110, 32, 322, 54)
SHACKET = j.Fit(60, 330, 108, 116, 116, 22, 326, 60)


def _placket(fit: j.Fit, paint: str, cloth: str, color: str, thread: str, top: float, end: float) -> list[str]:  # fmt: skip
    """The buttoned front: a folded strip down the middle, stitched along both edges."""
    d = f"M190,{top} L212,{top} L212,{end} L190,{end} Z"
    return [
        _dim(j.moved(d, 4, 0), 0.18),
        *j.piece(d, paint, cloth, "flat", "", 2.2),
        j.stitches(f"M194,{top} L194,{end} M208,{top} L208,{end}", thread),
    ]


def utility_jacket(
    paint: str, fill: Fill, label: str | None, pockets: str = "4", collar: str = "point",
    cloth: str = "twill",
) -> list[str]:  # fmt: skip
    """A work jacket: ``pockets`` 4 is a field jacket, with flapped bellows pockets on the chest and
    below, shoulder straps and a drawcord waist; 2 is a chore jacket, plain but for two big open
    patch pockets. ``collar`` is a shirt's points or a stand."""
    fit, color = UTILITY, fill.base
    thread = GOLD if cloth == "denim" else j.seam(color)
    metal = GOLD if cloth == "denim" else "#a98d5f"
    y1 = fit.hem
    out = [
        j.lights(cloth),
        _shadow(200, fit.hem + 6, fit.skirt + 18),
        *j.arms(fit, paint, cloth),
        *j.shirt_cuffs(fit, paint, cloth, color, metal),
        *j.piece(fit.body(), paint, cloth),
        *j.hem(j.bottom(fit, 14), paint, cloth),
        *j.drape(fit),
        j.stitches(f"M{200 - fit.skirt + 2},{y1 - 17} Q200,{y1 - 10} {200 + fit.skirt - 2},{y1 - 17}", thread),
        *[j.stitches(d, thread) for d in j.sides(f"M{200 - fit.shoulder + 7},{fit.point + 4} Q{200 - fit.shoulder + 16},{fit.point + 42} {200 - fit.chest + 7},{fit.pit - 4}")],
    ]  # fmt: skip
    if pockets == "4":
        waist = fit.pit + 58
        a = fit.side(waist)
        cord = f"M{200 - a:.1f},{waist} Q200,{waist + 8} {200 + a:.1f},{waist}"
        pucker = " ".join(f"M{x},{waist + 4 - abs(x - 200) / 26:.1f} l2,-13 M{x + 4},{waist + 6 - abs(x - 200) / 26:.1f} l-2,13" for x in range(104, 300, 12))  # fmt: skip
        out += [
            _line(pucker, 1.3, ' stroke-opacity=".5"', j.seam(color)),
            _line(cord, 6), _line(cord, 3.8, "", j.other(color, 0.24)),
            *j.patch((112, fit.pit - 42, 58, 58), paint, cloth, color, 22, metal, thread),
            *j.patch((104, waist + 24, 74, 78), paint, cloth, color, 26, metal, thread),
        ]  # fmt: skip
        for d in j.sides(f"M{200 - fit.neck - 8},{fit.top + 1} L{200 - fit.shoulder - 1},{fit.point - 3} L{200 - fit.shoulder + 2},{fit.point + 13} L{200 - fit.neck - 16},{fit.top + 17} L{200 - fit.neck - 22},{fit.top + 8} Z"):  # fmt: skip
            out.append(j.group("epaulette", *j.piece(d, paint, cloth, "flat", "", 2)))
        out += [j.dot(x, fit.top + 11, 3.4, metal) for x in (147, 253)]
    else:
        out += j.patch((106, fit.pit + 48, 74, 84), paint, cloth, color, 0, "", thread)
    out += _placket(fit, paint, cloth, color, thread, fit.top + 12, y1 + 6)
    if collar == "point":
        out.append(j.group("collar-point", *j.points(fit, paint, cloth, color, 48)))
        first = fit.top + 50
    else:
        out.append(j.group("collar-stand", *j.stand(fit, paint, cloth, color, 22)))
        out.append(j.stitches(f"M{200 - fit.neck},{fit.top + 3} Q200,{fit.top + 19} {200 + fit.neck},{fit.top + 3}", thread))  # fmt: skip
        first = fit.top + 34
    n = 5
    gap = (y1 - 34 - first) / (n - 1)
    return [*out, *[j.button(201, first + gap * i, 6, metal) for i in range(n)]]


def shacket(paint: str, fill: Fill, label: str | None, teddy: str = "no", cloth: str = "wool") -> list[str]:  # fmt: skip
    """A shirt cut as a jacket: wide, with dropped shoulders, a back-and-front yoke, two flapped
    chest pockets and a tail that curves up at the sides. A teddy one has its deep pile standing
    over every edge (``pile``)."""
    fit, color = SHACKET, fill.base
    plain = paint.startswith("#")
    cloth = "teddy" if teddy == "yes" else cloth
    tone, thread = (color if plain else fill.accent), j.seam(color)
    shell = j.horn(tone)
    h, w, c = fit.hem, fit.skirt, fit.chest
    tail = f"Q{200 - w + 8},{h + 28} {200 - w + 46},{h + 30} Q200,{h + 36} {200 + w - 46},{h + 30} Q{200 + w - 8},{h + 28}"
    body = fit.body().replace(f"Q200,{h + 7} ", f"{tail} ")
    top = h - 13
    band = f"M{200 - w},{top} {tail.replace(str(h + 28), str(top + 28)).replace(str(h + 30), str(top + 30)).replace(str(h + 36), str(top + 36))} {200 + w},{top} L{200 + w},{h} Q{200 + w - 8},{h + 28} {200 + w - 46},{h + 30} Q200,{h + 36} {200 - w + 46},{h + 30} Q{200 - w + 8},{h + 28} {200 - w},{h} Z"
    y = fit.pit - 30
    yoke = (
        f"M{200 - c + 3},{y} Q{200 - 60},{y + 9} 200,{y + 4} Q{200 + 60},{y + 9} {200 + c - 3},{y}"
    )
    out = [
        j.lights(cloth),
        _shadow(200, h + 34, w + 6),
        *j.arms(fit, paint, cloth),
        *j.shirt_cuffs(fit, paint, cloth, color, shell),
        *j.piece(body, paint, cloth),
        *j.hem(band, paint, cloth),
        *j.drape(fit),
        _dim(f"{yoke} L{200 + c - 3},{y + 5} Q200,{y + 17} {200 - c + 3},{y + 5} Z", 0.16),
        _line(yoke, 1.8, "", j.seam(color, 0.5)),
        j.stitches(j.moved(yoke, 0, -5), thread),
        *_placket(fit, paint, cloth, color, thread, fit.top + 12, h + 33),
        *j.patch((112, y + 16, 62, 66), paint, cloth, color, 24, shell),
    ]
    if teddy == "yes":
        out.append(_pile(fit, paint, color))
    out += j.points(fit, paint, cloth, tone, 54)
    first, gap = fit.top + 56, (h + 6 - fit.top - 56) / 4
    return [*out, *[j.button(201, first + gap * i, 6.4, shell) for i in range(5)]]


def _pile(fit: j.Fit, paint: str, color: str) -> str:
    """The pile of a teddy fleece, standing over the hem and the cuffs in short tufts."""
    (x0, y0), (x1, y1) = fit.outer(1), fit.inner(1)
    h, w = fit.hem, fit.skirt
    tail = [
        *[j.bend((200 - w, h), (200 - w + 8, h + 28), (200 - w + 46, h + 30), i / 7) for i in range(7)],
        *[j.bend((200 - w + 46, h + 30), (200, h + 36), (200 + w - 46, h + 30), i / 17) for i in range(17)],
        *[j.bend((200 + w - 46, h + 30), (200 + w - 8, h + 28), (200 + w, h), i / 7) for i in range(8)],
    ]  # fmt: skip
    cuff = [(x0 + (x1 - x0) * i / 7, y0 + (y1 - y0) * i / 7 + 1) for i in range(8)]
    runs = [tail, cuff, [(400 - x, y) for x, y in cuff]]
    return j.group("pile", *[p for run in runs for p in _tufts(run, paint, color)])


def _tufts(run: list[j.Point], paint: str, color: str) -> list[str]:
    """Tufts of pile along ``run``, each a soft curl hanging from the edge."""
    curls = " ".join(
        f"Q{(a[0] + b[0]) / 2:.1f},{(a[1] + b[1]) / 2 + 9 + 2 * (i % 2):.1f} {b[0]:.1f},{b[1]:.1f}"
        for i, (a, b) in enumerate(pairwise(run))
    )
    back = " ".join(f"L{x:.1f},{y - 6:.1f}" for x, y in reversed(run))
    edge = f"M{run[0][0]:.1f},{run[0][1]:.1f} {curls}"
    return [
        f'<path d="{edge} {back} Z" fill="{paint}"/>',
        _line(edge, 2.2),
        _line(j.moved(edge, 0, -6), 1.4, ' stroke-opacity=".35"', j.seam(color)),
    ]


# --------------------------------------------------------------------------
# Windbreaker
# --------------------------------------------------------------------------

SHELLS = {
    "no": j.Fit(70, 346, 100, 108, 106, 30, 326, 54),
    "yes": j.Fit(124, 356, 92, 100, 98, 38, 340, 50),
}


def windbreaker(
    paint: str, fill: Fill, label: str | None, zip: str = "full", hood: str = "no",  # noqa: A002
    cloth: str = "nylon",
) -> list[str]:  # fmt: skip
    """A thin nylon shell, crinkled and bright, with a chevron panel over the chest and elastic at
    its cuffs and hem. A full ``zip`` opens it; a half one makes it an anorak, pulled on over the
    head, with a flapped pouch across its front."""
    fit, color = SHELLS[hood], fill.base
    panel = j.other(color, 0.24)
    n, s = fit.neck, fit.shoulder
    p, h = fit.pit, fit.hem
    chest = f"M{200 - n},{fit.top} L{200 - s},{fit.point} Q{200 - s + 9},{fit.point + 40} {200 - s + 3},{p - 22} L200,{p + 22} L{200 + s - 3},{p - 22} Q{200 + s - 9},{fit.point + 40} {200 + s},{fit.point} L{200 + n},{fit.top} Q200,{fit.top + 10} {200 - n},{fit.top} Z"
    stripe = f"M{200 - s + 1},{p - 14} L200,{p + 31} L{200 + s - 1},{p - 14}"
    band = j.bottom(fit, 18)
    a, w = fit.side(h - 18), fit.skirt
    lines = j.ribs((200 - a, h - 17), (200 + a, h - 17), (200 + w, h), (200 - w, h), 26, 7)
    out = [
        j.lights(cloth),
        _shadow(200, h + 6, fit.skirt + 20),
        *j.arms(fit, paint, cloth),
        *_elastic_cuffs(fit, color),
        *j.piece(fit.body(), paint, cloth),
        *j.drape(fit),
        *_crinkles(fit),
        *j.piece(chest, panel, cloth, "flat", "", 2.2),
        _line(stripe, 7.4), _line(stripe, 5, "", "#f7f6f2" if not _pale(color) else "#4a5563"),
        *j.hem(band, paint, "", lines),
        j.gloss(f"M{200 - fit.chest * 0.78:.1f},{p + 24} L{200 - fit.chest * 0.8:.1f},{h - 40}", cloth),
        j.gloss(f"M{200 + fit.chest * 0.56:.1f},{p + 24} L{200 + fit.chest * 0.52:.1f},{h - 50}", cloth, 7),
    ]  # fmt: skip
    if zip == "half":
        out += _pouch(fit, paint, cloth, color, panel)
    else:
        out += j.zip_pockets((142, p + 56, 128, p + 102), color)
    if hood == "yes":
        out += j.hood(fit, panel, cloth, panel, 92, 60, j.inside(color))
        start = fit.top + 26
    else:
        out += j.group("collar", *j.stand(fit, panel, cloth, color, 26)),  # fmt: skip
        start = fit.top - 14
    end = p + 44 if zip == "half" else h + 5
    out.append(j.group(f"zip zip-{zip}", *j.zipper(start, end, color, "#d8622b")))
    if hood == "yes":
        out += j.cords(fit, 36, "#3b4148", "#f0efe9")
    return out


def _pale(color: str) -> bool:
    return sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) > 560


def _elastic_cuffs(fit: j.Fit, color: str) -> list[str]:
    """A bound elastic cuff, and the cloth gathered into it."""
    (x0, y0), (x1, y1) = fit.outer(1), fit.inner(1)
    d = f"M{x0 + 5:.1f},{y0 - 3:.1f} L{x1 - 5:.1f},{y1 - 3:.1f} L{x1 - 7:.1f},{y1 + 11:.1f} L{x0 + 4:.1f},{y0 + 10:.1f} Z"
    pulls = " ".join(f"M{x0 + (x1 - x0) * i / 8:.1f},{y0 + (y1 - y0) * i / 8 - 1:.1f} l{1.5 - i * 0.3:.1f},-{12 + (i * 5) % 7}" for i in range(1, 8))  # fmt: skip
    out: list[str] = []
    for own in j.sides(d):
        out += j.piece(own, j.other(color, 0.34), "", "arm", "", 2.2)
    # the gathers are relative strokes, so the right cuff's are written out and not reflected
    right = " ".join(f"M{400 - x0 - (x1 - x0) * i / 8:.1f},{y0 + (y1 - y0) * i / 8 - 1:.1f} l-{1.5 - i * 0.1:.1f},-{12 + (i * 5) % 7}" for i in range(1, 8))  # fmt: skip
    return [*out, _line(f"{pulls} {right}", 1.4, ' stroke-opacity=".55"', j.seam(color))]


def _crinkles(fit: j.Fit) -> list[str]:
    """The sharp little creases of a thin shell: a dark side and a lit one to each."""
    p, h, c = fit.pit, fit.hem, fit.chest
    marks = (
        (-0.86, 0.32, 34, 16), (-0.7, 0.62, 30, -14), (-0.34, 0.8, 26, 12), (0.3, 0.86, 28, -12),
        (0.62, 0.36, 32, -18), (0.84, 0.66, -30, -14), (0.28, 0.5, 24, 14),
    )  # fmt: skip
    out = []
    for u, v, dx, dy in marks:
        x, y = 200 + u * c, p + v * (h - p)
        out.append(
            _dim(
                f"M{x:.1f},{y:.1f} L{x + dx * 0.55:.1f},{y + dy * 0.2:.1f} L{x + dx:.1f},{y + dy:.1f} L{x + dx * 0.4:.1f},{y + dy * 0.75:.1f} Z",
                0.12,
            )
        )
        out.append(
            _highlight(
                f"M{x:.1f},{y - 2:.1f} L{x + dx * 0.55:.1f},{y + dy * 0.2 - 2:.1f}", 1.4, 0.35
            )
        )
    return out


def _pouch(fit: j.Fit, paint: str, cloth: str, color: str, panel: str) -> list[str]:
    """An anorak's pouch pocket under its flap."""
    y, h = fit.pit + 52, fit.hem - 26
    bag = f"M138,{y} L262,{y} L266,{h} Q200,{h + 5} 134,{h} Z"
    flap = f"M134,{y - 8} L266,{y - 8} L267,{y + 18} Q200,{y + 24} 133,{y + 18} Z"
    return [
        j.group(
            "pocket",
            _dim(j.moved(bag, 2, 4), 0.18),
            *j.piece(bag, paint, cloth, "flat", "", 2.2),
            j.stitches(f"M143,{y + 22} L139,{h - 5} Q200,{h} 261,{h - 5} L257,{y + 22}", j.seam(color)),
            _dim(j.moved(flap, 1, 5), 0.22),
            *j.piece(flap, panel, cloth, "flat", "", 2.2),
            *[j.dot(x, y + 10, 3.8, j.METAL) for x in (146, 254)],
        )
    ]  # fmt: skip


# --------------------------------------------------------------------------
# Hoodie
# --------------------------------------------------------------------------

HOODIE = j.Fit(124, 334, 94, 104, 100, 34, 322, 54)


def hoodie(paint: str, fill: Fill, label: str | None, zip: str = "pullover", cloth: str = "jersey") -> list[str]:  # noqa: A002  # fmt: skip
    """A hooded sweatshirt: a deep hood lined in its own jersey, long drawcords, a pouch pocket
    (split by the zip of a zip-through one), and knitted cuffs and hem."""
    fit, color = HOODIE, fill.base
    seam = j.seam(color)
    rib = j.other(color, 0.12)
    h = fit.hem
    out = [
        j.lights(cloth),
        _shadow(200, h + 36, fit.skirt + 18),
        *j.rib_cuffs(fit, rib, rib),
        *j.arms(fit, paint, cloth),
        *j.rib_hem(fit, paint, 28, 5),
        *j.piece(fit.body(), paint, cloth),
        *j.drape(fit),
        *[j.stitches(d, seam) for d in j.sides(f"M{200 - fit.shoulder + 6},{fit.point + 3} Q{200 - fit.shoulder + 15},{fit.point + 42} {200 - fit.chest + 6},{fit.pit - 4}")],
        j.stitches(f"M{200 - fit.skirt + 3},{h - 6} Q200,{h + 1} {200 + fit.skirt - 3},{h - 6}", seam),
    ]  # fmt: skip
    y = h - 74
    bag = f"M158,{y} L242,{y} L268,{y + 44} L268,{h + 1} Q200,{h + 7} 132,{h + 1} L132,{y + 44} Z"
    mouth = f"M158,{y} L132,{y + 44}"
    pouch = [
        _dim(j.moved(bag, 0, -3), 0.12),
        *j.piece(bag, paint, cloth, "flat", "", 2.4),
        *[_line(d, 5, ' stroke-opacity=".28"', "#000000") for d in j.sides(j.moved(mouth, 4, 2))],
        *[j.stitches(d, seam) for d in j.sides(j.moved(mouth, 8, 3))],
        j.stitches(f"M160,{y + 5} L240,{y + 5}", seam),
    ]
    out.append(j.group("pocket", *pouch))
    out += j.hood(fit, paint, cloth, color, 92, 64, _shade(color, 0.3) if not j.dark(color) else "")
    if zip == "through":
        out.append(j.group("zip zip-through", *j.zipper(fit.top + 27, h + 32, color)))
    return [*out, *j.cords(fit, 20)]


# --------------------------------------------------------------------------
# Bolero, shrug and cape
# --------------------------------------------------------------------------


def bolero(
    paint: str, fill: Fill, label: str | None, style: str = "bolero", sleeve: str = "long",
    cloth: str = "",
) -> list[str]:  # fmt: skip
    """A short topper left open at the front, its lining seen between its two fronts: a tailored
    bolero with rounded fronts, a soft knitted shrug with a deep ribbed edge, or a cape in falling
    folds, shut at the neck by a clasp."""
    cloth = cloth or {"shrug": "knit", "cape": "satin"}.get(style, "velvet")
    if style == "cape":
        return _cape(paint, fill, cloth)
    return _topper(paint, fill, style, sleeve, cloth)


#: sleeve -> how far it lies out, where it ends and how wide it is there.
SLEEVES = {
    "long": (24, 346, 54),
    "three_quarter": (22, 290, 62),
    "short": (18, 208, 82),
    "none": (0, 0, 0),
}


def _topper(paint: str, fill: Fill, style: str, sleeve: str, cloth: str) -> list[str]:
    """A bolero or a shrug: the inside of its back, its two sleeves and its two rounded fronts."""
    color, shrug = fill.base, style == "shrug"
    out_, end, cuff = SLEEVES[sleeve]
    low = 272 if sleeve == "long" else 306
    fit = j.Fit(62, low, 110, 122, 118, out_, end, cuff, 40, 22)
    s, c, t = fit.shoulder, fit.chest, fit.top
    lining = _shade(color, 0.36) if not j.dark(color) else _tint(color, 0.14)
    back = f"M{200 - 40},{t} Q200,{t - 10} 240,{t} L282,{t + 60} L{200 + c - 14},{low - 14} Q200,{low - 2} {200 - c + 14},{low - 14} L118,{t + 60} Z"
    curve = 46 if shrug else 30
    front = (
        f"M{200 - 42},{t - 3} L{200 - s},{fit.point} Q{200 - s + 9},{fit.point + 40} {200 - c},{fit.pit} "
        f"Q{200 - c + 1},{(fit.pit + low) / 2:.1f} {200 - c + 5},{low - 6} Q{200 - c + 34},{low + 6} {200 - c + 62},{low - 4} "
        f"Q{200 - curve + 20},{low - 26} {200 - curve + 12},{low - 90} Q{200 - curve + 4},{t + 62} {200 - 42},{t - 3} Z"
    )
    edge = (
        f"M{200 - c + 5},{low - 6} Q{200 - c + 34},{low + 6} {200 - c + 62},{low - 4} "
        f"Q{200 - curve + 20},{low - 26} {200 - curve + 12},{low - 90} Q{200 - curve + 4},{t + 62} {200 - 42},{t - 3}"
    )
    out = [
        j.lights(cloth),
        _shadow(200, max(low, end) + 12, c + 4),
        *j.piece(back, lining, "", "flat", "", 2.4),
        _line(f"M{200 - 24},{t + 4} L{200 - 30},{low - 12} M224,{t + 4} L230,{low - 12}", 1.4, ' stroke-opacity=".5"', j.seam(lining)),
        _dim(f"M{200 - 40},{t} Q200,{t - 10} 240,{t} L236,{t + 22} Q200,{t + 10} 164,{t + 22} Z", 0.25),
        _path(f"M187,{t + 3} L213,{t + 3} L213,{t + 14} L187,{t + 14} Z", "#f6f3ea", 1),
    ]  # fmt: skip
    if sleeve != "none":
        for d in j.sides(fit.sleeve()):
            out.append(j.group(f"sleeve sleeve-{sleeve}", *j.piece(d, paint, cloth, "arm")))
        out += _sleeve_edge(fit, paint, fill, shrug, cloth)
        (x, y), (x2, y2) = fit.outer(0.25), fit.outer(0.85)
        out += [
            _highlight(d, 4, 0.3)
            for d in j.sides(f"M{x + 16:.1f},{y + 4:.1f} L{x2 + 14:.1f},{y2 - 2:.1f}")
        ]
    fronts = j.sides(front)
    parts: list[str] = []
    for d in fronts:
        parts += [
            _dim(j.moved(d, 3, 4) if d is fronts[0] else j.moved(d, -3, 4), 0.2),
            *j.piece(d, paint, cloth),
        ]
    out.append(j.group(f"hem-{style}", *parts))
    band = f"M{200 - c + 5},{low - 20} L{200 - c + 5},{low - 6} Q{200 - c + 34},{low + 6} {200 - c + 62},{low - 4} Q{200 - c + 71},{low - 12} {200 - c + 74},{low - 21} Q{200 - c + 36},{low - 8} {200 - c + 5},{low - 20} Z"
    out += j.hem(" ".join(j.sides(band)), paint, cloth)
    out += _front_edge(edge, paint, color, shrug, cloth)
    folds = f"M{200 - c + 6},{fit.pit + 6} Q{200 - c + 40},{fit.pit + 18} {200 - c + 54},{fit.pit + 50} Q{200 - c + 26},{fit.pit + 34} {200 - c + 6},{fit.pit + 26} Z"
    out += [_dim(d, 0.12) for d in j.sides(folds)]
    out += [
        _highlight(d, 5, 0.32)
        for d in j.sides(
            f"M{200 - c + 18},{low - 22} Q{200 - c + 14},{fit.pit + 40} {200 - c + 34},{fit.pit - 30}"
        )
    ]
    shine = (
        f"M{200 - c + 26},{fit.pit - 26} Q{200 - c + 20},{fit.pit + 30} {200 - c + 30},{low - 34}"
    )
    return [*out, *[j.gloss(d, cloth, 8) for d in j.sides(shine)]]


def _sleeve_edge(fit: j.Fit, paint: str, fill: Fill, shrug: bool, cloth: str) -> list[str]:
    """The end of the sleeve: a deep rib on a shrug, scallops on lace, a stitched hem on the rest."""
    color = fill.base
    if shrug:
        return j.rib_cuffs(fit, j.other(color, 0.1), color, 20)
    (x0, y0), (x1, y1) = fit.outer(1), fit.inner(1)
    if cloth == "lace":
        n = 6
        run = " ".join(
            f"Q{x0 + (x1 - x0) * (i + 0.5) / n:.1f},{y0 + (y1 - y0) * (i + 0.5) / n + 20:.1f} {x0 + (x1 - x0) * (i + 1) / n:.1f},{y0 + (y1 - y0) * (i + 1) / n + 3:.1f}"
            for i in range(n)
        )
        d = f"M{x0:.1f},{y0 + 3:.1f} {run} L{x1:.1f},{y1 - 4:.1f} L{x0:.1f},{y0 - 4:.1f} Z"
        return [p for own in j.sides(d) for p in j.piece(own, paint, "", "arm", "", 2)]
    (a0, b0), (a1, b1) = fit.outer(0.95), fit.inner(0.95)
    return [j.stitches(d, j.seam(color)) for d in j.sides(f"M{a0 + 2:.1f},{b0:.1f} Q{(a0 + a1) / 2:.1f},{(b0 + b1) / 2 + 5:.1f} {a1 - 1:.1f},{b1:.1f}")]  # fmt: skip


def _front_edge(edge: str, paint: str, color: str, shrug: bool, cloth: str) -> list[str]:
    """The edge of the two fronts: a wide rib, a row of lace scallops or a satin binding."""
    out: list[str] = []
    for d in j.sides(edge):
        if shrug:
            out += [
                _line(d, 17),
                _line(d, 13.6, "", j.other(color, 0.1)),
                _line(d, 13.6, ' stroke-dasharray="1.4 5" stroke-opacity=".6"', j.seam(color)),
                _highlight(d, 2.4, 0.3),
            ]
        elif cloth == "lace":
            out += [
                _line(d, 13, ' stroke-dasharray="0.1 11"'),
                _line(d, 10, ' stroke-dasharray="0.1 11"', paint),
                _line(d, 3, ' stroke-dasharray="0.1 11"', j.seam(color)),
            ]
        else:
            out += [
                _line(d, 7.4),
                _line(d, 4.8, "", j.other(color, 0.24)),
                _highlight(d, 1.6, 0.45),
            ]
    return out


def _cape_hem(low: float) -> list[str]:
    """The hem band of the cape's three gores: the middle one, then the two at its sides."""
    upper = [j.bend((36, low - 30), (116, low + 8), (200, low + 4), i / 10) for i in range(11)]
    lower = [j.bend((32, low - 14), (116, low + 24), (200, low + 20), i / 10) for i in range(11)]

    def ring(points: list[j.Point]) -> str:
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z"

    side = ring([*upper[:4], *reversed(lower[:4])])
    up, down = upper[3:], lower[3:]
    middle = [*up, *[(400 - x, y) for x, y in reversed(up)]]
    under = [*[(400 - x, y) for x, y in down], *reversed(down)]
    return [ring(middle + under), *j.sides(side)]


def _cape(paint: str, fill: Fill, cloth: str) -> list[str]:
    """A cape in soft folds that open towards its hem, a turned collar and a clasp at the neck."""
    color = fill.base
    top, low = 72, 330
    d = f"M162,{top} Q112,{top + 14} 84,{top + 84} Q52,{low - 90} 32,{low - 14} Q116,{low + 24} 200,{low + 20} Q284,{low + 24} 368,{low - 14} Q348,{low - 90} 316,{top + 84} Q288,{top + 14} 238,{top} Q200,{top + 16} 162,{top} Z"
    folds = [
        (f"M{200 - a},{top + 50} Q{200 - b * 0.7:.1f},{low - 120} {200 - b},{low + e} L{200 - b + 17},{low + e + 3} Q{200 - b * 0.62:.1f},{low - 110} {200 - a},{top + 50} Z", b)
        for a, b, e in ((66, 136, 5), (52, 98, 12), (36, 58, 16), (20, 24, 17))
    ]  # fmt: skip
    slit = f"M120,{top + 124} Q104,{top + 160} 98,{top + 204}"
    collar = f"M160,{top - 4} Q138,{top + 10} 132,{top + 40} Q168,{top + 38} 198,{top + 24} Q176,{top + 14} 160,{top - 4} Z"
    out = [
        j.lights(cloth),
        _shadow(200, low + 24, 150),
        j.group("cape", *j.piece(d, paint, cloth)),
        *[p for gore in _cape_hem(low) for p in j.hem(gore, paint, cloth)],
        *[_dim(own, 0.15) for f, _ in folds for own in j.sides(f)],
        *[_highlight(own, 6, 0.34) for a, b in ((60, 116), (44, 78), (28, 41)) for own in j.sides(f"M{200 - a},{top + 56} Q{200 - b * 0.7:.1f},{low - 116} {200 - b},{low - 4}")],
        _line(f"M200,{top + 28} L200,{low + 20}", 2.6),
        _dim(f"M200,{top + 28} L214,{low + 20} L200,{low + 20} Z", 0.24),
    ]  # fmt: skip
    for s in j.sides(slit):
        out += [
            _line(s, 5),
            _line(s, 2.6, "", j.inside(color)),
            _highlight(j.moved(s, -4, 0), 1.6, 0.4),
        ]
    out += [
        _path(
            f"M160,{top - 4} Q200,{top - 16} 240,{top - 4} Q224,{top + 18} 200,{top + 24} Q176,{top + 18} 160,{top - 4} Z",
            j.inside(color),
            LW_DETAIL,
        ),
        _path(f"M187,{top - 5} L213,{top - 5} L213,{top + 5} L187,{top + 5} Z", "#f6f3ea", 1),
    ]
    for own in j.sides(collar):
        out += [_dim(j.moved(own, 0, 5), 0.18), *j.piece(own, paint, cloth, "flat", "", 2.4)]
    y = top + 34
    chain = f"M186,{y} Q200,{y + 12} 214,{y}"
    out.append(
        j.group(
            "clasp",
            _line(chain, 4.4),
            _line(chain, 2.4, ' stroke-dasharray="3 1.4"', "#e2bf6a"),
            j.dot(185, y, 7, "#d6b56a", "clasp"),
            j.dot(215, y, 7, "#d6b56a", "clasp"),
        )
    )
    return out


SHAPES: dict[str, Callable[..., list[str]]] = {
    "bomber_jacket": bomber_jacket, "utility_jacket": utility_jacket, "shacket": shacket,
    "windbreaker": windbreaker, "hoodie": hoodie, "bolero": bolero,
}  # fmt: skip
