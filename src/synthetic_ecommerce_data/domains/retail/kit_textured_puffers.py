"""The textured drawings of puffer jackets and gilets (gen#1204).

A puffer is its filling: each baffle is blown up between two seams that pucker the cloth, and bulges
at the jacket's sides. Coat, Jacket and Puffer Jacket share the ``puffer`` shape, and :mod:`jacket_looks` reads
from each record how it is cut (its length, hood, quilting, collar and shell cloth) and which of the
three it is. A longline one is as long as a coat and a cropped one ends at the waist, both beside
sleeves of the same length. A gilet is the body alone, padded, diamond quilted or in fleece.

What a record states is marked for a test to read back: the length on the body (``hem-longline``), a
``hood``, the seams (``channel`` or ``diamond``) and a fleece's edge (``pile``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail import kit_jacket_parts as j
from synthetic_ecommerce_data.domains.retail.kit import Fill, _highlight, _line, _path
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim

#: (length, hooded) -> the jacket's measures.
FITS = {
    ("regular", False): j.Fit(66, 348, 98, 106, 108, 32, 326, 52),
    ("regular", True): j.Fit(122, 360, 90, 98, 101, 40, 340, 50),
    ("cropped", False): j.Fit(72, 284, 102, 112, 112, 24, 338, 54),
    ("cropped", True): j.Fit(122, 318, 92, 102, 102, 36, 346, 50),
    ("longline", False): j.Fit(52, 364, 76, 84, 95, 50, 252, 48),
    ("longline", True): j.Fit(98, 367, 72, 78, 88, 53, 262, 46),
}
#: How far apart the seams of each type's baffles lie: a Coat's are fine, a Puffer Jacket's broad.
BAFFLES = {"coat": 23, "jacket": 29, "puffer": 36}


def _across(fit: j.Fit, y: float) -> float:
    """Half the body's width at ``y``, from the shoulder's point down."""
    if y >= fit.pit:
        return fit.side(y)
    t = (y - fit.point) / (fit.pit - fit.point)
    return fit.shoulder + (fit.chest - fit.shoulder) * t


def _baffles(fit: j.Fit, step: float) -> list[float]:
    """The heights of the seams between the body's baffles, the last over the hem's band."""
    first, last = fit.point + 24, fit.hem - 20
    n = max(2, round((last - first) / step))
    return [first + (last - first) * i / n for i in range(n + 1)]


def _padded_body(fit: j.Fit, paint: str, cloth: str, color: str, step: float) -> list[str]:
    """The body in baffles, the lowest of them its hem, and the seams between them."""
    sag, rows = 6.0, [*_baffles(fit, step), fit.hem]
    n, s = fit.neck, fit.shoulder
    a = _across(fit, rows[0])
    yoke = (
        f"M{200 - n},{fit.top} Q{200 - s * 0.62:.1f},{fit.top + 3} {200 - s},{fit.point} Q{200 - s - 7},{fit.point + 13} {200 - a:.1f},{rows[0]:.1f} "
        f"Q200,{rows[0] + sag * 2:.1f} {200 + a:.1f},{rows[0]:.1f} Q{200 + s + 7},{fit.point + 13} {200 + s},{fit.point} Q{200 + s * 0.62:.1f},{fit.top + 3} {200 + n},{fit.top} "
        f"Q200,{fit.top + 12} {200 - n},{fit.top} Z"
    )
    shapes, seams = [yoke], []
    for y0, y1 in zip(rows, rows[1:], strict=False):
        w0, w1 = _across(fit, y0), _across(fit, y1)
        shapes.append(j.pad((200 - w0, y0), (200 + w0, y0), (200 + w1, y1), (200 - w1, y1), 3.6, sag * 2))  # fmt: skip
        seams.append(j.puckers((200 - w0, y0), (200 + w0, y0), sag * 2, j.seam(color, 0.5)))
    return [*j.pads(shapes, paint, cloth, "part-hem"), *seams]


def _padded_arms(fit: j.Fit, paint: str, cloth: str, color: str, step: float) -> list[str]:
    """Both sleeves in baffles down to an elastic cuff."""
    n = max(5, round((fit.end - fit.point) / step))
    stops = [i / n for i in range(n + 1)]
    out: list[str] = []
    high = (200 - fit.chest + 12, fit.point + 34)  # under the body, so the upper seams lie level
    low = fit.inner(1)
    pull = ((high[0] + low[0]) / 2 + 5, (high[1] + low[1]) / 2)
    ends = [(fit.outer(t), j.bend(high, pull, low, t)) for t in stops]
    shapes = [j.pad(a, b, d, c, 3.6, 7) for (a, b), (c, d) in zip(ends, ends[1:], strict=False)]
    (x0, y0), (x1, y1) = ends[-1]
    cuff = f"M{x0 + 6:.1f},{y0 - 2:.1f} L{x1 - 5:.1f},{y1 - 2:.1f} L{x1 - 7:.1f},{y1 + 12:.1f} L{x0 + 6:.1f},{y0 + 11:.1f} Z"
    for i in (0, 1):
        tone = j.other(color, 0.3)
        out += j.piece(j.sides(cuff)[i], tone, "", "arm", "", 2.4)
        out += j.pads([j.sides(d)[i] for d in shapes], paint, cloth)
    for a, b in ends[1:-1]:
        seam = j.seam(color, 0.5)
        out += [j.puckers(a, b, 7, seam), j.puckers((400 - b[0], b[1]), (400 - a[0], a[1]), 7, seam)]  # fmt: skip
    return out


def _quilted(fit: j.Fit, paint: str, cloth: str, color: str, size: float = 34) -> list[str]:
    """The jacket in diamond quilting: its sleeves and its body, over a bound hem."""
    seam = j.seam(color, 0.5)
    out: list[str] = []
    for d in j.sides(fit.sleeve()):
        out += [*j.piece(d, paint, cloth, "arm")]
    out += [j.diamonds(d, seam, size) for d in j.sides(fit.sleeve())]
    for d in j.sides(fit.sleeve(0.94, 1.0)):
        out += j.piece(d, j.other(color, 0.24), "", "arm", "", 2.2)
    body = fit.body()
    out += [
        *j.piece(body, paint, cloth),
        j.diamonds(body, seam, size),
        *j.hem(j.bottom(fit, 13), paint, cloth),
    ]  # fmt: skip
    return out


def _trim(fit: j.Fit, fill: Fill, cloth: str, build: str) -> list[str]:
    """What tells the three types apart: a Jacket has a smooth yoke in a second tone and a zipped
    chest pocket, a Coat a drawn-in waist, a Puffer Jacket a badge on its chest."""
    color = fill.base
    if build == "jacket":
        tone = j.other(color, 0.3)
        n, s, y = fit.neck, fit.shoulder, fit.point + 34
        a = _across(fit, y)
        yoke = f"M{200 - n},{fit.top} Q{200 - s * 0.62:.1f},{fit.top + 3} {200 - s},{fit.point} Q{200 - s - 5},{fit.point + 16} {200 - a:.1f},{y} Q200,{y + 24} {200 + a:.1f},{y} Q{200 + s + 5},{fit.point + 16} {200 + s},{fit.point} Q{200 + s * 0.62:.1f},{fit.top + 3} {200 + n},{fit.top} Q200,{fit.top + 12} {200 - n},{fit.top} Z"
        chest = f"M{200 + 32},{y + 34} L{200 + 72},{y + 28}"
        return [
            *j.piece(yoke, tone, cloth, "flat", "", 2.4),
            j.stitches(f"M{200 - a + 4:.1f},{y - 6} Q200,{y + 17} {200 + a - 4:.1f},{y - 6}", j.seam(tone)),
            _line(chest, 8), _line(chest, 5.6, "", tone), _line(chest, 2.4, ' stroke-dasharray="1.8 1.6"', "#dfe3e7"),
        ]  # fmt: skip
    if build == "coat":
        y = (fit.pit + fit.hem) / 2 - 8
        a = fit.side(y)
        belt = f"M{200 - a - 2:.1f},{y} Q200,{y + 13} {200 + a + 2:.1f},{y}"
        return [_line(belt, 9, ' stroke-opacity=".35"', "#000000"), _line(belt, 5, "", j.other(color, 0.3)), _highlight(belt, 1.4, 0.35)]  # fmt: skip
    x, y = 252, fit.pit - 12
    return [_path(f"M{x - 11},{y - 8} L{x + 11},{y - 9} L{x + 11},{y + 7} L{x - 11},{y + 8} Z", j.other(color, 0.5), 1.4), _line(f"M{x - 6},{y - 1} L{x + 6},{y - 2} M{x - 6},{y + 3} L{x + 2},{y + 2.6}", 1.5, "", "#f4f4f2")]  # fmt: skip


def puffer(
    paint: str, fill: Fill, label: str | None, length: str = "regular", hood: str = "no",
    quilt: str = "channel", cloth: str = "nylon", build: str = "puffer", collar: str = "stand",
) -> list[str]:  # fmt: skip
    """A padded jacket: ``quilt`` channel is blown up in baffles across it, diamond in crossed
    seams. ``build`` is the type it is sold as (:data:`BAFFLES`)."""
    hooded = hood == "yes"
    fit, color, step = FITS[length, hooded], fill.base, BAFFLES[build]
    if quilt == "channel":
        garment = [*_padded_arms(fit, paint, cloth, color, step), j.group(f"hem-{length}", *_padded_body(fit, paint, cloth, color, step))]  # fmt: skip
    else:
        garment = [j.group(f"hem-{length}", *_quilted(fit, paint, cloth, color))]
    y = fit.pit + (fit.hem - fit.pit) * 0.42
    out = [
        j.lights(cloth),
        _shadow(200, max(fit.hem, fit.end * 0.98) + 6, fit.skirt + 14),
        *garment,
        *_trim(fit, fill, cloth, build),
        *j.zip_pockets((200 - fit.chest * 0.56, y, 200 - fit.chest * 0.68, y + 44), color),
        j.gloss(f"M{200 - fit.chest * 0.8:.1f},{fit.pit} L{200 - fit.chest * 0.84:.1f},{fit.hem - 40}", cloth),
        j.gloss(f"M{200 + fit.chest * 0.34:.1f},{fit.pit - 20} L{200 + fit.chest * 0.32:.1f},{fit.hem - 60}", cloth, 7),
    ]  # fmt: skip
    if hooded:
        out += [
            *_padded_hood(fit, paint, cloth, color),
            *j.zipper(fit.top + 30, fit.hem + 5, color),
        ]
        return [*out, *j.cords(fit, 34)]
    high = 38 if collar == "funnel" else 25
    out += _padded_collar(fit, paint, cloth, color, high)
    return [*out, *j.zipper(fit.top - high * 0.55, fit.hem + 5, color)]


def _padded_hood(fit: j.Fit, paint: str, cloth: str, color: str) -> list[str]:
    """A hood in baffles that run round its face opening."""
    y, seam = fit.top, j.seam(color, 0.5)
    if fit.top < 110:  # over a longline jacket, which needs the height
        return j.hood(fit, paint, cloth, color, 80, 54)
    rounds = [
        f"M{200 - k},{y - 4} Q{200 - k - 5},{y - 66 * r:.1f} 200,{y - 88 * r:.1f} Q{200 + k + 5},{y - 66 * r:.1f} {200 + k},{y - 4}"
        for k, r in ((57, 1.0),)
    ]
    ticks = " ".join(
        f"M{200 + sx * a},{y - b} L{200 + sx * c},{y - d}"
        for sx in (-1, 1)
        for a, b, c, d in ((46, 14, 62, 10), (47, 42, 66, 44), (34, 66, 48, 84), (12, 74, 16, 98))
    )
    return [*j.hood(fit, paint, cloth, color, 100, 64), _line(ticks, 1.8, "", seam), _highlight(rounds[0], 3, 0.3)]  # fmt: skip


def _padded_collar(fit: j.Fit, paint: str, cloth: str, color: str, high: float) -> list[str]:
    """A padded collar in two rounds, open at the top on its lining."""
    n, y = fit.neck + 4, fit.top + 8
    mid = y - high * 0.5
    row = f"M{200 - n - 2},{mid:.1f} Q200,{mid + 15:.1f} {200 + n + 2},{mid:.1f}"
    return [
        *j.stand(fit, paint, cloth, color, high),
        _dim(f"{row} Q200,{mid + 20:.1f} {200 - n - 2},{mid:.1f} Z", 0.2),
        j.puckers((200 - n - 2, mid), (200 + n + 2, mid), 15, j.seam(color, 0.5), 9, "seam"),
    ]


# --------------------------------------------------------------------------
# Gilet
# --------------------------------------------------------------------------

#: A gilet has no sleeves, so it is drawn larger than a jacket.
GILET = j.Fit(62, 352, 104, 120, 121, 0, 0, 0, 42, 22)


def _vest(fit: j.Fit) -> str:
    """The gilet's outline: its shoulders, and its armholes cut in below them."""
    n, s, c, h = fit.neck, fit.shoulder, fit.chest, fit.skirt
    left = f"M{200 - n},{fit.top} L{200 - s},{fit.point} Q{200 - s + 20},{fit.point + 56} {200 - c},{fit.pit + 26} Q{200 - c + 1},{(fit.pit + fit.hem) / 2:.1f} {200 - h},{fit.hem} "
    right = f"Q200,{fit.hem + 14} {200 + h},{fit.hem} Q{200 + c - 1},{(fit.pit + fit.hem) / 2:.1f} {200 + c},{fit.pit + 26} Q{200 + s - 20},{fit.point + 56} {200 + s},{fit.point} L{200 + n},{fit.top} Q200,{fit.top + 12} {200 - n},{fit.top} Z"
    return left + right


def _hole(fit: j.Fit, y: float) -> float:
    """Half the gilet's width at ``y``: at the armhole's own curve, then down its side."""
    pit = fit.pit + 26
    if y >= pit:
        return fit.side(y)
    a, b, c = (fit.shoulder, fit.point), (fit.shoulder - 20, fit.point + 56), (fit.chest, pit)
    t = 0.0
    while j.bend(a, b, c, t)[1] < y:
        t += 0.01
    return j.bend(a, b, c, t)[0]


def gilet(paint: str, fill: Fill, label: str | None, padding: str = "padded", cloth: str = "nylon") -> list[str]:  # fmt: skip
    """A sleeveless jacket with a high collar and a zip: blown up in baffles, quilted in diamonds
    or cut from a deep fleece, with bound armholes."""
    fit, color = GILET, fill.base
    body, seam = _vest(fit), j.seam(fill.base, 0.5)
    cloth = "teddy" if padding == "fleece" else cloth
    out = [j.lights(cloth), _shadow(200, fit.hem + 8, fit.skirt + 6)]
    if padding == "padded":
        rows = [*_baffles(fit, 36), fit.hem]
        a = _hole(fit, rows[0])
        n, s = fit.neck, fit.shoulder
        yoke = f"M{200 - n},{fit.top} L{200 - s},{fit.point} Q{200 - s},{fit.point + 14} {200 - a:.1f},{rows[0]:.1f} Q200,{rows[0] + 12:.1f} {200 + a:.1f},{rows[0]:.1f} Q{200 + s},{fit.point + 14} {200 + s},{fit.point} L{200 + n},{fit.top} Q200,{fit.top + 12} {200 - n},{fit.top} Z"
        shapes, seams = [yoke], []
        for y0, y1 in zip(rows, rows[1:], strict=False):
            w0, w1 = _hole(fit, y0), _hole(fit, y1)
            shapes.append(j.pad((200 - w0, y0), (200 + w0, y0), (200 + w1, y1), (200 - w1, y1), 3.6 if y0 > fit.pit + 20 else 0.5, 12))  # fmt: skip
            seams.append(j.puckers((200 - w0, y0), (200 + w0, y0), 12, seam))
        out.append(j.group("hem-short", *j.pads(shapes, paint, cloth, "part-hem"), *seams))
    else:
        out.append(j.group("hem-short", *j.piece(body, paint, cloth)))
        if padding == "quilted":
            out.append(j.diamonds(body, seam, 38))  # fmt: skip
        out += j.hem(j.bottom(fit, 16, 14 * 0.5), paint, cloth)
    binding = f"M{200 - fit.shoulder},{fit.point} Q{200 - fit.shoulder + 20},{fit.point + 56} {200 - fit.chest},{fit.pit + 26}"
    for d in j.sides(binding):
        out += [_line(d, 9), _line(d, 6, "", j.other(color, 0.3)), _highlight(d, 1.6, 0.4)]
    out += j.zip_pockets((132, 232, 118, 284), color)
    if padding == "fleece":
        out += _fleece_front(fit, paint, fill)
    else:
        out += _padded_collar(fit, paint, cloth, color, 32)
    out += [
        j.gloss(f"M{200 - fit.chest * 0.8:.1f},{fit.pit + 30} L{200 - fit.chest * 0.82:.1f},{fit.hem - 40}", cloth),
        j.gloss(f"M{200 + fit.chest * 0.36:.1f},{fit.pit - 30} L{200 + fit.chest * 0.34:.1f},{fit.hem - 60}", cloth, 7),
    ]  # fmt: skip
    return [*out, *j.zipper(fit.top - 18, fit.hem + 6, color)]


def _fleece_front(fit: j.Fit, paint: str, fill: Fill) -> list[str]:
    """A fleece gilet's collar with its deep pile standing over the edge (``pile``), and the smooth
    nylon chest pocket and yoke that are sewn on it."""
    color, tone = fill.base, j.other(fill.base, 0.34)
    n, y = int(fit.neck) + 3, fit.top - 24
    tufts = " ".join(f"Q{x + 3},{y - 7 - (i % 3) * 2} {x + 6},{y - 2 + (i % 2)}" for i, x in enumerate(range(200 - n + 6, 200 + n - 8, 6)))  # fmt: skip
    chest = "M226,142 L282,140 L282,186 L226,188 Z"
    return [
        *j.stand(fit, paint, "teddy", color, 32),
        j.group("pile", _path(f"M{200 - n + 6},{y - 2} {tufts} L{200 + n - 8},{y + 5} Q200,{y + 14} {200 - n + 6},{y + 5} Z", paint, 1.8)),
        *j.piece(chest, tone, "", "flat", "", 2.2),
        j.stitches("M230,146 L278,144.4 L278,182.4 L230,184 Z", j.seam(tone)),
        _line("M230,153 L278,151.4", 5), _line("M230,153 L278,151.4", 2.4, ' stroke-dasharray="1.8 1.6"', "#dfe3e7"),
    ]  # fmt: skip


SHAPES: dict[str, Callable[..., list[str]]] = {"puffer": puffer, "gilet": gilet}
