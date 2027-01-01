"""School skirts, kilts and pinafores, in the cloth of :mod:`kit_school_cloth` (gen#1204).
:mod:`kit_textured_school` draws the other garments and names every shape."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.kit_school_cloth import (
    GOLD,
    SEWN,
    SIDES,
    STEEL,
    Lay,
    _button,
    _cloth,
    _defs,
    _g,
    _ground,
    _is_dark,
    _seam,
    _stitch,
    _tag,
)


def _pleats(
    lay: Lay,
    fill: Fill,
    top: tuple[float, float],
    hem: tuple[float, float, float],
    n: int,
    only: slice = slice(None),
) -> str:
    """Knife pleats: ``n - 1`` folds from ``top`` (its half-width and height) down to ``hem`` (its
    half-width, height and how far its middle hangs lower), each with its shaded underlay."""
    (w0, v0), (w1, v1, sag) = top, hem
    out = []
    for i in list(range(1, n))[only]:
        a, b = -1 + 2 * i / n, -1 + 2 * (i + 0.36) / n
        end, far = v1 + sag * (1 - a * a) - 1, v1 + sag * (1 - b * b) - 1
        fold = f"M{w0 * a:.1f},{v0} L{w1 * a:.1f},{end:.1f}"
        c = -1 + 2 * (i - 0.3) / n
        out.append(
            _g(
                "pleat",
                _dim(lay.d(f"{fold} L{w1 * b:.1f},{far:.1f} Z"), 0.2),
                _line(lay.d(fold), 1.7, "", _seam(fill.base)),
                _highlight(lay.d(f"M{w0 * c:.1f},{v0 + 10} L{w1 * c:.1f},{end - 8:.1f}"), 2.2, 0.2),
            )
        )
    return "".join(out)


#: (style, length) -> half the waist, half the hem and the length of a skirt, in its units.
SKIRTS = {
    ("pleated", "knee"): (62, 106, 200), ("pleated", "midi"): (58, 106, 250),
    ("a_line", "knee"): (62, 101, 196), ("a_line", "midi"): (58, 98, 250),
    ("kilt", "knee"): (64, 96, 196), ("kilt", "midi"): (60, 94, 250),
}  # fmt: skip


def school_skirt(
    paint: str, fill: Fill, label: str | None, style: str = "pleated", length: str = "knee"
) -> list[str]:
    """A school skirt laid flat: knife pleats all round, a plain A-line with darts and a side zip,
    or a wrapped kilt with leather straps, a fringed edge and its pin."""
    waist, hem, long = SKIRTS[style, length]
    lay = Lay(326 / long, 34)
    sag = 9
    seam = _seam(fill.base)
    band_foot = 21
    body = f"M{-waist},16 L{waist},16 Q{waist + 8},{long * 0.36:.0f} {hem},{long - 6} Q0,{long + 2 * sag - 6} {-hem},{long - 6} Z"
    out = [
        _ground(lay.xy(0, long)[1]),
        _defs("twill"),
        _g(f"hem-{length}", _cloth(lay.d(body), paint, "twill")),
    ]
    if style == "pleated":
        out.append(_pleats(lay, fill, (waist, band_foot), (hem, long - 6, sag), 13))
    elif style == "a_line":
        for flip in SIDES:
            out.append(
                _line(
                    lay.d(f"M{waist * 0.5},{band_foot + 2} L{waist * 0.56},{band_foot + 34}", flip),
                    1.6,
                    "",
                    seam,
                )
            )
            out.append(
                _dim(
                    lay.d(
                        f"M{waist * 0.5},{band_foot + 2} L{waist * 0.56},{band_foot + 34} L{waist * 0.62},{band_foot + 2} Z",
                        flip,
                    ),
                    0.14,
                )
            )
        drape = (f"M-34,{long - 4} Q-36,{long * 0.6:.0f} -24,{long * 0.4:.0f} Q-28,{long * 0.7:.0f} -12,{long - 2} Z",
                 f"M30,{long - 2} Q28,{long * 0.62:.0f} 20,{long * 0.42:.0f} Q34,{long * 0.66:.0f} 52,{long - 5} Z")  # fmt: skip
        out += [_dim(lay.d(d), 0.12) for d in drape]
        out.append(
            _highlight(
                lay.d(
                    f"M-46,{long - 24} Q-46,{long * 0.6:.0f} -38,{long * 0.34:.0f} M12,{long - 20} L10,{long * 0.5:.0f}"
                ),
                6,
                0.2,
            )
        )
        out.append(
            _stitch(
                lay.d(f"M{-hem + 2},{long - 16} Q0,{long + 2 * sag - 16} {hem - 2},{long - 16}"),
                fill.base,
            )
        )
        zipped = (
            f"M{waist - 5},{band_foot} Q{waist + 1},{band_foot + 22} {waist + 5},{band_foot + 46}"
        )
        out += [
            _line(lay.d(zipped), 5, "", _shade(fill.base, 0.5)),
            _line(lay.d(zipped), 2.2, ' stroke-dasharray="1.8 1.6"', "#d5d9dd"),
        ]
    else:
        out.append(_kilt(lay, paint, fill, waist, hem, long, sag))
    band = f"M{-waist},2 Q0,11 {waist},2 L{waist + 1},{band_foot} Q0,{band_foot + 9} {-waist - 1},{band_foot} Z"
    inside = _tint(fill.base, 0.2) if _is_dark(fill.base) else _shade(fill.base, 0.4)
    out += [
        _path(
            lay.d(f"M{-waist + 2},3 Q0,-7 {waist - 2},3 Q0,12 {-waist + 2},3 Z"), inside, LW_DETAIL
        ),
        _tag(lay, -1, 9),
        _g(
            "waistband",
            _cloth(lay.d(band), paint, "twill", cls="part-waistband", width=2.4),
            _stitch(
                lay.d(
                    f"M{-waist + 2},{band_foot - 4} Q0,{band_foot + 5} {waist - 2},{band_foot - 4}"
                ),
                fill.base,
                1.0,
            ),
        ),
    ]
    if style == "kilt":
        out += _kilt_strap(lay, waist)
    else:
        out.append(_button(*lay.xy(waist - 8, 12.5), 3.8 * lay.k, _seam(fill.base, 0.55)))
    return out


def _kilt(
    lay: Lay, paint: str, fill: Fill, waist: float, hem: float, long: float, sag: float
) -> str:
    """A kilt's pleats at the back of the wrap, its plain front apron beside them, the fringe down
    the apron's edge, and the pin."""
    top, foot = -waist * 0.3, -hem * 0.3
    end = long - 6 + sag * (1 - (foot / hem) ** 2)
    apron = f"M{top:.1f},16 L{waist},16 Q{waist + 8},{long * 0.36:.0f} {hem},{long - 6} Q{hem * 0.4:.0f},{long + sag * 1.4 - 5:.0f} {foot:.1f},{end:.1f} Z"
    ticks = []
    for i in range(1, 36):
        t = i / 36
        x, y = top + (foot - top) * t, 22 + (end - 22) * t
        ticks.append(f"M{x + 1:.1f},{y:.1f} L{x - 6:.1f},{y + 2.5:.1f}")
    fringe = " ".join(ticks)
    behind = _pleats(lay, fill, (waist, 21), (hem, long - 6, sag), 24, slice(0, 8))
    drape = f"M{hem * 0.3:.0f},{long} Q{hem * 0.28:.0f},{long * 0.6:.0f} 18,{long * 0.4:.0f} Q{hem * 0.36:.0f},{long * 0.66:.0f} {hem * 0.5:.0f},{long - 2} Z"
    shade = lay.d(
        f"M{top:.1f},22 L{foot:.1f},{end:.1f} L{foot - 13:.1f},{end - 1:.1f} L{top - 7:.1f},22 Z"
    )
    x, y = lay.xy(foot * 0.6 + top * 0.4 + 9, long * 0.62)
    k = lay.k
    pin = f"M{x:.1f},{y:.1f} L{x + 2 * k:.1f},{y + 40 * k:.1f} M{x + 7 * k:.1f},{y + 2 * k:.1f} L{x + 8 * k:.1f},{y + 39 * k:.1f} M{x:.1f},{y:.1f} Q{x + 3 * k:.1f},{y - 9 * k:.1f} {x + 7 * k:.1f},{y + 2 * k:.1f} M{x + 2 * k:.1f},{y + 40 * k:.1f} Q{x + 5 * k:.1f},{y + 47 * k:.1f} {x + 8 * k:.1f},{y + 39 * k:.1f}"
    return "".join(
        (
            behind,
            _dim(shade, 0.22),
            _g("fringe", _line(lay.d(fringe), 2.4, "", INK), _line(lay.d(fringe), 1.4, "", _tint(fill.base, 0.25))),
            _cloth(lay.d(apron), paint, "twill"),
            _dim(lay.d(drape), 0.12),
            _highlight(lay.d(f"M6,{long * 0.3:.0f} L8,{long - 26}"), 6, 0.18),
            _stitch(lay.d(f"M{top + 5:.1f},26 L{foot + 6:.1f},{end - 3:.1f}"), fill.base),
            _g("kilt-pin", _line(pin, 4.4 * k / 1.6), _line(pin, 2.6 * k / 1.6, "", GOLD), _highlight(f"M{x + 0.2 * k:.1f},{y + 4 * k:.1f} L{x + 1.4 * k:.1f},{y + 30 * k:.1f}", 1, 0.8)),
        )
    )  # fmt: skip


def _kilt_strap(lay: Lay, waist: float) -> list[str]:
    """The leather strap and buckle that fasten a kilt's apron at the waist."""
    x, y = lay.xy(waist - 22, 13.5)
    k = lay.k
    strap = f"M{x - 12 * k:.1f},{y - 4 * k:.1f} L{x + 21 * k:.1f},{y - 6 * k:.1f} L{x + 21 * k:.1f},{y + 3 * k:.1f} L{x - 12 * k:.1f},{y + 5 * k:.1f} L{x - 16 * k:.1f},{y + 0.5 * k:.1f} Z"
    frame = f"M{x - 1 * k:.1f},{y - 7 * k:.1f} L{x + 9 * k:.1f},{y - 7.6 * k:.1f} L{x + 9 * k:.1f},{y + 6 * k:.1f} L{x - 1 * k:.1f},{y + 6.6 * k:.1f} Z"
    return [
        _g(
            "strap-buckle",
            _path(strap, "#3a2a22", 1.4),
            _line(frame, 4),
            _line(frame, 2.2, "", STEEL),
        ),
    ]


def school_pinafore(
    paint: str, fill: Fill, label: str | None, style: str = "pinafore"
) -> list[str]:
    """A sleeveless school dress laid flat, alone: a pinafore has a squared bib between two
    buttoned straps, a jumper dress a scoop neck cut in its own bodice; both have a pleated
    skirt."""
    lay = Lay(1.36, 36)
    inside = _tint(fill.base, 0.2) if _is_dark(fill.base) else _shade(fill.base, 0.4)
    seam = _seam(fill.base)
    waist, hem, joint, long = 72, 118, 104, 236
    skirt = f"M{-waist},{joint - 4} L{waist},{joint - 4} Q{waist + 14},{joint + 34} {hem},{long - 5} Q0,{long + 13} {-hem},{long - 5} Q{-waist - 14},{joint + 34} {-waist},{joint - 4} Z"
    out = [
        _ground(lay.xy(0, long)[1]),
        _defs("twill"),
        _cloth(lay.d(skirt), paint, "twill"),
        _pleats(lay, fill, (waist, joint + 6), (hem - 2, long - 5, 9), 11),
    ]
    if style == "pinafore":
        back = f"M-50,26 Q0,34 50,26 Q54,62 {waist - 2},76 L{waist},{joint} L{-waist},{joint} L{-waist + 2},76 Q-54,62 -50,26 Z"
        out += [_path(lay.d(back), inside, SEWN), _dim(lay.d(back), 0.12)]
        front = "M-52,42 Q-55,10 -46,2 Q-38,-5 -28,2 Q-35,12 -32,42 L-32,54 L-42,61 L-52,54 Z"
        out += [
            _path(d, inside, SEWN)
            for d in lay.both("M-46,2 Q-38,-5 -28,2 Q-20,12 -18,34 L-36,34 Q-34,14 -46,2 Z")
        ]
        bib = f"M-52,38 L52,38 Q54,64 {waist},78 L{waist + 1},{joint} Q0,{joint + 8} {-waist - 1},{joint} L{-waist},78 Q-54,64 -52,38 Z"
        out.append(
            _g(
                "bib",
                _cloth(lay.d(bib), paint, "twill"),
                _stitch(
                    lay.d(f"M-48,43 L48,43 Q50,66 {waist - 4},82 M-48,43 Q-50,66 {-waist + 4},82"),
                    fill.base,
                ),
                _dim(
                    lay.d(
                        f"M-30,{joint} Q-34,82 -26,70 Q-24,86 -18,{joint + 2} Z M26,{joint + 2} Q26,84 20,68 Q34,82 38,{joint} Z"
                    ),
                    0.12,
                ),
                _highlight(lay.d("M-40,52 Q-42,74 -50,92"), 5, 0.22),
            )
        )
        if fill.detail:
            out.append(_path(" ".join(lay.both(front)), paint, 1, ' class="part-straps"'))
        out += [_g("strap", _cloth(d, paint, "twill", "round", width=2.4)) for d in lay.both(front)]
        out += [_button(*lay.xy(u, 47), 5 * lay.k, _seam(fill.base, 0.55)) for u in (-42, 42)]
    else:
        nape = "M-34,2 Q0,14 34,2 L38,40 Q0,70 -38,40 Z"
        out += [_path(lay.d(nape), inside, SEWN), _tag(lay, 13, 10)]
        front = f"M-34,1 L-56,8 Q-46,44 {-waist - 2},66 L{-waist},{joint} Q0,{joint + 8} {waist},{joint} L{waist + 2},66 Q46,44 56,8 L34,1 Q34,52 0,53 Q-34,52 -34,1 Z"
        strap = (
            "M-34,1 L-56,8 Q-52,26 -56,42 L-28,42 Q-34,26 -34,1 Z",
            "M34,1 L56,8 Q52,26 56,42 L28,42 Q34,26 34,1 Z",
        )
        out.append(_cloth(lay.d(front), paint, "twill"))
        if fill.detail:
            out.append(_path(lay.d(" ".join(strap)), paint, 1, ' class="part-straps"'))
        out += [
            _g(
                "scoop",
                _line(lay.d("M-34,1 Q-34,52 0,53 Q34,52 34,1"), 2.6),
                _stitch(lay.d("M-38,3 Q-38,57 0,57 Q38,57 38,3"), fill.base),
            ),
            *[_stitch(d, fill.base) for d in lay.both(f"M-52,9 Q-42,46 {-waist + 2},70")],
            *[_line(d, 1.7, "", seam) for d in lay.both(f"M-46,40 Q-32,66 -34,{joint + 1}")],
            *[
                _dim(d, 0.13)
                for d in lay.both(
                    f"M-46,40 Q-32,66 -34,{joint + 1} L-28,{joint + 2} Q-26,66 -46,40 Z"
                )
            ],
            _highlight(lay.d("M-44,16 Q-40,36 -44,48 M-46,74 L-47,98"), 5, 0.22),
        ]
    out.append(
        _g("waist-seam", _line(lay.d(f"M{-waist},{joint} Q0,{joint + 8} {waist},{joint}"), 2.4),
           _stitch(lay.d(f"M{-waist + 1},{joint - 5} Q0,{joint + 3} {waist - 1},{joint - 5}"), fill.base))
    )  # fmt: skip
    return out
