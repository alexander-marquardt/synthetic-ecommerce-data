"""The Health department's feminine-care shapes (gen#1112, slice 1).

=================  =============================================  ==================================
shape              draws                                          params
=================  =============================================  ==================================
sanitary_pad_pack  a glossy film pack, a quilted pad on it, its   absorbency (light, regular, long,
                   wings out or not, a thin or a thick edge, one   super, overnight), wings (with
                   drop per absorbency step, a moon overnight     wings, without wings), thickness
                                                                  (ultra thin, maxi)
tampon_box         a carton with a tampon in front: in a          absorbency (light, regular, super,
                   plastic or a cardboard applicator, or bare     super plus), applicator (plastic
                   with its cord; one drop per absorbency step    applicator, cardboard applicator,
                                                                  non-applicator)
liner_pack         a film-wrapped box, a liner in front, its      length (regular, long, extra
                   length to scale; a sprig for a fresh scent,    long), scent (unscented, fresh
                   an aloe leaf for aloe                          scent, aloe)
=================  =============================================  ==================================

Each param's values are the lower-cased attribute values of the spec rows (``type_specs/
sanitary_pads.py``, ``tampons.py`` and ``panty_liners.py``), so a derived style that swaps the
absorbency, the wings, the applicator or the length draws what it states (gen#512). The shapes join
:data:`kit.SHAPES` when :func:`kit.register_all` imports this module, as every ``kit_*`` module.

The tampons fill at least half of the product area, lit and shaded on a ground shadow (#1207). The pads' film pack and the light on the liners' box are :mod:`film_pack`'s
(gen#1547).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import film_pack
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
from synthetic_ecommerce_data.domains.retail.kit_beauty import _box, _lit_path
from synthetic_ecommerce_data.domains.retail.kit_health_care import BOTTLE, _carton, _drop
from synthetic_ecommerce_data.domains.retail.kit_household import _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label

#: How many drops a pack shows for each absorbency step.
PAD_DROPS = {"light": 1, "regular": 2, "long": 3, "super": 4, "overnight": 5}
TAMPON_DROPS = {"light": 1, "regular": 2, "super": 3, "super plus": 4}
#: A liner's half-length in the drawing for each length.
LINER_HALF = {"regular": 70, "long": 92, "extra long": 112}
#: The beige of a cardboard applicator and the pink of a tampon's cord.
CARD = "#d8c29a"
CORD = "#c98aa0"
#: The green of a fresh scent's sprig and of an aloe plant.
LEAF = "#6fb37a"
ALOE = "#7fb38a"
#: The creases of the film over a box of liners, drawn in to its front's corners.
LINER_FOLDS = (
    "M56,140 Q72,146 80,160",
    "M308,140 Q294,148 290,162",
    "M56,338 Q68,326 72,310",
    "M190,136 Q194,142 190,150",
    "M206,342 Q202,334 207,326",
)


def sanitary_pad_pack(
    paint: str,
    fill: Fill,
    label: str | None,
    absorbency: str = "regular",
    wings: str = "with wings",
    thickness: str = "ultra thin",
) -> list[str]:
    """A glossy film pack of sanitary pads: a quilted pad on its front, winged or not, thin or
    thick."""
    out = [
        *film_pack.pack(paint, fill),
        # the pad's side: a maxi pad is a thick cushion, an ultra thin one a sheet
        *film_pack.pad(fill, 14 if thickness == "maxi" else 4, wings=wings == "with wings"),
        *film_pack.drops(PAD_DROPS.get(absorbency, 2), 40),
    ]
    if absorbency == "overnight":
        out += film_pack.moon()
    return _label(out, label)


def tampon_box(
    paint: str,
    fill: Fill,
    label: str | None,
    absorbency: str = "regular",
    applicator: str = "plastic applicator",
) -> list[str]:
    """A carton of tampons and, in front of it, one tampon as the pack sells it."""
    out = _carton(paint, fill)
    out += [_drop(84 + i * 42, 206, 13) for i in range(TAMPON_DROPS.get(absorbency, 2))]
    if applicator == "non-applicator":  # a bare cotton tampon and its cord
        out += [
            *_lit_path(_box(266, 136, 330, 288, 28), BOTTLE),
            _line("M278,172 L318,172 M278,208 L318,208 M278,244 L318,244", LW_DETAIL),
            _line("M298,288 Q288,324 304,354", 4, stroke=CORD),
            _highlight("M276,162 L276,264", 4, 0.5),
        ]
    elif applicator == "cardboard applicator":  # two straight card tubes, one in the other
        out += [
            *_lit_path(_box(276, 226, 320, 334, 4), _shade(CARD, 0.12)),
            *_lit_path(_box(266, 92, 330, 240, 6), CARD),
            _line("M266,142 L330,142", LW_DETAIL),
            _line("M298,334 L298,356", 4, stroke=CORD),
            _highlight("M275,104 L275,228", 4, 0.5),
        ]
    else:  # a smooth plastic barrel with a rounded tip, a ringed grip and a plunger
        out += [
            *_lit_path(_box(284, 272, 312, 352, 6), _tint(fill.base, 0.65)),
            *_lit_path(
                "M266,232 L266,118 Q266,84 298,76 Q330,84 330,118 L330,232 Z",
                _tint(fill.base, 0.55),
            ),
            *_lit_path(_box(272, 230, 324, 278, 8), _tint(fill.base, 0.3)),
            _line("M275,242 L321,242 M275,254 L321,254 M275,266 L321,266", LW_DETAIL),
            _highlight("M278,118 L278,220", 5, 0.5),
        ]
    return _label(out, label)


def _liner(cx: int, cy: int, half: int, tall: int) -> str:
    """A liner lying across the box, ``half`` its half-length: round at its ends, drawn in at its
    middle."""
    return (
        f"M{cx - half},{cy} C{cx - half},{cy - tall} {cx - half // 2},{cy - tall} {cx},{cy - tall * 3 // 5} "
        f"C{cx + half // 2},{cy - tall} {cx + half},{cy - tall} {cx + half},{cy} "
        f"C{cx + half},{cy + tall} {cx + half // 2},{cy + tall} {cx},{cy + tall * 3 // 5} "
        f"C{cx - half // 2},{cy + tall} {cx - half},{cy + tall} {cx - half},{cy} Z"
    )


def liner_pack(
    paint: str,
    fill: Fill,
    label: str | None,
    length: str = "regular",
    scent: str = "unscented",
) -> list[str]:
    """A box of panty liners overwrapped in glossy film, with one quilted liner in front, drawn to
    its length."""
    half = LINER_HALF.get(length, 70)
    front, top = _box(50, 132, 314, 344, 5), "M50,134 L314,134 L350,104 L88,104 Z"
    side = "M314,134 L350,104 L350,312 L314,342 Z"
    liner = _liner(186, 244, half, 46)
    out = [
        film_pack.DEFS,
        _shadow(202, 348, 164),
        _path(top, _tint(fill.base, 0.35)),
        film_pack.wash(top, "film-across"),
        _path(side, _shade(fill.base, 0.2)),
        film_pack.wash(side, "film-down"),
        # the film is folded into an envelope and sealed on the box's end
        _path("M314,134 L332,196 L350,104 Z", _shade(fill.base, 0.08), LW_DETAIL),
        _path("M314,342 L332,258 L350,312 Z", _shade(fill.base, 0.3), LW_DETAIL),
        *film_pack.folds(("M332,198 L332,256",)),
        _path(front, paint),
        film_pack.wash(front, "film-across"),
        film_pack.wash(front, "film-down"),
        # a paler band printed across the box, and the film's creases drawn in to its corners
        _path("M52,150 Q140,190 312,152 L312,166 Q140,206 52,164 Z", _tint(fill.base, 0.6), 0.8),
        *film_pack.folds(LINER_FOLDS),
        '<path class="gloss" d="M70,142 L112,142 L84,336 L62,336 Z" fill="#ffffff" fill-opacity=".2" stroke="none"/>',
        film_pack.cast(liner),
        _path(liner, film_pack.COTTON, 2.2),
        film_pack.wash(liner, "film-cotton"),
        *film_pack.channel(_liner(186, 244, half - 14, 31), _tint(fill.base, 0.82)),
        *film_pack.quilting(half - 26, 186, 228, 261),
    ]
    if scent == "fresh scent":  # a sprig of leaves on the box's corner
        out.append(_line("M282,330 Q276,304 290,276", 2.4, stroke=_shade(LEAF, 0.4)))
        for cx, cy, turn in ((272, 312, 28), (294, 300, -32), (276, 290, 32), (296, 276, -50)):
            out.append(
                f'<g transform="translate({cx} {cy}) rotate({turn})">'
                + _ell(0, 0, 11, 6, LEAF, LW_DETAIL)
                + _highlight("M-6,-2 Q0,-4 6,-2", 1.8, 0.7)
                + "</g>"
            )
    elif scent == "aloe":  # a spiked aloe plant on the box's corner
        for d in (
            "M284,334 Q262,316 258,286 Q280,302 290,334 Z",
            "M284,334 Q300,314 306,282 Q312,316 294,334 Z",
            "M280,334 Q270,300 284,262 Q298,300 296,334 Z",
        ):
            out.append(_path(d, ALOE, LW_DETAIL))
        out.append(_highlight("M281,320 Q278,300 284,280", 2.4, 0.7))
    return _label(out, label)


SHAPES = {
    "sanitary_pad_pack": sanitary_pad_pack,
    "tampon_box": tampon_box,
    "liner_pack": liner_pack,
}
register(SHAPES)
