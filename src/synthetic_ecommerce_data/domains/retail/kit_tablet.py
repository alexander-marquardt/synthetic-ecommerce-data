"""A tablet drawn as the real product: a lit body, glass over a live screen (gen#1549, slice 3).

``kit_electronics.tablet`` draws its three forms from here. A ``standard`` and a ``pro`` stand
upright before the back of the same model, as a shop shows one, so the record's color is seen on
the whole back and round the glass; a ``kids`` one sits in its thick foam case. Every one has its
front camera on the long edge, power and volume buttons, a reflection across the glass and a
ground shadow. The screens are pictures only: no words, and no maker's interface.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail import appliance_finish as finish
from synthetic_ecommerce_data.domains.retail.kit import (
    LW,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _rect, _shadow
from synthetic_ecommerce_data.domains.retail.kit_audio import _rr

#: The black border of the glass, and a lens.
BEZEL = "#15171b"
LENS = "#0b0f14"
#: The foot of the tablet, where it meets the ground.
FLOOR = 352.0
#: Draws what a screen shows in its (x, y, width, height).
Picture = Callable[[float, float, float, float], list[str]]

#: The light only a tablet has: the sky of its screen, the slant of light on its metal back and
#: the reflection across its glass.
_LIGHT = (
    "<defs>"
    '<linearGradient id="tab-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f6f9f"/><stop offset=".6" stop-color="#8fc3cf"/><stop offset="1" stop-color="#f6cf9a"/></linearGradient>'
    '<linearGradient id="tab-play" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#58b9ea"/><stop offset="1" stop-color="#d3f1fb"/></linearGradient>'
    '<linearGradient id="tab-back" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".1"/><stop offset=".45" stop-color="#ffffff" stop-opacity=".34"/><stop offset=".62" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#000000" stop-opacity=".26"/></linearGradient>'
    '<linearGradient id="tab-glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".5"/><stop offset="1" stop-color="#ffffff" stop-opacity=".08"/></linearGradient>'
    '<linearGradient id="tab-foam" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".34"/><stop offset=".4" stop-color="#ffffff" stop-opacity="0"/><stop offset=".65" stop-color="#000000" stop-opacity="0"/><stop offset="1" stop-color="#000000" stop-opacity=".22"/></linearGradient>'
    "</defs>"
)  # fmt: skip


def _plain(d: str, fill: str, extra: str = "") -> str:
    """A part of a screen's picture: a fill with no outline."""
    return _path(d, fill, 0, extra, "none")


def _dot(cx: float, cy: float, r: float, fill: str, extra: str = "") -> str:
    return f'<circle{extra} cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"/>'


def _bar(x: float, y: float, w: float, h: float, fill: str, rx: float = 0, extra: str = "") -> str:
    """A rectangle with no outline: a card, a line of a title, a slider."""
    return f'<rect{extra} x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" fill="{fill}"/>'


def _lens(cx: float, cy: float, r: float, extra: str = "") -> list[str]:
    """A camera lens: black glass in a dark ring, with a glint."""
    return [
        _dot(cx, cy, r, "#3a3f47", extra),
        _dot(cx, cy, r * 0.72, LENS),
        _dot(cx, cy, r * 0.36, "#27456b"),
        _dot(cx - r * 0.28, cy - r * 0.3, r * 0.18, "#ffffff"),
    ]


def _status(x: float, y: float, w: float, ink: str) -> list[str]:
    """The marks at the top of a screen: the signal at its left, the battery at its right."""
    out = [_bar(x + 10 + 5 * i, y + 15 - 2.5 * i, 3, 3 + 2.5 * i, ink, 0.8) for i in range(3)]
    out.append(
        f'<rect x="{x + w - 27:.1f}" y="{y + 9:.1f}" width="15" height="8.5" rx="2" fill="none" stroke="{ink}" stroke-width="1.3"/>'
    )
    return [*out, _bar(x + w - 25, y + 11, 8, 4.5, ink, 1), _bar(x + w - 11, y + 11.5, 1.8, 3.5, ink)]


def _music(x: float, y: float, w: float, h: float) -> list[str]:
    """A lake at dusk behind a music player's card."""
    def at(px: float, py: float) -> str:
        return f"{x + w * px:.1f},{y + h * py:.1f}"

    out = [_bar(x, y, w, h, "url(#tab-sky)"), _dot(x + w * 0.83, y + h * 0.24, 15, "#fff1cf")]
    ranges = (
        ("#4f6d88", f"M{at(0, 0.45)} L{at(0.2, 0.3)} L{at(0.36, 0.42)} L{at(0.56, 0.24)} L{at(0.8, 0.44)} L{at(1, 0.38)} L{at(1, 0.6)} L{at(0, 0.6)} Z"),
        ("#375468", f"M{at(0, 0.5)} L{at(0.14, 0.44)} L{at(0.4, 0.53)} L{at(0.72, 0.41)} L{at(1, 0.52)} L{at(1, 0.6)} L{at(0, 0.6)} Z"),
        ("#5f9db0", f"M{at(0, 0.58)} L{at(1, 0.58)} L{at(1, 1)} L{at(0, 1)} Z"),
        ("#23483f", f"M{at(0, 0.56)} C{at(0.2, 0.55)} {at(0.34, 0.6)} {at(0.52, 0.66)} C{at(0.3, 0.7)} {at(0.2, 0.84)} {at(0, 0.88)} Z"),
    )
    out += [_plain(d, color) for color, d in ranges]
    out.append(_plain(f"M{at(0.56, 0.24)} L{at(0.471, 0.32)} L{at(0.52, 0.305)} L{at(0.56, 0.335)} L{at(0.6, 0.305)} L{at(0.656, 0.32)} Z", "#f3f7f8"))
    out.append(_line(" ".join(f"M{at(0.8 - s, v)} L{at(0.8 + s, v)}" for s, v in ((0.13, 0.61), (0.09, 0.64), (0.11, 0.67))), 2, ' stroke-opacity=".6"', "#fff1cf"))
    # the player: its cover, the lines of a title, the slider and the three keys
    cx, cy, cw, ch = x + 10, y + h * 0.71, w - 20, h * 0.25
    out += [_bar(cx, cy, cw, ch, "#f7f5ef", 10), _bar(cx + 9, cy + 9, 34, 34, "#d9573f", 5), _dot(cx + 26, cy + 26, 10, "#f5c84c")]
    out += [_bar(cx + 52, cy + 14, cw * 0.46, 6, "#30343b", 3), _bar(cx + 52, cy + 27, cw * 0.3, 5, "#9ba1a8", 2.5)]
    out += [_bar(cx + 9, cy + ch - 9, cw - 18, 3, "#cfd2d3", 1.5), _bar(cx + 9, cy + ch - 9, cw * 0.42, 3, "#d9573f", 1.5)]
    kx, ky = cx + cw - 20, cy + 26
    out.append(_plain(f"M{kx - 6:.1f},{ky - 9:.1f} L{kx + 9:.1f},{ky:.1f} L{kx - 6:.1f},{ky + 9:.1f} Z", "#30343b"))
    return [*out, *_status(x, y, w, "#ffffff")]


def _studio(x: float, y: float, w: float, h: float) -> list[str]:
    """A painting under way on a pale canvas: a tool rail, its swatches and a boat at sea."""
    out = [_bar(x, y, w, h, "#f4efe4"), _bar(x, y, w, 25, "#2a2e36"), _bar(x, y + 25, 30, h - 25, "#383d47")]
    swatches = ("#e4573d", "#f2b83a", "#3f9c7a", "#3b78b8", "#8d5aa8")
    out += [_dot(x + 15, y + 46 + 22 * i, 7.5, c) for i, c in enumerate(swatches)]
    out += [_bar(x + 13, y + 160, 4, 76, "#6a707c", 2), _dot(x + 15, y + 192, 6.5, "#f4efe4")]
    left, right, mid = x + 42, x + w - 12, x + 30 + (w - 30) / 2
    sky, sea, foot = y + 40, y + h * 0.58, y + h - 15
    out += [_bar(left, sky, right - left, sea - sky, "#f8cf9c", 2), _dot(mid + 34, sky + 42, 19, "#ee7c4e")]
    for i, (color, drop) in enumerate((("#4f9fb5", 0), ("#34789b", 30), ("#235a80", 60))):
        top, step = sea + drop, (right - left) / 4
        waves = " ".join(f"q{step / 2:.1f},{(-9 if (i + k) % 2 else 9)} {step:.1f},0" for k in range(4))
        out.append(_plain(f"M{left:.1f},{top:.1f} {waves} L{right:.1f},{foot:.1f} L{left:.1f},{foot:.1f} Z", color))
    boat = sea + 15
    out += [
        _plain(f"M{mid - 3:.1f},{boat - 88:.1f} L{mid - 3:.1f},{boat - 11:.1f} L{mid - 46:.1f},{boat - 11:.1f} Z", "#ffffff"),
        _plain(f"M{mid + 3:.1f},{boat - 74:.1f} L{mid + 3:.1f},{boat - 11:.1f} L{mid + 33:.1f},{boat - 11:.1f} Z", "#d9573f"),
        _plain(f"M{mid - 48:.1f},{boat - 6:.1f} L{mid + 42:.1f},{boat - 6:.1f} L{mid + 27:.1f},{boat + 12:.1f} L{mid - 33:.1f},{boat + 12:.1f} Z", "#6b3f2a"),
    ]
    return [*out, *_status(x, y, w, "#ffffff")]


def _game(x: float, y: float, w: float, h: float) -> list[str]:
    """A child's game: a balloon over green hills, a house and three stars to collect."""
    foot = y + h
    out = [_bar(x, y, w, h, "url(#tab-play)"), _dot(x + w - 34, y + 42, 19, "#ffd84a")]
    out += [_dot(x + 30 + dx, y + 66 - dy, r, "#ffffff") for dx, dy, r in ((0, 0, 11), (15, 6, 14), (31, 0, 11))]
    out.append(_plain(f"M{x:.1f},{foot - 62:.1f} q{w * 0.3:.1f},-46 {w * 0.6:.1f},0 T{x + w:.1f},{foot - 66:.1f} L{x + w:.1f},{foot:.1f} L{x:.1f},{foot:.1f} Z", "#7cc557"))
    out.append(_plain(f"M{x:.1f},{foot - 26:.1f} q{w * 0.5:.1f},-38 {w:.1f},0 L{x + w:.1f},{foot:.1f} L{x:.1f},{foot:.1f} Z", "#4da23f"))
    hx, hy = x + w - 66, foot - 74
    out += [_bar(hx, hy, 42, 36, "#fff3dc"), _plain(f"M{hx - 7:.1f},{hy:.1f} l28,-25 l28,25 Z", "#e2533f"), _bar(hx + 15, hy + 14, 12, 22, "#8a5a36", 2)]
    bx, by = x + w * 0.4, y + h * 0.42
    out += [_dot(bx, by, 34, "#e2533f"), _plain(f"M{bx:.1f},{by - 34:.1f} q-26,34 0,68 q26,-34 0,-68 Z", "#ffd84a"), _dot(bx - 13, by - 14, 6, "#ffffff", ' fill-opacity=".6"')]
    out.append(_line(f"M{bx - 15:.1f},{by + 30:.1f} L{bx - 8:.1f},{by + 50:.1f} M{bx + 15:.1f},{by + 30:.1f} L{bx + 8:.1f},{by + 50:.1f}", 1.6, "", "#8a5a36"))
    out.append(_bar(bx - 10, by + 49, 20, 14, "#a86f3f", 3))
    star = "l3.2,6.6 l7.2,1 l-5.2,5.1 l1.2,7.2 l-6.4,-3.4 l-6.4,3.4 l1.2,-7.2 l-5.2,-5.1 l7.2,-1 Z"
    return [*out, *(_plain(f"M{x + 22 + 27 * i:.1f},{y + 12:.1f} {star}", "#ffd84a") for i in range(3))]


def _screen(x: float, y: float, w: float, h: float, border: float, rx: float, picture: Picture) -> list[str]:
    """The glass: a black border, the lit ``picture`` in it, the front camera on the long edge and
    the room's light in two slanted bands over all of it."""
    out = [_rect(x, y, w, h, BEZEL, rx, LW_DETAIL, ' class="glass"')]
    sx, sy, sw, sh = x + border, y + border, w - 2 * border, h - 2 * border
    out += ['<g class="screen">', *picture(sx, sy, sw, sh), "</g>"]
    out += _lens(x + w - border / 2, y + h / 2, min(4.4, border * 0.38), ' class="camera"')
    near = f"M{x + 5:.1f},{y + rx:.1f} Q{x + 5:.1f},{y + 5:.1f} {x + rx:.1f},{y + 5:.1f} L{x + w * 0.56:.1f},{y + 5:.1f} L{x + 5:.1f},{y + h * 0.56:.1f} Z"
    far = f"M{x + w * 0.64:.1f},{y + 5:.1f} L{x + w * 0.76:.1f},{y + 5:.1f} L{x + 5:.1f},{y + h * 0.76:.1f} L{x + 5:.1f},{y + h * 0.64:.1f} Z"
    return [*out, *(_plain(d, "url(#tab-glass)", ' class="reflection"') for d in (near, far))]


def _button(x: float, y: float, w: float, h: float, fill: Fill) -> str:
    return _rect(x, y, w, h, _shade(fill.base, 0.3), 2, 1, ' class="button"')


def _back(x: float, y: float, w: float, h: float, rx: float, paint: str, fill: Fill, lenses: int) -> list[str]:
    """The back of the body, in the record's fill: its slant of light, its lit edge, the volume
    buttons on its side and the raised camera at its corner."""
    out = [_button(x + w - 2, y + at, 6, 26, fill) for at in (58, 90)]
    out.append(_rect(x, y, w, h, paint, rx, LW, ' class="back"'))
    out.append(finish.light(x, y, w, h, "tab-back", rx))
    out.append(_highlight(f"M{x + rx:.1f},{y + 4:.1f} L{x + w - rx:.1f},{y + 4:.1f}", 2.2, 0.7))
    out.append(_line(f"M{x + w - 4:.1f},{y + rx:.1f} L{x + w - 4:.1f},{y + h - rx:.1f}", 2.4, ' stroke-opacity=".22"', "#000000"))
    # the camera stands proud of the back: its shade, its plate, the lenses and a lamp
    bw, bh = 34.0, 40.0 + 28 * (lenses - 1)
    bx, by = x + w - bw - 13, y + 15
    out.append(finish.shade(bx + 3, by + 4, bw, bh, 0.25, 14))
    out.append(_rect(bx, by, bw, bh, _tint(fill.base, 0.14), 14, LW_DETAIL))
    for i in range(lenses):
        out += _lens(bx + bw / 2, by + 16 + 28 * i, 10.5, ' class="back-lens"')
    return [*out, _dot(bx + bw / 2, by + bh - 7.5, 3.2, "#fff3cf")]


def slab(paint: str, fill: Fill, pro: bool) -> list[str]:
    """A tablet before the back of the same model. A ``pro`` has a thinner border round a larger
    screen, and a second lens."""
    w, h, rx = 228.0, 298.0, 20.0
    x, y = 42.0, FLOOR - h
    bx, by = 132.0, 36.0
    out = [finish.LIGHT, _LIGHT, _shadow(202, FLOOR + 3, 170)]
    out += _back(bx, by, w, h, rx, paint, fill, 2 if pro else 1)
    # the front one's shade on the back, softer as it goes out
    out += [finish.shade(bx + 6, y + 8, x + w + reach - bx - 6, by + h - y - 12, 0.13, 10) for reach in (16, 10, 5)]
    out.append(_button(x + 34, y - 4, 32, 7, fill))
    out.append(_rect(x, y, w, h, paint, rx, LW, ' class="body"'))
    out += [finish.light(x, y, w, h, name, rx) for name in ("la-sheen", "la-fall")]
    edge = 7.0
    out.append(_highlight(f"M{x + 3.5:.1f},{y + h - rx:.1f} L{x + 3.5:.1f},{y + rx:.1f} Q{x + 3.5:.1f},{y + 3.5:.1f} {x + rx:.1f},{y + 3.5:.1f} L{x + w - rx:.1f},{y + 3.5:.1f}", 2, 0.8))
    picture, border = (_studio, 9.0) if pro else (_music, 15.0)
    return [*out, *_screen(x + edge, y + edge, w - 2 * edge, h - 2 * edge, border, rx - 5, picture)]


def foam(paint: str, fill: Fill) -> list[str]:
    """A child's tablet in its foam case: a carrying handle, fat corners and a ridged rim."""
    x, y, w, h = 79.0, 62.0, 242.0, FLOOR - 62
    out = [finish.LIGHT, _LIGHT, _shadow(200, FLOOR + 3, 140)]
    # the handle: one band of foam, open under its grip
    grip = "M124,80 L132,46 Q136,30 152,30 L248,30 Q264,30 268,46 L276,80 L250,80 L246,58 Q245,52 239,52 L161,52 Q155,52 154,58 L150,80 Z"
    out += [_path(grip, paint, LW, ' class="handle"'), _plain(grip, "url(#tab-foam)"), _highlight("M141,46 Q144,37 154,37 L244,37", 4, 0.6)]
    out += [_button(x + w - 3, y + at, 8, 26, fill) for at in (64, 98)]
    for cx, cy in ((x, y), (x + w - 62, y), (x, y + h - 62), (x + w - 62, y + h - 62)):
        out.append(_rect(cx + (-7 if cx == x else 7), cy, 62, 62, _shade(fill.base, 0.12), 24, LW, ' class="corner"'))
    body = _rr(x, y, w, h, 32)
    out += [_path(body, paint, LW, ' class="body"'), _plain(body, "url(#tab-foam)")]
    out.append(_highlight(f"M{x + 7:.1f},{y + 60:.1f} L{x + 7:.1f},{y + 34:.1f} Q{x + 8:.1f},{y + 8:.1f} {x + 34:.1f},{y + 7:.1f} L{x + w - 44:.1f},{y + 7:.1f}", 4.5, 0.65))
    ridges = [f"M{x + 9:.1f},{y + 92 + 11 * i:.1f} l9,0 M{x + w - 18:.1f},{y + 92 + 11 * i:.1f} l9,0" for i in range(10)]
    out.append(_line(" ".join(ridges), 3, "", _shade(fill.base, 0.3)))
    # the tablet sits down in the foam, in the shade of its lip
    inset = 24.0
    out.append(_rect(x + inset - 5, y + inset - 5, w - 2 * inset + 10, h - 2 * inset + 10, _shade(fill.base, 0.38), 17, LW_DETAIL))
    return [*out, *_screen(x + inset, y + inset, w - 2 * inset, h - 2 * inset, 13.0, 13.0, _game)]


def draw(paint: str, fill: Fill, form: str) -> list[str]:
    """A tablet of ``form``: ``kids`` in its foam case, else ``standard`` or ``pro``."""
    if form == "kids":
        return foam(paint, fill)
    return slab(paint, fill, form == "pro")
