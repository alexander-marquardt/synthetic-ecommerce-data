"""Hair styling tools for the retail drawing kit (gen#957): dryers, straighteners, hairbrushes.

Each is drawn as it is sold, lit on one side and shaded on the other over a ground shadow (#1207):
a dryer from the side fills over half the product area; a straightener and a hairbrush lie on
the slant so their length spans its diagonal, and a wash bottle stands in three-quarter view. The
slim ones still paint under half, so ``tests/test_personal_care_fill_1207.py`` names each one's
measured floor and its reason.

==================  ============================================  ================================
shape               draws                                         params
==================  ============================================  ================================
hair_dryer          a hair dryer from the side: its body and      technology (ionic, ceramic,
                    nozzle in the SKU's color, a vent grille,     tourmaline, infrared), form
                    a badge by ``technology`` and a handle by     (compact, salon, travel,
                    ``form`` (a folding travel handle is drawn    folding)
                    hinged, a salon dryer long with a cord,
                    a compact one short, a travel dryer short
                    with a hanging loop)
hair_straightener   a straightener on the slant, a little open:   plate (ceramic, titanium,
                    two arms in the SKU's color, plates whose     tourmaline), kind (mini,
                    tone is the ``plate`` material, and by        salon, cordless, travel)
                    ``kind`` short arms, a cord, a battery or a
                    lock slider
hairbrush           a hairbrush on the slant, head up: a handle   head (paddle, round, vent,
                    in the SKU's color, a head by ``head`` and    detangling), bristle (boar,
                    bristle tips by ``bristle``                   nylon, mixed)
wash_bottle         a shampoo or conditioner bottle in            hair_type (dry, curly, oily,
                    three-quarter view: the label prints the      fine, normal, thick, damaged),
                    product word over the ``ingredient``, and     ingredient (any word: printed)
                    the flip cap's tone is the ``hair_type``
==================  ============================================  ================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a dryer's ``form``, a brush's ``head`` or a shampoo's ``ingredient`` draws what it
states (gen#512). A wash drawn on the plain ``bottle`` showed one picture for every hair type and
ingredient, so its derived styles shared their picture (:func:`scale.picture_sharing`).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _line,
    _path,
    _shade,
    _tint,
    _word,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_household import _LIT_DEFS, _lit, _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect, _tilted

#: The grey of a vent grille, a hinge and a cord.
GRILLE = "#5a5d63"
CORD = "#3a3a40"
#: The badge on a dryer's body, one tone per technology.
BADGE = {"ionic": "#6fb3d9", "ceramic": "#efe9dc", "tourmaline": "#b25c86", "infrared": "#d9533a"}
#: A straightener's plates, one tone per material.
PLATE = {"ceramic": "#f2ede2", "titanium": "#9aa1a9", "tourmaline": "#6a3a55"}
#: A hairbrush's bristle tips, one tone per bristle.
BRISTLE = {"boar": "#c9a77a", "nylon": "#f4f4f2", "mixed": "#c9a77a"}
#: A wash bottle's cap, one tone per hair type.
CAP = {"dry": "#c98a2e", "curly": "#7a4a8a", "oily": "#3f8a6a", "fine": "#9ab8d8",
       "normal": "#e8e4dc", "thick": "#5a3a2a", "damaged": "#b04a4a"}  # fmt: skip
#: The slant a straightener and a hairbrush lie at, drawn upright about (200, 195) and turned
#: so the head points to the top right (#1207).
SLANT = 45


def _lit_path(d: str, paint: str, width: float = 3, light: str = "hh-lit") -> list[str]:
    """A face in ``paint`` with the light laid over it (``hh-lit`` across, ``hh-tube`` down)."""
    return [_path(d, paint, width), _lit(d, light)]


def _laid(parts: list[str]) -> list[str]:
    """``parts`` drawn upright, laid on the slant over a ground shadow, under the light."""
    return [_LIT_DEFS, _shadow(200, 352, 150), *_tilted(parts, SLANT, 200, 195)]


def _cord(x: float, y: float) -> str:
    return _line(f"M{x},{y} C{x},{y + 30} {x + 40},{y + 20} {x + 46},{y + 34}", 4, "", CORD)


def hair_dryer(
    paint: str,
    fill: Fill,
    label: str | None,
    technology: str = "ionic",
    form: str = "salon",
) -> list[str]:
    """A hair dryer from the side: the body and nozzle, the vent grille at the back, a badge by
    ``technology`` and a handle by ``form``."""
    x0, x1, cy, r = 44, 300, 126, 90
    body = (f"M{x0 + 30},{cy - r} L{x1 - 20},{cy - r} Q{x1},{cy - r} {x1},{cy - r + 20} "
            f"L{x1},{cy + r - 20} Q{x1},{cy + r} {x1 - 20},{cy + r} L{x0 + 30},{cy + r} "
            f"Q{x0},{cy + r} {x0},{cy} Q{x0},{cy - r} {x0 + 30},{cy - r} Z")  # fmt: skip
    nozzle = f"M{x1 - 4},{cy - 66} L364,{cy - 52} L364,{cy + 52} L{x1 - 4},{cy + 66} Z"
    long = form == "salon"
    bottom = {"salon": 356, "folding": 340}.get(form, 318)
    grip = (f"M150,{cy + r - 10} L236,{cy + r - 10} L222,{bottom - 14} Q220,{bottom} 204,{bottom} "
            f"L148,{bottom} Q132,{bottom} 132,{bottom - 16} Z")  # fmt: skip
    out = [_LIT_DEFS, _shadow(200, 358, 150)]
    if form == "folding":
        out += [*_lit_path(grip, _shade(fill.base, 0.1)),
                _line(f"M138,{cy + r + 26} L232,{cy + r + 26}", LW_DETAIL),
                _ell(192, cy + r + 12, 10, 10, GRILLE, LW_DETAIL)]  # fmt: skip
    else:
        out += _lit_path(grip, _shade(fill.base, 0.1))
    out += [
        _rect(170, cy + r + 40, 20, 34, _tint(fill.base, 0.5), 4, LW_DETAIL),
        *_lit_path(nozzle, _shade(fill.base, 0.2), 3, "hh-tube"),
        *_lit_path(body, paint, 3, "hh-tube"),
        _ell(x0 + 20, cy, 18, r - 10, GRILLE),
    ]
    out += [_line(f"M{x0 + 8},{y:.1f} L{x0 + 32},{y:.1f}", LW_DETAIL, "", "#ffffff")
            for y in (cy - r * 0.55, cy - r * 0.2, cy + r * 0.15, cy + r * 0.5)]  # fmt: skip
    out.append(_ell(x0 + 110, cy, 20, 20, BADGE.get(technology, BADGE["ionic"]), LW_DETAIL))
    if long:
        out.append(_cord(176, bottom))
    elif form == "travel":
        out.append(_ell(176, bottom + 10, 12, 9, "none", LW_DETAIL))
    return _label(out, label)


def hair_straightener(
    paint: str,
    fill: Fill,
    label: str | None,
    plate: str = "ceramic",
    kind: str = "salon",
) -> list[str]:
    """A straightener on the slant, a little open: two arms, the plates' tone by ``plate`` and
    the body by ``kind`` (a mini is short; a salon tool has a cord; a cordless one a battery; a
    travel one a lock slider)."""
    top = 120 if kind == "mini" else 36
    plates = PLATE.get(plate, PLATE["ceramic"])
    left = (
        f"M196,386 L190,{top + 30} Q184,{top} 160,{top} L150,{top} "
        f"Q132,{top} 134,{top + 24} L178,386 Z"
    )
    right = (
        f"M204,386 L210,{top + 30} Q216,{top} 240,{top} L250,{top} "
        f"Q268,{top} 266,{top + 24} L222,386 Z"
    )
    out = [
        *_lit_path(left, paint),
        *_lit_path(right, _shade(fill.base, 0.12)),
        _path(
            f"M186,{top + 24} L190,{top + 150} L198,{top + 150} L194,{top + 22} Z",
            plates,
            LW_DETAIL,
        ),
        _path(
            f"M214,{top + 24} L210,{top + 150} L202,{top + 150} L206,{top + 22} Z",
            plates,
            LW_DETAIL,
        ),
        _ell(200, 300, 8, 8, "#e8e2d4", LW_DETAIL),
        *_lit_path(
            "M176,350 L224,350 L226,392 Q226,402 214,402 L186,402 Q174,402 174,392 Z",
            _shade(fill.base, 0.25),
        ),  # fmt: skip
    ]
    if kind == "cordless":
        out.append(_rect(184, 356, 32, 18, GRILLE, 4, LW_DETAIL))
        out += [_rect(188 + 7 * i, 361, 5, 8, "#9fd38a", 1, 1) for i in range(3)]
    elif kind == "salon":
        out.append(_line("M200,402 C200,420 190,430 180,440", 4, "", CORD))
    elif kind == "travel":
        out.append(_rect(186, 324, 28, 12, GRILLE, 4, LW_DETAIL))
    return _label(_laid(out), label)


def hairbrush(
    paint: str,
    fill: Fill,
    label: str | None,
    head: str = "paddle",
    bristle: str = "nylon",
) -> list[str]:
    """A hairbrush on the slant, head up: the handle, a head by ``head`` and bristle tips by
    ``bristle``."""
    tip = BRISTLE.get(bristle, BRISTLE["nylon"])
    out = _lit_path("M180,196 L220,196 L222,386 Q222,402 200,402 Q178,402 178,386 Z", paint)
    if head == "round":
        field = (
            "M148,24 Q148,4 168,4 L232,4 Q252,4 252,24 L252,192 "
            "Q252,212 232,212 L168,212 Q148,212 148,192 Z"
        )
        out += [*_lit_path(field, _tint(tip, 0.3) if bristle != "mixed" else "#8f8a84", LW_DETAIL),
                *_lit_path("M172,18 Q172,0 200,0 Q228,0 228,18 L228,200 Q228,214 200,214 "
                           "Q172,214 172,200 Z", _tint(fill.base, 0.35))]  # fmt: skip
        pins = [(x, y) for y in range(16, 204, 14) for x in (156, 244)]
    else:
        wide = {"paddle": 66, "vent": 50, "detangling": 58}.get(head, 66)
        top = 30 if head == "paddle" else 10
        pad = _shade(fill.base, 0.3) if head == "vent" else "#2e2e33"
        lo, hi = 200 - wide - 6, 200 + wide + 6
        frame = (
            f"M{lo},{top + wide} Q{lo},{top - 6} 200,{top - 6} "
            f"Q{hi},{top - 6} {hi},{top + wide} L{hi},180 "
            f"Q{hi},216 200,216 Q{lo},216 {lo},180 Z"
        )
        bed = (f"M{200 - wide},{top + wide} Q{200 - wide},{top + 4} 200,{top + 4} "
               f"Q{200 + wide},{top + 4} {200 + wide},{top + wide} L{200 + wide},176 "
               f"Q{200 + wide},200 200,200 Q{200 - wide},200 {200 - wide},176 Z")  # fmt: skip
        out += [*_lit_path(frame, paint), *_lit_path(bed, pad, LW_DETAIL)]
        if head == "vent":
            out += [
                _rect(194, y, 12, 14, "#ffffff", 3, LW_DETAIL) for y in range(top + 22, 190, 28)
            ]
        step = 20 if head == "detangling" else 14
        xs = range(200 - wide + 14, 200 + wide - 8, step)
        pins = [(x, y) for y in range(top + 24, 196, step) for x in xs
                if head != "vent" or abs(x - 200) > 10]  # fmt: skip
    if bristle == "mixed":
        out += [_ell(x, y, 3.5, 3.5, "#2e2e33" if (x + y) % 28 else tip, 1) for x, y in pins]
    else:
        out += [_ell(x, y, 3.5, 3.5, tip, 1) for x, y in pins]
    return _label(_laid(out), label)


def wash_bottle(
    paint: str,
    fill: Fill,
    label: str | None,
    hair_type: str = "normal",
    ingredient: str = "",
) -> list[str]:
    """A shampoo or conditioner bottle in three-quarter view: the product word over the
    ``ingredient`` on its label, and a flip cap in the ``hair_type``'s tone."""
    front = (
        "M104,120 Q104,92 134,88 L244,88 Q252,100 252,124 L252,344 "
        "Q252,360 236,360 L122,360 Q104,360 104,344 Z"
    )
    side = (
        "M252,124 Q252,100 244,88 L264,82 Q300,90 302,116 L302,334 "
        "Q302,350 286,352 L252,360 Q252,360 252,344 Z"
    )
    cap = "M146,88 L146,46 Q146,32 160,32 L232,32 Q246,32 248,46 L250,84 Z"
    out = [
        _LIT_DEFS,
        _shadow(204, 360, 120),
        *_lit_path(side, _shade(fill.base, 0.25)),
        *_lit_path(front, paint),
        *_lit_path(cap, CAP.get(hair_type, GRILLE), 3, "hh-tube"),
        _line("M150,48 L246,48", LW_DETAIL),
        _rect(126, 196, 112, 118, "#ffffff", 8, LW_DETAIL),
    ]
    if label:
        out.append(_word(label, 182, 236, 100, 22))
    if ingredient:
        out.append(_word(ingredient.title(), 182, 276, 100, 15, "#5a5f66"))
    return out


def wash(hair: str, ingredient: str) -> tuple[tuple[str, str], ...]:
    """A wash row's drawing params: its hair type and ingredient, lower-cased as the derived
    style's swap expects (``scale``)."""
    return (("hair_type", hair.lower()), ("ingredient", ingredient.lower()))


SHAPES = {
    "hair_dryer": hair_dryer,
    "hair_straightener": hair_straightener,
    "hairbrush": hairbrush,
    "wash_bottle": wash_bottle,
}
register(SHAPES)
