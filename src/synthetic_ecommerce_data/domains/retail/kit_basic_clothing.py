"""Basic clothing for the retail drawing kit (gen#1450): seven garments laid flat, seen from the front.

==============  ==============================================  =============================
shape           draws                                           params
==============  ==============================================  =============================
kids_underwear  a pair of kids' pants, cut by ``style``:        style (:data:`UNDERWEAR`)
                briefs, hipsters or boxer briefs
snow_trousers   padded snow trousers held up by ``style``:      style (:data:`SNOW`)
                an elastic waist, a bib or suspenders
romper          a one-piece top and shorts, by ``sleeve``       sleeve (:data:`SLEEVES`)
leotard         a high-cut leotard, by ``sleeve``               sleeve (:data:`SLEEVES`)
overalls        bib overalls, by ``length`` of the legs         length (:data:`LENGTHS`)
baby_trousers   baby trousers, by ``style`` of the hem: ribbed  style (:data:`BABY`)
                cuffs, a straight hem or feet
girls_skirt     a skirt on its waistband, by ``style``: tulle   style (:data:`SKIRTS`)
                layers, pleats or tiers
==============  ==============================================  =============================

Each param's values are the lower-cased attribute values of the spec rows. The garment takes the
record's color; buttons, buckles and clips keep their own. Every outline is drawn as its left
half and mirrored, so the garment is symmetric about the sheet's center line, and each one fills
half its picture or more (gen#1373). A shape prints no size and no label.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import details
from synthetic_ecommerce_data.domains.retail.garment_light import fold, ground
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    SIZE,
    Fill,
    _line,
    _path,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_garments import Pt, _dark

BRASS = "#d6b56a"
STEEL = "#b9bec6"

UNDERWEAR = ("briefs", "hipsters", "boxer briefs")
SNOW = ("elastic waist", "bib", "suspenders")
SLEEVES = ("sleeveless", "short sleeve", "long sleeve")
LENGTHS = ("full length", "cropped", "short")
BABY = ("cuffed", "straight", "footed")
SKIRTS = ("tutu", "pleated", "tiered")


def _pts(points: list[Pt]) -> str:
    return " L".join(f"{x:g},{y:g}" for x, y in points)


def _outline(left: list[Pt]) -> str:
    """The closed outline whose left half is ``left`` (from the center line round to it again)."""
    right = [(SIZE - x, y) for x, y in reversed(left)]
    return f"M{_pts(left + right)} Z"


def _shaded(left: list[Pt], paint: str) -> list[str]:
    """The garment in ``paint``, its left half lit and its right half in shade."""
    half = f"M{_pts(left)} Z"
    right = f"M{_pts([(SIZE - x, y) for x, y in left])} Z"
    return [
        _path(_outline(left), paint),
        f'<path d="{half}" fill="#ffffff" fill-opacity=".1" stroke="none"/>',
        _dark(right, 0.08),
        _line(_outline(left), LW),
    ]


def _rect(x0: float, y0: float, x1: float, y1: float) -> str:
    return f"M{x0:g},{y0:g} L{x1:g},{y0:g} L{x1:g},{y1:g} L{x0:g},{y1:g} Z"


def _band(paint: str, x0: float, y0: float, x1: float, y1: float, ribs: bool = False) -> list[str]:
    """A waistband or cuff: a strip a shade darker than the garment, stitched along its foot."""
    d = _rect(x0, y0, x1, y1)
    out = [_path(d, paint), _dark(d, 0.14), _line(f"M{x0 + 6:g},{y1 - 5:g} L{x1 - 6:g},{y1 - 5:g}", 1.2, ' stroke-dasharray="4 3"')]
    if ribs:
        out.append(_line(" ".join(f"M{x:g},{y0 + 4:g} L{x:g},{y1 - 8:g}" for x in range(int(x0) + 10, int(x1) - 4, 9)), 1.1, ' stroke-opacity=".5"'))
    return out


def _dot(x: float, y: float, r: float, fill: str) -> str:
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'


def _legs(top: float, crotch: float, hem: float, outer: float, inner: float, flare: float = 0) -> list[Pt]:
    """The left half of a pair of trousers: the waist at ``top``, the outer seam at ``outer`` (out
    by ``flare`` at the hem), the hem from it to ``inner``, and up the inner seam to the crotch."""
    return [(200, top), (outer + 6, top), (outer, top + 50), (outer - flare, hem), (inner, hem), (194, crotch), (200, crotch)]


# --------------------------------------------------------------------------
# Kids' underwear
# --------------------------------------------------------------------------

_PANTS: dict[str, tuple[float, list[Pt]]] = {
    # The waistband's foot, then the left half of the body below it.
    "briefs": (96, [(200, 96), (44, 96), (46, 190), (70, 252), (112, 308), (150, 344), (200, 352)]),
    "hipsters": (100, [(200, 100), (44, 100), (44, 250), (96, 296), (150, 336), (200, 344)]),
    "boxer briefs": (90, [(200, 90), (42, 90), (44, 352), (182, 352), (194, 296), (200, 296)]),
}


def kids_underwear(paint: str, fill: Fill, label: str | None, style: str = "briefs") -> list[str]:
    """A pair of kids' pants on its waistband: briefs with curved leg openings, hipsters cut
    straight across the leg, or boxer briefs with short legs and a fly."""
    foot, left = _PANTS[style]
    out = [ground(366, 150), *_shaded(left, paint), *_band(paint, 40, foot - 44, 360, foot, ribs=True)]
    if style == "boxer briefs":
        out.append(_line("M200,96 L200,250 M176,110 Q170,200 196,248", 1.6, ' stroke-opacity=".6"'))
        out += [_line("M48,336 L178,336 M222,336 L352,336", 1.2, ' stroke-dasharray="4 3"')]
    else:
        out.append(fold("M120,170 Q160,220 200,236 Q240,220 280,170"))
    return out


# --------------------------------------------------------------------------
# Snow trousers
# --------------------------------------------------------------------------

#: Where the trousers' waist sits: the top of the legs drawn under each way of holding them up.
_SNOW_TOP = {"elastic waist": 40, "bib": 150, "suspenders": 100}


def _gaiters(paint: str) -> list[str]:
    """The snow gaiter at each hem and a padded knee."""
    out = []
    for x0, x1 in ((48, 186), (214, 352)):
        out += _band(paint, x0, 324, x1, 356)
        out.append(_dark(_rect(x0 + 22, 236, x1 - 22, 280), 0.12))
    return out


def snow_trousers(paint: str, fill: Fill, label: str | None, style: str = "elastic waist") -> list[str]:
    """Padded snow trousers with gaiters and knee panels, held up by an elastic waist, a bib
    (salopettes) or a pair of suspenders."""
    top = _SNOW_TOP[style]
    crotch = top + (356 - top) * 0.48
    out = [ground(366, 160), *_shaded(_legs(top, crotch, 356, 50, 186, flare=2), paint)]
    out += [_line(" ".join(f"M60,{y:g} Q130,{y + 8:g} 194,{y:g} M206,{y:g} Q270,{y + 8:g} 340,{y:g}" for y in (top + 70, top + 130)), 1.2, ' stroke-opacity=".4"')]
    out += _gaiters(paint)
    if style == "elastic waist":
        out += _band(paint, 56, 40, 344, 84, ribs=True)
    elif style == "bib":
        bib = "M124,40 L276,40 L282,150 L118,150 Z"
        out += [_path(bib, paint), _dark(bib, 0.05), _path(_rect(160, 62, 240, 112), paint), _line("M160,74 L240,74", 1.2)]
        out += [_path("M118,150 L132,150 L84,40 L70,40 Z", paint), _path("M282,150 L268,150 L316,40 L330,40 Z", paint)]
        out += [_dot(130, 48, 6, STEEL), _dot(270, 48, 6, STEEL)]
    else:
        out += _band(paint, 54, 100, 346, 132)
        for x in (110, 290):
            out += [_path(_rect(x - 12, 32, x + 12, 104), paint), _dark(_rect(x - 12, 32, x + 12, 104), 0.12), _path(_rect(x - 10, 96, x + 10, 116), STEEL, LW_DETAIL)]
    out.append(_line(f"M200,{top + 4:g} L200,{crotch:g}", 1.6, ' stroke-opacity=".6"'))
    return out


# --------------------------------------------------------------------------
# Rompers and leotards
# --------------------------------------------------------------------------

#: The left sleeve, from the shoulder round to the armpit.
_SLEEVE: dict[str, list[Pt]] = {
    "sleeveless": [],
    "short sleeve": [(52, 104), (78, 138)],
    "long sleeve": [(44, 330), (80, 336)],
}


def _with_sleeve(body: list[Pt], shoulder: int, sleeve: str) -> list[Pt]:
    """``body`` with the sleeve added after its point at index ``shoulder``."""
    return body[: shoulder + 1] + _SLEEVE[sleeve] + body[shoulder + 1 :]


#: The romper's tie belt, the same for every sleeve: the strip round the waist, the bow's two tails
#: and the knot, a circle of radius 7.
_BELT = (102, 206, 298, 230)
_BELT_TIE = "M200,218 L168,262 L184,266 L200,226 L216,266 L232,262 Z"
_BELT_KNOT = "M193,218 a7,7 0 1,0 14,0 a7,7 0 1,0 -14,0 Z"


def romper(paint: str, fill: Fill, label: str | None, sleeve: str = "short sleeve") -> list[str]:
    """A romper: a top and shorts in one piece, tied at the waist, with or without sleeves."""
    body: list[Pt] = [(200, 86), (156, 44), (104, 50), (100, 134), (104, 214), (64, 232), (50, 352), (184, 352), (196, 300), (200, 300)]
    out = [ground(366, 150), *_shaded(_with_sleeve(body, 2, sleeve), paint)]
    out += _band(paint, *_BELT)
    out += [_path(_BELT_TIE, paint), _dot(200, 218, 7, paint)]
    out += [_line("M200,230 L200,300", 1.6, ' stroke-opacity=".6"'), fold("M120,150 Q160,170 190,160")]
    return out


#: The leotard's scoop neck: the trim line drawn inside its neck edge, the same for every sleeve.
_NECK_TRIM = "M150,36 Q176,96 200,92 Q224,96 250,36"


def leotard(paint: str, fill: Fill, label: str | None, sleeve: str = "sleeveless") -> list[str]:
    """A high-cut leotard with a scoop neck, sleeveless or with short or long sleeves."""
    body: list[Pt] = [(200, 90), (150, 36), (92, 42), (80, 134), (80, 262), (124, 320), (166, 354), (200, 356)]
    out = [ground(366, 140), *_shaded(_with_sleeve(body, 2, sleeve), paint)]
    out += [_line(_NECK_TRIM, 1.4, ' stroke-opacity=".6"'), fold("M126,180 Q160,200 196,196")]
    return out


# --------------------------------------------------------------------------
# Overalls
# --------------------------------------------------------------------------

#: The bib pocket, the same at every length.
_BIB_POCKET = _rect(160, 64, 240, 112)
#: By length: the bib's half width and foot, and the legs' outer seam and crotch.
_OVERALLS = {
    "full length": (70, 140, 56, 248),
    "cropped": (80, 160, 50, 264),
    "short": (90, 186, 46, 300),
}


def overalls(paint: str, fill: Fill, label: str | None, length: str = "full length") -> list[str]:
    """Bib overalls with a bib pocket, straps laid flat and a button at each hip; the legs run to
    the ankle, to the calf with a rolled cuff, or to the thigh."""
    half, top, outer, crotch = _OVERALLS[length]
    bib = f"M{200 - half},40 L{200 + half},40 L{200 + half + 4},{top} L{196 - half},{top} Z"
    out = [ground(366, 160), *_shaded(_legs(top, crotch, 356, outer, 184, flare=4), paint)]
    out += [_path(bib, paint), _dark(bib, 0.05), _line(bib, LW)]
    out += [_path(f"M{204 - half},40 L{220 - half},40 L{outer + 26},{top} L{outer + 10},{top} Z", paint)]
    out += [_path(f"M{196 + half},40 L{180 + half},40 L{SIZE - outer - 26},{top} L{SIZE - outer - 10},{top} Z", paint)]
    out += [_path(_BIB_POCKET, paint), _line("M160,76 L240,76", 1.2, ' stroke-dasharray="4 3"')]
    out += [_dot(214 - half, 52, 6, BRASS), _dot(186 + half, 52, 6, BRASS), _dot(outer + 18, top + 22, 5, BRASS), _dot(SIZE - outer - 18, top + 22, 5, BRASS)]
    out.append(_line(f"M200,{top:g} L200,{crotch:g}", 1.6, ' stroke-opacity=".6"'))
    if length != "full length":
        out += [*_band(paint, outer - 4, 326, 186, 356), *_band(paint, 214, 326, SIZE - outer + 4, 356)]
    return out


# --------------------------------------------------------------------------
# Baby trousers
# --------------------------------------------------------------------------

_BABY_LEGS: dict[str, list[Pt]] = {
    "cuffed": [(200, 84), (52, 84), (46, 200), (62, 320), (176, 320), (194, 214), (200, 214)],
    "straight": [(200, 84), (52, 84), (46, 200), (44, 352), (184, 352), (194, 214), (200, 214)],
    "footed": [(200, 84), (52, 84), (46, 200), (54, 292), (30, 318), (32, 348), (56, 356), (176, 356), (188, 296), (194, 214), (200, 214)],
}


def baby_trousers(paint: str, fill: Fill, label: str | None, style: str = "cuffed") -> list[str]:
    """Baby trousers on a ribbed waistband, ending in ribbed cuffs, a straight hem or feet."""
    out = [ground(366, 150), *_shaded(_BABY_LEGS[style], paint), *_band(paint, 52, 40, 348, 84, ribs=True)]
    out.append(_line("M200,88 L200,214", 1.6, ' stroke-opacity=".6"'))
    if style == "cuffed":
        out += [*_band(paint, 62, 316, 176, 354, ribs=True), *_band(paint, 224, 316, 338, 354, ribs=True)]
    elif style == "footed":
        out.append(_line("M54,292 Q120,306 188,296 M212,296 Q280,306 346,292", 1.4, ' stroke-dasharray="4 3"'))
    else:
        out.append(_line("M48,340 L182,340 M218,340 L352,340", 1.2, ' stroke-dasharray="4 3"'))
    return out


# --------------------------------------------------------------------------
# Girls' skirts
# --------------------------------------------------------------------------


def _zigzag(x0: float, y0: float, y1: float, n: int) -> list[Pt]:
    """A hem of ``n`` points from ``x0`` to the center line, alternating between two heights."""
    return [(x0 + (200 - x0) * i / (n - 1), y1 if i % 2 else y0) for i in range(n)]


def girls_skirt(paint: str, fill: Fill, label: str | None, style: str = "pleated") -> list[str]:
    """A girl's skirt on its waistband: layers of tulle with a jagged hem (a tutu), pleats, or
    three gathered tiers, each wider than the one above."""
    out = [ground(366, 160)]
    if style == "tutu":
        out += _shaded([(200, 84), (122, 84), (50, 170), (40, 300), *_zigzag(40, 326, 352, 11)], paint)
        out += [_line(f"M{60 + i * 8},{y} " + " ".join(f"L{x:g},{y + (14 if k % 2 else 0)}" for k, x in enumerate(range(70 + i * 8, 340 - i * 8, 16))), 1.2, ' stroke-opacity=".45"') for i, y in enumerate((170, 250))]
    elif style == "pleated":
        out += _shaded([(200, 84), (124, 84), (44, 350), (200, 350)], paint)
        out.append(_line(" ".join(f"M{x:g},86 L{200 + (x - 200) * 2.05:g},348" for x in range(132, 272, 17)), 1.3, ' stroke-opacity=".55"'))
    else:
        out += _shaded([(200, 84), (124, 84), (104, 172), (90, 176), (72, 262), (58, 266), (40, 352), (200, 352)], paint)
        for y, x in ((174, 92), (264, 60)):
            out += [_line(f"M{x},{y} L{SIZE - x},{y}", LW), _line(" ".join(f"M{gx:g},{y + 4} L{gx + 3:g},{y + 18}" for gx in range(x + 10, SIZE - x - 6, 14)), 1.1, ' stroke-opacity=".45"')]
    out += _band(paint, 120, 40, 280, 86)
    return out


SHAPES = {
    "kids_underwear": kids_underwear,
    "snow_trousers": snow_trousers,
    "romper": romper,
    "leotard": leotard,
    "overalls": overalls,
    "baby_trousers": baby_trousers,
    "girls_skirt": girls_skirt,
}
register(SHAPES)
#: The part a class 1 decoy's title names ("Baby Trousers with Red Waistband"), where each shape
#: draws it: the apparel plan gives every type three such decoys, so a shape with none cannot be
#: planned. Snow trousers sit in Sports & Outdoors, outside the plan, and name none.
details.register_parts("kids_underwear", {"waistband": details.WAIST})
details.register_parts("baby_trousers", {"waistband": details.WAIST})
details.register_parts("girls_skirt", {"waistband": details.WAIST})
#: The belt's own paths: a box across the drawing would color the hips beside it and miss the tails.
details.register_parts("romper", {"belt": details.shapes(_rect(*_BELT), _BELT_TIE, _BELT_KNOT)})
details.register_parts("leotard", {"trim": details.free((_NECK_TRIM, 5.0))})
details.register_parts("overalls", {"pocket": details.shapes(_BIB_POCKET)})
