"""Audio for the retail drawing kit (gen#956): headphones, portable speakers and soundbars.

================  ============================================  ===================================
shape             draws                                         params
================  ============================================  ===================================
headphones        a padded headband over two ear cups, each     fit (over-ear, on-ear), connection
                  shell turned a little to show its cushion:    (wireless, wired, usb-c)
                  tall ovals that cover the ear, or small
                  round cups ringed by a flat cushion under a
                  slim band; a cable and a jack, a cable
                  and a USB-C plug, or a power light and a
                  button
portable_speaker  ``mini``: a round puck speaker, its grille    speaker_size (mini, compact,
                  face on, with a lanyard; ``compact``: a       large)
                  fabric cylinder lying down, its end a
                  passive radiator; ``large``: an upright
                  party speaker with two woofers and a handle
soundbar          a bar seen from a little above; for a ``.1``  channels (2.0, 2.1, 3.1, 5.1)
                  a subwoofer box behind it, and for ``5.1``
                  two rear satellites; a driver per front
                  channel on the bar
================  ============================================  ===================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a headphone's ``fit`` or a soundbar's ``channels`` draws what it states (gen#512).

Each shape is drawn large, lit and shaded (gen#1210): its faces in the record's fill under a
light from the left (``_toned``), on a ground shadow, so it covers half of the product area. A
soundbar sold alone (``2.0``) is a bar about five times as wide as it is deep seen from above,
and covers about a third of it: docs/retail-prototype/electronics-fill-1210.md.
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
from synthetic_ecommerce_data.domains.retail.kit_appliances import _ellipse_d, _shadow, _toned
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: The dark mesh of a grille and the cushion of an ear pad.
MESH = "#3a3b40"
#: A plug's metal and a power light's green.
STEEL = "#c3c7cd"
LIGHT = "#2fbf71"


def _rr(x: float, y: float, w: float, h: float, r: float) -> str:
    """A rounded rectangle as path data, so a tone can be laid over it."""
    r = min(r, w / 2, h / 2)
    return (
        f"M{x + r:.1f},{y:.1f} L{x + w - r:.1f},{y:.1f} "
        f"A{r:.1f},{r:.1f} 0 0 1 {x + w:.1f},{y + r:.1f} "
        f"L{x + w:.1f},{y + h - r:.1f} A{r:.1f},{r:.1f} 0 0 1 {x + w - r:.1f},{y + h:.1f} "
        f"L{x + r:.1f},{y + h:.1f} A{r:.1f},{r:.1f} 0 0 1 {x:.1f},{y + h - r:.1f} "
        f"L{x:.1f},{y + r:.1f} A{r:.1f},{r:.1f} 0 0 1 {x + r:.1f},{y:.1f} Z"
    )


def _poly(*points: tuple[float, float]) -> str:
    """A closed polygon as path data: a box's top or side face."""
    first, *rest = points
    return (
        f"M{first[0]:.1f},{first[1]:.1f} " + " ".join(f"L{x:.1f},{y:.1f}" for x, y in rest) + " Z"
    )


def _face(d: str, fill: str, width: float = LW_DETAIL) -> list[str]:
    """A face in ``fill`` with the light laid over it."""
    return [_path(d, fill, width), *_toned(d)]


def _plug(connection: str) -> list[str]:
    """The cable down from the left cup and its plug: a 3.5 mm jack or a USB-C plug."""
    out = [_line("M96,350 C104,366 150,360 176,350", 4.0)]
    if connection == "usb-c":
        return [
            *out,
            _rect(172, 338, 34, 22, STEEL, 4, LW_DETAIL),
            _rect(205, 343, 12, 12, MESH, 3),
        ]
    return [*out, _rect(172, 340, 26, 18, MESH, 3, LW_DETAIL), _rect(197, 345, 20, 8, STEEL, 2)]


def _band(paint: str, fill: Fill, top: float, thick: float, end: float) -> list[str]:
    """A padded headband from one cup to the other, its peak at ``top``: the outer band in the
    fill, toned, and the dark cushion under it."""
    c_out, c_in = (top - 0.25 * end) / 0.75, (top + thick - 0.25 * end) / 0.75
    band = (
        f"M62,{end} C62,{c_out:.1f} 338,{c_out:.1f} 338,{end} "
        f"L302,{end} C302,{c_in:.1f} 98,{c_in:.1f} 98,{end} Z"
    )
    c_pad = (top + thick + 16 - 0.25 * end) / 0.75
    pad = (
        f"M98,{end} C98,{c_in:.1f} 302,{c_in:.1f} 302,{end} "
        f"L288,{end} C288,{c_pad:.1f} 112,{c_pad:.1f} 112,{end} Z"
    )
    return [_path(pad, MESH, LW_DETAIL), _path(band, paint), *_toned(band)]


def headphones(paint: str, fill: Fill, label: str | None, fit: str = "over-ear",
               connection: str = "wireless") -> list[str]:  # fmt: skip
    """Headphones: the band, two cups by ``fit`` and, by ``connection``, a cable or a light."""
    if fit == "over-ear":
        rx, ry, cy = 72, 102, 252
        out = [_shadow(200, 360, 150), *_band(paint, fill, 34, 40, 226)]
    else:
        rx, ry, cy = 60, 60, 282
        out = [_shadow(200, 360, 150), *_band(paint, fill, 34, 40, 200)]
    for side, cx in ((-1, 104), (1, 296)):
        shell = _ellipse_d(cx, cy, rx, ry)
        if fit == "over-ear":
            pad = _ellipse_d(cx - side * 38, cy, rx * 0.6, ry * 0.94)
            out += [_path(pad, MESH, LW_DETAIL), *_toned(pad),
                    _rect(cx - 13, cy - ry - 26, 26, 40, STEEL, 6, LW_DETAIL)]  # fmt: skip
        else:
            # A small round cup, its flat cushion a ring around the shell's face, under the same
            # slim band as an over-ear pair (AUH008 sells "a slim band"): a pad that rests on the
            # ear, not a tall oval that covers it.
            out += [_rect(cx - 13, 190, 26, cy - ry - 180, STEEL, 6, LW_DETAIL),
                    *_face(_ellipse_d(cx, cy, rx + 16, ry + 16), MESH)]  # fmt: skip
        out += [
            *_face(shell, paint, 3.0),
            _ell(cx, cy, rx * 0.62, ry * 0.62, _tint(fill.base, 0.25), LW_DETAIL),
            _ell(cx, cy, rx * 0.2, ry * 0.2, _shade(fill.base, 0.3), LW_DETAIL),
        ]
    if connection == "wireless":
        out += [
            _ell(296, cy + ry * 0.78, 5, 5, LIGHT, 1.2),
            _rect(330, cy - 20, 8, 40, MESH, 3, 1.0),
        ]
    else:
        out += _plug(connection)
    out.append(
        _highlight(
            f"M{104 - rx + 12},{cy - 10} C{104 - rx + 14},{cy - 60} "
            f"80,{cy - ry + 10} 104,{cy - ry + 6}",
            5,
            0.55,
        )
    )
    out.append(_highlight("M84,170 C92,96 140,60 196,52", 5, 0.45))
    return _label(out, label)


def portable_speaker(paint: str, fill: Fill, label: str | None,
                     speaker_size: str = "compact") -> list[str]:  # fmt: skip
    """A portable speaker by ``speaker_size``: a round puck, a fabric cylinder lying down, or an
    upright party speaker."""
    out = [_shadow(200, 356, 150)]
    if speaker_size == "mini":
        out.append(_line("M108,96 C70,56 92,22 136,40", 8.0, "", _shade(fill.base, 0.35)))
        body = _ellipse_d(206, 208, 146, 146)
        grille = _ellipse_d(206, 208, 116, 116)
        out += [*_face(body, paint, 3.0), *_face(grille, MESH)]
        out += [_ell(206 + dx, 208 + dy, 3, 3, _tint(MESH, 0.3), 0.6)
                for dx in range(-90, 91, 18) for dy in range(-90, 91, 18)
                if dx * dx + dy * dy < 96 * 96]  # fmt: skip
        out += [_ell(206, 208, 30, 30, _shade(fill.base, 0.2), LW_DETAIL)]
        out.append(_highlight("M96,160 C110,110 150,82 196,74", 6, 0.55))
        return _label(out, label)
    if speaker_size == "compact":
        y0, y1, x0, x1, ex = 108.0, 312.0, 64.0, 316.0, 40.0
        ry = (y1 - y0) / 2
        body = f"M{x0},{y0} L{x1},{y0} L{x1},{y1} L{x0},{y1} A{ex},{ry} 0 0 1 {x0},{y0} Z"
        out.append(_line(f"M{x0 - 30},{y0 + 50} C{x0 - 60},{y0 + 80} "
                         f"{x0 - 60},{y1 - 80} {x0 - 30},{y1 - 50}",
                         8.0, "", _shade(fill.base, 0.4)))  # fmt: skip
        out += _face(body, paint, 3.0)
        out += [_line(f"M{x},{y0 + 14} L{x},{y1 - 14}", 1.0, "", _shade(fill.base, 0.25))
                for x in range(int(x0) + 6, int(x1) - 4, 9)]  # fmt: skip
        cap = _ellipse_d(x1, (y0 + y1) / 2, ex, ry)
        out += _face(cap, _shade(fill.base, 0.15), 3.0)
        out += [_ell(x1, (y0 + y1) / 2, ex * 0.6, ry * 0.6, MESH, LW_DETAIL),
                _ell(x1, (y0 + y1) / 2, ex * 0.25, ry * 0.25, _tint(fill.base, 0.4),
                     LW_DETAIL)]  # fmt: skip
        out += [
            _rect(150 + i * 36, y0 - 8, 26, 12, _shade(fill.base, 0.45), 4, LW_DETAIL)
            for i in range(3)
        ]
        out.append(_highlight(f"M{x0 + 10},{y0 + 14} L{x1 - 20},{y0 + 14}", 6, 0.5))
        return _label(out, label)
    x0, y0, w, h = 72.0, 54.0, 256.0, 300.0
    out.append(_path(f"M140,{y0 + 4} L140,30 L260,30 L260,{y0 + 4} "
                     f"L240,{y0 + 4} L240,48 L160,48 L160,{y0 + 4} Z",
                     _shade(fill.base, 0.4), LW_DETAIL))  # fmt: skip
    out += _face(_rr(x0, y0, w, h, 26), paint, 3.0)
    for cy, r in ((150, 70), (282, 54)):
        out += _face(_ellipse_d(200, cy, r + 10, r + 10), MESH)
        out += [_ell(200, cy, r, r, _shade(fill.base, 0.5), LW_DETAIL),
                _ell(200, cy, r * 0.35, r * 0.35, _tint(fill.base, 0.3), LW_DETAIL)]  # fmt: skip
    out += [
        _ell(96 + i * 16, 230, 4, 4, LIGHT if i == 0 else _tint(fill.base, 0.5), 1.0)
        for i in range(3)
    ]
    out.append(_highlight(f"M{x0 + 12},{y0 + 40} L{x0 + 12},{y0 + h - 40}", 6, 0.5))
    return _label(out, label)


def _box(
    x: float, y: float, w: float, h: float, dx: float, dy: float, paint: str, fill: Fill
) -> list[str]:
    """A box seen from a little above and to its left: its front, its top (``dy`` deep) and its
    right side (``dx`` deep), each toned, the top lit and the side in shade."""
    front = _rr(x, y, w, h, 6)
    top = _poly((x, y), (x + dx, y - dy), (x + w + dx, y - dy), (x + w, y))
    side = _poly((x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h))
    return [
        *_face(top, _tint(fill.base, 0.2)),
        *_face(side, _shade(fill.base, 0.25)),
        *_face(front, paint, 3.0),
    ]


def soundbar(paint: str, fill: Fill, label: str | None, channels: str = "2.1") -> list[str]:
    """A soundbar seen from a little above: the bar with a driver per front channel; for a
    ``.1`` a subwoofer box behind it, and for ``5.1`` two rear satellites."""
    fronts = int(channels.split(".")[0])
    out = [_shadow(200, 352, 172)]
    if channels.endswith(".1"):
        if fronts >= 5:
            for x in (40, 112):
                out += _box(x, 120, 56, 150, 14, 12, paint, fill)
                out += [
                    _ell(x + 28, 160, 16, 16, MESH, LW_DETAIL),
                    _ell(x + 28, 214, 20, 20, MESH, LW_DETAIL),
                ]
        out += _box(192, 64, 148, 270, 26, 22, paint, fill)
        out += [
            _ell(266, 180, 56, 56, MESH, LW_DETAIL),
            _ell(266, 180, 20, 20, _shade(fill.base, 0.4), LW_DETAIL),
        ]
        x0, y0, w, h, dy = 32.0, 270.0, 312.0, 66.0, 22.0
    else:
        x0, y0, w, h, dy = 30.0, 236.0, 318.0, 72.0, 48.0
    out += _box(x0, y0, w, h, 22, dy, paint, fill)
    out += _face(_rr(x0 + 12, y0 + 12, w - 24, h - 24, 10), MESH)
    step = (w - 80) / max(fronts - 1, 1)
    out += [
        _ell(x0 + 40 + i * step, y0 + h / 2, 12, 12, _tint(MESH, 0.25), LW_DETAIL)
        for i in range(fronts)
    ]
    out += [
        _ell(x0 + w / 2 + dx, y0 - dy / 2, 5, 3, _shade(fill.base, 0.4), 1.0) for dx in (-16, 0, 16)
    ]
    out.append(_highlight(f"M{x0 + 16},{y0 + 6} L{x0 + w - 16},{y0 + 6}", 4, 0.5))
    return _label(out, label)


SHAPES = {"headphones": headphones, "portable_speaker": portable_speaker, "soundbar": soundbar}
register(SHAPES)
