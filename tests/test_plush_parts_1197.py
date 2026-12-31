"""The outlines, cloths and skins that soft toys and bath toys are drawn from (#1197).

The toys are drawn here from their modules alone, in every material the scaled build may derive;
``tests/test_soft_bath_toys_fill_1197.py`` holds the pictures of the built records."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    kit,
    kit_bath_toys,
    kit_plush_parts,
    kit_soft_toys,
    sheet_extent,
    textured_looks,
    toy_looks,
)

FLOOR = 0.50


def _drawn(draw, toy: str, material: str, base: str = "#8fb8de") -> str:
    """One toy in one material on a bare sheet, its ground shadow aside."""
    parts = "".join(draw(base, kit.Fill("solid", base), None, toy, material))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400">{parts}</svg>'


#: Every toy with every material the scaled build may derive it in.
SEWN = [(t, c) for t in kit_soft_toys.TOYS for c in kit_plush_parts.CLOTHS.values()]
MOLDED = [(t, s) for t in kit_bath_toys.TOYS for s in ("gloss", "satin", "foam")]


@pytest.mark.parametrize(
    ("draw", "toy", "material"),
    [(kit_soft_toys.soft, *own) for own in SEWN] + [(kit_bath_toys.bath, *own) for own in MOLDED],
    ids=lambda v: v if isinstance(v, str) else "",
)
def test_a_toy_fills_half_the_area_in_every_material_it_may_be_made_in(draw, toy, material):
    svg = _drawn(draw, toy, material)
    got = pf.measure(svg, pf.TURN_AREA)
    assert got.cover >= FLOOR and not got.flat, got
    assert sheet_extent.overrun(svg) == 0


def test_each_material_and_each_toy_draws_a_picture_of_its_own():
    assert len({_drawn(kit_soft_toys.soft, *own) for own in SEWN}) == len(SEWN) == 70
    assert len({_drawn(kit_bath_toys.bath, *own) for own in MOLDED}) == len(MOLDED) == 18


def test_an_outline_mirrors_and_its_pile_stands_out_of_it_on_either_side():
    ring = kit_plush_parts.oval(150, 200, 60, 40)
    for outline in (ring, kit_plush_parts.mirrored(ring)):
        cx = sum(x for x, _ in outline) / len(outline)
        tufts = kit_plush_parts._tufts(outline, 8, 6)
        out = [((x - cx) / 60) ** 2 + ((y - 200) / 40) ** 2 for x, y in tufts]
        assert min(out) > 0.97 and max(out) > 1.15, (min(out), max(out))


def test_a_limb_is_as_wide_as_its_halves_and_round_at_both_ends():
    limb = kit_plush_parts.tube([(100, 100), (150, 100), (200, 100)], 10, 20)
    xs, ys = [x for x, _ in limb], [y for _, y in limb]
    assert (round(min(xs)), round(max(xs))) == (90, 220)
    assert 19 <= (max(ys) - min(ys)) / 2 <= 20.5


def test_marks_on_nearly_black_cloth_are_lighter_than_it_and_on_any_other_darker():
    assert kit_plush_parts._mark_color("#2a2a2e") == kit._tint("#2a2a2e", 0.26)
    assert kit_plush_parts._mark_color("#8fb8de") == kit._shade("#8fb8de", 0.24)
    assert kit_plush_parts.edge("#2a2a2e") != kit._shade("#2a2a2e", 0.52)
    assert kit_plush_parts.edge("#8fb8de") == kit._shade("#8fb8de", 0.52)
    assert (kit_soft_toys._on("#2c477e"), kit_soft_toys._on("#8fb8de")) == ("#f1ece2", "#22252b")


@pytest.mark.parametrize("cloth", kit_plush_parts.CLOTHS.values())
def test_the_marks_of_a_cloth_stay_inside_its_part(cloth):
    part = kit_plush_parts.oval(200, 200, 90, 90)
    marks = kit_plush_parts.sewn(part, "#8fb8de", "#8fb8de", cloth)[1:-1]
    assert len(marks) == 2, "one set in shade, one that catches the light"
    for mark in marks:
        starts = re.findall(r"M([\d.]+),([\d.]+)", mark)
        assert len(starts) > 20
        far = max(((float(x) - 200) ** 2 + (float(y) - 200) ** 2) ** 0.5 for x, y in starts)
        assert far < 92, far


@pytest.mark.parametrize("cloth", kit_plush_parts.CLOTHS.values())
def test_a_part_too_small_for_a_mark_draws_none_of_that_kind(cloth):
    bead = kit_plush_parts.oval(203, 203, 2, 2)
    drawn = kit_plush_parts.sewn(bead, "#8fb8de", "#8fb8de", cloth)
    assert len(drawn) == 2, drawn


def test_foam_has_pores_and_no_window_of_light_and_satin_a_softer_one_than_gloss():
    part = kit_plush_parts.oval(200, 200, 60, 60)
    count = {
        s: len(kit_plush_parts.molded(part, "#fff", "#8fb8de", s))
        for s in ("gloss", "satin", "foam")
    }
    assert count == {"gloss": 2, "satin": 2, "foam": 3}
    shine = {s: kit_plush_parts.shine(1, 1, 1, 1, 0, s) for s in count}
    assert shine["foam"] == ""
    assert 'opacity="0.72"' in shine["gloss"] and 'opacity="0.3"' in shine["satin"]


def test_a_blob_closes_on_itself_and_passes_through_its_points():
    points = [(100.0, 100.0), (200.0, 80.0), (260.0, 200.0), (120.0, 240.0)]
    ring = kit_plush_parts.blob(*points)
    assert set(points) <= set(ring)
    steps = [
        ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for a, b in kit_plush_parts._sides(ring)
    ]
    assert max(steps) < 40, "no straight cut from its last point to its first"


def test_a_line_crosses_a_ring_in_two_spans_and_an_oval_in_one():
    cup = [
        (0.0, 0.0),
        (30.0, 0.0),
        (30.0, 10.0),
        (10.0, 10.0),
        (10.0, 40.0),
        (30.0, 40.0),
        (30.0, 50.0),
        (0.0, 50.0),
    ]
    assert kit_plush_parts._spans(cup, 20) == [(0, 10), (40, 50)]
    assert kit_plush_parts._spans(cup, 5) == [(0, 50)]
    assert kit_plush_parts._spans(cup, 99) == []


def test_only_the_largest_nesting_cup_takes_the_records_own_fill():
    fill = kit.Fill("solid", "#8fb8de")
    svg = "".join(kit_bath_toys.bath("url(#fill-p)", fill, None, "cups", "gloss"))
    cups = svg.split('class="cup"')[1:]
    assert [cup.count("url(#fill-p)") for cup in cups] == [2, 0, 0, 0]


def test_the_three_cups_of_the_whale_differ_by_their_spout_holes_and_waves():
    cups = _drawn(kit_bath_toys.bath, "whale and cups", "gloss").split('class="cup"')[1:]
    waves = [cup.count("t26,0") for cup in cups]
    holes = [cup.count("<circle") for cup in cups]
    paths = [cup.count("<path") for cup in cups]
    assert (waves, holes) == ([2, 0, 1], [0, 9, 5])
    assert paths == [8, 4, 5], "a spout is one more molded part"


def test_only_the_nervous_dinosaur_has_a_brow_and_only_the_sleep_owl_closes_its_eyes():
    def lines(toy: str) -> int:
        return _drawn(kit_soft_toys.soft, toy, "cotton").count("<path")

    assert lines("nervous dinosaur") == lines("big-foot dinosaur") + 1
    #: The pale ground of an embroidered eye, which a closed one has not.
    eye = 'fill="#f4efe4"/>'
    assert _drawn(kit_soft_toys.soft, "owl", "cotton").count(eye) == 2
    assert _drawn(kit_soft_toys.soft, "sleep owl", "cotton").count(eye) == 0


def test_a_toy_too_wide_for_its_area_is_drawn_smaller_about_its_foot():
    whole = _drawn(kit_soft_toys.soft, "cat", "plush")
    small = _drawn(kit_soft_toys.soft, "lion", "plush")
    assert "scale(" not in whole
    assert '<g transform="translate(14 24.78) scale(0.93)">' in small


def test_felt_is_stitched_on_unless_it_is_too_small():
    piece = kit_plush_parts.oval(200, 200, 30, 20)
    assert "stroke-dasharray" in "".join(kit_plush_parts.felt(piece, "#e8963a"))
    assert "stroke-dasharray" not in "".join(kit_plush_parts.felt(piece, "#e8963a", stitched=False))


#: Each toy -> the lines of stitches on it. Its large pieces of felt (a wing, a mane, a back plate)
#: are sewn on with one; a nose, a cheek, an inner ear, a horn or a spot is too small to show it.
STITCHES = {
    "cat": 0, "ghost cat": 0, "lion": 1, "beast": 0,
    "owl": 11, "sleep owl": 6, "small bird": 5, "duckling": 4, "seagull": 4,
    "whale": 0, "big-foot dinosaur": 10, "nervous dinosaur": 10,
    "long-neck dinosaur": 2, "star": 0,
}  # fmt: skip


def test_only_the_large_pieces_of_felt_on_a_toy_show_stitches():
    drawn = {toy: _drawn(kit_soft_toys.soft, toy, "plush") for toy in kit_soft_toys.TOYS}
    assert {toy: svg.count('stroke-dasharray="7 5"') for toy, svg in drawn.items()} == STITCHES


def test_the_toy_and_its_material_are_read_from_the_record():
    def read(ptype: str, shape: str, title: str, *made: str) -> dict[str, str]:
        facts = [{"key": "line", "value": "Foam"}, *({"key": "fabric", "value": m} for m in made)]
        return toy_looks.params(
            {
                "product_type": ptype,
                "title": title,
                "drawing": {"shape": shape},
                "attributes": facts,
            }
        )

    assert read("Soft Toy", "bird", "Knitted Owl", "Knitted") == {"toy": "owl", "cloth": "knit"}
    assert read("Soft Toy", "bird", "Bird") == {"toy": "small bird", "cloth": "plush"}
    assert read("Bath Toy", "bird", "Bath Duck", "Tin", "Silicone", "Foam") == {
        "toy": "duck",
        "skin": "satin",
    }
    assert read("Bath Toy", "whale", "Whale Bath Set") == {"toy": "whale and cups", "skin": "gloss"}
    assert read("Toy Figure", "bird", "Rubber Bird Figure") == {}
    assert read("Soft Toy", "car", "Plush Car") == {}


def test_a_look_is_the_toys_type_and_names_its_drawing():
    rec = {"product_type": "Bath Toy", "title": "Bath Duck", "drawing": {"shape": "bird"}}
    assert textured_looks.look(rec) == "bath toy"
    assert textured_looks.params(rec) == {"look": "bath toy", "toy": "duck", "skin": "gloss"}
    assert textured_looks.drawing(textured_looks.params(rec)) is kit_bath_toys.bath
    assert textured_looks.drawing({"look": "soft toy"}) is kit_soft_toys.soft
    figure = rec | {"product_type": "Toy Figure"}
    assert textured_looks.look(figure) is None and textured_looks.params(figure) == {}
    assert textured_looks.drawing({}) is None


def test_every_toy_a_title_can_name_has_a_drawing():
    assert len(toy_looks.TOYS) == 9
    for (ptype, _), rows in toy_looks.TOYS.items():
        toys = kit_soft_toys.TOYS if ptype == "Soft Toy" else kit_bath_toys.TOYS
        assert rows and rows[-1][0] == "" and {toy for _, toy in rows} <= set(toys), ptype


def test_each_cloth_has_marks_of_its_own_kind_and_more_shade_than_light():
    part = kit_plush_parts.oval(200, 200, 90, 90)
    #: What one mark of the cloth is written with: a brushed hair, a V, a rib and a cross thread.
    kinds = {"plush": " q", "fur": " q", "knit": " l", "cord": " L", "cotton": " v"}
    for cloth, sign in kinds.items():
        shade, light = kit_plush_parts.sewn(part, "#8fb8de", "#8fb8de", cloth)[1:-1]
        assert sign in shade.split('"')[1], cloth
        if sign == " q":
            assert shade.count("M") > 1.5 * light.count("M"), cloth


def test_a_tummy_is_short_in_the_pile_on_a_fur_toy_and_in_the_toys_cloth_on_any_other():
    part = kit_plush_parts.oval(200, 200, 60, 60)

    def patch(cloth: str) -> list[str]:
        return kit_soft_toys._Cloth("#8fb8de", "#8fb8de", cloth).patch(part)

    assert patch("fur") == patch("plush")
    assert patch("knit") != patch("plush")


def test_the_star_has_one_seam_to_each_of_its_five_valleys():
    star = kit_soft_toys.star(kit_soft_toys._Cloth("#8fb8de", "#8fb8de", "cotton"))
    seams = next(el for el in star if 'stroke-width="2.4"' in el)
    assert seams.split('"')[1].count("M") == 5
