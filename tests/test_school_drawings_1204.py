"""What each school garment's drawing shows (gen#1204, slice 3).

These draw straight from :mod:`kit_textured_school` and read the elements: no build, so each defect
planted in the module is judged in seconds. ``tests/test_school_fill_1204.py`` measures the built
catalog's pictures."""

from __future__ import annotations

import math
import re

import pytest

from synthetic_ecommerce_data.domains.retail import (
    details,
    kit,
    pack_copies,
    size_ladder,
    textured_looks,
)
from synthetic_ecommerce_data.domains.retail import kit_textured_school as school

GREY, NAVY, WHITE = "#9a9ca0", "#1f2d4d", "#f4f1ea"
RED = "#c8322b"
Box = tuple[float, float, float, float]


def _draw(shape: str, color: str = GREY, detail: str | None = None, **params: str) -> str:
    fill = kit.Fill("solid", color, detail=(detail, RED) if detail else None)
    return "".join(kit._drawn(school.SHAPES[shape], color, fill, None, params))


def _marks(svg: str, cls: str) -> int:
    return sum(cls in c.split() for c in re.findall(r'class="([^"]*)"', svg))


def _group(svg: str, cls: str, nth: int = 0) -> str:
    """The ``nth`` group of the class ``cls``, up to its own end."""
    start = [m.start() for m in re.finditer(rf'<g class="{cls}">', svg)][nth]
    depth = 0
    for tag in re.finditer(r"<g\b[^>]*>|</g>", svg[start:]):
        depth += -1 if tag.group(0) == "</g>" else 1
        if depth == 0:
            return svg[start : start + tag.end()]
    raise AssertionError(f"the {cls} group never ends")


def _box(svg: str) -> Box:
    box = details._bbox(details._flat([re.sub(r"<defs>.*?</defs>", "", svg)]))
    assert box
    return box


def _pieces(svg: str, color: str = GREY) -> list[Box]:
    """The box of each piece painted in the cloth's own color."""
    return [_box(tag) for tag in re.findall(rf'<path d="[^"]*" fill="{color}"[^>]*/>', svg)]


def _size(box: Box) -> tuple[float, float]:
    return box[2] - box[0], box[3] - box[1]


# --- cloth ---------------------------------------------------------------------------------


def test_a_seam_is_lighter_on_a_dark_cloth_and_darker_on_a_pale_one():
    def light(color: str) -> int:
        return sum(int(color[i : i + 2], 16) for i in (1, 3, 5))

    assert light(school._seam(NAVY)) > light(NAVY)
    for pale in (GREY, WHITE):
        assert light(school._seam(pale)) < light(pale)
    assert school._is_dark("#595a5a") and not school._is_dark("#5a5a5a")


@pytest.mark.parametrize("shape", sorted(school.SHAPES))
def test_a_garment_is_outlined_in_the_kits_ink_and_a_dark_one_shows_its_edge(shape):
    pale, dark = _draw(shape), _draw(shape, NAVY)
    painted = re.findall(rf'<path d="([^"]*)" fill="{NAVY}" stroke="([^"]*)"', dark)
    assert len(painted) >= 2
    assert {ink for _, ink in painted} == {kit.INK}, "a house style redraws the ink"
    inside = re.findall(r'<path d="([^"]*)" fill="none" stroke="([^"]*)" stroke-width="1.1"', dark)
    assert inside and {ink for _, ink in inside} == {school._seam(NAVY)}
    assert 'stroke-width="1.1"' not in pale
    assert "None" not in pale + dark


@pytest.mark.parametrize("shape", sorted(school.SHAPES))
def test_a_garment_lies_lit_in_its_own_weave_on_a_shadow(shape):
    svg = _draw(shape)
    assert svg.count('class="ground"') == 1
    used = set(re.findall(r'fill="url\(#(school-[a-z]+)\)"', svg))
    held = set(re.findall(r'<(?:linearGradient|pattern) id="(school-[a-z]+)"', svg))
    assert used <= held, "every paint is defined in the drawing"
    assert len(used) >= 2 and used & {"school-light", "school-round"}
    x0, y0, x1, y1 = _box(svg)
    assert 12 < x0 < x1 < 388 and 12 < y0 < y1 < 384


def test_a_flat_piece_is_lit_from_its_corner_and_a_round_one_along_its_middle():
    svg = _draw("school_shirt")
    first = {
        gid: re.search(rf'id="school-{gid}".*?<stop offset="0" stop-color="([^"]*)"', svg)
        for gid in ("light", "round")
    }
    assert {gid: m and m.group(1) for gid, m in first.items()} == {
        "light": "#ffffff",
        "round": "#000000",
    }


def test_a_folded_pair_has_level_creases_only_where_its_fold_is_level():
    """The front creases end on the fold: at two heights on a slanted one, at one on a level one."""

    def ends(**params: str) -> set[float]:
        creases = re.findall(r'<g class="crease">.*?</g>', _draw("school_trousers", **params), re.S)
        assert len(creases) == 2
        lines = [re.search(r'd="M[^"]*? L[\d.]+,([\d.]+)" fill="none"', c) for c in creases]
        assert all(lines), creases
        return {float(m.group(1)) for m in lines if m}

    assert len(ends()) == 2
    assert len(ends(hems="below")) == 1
    assert len(ends(lone="1")) == 1


def test_the_front_of_a_folded_pair_throws_a_shade_on_the_legs_behind_it():
    shade = 'stroke-opacity=".13"'
    assert _draw("school_trousers").count(shade) == 2
    assert _draw("school_trousers", lone="1").count(shade) == 0


@pytest.mark.parametrize("shape", ["school_shirt", "school_polo"])
def test_a_named_collar_is_one_flat_part_with_no_cloth_over_it(shape):
    assert _draw(shape).count("<path") > _draw(shape, detail="collar").count("<path")


def test_a_shirt_sleeve_is_drawn_on_each_side():
    svg = _draw("school_shirt", sleeve="long")
    xs = [float(x) for x in re.findall(r'<g class="cuff-button"><circle cx="([\d.]+)"', svg)]
    assert len(xs) == 2 and min(xs) < 200 < max(xs)


def test_each_garment_is_cut_from_its_own_cloth():
    weaves = {
        shape: sorted(set(re.findall(r'<pattern id="school-([a-z]+)"', _draw(shape))))
        for shape in school.SHAPES
    }
    assert weaves == {
        "school_trousers": ["twill"], "school_skirt": ["twill"], "school_pinafore": ["twill"],
        "school_shirt": ["poplin"], "school_polo": ["knit", "pique"], "school_socks": ["knit"],
        "school_blazer": ["flannel"], "pe_shorts": ["jersey"],
    }  # fmt: skip


# --- trousers ------------------------------------------------------------------------------


@pytest.mark.parametrize("length", ["regular", "longer"])
@pytest.mark.parametrize("fit", ["slim", "regular", "plus"])
def test_a_pair_of_a_pack_keeps_a_trousers_proportions(fit, length):
    svg = _draw("school_trousers", fit=fit, length=length, lone="1")
    legs = _pieces(_group(svg, f"leg-{fit}"))[:2]
    x0, x1 = min(b[0] for b in legs), max(b[2] for b in legs)
    top, foot = min(b[1] for b in legs), max(b[3] for b in legs)
    assert 1.85 < (foot - top) / (x1 - x0) < 2.75, "long legs, not shorts"
    assert _marks(svg, f"hem-{length}") == 1
    assert _marks(svg, "abreast") == 1


def test_a_single_pair_is_folded_at_the_knee_with_both_hems_out_to_the_side():
    assert school.FITS, "no cut to draw"
    for fit in school.FITS:
        svg = _draw("school_trousers", fit=fit)
        front = _pieces(_group(svg, f"leg-{fit}"))
        behind = _pieces(_group(svg, "hem-regular"))[:2]
        assert len(front) == len(behind) == 2
        assert svg.index('class="hem-regular"') < svg.index(f'class="leg-{fit}"'), "behind it"
        right = max(b[2] for b in front)
        assert all(b[2] > right + 40 for b in behind), "each lower leg shows"
        cuffs = _box(re.findall(r'<path [^>]*class="part-cuffs"/>', svg)[0])
        assert cuffs[2] == pytest.approx(max(b[2] for b in behind), abs=0.5)
        assert "abreast" not in svg


def test_a_fold_takes_no_cloth_away():
    """A point keeps its distance from the fold, and lands on the fold's other side."""
    lean = math.tan(math.radians(school.LEAN))
    for p in ((-40, 230), (30, 300), (60, 334)):
        x, y = school._over(p, school.FOLD, school.LEAN)
        before = p[1] - school.FOLD - p[0] * lean
        assert y - school.FOLD - x * lean == pytest.approx(-before)
        assert school._over((x, y), school.FOLD, school.LEAN) == pytest.approx(p)
    on = (50, school.FOLD + 50 * lean)
    assert school._over(on, school.FOLD, school.LEAN) == pytest.approx(on)


def test_a_cut_keeps_each_side_of_the_fold():
    square = [(-10.0, 0.0), (10.0, 0.0), (10.0, 20.0), (-10.0, 20.0)]
    above, below = (school._cut(square, 8, 0, below=b) for b in (False, True))
    assert {y for _, y in above} == {0, 8} and {y for _, y in below} == {8, 20}
    assert len(above) == len(below) == 4
    touching = school._cut(square, 20, 0, below=False)
    assert touching == square, "a corner on the fold is kept once"


def test_a_longer_pair_is_drawn_longer_folded_or_flat():
    flat = [
        _box(_group(_draw("school_trousers", length=n, lone="1"), "leg-regular"))
        for n in school.LONG
    ]
    assert _size(flat[1])[1] > _size(flat[0])[1] + 20
    folded = []
    for n in school.LONG:
        svg = _draw("school_trousers", length=n)
        front, behind = _box(_group(svg, "leg-regular")), _box(_group(svg, f"hem-{n}"))
        folded.append((behind[2] - front[2]) / _size(front)[0])
    assert folded[1] > folded[0] * 1.1


def test_a_named_cuff_comes_out_straight_below_the_fold():
    plain = _draw("school_trousers", fit="plus")
    named = _draw("school_trousers", fit="plus", hems="below")
    legs, hems = _box(_group(named, "leg-plus")), _box(_group(named, "hem-regular"))
    cuffs = _box(re.findall(r'<path [^>]*class="part-cuffs"/>', named)[0])
    assert cuffs[3] == pytest.approx(hems[3], abs=0.5) and cuffs[1] > legs[3]
    assert legs[0] < hems[0] < hems[2] < legs[2], "under the legs, not beside them"
    assert _size(_box(_group(plain, "hem-regular")))[0] > _size(hems)[0]
    lone = _draw("school_trousers", hems="below", lone="1")
    assert lone == _draw("school_trousers", lone="1"), "a pack's pairs lie flat whatever is named"


def test_only_trousers_whose_title_names_their_cuffs_are_folded_so():
    def params(title: str, shape: str = "school_trousers") -> dict[str, str]:
        return textured_looks.params(
            {"title": title, "product_type": "", "drawing": {"shape": shape}}
        )

    assert params("School Trousers with White Cuffs") == {"hems": "below"}
    assert params("School Trousers with White Waistband") == {}
    assert params("Joggers with White Cuffs", "joggers") == {}


def test_a_printed_cloth_shows_through_its_hem():
    stripe = kit.Fill("stripe", GREY, "#aa3311")
    svg = "".join(school.school_trousers("url(#p)", stripe, None))
    assert re.search(r'fill="none"[^>]*class="part-cuffs"', svg)
    assert re.search(rf'fill="{GREY}"[^>]*class="part-cuffs"', _draw("school_trousers"))


def test_a_side_seam_runs_from_the_waist_over_the_hip_to_the_hem():
    assert school.FITS and school.LONG, "no cut to draw"
    for fit, (waist, hip, leg) in school.FITS.items():
        for long in school.LONG.values():
            assert school._outer(fit, long, 0) == pytest.approx(waist)
            assert school._outer(fit, long, school.CROTCH) == pytest.approx(hip)
            assert school._outer(fit, long, long) == pytest.approx(school.INSEAM + leg)
    assert school._inner(school.CROTCH) == 0 < school._inner(120) < school._inner(300)


# --- shorts, skirts, pinafores -------------------------------------------------------------


@pytest.mark.parametrize("leg", ["short", "mid"])
def test_shorts_are_wider_than_long_with_a_cord_and_piping(leg):
    svg = _draw("pe_shorts", leg=leg)
    wide, tall = _size(_box(_group(svg, f"leg-{leg}")))
    assert 0.6 < tall / wide < 0.95
    assert _marks(svg, "elastic") == _marks(svg, "hem") == _marks(svg, "waistband") == 1


def test_the_piping_of_shorts_stands_out_from_their_cloth():
    for dark in (NAVY, GREY, RED):
        assert _draw("pe_shorts", dark).count('stroke="#f4f1ea" stroke-width="4.2"') == 2, dark
    assert 'stroke="#f4f1ea" stroke-width="4.2"' not in _draw("pe_shorts", WHITE)


def test_a_midi_skirt_is_longer_for_its_waist_than_a_knee_one():
    for style in ("pleated", "a_line", "kilt"):
        ratio = {}
        for length in ("knee", "midi"):
            svg = _draw("school_skirt", style=style, length=length)
            body = _size(_box(_group(svg, f"hem-{length}")))
            ratio[length] = body[1] / _size(_box(_group(svg, "waistband")))[0]
        assert ratio["midi"] > ratio["knee"] * 1.2, style


def test_each_style_of_skirt_has_its_own_parts():
    styles = {s: _draw("school_skirt", style=s) for s in ("pleated", "a_line", "kilt")}
    want = {"pleated": (12, 0, 0, 0, 1), "a_line": (0, 0, 0, 0, 1), "kilt": (8, 1, 1, 1, 0)}
    parts = ("pleat", "kilt-pin", "fringe", "strap-buckle", "button")
    assert {s: tuple(_marks(svg, p) for p in parts) for s, svg in styles.items()} == want
    zipped = 'stroke-dasharray="1.8 1.6"'
    assert [zipped in styles[s] for s in ("pleated", "a_line", "kilt")] == [False, True, False]


def test_a_pinafore_and_a_jumper_dress_are_two_dresses():
    pinafore = _draw("school_pinafore", style="pinafore")
    jumper = _draw("school_pinafore", style="jumper_dress")
    parts = ("bib", "strap", "button", "scoop", "waist-seam", "pleat")
    assert [_marks(pinafore, p) for p in parts] == [1, 2, 2, 0, 1, 10]
    assert [_marks(jumper, p) for p in parts] == [0, 0, 0, 1, 1, 10]


@pytest.mark.parametrize("style", ["pinafore", "jumper_dress"])
def test_named_straps_are_at_the_shoulders_on_both_sides(style):
    svg = _draw("school_pinafore", detail="straps", style=style)
    straps = _box(re.findall(r'<path [^>]*class="part-straps"/>', svg)[0])
    whole = _box(svg)
    assert straps[3] < whole[1] + (whole[3] - whole[1]) * 0.3
    assert (straps[0] + straps[2]) / 2 == pytest.approx(200, abs=0.5)
    assert "part-straps" not in _draw("school_pinafore", style=style)


# --- shirts, polos and blazers -------------------------------------------------------------


@pytest.mark.parametrize("shape", ["school_shirt", "school_polo"])
def test_a_long_sleeve_ends_far_below_a_short_one_in_its_own_cuff(shape):
    ends = {}
    for sleeve in ("short", "long"):
        svg = _draw(shape, sleeve=sleeve)
        ends[sleeve] = _box(_group(svg, f"sleeve-{sleeve}"))[3]
        body = max(_pieces(svg), key=lambda b: _size(b)[0] * _size(b)[1])
        assert 1.2 < _size(body)[1] / _size(body)[0] < 1.7, "a shirt is longer than it is wide"
    assert ends["long"] > ends["short"] + 100


def test_only_a_long_shirt_sleeve_has_buttoned_cuffs():
    assert _marks(_draw("school_shirt", sleeve="long"), "cuff-button") == 2
    assert _marks(_draw("school_shirt", sleeve="short"), "cuff-button") == 0
    for sleeve in ("long", "short"):
        shirt = _draw("school_shirt", sleeve=sleeve)
        assert (_marks(shirt, "button"), _marks(shirt, "cuff")) == (6, 2)
        polo = _draw("school_polo", sleeve=sleeve)
        assert (_marks(polo, "button"), _marks(polo, "rib"), _marks(polo, "cuff")) == (2, 3, 0)
        assert _marks(polo, "cuff-button") == 0


@pytest.mark.parametrize("shape", ["school_shirt", "school_polo"])
def test_a_named_hem_or_collar_is_the_shirts_own(shape):
    whole = _box(_draw(shape))
    for part, low, high in (("hem", 0.85, 1.0), ("collar", 0.0, 0.25)):
        svg = _draw(shape, detail=part)
        own = _box(re.findall(rf'<path [^>]*class="part-{part}"/>', svg)[0])
        middle = ((own[1] + own[3]) / 2 - whole[1]) / (whole[3] - whole[1])
        assert low <= middle <= high, part
        assert own[2] - own[0] < 260, "the body's, not the sleeves'"
        other = "collar" if part == "hem" else "waistband"
        assert "part-hem" not in _draw(shape, detail=other)


def test_a_blazers_fit_is_its_width_and_its_badge_is_whole_on_the_pocket():
    widths = []
    for fit in ("slim", "regular", "plus"):
        svg = _draw("school_blazer", fit=fit)
        fronts = [b for b in _pieces(svg) if _size(b)[1] > 250 and b[0] < 200 < b[2]]
        assert len(fronts) == 2
        widths.append(max(b[2] for b in fronts) - min(b[0] for b in fronts))
        badge, pocket = _box(_group(svg, "badge")), _box(_group(svg, "chest-pocket"))
        assert pocket[0] < badge[0] and badge[2] < pocket[2] and badge[3] < pocket[3]
        lapel = re.findall(rf'<path d="([^"]*)" fill="{GREY}"', _group(svg, "lapel"))
        assert len(lapel) == 4, "two lapels under two leaves of a collar"
        assert (_marks(svg, "button"), _marks(svg, "cuff-button")) == (2, 4)
    assert widths[0] <= widths[1] < widths[2]
    assert _marks(_draw("school_blazer", badge="none"), "badge") == 0


def test_a_blazers_named_hem_is_its_own_band():
    assert "part-hem" not in _draw("school_blazer")
    svg = _draw("school_blazer", detail="hem")
    band = _box(re.findall(r'<path [^>]*class="part-hem"/>', svg)[0])
    assert _size(band)[1] < 40 and _size(band)[0] < 260


# --- socks and packs -----------------------------------------------------------------------


@pytest.mark.parametrize(("height", "socks"), [("ankle", 2), ("knee", 2), ("tights", 0)])
def test_a_pair_is_two_socks_and_tights_have_two_legs(height, socks):
    svg = _draw("school_socks", height=height)
    assert _marks(svg, f"height-{height}") == 1
    assert _marks(svg, "sock") == socks
    if height == "tights":
        legs = [b for b in _pieces(svg) if _size(b)[1] > 250]
        assert len(legs) == 2
        assert all(_size(b)[1] / _size(b)[0] > 4.5 for b in legs), "long thin legs, not boots"
    else:
        assert _marks(svg, "part-heel") == _marks(svg, "part-toe") == 2
        assert _marks(_draw("school_socks", height=height, lone="1"), "sock") == 1


def test_long_hosiery_and_trousers_ask_to_lie_side_by_side():
    lone = {h: _draw("school_socks", height=h, lone="1") for h in ("ankle", "knee", "tights")}
    assert {h: _marks(svg, "abreast") for h, svg in lone.items()} == {
        "ankle": 0, "knee": 1, "tights": 1,
    }  # fmt: skip
    assert "abreast" not in _draw("school_socks", height="knee") + _draw(
        "school_socks", height="tights"
    )


def _laid(svg: str) -> list[tuple[float, float, float]]:
    uses = re.findall(
        r'<use class="pack-copy"[^>]*translate\(([-\d.]+) ([-\d.]+)\) scale\(([\d.]+)\)', svg
    )
    return [(float(x), float(y), float(k)) for x, y, k in uses]


def test_items_side_by_side_are_one_size_on_one_line_a_pitch_apart():
    item = '<path d="M100,100 L140,100 L140,200 L100,200 Z" fill="#123456"/>'
    body = "".join(pack_copies.abreast(1.5, [item]))
    svg = pack_copies.layout(body, [body], 3, "#123456", "u", "school_trousers")
    laid = _laid(svg)
    assert len(laid) == 3 and {k for _, _, k in laid} == {1.0} and len({y for _, y, _ in laid}) == 1
    xs = [x for x, _, _ in laid]
    assert xs == sorted(xs, reverse=True), "the leftmost is laid last, on top"
    assert xs[0] - xs[1] == xs[1] - xs[2] == pytest.approx(60)
    assert (xs[1] + 120, laid[0][1] + 150) == pytest.approx((200, 195)), "centered on the area"
    plain = pack_copies.layout(item, [item], 3, "#123456", "u", "school_trousers")
    assert len({k for _, _, k in _laid(plain)}) == 3, "any other pack keeps its file"


def test_a_pack_that_fans_does_so_unless_its_item_lies_beside_the_next():
    fill = kit.Fill("solid", GREY)
    ankle = kit.render("school_socks", fill, params={"height": "ankle"}, copies=5)
    knee = kit.render("school_socks", fill, params={"height": "knee"}, copies=5)
    assert ankle.count('class="pack-edge"') == 5 and "pack-edge" not in knee
    assert len(_laid(knee)) == 5
    turns = pack_copies.turns(7, pack_copies.FANS["school_socks"])
    assert max(turns) - min(turns) == 64


def test_the_smallest_age_is_drawn_nearly_as_large_as_the_oldest():
    assert school.SHAPES
    for shape in school.SHAPES:
        assert size_ladder.BOTTOMS[shape] == 0.88
