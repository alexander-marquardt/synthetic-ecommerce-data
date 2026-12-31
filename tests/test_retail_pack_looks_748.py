"""Two beauty products of different lines draw different packs, and a product keeps one (gen#748).

A foundation, a face cream, a moisturiser, a bath salt and a perfume each drew one pack, so a page
of separate products read as a grouping failure. These tests read what the release draws: a SKU's
image with its colors and words taken out is the picture a line owns.

The body, bath, face and fragrance bottles of gen#1196 are held here too, by their parts: what
``care_looks`` picks, and what ``kit_care_bottles``, ``kit_scent_bottles`` and ``kit_care_parts``
draw for it. Their fill is held in ``tests/test_personal_care_fill_1207.py``.
"""

from __future__ import annotations

import copy
import re
from typing import Any

import pytest

from synthetic_ecommerce_data.domains.retail import (
    care_looks,
    export,
    image_release,
    kit,
    kit_care_bottles,
    kit_care_parts,
    kit_home,
    kit_packs,
    kit_scent_bottles,
    lipstick_looks,
    pack_looks,
    scale,
    shades,
    sheet_extent,
    textured_looks,
)
from synthetic_ecommerce_data.domains.retail.line_grammar_families.beauty import LEADS

TEMPLATES = {
    "Foundation": "BEA-FNDFTH",
    "Face Cream": "PLT-FCDAYC",
    "Moisturiser": "BEA-TNTMST",
    "Bath Salts": "BRD-BSLLAV",
    "Perfume": "BRD-PERJAS",
}
RECORDS = {r["product_id"]: r for r in scale.templates()}
KINDS = sorted(TEMPLATES)


def _product(kind: str, line: str | None = "Renew 2", title: str = "A Pack") -> dict:
    """A copy of ``kind``'s template on ``line``, under ``title``."""
    rec = copy.deepcopy(RECORDS[TEMPLATES[kind]])
    rec["product_line"], rec["title"] = line, title
    return rec


def _outline(rec: dict, sku: dict) -> str:
    """What ``sku``'s image draws, with its colors, its words, its size and its ids gone."""
    svg = image_release.render(rec, sku, styled=False).decode().replace(rec["product_id"], "ID")
    svg = re.sub(r"<(text|title)\b.*?</\1>", "", svg, flags=re.S)
    svg = re.sub(r'<g class="pack"[^>]*>|(?<=/>)(?:</g>)+', "", svg)
    svg = re.sub(r'<ellipse class="ground"[^>]*/>', "", svg)  # it grows with the pack's size
    return re.sub(r"#[0-9a-fA-F]{3,8}\b", "", svg)


def _spec(rec: dict) -> dict:
    return export.drawing_spec(rec, rec["skus"][0]).get("params", {})


@pytest.mark.parametrize("kind", KINDS)
def test_two_lines_of_a_kind_draw_two_outlines(kind: str) -> None:
    one, other = _product(kind, "Renew 2"), _product(kind, "Radiance Pro 7")
    assert _outline(one, one["skus"][0]) != _outline(other, other["skus"][0])


@pytest.mark.parametrize("kind", KINDS)
def test_two_titles_with_no_model_draw_two_outlines(kind: str) -> None:
    one, other = _product(kind, None, "Rose Veil"), _product(kind, None, "Night Harbor")
    assert _outline(one, one["skus"][0]) != _outline(other, other["skus"][0])


@pytest.mark.parametrize("kind", KINDS)
def test_every_model_of_the_grammar_has_a_look_of_its_own(kind: str) -> None:
    assert len({str(_spec(_product(kind, line))) for line in LEADS}) == len(LEADS)


def test_a_foundations_shades_share_one_pack() -> None:
    rec = _product("Foundation")
    assert len(rec["skus"]) == 40
    assert len({_outline(rec, s) for s in rec["skus"]}) == 1
    top = f'fill="{_spec(rec)["top_color"]}"'
    assert all(top in image_release.render(rec, s).decode() for s in rec["skus"])


def test_a_foundations_top_is_no_shade_of_its_range() -> None:
    rec = _product("Foundation")
    range_of_shades = {c["hex"].lower() for c in rec["color_options"]}
    assert rec["product_type"] in shades.SOLD_BY_SHADE
    assert range_of_shades and not range_of_shades & {c.lower() for c in pack_looks.CASE_COLORS}


def test_a_kind_outside_the_table_has_no_look() -> None:
    rec = copy.deepcopy(next(r for r in RECORDS.values() if r["product_type"] == "Hand Wash"))
    assert rec["drawing"]["shape"] == "bottle"
    assert pack_looks.params(rec) == {}


def test_a_kind_drawn_as_another_shape_has_no_look() -> None:
    rec = _product("Foundation")
    rec["drawing"]["shape"] = "lipstick"
    assert pack_looks.params(rec) == {}


def test_the_kinds_are_the_families_of_their_shapes() -> None:
    assert sorted(pack_looks.KINDS) == KINDS
    assert set(pack_looks.KINDS.values()) == set(kit_packs.FAMILIES)
    assert set(pack_looks.BASES) == set(KINDS)


@pytest.mark.parametrize("kind", KINDS)
def test_a_look_names_every_choice_from_the_kinds_family(kind: str) -> None:
    choices = pack_looks.choices(kind)
    look = pack_looks.params(_product(kind))
    assert set(look) == set(choices)
    assert all(look[name] in options for name, options in choices.items())


@pytest.mark.parametrize("kind", KINDS)
def test_the_kinds_looks_have_room_for_every_place(kind: str) -> None:
    room = 1
    for options in pack_looks.choices(kind).values():
        room *= len(options)
    assert lipstick_looks.MODELS < pack_looks.PRIME < room


@pytest.mark.parametrize("kind", KINDS)
def test_each_model_lands_on_its_own_place(kind: str) -> None:
    base, start = pack_looks.BASES[kind]
    places = {pow(base, start + n, pack_looks.PRIME) for n in range(lipstick_looks.MODELS)}
    assert len(places) == lipstick_looks.MODELS


def test_a_kind_reads_its_own_base() -> None:
    a, b = pack_looks.place("Foundation", "Renew 2"), pack_looks.place("Perfume", "Renew 2")
    assert a != b


FILL = kit.Fill("solid", "#e3bfa0", "#333333")
LOOK = {"top_color": "#123456", "emblem": "dot", "trim": "#654321"}


def _drawn(shape: str, label: str | None = "Word", **look: str) -> str:
    return kit.render(shape, FILL, label, params=LOOK | look)


@pytest.mark.parametrize(
    ("shape", "form", "top"),
    [(s, f, t) for s, fam in kit_packs.FAMILIES.items() for f in fam.forms for t in fam.tops],
)
def test_every_pack_fits_the_sheet_and_prints_its_label(shape: str, form: str, top: str) -> None:
    svg = _drawn(shape, form=form, top=top)
    assert sheet_extent.overrun(svg, 400.0) == 0
    assert ">Word<" in svg
    assert 'fill="#123456"' in svg


@pytest.mark.parametrize("shape", sorted(kit_packs.FAMILIES))
def test_each_form_and_each_top_draws_an_outline_of_its_own(shape: str) -> None:
    family = kit_packs.FAMILIES[shape]
    form, top = next(iter(family.forms)), next(iter(family.tops))
    assert len({_drawn(shape, form=f, top=top) for f in family.forms}) == len(family.forms) >= 6
    assert len({_drawn(shape, form=form, top=t) for t in family.tops}) == len(family.tops) >= 6


@pytest.mark.parametrize("top", sorted(kit_packs.NECK_TOPS))
def test_every_neck_top_draws_its_color_and_the_trim_where_it_has_one(top: str) -> None:
    drawn = "".join(kit_packs.NECK_TOPS[top](94, 24, "#123456", "#654321"))
    assert 'fill="#123456"' in drawn
    assert ('fill="#654321"' in drawn) == (top in ("tall", "ball", "pump", "dropper"))


@pytest.mark.parametrize("top", sorted(kit_packs.LIDS))
def test_every_lid_draws_its_color_and_the_trim_where_it_has_one(top: str) -> None:
    drawn = "".join(kit_packs.LIDS[top](198, 92, "#123456", "#654321"))
    assert 'fill="#123456"' in drawn
    assert ('fill="#654321"' in drawn) == (top in ("smooth", "dome", "knob"))


def test_the_emblem_and_its_trim_are_drawn_at_the_forms_mark() -> None:
    form = kit_packs.BOTTLES["square"]
    svg = _drawn("bottle", form="square", top="block")
    assert f'<circle cx="{form.mark[0]}" cy="{form.mark[1]}" r="10" fill="#654321"' in svg
    assert "<circle" not in _drawn("bottle", form="square", top="block", emblem="none")


def test_a_flacon_stands_on_its_collar_and_prints_its_stamp() -> None:
    svg = _drawn("fragrance", form="block", top="block")
    assert '<rect x="184" y="104" width="32" height="24"' in svg
    assert '<rect x="170" y="48"' in svg  # the top sits above the collar
    assert "EAU DE PARFUM" in svg
    assert "EAU DE PARFUM" in _drawn("fragrance", None, form="block", top="block")
    assert _drawn("fragrance", None, form="block", top="block").count("<text") == 1


def test_a_bottle_prints_no_stamp_and_its_top_sits_on_its_mouth() -> None:
    svg = _drawn("bottle", form="shouldered", top="block")
    assert "EAU DE PARFUM" not in svg
    assert '<rect x="176" y="36" width="48" height="58"' in svg


def test_a_top_is_no_wider_than_its_form_can_carry() -> None:
    slim = kit_packs.JARS["tall"]
    assert slim.panel[2] * 0.62 < kit_packs.FAMILIES["jar"].half
    assert f'width="{2 * slim.panel[2] * 0.62 + 16:g}"' in _drawn("jar", form="tall", top="smooth")


@pytest.mark.parametrize("shape", sorted(kit_packs.FAMILIES))
def test_a_shape_with_no_look_draws_as_it_did(shape: str) -> None:
    plain = {
        "bottle": kit.bottle,
        "jar": kit.jar,
        "moisturiser_jar": kit_home.moisturiser_jar,
        "fragrance": kit_home.fragrance,
    }[shape]
    assert kit.shapes()[shape] is not plain
    assert kit.shapes()[shape]("#abcdef", FILL, "Word") == plain("#abcdef", FILL, "Word")


def test_a_jar_of_either_shape_draws_a_jar_under_a_lid() -> None:
    for shape in ("jar", "moisturiser_jar"):
        assert kit_packs.FAMILIES[shape].forms is kit_packs.JARS
        assert kit_packs.FAMILIES[shape].tops is kit_packs.LIDS


# --------------------------------------------------------------------------
# The body, bath, face and fragrance bottles (gen#1196)
# --------------------------------------------------------------------------

CARE: dict[str, Any] = kit_care_bottles.DRAWINGS | kit_scent_bottles.DRAWINGS
GREEN = kit.Fill("solid", "#3c8d4f", "#ffffff")
#: (product type, shape, title) -> its look. The last word of each type's rows is any other title.
PICKED = {
    ("Hand Wash", "bottle", "Orrin Skin Define Mint Hand Wash"): "wash pump",
    ("Hand Wash", "bottle", "Foam Hand Wash"): "wash foamer",
    ("Hand Wash", "bottle", "Rose & Geranium Hand Wash 500ml"): "wash in glass",
    ("Hand Wash", "bottle", "Sweet Almond Hand Wash Refill 1L"): "wash refill",
    ("Body Lotion", "bottle", "Orrin Skin Revive Shea Body Milk"): "body milk",
    ("Body Lotion", "bottle", "Daylight Body Lotion SPF 15"): "sun lotion",
    ("Perfume", "fragrance", "Citrus Grove Eau de Toilette"): "eau de toilette",
    ("Perfume", "fragrance", "Midnight Jasmine Eau de Parfum"): "perfume",
    ("Hand Wash", "jar", "Foam Hand Wash"): None,
    ("Car Wax", "bottle", "Car Wax Refill"): None,
}


def _care(name: str, label: str | None = None, fill: kit.Fill = GREEN, **look: str) -> str:
    """What the look ``name`` draws."""
    parts = CARE[name](fill.base, fill, label, **look)
    assert parts, f"{name} draws nothing"
    return "".join(parts)


@pytest.mark.parametrize("product", PICKED, ids=lambda p: f"{p[1]}-{p[2]}")
def test_a_care_look_is_picked_by_the_type_the_shape_and_the_title(product) -> None:
    kind, shape, title = product
    rec = {"product_type": kind, "title": title, "drawing": {"shape": shape}}
    assert care_looks.look(rec) == PICKED[product]
    assert textured_looks.look(rec) == PICKED[product]


def test_a_type_with_a_textured_look_of_its_own_keeps_it() -> None:
    rec = {"product_type": "Foundation", "title": "Refill", "drawing": {"shape": "bottle"}}
    assert textured_looks.look(rec) == "glass"


def test_every_care_look_has_one_drawing_and_every_drawing_is_picked() -> None:
    picked = {own for rows in care_looks.LOOKS.values() for _, own in rows}
    assert care_looks.drawings() == CARE
    assert picked == set(CARE)
    assert set(care_looks.PACK_BOTTOMS) < picked
    for name in picked:
        assert textured_looks.drawing({"look": name}) is CARE[name], name


@pytest.mark.parametrize(
    ("name", "words", "times"),
    [("skin tint", "SKIN TINT", 2), ("face oil", "FACE OIL", 2), ("body oil", "BODY OIL", 2)],
)
def test_a_boxed_bottle_and_its_carton_print_the_label_or_the_kind(name, words, times) -> None:
    labelled = _care(name, "Glow")
    assert (labelled.count(">Glow</text>"), labelled.count(f">{words}</text>")) == (times, 0)
    assert _care(name).count(f">{words}</text>") == times


@pytest.mark.parametrize(
    ("name", "strength"), [("perfume", "PARFUM"), ("eau de toilette", "TOILETTE")]
)
def test_a_flacon_and_its_carton_print_their_strength(name: str, strength: str) -> None:
    svg = _care(name)
    assert svg.count(">EAU DE</text>") == svg.count(f">{strength}</text>") == 2
    assert _care(name, "Dusk").count(">Dusk</text>") == 2


def _reach(parts: list[str]) -> tuple[float, float, float, float]:
    """The box ``parts`` cover on the sheet."""
    box = sheet_extent.reach(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{"".join(parts)}</svg>'
    )
    assert box, "nothing is drawn"
    return box


def _paper(svg: str) -> tuple[float, float]:
    """The top and the height of the label wrapped round a bottle."""
    found = re.search(r'd="M[\d.]+,([\d.]+) A[^L]*L[\d.]+,([\d.]+) A[^"]*" fill="#ffffff"', svg)
    assert found, "no wrapped label"
    return float(found[1]), float(found[2]) - float(found[1])


def test_a_lotion_prints_what_it_is_made_with_on_a_taller_label() -> None:
    marks = {"coconut lotion": "#7a5234", "sun lotion": "#f7bd3f", "strawberry lotion": "#cf3340"}
    words = {"coconut lotion": "BODY LOTION", "sun lotion": "SPF 15"}
    milk = _care("body milk", "Body Milk")
    assert "BODY LOTION" not in milk and "SPF" not in milk
    for name in marks:
        svg = _care(name)
        assert [m for m, color in marks.items() if f'fill="{color}"' in svg] == [name]
        assert f">{words.get(name, 'BODY LOTION')}</text>" in svg
        assert _paper(svg)[0] < _paper(milk)[0]
        assert _paper(svg)[1] > _paper(milk)[1]


def test_the_wave_round_a_lotions_foot_shows_on_a_white_bottle_and_a_colored_one() -> None:
    white = kit.Fill("solid", "#ffffff", "#333333")
    assert f'fill="{kit._tint(GREEN.base, 0.55)}"' in _care("body milk")
    assert f'fill="{kit._mix("#ffffff", "#d8c7a8", 0.35)}"' in _care("body milk", fill=white)


def test_a_shower_gels_cap_is_its_accent_or_the_gels_own_dark_tone_for_a_white_one() -> None:
    dark = kit.Fill("solid", GREEN.base, "#2a2a2e")
    own = f'fill="{kit._shade(GREEN.base, 0.42)}"'
    assert own in _care("shower gel")
    assert own not in _care("shower gel", fill=dark)
    assert f'fill="{dark.accent}"' in _care("shower gel", fill=dark)


def test_only_a_hand_wash_with_a_pump_has_its_tube_in_the_wash_and_a_refill_is_marked() -> None:
    tube = "".join(kit_care_parts.dip_tube(200, 118, 344)[:1])
    assert tube and tube in _care("wash pump")
    for name in ("wash foamer", "wash in glass", "wash pump"):
        assert 'stroke-opacity=".38"' in _care(name), name
        assert _care(name).count('d="M-1,-7 L10,0 L-1,7 Z"') == 0, name
    refill = _care("wash refill")
    assert 'stroke-opacity=".38"' not in refill
    assert refill.count('d="M-1,-7 L10,0 L-1,7 Z"') == 3


def test_a_face_oils_sprig_is_lighter_on_its_left_where_the_light_falls() -> None:
    leaves = re.findall(r'rotate\((-?\d+)\)" d="M0,0 Q[^"]*" fill="(#\w{6})"', _care("face oil"))
    left = {color for turn, color in leaves if int(turn) < -95}
    right = {color for turn, color in leaves if int(turn) > -85}
    assert len(leaves) == 13 and len(left) == len(right) == 1
    assert int(min(left)[3:5], 16) > int(min(right)[3:5], 16)


def test_a_black_parfums_bow_has_two_loops_that_mirror_each_other() -> None:
    svg = _care("black parfum", fill=kit.Fill("solid", "#2a2a2e", "#333333"))
    loops = re.findall(r'd="M200,108 C([^"]*)Z" fill="#', svg)
    assert len(loops) == 2
    ends = [[float(x) - 200 for x in re.findall(r"([\d.]+),", loop)] for loop in loops]
    assert ends[0] == [-x for x in ends[1]] and min(ends[0]) < -60


def test_a_silhouette_mirrors_its_right_side_and_closes() -> None:
    side = (((20, 10),), ((30, 10), (30, 20)), ((30, 40), (25, 50), (20, 50)))
    assert kit_care_parts.silhouette(100, (10, 0), side) == (
        "M110,0 L120,10 Q130,10 130,20 C130,40 125,50 120,50 "
        "L80,50 C75,50 70,40 70,20 Q70,10 80,10 L90,0 Z"
    )


def test_a_box_has_square_corners_unless_it_is_given_a_radius() -> None:
    assert kit_care_parts.box_path(1, 2, 10, 20) == "M1,2 L11,2 L11,22 L1,22 Z"
    rounded = kit_care_parts.box_path(0, 0, 10, 20, 3)
    assert rounded.startswith("M3,0 L7,0 Q10,0 10,3 L10,17 Q10,20 7,20 ")
    assert rounded.count("Q") == 4


def test_the_light_falls_on_filled_parts_only_and_never_strokes_them_twice() -> None:
    filled = '<path d="M0,0 L9,9 Z" fill="#123456" stroke="#000000" stroke-width="3"/>'
    line = '<path d="M0,0 L9,9" fill="none" stroke="#000000" stroke-width="1"/>'
    word = '<text x="1" y="2" fill="#123456">Word</text>'
    lit = '<path d="M0,0 L9,9 Z" fill="url(#care-round)" stroke-width="3"/>'
    assert kit_care_parts.shone_over([filled, line, word]) == [filled, lit, line, word]


@pytest.mark.parametrize(
    ("part", "box"),
    [
        (lambda p: p.shone(p.box_path(10, 20, 30, 40), "#123456"), (10, 20, 40, 60)),
        (lambda p: [p.liquid(p.box_path(1, 2, 30, 40), "#123456", "#123456")], (1, 2, 31, 42)),
        (lambda p: p.dip_tube(50, 100, 200, 6), (50, 100, 50, 200)),
        (lambda p: p.beads(((50, 60, 4), (70, 60, 4))), (46, 56, 74, 64)),
        (lambda p: p.ribbed_collar(100, 50, 20, 30, "#123456"), (80, 50, 120, 80)),
        (lambda p: p.carton(50, 40, 100, 200, "#eeeeee", "#c9a24a"), (50, 40, 150, 240)),
        (lambda p: [f'<path d="{p.drop(50, 10, 10)}" fill="#123456"/>'], (40, 10, 60, 40)),
        (lambda p: [p.leaf(50, 50, 0, 40, 8, "#6f9460")], (50, 46, 90, 54)),
    ],
    ids=["shone", "liquid", "tube", "beads", "collar", "carton", "drop", "leaf"],
)  # fmt: skip
def test_a_part_is_drawn_where_it_is_asked_for(part, box) -> None:
    drawn = part(kit_care_parts)
    assert drawn and all(drawn), "the part draws nothing"
    assert _reach(drawn) == pytest.approx(box, abs=0.1), "its outline, its stroke not counted"


def test_a_pump_and_a_dropper_stand_on_the_mouth_they_close() -> None:
    pump = kit_care_parts.pump_head(200, 120, "#ffffff", 42, 104)
    dropper = kit_care_parts.dropper_top(200, 120, 31, "#2e2b2a", "#c9a24a")
    assert pump and dropper
    left, top, right, foot = _reach(pump)
    assert (left, foot) == (96, 120)
    assert 200 - left > 2 * (right - 200), "the spout reaches out to one side"
    left, top, right, foot = _reach(dropper)
    assert foot == 120 and 200 - left == pytest.approx(right - 200)
    assert foot - top > 80


def test_a_wrapped_labels_light_is_under_its_word() -> None:
    drawn = kit_care_parts.wrapped_label(200, 100, 150, 80, "Word", inset=10)
    assert drawn and ">Word</text>" in drawn[-1]
    assert "url(#care-round)" in drawn[-2]
    assert _paper("".join(drawn)) == (150, 80)
