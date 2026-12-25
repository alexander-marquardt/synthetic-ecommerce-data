"""Where the parts of the redrawn dresses and trousers sit (gen#1189, slice 2).

``tests/test_lowerbody_fill_1189.py`` measures how much of the picture they fill; here the kits'
own functions (``dress_body``, ``kit_garments``, ``kit``) are drawn with one fixed fill, and the
neck opening, the light, the hem and the fly are read off the drawing."""

from __future__ import annotations

import hashlib
import itertools
import re

from synthetic_ecommerce_data.domains.retail import (
    details,
    dress_body,
    dress_features,
    kit,
    kit_garments,
)

FILL = kit.Fill()
PAINT = "#7a8fb5"


def _numbers(d: str) -> list[float]:
    return [float(n) for n in re.findall(r"-?[\d.]+", d)]


def _paths(parts: list[str]) -> list[str]:
    return re.findall(r' d="([^"]+)"', "".join(parts))


def _dress(**params: str) -> list[str]:
    return kit.dress(PAINT, FILL, None, **params)


def test_the_back_of_a_strap_dress_shows_in_its_open_neck() -> None:
    """The neck opening runs along the neckline, then back along the dress's own dipped top edge."""
    opening = "M132,83 L200,132 L268,83 Q200.0,96.0 132,83 Z"
    inside = kit_garments._inside_color(FILL)
    drawn = [p for p in _dress(neckline="v_neck") if f' d="{opening}"' in p]
    assert len(drawn) == 1 and f'fill="{inside}"' in drawn[0]
    # A pinafore's bib and a dress with no stated neckline have no opening.
    for params in ({"neckline": "v_neck", "features": "pinafore"}, {}):
        assert inside not in "".join(_dress(**params)), params


def test_a_dress_with_sleeves_has_two_of_them_and_no_straps() -> None:
    sleeve = "M124,46 L74,92 L92,128 L122,112 Z"
    assert kit.DRESS_NECKS, "the kit draws no neckline"
    for neckline, (straps, _) in kit.DRESS_NECKS.items():
        paths = _paths(_dress(neckline=neckline))
        assert (sleeve in paths) == (not straps), neckline
        assert (straps in paths) == bool(straps), neckline


def test_a_wrap_dress_with_sleeves_crosses_in_a_v() -> None:
    assert dress_body._WRAP_CUT in "".join(_dress(neckline="crew", features="wrap"))
    assert dress_body._WRAP_CUT not in "".join(_dress(neckline="v_neck", features="wrap"))


def test_the_light_on_a_strap_dress_starts_under_the_dip_of_its_top_edge() -> None:
    """The top edge dips at the center; a band of light from the corner would show above it."""
    frame = dress_features.FRAMES["dress"]
    dip = (frame.top[0][1] + frame.top[1][1]) / 2  # the lowest point of the quadratic edge
    first = [
        _numbers(p)[1]
        for p in re.findall(r'<path d="([^"]+)"[^>]*stroke="none"', "".join(_dress()))
        if p.endswith("Z")
    ]
    assert len(first) == 5 and dip <= min(first) <= dip + 10


def test_a_boyfriend_hem_is_rolled_up_in_a_cuff_on_each_leg() -> None:
    """The cuff is the last 26 units of the leg, between its two seams."""
    outer, inner = kit_garments._leg_outline("boyfriend", "mid")
    hem = kit_garments.HEM_Y
    cuff, shade, _ = kit_garments._hem(kit_garments.FITS["boyfriend"], PAINT, outer, inner)
    x0, y0, x1, y1, x2, y2, x3, y3 = _numbers(_paths([cuff])[0])
    assert _paths([shade]) == _paths([cuff])
    assert (y0, y1, y2, y3) == (hem - 26, hem - 26, hem, hem)
    assert (x3, x2) == (outer[-1][0], inner[-1][0])
    assert x3 <= x0 < x1 and x2 <= x1


def test_the_fly_runs_down_from_the_band_between_two_belt_loops() -> None:
    stitch, left, right, button = kit_garments._fly(30, 60, 110, 126, "#d6b56a")
    foot = 60 + (126 - 60) * 0.7
    assert _numbers(_paths([stitch])[0]) == [
        214, 60, 214, round(foot - 16, 1), 214, round(foot, 1), 200, round(foot + 7, 1),
    ]  # fmt: skip
    boxes = [
        [float(n) for n in re.findall(r' (?:x|y|width|height)="([^"]+)"', r)] for r in (left, right)
    ]
    assert boxes == [[125, 27, 10, 39], [265, 27, 10, 39]]
    assert 'cx="200" cy="45" r="7"' in button


def test_the_shorter_fits_end_above_a_straight_hem() -> None:
    """A culotte or a cropped pair is titled so: its hem, and the shadow under it, are higher."""
    shorter = ("culotte", "cigarette", "cropped", "kick_flare", "mom", "jegging", "straight")
    assert kit_garments.RISES, "kit_garments.RISES names the rises a pair is drawn at"
    for rise in kit_garments.RISES:
        hems, shadows = [], []
        for fit in shorter:
            outer, inner = kit_garments._leg_outline(fit, rise)
            assert outer[-1][1] == inner[-1][1], (fit, rise)
            hems.append(outer[-1][1])
            drawn = "".join(kit_garments.trousers(PAINT, FILL, None, fit=fit, rise=rise))
            shadows.append(float(re.findall(r'<ellipse[^>]* cy="([\d.]+)"', drawn)[0]))
        assert hems == sorted(set(hems)), (rise, hems)
        # Each is a clear step: a cropped or culotte leg ends well over the straight one's stitch.
        assert hems[-1] - hems[2] >= 36 and hems[-1] - hems[0] >= 60, (rise, hems)
        assert [s - h for s, h in zip(shadows, hems, strict=True)] == [6] * len(shorter), rise


def test_the_fits_are_ordered_by_the_width_of_the_knee() -> None:
    knee = {fit: spec["legs"][1][1] - spec["legs"][1][0] for fit, spec in kit_garments.FITS.items()}
    order = [knee[f] for f in ("super_skinny", "skinny", "slim", "straight", "relaxed", "wide_leg")]
    assert order == sorted(set(order))


#: Every form of each shape, drawn by its kit function and hashed: an edit that moves any line
#: shows here. Look at the picture, then take the new value from the failure.
DRAWN = {
    "dress": "c0dfdb20a1f5586a",
    "shirt_dress": "a0265409213e4196",
    "trousers": "0b8efbea085937bf",
    "strap part": "684186e0a7b125a8",
}


def _digest(drawings: list[list[str]]) -> str:
    return hashlib.sha256("\n".join("".join(d) for d in drawings).encode()).hexdigest()[:16]


def test_every_form_is_drawn_line_for_line_as_it_was_reviewed() -> None:
    features = ("", *sorted(dress_features.DRAWN["dress"]))
    got = {
        "dress": _digest(
            [_dress(neckline=n, features=f) for n in kit.DRESS_NECKS for f in features]
            + [_dress(features=f) for f in features]
        ),
        "shirt_dress": _digest(
            [
                kit_garments.shirt_dress(PAINT, FILL, None, features=f)
                for f in ("", *sorted(dress_features.DRAWN["shirt_dress"]))
            ]
        ),
        "trousers": _digest(
            [
                kit_garments.trousers(
                    PAINT, FILL, None, fit=fit, rise=rise, style=style, waist=waist, cargo=cargo
                )
                for fit, rise, style, waist, cargo in itertools.product(
                    kit_garments.FITS,
                    kit_garments.RISES,
                    ("jeans", "tailored", "chino"),
                    ("standard", "elasticated"),
                    ("", "yes"),
                )
            ]
        ),
        "strap part": _digest([[repr(details.PARTS["dress"])]]),
    }
    assert got == DRAWN
