"""Beauty, hair, grooming and health products fill their picture: each SKU's drawing covers half
the product area, lit and shaded (#1207).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow. A pack sold in
several sizes draws each size, so every size is measured. Slice 1 is ``kit_grooming``,
``kit_hair`` and ``kit_bath_shave``: toothbrushes, razors, toothpaste, hairbrushes, hair
straighteners, hair dryers, shampoo and conditioner, shower gel, shave gel and razor cartridges.
Slice 2 is ``kit_beauty``, ``kit_beauty_cotton`` and ``kit_skin``: mascara, face primer, setting
spray, serum, face masks, body mist, aftershave, talc, sun cream, cotton buds, facial cleansers,
deodorants and nail polish. The cotton pads, cotton wool, false nails and eye patches, redrawn in
the textured style (gen#1547), are held with them, in every style they may state.
Slice 3 is ``kit_health``, ``kit_health_care`` and ``kit_health_feminine``: supplement bottles,
plasters, first-aid kits, thermometers, blood-pressure monitors, eye drops, walking sticks and
tampons. The pads and panty liners, redrawn as glossy film packs (gen#1547), are held here too, and
to being textured in every style they may state.
The body, bath, face and fragrance products sold in a ``bottle`` or a ``fragrance`` shape (gen#1196)
are held here as well: each has a drawing of its own, whose parts
``tests/test_retail_pack_looks_748.py`` holds, and the other types of the
``bottle`` shape keep the bytes they had until their own slice of that issue redraws them and takes
its line out of :data:`KEPT_BOTTLES`.
"""

from __future__ import annotations

import hashlib
import itertools
import re
import sys
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    pack_scale,
    scale,
    sheet_extent,
)

#: gen#1196: a type sold in a bottle of its own look -> the fewest SKUs the built templates hold.
BOTTLES = {
    ("Body Lotion", "bottle"): 35,
    ("Shower Gel", "bottle"): 260,
    ("Hand Wash", "bottle"): 260,
    ("Skin Tint", "bottle"): 3,
    ("Face Oil", "bottle"): 3,
    ("Body Oil", "fragrance"): 3,
    ("Perfume", "fragrance"): 6,
    ("Eau de Parfum", "fragrance"): 1,
}
#: Each (product type, shape) of the issue's list this test holds, and the fewest SKUs the
#: built templates hold of it, so an emptied type cannot pass unseen.
TYPES = {
    ("Toothbrush", "toothbrush"): 78,
    ("Razor", "razor"): 78,
    ("Toothpaste", "toothpaste"): 24,
    ("Hairbrush", "hairbrush"): 78,
    ("Hair Straightener", "hair_straightener"): 52,
    ("Hair Dryer", "hair_dryer"): 78,
    ("Shampoo", "wash_bottle"): 18,
    ("Conditioner", "wash_bottle"): 18,
    ("Shower Gel", "body_wash_bottle"): 21,
    ("Shave Gel", "shave_gel_can"): 21,
    ("Razor Cartridges", "razor_cartridge_pack"): 18,
    # slice 2: kit_beauty, kit_beauty_cotton and kit_skin
    ("Mascara", "mascara"): 17,
    ("Face Primer", "primer"): 14,
    ("Setting Spray", "setting_spray"): 13,
    ("Serum", "serum"): 15,
    ("Face Mask", "face_mask"): 17,
    ("Body Mist", "body_mist"): 54,
    ("Aftershave", "aftershave"): 27,
    ("Talc", "talc"): 12,
    ("Sun Cream", "sun_cream"): 57,
    ("Cotton Buds", "cotton_bud_tub"): 19,
    ("Facial Cleanser", "facial_cleanser"): 24,
    ("Deodorant", "deodorant"): 33,
    ("Nail Polish", "nail_polish"): 114,
    # gen#1547 slice 3
    ("Cotton Pads", "cotton_pad_pack"): 19,
    ("Cotton Wool", "cotton_wool_bag"): 17,
    ("False Nails", "false_nails"): 32,
    ("Eye Patches", "eye_patches"): 12,
    # slice 3: kit_health, kit_health_care and kit_health_feminine
    ("Vitamins", "supplement_bottle"): 87,
    ("Minerals", "supplement_bottle"): 60,
    ("Omega Oils", "supplement_bottle"): 28,
    ("Herbal Supplements", "supplement_bottle"): 44,
    ("Plasters", "plaster_box"): 18,
    ("First Aid Kits", "first_aid_kit"): 14,
    ("Thermometers", "thermometer"): 7,
    ("Blood Pressure Monitors", "bp_monitor"): 7,
    ("Eye Drops", "eye_drop_bottle"): 11,
    ("Walking Sticks", "walking_stick"): 7,
    ("Tampons", "tampon_box"): 23,
    # gen#1547 slice 2: the film packs of pads and the film-wrapped boxes of liners
    ("Sanitary Pads", "sanitary_pad_pack"): 20,
    ("Panty Liners", "liner_pack"): 19,
    ("Incontinence Pads", "pad_pack"): 16,
    **BOTTLES,
}
#: Every value each drawing param of gen#1547 slice 2 takes, so that a style the scaled build
#: derives is held as a built one is.
PAD_STYLES: dict[str, dict[str, tuple[str, ...]]] = {
    "Sanitary Pads": {
        "absorbency": ("light", "regular", "long", "super", "overnight"),
        "wings": ("with wings", "without wings"),
        "thickness": ("ultra thin", "maxi"),
    },
    "Panty Liners": {
        "length": ("regular", "long", "extra long"),
        "scent": ("unscented", "fresh scent", "aloe"),
    },
    "Incontinence Pads": {"absorbency": ("light", "medium", "heavy", "overnight")},
}
#: Every value each drawing param of gen#1547 slice 3 takes, so that a style the scaled build
#: derives is held as a built one is.
SOFT_STYLES: dict[str, dict[str, tuple[str, ...]]] = {
    "Cotton Pads": {
        "pad_shape": ("round", "oval", "square"),
        "pad_texture": ("quilted", "smooth", "exfoliating"),
    },
    "Cotton Wool": {
        "wool_form": ("balls", "pleat", "roll"),
        "cotton_grade": ("pure", "organic"),
    },
    "False Nails": {"tip": ("almond", "coffin", "square", "stiletto", "oval")},
    "Eye Patches": {"patch": ("hydrogel", "cloth")},
}
FLOOR = 0.50
#: The named exceptions, by (type, shape, a drawing param, its value) or (type, shape, None,
#: None) for every SKU of the pair, each at its measured floor
#: (``docs/retail-prototype/personal-care-fill-1207.md``).
#: A toothbrush, a razor, a straightener and a hairbrush are a long thin outline: laid on the
#: diagonal at full length, they cover their own width of it and no more. A toothpaste tube and a
#: shave gel can are drawn at the true aspect of the pack sold, and so is a spray deodorant's can.
#: A walking stick is a rod, laid on the slant like the toothbrush.
FLOORS: dict[tuple[str, str, str | None, str | None], float] = {
    ("Toothbrush", "toothbrush", "power", "manual"): 0.13,
    ("Toothbrush", "toothbrush", "power", "battery"): 0.14,
    ("Toothbrush", "toothbrush", "power", "sonic"): 0.15,
    ("Toothbrush", "toothbrush", "power", "electric"): 0.16,
    ("Razor", "razor", "handle", "slim"): 0.14,
    ("Razor", "razor", "handle", "ergonomic"): 0.18,
    ("Razor", "razor", "handle", "rubber grip"): 0.18,
    ("Razor", "razor", "handle", "weighted"): 0.20,
    ("Hair Straightener", "hair_straightener", "kind", "mini"): 0.19,
    ("Hair Straightener", "hair_straightener", "kind", "cordless"): 0.25,
    ("Hair Straightener", "hair_straightener", "kind", "salon"): 0.25,
    ("Hair Straightener", "hair_straightener", "kind", "travel"): 0.25,
    ("Hairbrush", "hairbrush", "head", "round"): 0.23,
    ("Hairbrush", "hairbrush", "head", "vent"): 0.23,
    ("Hairbrush", "hairbrush", "head", "paddle"): 0.26,
    ("Hairbrush", "hairbrush", "head", "detangling"): 0.26,
    ("Toothpaste", "toothpaste", None, None): 0.32,
    ("Shave Gel", "shave_gel_can", None, None): 0.33,
    ("Deodorant", "deodorant", "applicator", "spray"): 0.37,
    ("Walking Sticks", "walking_stick", "handle", "offset"): 0.14,
    ("Walking Sticks", "walking_stick", "handle", "t-handle"): 0.15,
    ("Walking Sticks", "walking_stick", "handle", "derby"): 0.15,
    ("Walking Sticks", "walking_stick", "handle", "crook"): 0.16,
}


def _floor(rec: dict, drawing: dict) -> float:
    params = drawing.get("params", {})
    for (kind, shape, key, value), floor in FLOORS.items():
        if (rec["product_type"], drawing["shape"]) != (kind, shape):
            continue
        if key is None or params.get(key) == value:
            return floor
    return FLOOR


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    short, checked = [], 0
    for rec in scale.templates():
        if rec["product_type"] != kind or rec["drawing"]["shape"] != shape:
            continue
        for sku in rec["skus"]:
            floor = _floor(rec, image_release.colorway_drawing(rec, sku))
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], floor, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_an_exception_names_a_pair_and_a_param_the_catalogue_sells():
    sold: set[tuple[str, str, str | None, str | None]] = set()
    for rec in scale.templates():
        kind, shape = rec["product_type"], rec["drawing"]["shape"]
        sold.add((kind, shape, None, None))
        for key, value in rec["drawing"].get("params", {}).items():
            sold.add((kind, shape, key, str(value)))
    assert set(FLOORS) <= sold
    assert all(floor < FLOOR for floor in FLOORS.values())


@pytest.mark.parametrize("kind", SOFT_STYLES)
def test_every_cotton_nail_and_patch_style_is_textured_at_every_pack(kind):
    """gen#1547: each was a flat line drawing, and a small bag of cotton wool filled 22%."""
    recs = [r for r in scale.templates() if r["product_type"] == kind]
    values = SOFT_STYLES[kind]
    assert recs, "the built templates hold every one of the four types"
    stated = {(k, v) for r in recs for k, v in r["drawing"]["params"].items() if k in values}
    assert stated, "the built templates state the params the styles are made of"
    assert stated <= {(key, value) for key, held in values.items() for value in held}
    read, short = {}, []
    for combo in itertools.product(*values.values()):
        params = dict(zip(values, combo, strict=True))
        for rec in recs:
            for sku in rec["skus"]:  # NON-EMPTY-BY: the count of `read` below needs drawn SKUs
                drawing = rec["drawing"]
                styled = rec | {"drawing": drawing | {"params": drawing["params"] | params}}
                svg = image_release.render(styled, sku, styled=False).decode()
                if svg in read:  # packs that draw alike are measured once
                    continue
                got = read[svg] = pf.measure(svg, pf.TURN_AREA)
                if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                    short.append((params, sku["sku"], got))
    assert len(read) >= len(list(itertools.product(*values.values())))
    assert short == []


def test_a_pack_of_false_nails_is_one_tray_that_holds_that_many_nails():
    packs = set()
    recs = [r for r in scale.templates() if r["product_type"] == "False Nails"]
    assert recs, "the built templates hold false nails"
    for rec in recs:
        for sku in rec["skus"]:  # NON-EMPTY-BY: two pack counts are asserted below
            svg = image_release.render(rec, sku, styled=False).decode()
            assert svg.count('class="nail"') == int(sku["units_per_pack"]), sku["sku"]
            assert 'class="pack-copy"' not in svg, sku["sku"]
            packs.add(int(sku["units_per_pack"]))
    assert len(packs) >= 2


def _drawn(shape, **params):
    from synthetic_ecommerce_data.domains.retail import kit

    draw: Any = kit.shapes()[shape]
    return "".join(draw("#8a5a3a", _fill(), None, **params))


def test_an_eye_patch_sachet_holds_one_pair_of_wet_gel_or_woven_cloth():
    gel, cloth = _drawn("eye_patches", patch="hydrogel"), _drawn("eye_patches", patch="cloth")
    assert gel.count('class="cast"') == cloth.count('class="cast"') == 2
    assert 'class="gloss"' in gel and 'class="weave"' not in gel
    assert 'class="weave"' in cloth and 'class="gloss"' not in cloth


@pytest.mark.parametrize("shape", ["cotton_pad_pack", "cotton_wool_bag"])
def test_a_cotton_bag_is_folded_glossy_film_and_its_cotton_casts_a_shadow(shape):
    svg = _drawn(shape, **({"wool_form": "roll"} if shape == "cotton_wool_bag" else {}))
    for mark in ("folds", "gloss", "cast"):
        assert f'class="{mark}"' in svg, mark


def test_organic_cotton_wool_is_drawn_unbleached():
    organic = _drawn("cotton_wool_bag", cotton_grade="organic")
    pure = _drawn("cotton_wool_bag", cotton_grade="pure")
    assert "#f3ead6" in organic
    assert "#f3ead6" not in pure


def _fill():
    from synthetic_ecommerce_data.domains.retail import kit

    return kit.Fill("solid", "#8a5a3a", "#333333", "#f2d14b")


def test_a_shave_gel_scent_prints_in_white_on_a_dark_band_and_grey_on_a_light_one():
    from synthetic_ecommerce_data.domains.retail import kit_bath_shave as kb

    dark = "".join(kb.shave_gel_can("#cccccc", _fill(), None, scent="sandalwood"))
    light = "".join(kb.shave_gel_can("#cccccc", _fill(), None, scent="citrus"))
    assert dark.count("#ffffff") == light.count("#ffffff") + 1


def test_a_travel_straightener_draws_its_own_small_plate_and_others_do_not():
    from synthetic_ecommerce_data.domains.retail import kit_hair as kh

    travel = kh.hair_straightener("#cccccc", _fill(), None, kind="travel")
    salon = kh.hair_straightener("#cccccc", _fill(), None, kind="salon")
    mini = kh.hair_straightener("#cccccc", _fill(), None, kind="mini")
    plate = '<rect x="186.0" y="324.0"'
    assert plate in "".join(travel)
    assert plate not in "".join(salon) + "".join(mini)


def test_a_round_brush_head_tints_its_bristles_except_a_mixed_one_drawn_grey():
    from synthetic_ecommerce_data.domains.retail import kit_hair as kh

    mixed = "".join(kh.hairbrush("#cccccc", _fill(), None, head="round", bristle="mixed"))
    nylon = "".join(kh.hairbrush("#cccccc", _fill(), None, head="round", bristle="nylon"))
    assert "#8f8a84" in mixed
    assert "#8f8a84" not in nylon


def test_a_sun_cream_is_drawn_as_a_sun_cream_and_not_as_a_plain_bottle():
    shapes = {
        rec["drawing"]["shape"] for rec in scale.templates() if rec["product_type"] == "Sun Cream"
    }
    assert shapes == {"sun_cream"}


def test_a_deodorant_prints_its_name_in_white_on_a_dark_pack_and_in_ink_on_a_light_one():
    from synthetic_ecommerce_data.domains.retail import kit
    from synthetic_ecommerce_data.domains.retail import kit_skin as ks

    def word(base: str) -> str:
        fill = kit.Fill("solid", base, "#333333", "#f2d14b")
        return next(p for p in ks.deodorant(base, fill, "Deodorant") if ">Deodorant<" in p)

    assert 'fill="#ffffff"' in word("#2a3a50")
    assert f'fill="{kit.INK}"' in word("#e6ddc6")


def test_a_matte_polish_is_lit_with_no_streak_and_a_gloss_one_has_its_streak():
    from synthetic_ecommerce_data.domains.retail import kit_skin as ks

    matte = "".join(ks.nail_polish("#cccccc", _fill(), None, finish="matte"))
    gloss = "".join(ks.nail_polish("#cccccc", _fill(), None, finish="gloss"))
    assert matte.count('class="lit"') == gloss.count('class="lit"') + 1
    assert "M102,196" in gloss
    assert "M102,196" not in matte


def test_a_serum_stands_in_front_of_its_carton_under_either_head():
    from synthetic_ecommerce_data.domains.retail import kit_beauty as kb

    carton = 'd="M52,52 L196,52 L196,356 L52,356 Z"'
    for form in ("dropper", "pump"):
        assert carton in "".join(kb.serum("#cccccc", _fill(), None, form=form))


def test_a_setting_spray_draws_a_pump_head_or_a_mist_atomizer_by_its_nozzle():
    from synthetic_ecommerce_data.domains.retail import kit_beauty as kb

    pump = "".join(kb.setting_spray("#cccccc", _fill(), None, nozzle="Pump"))
    mist = "".join(kb.setting_spray("#cccccc", _fill(), None, nozzle="mist"))
    assert "".join(kb._pump(192, 110)) in pump
    assert "".join(kb._atomizer(200, 110)) not in pump
    assert "".join(kb._atomizer(200, 110)) in mist
    assert "".join(kb._pump(192, 110)) not in mist


def test_a_talc_puff_lid_draws_its_powder_puff_and_a_shaker_lid_its_holes():
    from synthetic_ecommerce_data.domains.retail import kit_beauty as kb

    puff = "".join(kb.talc("#cccccc", _fill(), None, lid="Puff"))
    shaker = "".join(kb.talc("#cccccc", _fill(), None, lid="shaker"))
    assert "#f7f1e6" in puff
    assert "#f7f1e6" not in shaker
    assert "M70,78 A130,34" in shaker
    assert "M70,78 A130,34" not in puff


#: A mark only one value of a slice 3 shape's param draws, so a swapped branch is caught.
HEALTH_MARKS = {
    ("plaster_box", "plaster"): {
        "fabric": 'cx="122.0" cy="274.0"',
        "waterproof": "M322,212",
        "clear": 'fill-opacity="0.55"',
        "blister": 'rx="102.0"',
        "sensitive": 'cx="134.0" cy="250.0"',
    },
    ("first_aid_kit", "case"): {"soft pouch": "M56,106", "hard case": "M46,152"},
    ("thermometer", "kind"): {
        "digital stick": ">36<",
        "ear": ">37.1<",
        "forehead": ">36.8<",
    },
    ("bp_monitor", "fit"): {"upper arm": ">118/76<", "wrist": ">118<"},
    ("eye_drop_bottle", "pack"): {
        "dropper bottle": "M258,152",
        "single-dose vials": "M124,314",
        "eye wash": "M290,294",
    },
    ("walking_stick", "handle"): {
        "crook": "A64,64",
        "derby": "Q152,4 200,4",
        "offset": "Q152,52 190,40",
        "t-handle": "rotate(45 ",
    },
    ("tampon_box", "applicator"): {
        "plastic applicator": "M266,232",
        "cardboard applicator": "M266,142",
        "non-applicator": "M278,172",
    },
}


@pytest.mark.parametrize("shape,key", HEALTH_MARKS, ids=lambda v: v)
def test_a_health_shape_draws_the_mark_of_its_own_value_and_of_no_other(shape, key):
    from synthetic_ecommerce_data.domains.retail import kit

    marks = HEALTH_MARKS[(shape, key)]
    for value in marks:
        draw: Any = kit.shapes()[shape]
        drawn = "".join(draw("#cccccc", _fill(), None, **{key: value}))
        assert [v for v, mark in marks.items() if mark in drawn] == [value]


def test_a_supplement_label_prints_only_the_name_and_the_form_it_is_given():
    from synthetic_ecommerce_data.domains.retail import kit_health as kh

    full = "".join(kh.supplement_bottle("#cccccc", _fill(), None, "Zinc", "Tablets"))
    bare = "".join(kh.supplement_bottle("#cccccc", _fill(), None))
    assert ">Zinc<" in full and ">Tablets<" in full and "scale(1.7)" in full
    assert "<text" not in bare and "scale(1.7)" not in bare


@pytest.mark.parametrize("digits", ["36", "118", "118/76"])
def test_a_reading_fits_inside_its_display(digits):
    import re

    from synthetic_ecommerce_data.domains.retail import kit_health as kh

    text = kh._screen(0, 0, 100, 200, digits)[1]
    found = re.search(r'font-size="([\d.]+)"', text)
    assert found is not None
    size = float(found.group(1))
    assert 80 < size * 0.62 * len(digits) <= 91
    wide = kh._screen(0, 0, 900, 50, digits)[1]
    assert 'font-size="31.0"' in wide


@pytest.mark.parametrize("kind", PAD_STYLES)
def test_every_pad_and_liner_style_is_textured_at_every_pack(kind):
    """gen#1547: each was one flat color over most of its figure, with no shadow."""
    recs = [r for r in scale.templates() if r["product_type"] == kind]
    values = PAD_STYLES[kind]
    stated = {item for rec in recs for item in rec["drawing"]["params"].items()}
    assert stated, "the built templates state the params the styles are made of"
    assert stated <= {(key, value) for key, held in values.items() for value in held}
    packs = {sku["piece_count"]: (rec, sku) for rec in recs for sku in rec["skus"]}
    assert len(packs) >= 5
    styles = [
        dict(zip(values, combo, strict=True)) for combo in itertools.product(*values.values())
    ]
    assert styles
    read, short = {}, []
    for params in styles:
        for pack, (rec, sku) in packs.items():
            styled = rec | {"drawing": rec["drawing"] | {"params": params}}
            svg = image_release.render(styled, sku, styled=False).decode()
            if svg not in read:  # packs that draw alike are measured once
                read[svg] = pf.measure(svg, pf.TURN_AREA)
            got = read[svg]
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((params, pack, got))
    assert len(read) >= len(styles)
    assert short == []


def _pack(shape, **params):
    from synthetic_ecommerce_data.domains.retail import kit

    draw: Any = kit.shapes()[shape]
    return "".join(draw("#8a5a3a", _fill(), None, **params))


@pytest.mark.parametrize("shape", ["sanitary_pad_pack", "liner_pack", "pad_pack"])
def test_a_pad_or_liner_pack_is_folded_glossy_film_with_a_quilted_pad_on_it(shape):
    svg = _pack(shape)
    for mark in ("folds", "gloss", "cast", "quilting"):
        assert f'class="{mark}"' in svg, mark


@pytest.mark.parametrize(
    ("shape", "steps"),
    [
        ("sanitary_pad_pack", ("light", "regular", "long", "super", "overnight")),
        ("pad_pack", ("light", "medium", "heavy", "overnight")),
    ],
)
def test_a_pad_pack_shows_a_drop_per_absorbency_step_and_a_moon_only_overnight(shape, steps):
    drawn = [_pack(shape, absorbency=step) for step in steps]
    assert [svg.count('class="drop"') for svg in drawn] == list(range(1, len(steps) + 1))
    assert [step for step, svg in zip(steps, drawn, strict=True) if "#f2d36b" in svg] == [
        "overnight"
    ]


def test_a_winged_pad_casts_two_more_shadows_and_only_an_incontinence_pad_has_guards():
    winged = _pack("sanitary_pad_pack", wings="with wings")
    plain = _pack("sanitary_pad_pack", wings="without wings")
    assert winged.count('class="cast"') == plain.count('class="cast"') + 2
    assert 'class="guards"' in _pack("pad_pack")
    assert 'class="guards"' not in winged + plain


def test_a_maxi_pad_is_drawn_thicker_than_an_ultra_thin_one():
    def edge(thickness: str) -> int:
        found = re.search(r"translate\(0 (\d+)\)", _pack("sanitary_pad_pack", thickness=thickness))
        return int(found[1]) if found else 0

    assert edge("maxi") > edge("ultra thin") > 0


def test_a_longer_liner_is_drawn_longer_with_more_quilting():
    def dimples(length: str) -> int:
        found = re.search(r'd="([^"]+)"[^>]*class="quilting"', _pack("liner_pack", length=length))
        return found[1].count("M") if found else 0

    assert 0 < dimples("regular") < dimples("long") < dimples("extra long")


#: Another type of the ``bottle`` shape -> the digest of its pictures, in the build's order.
KEPT_BOTTLES = {
    ("Air Freshener", "bottle"): "9733bb63d540e39b006ea2f0169244e38c88a5b1edf5a4dd4f10229a2e2448b8",
    (
        "Bathroom Cleaner",
        "bottle",
    ): "2172b1faf749861f94db1897e5758a8ee21dc92ea42af1a2e2e53772e4e9973d",
    ("Car Polish", "bottle"): "07f35db2679b90e142059ec0da3d54ad20ca9e17bf39620c5c9cd5c960c14808",
    ("Car Shampoo", "bottle"): "e0b8fff2588275aeb2ae03f256db1b510d3b1b51ed624fe6286b30987f09e1a3",
    ("Car Wax", "bottle"): "66726061236b483515cf72f65d7f5d5022762aedc921f5911de9b76d68cc2922",
    ("Dish Soap", "bottle"): "1894d77d7210df0037b3772375e7ec5645cab819f47b26d04d8bf7e761ff99fb",
    ("Floor Cleaner", "bottle"): "2bc3937e7cf0e66ddaa7bb94d25feea07bca6e69c889c1f639f93d529c6c90fc",
    ("Foundation", "bottle"): "ada0b98e872a00aebb3ec2fac6f83a403d4840cb98892674178a2281394a3324",
    ("Glass Cleaner", "bottle"): "7486629a98fca340dd9159891e2f7229b7211e2c047dc7e46f8e29a22df3129d",
    (
        "Kitchen Cleaner",
        "bottle",
    ): "791762a79efb459bdd73b758ac2813d1b1cc5f4dff05205f49be2bc9fb28bbf5",
    ("Surface Spray", "bottle"): "f999401d5e7f4cce70a0a4f2db41b3fab7a9ee0d754a3285621fc40d046cf46a",
}
#: gen#1196: the words of a title -> the look its product is drawn in, and what its label prints.
CARE_LOOKS = {
    "Nourishing Body Lotion": ("coconut lotion", "BODY LOTION"),
    "Daylight Body Lotion SPF 15": ("sun lotion", "SPF 15"),
    "Wild Strawberries Body Lotion, 200ml": ("strawberry lotion", "BODY LOTION"),
    "Velling Apothecary Reveal Honey Body Milk": ("body milk", "Body Milk"),
    "Lemon & Bergamot Shower Gel 250ml": ("shower gel", "Lemon"),
    "Fig Leaf Hand Wash 300ml": ("wash pump", "Hand Wash"),
    "Foam Hand Wash": ("wash foamer", "Hand Wash"),
    "Rose & Geranium Hand Wash 500ml": ("wash in glass", "Hand Wash"),
    "Sweet Almond Hand Wash Refill 1L": ("wash refill", "Refill"),
    "Tinted Face Gel": ("skin tint", "SKIN TINT"),
    "Nourishing Face Oil": ("face oil", "FACE OIL"),
    "Velvetmere Cream Body Oil Spray": ("body oil", "BODY OIL"),
    "Midnight Jasmine Eau de Parfum": ("perfume", "PARFUM"),
    "Citrus Grove Eau de Toilette": ("eau de toilette", "TOILETTE"),
    "Little Black Dress Parfum": ("black parfum", "EAU DE PARFUM"),
}


def _of(kind: str, shape: str) -> list[dict]:
    found = [
        r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == (kind, shape)
    ]
    assert found, f"no built template is a {kind} drawn as {shape}"
    assert all(r["skus"] for r in found), f"a {kind} holds no SKU"
    return found


@pytest.mark.parametrize("pair", KEPT_BOTTLES, ids=lambda p: p[0])
def test_another_type_of_the_bottle_shape_keeps_its_pictures(pair):
    digest = hashlib.sha256()
    for rec in _of(*pair):
        for sku in rec["skus"]:  # NON-EMPTY-BY: _of asserts every product holds a SKU
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest() == KEPT_BOTTLES[pair]


@pytest.mark.parametrize("pair", BOTTLES, ids=lambda p: p[0])
def test_a_bottle_stays_on_its_sheet_and_shows_its_color_its_label_and_its_size(pair):
    past, ladders = [], 0
    for rec in _of(*pair):
        label, base = rec["drawing"].get("label"), rec["drawing"]["base"]
        scales = {}
        for sku in rec["skus"]:  # NON-EMPTY-BY: _of asserts every product holds a SKU
            plain, styled = (
                image_release.render(rec, sku, styled=s).decode() for s in (False, True)
            )
            past += [sku["sku"] for svg in (plain, styled) if sheet_extent.overrun(svg)]
            assert f'fill="{base}"' in plain, (rec["title"], base)
            assert not label or f">{label}</text>" in plain, (rec["title"], label)
            if "net_volume_ml" in sku:
                scales[float(sku["net_volume_ml"])] = pack_scale.factor(rec, sku) or 1.0
        drawn = [scales[v] for v in sorted(scales)]
        assert drawn == sorted(set(drawn)), (rec["title"], scales)
        ladders += len(drawn) > 1
    assert past == []
    assert ladders or pair[0] == "Eau de Parfum", "the type sells no line in two sizes"


def _titled(title: str) -> dict:
    pairs = [r for pair in BOTTLES for r in _of(*pair)]
    return next(r for r in pairs if r["title"] == title)


@pytest.mark.parametrize("title", CARE_LOOKS)
def test_a_bottle_is_drawn_in_the_pack_its_title_names(title):
    rec = _titled(title)
    look, words = CARE_LOOKS[title]
    assert export.drawing_spec(rec, rec["skus"][0]).get("params", {}).get("look") == look
    svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
    assert f">{words}</text>" in svg


def test_no_two_care_looks_share_a_drawing():
    """With one color, one label and no line of its own, each still differs."""
    drawn: dict[bytes, list[str]] = {}
    for title in CARE_LOOKS:  # NON-EMPTY-BY: the count of `drawn` below
        rec = _titled(title)
        same = {"base": "#808080", "accent": "#ffffff", "label": "X", "params": {}}
        plain = rec | {"product_id": "ID", "title": title, "drawing": rec["drawing"] | same}
        svg = image_release.render(plain, plain["skus"][-1], styled=False)
        drawn.setdefault(re.sub(rb"<title>.*?</title>", b"", svg, flags=re.S), []).append(title)
    assert [titles for titles in drawn.values() if len(titles) > 1] == []
    assert len(drawn) == len(CARE_LOOKS)


def test_an_eau_de_toilette_is_not_stamped_an_eau_de_parfum():
    rec = _titled("Citrus Grove Eau de Toilette")
    svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
    assert "PARFUM" not in svg


@pytest.mark.parametrize("kind", ["Hand Wash", "Shower Gel", "Body Lotion"])
def test_a_care_label_prints_its_range_and_its_scent_color(kind):
    recs = [r for r in _of(kind, "bottle") if (r["drawing"].get("params") or {}).get("line")]
    assert len(recs) >= 15, kind
    for rec in recs:
        params = rec["drawing"]["params"]
        svg = image_release.render(rec, rec["skus"][0], styled=False).decode()
        assert f">{params['line']}</text>" in svg, rec["title"]
        assert f'height="7" fill="{params["chips"]}"' in svg, rec["title"]
