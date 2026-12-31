"""Christmas decorations and trees, ornaments, bulbs, seeds and a bedding plant (#1197).

Nine categories drew a flat motif of :mod:`kit_motifs` or :mod:`kit_decor`: a snowflake in strokes,
a seed packet as a carrot. Every SKU of their built templates is rendered on the plain sheet and
measured with #1129's sweep (``picture_fill_1129.measure``): it fills half the product area, with a
highlight and a shadow, at every size and pack it is sold in. None needs a floor under half.
"""

from __future__ import annotations

import collections
import functools
import math
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    christmas_garden_looks,
    house_styles,
    image_release,
    kit,
    kit_christmas_decorations,
    kit_christmas_trees,
    kit_festive_parts,
    kit_garden_packs,
    kit_ornament_figures,
    orientation,
    pack_copies,
    scale,
    sheet_extent,
    textured_looks,
)

FLOOR = 0.50
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Bedding Plant", "daisy"): 1,
    ("Bulbs", "tulip"): 8,
    ("Christmas Decoration", "snowflake"): 7,
    ("Christmas Decoration", "star"): 7,
    ("Christmas Tree", "christmas_tree"): 9,
    ("Ornament", "ornament"): 13,
    ("Ornament", "pumpkin"): 1,
    ("Seeds", "carrot"): 1,
    ("Seeds", "pumpkin"): 1,
}
DECORATIONS = tuple(kit_christmas_decorations.DRAWINGS)
TREES = tuple(kit_christmas_trees.DRAWINGS)
PACKS = ("bulb net", "bulb sack", "bulb tin", "bulb pot")
#: The flower forms and the finishes a record can name.
FORMS = (
    "Double Early", "Double Late", "Fringed", "Lily-Flowered", "Parrot", "Single Early",
    "Single Late", "Triumph",
)  # fmt: skip
#: The forms drawn as one another: a double and a plain cup have two names each.
ALIKE = {"Double Late": "Double Early", "Triumph": "Single Early"}


@functools.cache
def _by_category() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        found[rec["product_type"], rec["drawing"]["shape"]].append(rec)
    return found


def _skus(category: tuple[str, str]) -> list[tuple[dict, dict]]:
    found = [(rec, sku) for rec in _by_category()[category] for sku in rec["skus"]]
    assert len(found) >= FEWEST.get(category, 1), (category, len(found))
    return found


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


@pytest.mark.parametrize("category", FEWEST, ids=" ".join)
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    skus = _skus(category)
    short = []
    for rec, sku in skus:
        got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((rec["title"], sku["sku"], got))
    assert short == [], f"{len(short)} of {len(skus)} {category} SKUs: {short[:3]}"


def test_every_other_type_of_the_shapes_keeps_its_pictures(monkeypatch):
    """A star night light is drawn as it is with none of these looks registered."""
    shapes = {shape for _, shape in FEWEST}
    others = [c for c in _by_category() if c[1] in shapes and c not in FEWEST]
    assert others, "another type is drawn as one of the shapes"
    pairs = [pair for category in others for pair in _skus(category)]
    drawn = [_svg(rec, sku) for rec, sku in pairs]
    monkeypatch.setattr(christmas_garden_looks, "LOOKS", {})
    assert drawn == [_svg(rec, sku) for rec, sku in pairs]


def test_a_printed_motif_is_still_the_flat_one():
    """A tulip or a star printed on a T-shirt has no look, so its shape draws as it did."""
    for _, shape in FEWEST:
        svg = kit.render(shape, kit.Fill("solid", "#c8312e", "#333333"))
        assert "Gradient" not in svg and "<use" not in svg, shape


@pytest.mark.parametrize("category", FEWEST, ids=" ".join)
def test_every_picture_stays_on_the_sheet_and_clear_of_its_logo(category):
    for rec, sku in _skus(category):
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        top, bottom = house_styles.reach(style, rec["brand"])
        assert sheet_extent.overrun(_svg(rec, sku)) == 0, rec["title"]
        svg = _svg(rec, sku, styled=True)
        head, rest = svg.split('<g class="product"', 1)
        defs = head[head.index("<defs>") : head.index("</defs>") + 7] if "<defs>" in head else ""
        product = '<g class="product"' + rest[: rest.index('<g class="brand">')]
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>')
        assert box is not None, rec["title"]
        assert min(box) >= 0 and max(box) <= kit.SIZE, (rec["title"], box)
        if style.mark != house_styles.NO_MARK:
            assert box[1] >= top - 0.06, (rec["title"], box, top)
            assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)


@pytest.mark.parametrize("category", FEWEST, ids=" ".join)
def test_every_product_shows_its_color(category):
    for rec, sku in _skus(category):
        base = image_release.colorway_drawing(rec, sku)["base"]
        assert f'fill="{base}"' in _svg(rec, sku), (rec["title"], base)


@pytest.mark.parametrize(
    ("category", "title", "look"),
    [
        (("Christmas Decoration", "snowflake"), "Gilded Snowflake Trio", "snowflake trio"),
        (("Christmas Decoration", "snowflake"), "Felt Snowflake Decoration", "felt snowflake"),
        (("Christmas Decoration", "snowflake"), "Frosted Glass Snowflake", "glass snowflake"),
        (("Christmas Decoration", "star"), "Gilded Wooden Star Decoration Set", "wooden stars"),
        (("Christmas Decoration", "star"), "Frosted Glass Bauble Star", "bauble star"),
        (("Christmas Decoration", "star"), "Painted Glass Star Decoration", "glass star"),
        (("Christmas Tree", "christmas_tree"), "Furrow Pot-Grown Noble Fir Tree", "pot-grown tree"),
        (("Christmas Tree", "christmas_tree"), "Trellis Mini Christmas Tree", "mini tree"),
        (("Christmas Tree", "christmas_tree"), "Christmas Tree, Delivered", "tree in a stand"),
        (("Christmas Tree", "christmas_tree"), "Potted Noble Fir Tabletop Tree", "potted tree"),
        (("Christmas Tree", "christmas_tree"), "Cut Christmas Tree", "cut tree"),
        (("Bulbs", "tulip"), "White Tulip Bulbs in a Gift Tin", "bulb tin"),
        (("Bulbs", "tulip"), "Pink Tulips in a Ceramic Pot", "bulb pot"),
        (("Bulbs", "tulip"), "Red Tulip Bulbs, Pack of 50", "bulb sack"),
        (("Bulbs", "tulip"), "Red Tulip Bulbs, Pack of 20", "bulb net"),
        (("Ornament", "ornament"), "Carved Wooden Bird Ornament", "carved bird"),
        (("Ornament", "ornament"), "Ceramic Bird Ornament", "painted bird"),
        (("Ornament", "ornament"), "Glass Orb Christmas Ornament", "glass orb"),
        (("Ornament", "ornament"), "Ceramic Table Vase Ornament", "glazed vase"),
        (("Ornament", "pumpkin"), "Ornamental Pumpkin", "ceramic pumpkin"),
        (("Seeds", "pumpkin"), "Giant Pumpkin Seeds", "pumpkin seeds"),
        (("Seeds", "carrot"), "Nantes Carrot Seeds", "carrot seeds"),
        (("Bedding Plant", "daisy"), "Marguerite Daisy Plant", "daisy pot"),
        (("Night Light", "star"), "Glass Star Night Light", None),
        (("Seeds", "daisy"), "Daisy Seeds", None),
    ],
)  # fmt: skip
def test_a_look_is_read_from_the_category_and_the_words_of_the_title(category, title, look):
    rec = {"product_type": category[0], "title": title, "drawing": {"shape": category[1]}}
    assert christmas_garden_looks.look(rec) == look
    assert look is None or textured_looks.params(rec) == {"look": look}


def test_every_look_is_drawn_by_a_product_and_no_two_categories_share_one():
    owners = collections.defaultdict(set)
    for category in FEWEST:
        for rec, _ in _skus(category):
            owners[christmas_garden_looks.look(rec)].add(category)
    assert set(owners) == set(christmas_garden_looks.drawings())
    assert all(len(categories) == 1 for categories in owners.values()), owners
    named = {
        *christmas_garden_looks.LEVEL, *christmas_garden_looks.COUNTED,
        *christmas_garden_looks.BOTTOMS, *christmas_garden_looks.FACTS,
    }  # fmt: skip
    assert named and named <= set(owners)


def _record(category: tuple[str, str], title: str) -> tuple[dict, dict]:
    return next((rec, sku) for rec, sku in _skus(category) if title in rec["title"])


@pytest.mark.parametrize(
    ("category", "title", "part", "count"),
    [
        (("Christmas Decoration", "star"), "Wooden Star Decoration Set", 'class="item"', 6),
        (("Christmas Decoration", "snowflake"), "Ornament Trio", 'class="item"', 3),
        (("Bulbs", "tulip"), "Pack of 10", 'class="bulb"', 10),
        (("Bulbs", "tulip"), "Pack of 20", 'class="bulb"', 20),
        (("Bulbs", "tulip"), "Lily-Flowered", 'class="bulb"', 25),
        (("Bulbs", "tulip"), "Gift Tin", 'class="bulb"', 12),
        (("Seeds", "pumpkin"), "Giant", 'class="seed"', 10),
    ],
)
def test_a_pack_draws_as_many_as_its_record_says(category, title, part, count):
    svg = _svg(*_record(category, title))
    assert svg.count(part) == count
    assert "pack-copy" not in svg and "pack-tag" not in svg and "pack-box" not in svg


@pytest.mark.parametrize(
    ("title", "held"),
    [("Pack of 10", 10), ("Pack of 50", 50), ("Gift Tin", 12), ("Red Linnet", 25), ("Pot", None)],
)
def test_a_pack_of_bulbs_prints_its_count_once_and_is_laid_out_once(title, held):
    rec, sku = _record(("Bulbs", "tulip"), title)
    assert christmas_garden_looks.bulbs(rec) == held
    assert pack_copies.copies(rec, sku) == 1
    assert pack_copies.printed(rec, sku) is None
    assert pack_copies.shown(rec) == held
    svg = _svg(rec, sku)
    assert held is None or svg.count(f">{held}</text>") == 1


def test_a_seed_packet_prints_its_variety():
    assert ">Nantes</text>" in _svg(*_record(("Seeds", "carrot"), "Nantes"))
    assert ">Atlantic Giant</text>" in _svg(*_record(("Seeds", "pumpkin"), "Giant"))


def test_the_skus_own_fact_comes_before_its_products():
    rec, sku = _record(("Christmas Decoration", "star"), "Glitter Glass Star")
    assert christmas_garden_looks.params(rec, sku) == {"finish": "Glitter"}
    assert christmas_garden_looks.params(rec, sku | {"finish": "Frosted"}) == {"finish": "Frosted"}
    assert christmas_garden_looks.params(rec | {"attributes": []}, sku) == {}
    net, one = _record(("Bulbs", "tulip"), "Pack of 10")
    assert christmas_garden_looks.params(net, one) == {"flower": "Parrot", "held": "10"}
    bare = net | {"title": "Tulip Bulbs", "description": ""}
    assert christmas_garden_looks.params(bare, one) == {"flower": "Parrot"}
    light = {"product_type": "Night Light", "title": "Star", "drawing": {"shape": "star"}}
    assert christmas_garden_looks.params(light | {"attributes": []}, {"finish": "Frosted"}) == {}


@pytest.mark.parametrize("title", ["Cut Nordmann", "Pot-Grown", "Delivered"])
def test_each_height_of_a_tree_is_drawn_taller_than_the_one_before(title):
    rec, _ = _record(("Christmas Tree", "christmas_tree"), title)
    fills = [pf.measure(_svg(rec, sku), pf.TURN_AREA).cover for sku in rec["skus"]]
    assert len(fills) >= 2 and fills == sorted(set(fills)), fills


def test_a_growing_plant_and_a_lettered_card_stand_level():
    seen = {}
    for category in FEWEST:
        for rec, _ in _skus(category):
            if orientation.level_because(rec) == "open":
                assert orientation.drawn_angle(rec) == 0
                seen[christmas_garden_looks.look(rec)] = True
    assert set(seen) == christmas_garden_looks.LEVEL
    star, _ = _record(("Christmas Decoration", "star"), "Glitter Glass Star")
    assert orientation.level_because(star) is None
    assert orientation.of("snowflake") == "upright"


# --------------------------------------------------------------------------
# What a derived style can be: every finish, variety and form of every look
# --------------------------------------------------------------------------


def _drawn(look: str, base: str = "#c8312e", scale: float | None = None, **params: str) -> str:
    shape = next(
        shape
        for (_, shape), rows in christmas_garden_looks.LOOKS.items()
        if look in {own for _, own in rows}
    )
    fill = kit.Fill("solid", base, "#333333", "#f2d14b")
    return kit.render(shape, fill, params={"look": look, **params}, size_scale=scale)


def _assert_filled(svg: str, what: object) -> None:
    got = pf.measure(svg, pf.TURN_AREA)
    assert got.cover >= FLOOR and got.highlight and got.shadow and not got.flat, (what, got)
    assert sheet_extent.overrun(svg) == 0, what


@pytest.mark.parametrize("look", DECORATIONS)
def test_a_decoration_is_drawn_in_each_finish(look):
    drawn = {}
    for finish in ("", *kit_festive_parts.FINISHES):
        drawn[finish] = _drawn(look, finish=finish)
        _assert_filled(drawn[finish], finish)
    assert len(set(drawn.values())) == 5
    assert 'id="glitter-c8312e"' in drawn["Glitter"] and 'id="frost"' in drawn["Frosted"]
    gold = f'fill="{kit_festive_parts.GOLD}" stroke="{kit_festive_parts.GOLD}"'
    assert [finish for finish, svg in drawn.items() if gold in svg] == ["Gilded"]


@pytest.mark.parametrize("look", TREES)
def test_a_tree_is_drawn_in_the_habit_of_each_variety_at_every_height(look):
    drawn = set()
    for variety in kit_christmas_trees.HABITS:
        svg = _drawn(look, "#2f6b3c", christmas_garden_looks.BOTTOMS.get(look), variety=variety)
        _assert_filled(svg, variety)
        drawn.add(svg)
    assert len(drawn) == len(kit_christmas_trees.HABITS) == 5


@pytest.mark.parametrize("look", PACKS)
def test_a_pack_of_tulips_shows_the_flower_of_each_form(look):
    drawn = {}
    for form in FORMS:
        drawn[form] = _drawn(look, flower=form)
        _assert_filled(drawn[form], form)
    flowers = {form: "".join(kit_garden_packs.bloom(form, "#c8312e", "#c8312e")) for form in FORMS}
    assert all(flowers[form] in drawn[form] for form in FORMS)
    for form in FORMS:
        same = {other for other in FORMS if flowers[other] == flowers[form]}
        assert same == {o for o in FORMS if ALIKE.get(o, o) == ALIKE.get(form, form)}, form


def test_a_tulip_stands_on_its_foot_and_is_as_tall_as_the_others():
    for form in FORMS:
        body = "".join(kit_garden_packs.bloom(form, "#c8312e", "#c8312e"))
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg"><g>{body}</g></svg>')
        assert box is not None and -115 < box[1] < -85 and box[3] < 6, (form, box)
        assert -66 < box[0] < -30 and 30 < box[2] < 66, (form, box)


@pytest.mark.parametrize("held", [10, 20, 25])
def test_the_bulbs_of_a_net_lie_apart_inside_it(held):
    laid = kit_garden_packs._heap(held, 48, 352, 168, 362, str(held))
    assert len(laid) == held
    for i, (x, y, r, turn) in enumerate(laid):
        assert x - r >= 46 and x + r <= 354 and y - r >= 160 and y + r <= 372, (x, y, r)
        assert abs(turn) <= 28
        assert all(math.hypot(x - a, y - b) > r for a, b, _, _ in laid[:i])
    down = [y for _, y, _, _ in laid]
    assert len(down) > 1, "there are rows to compare"
    assert all(b > a - 6 for a, b in zip(down, down[1:], strict=False)), "the lowest row is last"


# --------------------------------------------------------------------------
# The shared parts
# --------------------------------------------------------------------------


def _points(d: str) -> list[tuple[float, float]]:
    return [(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", d)]


def test_a_corner_is_rounded_over_the_length_asked():
    square = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0)]
    d = kit_festive_parts.rounded(square, 10)
    assert d.startswith("M0.0,10.0 Q0.0,0.0 10.0,0.0 L90.0,0.0 Q100.0,0.0 100.0,10.0 L")
    assert d.endswith(" Z") and d.count("Q") == 4 and d.count("M") == 1
    # a side too short for both its corners is shared between them
    assert _points(kit_festive_parts.rounded(square, 90))[2] == (48.0, 0.0)
    # every second corner over its own length
    second = _points(kit_festive_parts.rounded(square, 10, 30))[3:6]
    assert second == [(70.0, 0.0), (100.0, 0.0), (100.0, 30.0)]


def test_a_star_has_its_first_point_up_and_a_snowflake_has_six_like_arms():
    star = kit_festive_parts.star(200, 200, 100, 50)
    assert len(star) == 10 and star[0] == pytest.approx((200, 100))
    far = [math.hypot(x - 200, y - 200) for x, y in star]
    assert far == pytest.approx([100, 50] * 5)
    assert kit_festive_parts.star(200, 200, 100, 50, 90)[0] == pytest.approx((300, 200))
    for arm, half in kit_festive_parts.ARMS.items():
        flake = kit_festive_parts.flake(0, 0, 100, arm)
        assert len(flake) == 6 * (2 * len(half) - 1)
        assert min(y for _, y in flake) == pytest.approx(-100)
        assert max(y for _, y in flake) == pytest.approx(100)
        # it is its own mirror image, and turning it by an arm changes nothing
        corners = {(round(x), round(y)) for x, y in flake}
        assert {(-x, y) for x, y in corners} == corners
        cos, sin = math.cos(math.radians(60)), math.sin(math.radians(60))
        assert {(round(x * cos - y * sin), round(x * sin + y * cos)) for x, y in flake} == corners


def test_a_pattern_is_painted_in_a_color_that_shows():
    assert (
        kit_festive_parts.contrast("#f2c230") == kit_festive_parts.contrast("#efe8d8") != "#ffffff"
    )
    for dark in ("#c8312e", "#2d2d33", "#2f6db5", "#4f8a3a"):
        assert kit_festive_parts.contrast(dark) == "#ffffff"


def test_a_finish_draws_its_inner_line_only_where_it_is_given_one():
    d, line = "M0,0 L9,0 L9,9 Z", "M2,1 L8,1 L8,7 Z"
    for finish in ("Gilded", "Painted", "Frosted"):
        for inner in (line, ""):
            out = "".join(
                kit_festive_parts.finished(d, inner, "#123456", "#123456", finish, "g", [(4, 4)])
            )
            assert (line in out) is bool(inner), finish
            assert ("<circle" in out) is (finish == "Painted")
    assert len(kit_festive_parts.finished(d, line, "#123456", "#123456", "", "g", [])) == 2


def test_the_kits_draw_every_look_and_share_none():
    kits = (kit_christmas_decorations, kit_christmas_trees, kit_garden_packs, kit_ornament_figures)
    looks = [look for one in kits for look in one.DRAWINGS]
    assert len(looks) == len(set(looks)) == len(christmas_garden_looks.drawings())


@pytest.mark.parametrize(
    "faces",
    [
        kit_christmas_decorations._facets(200, 212, 172),
        kit_christmas_decorations._puffed(200, 234, 178, 112),
    ],
    ids=["snowflake", "star"],
)
def test_a_cut_face_is_lit_from_above_and_shaded_below(faces):
    part = re.compile(r'd="([^"]+)" fill="(#\w+)" fill-opacity="([-\d.]+)"')
    seen = [found for face in faces if (found := part.search(face))]
    assert len(seen) >= 6
    heights: dict[str, list[float]] = collections.defaultdict(list)
    for found in seen:
        assert 0 <= float(found[3]) <= 0.6, found[0]
        heights[found[2]].append(sum(point[1] for point in _points(found[1])) / 3)
    lit, shaded = heights["#ffffff"], heights["#000000"]
    assert lit and shaded
    assert sum(lit) / len(lit) < sum(shaded) / len(shaded)


def test_the_thread_and_the_ribbon_stand_out_from_what_they_hold():
    gold, natural = kit_festive_parts.GOLD, "#d9d2c2"
    gilded = _drawn("felt snowflake", finish="Gilded")
    plain = _drawn("felt snowflake", finish="Painted")
    seam = 'stroke-dasharray="11 8"'
    assert re.search(rf'stroke="{gold}"[^>]*{seam}|{seam}[^>]*stroke="{gold}"', gilded)
    assert not re.search(rf'stroke="{gold}"[^>]*{seam}|{seam}[^>]*stroke="{gold}"', plain)
    assert natural in plain and natural not in gilded
    assert "#2f6b3c" in _drawn("glass star") and "#a8262b" not in _drawn("glass star")
    assert "#a8262b" in _drawn("glass star", "#d4af37")


@pytest.mark.parametrize("variety", kit_christmas_trees.HABITS)
def test_a_tree_is_lit_from_its_left(variety):
    base = "#2f6b3c"
    habit = kit_christmas_trees.HABITS[variety]
    tips = kit_christmas_trees._mix(base, habit.toward, habit.turn)
    tones = [kit._tint(tips, 0.16), tips, base, kit._shade(base, 0.2)]
    svg = kit_christmas_trees._conifer(200, 20, 340, 170, base, variety)
    boughs = svg[svg.index('fill-opacity=".5"/>') :]
    at: dict[str, list[float]] = collections.defaultdict(list)
    for d, tone in re.findall(r'<path d="([^"]+)" fill="(#\w+)"', boughs):
        xs = [point[0] for point in _points(d)]
        at[tone].append(sum(xs) / len(xs))
    assert all(at[tone] for tone in tones)
    across = [sum(at[tone]) / len(at[tone]) for tone in tones]
    assert across == sorted(across), "each tone lies further from the light than the lighter one"
    twigs: dict[str, list[float]] = collections.defaultdict(list)
    parts = re.findall(r"<path [^>]*>", boughs)
    assert parts, "a tree is drawn in paths"
    for part in parts:
        if 'stroke-opacity=".6"' in part:
            color = re.search(r'stroke="(#\w+)"', part)
            assert color
            twigs[color[1]].append(_points(part)[-1][0])
    dark, pale = twigs[kit._shade(base, 0.5)], twigs[tips]
    assert dark and pale
    assert sum(dark) / len(dark) < sum(pale) / len(pale), "a dark twig on a lit bough"


def test_a_point_on_a_curve_is_weighed_from_its_four_control_points():
    points = [(0.0, 0.0), (0.0, 8.0), (8.0, 8.0), (8.0, 0.0)]
    assert kit_garden_packs._on_curve(points, 0) == (0, 0)
    assert kit_garden_packs._on_curve(points, 0.5) == (4, 6)
    with pytest.raises(ValueError, match="shorter"):
        kit_garden_packs._on_curve(points[:3], 0.5)


def test_a_late_tulip_is_slimmer_than_an_early_one():
    wide = {}
    for form in ("Single Late", "Single Early"):
        body = "".join(kit_garden_packs.bloom(form, "#c8312e", "#c8312e"))
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg"><g>{body}</g></svg>')
        assert box is not None
        wide[form] = box[2] - box[0]
    assert wide["Single Late"] < wide["Single Early"]


def test_the_flowers_of_a_daisy_are_spread_over_its_dome():
    svg = _drawn("daisy pot", "#ffffff")
    place = r'class="flower"[^>]*translate\((-?[\d.]+) (-?[\d.]+)\)'
    heads = [(float(x), float(y)) for x, y in re.findall(place, svg)]
    assert len(heads) >= 25
    apart = [math.dist(a, b) for i, a in enumerate(heads) for b in heads[:i]]
    assert apart and min(apart) > 35.8


def test_the_middle_of_a_painted_flower_stands_out_from_its_petals():
    assert 'fill="#f4c542"' in _drawn("painted bird", "#2f6db5")
    pale = _drawn("painted bird", "#efe8d8")
    assert 'fill="#2f6b8f"' in pale and 'fill="#f4c542"' not in pale
