"""Sports & Outdoors, first increment (gen#265): camping and yoga & fitness.

:mod:`sports_rows` holds the styles and :mod:`kit_sports` draws them. These checks hold what the
issue asked for: the department is a root of its own, every type has its range (two styles from
two brands), each style draws as its own shape, each key attribute is a structured entry in the
export with its unit, a measured axis is on the SKUs, every type offers the six main colors, the
department sits in the tree under the tree guard's rules, and the styles reach the scaled build.
"""

from __future__ import annotations

import collections
import re

import pytest

from sized import with_size
from synthetic_ecommerce_data.core.standard import check_catalog
from synthetic_ecommerce_data.domains.retail import (
    attribute_cleanup,
    export,
    kit,
    kit_basic_clothing,
    kit_cycling,
    kit_fishing_golf,
    kit_fitness_team,
    kit_outdoor_winter,
    kit_sports,
    main_colors,
    scale,
    sports_rows,
    tree_guard,
)

ROWS = sports_rows.ROWS
SPORTS_IDS = frozenset(f"BRD-{r.code}" for r in ROWS)
ROOT = "Sports & Outdoors"

#: Each type and the key attributes every one of its styles states (the issue's attributes: a
#: tent's berth and season rating, a mat's thickness, a dumbbell's weight).
KEYS = {
    "Tent": {"tent_type", "season_rating", "hydrostatic_head", "material", "berth", "color"},
    "Sleeping Bag": {"bag_shape", "season_rating", "fill", "material", "item_length", "color"},
    "Camping Chair": {"frame_material", "max_load_kg", "arms", "color"},
    "Yoga Mat": {"material", "surface", "thickness", "color"},
    "Dumbbell": {"material", "head_shape", "sold_as", "weight", "color"},
    "Kettlebell": {"material", "weight", "color"},
    "Foam Roller": {"surface", "material", "item_length", "color"},
    # Second increment (gen#368).
    "Yoga Block": {"material", "sold_as", "item_height", "color"},
    "Yoga Strap": {"material", "closure", "item_length", "color"},
    "Resistance Band": {"material", "band_type", "resistance_level", "color"},
    "Camping Lantern": {"power", "material", "brightness", "color"},
    "Roll Mat": {"material", "fold", "thickness", "color"},
    "Bike Pump": {"pump_type", "valve_type", "max_pressure", "color"},
    "Baseball Bat": {"material", "barrel_diameter", "item_length", "color"},
    "Baseball Glove": {"material", "position", "glove_size", "color"},
    "Baseball": {"cover", "level", "sold_as", "color"},
    "Batting Helmet": {"material", "ear_flaps", "head_circumference", "color"},
    "Swim Goggles": {"lens", "anti_fog", "strap_material", "color"},
    "Swim Cap": {"material", "latex_free", "color"},
    "Kickboard": {"material", "grips", "item_length", "color"},
    "Swim Armbands": {"material", "chambers", "max_load_kg", "color"},
    "Football": {"cover", "construction", "ball_size", "color"},
    "Tennis Racket": {"material", "head_size", "grip_size", "color"},
    "Badminton Set": {"material", "net_included", "players", "color"},
    # The picnic blanket (gen#217), a spec of the home accessories and decor issue.
    "Picnic Blanket": {"waterproof_backing", "material", "dimensions", "color"},
    # gen#352: the five types of the cycling, water and wheeled families
    "Bicycle": {"bike_type", "frame_material", "gears", "brake_type", "color"},
    "Bike Helmet": {"helmet_type", "impact_protection", "visor", "size", "color"},
    "Kayak": {"kayak_type", "seats", "max_load_kg", "material", "item_length", "color"},
    "Kick Scooter": {"scooter_type", "wheel_size", "max_load_kg", "folds", "color"},
    "Skateboard": {"board_type", "material", "deck_width", "color"},
    # gen#625: the cycling accessories with short titles, drawn by kit_cycling
    "Chain Lube": {"lube_type", "application", "volume", "color"},
    "Bike Bottle": {"bottle_type", "insulated", "capacity", "color"},
    "Bike Saddle": {"saddle_type", "padding", "color"},
    "Bike Pedals": {"pedal_type", "material", "color"},
    # gen#959: the Fishing and Golf families, drawn by kit_fishing_golf
    "Fishing Rod": {"rod_power", "material", "rod_type", "pieces", "item_length", "color"},
    "Fishing Reel": {"body_material", "ball_bearings", "reel_type", "reel_size", "color"},
    "Tackle Box": {"trays", "tackle_type", "material", "size", "color"},
    "Golf Club": {"shaft_material", "club_type", "handedness", "color"},
    "Golf Ball": {"cover", "construction", "pack_size", "color"},
    "Golf Glove": {"material", "worn_on", "size", "color"},
    # gen#959 slice 2: fitness, team and racket sports, drawn by kit_fitness_team
    "Exercise Bike": {"resistance_type", "bike_style", "console", "max_load_kg", "color"},
    "Weight Plate": {"material", "bore", "plate_grip", "weight", "color"},
    "Weight Bench": {"bench_type", "upholstery", "bench_grade", "max_load_kg", "color"},
    "Basketball": {"cover", "court", "ball_grade", "ball_size", "color"},
    "Volleyball": {"cover", "play", "ball_grade", "ball_size", "color"},
    "Shin Guard": {"shell", "guard_type", "guard_profile", "size", "color"},
    "Hockey Stick": {"material", "hockey_type", "blade_curve", "handedness", "color"},
    "Pickleball Paddle": {"paddle_weight", "face", "paddle_shape", "grip_size", "color"},
    "Table Tennis Bat": {"blade", "play_style", "bat_rubber", "handle_shape", "color"},
    # gen#959 slice 3: outdoors and winter sports, drawn by kit_outdoor_winter
    "Hiking Backpack": {"pack_fabric", "pack_frame", "pack_opening", "capacity", "color"},
    "Cooler": {"cooler_use", "cooler_type", "ice_retention", "capacity", "color"},
    "Insulated Water Bottle": {"bottle_coating", "bottle_mouth", "bottle_lid", "capacity", "color"},
    "Bike Light": {"light_power", "light_position", "light_modes", "light_output", "color"},
    "Bike Lock": {"lock_grade", "lock_type", "lock_opening", "item_length", "color"},
    "Sled": {"sled_build", "sled_riders", "sled_type", "item_length", "color"},
    "Snowboard": {"riding_style", "board_shape", "board_profile", "item_length", "color"},
    "Ski Goggles": {"lens_coating", "lens_shape", "goggle_fit", "size", "color"},
    "Racket Sports Glasses": {
        "lens_coating",
        "frame_style",
        "racket_sport",
        "safety_rating",
        "lens_material",
        "size",
        "color",
    },
    # gen#1450: the basic clothing group's winter sports trousers, drawn by kit_basic_clothing
    "Snow Trousers": {"style", "material", "season", "color"},
}

#: The SKU axis of a type that has one, the export key it becomes and its unit code.
AXES = {
    "Tent": ("berth", "berth", "C62"),
    "Sleeping Bag": ("length_cm", "item_length", "CMT"),
    "Yoga Mat": ("thickness_mm", "thickness", "MMT"),
    "Dumbbell": ("weight_kg", "weight", "KGM"),
    "Kettlebell": ("weight_kg", "weight", "KGM"),
    "Foam Roller": ("length_cm", "item_length", "CMT"),
    "Yoga Block": ("height_cm", "item_height", "CMT"),
    "Yoga Strap": ("length_cm", "item_length", "CMT"),
    "Roll Mat": ("thickness_mm", "thickness", "MMT"),
    "Baseball Bat": ("length_cm", "item_length", "CMT"),
    "Baseball Glove": ("glove_size_in", "glove_size", "INH"),
    "Batting Helmet": ("head_cm", "head_circumference", "CMT"),
    "Kickboard": ("length_cm", "item_length", "CMT"),
    "Swim Armbands": ("max_load_kg", "max_load_kg", "KGM"),
    "Football": ("ball_size", "ball_size", "C62"),
    "Badminton Set": ("players", "players", "C62"),
    "Fishing Rod": ("length_cm", "item_length", "CMT"),
    "Exercise Bike": ("max_load_kg", "max_load_kg", "KGM"),
    "Weight Plate": ("weight_kg", "weight", "KGM"),
    "Weight Bench": ("max_load_kg", "max_load_kg", "KGM"),
    "Basketball": ("ball_size", "ball_size", "C62"),
    "Volleyball": ("ball_size", "ball_size", "C62"),
    "Hiking Backpack": ("capacity_l", "capacity", "LTR"),
    "Cooler": ("capacity_l", "capacity", "LTR"),
    "Insulated Water Bottle": ("capacity_ml", "capacity", "MLT"),
    "Bike Lock": ("length_cm", "item_length", "CMT"),
    "Sled": ("length_cm", "item_length", "CMT"),
    "Snowboard": ("length_cm", "item_length", "CMT"),
}

#: A SKU axis that is a plain word or number, never a unit: the export key it becomes.
PLAIN_AXES = {
    "Resistance Band": ("resistance", "resistance_level"),
    "Camping Lantern": ("brightness_lm", "brightness"),
    "Tennis Racket": ("grip", "grip_size"),
    "Picnic Blanket": ("dimensions", "dimensions"),
    "Fishing Reel": ("reel_size", "reel_size"),
    "Tackle Box": ("size", "size_letter"),  # a letter size (gen#125)
    "Golf Club": ("handedness", "handedness"),
    "Golf Ball": ("pack_size", "pack_size"),
    "Golf Glove": ("size", "size_letter"),  # a letter size (gen#125)
    "Shin Guard": ("size", "size_letter"),  # a letter size (gen#125)
    "Hockey Stick": ("handedness", "handedness"),
    "Pickleball Paddle": ("grip", "grip_size"),
    "Table Tennis Bat": ("handle_shape", "handle_shape"),
    "Bike Light": ("light_output", "light_output"),
    "Ski Goggles": ("size", "size_letter"),  # a letter size (gen#125)
    "Racket Sports Glasses": ("size", "size_letter"),  # a letter size, as the ski goggles
}


def _keys(row) -> set[str]:
    doc = export.standard_document(row.doc())
    keys = {e["key"] for e in doc["attributes"]}
    keys |= {e["key"] for v in doc["variants"] for e in v["attributes"]}
    return with_size(keys | attribute_cleanup.withheld(row.doc()["attributes"]))


def _svg(row=None, **kw) -> str:
    shape = row.shape if row else kw.pop("shape")
    params = dict(row.params) if row else kw
    return kit.render(shape, kit.Fill("solid", "#123456", "#654321"), params=params)


def test_the_department_is_a_root_of_its_own() -> None:
    assert ROWS
    assert {r.path[0] for r in ROWS} == {ROOT}
    assert {r.department for r in ROWS} == {ROOT}
    docs = [d for d in scale.templates() if d["product_id"] in SPORTS_IDS]
    assert len(docs) == len(ROWS)
    assert {d["category_path"][0] for d in docs} == {ROOT}


def test_every_type_has_two_styles_from_two_brands() -> None:
    styles: dict[str, list] = collections.defaultdict(list)
    for row in ROWS:
        styles[row.product_type].append(row)
    assert set(styles) == set(KEYS)
    thin = {t: (len(rs), len({r.brand for r in rs})) for t, rs in styles.items()}
    assert {t: n for t, n in thin.items() if min(n) < 2} == {}


def test_every_style_draws_as_its_own_sports_shape() -> None:
    # gen#625 draws the cycling accessories, gen#959 the fishing, golf, fitness, team, outdoors
    # and winter types
    shapes = (
        kit_sports.SHAPES
        | kit_cycling.SHAPES
        | kit_fishing_golf.SHAPES
        | kit_fitness_team.SHAPES
        | kit_outdoor_winter.SHAPES
        | {"racket_glasses": None}  # drawn in its spec, as the sunglasses (gen#1520)
        | kit_basic_clothing.SHAPES
    )
    assert {r.code: r.shape for r in ROWS if r.shape not in shapes} == {}
    assert len({r.shape for r in ROWS}) == len(KEYS)


@pytest.mark.parametrize("ptype", sorted(KEYS))
def test_every_key_attribute_is_a_structured_entry_in_the_export(ptype: str) -> None:
    missing = {}
    rows = [r for r in ROWS if r.product_type == ptype]
    assert rows, ptype
    want = {attribute_cleanup.published(k) for k in KEYS[ptype]}
    for row in rows:
        if want - _keys(row):
            missing[row.code] = sorted(want - _keys(row))
    assert missing == {}


@pytest.mark.parametrize("ptype", sorted(AXES))
def test_a_measured_axis_is_on_every_sku_with_its_unit(ptype: str) -> None:
    sku_key, export_key, unit = AXES[ptype]
    rows = [r for r in ROWS if r.product_type == ptype]
    assert rows, ptype
    for row in rows:
        assert row.size_key == sku_key, row.code
        assert row.sizes and all(sku_key in s for s in row.skus()), row.code
        doc = export.standard_document(row.doc())
        entries = [e for v in doc["variants"] for e in v["attributes"] if e["key"] == export_key]
        assert len(entries) == len(row.skus()), row.code
        assert {e["unit_code"] for e in entries} == {unit}, row.code
        assert all(isinstance(e["value_canonical"], float) for e in entries), row.code


@pytest.mark.parametrize("ptype", sorted(PLAIN_AXES))
def test_a_plain_axis_is_on_every_sku_as_an_entry_without_a_unit(ptype: str) -> None:
    sku_key, export_key = PLAIN_AXES[ptype]
    rows = [r for r in ROWS if r.product_type == ptype]
    assert rows, ptype
    for row in rows:
        assert row.size_key == sku_key and len(row.sizes) >= 2, row.code
        doc = export.standard_document(row.doc())
        entries = [e for v in doc["variants"] for e in v["attributes"] if e["key"] == export_key]
        assert len(entries) == len(row.skus()), row.code
        assert all("unit_code" not in e for e in entries), row.code


def test_a_tent_sells_each_berth_and_the_berths_grow_with_the_price() -> None:
    tents = [r for r in ROWS if r.product_type == "Tent"]
    assert tents, "no Tent row"
    for row in tents:
        berths = [int(b) for b, _ in row.sizes]
        prices = [p for _, p in row.sizes]
        assert len(berths) >= 2 and berths == sorted(berths), row.code
        assert prices == sorted(prices) and len(set(prices)) == len(prices), row.code


def test_a_weight_is_sold_in_kilograms_that_differ_by_style() -> None:
    weights = {r.code: [w for w, _ in r.sizes] for r in ROWS if r.size_key == "weight_kg"}
    # two dumbbells, two kettlebells and the four weight plates of gen#959 slice 2
    assert len(weights) == 8 and all(len(set(w)) == len(w) >= 3 for w in weights.values())
    assert weights["KTBCST"] != weights["KTBVIN"]


@pytest.mark.parametrize("ptype", ["Tent", "Sleeping Bag"])
def test_the_season_rating_is_one_attribute_for_tents_and_bags(ptype: str) -> None:
    ratings = {
        a[2] for r in ROWS if r.product_type == ptype for a in r.attrs if a[0] == "season_rating"
    }
    assert ratings and all(re.fullmatch(r"[1-4] Season", v) for v in ratings)
    assert len(ratings) >= 2, "a range filter needs more than one rating"


# --------------------------------------------------------------------------
# Drawings: each param changes the picture, and the count the record states is the count drawn.
# --------------------------------------------------------------------------

VARIANTS = [
    ("tent", {"style": "dome"}, {"style": "tunnel"}),
    ("sleeping_bag", {"style": "mummy"}, {"style": "rectangular"}),
    ("camp_chair", {"arms": "no"}, {"arms": "yes"}),
    ("yoga_mat", {"state": "flat"}, {"state": "rolled"}),
    ("dumbbell", {"style": "hex"}, {"style": "round"}),
    ("foam_roller", {"texture": "smooth"}, {"texture": "grid"}),
    ("yoga_block", {"material": "foam"}, {"material": "cork"}),
    ("yoga_strap", {"buckle": "ring"}, {"buckle": "clip"}),
    ("resistance_band", {"form": "loop"}, {"form": "tube"}),
    ("lantern", {"style": "led"}, {"style": "collapsible"}),
    ("roll_mat", {"form": "rolled"}, {"form": "folded"}),
    ("bike_pump", {"style": "floor"}, {"style": "hand"}),
    ("baseball_bat", {"material": "wood"}, {"material": "alloy"}),
    ("baseball_glove", {"position": "infield"}, {"position": "outfield"}),
    ("baseball", {"cover": "leather"}, {"cover": "synthetic"}),
    ("batting_helmet", {"flaps": "single"}, {"flaps": "double"}),
    ("swim_goggles", {"lens": "clear"}, {"lens": "mirrored"}),
    ("swim_cap", {"material": "silicone"}, {"material": "lycra"}),
    ("kickboard", {"grips": "none"}, {"grips": "cutouts"}),
    ("swim_armbands", {"chambers": "two"}, {"chambers": "three"}),
    ("football", {"panels": "classic"}, {"panels": "modern"}),
    ("tennis_racket", {"strings": "open"}, {"strings": "dense"}),
    ("badminton_set", {"players": "2"}, {"players": "4"}),
    ("fishing_rod", {"rod_type": "spinning"}, {"rod_type": "fly"}),
    ("fishing_reel", {"reel_type": "spinning"}, {"reel_type": "baitcasting"}),
    ("tackle_box", {"tackle_type": "cantilever"}, {"tackle_type": "drawer"}),
    ("golf_club", {"club_type": "driver"}, {"club_type": "putter"}),
    ("golf_ball", {"construction": "2-piece"}, {"construction": "4-piece"}),
    ("golf_glove", {"material": "cabretta leather"}, {"material": "synthetic"}),
    ("exercise_bike", {"bike_style": "upright"}, {"bike_style": "recumbent"}),
    ("weight_plate", {"material": "cast iron"}, {"material": "urethane"}),
    ("weight_bench", {"bench_type": "flat"}, {"bench_type": "adjustable"}),
    ("basketball", {"cover": "rubber"}, {"cover": "composite"}),
    ("volleyball", {"play": "indoor"}, {"play": "beach"}),
    ("shin_guard", {"guard_type": "slip-in"}, {"guard_type": "sleeve"}),
    ("hockey_stick", {"hockey_type": "ice"}, {"hockey_type": "street"}),
    ("pickleball_paddle", {"face": "graphite"}, {"face": "wood"}),
    ("table_tennis_bat", {"blade": "wood"}, {"blade": "carbon"}),
    ("hiking_backpack", {"pack_frame": "internal frame"}, {"pack_frame": "frameless"}),
    ("cooler", {"cooler_type": "hard"}, {"cooler_type": "wheeled"}),
    ("bottle_insul", {"bottle_lid": "screw cap"}, {"bottle_lid": "straw lid"}),
    ("bike_light", {"light_position": "front"}, {"light_position": "rear"}),
    ("bike_lock", {"lock_type": "shackle"}, {"lock_type": "chain"}),
    ("sled", {"sled_type": "toboggan"}, {"sled_type": "saucer"}),
    ("racket_glasses", {"style": "wraparound"}, {"style": "strap"}),
    ("snowboard", {"board_profile": "camber"}, {"board_profile": "rocker"}),
    ("ski_goggles", {"lens_shape": "spherical"}, {"lens_shape": "toric"}),
]


@pytest.mark.parametrize(("shape", "one", "other"), VARIANTS, ids=[v[0] for v in VARIANTS])
def test_a_param_changes_the_drawing(shape: str, one: dict, other: dict) -> None:
    assert _svg(shape=shape, **one) != _svg(shape=shape, **other)
    assert _svg(shape=shape) == _svg(shape=shape, **one), "the default is the first reading"


def test_the_kettlebell_draws_bare() -> None:
    assert _svg(shape="kettlebell").startswith("<svg")


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r.code)
def test_every_style_draws_well_formed_svg(row) -> None:
    import xml.dom.minidom

    xml.dom.minidom.parseString(_svg(row))


def test_a_grid_foam_roller_draws_one_marked_group_per_bump_and_a_smooth_one_none() -> None:
    grid = len(re.findall(r'<g class="bump"', _svg(shape="foam_roller", texture="grid")))
    assert grid == kit_sports.BUMP_COLUMNS * kit_sports.BUMP_ROWS == 12
    assert '<g class="bump"' not in _svg(shape="foam_roller", texture="smooth")
    for row in (r for r in ROWS if r.shape == "foam_roller"):
        want = 12 if dict(row.params)["texture"] == "grid" else 0
        assert len(re.findall(r'<g class="bump"', _svg(row))) == want, row.code


def test_no_sports_drawing_prints_a_size() -> None:
    """A style's sizes share one image, so a printed berth, thickness or weight would be wrong
    for all but one."""
    printed = {}
    for row in ROWS:
        words = re.findall(r"<text[^>]*>([^<]*)</text>", _svg(row))
        sized = [w for w in words if re.search(r"\d", w)]
        if sized:
            printed[row.code] = sized
    assert printed == {}


# --------------------------------------------------------------------------
# Colors, tree and build.
# --------------------------------------------------------------------------


@pytest.mark.parametrize("ptype", sorted(KEYS))
def test_every_type_offers_the_six_main_colors_with_no_exception(ptype: str) -> None:
    assert ptype not in main_colors.EXCEPTIONS
    offered = {c[0] for r in ROWS if r.product_type == ptype for c in r.colors}
    assert set(main_colors.MAIN_COLORS) <= offered


def test_a_main_color_is_a_plain_swatch_in_the_built_templates() -> None:
    styles = [d for d in scale.templates() if d["product_id"] in SPORTS_IDS]
    groups = main_colors.groups(styles)
    assert {t for t, _ in groups} == set(KEYS)
    assert {k: main_colors.missing(styles).get(k) for k in groups} == {k: None for k in groups}


def _paths() -> list[tuple[str, ...]]:
    return [tuple(r.path) for r in ROWS]


def test_the_department_sits_in_the_tree_under_the_guards_rules() -> None:
    paths = _paths()
    assert tree_guard.sibling_head_noun_findings(paths) == []
    assert tree_guard.headless_group_findings(paths) == []
    rows = [(f"BRD-{r.code}", r.title, r.path) for r in ROWS]
    assert tree_guard.misplaced_title_findings(rows) == []


def test_the_tree_has_camping_and_yoga_and_fitness_under_the_root() -> None:
    families = {p[1] for p in _paths()}
    assert families == {
        "Camping",
        "Yoga & Fitness",
        "Cycling",
        "Baseball",
        "Swimming",
        "Team & Racket Sports",
        "Water Sports",
        "Wheeled Sports",
        "Fishing",
        "Golf",
        "Hiking",
        "Winter Sports",
    }
    assert {p[-1] for p in _paths()} >= {"Dome Tents", "Tunnel Tents", "Sleeping Bags", "Dumbbells"}
    assert all(len(p) >= 3 for p in _paths())


def test_a_tent_filed_beside_its_generic_node_is_caught_by_the_guard() -> None:
    """Mutant: ``Tents`` back beside ``Dome Tents`` (the node the nesting guard exists for)."""
    mutant = [*_paths(), (ROOT, "Camping", "Tents")]
    assert tree_guard.sibling_head_noun_findings(mutant) == []  # Tents is the parent of both
    flat = [(ROOT, "Camping", "Dome Tents"), (ROOT, "Camping", "Tents")]
    assert tree_guard.sibling_head_noun_findings(flat) != []


def test_a_title_naming_a_deeper_node_must_sit_in_it() -> None:
    row = [("BRD-X", "Dome Tent", (ROOT, "Camping", "Tents"))]
    assert tree_guard.misplaced_title_findings(row) == []  # no deeper node in this tree
    rows = [*row, ("BRD-Y", "Family Dome Tent", (ROOT, "Camping", "Tents", "Dome Tents"))]
    assert tree_guard.misplaced_title_findings(rows) != []


#: The breadth types of gen#959, derivable on purpose: the scaled build draws more styles from them.
DERIVABLE = frozenset(
    {
        "Fishing Rod", "Fishing Reel", "Tackle Box", "Golf Club", "Golf Ball", "Golf Glove",
        "Exercise Bike", "Weight Plate", "Weight Bench", "Basketball", "Volleyball", "Shin Guard",
        "Hockey Stick", "Pickleball Paddle", "Table Tennis Bat", "Hiking Backpack", "Cooler",
        "Insulated Water Bottle", "Bike Light", "Bike Lock", "Sled", "Snowboard", "Ski Goggles",
        "Racket Sports Glasses",
    }
)  # fmt: skip


def test_the_sports_styles_are_left_out_of_the_derivation() -> None:
    tpls = scale.templates()
    kept = {r["product_id"] for r in scale.derivable(tpls)}
    fixed = {f"BRD-{r.code}" for r in ROWS if r.product_type not in DERIVABLE}
    breadth = {f"BRD-{r.code}" for r in ROWS if r.product_type in DERIVABLE}
    assert fixed and not (fixed & kept)
    assert breadth and breadth <= kept


@pytest.mark.timeout(300)
def test_every_sports_style_reaches_the_100k_build_and_meets_the_standard() -> None:
    docs = scale.documents(scale.build(100_000))
    got = {d["product_id"] for d in docs}
    assert sorted(f"BRD-{r.code}" for r in ROWS if f"BRD-{r.code}" not in got) == []
    mine = [d for d in docs if d["product_id"] in SPORTS_IDS]
    assert len(mine) == len(ROWS)
    assert check_catalog(mine, one_class_per_key=True) == []
    # published: sentence case
    assert {d["category_path"][0] for d in mine} == {"Sports & outdoors"}


@pytest.mark.timeout(300)
def test_every_brand_has_exactly_one_owner_across_templates_and_derived_styles() -> None:
    records = scale.build(100_000).records
    owners: dict[str, set[str]] = collections.defaultdict(set)
    for rec in [*scale.templates(), *records]:
        if "brand_owner" in rec:
            owners[rec["brand"]].add(rec["brand_owner"])
    mine = {r.brand for r in ROWS}
    assert mine <= set(owners)
    assert {b: sorted(o) for b, o in owners.items() if b in mine and len(o) != 1} == {}
