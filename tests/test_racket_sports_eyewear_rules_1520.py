"""The racket sports glasses' own rules, read from their module and no build (gen#1520, slice 2).

``test_racket_sports_eyewear_1520.py`` reads the ceiling build, which the ``mutants`` job does not
have, so it left every mutant of these lines unplanted. This file calls the modules themselves:
which marks the drawing adds for a frame style, a lens coating and a sport, what each row states,
which ratings count as rated for work, where :mod:`multi_path` files a pair, and the two decoys.
"""

from __future__ import annotations

import re
from typing import Any

from synthetic_ecommerce_data.domains.retail import kit, multi_path
from synthetic_ecommerce_data.domains.retail.feature_decoys import racket_eyewear_1520
from synthetic_ecommerce_data.domains.retail.type_specs import racket_sports_eyewear as racket

PAINT = "#3f6fb5"
STRAP = "M14,214 Q200,20 386,214"
TEMPLES = ("M34,184 L8,166", "M366,184 L392,166")
BROW_STRIPE = "M70,160 Q200,122 330,160"
SHEEN = "M96,250 Q200,214 304,250"
VENT_SLOTS = ("M120,152 L142,148", "M178,152 L200,148", "M236,152 L258,148")


def _drawing(**params: str) -> list[str]:
    marks = racket.racket_glasses(PAINT, kit.Fill("solid", PAINT), None, **params)
    assert marks, params
    return marks


def _widths(marks: list[str]) -> dict[str, list[float]]:
    """Each open stroke's path -> its widths, in drawing order."""
    found: dict[str, list[float]] = {}
    for mark in marks:
        stroke = re.search(r'd="([^"]+)" fill="none" .*stroke-width="([\d.]+)"', mark)
        if stroke:
            found.setdefault(stroke[1], []).append(float(stroke[2]))
    return found


def _brow_vents(marks: list[str]) -> list[tuple[int, int]]:
    circles = (re.match(r'<circle cx="(\d+)" cy="(\d+)"', mark) for mark in marks)
    return [(int(c[1]), int(c[2])) for c in circles if c]


def _pair(rating: str) -> dict[str, Any]:
    attributes = [
        {"key": "lens_material", "value": "Polycarbonate"},
        {"key": "safety_rating", "value": rating},
    ]
    return {"product_id": "P1", "category_path": list(racket.PATH), "attributes": attributes}


def test_a_strap_pair_has_a_strap_and_a_wraparound_pair_has_temples() -> None:
    strap, wraparound = _widths(_drawing(style="Strap")), _widths(_drawing(style="Wraparound"))
    assert strap.get(STRAP) == [18, 12]  # the outline, then the strap inside it
    assert not set(TEMPLES) & set(strap)
    assert [wraparound.get(t) for t in TEMPLES] == [[11, 7], [11, 7]]
    assert STRAP not in wraparound


def test_every_pair_has_the_brow_line_and_two_lens_highlights() -> None:
    widths = _widths(_drawing())
    assert widths["M60,170 Q200,128 340,170"] == [3]
    assert widths["M74,196 Q110,176 150,172"] == [6]
    assert widths["M262,174 Q300,178 326,196"] == [4]


def test_the_sport_marks_the_brow() -> None:
    squash, racquetball, pickleball = (
        _drawing(sport=sport) for sport in ("Squash", "Racquetball", "Pickleball")
    )
    assert _brow_vents(racquetball) == [(90, 141), (130, 145), (270, 145), (310, 141)]
    assert _brow_vents(squash) == _brow_vents(pickleball) == []
    assert _widths(pickleball).get(BROW_STRIPE) == [6]
    assert BROW_STRIPE not in _widths(squash)
    assert BROW_STRIPE not in _widths(racquetball)


def test_the_lens_coating_shows_on_the_lens() -> None:
    coatings = ("Anti-Fog", "Scratch-Resistant", "Photochromic")
    fog, scratch, dark = (_widths(_drawing(lens=coating)) for coating in coatings)
    assert [fog.get(slot) for slot in VENT_SLOTS] == [[4], [4], [4]]
    assert scratch.get(SHEEN) == [5]
    assert SHEEN not in fog
    assert SHEEN not in dark
    assert not set(VENT_SLOTS) & (set(scratch) | set(dark))


def test_a_row_states_what_its_title_and_its_drawing_show() -> None:
    assert racket.SPEC.derivable is True
    assert len(racket.SPEC.rows) == 6
    for row in racket.SPEC.rows:
        stated = {key: value for key, _, value in row.attrs}
        coating, frame, sport = (
            stated[key] for key in ("lens_coating", "frame_style", "racket_sport")
        )
        assert row.title == f"{coating} {frame} {sport} Glasses"
        drawn = {"style": frame.lower(), "lens": coating.lower(), "sport": sport.lower()}
        assert dict(row.params) == drawn, row.code
        assert row.sizes == tuple((size, row.price) for size in ("S", "M", "L")), row.code
        # A derived pair's text is rewritten only where it states a value in the value's own words.
        for key in ("lens_coating", "frame_style", "racket_sport", "safety_rating"):
            assert stated[key].lower() in row.description.lower(), (row.code, key)
        # The description names the work rating on the pairs that hold it, and on no other.
        assert ("ANSI Z87.1" in row.description) == (
            stated["safety_rating"] == racket.SPORT_AND_WORK
        ), row.code


def test_only_the_rating_for_work_files_a_pair_in_the_protective_places() -> None:
    work, sport = _pair("ASTM F803 and ANSI Z87.1"), _pair("ASTM F803")
    assert racket.work_rated(work) is True
    assert racket.work_rated(sport) is False
    sports_eyewear = ("Eyewear", "Sports Eyewear", "Racket Sports Eyewear")
    assert multi_path.other_paths(sport) == [sports_eyewear]
    assert multi_path.other_paths(work) == [
        sports_eyewear,
        ("Eyewear", "Protective Glasses"),
        ("Workshop & Safety", "Safety", "Eye Protection", "Protective Glasses"),
    ]


def test_the_two_decoys_keep_their_numbers_and_cross_the_department() -> None:
    def record(number: int, kind: str, *words: str, cross: bool, target: str) -> tuple[Any, ...]:
        return number, kind, words[-2], cross, target

    assert racket_eyewear_1520.word_rows(record) == (
        (9639, "cushion", "squash", True, "Racket Sports Glasses"),
        (9640, "s_towel", "racquetball", True, "Racket Sports Glasses"),
    )
