"""The strap dress and the shirt dress, drawn close up and lit (#1189).

Both take their outline from :data:`dress_features.FRAMES`, so a pattern or a construction a title
names (:mod:`dress_features`) sits on the body wherever the body is drawn. A dress is laid flat with
its skirt spread, lit from the left and shaded to the right down to the hem (:mod:`garment_light`).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import dress_features
from synthetic_ecommerce_data.domains.retail.dress_features import Frame
from synthetic_ecommerce_data.domains.retail.garment_light import fold, ground, lit
from synthetic_ecommerce_data.domains.retail.kit import (
    DRESS_NECKS,
    INK,
    LW_DETAIL,
    Fill,
    _line,
    _path,
    _shade,
)
from synthetic_ecommerce_data.domains.retail.kit_garments import _dark, _inside_color, _mirror_path

#: The neckline of a wrap dress with sleeves: the V its two fronts cross in.
_WRAP_CUT = "M158,38 L200,84 L242,38"


def _pt(p: tuple[float, float]) -> str:
    return f"{p[0]:.1f},{p[1]:.1f}"


def _outline(f: Frame, top: str = "") -> str:
    """The closed outline of ``f``; ``top`` (left to right) replaces its own top edge."""
    (hx, hy), (sx, sy) = f.hem[1], f.side[1]
    top = top or f"M{_pt(f.top[0])} Q{_pt(f.top[1])} {_pt(f.top[2])}"
    return (f"{top} L{_pt(f.waist[2])} Q{_pt((400 - sx, sy))} {_pt(f.hem[2])} "
            f"Q{_pt((hx, hy))} {_pt(f.hem[0])} Q{_pt((sx, sy))} {_pt(f.waist[0])} Z")  # fmt: skip


def _light(f: Frame, top: list[tuple[float, float]]) -> list[str]:
    """The light on the whole body, the folds the skirt falls in and the stitched hem. ``top`` is
    where the light starts on the left edge, above the waist."""
    left = [*top, *(f.on_side(k / 16) for k in range(17))]
    folds = [fold(f"M{_pt(f.skirt(t, 0.06))} Q{_pt(f.skirt(t, 0.5))} {_pt(f.skirt(t + lean, 0.94))}")
             for t, lean in ((0.2, -0.05), (0.38, -0.02), (0.62, 0.02), (0.8, 0.05))]  # fmt: skip
    hem = [f.skirt(0.02 + 0.96 * k / 12, 0.95) for k in range(13)]
    stitch = _line("M" + " L".join(map(_pt, hem)), 1.4, ' stroke-dasharray="5 4"')
    return [*lit(left, [(400 - x, y) for x, y in left]), *folds, stitch]


def _sleeves(sleeve: str, paint: str) -> list[str]:
    """A sleeve and its mirror image, the right one in the shade."""
    right = _mirror_path(sleeve)
    return [_path(sleeve, paint), _dark(sleeve, 0.06), _path(right, paint), _dark(right, 0.18)]


def strap_dress(paint: str, fill: Fill, neckline: str | None, features: str) -> list[str]:
    """The dress of ``kit.dress``: on straps, or with cap sleeves where the neckline has them."""
    f = dress_features.FRAMES["dress"]
    straps, cut = DRESS_NECKS[neckline or "scoop"]
    if "wrap" in features.split():
        cut = "" if straps else _WRAP_CUT
    elif neckline is None:
        cut = ""
    under, over = dress_features.draw("dress", features, paint, fill)
    # The top edge of a strap dress dips, so its light starts under the lowest point of the dip.
    top = [f.bodice(0, 0.16 + 0.12 * k) for k in range(7)]
    neck: list[str] = []
    out = [ground(364, 160)]
    if straps:
        body = _outline(f)
        out += [_line(straps, 11), _line(straps, 6.5, stroke=fill.base), _path(body, paint), *under]
        if cut and "pinafore" not in features.split():
            # The back of the dress shows in the open neck, over any stitching of the front.
            opening = f"{cut.split(' M')[0]} Q{_pt(f.top[1])} {cut[1:].split()[0]} Z"
            neck = [_path(opening, _inside_color(fill), LW_DETAIL), _line(cut, 2.4)]
    else:
        shoulders = f"M118,50 L{cut[1:]} L282,50 L{_pt(f.top[2])}"
        body = _outline(f, shoulders).removesuffix("Z") + f"L{_pt(f.top[0])} Z"
        top = [(118, 50), *top]
        out += [*_sleeves("M124,46 L74,92 L92,128 L122,112 Z", paint), _path(body, paint), *under]
        if neckline == "collar":
            flap = "M160,34 L200,84 L178,104 L140,48 Z"
            for d in (flap, _mirror_path(flap)):
                out += [_path(d, paint, LW_DETAIL), _dark(d, 0.12)]
        elif neckline == "roll_neck":
            out.append(_line("M164,48 Q200,60 236,48", 2.0))
        else:
            out.append(_line(cut, 2.4))
    a, c, b = f.waist
    waist = _line(f"M{_pt(a)} Q{_pt(c)} {_pt(b)}", 2.2)
    return [*out, *_light(f, top), waist, *over, *neck, _line(body, 3.4)]


def shirt_dress(paint: str, fill: Fill, features: str) -> list[str]:
    """The dress of ``kit_garments.shirt_dress``; its placket and its belt are marked as the button
    front and the belt a title may name."""
    f = dress_features.FRAMES["shirt_dress"]
    body = _outline(f)
    collar = "M156,30 L200,96 L176,114 L132,50 Z"
    belt = "M121,158 L279,158 L286,186 L114,186 Z"
    under, over = dress_features.draw("shirt_dress", features, paint, fill)
    buttons = [
        f'<circle cx="200" cy="{y}" r="5" fill="#ffffff" stroke="{INK}" stroke-width="1.4"/>'
        for y in (116, 142, 210, 246, 282, 318)
    ]
    return [
        ground(364, 156),
        *_sleeves("M132,42 L78,80 L46,142 L98,166 L126,120 Z", paint),
        _path(body, paint),
        *under,
        *_light(f, [f.bodice(0, k / 8) for k in range(8)]),
        *over,
        *(_path(d, paint, LW_DETAIL) for d in (collar, _mirror_path(collar))),
        *(_dark(d, 0.12) for d in (collar, _mirror_path(collar))),
        f'<g data-feature="button_front">{_line("M200,96 L200,362")}{"".join(buttons)}</g>',
        f'<g data-feature="belted">{_path(belt, _shade(fill.base, 0.2), LW_DETAIL)}'
        f'<rect x="183" y="155" width="34" height="34" rx="4" fill="none" stroke="{INK}" '
        f'stroke-width="2.6"/></g>',
        _line(body, 3.4),
    ]
