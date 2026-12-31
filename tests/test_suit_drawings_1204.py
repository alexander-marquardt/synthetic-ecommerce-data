"""What each suit's drawing shows, piece by piece (#1204).

These draw straight from :mod:`kit_suits`, :mod:`kit_suit_sets` and :mod:`kit_formal_accessories`
and read the elements: no build, so each defect planted in the drawing modules is judged in
seconds. ``tests/test_suits_fill_1204.py`` measures the built catalog's pictures."""

from __future__ import annotations

import itertools
import re
from typing import Any

import pytest

from synthetic_ecommerce_data.domains.retail import (
    details,
    kit,
    kit_formal_accessories,
    kit_suit_sets,
    kit_suits,
    sheet_extent,
    suit_looks,
    textured_looks,
)
from synthetic_ecommerce_data.domains.retail import kit_suit_parts as parts

GREY, BLACK, WHITE, RED = "#9a9a9a", "#2a2a2e", "#ffffff", "#c8322b"
SHAPES: dict[str, Any] = kit_suits.SHAPES | kit_suit_sets.SHAPES | kit_formal_accessories.SHAPES
#: Every shape with each value of its params.
CASES = [
    *[("suit_jacket", {"fit": f, "lapel": lp, "buttons": b}) for f, lp, b in itertools.product(
        kit_suits.FITS, kit_suits.LAPELS, ("2", "3"))],
    *[("suit_trousers", {"fit": f}) for f in kit_suits.FITS],
    *[("waistcoat", {"fit": f, "buttons": b}) for f, b in itertools.product(
        kit_suits.FITS, kit_suits.BUTTON_COUNTS)],
    *[("dinner_suit", {"fit": f, "lapel": lp}) for f, lp in itertools.product(
        kit_suits.FITS, ("peak", "shawl"))],
    *[("trouser_suit", {"jacket": j, "fit": f}) for j, f in itertools.product(
        kit_suit_sets.STYLES, kit_suits.WOMENS_LEGS)],
    *[("boys_suit", {"pieces": n, "fit": f}) for n, f in itertools.product(
        "23", ("slim", "regular"))],
    *[("formal_accessory", {"item": i}) for i in kit_formal_accessories.DRAWN],
]  # fmt: skip


def _draw(shape: str, color: str = GREY, detail: Any = None, **params: Any) -> str:
    fill = kit.Fill("solid", color, detail=detail)
    return "".join(SHAPES[shape](color, fill, None, **params))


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


def _box(svg: str, color: str | None = None) -> tuple[float, float, float, float]:
    """The box of the paths, or of those painted ``color``."""
    placed = [p for p in details._flat([svg]) if color is None or f'fill="{color}"' in p[3]]
    box = details._bbox(placed)
    assert box
    return box


def _size(box: tuple[float, float, float, float]) -> tuple[float, float]:
    return box[2] - box[0], box[3] - box[1]


@pytest.mark.parametrize(("shape", "params"), CASES, ids=str)
def test_every_drawing_stays_on_the_sheet(shape, params):
    svg = kit.render(shape, kit.Fill("solid", GREY), params=params)
    x0, y0, x1, y1 = sheet_extent.reach(svg) or (-1, -1, 401, 401)
    assert min(x0, y0) >= 0 and max(x1, y1) <= kit.SIZE
    x0, y0, x1, y1 = _box(_draw(shape, **params), GREY)
    assert min(x0, y0) >= 15 and max(x1, y1) <= 385, "clear of the frame"


# --- the cloth ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("attrs", "params", "want"),
    [
        ({"material": "Herringbone"}, {}, "herringbone"),
        ({"material": "Tweed Look"}, {}, "tweed"),
        ({"material": "Wool blend"}, {}, "worsted"),
        ({"material": "Wool blend", "finish": "Textured"}, {}, "basket"),
        ({"fabric": "Velvet"}, {}, "velvet"),
        ({"fabric": "Linen"}, {}, "linen"),
        ({"material": "Knitted"}, {"item": "tie"}, "knit"),
        ({"material": "Polyester"}, {"item": "tie"}, "silk"),
        ({"material": "Polyester"}, {"item": "braces"}, "worsted"),
        ({"material": "Wool"}, {"item": "bow_tie"}, "worsted"),
        ({}, {}, "worsted"),
    ],
)
def test_the_cloth_is_read_from_the_record(attrs, params, want):
    rec = {
        "product_type": "Suit Jacket",
        "attributes": [{"key": k, "value": v} for k, v in attrs.items()],
        "drawing": {"shape": "suit_jacket", "params": params},
    }
    assert suit_looks.params(rec) == textured_looks.params(rec) == {"cloth": want}


def test_a_shape_that_is_no_tailoring_has_no_cloth():
    rec = {"product_type": "Mug", "attributes": [], "drawing": {"shape": "mug"}}
    assert suit_looks.params(rec) == {}


def test_every_cloth_a_record_can_name_is_woven_and_every_weave_can_be_named():
    named = {drawn for _, drawn in suit_looks.CLOTHS} | {suit_looks.PLAIN}
    assert named == set(parts.CLOTHS)
    assert set(suit_looks.SHAPES) == set(SHAPES)


@pytest.mark.parametrize("cloth", parts.CLOTHS)
def test_each_cloth_is_laid_over_every_shape_and_defined_once(cloth):
    assert len(SHAPES) == 7
    for shape in SHAPES:
        svg = _draw(shape, cloth=cloth)
        assert svg.count(f'<pattern id="suit-{cloth}"') == 1, shape
        assert svg.count(f'fill="url(#suit-{cloth})"') >= 2, shape
        used = set(re.findall(r'fill="url\(#([^)]*)\)"', svg))
        assert used and used <= set(re.findall(r' id="([^"]*)"', svg)), shape


def test_a_dark_cloth_is_edged_with_light_and_a_pale_one_is_not():
    light = parts.seam(BLACK, 0.5)
    assert _draw("suit_jacket", BLACK).count(f'stroke="{light}"') >= 8
    pale = _draw("suit_jacket", WHITE)
    assert parts.seam(WHITE) < WHITE and parts.seam(BLACK) > BLACK
    assert pale.count(f'stroke="{kit.INK}"') >= 8
    assert not parts.is_dark(WHITE) and parts.is_dark(BLACK)
    assert parts.horn(WHITE) < WHITE and parts.horn(BLACK) > BLACK


def test_a_lay_puts_centimeters_on_the_sheet():
    lay = parts.Lay(100, 10, 2)
    assert lay.d("M1,2 Q-3,4 5,6 Z") == "M102.0,14.0 Q94.0,18.0 110.0,22.0 Z"
    assert lay.d("M1,2", flip=True) == "M98.0,14.0"
    assert lay.poly([(0, 0), (1, 1)]) == "M100.0,10.0 L102.0,12.0 Z"
    assert lay.run([(0, 0), (1, 1)]) == "M100.0,10.0 L102.0,12.0"
    assert ' d="M102.6,13.8"' in parts.shade_under(lay, "M1,1")


@pytest.mark.parametrize(("shape", "params"), CASES, ids=str)
def test_every_path_starts_where_it_is_put(shape, params):
    drawn = re.findall(r' d="([^"]*)"', _draw(shape, **params))
    assert len(drawn) > 10
    assert all(d.startswith("M") and "None" not in d for d in drawn)


@pytest.mark.parametrize(
    ("shape", "params", "arms"),
    [("suit_jacket", {}, 2), ("waistcoat", {}, 0), ("suit_trousers", {}, 0),
     ("formal_accessory", {"item": "bow_tie"}, 1), ("formal_accessory", {"item": "tie"}, 0)],
)  # fmt: skip
def test_only_a_sleeve_and_a_knot_are_lit_as_round(shape, params, arms):
    assert _draw(shape, cloth="twill", **params).count('fill="url(#arm-twill)"') == arms


# --- the jacket -----------------------------------------------------------------------------


@pytest.mark.parametrize("fit", kit_suits.FITS)
def test_a_jacket_keeps_a_jackets_proportions(fit):
    svg = _draw("suit_jacket", fit=fit)
    wide, high = _size(_box(_group(svg, "panel", 0) + _group(svg, "panel", 1), GREY))
    assert 1.25 <= high / wide <= 1.6, "longer than it is wide"
    whole = _box(svg, GREY)
    assert _size(whole)[0] > 1.25 * wide, "its sleeves hang clear of the body"


def test_each_lapel_is_its_own_cut():
    tips = {}
    assert len(kit_suits.LAPELS) == 3
    for lapel in kit_suits.LAPELS:
        right = _group(_draw("suit_jacket", lapel=lapel), f"lapel-{lapel}", 1)
        tips[lapel] = _box(right, GREY)
        # a shawl is one roll; a notch and a peak are a lapel under a collar
        assert right.count(f'fill="{GREY}"') == (1 if lapel == "shawl" else 2)
    assert tips["peak"][2] > tips["notch"][2] > tips["shawl"][2]


@pytest.mark.parametrize(("style", "count"), [("single", 2), ("double", 4), ("collarless", 4)])
def test_a_jacket_fastens_with_its_own_buttons(style, count):
    own = _group(_draw("trouser_suit", jacket=style), f"jacket-{style}")
    assert _marks(own, "button") == count
    columns = {round(float(x)) for x in re.findall(r'<circle class="button" cx="([\d.]+)"', own)}
    assert len(columns) == (2 if style == "double" else 1)
    assert _marks(own, "cuff-button") == 8
    assert _marks(own, "neck-facing") == (2 if style == "collarless" else 0)


@pytest.mark.parametrize("shape", ["suit_jacket", "waistcoat"])
def test_each_side_of_a_garment_has_its_own_hip_pocket(shape):
    svg = _draw(shape)
    assert _marks(svg, "pocket") == 2
    sides = sorted(_box(_group(svg, "pocket", n), GREY)[::2] for n in (0, 1))
    assert sides[0][1] < 200 < sides[1][0]
    assert _marks(svg, "welt") == (1 if shape == "suit_jacket" else 0)


def _dots(svg: str, cls: str) -> list[tuple[float, float]]:
    found = re.findall(rf'<circle class="{cls}" cx="([\d.]+)" cy="([\d.]+)"', svg)
    return [(float(x), float(y)) for x, y in found]


def test_the_cuff_buttons_run_up_the_edge_of_each_sleeve():
    dots = _dots(_draw("suit_jacket"), "cuff-button")
    left, right = ([d for d in dots if (d[0] > 200) == side] for side in (False, True))
    assert len(left) == len(right) == 4
    for sleeve in (left, right):
        low, high = max(sleeve, key=lambda d: d[1]), min(sleeve, key=lambda d: d[1])
        assert abs(low[0] - 200) > abs(high[0] - 200), "a sleeve hangs outward"


@pytest.mark.parametrize("count", ["2", "3"])
def test_a_suit_jacket_has_the_buttons_its_record_states(count):
    assert _marks(_draw("suit_jacket", buttons=count), "button") == int(count)


def _front(svg: str) -> str:
    """The outline of the front that lies on top, the one with the buttonholes."""
    return str(re.findall(rf' d="([^"]*)" fill="{GREY}"', _group(svg, "panel", 1))[0])


def test_a_double_breasted_front_is_square_at_the_foot_and_a_single_one_cut_away():
    def inner_edge(style: str) -> float:
        points = details._coords(
            _front(_group(_draw("trouser_suit", jacket=style), f"jacket-{style}"))
        )
        left, foot = min(x for x, _ in points), max(y for _, y in points)
        return foot - max(y for x, y in points if x < left + 0.2)

    assert inner_edge("double") < 5
    assert inner_edge("single") > 20


def test_only_a_collarless_front_is_cut_round_at_the_neck():
    round_ = {
        name: "Q6,9.6" in kit_suits._panel(kit_suits.WOMENS, front, False)
        for name, front in kit_suits.FRONTS.items()
    }
    assert [name for name, cut in round_.items() if cut] == ["collarless"]


@pytest.mark.parametrize(("shape", "under", "over"), [("suit_jacket", 0, 1), ("waistcoat", 1, 2)])
def test_only_the_front_on_top_has_a_stitched_edge_and_throws_a_shade(shape, under, over):
    svg = _draw(shape)
    stitched = [_group(svg, "panel", n).count("stroke-dasharray") for n in (0, 1)]
    assert stitched == [under, over]
    first = [re.findall(r"<path [^>]*>", _group(svg, "panel", n))[0] for n in (0, 1)]
    assert [f'fill="{GREY}"' in path for path in first] == [True, False]


# --- the trousers ---------------------------------------------------------------------------


@pytest.mark.parametrize("fit", kit_suits.WOMENS_LEGS)
def test_trousers_at_full_length_are_long_and_narrow(fit):
    svg = _group(_draw("trouser_suit", fit=fit), f"legfit-{fit}")
    wide, high = _size(_box(svg, GREY))
    assert high / wide >= (1.6 if fit == "wide" else 2.0), (fit, high / wide)
    assert _marks(svg, "belt-loop") == 4
    assert _marks(svg, "waist-button") == 1


def test_the_belt_loops_are_on_both_sides_and_only_dress_trousers_have_a_braid():
    svg = _draw("suit_trousers")
    loops = sorted(_box(_group(svg, "belt-loop", n), GREY)[0] for n in range(4))
    assert loops[1] < _dots(svg, "waist-button")[0][0] < loops[2]
    assert len(set(loops)) == 4
    for shape in ("trouser_suit", "boys_suit", "suit_trousers"):
        assert kit_suits.SATIN not in _draw(shape)


def test_the_shade_lies_on_the_right_of_each_crease():
    cut, lay = kit_suits.leg(20, 18), parts.Lay(200, 0, 1)
    for side, far in ((-1, 200.0), (1, 200 + parts.curve(cut.outer, 40))):
        shade, *_ = kit_suits._pressed(lay, GREY, cut, side, (18, 107))
        xs = [x for x, _ in details._coords(re.findall(r' d="([^"]*)"', shade)[0])]
        assert min(xs) >= 200 + min(side * cut.crease(v) for v in range(12, 108)) - 0.2
        assert max(xs) == pytest.approx(far, abs=2)


def test_the_front_shades_the_legs_only_where_they_come_out():
    front = [(10.0, 0.0), (21.0, 50.0), (22.0, 70.0), (5.0, 90.0)]
    behind = [(10.0, 10.0), (25.0, 60.0), (40.0, 20.0)]
    assert kit_suits._cast(front, behind) == [(23.8, 70.0)]


def test_a_wider_leg_is_drawn_wider():
    slim, tailored, regular = (kit_suits.leg(*kit_suits.LEGS[f]) for f in kit_suits.FITS)
    for low, high in ((slim, tailored), (tailored, regular)):
        for v in (60, 90, 107):
            assert parts.curve(low.outer, v) < parts.curve(high.outer, v)


def test_folded_trousers_show_both_hems_beside_the_seat():
    svg = _draw("suit_trousers", detail=("cuffs", RED))
    body = _box(_group(svg, "fit-regular"), GREY)
    cuffs = [p for p in details._flat([svg]) if ' class="part-cuffs"' in p[3]]
    assert len(cuffs) == 2
    waist = _box("".join(_group(svg, "belt-loop", n) for n in range(4)))
    for cuff in cuffs:
        box = details._bbox([cuff])
        assert box and box[0] > waist[2], "clear of the front"
        assert box[1] > body[1] and box[2] <= body[2] + 1


def test_the_fold_keeps_the_length_of_the_leg():
    over = kit_suits._over((10.0, 107.0))
    assert kit_suits._past((10.0, 107.0)) == pytest.approx(-kit_suits._past(over))
    assert kit_suits._past((0.0, kit_suits.FOLD[0])) == 0
    twice = kit_suits._over(over)
    assert twice == pytest.approx((10.0, 107.0))
    half = kit_suits._half(kit_suits.leg(20, 18), 1)
    kept, turned = (kit_suits._side_of_fold(half, below=b) for b in (False, True))
    assert kept and turned
    assert max(kit_suits._past(p) for p in kept) < 1e-6
    assert min(kit_suits._past(p) for p in turned) > -1e-6
    cut = kit_suits.leg(20, 18)
    at = {side: kit_suits._fold_at(cut, side) for side in (-1, 1)}
    assert set(at) == {-1, 1}
    for side, v in at.items():
        assert kit_suits._past((side * cut.crease(v), v)) == pytest.approx(0, abs=1e-3)
    assert at[-1] < at[1], "the fold leans down to the right"


# --- the waistcoat, the dinner suit and the sets --------------------------------------------


@pytest.mark.parametrize("count", kit_suits.BUTTON_COUNTS)
def test_a_waistcoat_has_its_buttons_two_welts_and_two_points(count):
    svg = _draw("waistcoat", buttons=count)
    assert _marks(svg, "button") == int(count)
    assert _marks(svg, "pocket") == 2
    wide, high = _size(_box(svg, GREY))
    assert 1.15 <= high / wide <= 1.5
    rows = [float(y) for y in re.findall(r'<circle class="button" [^>]*cy="([\d.]+)"', svg)]
    gaps = {round(b - a, 1) for a, b in itertools.pairwise(rows)}
    assert max(gaps) - min(gaps) <= 0.11, "evenly spaced"


def test_a_dinner_suit_has_satin_lapels_jetted_pockets_one_button_and_a_braid():
    svg = _draw("dinner_suit", WHITE, lapel="peak")
    satin = f'fill="{kit_suits.SATIN}"'
    for side in (0, 1):
        assert _group(svg, "lapel-peak", side).count(satin) == 2
        assert satin in _group(svg, "pocket", side)
    assert _marks(svg, "button") == 1
    assert _group(svg, "side-stripe").count(satin) == 2
    assert satin not in _draw("suit_jacket", WHITE)


@pytest.mark.parametrize("pieces", ["2", "3"])
def test_a_boys_suit_is_drawn_at_one_scale(pieces):
    svg = _draw("boys_suit", pieces=pieces)
    assert _marks(svg, "piece") == int(pieces)
    legs, top = (_size(_box(_group(svg, "piece", n), GREY)) for n in (0, 1))
    assert 1.25 <= legs[1] / top[1] <= 1.55, "trousers are longer than the jacket"
    if pieces == "3":
        vest = _size(_box(_group(svg, "piece", 2), GREY))
        assert _marks(_group(svg, "piece", 2), "button") == 5
        assert 0.75 <= vest[1] / top[1] < 1, "a waistcoat is shorter than its jacket"


@pytest.mark.parametrize("shape", ["trouser_suit", "boys_suit", "dinner_suit"])
def test_a_sets_cuffs_are_at_the_foot_of_the_trousers(shape):
    svg = _draw(shape, detail=("cuffs", RED))
    cuffs = _box("".join(re.findall(r'<path [^>]*class="part-cuffs"/>', svg)))
    whole = _box(svg, GREY)
    assert cuffs[3] == pytest.approx(whole[3], abs=1)
    assert cuffs[1] > whole[1] + 0.9 * (whole[3] - whole[1])
    assert "part-cuffs" not in _draw(shape)


@pytest.mark.parametrize("shape", ["suit_jacket", "waistcoat"])
def test_a_named_hem_is_the_foot_of_both_fronts(shape):
    svg = _draw(shape, detail=("hem", RED))
    band = _box("".join(re.findall(r'<path [^>]*class="part-hem"/>', svg)))
    fronts = _box(_group(svg, "panel", 0) + _group(svg, "panel", 1), GREY)
    assert band[3] == pytest.approx(fronts[3], abs=1.5)
    assert band[0] == pytest.approx(fronts[0], abs=6) and band[2] == pytest.approx(fronts[2], abs=6)
    assert band[1] > fronts[1] + 0.75 * (fronts[3] - fronts[1])
    assert "part-hem" not in _draw(shape)


def test_a_named_waistband_is_at_the_top():
    svg = _draw("suit_trousers", detail=("waistband", RED))
    band = _box("".join(re.findall(r'<path [^>]*class="part-waistband"/>', svg)))
    whole = _box(svg, GREY)
    assert band[3] < whole[1] + 0.15 * (whole[3] - whole[1])


# --- the accessories ------------------------------------------------------------------------


def test_a_tie_ends_in_a_point_and_a_knitted_one_square():
    def foot(cloth: str) -> int:
        """How many corners of the tie lie at its foot."""
        d = re.search(rf'<path d="([^"]*)" fill="{GREY}"', _draw("formal_accessory", cloth=cloth))
        assert d
        ys = [y for _, y in details._coords(d.group(1))]
        return ys.count(max(ys))

    assert foot("silk") == 1
    assert foot("knit") == 2


def test_a_striped_tie_is_striped_on_the_slant():
    fill = kit.Fill("stripe", GREY, RED)
    svg = "".join(kit_formal_accessories.formal_accessory("url(#x)", fill, None, "tie"))
    assert svg.count('fill="url(#tie-stripe)"') == 2, "on the roll and on the blade"
    assert f'stroke="{RED}"' in svg and "url(#x)" not in svg
    assert "tie-stripe" not in _draw("formal_accessory", item="tie")


def test_braces_have_three_clips_two_slides_and_a_leather_back():
    svg = _draw("formal_accessory", item="braces")
    assert _marks(svg, "slide") == 2
    assert _group(svg, "clips").count(' stroke-dasharray="3 2"') == 3
    assert svg.count(f'fill="{kit_formal_accessories.LEATHER}"') == 1


def test_a_brace_bends_up_at_the_top_and_down_at_the_foot():
    box = _box(_draw("formal_accessory", item="braces"), GREY)
    assert box[1] < 35 and box[3] > 355


@pytest.mark.parametrize("item", ["tie", "cummerbund"])
def test_the_inside_of_a_dark_accessory_is_lighter_and_of_a_pale_one_darker(item):
    share = 0.3 if item == "tie" else 0.16
    dark, pale = (_draw("formal_accessory", c, item=item) for c in (BLACK, WHITE))
    assert f'"{kit._tint(BLACK, share)}"' in dark
    assert f'"{kit._shade(WHITE, 0.3)}"' in pale


def test_the_wings_behind_a_bow_are_in_its_shade():
    svg = _draw("formal_accessory", item="bow_tie")
    cloth = set(re.findall(rf'<path d="([^"]*)" fill="{GREY}"', svg))
    shaded = [d for d in re.findall(r'<path d="([^"]*)" fill="#000000"', svg) if d in cloth]
    assert len(shaded) == 2
    for d in shaded:  # behind, a wing is short of the front one's edge
        xs = [x for x, _ in details._coords(d)]
        assert min(xs) > 30 and max(xs) < 370


def test_each_accessory_is_drawn_as_itself():
    drawn = {i: _draw("formal_accessory", item=i) for i in kit_formal_accessories.DRAWN}
    assert len(set(drawn.values())) == 5
    for item, svg in drawn.items():
        assert _marks(svg, f"item-{item}") == 1
    assert _marks(drawn["bow_tie"], "slide") == 1
    assert _marks(drawn["cummerbund"], "buckle") == _marks(drawn["cummerbund"], "pleats") == 1
    assert _draw("formal_accessory", item="hat") == drawn["tie"], "an unknown item is a tie"
    wide, high = _size(_box(_group(drawn["bow_tie"], "item-bow_tie"), GREY))
    assert wide > high


def test_an_unknown_param_draws_the_usual_garment():
    usual = {
        "suit_jacket": {"fit": "regular", "lapel": "notch", "buttons": "2"},
        "suit_trousers": {"fit": "regular"},
        "waistcoat": {"fit": "regular", "buttons": "5"},
        "dinner_suit": {"fit": "regular", "lapel": "shawl"},
        "trouser_suit": {"jacket": "single", "fit": "straight"},
        "boys_suit": {"pieces": "2", "fit": "regular"},
    }
    assert usual
    for shape, params in usual.items():
        assert _draw(shape, **dict.fromkeys(params, "odd")) == _draw(shape, **params), shape
        assert _draw(shape) == _draw(shape, **params), shape
