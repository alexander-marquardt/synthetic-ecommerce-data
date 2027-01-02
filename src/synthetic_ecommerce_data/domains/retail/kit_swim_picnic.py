"""Swimming and picnic shapes for the retail drawing kit (gen#265, gen#217).

Drawn textured (gen#1202, slice 3) with the light and the helpers of :mod:`kit_sports`.

==============  ==========================================  =====================
shape           draws                                       params
==============  ==========================================  =====================
swim_cap        a lit dome, glossy silicone or panelled     material
                matte lycra
kickboard       a foam float, its side showing, plain or    grips
                with hand cut-outs
swim_armbands   a pair from the front, two or three         chambers
                welded chambers each
picnic_blanket  a checked blanket folded and strapped,      backing
                plain or a waterproof backing
==============  ==========================================  =====================
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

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
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import (
    FABRIC_DARK,
    LIGHT,
    PAPER2,
    POLE,
    _ell,
    _label,
    _oval,
    _rect,
)
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded


def _board(dx: float = 0, dy: float = 0) -> str:
    """A kickboard's face, its nose rounded, moved by (dx, dy)."""
    pts = ((60, 350), (60, 124), (60, 36), (148, 36), (252, 36), (340, 36), (340, 124), (340, 350), (340, 358), (330, 358), (70, 358), (60, 358), (60, 350))
    x = [f"{px + dx:g},{py + dy:g}" for px, py in pts]
    return f"M{x[0]} L{x[1]} Q{x[2]} {x[3]} L{x[4]} Q{x[5]} {x[6]} L{x[7]} Q{x[8]} {x[9]} L{x[10]} Q{x[11]} {x[12]} Z"


def swim_cap(paint: str, fill: Fill, label: str | None, material: str = "silicone") -> list[str]:
    """A swim cap, a dome over a rolled rim: ``silicone`` glossy with soft wrinkles at the rim,
    ``lycra`` matte with its stitched panel seams."""
    dark = _shade(fill.base, 0.35)
    out = [
        _light(LIGHT),
        _shadow(200, 352, 166),
        *_shaded("M40,300 Q200,338 360,300 L362,318 Q200,358 38,318 Z", dark, LIGHT),
        *_shaded("M40,300 Q34,50 200,44 Q366,50 360,300 Q200,338 40,300 Z", paint, LIGHT),
        _line("M40,300 Q200,338 360,300", 2.4, ' stroke-opacity=".5"', dark),
    ]
    if material.lower() == "lycra":
        out += [
            _line("M200,46 L200,326 M136,58 Q92,180 118,318 M264,58 Q308,180 282,318", 2.4, ' stroke-opacity=".7"', dark),
            _line("M206,52 L206,324 M142,62 Q100,180 125,318 M258,62 Q300,180 275,318", 1.4, ' stroke-dasharray="4 4" stroke-opacity=".6"', _tint(fill.base, 0.5)),
            _highlight("M74,230 Q70,120 150,72", 16, 0.18),
        ]
    else:
        out += [
            _line("M90,298 Q104,286 118,300 M168,306 Q182,294 196,308 M250,304 Q264,292 278,306", 2, ' stroke-opacity=".45"', dark),
            _highlight("M78,224 Q74,120 160,74", 12, 0.6),
            _highlight("M300,120 Q316,150 320,190", 6, 0.35),
        ]
    return _label(out, label)


def kickboard(paint: str, fill: Fill, label: str | None, grips: str = "none") -> list[str]:
    """A foam kickboard: a rounded nose, its thickness showing along one side, two contrasting
    stripes at the tail; ``cutouts`` adds a hand slot each side of the nose."""
    out = [
        _light(LIGHT),
        _shadow(206, 360, 160),
        _path(_board(12, -6), _shade(fill.base, 0.35)),
        *_shaded(_board(), paint, LIGHT),
        _path("M60,272 Q200,246 340,272 L340,294 Q200,268 60,294 Z", _tint(fill.base, 0.6), LW_DETAIL),
        _path("M60,306 Q200,280 340,306 L340,316 Q200,290 60,316 Z", _tint(fill.base, 0.6), LW_DETAIL),
        _highlight("M82,130 L82,330", 10, 0.45),
        _highlight("M120,52 Q148,46 200,46", 6, 0.5),
    ]
    if grips.lower() == "cutouts":
        # a slot each side of the nose, cut through: its far wall shows in shade
        for cx in (112, 288):
            out += [
                _ell(cx, 118, 17, 44, PAPER2, 2.4, ' class="hand-hole"'),
                _path(f"M{cx - 15},{108} Q{cx - 14},{78} {cx},{76} Q{cx + 14},{78} {cx + 15},{108} Q{cx},{92} {cx - 15},{108} Z", _shade(fill.base, 0.4), 0),
            ]
    return _label(out, label)


def swim_armbands(paint: str, fill: Fill, label: str | None, chambers: str = "two") -> list[str]:
    """A pair of inflatable armbands from the front, the arm hole showing the inner wall, each
    split by welded seams into ``two`` or ``three`` chambers, one valve to a chamber."""
    rx, ry, hx, hy = 92, 140, 30, 58
    cuts = 1 if chambers.lower() == "two" else 2
    out = [_light(LIGHT), _shadow(200, 350, 176)]
    for cx in (272, 128):  # the back one first
        cy = 204
        out += [*_shaded(_oval(cx, cy, rx, ry), paint, LIGHT), _ell(cx, cy, hx, hy, _shade(fill.base, 0.45))]
        seams = []
        for k in range(1, cuts + 1):
            y = cy - ry + 2 * ry * k / (cuts + 1)
            w = rx * (1 - ((y - cy) / ry) ** 2) ** 0.5
            h = hx * max(0.0, 1 - ((y - cy) / hy) ** 2) ** 0.5
            seams.append(f"M{cx - w:.1f},{y:.1f} L{cx - h:.1f},{y:.1f} M{cx + h:.1f},{y:.1f} L{cx + w:.1f},{y:.1f}")
            out.append(_ell(cx + 52, y - 2 * ry / (cuts + 1) / 2, 8, 8, _tint(fill.base, 0.5), 2))
        out += [_path(seam, "none", 4, ' class="chamber-seam" stroke-opacity=".7"', _shade(fill.base, 0.5)) for seam in seams]
        out.append(_ell(cx + 52, cy + ry - 2 * ry / (cuts + 1) / 2, 8, 8, _tint(fill.base, 0.5), 2))
        out.append(_highlight(f"M{cx - 70},{cy - 30} Q{cx - 64},{cy - 104} {cx - 22},{cy - 126}", 9, 0.5))
    return _label(out, label)


def picnic_blanket(paint: str, fill: Fill, label: str | None, backing: str = "plain") -> list[str]:
    """A picnic blanket as it is sold: folded into a block of rounded layers, checked, two straps
    round it and a carry handle on top; a ``waterproof`` one's glossy backing shows under each
    layer."""
    dark = _shade(fill.base, 0.3)
    under = "#8fb4c4" if backing.lower() == "waterproof" else _shade(fill.base, 0.15)
    check = _shade(fill.base, 0.6)
    out = [
        _light(LIGHT),
        _shadow(200, 352, 176),
        *_shaded("M40,104 L330,104 L366,68 L76,68 Z", _tint(fill.base, 0.12), LIGHT),
        *_shaded("M330,104 L366,68 L366,312 L330,348 Z", dark, LIGHT),
    ]
    # the folded layers seen at the front and at the side, each with its underside
    for i in range(5):
        y = 104 + i * 48.8
        out += [
            _path(f"M330,{y + 41:.1f} L366,{y + 5:.1f} L366,{y + 12:.1f} L330,{y + 48:.1f} Z", under, LW_DETAIL),
            *_shaded(f"M40,{y:.1f} L330,{y:.1f} Q342,{y + 24:.1f} 330,{y + 48:.1f} L40,{y + 48:.1f} Q28,{y + 24:.1f} 40,{y:.1f} Z", paint, LIGHT),
            _path(f"M40,{y + 41:.1f} L330,{y + 41:.1f} Q336,{y + 45:.1f} 330,{y + 48:.1f} L40,{y + 48:.1f} Q34,{y + 45:.1f} 40,{y + 41:.1f} Z", under, LW_DETAIL),
        ]
        if fill.pattern == "solid":
            out.append(_line(" ".join(f"M{x},{y + 2:.1f} L{x},{y + 40:.1f}" for x in range(70, 330, 52)), 18, ' stroke-opacity=".22"', check))
            out.append(_line(f"M44,{y + 20:.1f} L326,{y + 20:.1f}", 14, ' stroke-opacity=".18"', check))
    if fill.pattern == "solid":
        out.append(_line(" ".join(f"M{x},102 L{x + 34},70" for x in range(70, 330, 52)), 14, ' stroke-opacity=".18"', check))
    for x in (108, 262):
        out += [
            _path(f"M{x},104 L{x + 26},104 L{x + 26},348 L{x},348 Z", FABRIC_DARK, 2.4),
            _path(f"M{x},104 L{x + 26},104 L{x + 62},68 L{x + 36},68 Z", FABRIC_DARK, 2.4),
            _rect(x - 4, 196, 34, 26, POLE, 4, 2.4),
        ]
    out += [
        _line("M150,84 Q150,18 216,18 Q282,18 282,84", 16, stroke=INK),
        _line("M150,84 Q150,18 216,18 Q282,18 282,84", 11, stroke=FABRIC_DARK),
        _highlight("M54,116 L54,136 M54,166 L54,186 M54,214 L54,234 M54,264 L54,284", 8, 0.45),
        _highlight("M90,78 L300,78", 5, 0.45),
    ]
    if backing.lower() == "waterproof":
        out.append(_highlight("M150,350 L300,350", 3, 0.6))
    return _label(out, label)


SHAPES = {
    "swim_cap": swim_cap, "kickboard": kickboard, "swim_armbands": swim_armbands,
    "picnic_blanket": picnic_blanket,
}  # fmt: skip
register(SHAPES)
