"""Drawings of the craft kits, remote-control vehicles and learning toys of gen#960 (slice 3).
Each is its own shape, registers itself with the kit, and prints the style's theme on a name
panel, as its title shows it, so two derived styles of one kind never share a results tile.

==============  =========================================  ===========================
shape           what it draws                              params
==============  =========================================  ===========================
craft_tub       a craft kit's open box: beads, mosaic      kind (bead, mosaic, gem
                tiles, gems or pom-poms in its trays       art, pom-pom), theme
rc_vehicle      a remote-control car, truck, boat or       kind (car, truck, boat,
                helicopter in the body's color, with its   helicopter), theme
                handset and aerial beside it
learning_toy    an activity cube, a shape sorter, a        kind (activity cube, shape
                learning tablet or a counting abacus in    sorter, learning tablet,
                the toy's color                            counting abacus), theme
==============  =========================================  ===========================

A kind may be the toy type's own words ("bead kit", "remote-control car"); the words the type
adds are dropped. No drawing prints a number: a style's sizes share one image.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import Fill, _panel, _path, _shade, _tint, register
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect
from synthetic_ecommerce_data.domains.retail.kit_toy_parts import _shadow, _star

DARK, STEEL, GLASS, WATER = "#2f2f35", "#cfd5da", "#e4eef4", "#9cc9e6"
#: The bright colors of the beads, tiles and pom-poms, whatever the kit's color.
MIX = ("#c8312e", "#3f6fb5", "#5f9a4a", "#f2c94c", "#e07a1f", "#f2a1b8")


def _kind(value: str, prefix: str = "", suffix: str = "") -> str:
    return value.lower().removeprefix(prefix).removesuffix(suffix).strip()


def craft_tub(
    paint: str, fill: Fill, label: str | None, kind: str = "bead kit", theme: str = ""
) -> list[str]:
    """A craft kit's open box: the theme on the lid, four trays of the kind's pieces below."""
    kind = _kind(kind, suffix=" kit")
    out = [_shadow(200, 362, 150), _rect(60, 36, 280, 120, _tint(fill.base, 0.45), 12)]
    out += _panel(80, 66, 240, 50, theme.title() or None, 26)
    out.append(_rect(60, 170, 280, 180, _tint(fill.base, 0.75), 12))
    for i in range(4):
        x, y = 76 + (i % 2) * 130, 186 + (i // 2) * 80
        out.append(_rect(x, y, 118, 68, "#ffffff", 8))
        for j in range(3):
            color = MIX[(i + j) % len(MIX)]
            cx, cy = x + 22 + j * 37, y + 34
            if kind == "mosaic":
                out.append(_rect(cx - 13, cy - 13, 26, 26, color, 3))
            elif kind == "gem art":
                out.append(
                    _path(
                        f"M{cx},{cy - 16} L{cx + 14},{cy} L{cx},{cy + 16} L{cx - 14},{cy} Z", color
                    )
                )
            elif kind == "pom-pom":
                out.append(_ell(cx, cy, 15, 15, color))
            else:
                out += [_ell(cx, cy, 11, 11, color), _ell(cx, cy, 3, 3, "#ffffff", 1)]
    return _label(out, label)


def _wheel(cx: float, cy: float, r: float) -> list[str]:
    """A tyre with its steel hub, lit by a gloss arc on its upper left (gen#1209)."""
    gloss = (
        f"M{cx - r * 0.78:.1f},{cy - r * 0.1:.1f} A{r * 0.8:.1f},{r * 0.8:.1f} 0 0 1 "
        f"{cx - r * 0.1:.1f},{cy - r * 0.78:.1f}"
    )
    return [
        _ell(cx, cy, r, r, DARK),
        _path(gloss, "none", max(3.0, r * 0.1), ' stroke-opacity=".5"', stroke="#ffffff"),
        _ell(cx, cy, r * 0.42, r * 0.42, STEEL, 2),
        _ell(cx, cy, r * 0.14, r * 0.14, DARK, 1.2),
    ]


def _handset(fill: Fill) -> list[str]:
    """The remote control: a handset with two sticks and its aerial, at the top right."""
    body = _shade(fill.base, 0.35)
    return [
        _rect(350, 8, 6, 40, DARK, 2, 1.6),
        _rect(286, 40, 82, 88, body, 14),
        _lit("M294,48 L360,48 L360,62 L294,62 Z", 0.3),
        _dim("M290,108 L364,108 L364,124 L290,124 Z", 0.25),
        _ell(306, 82, 12, 12, STEEL, 2),
        _ell(348, 82, 12, 12, STEEL, 2),
        _ell(306, 82, 4, 4, DARK, 1),
        _ell(348, 82, 4, 4, DARK, 1),
    ]


def rc_vehicle(
    paint: str, fill: Fill, label: str | None, kind: str = "car", theme: str = ""
) -> list[str]:
    """A remote-control vehicle of the kind in ``paint``, seen from its side across the product
    area, lit on its upper left and shaded below, with the theme on a panel and the handset and
    its aerial at the top right (gen#1209: it was small under a wide panel, unshaded)."""
    kind = _kind(kind, prefix="remote-control ")
    dark = _shade(fill.base, 0.35)
    out = [_shadow(200, 352, 172)]
    out += _panel(34, 36, 240, 46, theme.title() or None, 26)
    out += _handset(fill)
    if kind == "truck":
        out += [
            _rect(58, 236, 284, 34, DARK, 6),
            _path("M34,256 L38,196 L170,188 L190,136 L278,136 L298,188 L366,196 L366,256 Z", paint),
            _rect(198, 146, 76, 38, GLASS, 6),
            _lit("M40,206 L176,198 L176,212 L40,220 Z", 0.35),
            _lit("M194,142 L276,142 L278,150 L192,150 Z", 0.35),
            _dim("M36,236 L366,236 L366,256 L34,256 Z", 0.2),
            _rect(334, 204, 28, 14, "#f2c94c", 4, 1.6),
        ]
        out += _wheel(100, 288, 62) + _wheel(300, 288, 62)
    elif kind == "boat":
        out += [
            _path("M232,150 L232,96 L270,118 L232,126", _tint(fill.base, 0.5), 2),
            _rect(104, 150, 176, 82, _tint(fill.base, 0.55), 14),
            _rect(122, 164, 60, 34, GLASS, 6),
            _rect(198, 164, 64, 34, GLASS, 6),
            _lit("M112,156 L272,156 L272,166 L112,166 Z", 0.35),
            _path("M28,226 L372,226 L336,318 Q330,332 312,332 L84,332 Q64,332 58,318 Z", paint),
            _path("M36,246 L364,246 L358,264 L42,264 Z", "#ffffff", 1.6),
            _lit("M34,232 L366,232 L364,240 L36,240 Z", 0.35),
            _dim("M50,296 L346,296 L336,318 Q330,332 312,332 L84,332 Q64,332 58,318 Z", 0.22),
            _path("M24,346 Q70,334 116,346 T208,346 T300,346 T376,346", "none", 5, stroke=WATER),
        ]
    elif kind == "helicopter":
        out += [
            _rect(30, 132, 296, 12, DARK, 4),
            _rect(166, 142, 16, 24, DARK, 3),
            _rect(70, 330, 210, 12, DARK, 5),
            _rect(110, 298, 10, 34, DARK, 2),
            _rect(230, 298, 10, 34, DARK, 2),
            _rect(266, 212, 96, 28, paint, 10),
            _path("M332,214 L350,160 L370,160 L366,240 L340,240 Z", paint),
            _ell(176, 236, 130, 76, paint),
            _ell(110, 222, 54, 46, GLASS),
            _lit("M62,214 Q76,170 170,162 Q110,186 88,236 Z", 0.4),
            _dim("M62,270 Q176,330 292,270 Q280,300 176,312 Q86,306 62,270 Z", 0.2),
            _ell(360, 196, 6, 26, STEEL, 2),
        ]
    else:
        out += [
            _path(
                "M34,288 L38,240 Q46,214 92,206 L142,198 L174,156 L264,156 L302,198 L344,208 Q368,216 366,252 L362,288 Z",  # noqa: E501
                paint,
            ),
            _path("M184,166 L256,166 L286,198 L156,198 Z", GLASS),
            _rect(318, 170, 50, 12, dark, 3),
            _rect(332, 180, 10, 28, dark, 2),
            _lit("M44,238 Q52,220 94,214 L150,206 L150,218 L96,226 Q62,232 50,246 Z", 0.4),
            _dim("M36,262 L364,262 L362,288 L34,288 Z", 0.2),
            _rect(348, 226, 18, 12, "#f2c94c", 4, 1.6),
        ]
        out += _wheel(100, 298, 54) + _wheel(300, 298, 54)
    return _label(out, label)


def learning_toy(
    paint: str, fill: Fill, label: str | None, kind: str = "activity cube", theme: str = ""
) -> list[str]:
    """A learning toy of the kind in ``paint``: an activity cube with a bead maze on top, a
    shape sorter with its shapes, a tablet with letter keys, or an abacus of colored beads."""
    kind = _kind(kind)
    dark = _shade(fill.base, 0.35)
    out = [_shadow(200, 362, 150)]
    out += _panel(70, 30, 260, 46, theme.title() or None, 26)
    if kind == "shape sorter":
        out += [_rect(80, 160, 240, 170, paint, 14), _rect(80, 140, 240, 30, dark, 10)]
        out += [_ell(130, 220, 22, 22, DARK), _rect(178, 198, 44, 44, DARK, 2)]
        out += [_path("M270,196 L294,242 L246,242 Z", DARK), _star(200, 290, 20, MIX[3])]
    elif kind == "learning tablet":
        out += [_rect(70, 100, 260, 240, paint, 22), _rect(96, 122, 208, 110, GLASS, 8)]
        out += [_ell(120 + 40 * i, 280, 14, 14, MIX[i]) for i in range(5)]
        out.append(_star(200, 176, 26, MIX[3]))
    elif kind == "counting abacus":
        out += [_rect(70, 100, 16, 240, dark, 4), _rect(314, 100, 16, 240, dark, 4)]
        out.append(_rect(60, 330, 280, 20, paint, 6))
        for row in range(5):
            y = 130 + row * 42
            out.append(_rect(86, y - 2, 228, 4, STEEL, 2))
            out += [_ell(110 + 24 * b, y, 11, 14, MIX[row]) for b in range(4)]
    else:
        out += [_rect(100, 180, 200, 160, paint, 12), _rect(120, 200, 70, 60, GLASS, 6)]
        out += [_ell(250, 230, 26, 26, MIX[0]), _rect(214, 280, 66, 40, MIX[3], 6)]
        out.append(_path("M120,180 L120,120 Q200,90 280,120 L280,180", "none", 5, stroke=dark))
        out += [_ell(150 + 50 * i, 118 - (i % 2) * 14, 12, 12, MIX[i + 1]) for i in range(3)]
    return _label(out, label)


SHAPES = {"craft_tub": craft_tub, "rc_vehicle": rc_vehicle, "learning_toy": learning_toy}
register(SHAPES)
